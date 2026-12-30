"""Render full-resolution Brood War terrain and 640x480 crops with an external bwmapimage install."""
import argparse
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
DOC = "docs/bw-terrain-render.md"

NODE_SCRIPT = r"""
const {pathToFileURL} = require('url');
(async () => {
  const [entry, map, target] = process.argv.slice(1);
  const mod = await import(pathToFileURL(entry).href);
  const exported = mod.BwMapImage ? mod : (mod.default || {});
  const BwMapImage = exported.BwMapImage || (exported.default && exported.default.BwMapImage);
  if (!BwMapImage) throw new Error('BwMapImage export not found in ' + entry);
  const renderer = new BwMapImage(map, {tileSize: 32, encoderType: 'png', forceType: 'map'});
  await renderer.renderMapImageToFile(target);
  process.exit(0);
})().catch(err => { console.error(err && err.message ? err.message : String(err)); process.exit(1); });
"""


def find_entry(directory):
    root = Path(directory).expanduser().resolve()
    for base in (root, root / "node_modules" / "@dada78641" / "bwmapimage"):
        for rel in ("dist/index.js", "dist/index.cjs", "dist/lib/index.js", "dist/lib/index.cjs"):
            p = base / rel
            if p.is_file():
                return p
        p = base / "index.js"
        pkg = base / "package.json"
        if p.is_file() and pkg.is_file():
            import json
            try:
                if json.loads(pkg.read_text(encoding="utf8")).get("name") == "@dada78641/bwmapimage":
                    return p
            except (OSError, ValueError):
                pass
    return None


def locate(explicit=None):
    configured = explicit or os.environ.get("BWMAPIMAGE")
    candidates = [configured] if configured else [ROOT / "external" / "bwmapimage"]
    for candidate in candidates:
        entry = find_entry(candidate)
        if entry:
            return entry
    return None


def inside(path, parent):
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def parse_crop(value):
    m = re.fullmatch(r"([A-Za-z0-9_-]+):([0-9]+(?:[.][0-9]+)?),([0-9]+(?:[.][0-9]+)?)", value)
    if not m:
        raise argparse.ArgumentTypeError("crop must be NAME:X,Y with center coordinates in tiles, e.g. main:20,103")
    name, x, y = m.group(1), float(m.group(2)), float(m.group(3))
    if not (math.isfinite(x) and math.isfinite(y)):
        raise argparse.ArgumentTypeError("crop coordinates must be finite")
    return name, x, y


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("map", help="final .scx or .scm map")
    ap.add_argument("--out-dir", help="output directory (default: output/terrain_render/<map name>)")
    ap.add_argument("--crop", action="append", default=[], type=parse_crop, metavar="NAME:X,Y",
                    help="640x480 crop centered on tile X,Y; repeat for several crops")
    ap.add_argument("--bwmapimage", help="bwmapimage installation directory (or set BWMAPIMAGE)")
    ap.add_argument("--overwrite", action="store_true", help="replace existing images with the same output names")
    args = ap.parse_args(argv)

    node = shutil.which("node")
    entry = locate(args.bwmapimage)
    if not node or not entry:
        missing = "Node.js" if not node else "bwmapimage"
        print(f"UNAVAILABLE: {missing} is not installed or not found. See {DOC} for installation. "
              "No terrain image was rendered; keep using the existing top-down preview and report this limitation.",
              file=sys.stderr)
        return 3

    try:
        from PIL import Image
    except ImportError:
        print("UNAVAILABLE: Pillow is missing; install requirements.txt.", file=sys.stderr)
        return 3

    source = Path(args.map).expanduser().resolve()
    if not source.is_file() or source.suffix.lower() not in (".scx", ".scm"):
        print(f"FAIL: expected an existing .scx or .scm map: {args.map}", file=sys.stderr)
        return 1

    out = (Path(args.out_dir).expanduser() if args.out_dir else ROOT / "output" / "terrain_render" / source.stem).resolve()
    root = ROOT.resolve()
    if inside(out, root) and not any(inside(out, root / d) for d in ("output", "external")):
        print("FAIL: write rendered images to output/, external/ or a directory outside the repository; "
              "rendered game graphics must not be committed.", file=sys.stderr)
        return 1

    names = [name.lower() for name, _, _ in args.crop]
    if len(names) != len(set(names)):
        print("FAIL: crop names must be unique.", file=sys.stderr)
        return 1

    full_name = f"{source.stem}_terrain.png"
    filenames = [full_name] + [f"{source.stem}_crop_{name}.png" for name, _, _ in args.crop]
    if len(set(n.lower() for n in filenames)) != len(filenames):
        print("FAIL: output file names collide.", file=sys.stderr)
        return 1
    existing = [out / n for n in filenames if (out / n).exists()]
    if existing and not args.overwrite:
        print("FAIL: output already exists: " + ", ".join(str(p) for p in existing)
              + ". Choose a new --out-dir or pass --overwrite.", file=sys.stderr)
        return 1

    try:
        with tempfile.TemporaryDirectory(prefix="bw-terrain-") as tmp:
            tmp = Path(tmp)
            full = tmp / full_name
            proc = subprocess.run([node, "-e", NODE_SCRIPT, str(entry), str(source), str(full)],
                                  capture_output=True, text=True, timeout=300)
            if proc.stdout:
                print(proc.stdout, end="")
            if proc.stderr:
                print(proc.stderr, end="", file=sys.stderr)
            if proc.returncode != 0 or not full.is_file():
                print(f"FAIL: bwmapimage could not render {source.name} (exit {proc.returncode}).", file=sys.stderr)
                return 1

            with Image.open(full) as opened:
                image = opened.convert("RGB")
            w, h = image.size
            for (name, x, y), filename in zip(args.crop, filenames[1:]):
                if x * 32 >= w or y * 32 >= h:
                    raise ValueError(f"crop {name} at tile {x:g},{y:g} is outside the map "
                                     f"({w // 32}x{h // 32} tiles)")
                cw, ch = min(640, w), min(480, h)
                left = max(0, min(w - cw, round(x * 32) - cw // 2))
                top = max(0, min(h - ch, round(y * 32) - ch // 2))
                crop = image.crop((left, top, left + cw, top + ch))
                if (cw, ch) != (640, 480):
                    canvas = Image.new("RGB", (640, 480), (0, 0, 0))
                    canvas.paste(crop, (0, 0))
                    crop = canvas
                crop.save(tmp / filename, "PNG")
                print(f"Crop {name}: pixel origin {left},{top}, size 640x480")

            out.mkdir(parents=True, exist_ok=True)
            for filename in filenames:
                target = out / filename
                shutil.copyfile(tmp / filename, target)
                with Image.open(target) as saved:
                    print(f"Wrote {target} ({saved.width}x{saved.height})")
            stale = sorted(p.name for p in out.glob(f"{source.stem}_crop_*.png") if p.name not in filenames)
            if stale:
                print("WARN: other crop images remain in the output directory; use a fresh directory to avoid "
                      "mixing renders: " + ", ".join(stale), file=sys.stderr)
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
