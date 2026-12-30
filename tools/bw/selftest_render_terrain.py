"""Selftest for the optional full-resolution terrain renderer wrapper."""
import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "bw"))
import render_terrain

MAP = ROOT / "output" / "example_mission" / "Example_Mission.scx"


def call(args, env=None):
    e = dict(os.environ)
    e.pop("BWMAPIMAGE", None)
    if env:
        e.update(env)
    return subprocess.run([sys.executable, str(ROOT / "tools" / "bw" / "render_terrain.py"), *map(str, args)],
                          cwd=ROOT, env=e, capture_output=True, text=True, timeout=320)


def expect(result, code, text):
    combined = result.stdout + result.stderr
    assert result.returncode == code, (result.returncode, combined)
    assert text in combined, (text, combined)
    assert "Traceback" not in combined, combined


def main():
    assert MAP.is_file(), "Build the example mission first: python3 tools/bw/example_mission.py --no-checks"
    count = 0
    with tempfile.TemporaryDirectory(prefix="bw-render-test-") as td:
        tmp = Path(td)
        missing = tmp / "missing"
        out = tmp / "missing-out"
        r = call([MAP, "--bwmapimage", missing, "--out-dir", out])
        expect(r, 3, "UNAVAILABLE: bwmapimage")
        assert not out.exists()
        count += 1

        # The default installation is optional; only test its absence when it is absent.
        if render_terrain.find_entry(ROOT / "external" / "bwmapimage") is None:
            r = call([MAP, "--out-dir", out])
            expect(r, 3, "docs/bw-terrain-render.md")
            count += 1

        r = call([MAP, "--bwmapimage", missing, "--out-dir", out], {"PATH": str(tmp / "empty-path")})
        expect(r, 3, "UNAVAILABLE: Node.js")
        count += 1

        node = shutil.which("node")
        if not node:
            print(f"RESULT render_terrain: {count} cases passed; Node.js unavailable, renderer cases skipped")
            return

        # A fixture renderer verifies wrapper behavior without committing game graphics.
        fixture = tmp / "fixture"
        (fixture / "dist").mkdir(parents=True)
        source_png = tmp / "fixture.png"
        im = Image.new("RGB", (2048, 1536), (40, 60, 20))
        for y in range(1536):
            for x in range(0, 2048, 32):
                im.putpixel((x, y), (200, 100, 50))
        im.putpixel((9, 409), (1, 2, 3))
        im.save(source_png)
        module = """
const fs = require('fs');
exports.BwMapImage = class {
 constructor(map, options) {
   this.map = map;
   if (options.tileSize !== 32 || options.encoderType !== 'png') throw new Error('full resolution PNG required');
 }
 async renderMapImageToFile(target) {
   if (process.env.BW_RENDER_FIXTURE_FAIL) throw new Error('fixture render failure');
   fs.copyFileSync(process.env.BW_RENDER_FIXTURE_IMAGE, target);
 }
};
"""
        (fixture / "dist" / "index.cjs").write_text(module, encoding="utf8")
        env = {"BWMAPIMAGE": str(fixture), "BW_RENDER_FIXTURE_IMAGE": str(source_png)}

        good = tmp / "good"
        r = call([MAP, "--out-dir", good, "--crop", "main:20,20", "--crop", "edge:0,0", "--crop", "far:63.5,47.5"], env)
        expect(r, 0, "Wrote")
        full = good / f"{MAP.stem}_terrain.png"
        with Image.open(full) as rendered:
            assert rendered.size == (2048, 1536)
        for name, origin in (("main", (320, 400)), ("edge", (0, 0)), ("far", (1408, 1056))):
            with Image.open(good / f"{MAP.stem}_crop_{name}.png") as crop:
                assert crop.size == (640, 480), (name, crop.size)
                assert crop.convert("RGB").tobytes() == im.crop(
                    (origin[0], origin[1], origin[0] + 640, origin[1] + 480)).tobytes(), name
        count += 1

        before = full.read_bytes()
        r = call([MAP, "--out-dir", good], env)
        expect(r, 1, "output already exists")
        assert full.read_bytes() == before
        count += 1

        r = call([MAP, "--out-dir", good, "--overwrite"], env)
        expect(r, 0, "WARN: other crop images remain")
        count += 1

        bad = tmp / "bad"
        r = call([MAP, "--out-dir", bad, "--crop", "outside:64,0"], env)
        expect(r, 1, "outside the map")
        assert not bad.exists()
        count += 1

        r = call([MAP, "--out-dir", bad, "--crop", "bad"], env)
        expect(r, 2, "crop must be")
        count += 1

        r = call([MAP, "--out-dir", bad, "--crop", "same:1,1", "--crop", "SAME:2,2"], env)
        expect(r, 1, "crop names must be unique")
        count += 1

        r = call([MAP, "--out-dir", bad], {**env, "BW_RENDER_FIXTURE_FAIL": "1"})
        expect(r, 1, "fixture render failure")
        assert not bad.exists()
        count += 1

        r = call([tmp / "absent.scx", "--out-dir", bad], env)
        expect(r, 1, "expected an existing .scx or .scm")
        count += 1

        r = call([MAP, "--out-dir", ROOT / "docs"], env)
        expect(r, 1, "rendered game graphics must not be committed")
        count += 1

        small = tmp / "small.png"
        Image.new("RGB", (512, 320), (10, 20, 30)).save(small)
        r = call([MAP, "--out-dir", tmp / "small-out", "--crop", "small:1,1"],
                 {**env, "BW_RENDER_FIXTURE_IMAGE": str(small)})
        expect(r, 0, "Wrote")
        with Image.open(tmp / "small-out" / f"{MAP.stem}_crop_small.png") as crop:
            assert crop.size == (640, 480)
            assert crop.getpixel((511, 319)) == (10, 20, 30)
            assert crop.getpixel((512, 320)) == (0, 0, 0)
        count += 1

        # Alternate supported installation layouts.
        alt = tmp / "alt"
        (alt / "dist" / "lib").mkdir(parents=True)
        (alt / "dist" / "lib" / "index.js").write_text("", encoding="utf8")
        assert render_terrain.find_entry(alt) == (alt / "dist" / "lib" / "index.js").resolve()
        npm = tmp / "npm"
        pkg = npm / "node_modules" / "@dada78641" / "bwmapimage"
        pkg.mkdir(parents=True)
        (pkg / "package.json").write_text(json.dumps({"name": "@dada78641/bwmapimage"}), encoding="utf8")
        (pkg / "index.js").write_text("", encoding="utf8")
        assert render_terrain.find_entry(npm) == (pkg / "index.js").resolve()
        count += 1

        real_dir = os.environ.get("BWMAPIMAGE") or str(ROOT / "external" / "bwmapimage")
        if render_terrain.find_entry(real_dir):
            real = tmp / "real"
            r = call([MAP, "--bwmapimage", real_dir, "--out-dir", real, "--crop", "center:16,16"])
            expect(r, 0, "Wrote")
            with Image.open(real / f"{MAP.stem}_terrain.png") as rendered:
                assert rendered.width % 32 == 0 and rendered.height % 32 == 0
                assert len(rendered.convert("RGB").resize((128, 128)).getcolors(128 * 128)) > 16
            with Image.open(real / f"{MAP.stem}_crop_center.png") as crop:
                assert crop.size == (640, 480)
            count += 1
            print("Real bwmapimage render passed.")
        else:
            print("Real bwmapimage is not installed; optional real-render case skipped.")

    print(f"RESULT render_terrain: {count} cases passed")


if __name__ == "__main__":
    main()
