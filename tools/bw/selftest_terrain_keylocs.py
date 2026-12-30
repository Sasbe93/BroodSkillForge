"""Selftest for automatic key-location selection and terrain review indexes."""
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "bw"))
import terrain_keylocs as K

MAP = ROOT / "output" / "example_mission" / "Example_Mission.scx"




def unit(uid, x, y, owner=11):
    b = bytearray(36)
    struct.pack_into("<HHH", b, 4, int(x * 32), int(y * 32), uid)
    b[16] = owner
    return bytes(b)


def string_table(values, extended=False):
    header = (4 + 4 * len(values)) if extended else (2 + 2 * len(values))
    offsets, body = [], b""
    for value in values:
        offsets.append(header + len(body))
        body += value.encode("utf8") + b"\0"
    if extended:
        return struct.pack("<I", len(values)) + b"".join(struct.pack("<I", o) for o in offsets) + body
    return struct.pack("<H", len(values)) + b"".join(struct.pack("<H", o) for o in offsets) + body


def tileset():
    # Synthetic groups: 0 low walkable, 1 high walkable, 2 blocked, 3 ramp.
    data = bytearray(52 * 5)
    struct.pack_into("<9H", data, 1 * 52, 0, 0x400, 0, 0, 0, 0, 0, 0, 0)
    struct.pack_into("<9H", data, 2 * 52, 0, 4, 0, 0, 0, 0, 0, 0, 0)
    struct.pack_into("<9H", data, 3 * 52, 1, 0x400, 0, 0, 0, 0, 900, 6, 5)
    struct.pack_into("<9H", data, 4 * 52, 1, 0, 0, 0, 0, 0, 901, 6, 5)
    return bytes(data)


def fixture():
    W = H = 96
    grid = [[0] * W for _ in range(H)]
    # A plateau in the upper right with a ramp.
    for y in range(5, 25):
        for x in range(65, 90):
            grid[y][x] = 1
    for y in range(22, 27):
        for x in range(74, 80):
            grid[y][x] = 3 if y < 25 else 0

    # Decorative large doodad on flat ground must not become a ramp.
    for y in range(35, 39):
        for x in range(40, 46):
            grid[y][x] = 4

    # Horizontal wall with a narrow opening.
    for x in range(0, W):
        for y in (55, 56):
            grid[y][x] = 2
    for x in range(20, 25):
        for y in (55, 56):
            grid[y][x] = 0

    locations = [bytes(20) for _ in range(255)]

    def loc(i, box, sid):
        locations[i - 1] = struct.pack("<4I2H", *(int(v * 32) for v in box), sid, 0)

    loc(1, (68, 84, 74, 90), 1)       # objective
    loc(2, (45, 70, 40, 65), 2)       # inverted coordinates, destination
    loc(3, (5, 35, 10, 40), 3)        # named but not referenced
    loc(4, (45, 5, 50, 10), 0)        # unnamed, referenced
    loc(5, (12, 80, 16, 84), 4)       # disabled action only
    loc(6, (85, 40, 95, 32), 5)       # disabled trigger still recorded as disabled
    loc(64, (0, 0, 96, 96), 6)

    tr = bytearray(2400)
    struct.pack_into("<I", tr, 0, 1)
    tr[15] = 3
    struct.pack_into("<I", tr, 20, 64)
    tr[20 + 15] = 3

    def action(t, i, typ, src=0, dest=0, disabled=False):
        o = 320 + i * 32
        struct.pack_into("<I", t, o, src)
        struct.pack_into("<I", t, o + 20, dest)
        t[o + 26] = typ
        if disabled:
            t[o + 28] = 2

    action(tr, 0, 39, 4, 2)
    action(tr, 1, 44, 5, disabled=True)
    action(tr, 2, 9, 3)               # display text; first field is not a location

    disabled = bytearray(2400)
    action(disabled, 0, 44, 6)
    struct.pack_into("<I", disabled, 2368, 8)

    names = ["Rescue point", "Spawn destination", "Unused", "Disabled only", "Late spawn", "Anywhere"]
    mount = (
        unit(214, 12, 12, 0),
        unit(106, 60, 85, 1),
        unit(176, 7, 11), unit(177, 7, 13), unit(188, 10, 16),
        unit(178, 85, 88), unit(176, 86, 87),
        unit(149, 58, 82, 1),
    )
    terrain = b"".join(struct.pack("<H", g << 4) for row in grid for g in row)
    return {
        "DIM ": struct.pack("<HH", W, H),
        "ERA ": struct.pack("<H", 0),
        "UNIT": b"".join(mount),
        "MTXM": terrain,
        "MRGN": b"".join(locations),
        "TRIG": bytes(tr + disabled),
        "STR ": string_table(names),
        "_names": names,
    }


def reasons(index, category=None):
    return [r for c in index["crops"] for r in c["reasons"] if category is None or r["category"] == category]


def run(args, extra=None):
    env = dict(os.environ)
    env.pop("BWMAPIMAGE", None)
    env.update(extra or {})
    return subprocess.run([sys.executable, str(ROOT / "tools" / "bw" / "render_terrain.py"), *map(str, args)],
                          cwd=ROOT, env=env, capture_output=True, text=True, timeout=320)


def main():
    count = 0
    S = fixture()
    idx = K.select(S, tileset())
    assert len(reasons(idx, "start")) == 1
    assert reasons(idx, "start")[0]["x"] == 12
    count += 1

    res = reasons(idx, "resources")
    assert len(res) == 3, res
    assert sum("Main-base resource cluster" in r["reason"] for r in res) == 1
    assert any("Expansion resource cluster: 2 mineral field(s)" in r["reason"] for r in res), res
    assert any("beside a resource depot: 0 mineral field(s) and 1 geyser" in r["reason"] for r in res), res
    count += 1

    ramps = reasons(idx, "ramp")
    assert len(ramps) == 1, ramps
    assert 74 <= ramps[0]["x"] <= 80 and 21 <= ramps[0]["y"] <= 26, ramps
    chokes = reasons(idx, "choke")
    assert any(19 <= c["x"] <= 26 and 53 <= c["y"] <= 59 for c in chokes), chokes
    count += 1

    triggers = {r["location_id"]: r for r in reasons(idx, "trigger")}
    assert set(triggers) == {1, 2, 6}, triggers
    assert (triggers[2]["x"], triggers[2]["y"]) == (42.5, 67.5)
    assert "Move unit destination" in triggers[2]["reason"]
    assert "disabled trigger" in triggers[6]["reason"]
    assert any("Anywhere" in n for n in idx["notes"])
    assert any("unnamed" in n for n in idx["notes"])
    count += 1

    ext = dict(S)
    ext["STRx"] = string_table(S["_names"], extended=True)
    ext["STR "] = b""
    assert {r["label"] for r in reasons(K.select(ext, tileset()), "trigger")} == {
        "Rescue point", "Spawn destination", "Late spawn"}
    clean = dict(S)
    clean["STR "] = string_table(["\x03Rescue point", "Spawn destination", "Unused", "Disabled only", "Late spawn", "Anywhere"])
    assert reasons(K.select(clean, tileset()), "trigger")[0]["label"] == "Rescue point"
    count += 1

    # Nearby points merge and retain every reason; distant points stay separate.
    def c(x, y, label):
        return dict(category="trigger", label=label, x=x, y=y, reason=label)
    merged = K.merge([c(30, 30, "a"), c(33, 31, "b"), c(50, 50, "c")], (96, 96))
    assert len(merged) == 2, merged
    assert [r["label"] for r in merged[0]["reasons"]] == ["a", "b"]
    count += 1

    flat = K.select(S, None)
    assert not reasons(flat, "ramp") and not reasons(flat, "choke")
    assert any("no CV5 tileset data" in n for n in flat["notes"])
    assert reasons(flat, "start")
    empty = K.select({"DIM ": struct.pack("<HH", 32, 32)}, tileset())
    assert empty["crops"] == []
    assert any("No key locations" in n for n in empty["notes"])
    count += 1

    bad = dict(S)
    bad["UNIT"] = b"123"
    try:
        K.select(bad, tileset())
    except ValueError as exc:
        assert "UNIT" in str(exc)
    else:
        raise AssertionError("truncated unit section was accepted")
    count += 1

    # Actual generated example map, read through the same archive parser as the CLI.
    assert MAP.is_file(), "Build the example mission first"
    actual = K.read_map(MAP)
    era, cv = K.find_tileset(actual)
    real = K.select(actual, cv.read_bytes() if cv else None, era)
    assert real == K.select(actual, cv.read_bytes() if cv else None, era), "selection must be deterministic"
    starts = []
    data = actual["UNIT"]
    for i in range(0, len(data), 36):
        x, y, uid = struct.unpack_from("<HHH", data, i + 4)
        if uid == 214:
            starts.append((x / 32, y / 32))
    assert starts
    assert [(r["x"], r["y"]) for r in reasons(real, "start")] == starts
    assert reasons(real, "resources") and reasons(real, "trigger")
    for crop in real["crops"]:
        left, top = K.crop_origin(crop["x"], crop["y"], *real["map_size"])
        for r in crop["reasons"]:
            assert left <= r["x"] * 32 <= left + 640 and top <= r["y"] * 32 <= top + 480, (crop["name"], r)
    count += 1

    with tempfile.TemporaryDirectory(prefix="bw-keylocs-") as td:
        tmp = Path(td)
        r = run([MAP, "--key-locations", "--bwmapimage", tmp / "missing", "--out-dir", tmp / "none"])
        assert r.returncode == 3 and "UNAVAILABLE: bwmapimage" in r.stderr and "Traceback" not in r.stderr, r
        assert not (tmp / "none").exists()
        count += 1

        import shutil
        if shutil.which("node"):
            W, H = real["map_size"]
            fixture_png = tmp / "image.png"
            Image.new("RGB", (W * 32, H * 32), (30, 50, 20)).save(fixture_png)
            renderer = tmp / "renderer"
            (renderer / "dist").mkdir(parents=True)
            (renderer / "dist" / "index.cjs").write_text(
                "const fs=require('fs');exports.BwMapImage=class{"
                "async renderMapImageToFile(t){fs.copyFileSync(process.env.BW_KEYLOC_IMAGE,t)}};",
                encoding="utf8")
            env = {"BW_KEYLOC_IMAGE": str(fixture_png)}
            out = tmp / "out"
            args = [MAP, "--key-locations", "--bwmapimage", renderer, "--out-dir", out, "--crop", "extra:1,1"]
            r = run(args, env)
            assert r.returncode == 0, (r.stdout, r.stderr)
            index = json.loads((out / f"{MAP.stem}_key_locations.json").read_text(encoding="utf8"))
            md = (out / f"{MAP.stem}_key_locations.md").read_text(encoding="utf8")
            assert len(index["crops"]) == len(real["crops"]) + 1
            assert index["crops"][-1]["category"] == "manual"
            assert len(index["sha256"]) == 64
            assert index["map"] == MAP.name
            for crop in index["crops"]:
                with Image.open(out / crop["file"]) as im:
                    assert im.size == (640, 480)
                assert crop["file"] in md
                assert crop["reasons"] and all(reason["reason"] for reason in crop["reasons"])
            assert "not in-game proof" in md
            count += 1

            r = run(args, env)
            assert r.returncode == 1 and "output already exists" in r.stderr
            count += 1

            corrupt = tmp / "corrupt.scx"
            corrupt.write_bytes(b"not a map")
            r = run([corrupt, "--key-locations", "--bwmapimage", renderer, "--out-dir", tmp / "corrupt"], env)
            assert r.returncode == 1 and "FAIL: could not read key locations" in r.stderr and "Traceback" not in r.stderr, r
            assert not (tmp / "corrupt").exists()
            count += 1

    print(f"RESULT terrain_keylocs: {count} cases passed")


if __name__ == "__main__":
    main()
