"""Select visually important locations from a Brood War map for terrain review crops."""
import json
import math
from pathlib import Path
import re
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]
TILESETS = ["badlands", "platform", "install", "ashworld", "jungle", "desert", "ice", "twilight"]
MINERALS = {176, 177, 178}
GAS = {188, 110, 149, 157}
HALLS = {106, 130, 131, 132, 133, 154}
START = 214

CONDITIONS = {3: "Bring", 7: "Command most at", 17: "Command least at"}
ACTIONS = {
    7: "Transmission", 10: "Center view", 11: "Create unit with properties",
    16: "Run AI script at location", 18: "Leaderboard control at location",
    23: "Kill unit at location", 25: "Remove unit at location", 28: "Minimap ping",
    34: "Leaderboard goal control at location", 38: "Move location", 39: "Move unit",
    42: "Set doodad state", 43: "Set invincibility", 44: "Create unit", 46: "Issue order",
    48: "Give unit", 49: "Set unit HP", 50: "Set unit energy", 51: "Set unit shield",
    52: "Set unit resources", 53: "Set unit hangar",
}


def read_map(path):
    lib = str(ROOT / "tools" / "lib" / "bw")
    if lib not in sys.path:
        sys.path.insert(0, lib)
    import scximport
    sections, _ = scximport.chk_sections(str(path))
    return sections


def clean(text):
    return re.sub(r"[\x00-\x1f\x7f]", "", text).strip()


def strings(sections):
    if "STRx" in sections:
        data = sections["STRx"]
        fmt, width, start = "<I", 4, 4
        count = struct.unpack_from("<I", data, 0)[0]
    elif "STR " in sections:
        data = sections["STR "]
        fmt, width, start = "<H", 2, 2
        count = struct.unpack_from("<H", data, 0)[0]
    else:
        return [""]
    result = [""]
    for i in range(count):
        offset = struct.unpack_from(fmt, data, start + i * width)[0]
        if offset >= len(data):
            result.append("")
            continue
        end = data.find(b"\0", offset)
        raw = data[offset:end if end >= 0 else len(data)]
        try:
            text = raw.decode("utf8")
        except UnicodeDecodeError:
            text = raw.decode("cp1252", errors="replace")
        result.append(clean(text))
    return result


def components(mask):
    h, w = len(mask), len(mask[0]) if len(mask) else 0
    seen = [[False] * w for _ in range(h)]
    result = []
    for y in range(h):
        for x in range(w):
            if not mask[y][x] or seen[y][x]:
                continue
            seen[y][x] = True
            stack = [(x, y)]
            group = []
            while stack:
                cx, cy = stack.pop()
                group.append((cx, cy))
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        nx, ny = cx + dx, cy + dy
                        if 0 <= nx < w and 0 <= ny < h and mask[ny][nx] and not seen[ny][nx]:
                            seen[ny][nx] = True
                            stack.append((nx, ny))
            result.append(group)
    return result


def representative(group):
    mx = sum(p[0] for p in group) / len(group)
    my = sum(p[1] for p in group) / len(group)
    x, y = min(group, key=lambda p: ((p[0] - mx) ** 2 + (p[1] - my) ** 2, p[1], p[0]))
    return x + 0.5, y + 0.5


def find_tileset(sections, renderer_entry=None):
    era = struct.unpack_from("<H", sections.get("ERA ", b"\0\0"), 0)[0] & 7
    name = TILESETS[era]
    candidates = [ROOT / "tools" / "lib" / "bw" / "tileset" / (name + ".cv5")]
    if renderer_entry:
        for parent in Path(renderer_entry).resolve().parents:
            candidates.append(parent / "node_modules" / "@dada78641" / "bwmapgfx" / "resources" / "tileset" / (name + ".cv5"))
            candidates.append(parent / "@dada78641" / "bwmapgfx" / "resources" / "tileset" / (name + ".cv5"))
    for p in candidates:
        if p.is_file():
            return era, p
    return era, None


def crop_origin(x, y, W, H):
    """Top-left pixel of a 640x480 crop centred on a tile coordinate."""
    w, h = W * 32, H * 32
    cw, ch = min(640, w), min(480, h)
    left = max(0, min(w - cw, round(x * 32) - cw // 2))
    top = max(0, min(h - ch, round(y * 32) - ch // 2))
    return left, top


def clearly_visible(c, x, y, size):
    W, H = size
    left, top = crop_origin(x, y, W, H)
    px, py = c["x"] * 32 - left, c["y"] * 32 - top

    def visible(pos, value, limit, map_limit, origin, margin):
        lo = 0 if origin == 0 and value <= margin else min(margin, limit / 4)
        hi = limit if origin + limit == map_limit and value >= map_limit - margin else limit - min(margin, limit / 4)
        return lo <= pos <= hi

    return (visible(px, c["x"] * 32, min(640, W * 32), W * 32, left, 96)
            and visible(py, c["y"] * 32, min(480, H * 32), H * 32, top, 80))


def merge(candidates, size=None):
    """Merge nearby locations while every recorded location remains clearly inside its crop."""
    selected = []
    for c in candidates:
        target = None
        options = sorted(selected, key=lambda s: math.hypot(c["x"] - s["x"], c["y"] - s["y"]))
        for s in options:
            dx, dy = abs(c["x"] - s["x"]), abs(c["y"] - s["y"])
            if size is None:
                fits = dx <= 6 and dy <= 4.5
                pos = (s["x"], s["y"])
            else:
                fits = clearly_visible(c, s["x"], s["y"], size) and dx <= 10 and dy <= 7.5
                pos = (s["x"], s["y"])
                # Keep the framing chosen for bases and resource clusters; moving it can cut off
                # the outer part of a mineral line, whose extent is larger than its centre.
                if not fits and s["category"] not in ("start", "base", "resources"):
                    pts = s["reasons"] + [c]
                    xs = [p["x"] for p in pts]
                    ys = [p["y"] for p in pts]
                    if max(xs) - min(xs) <= 12 and max(ys) - min(ys) <= 9:
                        mid = ((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2)
                        if all(clearly_visible(p, mid[0], mid[1], size) for p in pts):
                            fits = True
                            pos = mid
            if fits and size is not None:
                # Never separate points that are far apart across a large crop.
                pts = s["reasons"] + [c]
                if (max(p["x"] for p in pts) - min(p["x"] for p in pts) > 14
                        or max(p["y"] for p in pts) - min(p["y"] for p in pts) > 10):
                    fits = False
            if fits:
                s["x"], s["y"] = pos
                target = s
                break
        if target is None:
            frame = c.get("frame", [c["x"], c["y"]])
            selected.append({
                "category": c["category"],
                "label": c["label"],
                "x": frame[0],
                "y": frame[1],
                "reasons": [{k: v for k, v in c.items() if k != "frame"}],
            })
        else:
            target["reasons"].append({k: v for k, v in c.items() if k != "frame"})
    for i, s in enumerate(selected, 1):
        s["name"] = f"key_{i:02d}_{s['category']}"
        s["x"] = round(s["x"], 3)
        s["y"] = round(s["y"], 3)
        for r in s["reasons"]:
            r["x"] = round(r["x"], 3)
            r["y"] = round(r["y"], 3)
    return selected


def select(sections, cv5=None, era=0):
    if "DIM " not in sections or len(sections["DIM "]) < 4:
        raise ValueError("map has no valid DIM section")
    W, H = struct.unpack_from("<HH", sections["DIM "])
    if not (1 <= W <= 256 and 1 <= H <= 256):
        raise ValueError(f"invalid map size {W}x{H}")
    notes = []
    candidates = []

    def add(category, label, x, y, reason, **extra):
        x = max(0.0, min(W - 0.03125, float(x)))
        y = max(0.0, min(H - 0.03125, float(y)))
        candidates.append(dict(category=category, label=label, x=x, y=y, reason=reason, **extra))

    for key, size in (("UNIT", 36), ("MRGN", 20), ("TRIG", 2400), ("DD2 ", 8)):
        if len(sections.get(key, b"")) % size:
            raise ValueError(f"map section {key.strip()} has an incomplete record")

    units = []
    data = sections.get("UNIT", b"")
    for i in range(0, len(data), 36):
        px, py, uid = struct.unpack_from("<HHH", data, i + 4)
        units.append(dict(x=px / 32, y=py / 32, id=uid, owner=data[i + 16]))

    starts = [u for u in units if u["id"] == START]
    for u in starts:
        add("start", f"Start location, player {u['owner'] + 1}", u["x"], u["y"],
            f"Start location of player {u['owner'] + 1}.")
    if not starts:
        notes.append("No start location units found; preplaced resource depots are used to identify bases.")

    halls = [u for u in units if u["id"] in HALLS and u["owner"] != 11]
    for u in halls:
        if not any(math.hypot(u["x"] - s["x"], u["y"] - s["y"]) <= 8 for s in starts):
            add("base", f"Resource depot, player {u['owner'] + 1}", u["x"], u["y"],
                f"Preplaced resource depot of player {u['owner'] + 1}, away from a start location.")

    resources = [u for u in units if u["id"] in MINERALS | GAS]
    remaining = set(range(len(resources)))
    clusters = []
    while remaining:
        first = min(remaining)
        remaining.remove(first)
        stack, group = [first], [first]
        while stack:
            a = resources[stack.pop()]
            for j in sorted(remaining):
                b = resources[j]
                if math.hypot(a["x"] - b["x"], a["y"] - b["y"]) <= 7:
                    remaining.remove(j)
                    stack.append(j)
                    group.append(j)
        clusters.append([resources[j] for j in group])

    # Join a geyser to the nearest mineral cluster when both belong to the same expansion.
    def center(group):
        return (sum(u["x"] for u in group) / len(group), sum(u["y"] for u in group) / len(group))

    for gas_group in list(clusters):
        if not all(u["id"] in GAS for u in gas_group) or gas_group not in clusters:
            continue
        gx, gy = center(gas_group)
        options = []
        for other in clusters:
            if other is gas_group or not any(u["id"] in MINERALS for u in other):
                continue
            ox, oy = center(other)
            distance = math.hypot(gx - ox, gy - oy)
            nearest = min(math.hypot(a["x"] - b["x"], a["y"] - b["y"]) for a in gas_group for b in other)
            if distance <= 14 and nearest <= 12:
                options.append((nearest, distance, len(options), other))
        if options:
            options.sort(key=lambda o: o[:3])
            options[0][3].extend(gas_group)
            clusters.remove(gas_group)

    bases = starts + halls
    for n, group in enumerate(clusters, 1):
        mx = sum(u["x"] for u in group) / len(group)
        my = sum(u["y"] for u in group) / len(group)
        minerals = sum(u["id"] in MINERALS for u in group)
        gas = len(group) - minerals
        nearby = [b for b in bases if math.hypot(b["x"] - mx, b["y"] - my) <= 12]
        prefix = "Main-base resource cluster" if any(b in starts for b in nearby) else (
            "Resource cluster beside a resource depot" if nearby else "Expansion resource cluster")
        x, y = mx, my
        if nearby:
            b = min(nearby, key=lambda b: math.hypot(b["x"] - mx, b["y"] - my))
            # Keep the whole distance between the depot and its resources in view.
            x, y = (mx + b["x"]) / 2, (my + b["y"]) / 2
            near_existing = [c for c in candidates if c["category"] in ("start", "base")
                             and c["x"] == b["x"] and c["y"] == b["y"]]
            if near_existing:
                # Merge directly with the base that owns this framing.
                c = near_existing[0]
                if abs(x - c["x"]) <= 6 and abs(y - c["y"]) <= 4.5:
                    c["frame"] = [x, y]
        label = f"Resource cluster {n}"
        add("resources", label, x, y,
            f"{prefix}: {minerals} mineral field(s) and {gas} geyser(s) or gas building(s).")

    terrain = sections.get("MTXM") or sections.get("TILE") or b""
    ramps_found = 0
    chokes_found = 0
    if cv5 is None:
        notes.append("Ramps and terrain chokepoints skipped: no CV5 tileset data is available. "
                     "Install the tileset files or add manual --crop views.")
    elif len(terrain) < W * H * 2:
        notes.append("Ramps and terrain chokepoints skipped: the map has no complete terrain tile section.")
    else:
        tiles = struct.unpack(f"<{W * H}H", terrain[:W * H * 2])
        groups = {}
        non_ramps = set()
        context = ROOT / "data" / "bw" / f"ramp_context_{TILESETS[era]}.json"
        if context.is_file():
            ctx = json.loads(context.read_text(encoding="utf8"))
            non_ramps = {int(k) for k, v in ctx.get("ramps", {}).items() if len(v.get("ring", [])) < 24}
        for g in set(t >> 4 for t in tiles):
            o = g * 52
            if o + 18 <= len(cv5):
                typ, flags, _, _, _, _, did, dw, dh = struct.unpack_from("<9H", cv5, o)
                groups[g] = (typ, flags, did, dw, dh)

        walk = [[False] * W for _ in range(H)]
        height = [[0] * W for _ in range(H)]
        ramp = [[False] * W for _ in range(H)]
        for i, t in enumerate(tiles):
            x, y = i % W, i // W
            typ, flags, did, dw, dh = groups.get(t >> 4, (0, 4, 0, 0, 0))
            walk[y][x] = not bool(flags & 4)
            height[y][x] = 2 if flags & 0x400 else (1 if flags & 0x200 else 0)
            ramp[y][x] = typ == 1 and bool(did) and dw >= 4 and dh >= 3 and did not in non_ramps

        for group in components(ramp):
            changes = 0
            for x, y in group:
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= nx < W and 0 <= ny < H and walk[y][x] and walk[ny][nx] and height[y][x] != height[ny][nx]:
                        changes += 1
            if changes and sum(walk[y][x] for x, y in group) >= 6:
                x, y = representative(group)
                ramps_found += 1
                add("ramp", f"Ramp {ramps_found}", x, y,
                    "Walkable ramp doodad tiles connecting different terrain elevations.")

        # Additional doodad layer: DD2 stores doodad IDs and pixel coordinates.
        catalog = {}
        dd = sections.get("DD2 ", b"")
        if dd:
            for o in range(0, len(cv5) - 51, 52):
                typ, _, _, _, _, _, did, dw, dh = struct.unpack_from("<9H", cv5, o)
                if typ == 1 and did and did not in catalog:
                    catalog[did] = (dw, dh)
        for i in range(0, len(dd), 8):
            did, px, py, owner, flags = struct.unpack_from("<HHHBB", dd, i)
            dw, dh = catalog.get(did, (0, 0))
            if flags & 0x80 or did in non_ramps or dw < 4 or dh < 3:
                continue
            cx, cy = px // 32, py // 32
            levels = {
                height[y][x]
                for y in range(max(0, cy - dh // 2), min(H, cy + dh // 2 + 1))
                for x in range(max(0, cx - dw // 2), min(W, cx + dw // 2 + 1))
                if walk[y][x]
            }
            duplicate = any(c["category"] == "ramp" and abs(c["x"] - px / 32) <= 2
                            and abs(c["y"] - py / 32) <= 2 for c in candidates)
            if len(levels) > 1 and not duplicate:
                ramps_found += 1
                add("ramp", f"Ramp {ramps_found}", px / 32, py / 32,
                    "Ramp-sized doodad in the additional doodad layer, spanning different terrain elevations.")

        # Narrow passages: a short walkable run bounded by unwalkable terrain on both sides,
        # with open ground in the perpendicular direction.
        mask = [[False] * W for _ in range(H)]
        widths = {}
        for axis in (0, 1):
            outer, inner = (H, W) if axis == 0 else (W, H)
            for a in range(outer):
                b = 0
                while b < inner:
                    x, y = (b, a) if axis == 0 else (a, b)
                    if not walk[y][x]:
                        b += 1
                        continue
                    begin = b
                    while b < inner:
                        x, y = (b, a) if axis == 0 else (a, b)
                        if not walk[y][x]:
                            break
                        b += 1
                    width = b - begin
                    if begin == 0 or b == inner or not 2 <= width <= 8:
                        continue
                    mid = begin + width // 2
                    for c in range(max(begin, mid - 1), min(b, mid + 2)):
                        x, y = (c, a) if axis == 0 else (a, c)
                        # Require passage to continue on both sides perpendicular to the narrow run.
                        dx, dy = (0, 1) if axis == 0 else (1, 0)
                        before = sum(
                            0 <= x - dx * k < W and 0 <= y - dy * k < H and walk[y - dy * k][x - dx * k]
                            for k in (1, 2, 3))
                        after = sum(
                            0 <= x + dx * k < W and 0 <= y + dy * k < H and walk[y + dy * k][x + dx * k]
                            for k in (1, 2, 3))
                        if before == 3 and after == 3:
                            mask[y][x] = True
                            widths[(x, y)] = min(width, widths.get((x, y), width))

        choke_groups = []
        anchors = [(c["x"], c["y"]) for c in candidates if c["category"] in ("start", "base", "resources")]
        for group in components(mask):
            if len(group) < 6:
                continue
            x, y = representative(group)
            if any(abs(x - c["x"]) <= 6 and abs(y - c["y"]) <= 4.5
                   for c in candidates if c["category"] == "ramp"):
                continue
            distance = min((math.hypot(x - a, y - b) for a, b in anchors), default=0)
            choke_groups.append((distance, y, x, len(group)))
        choke_groups.sort()
        kept = []
        for distance, y, x, size in choke_groups:
            if any(abs(x - a) <= 10 and abs(y - b) <= 7.5 for a, b in kept):
                continue
            kept.append((x, y))
            if chokes_found >= 6:
                continue
            chokes_found += 1
            add("choke", f"Chokepoint {chokes_found}", x, y,
                "Narrow passage of at most 8 walkable tiles between unwalkable terrain, selected near bases and resources.")
        if len(kept) > 6:
            notes.append(f"Found {len(kept)} separate chokepoint candidates; the 6 nearest to bases and resources "
                         "were selected. Add manual --crop views for any others.")
        if not ramps_found:
            notes.append("No ramp doodad tiles connecting different elevations were found.")
        if not chokes_found:
            notes.append("No separate narrow chokepoint was found outside the selected ramps.")

    strs = strings(sections)
    refs = {}

    def ref(loc, trigger, usage):
        if loc:
            refs.setdefault(loc, {}).setdefault(usage, set()).add(trigger)

    triggers = sections.get("TRIG", b"")
    for i in range(0, len(triggers), 2400):
        tr = triggers[i:i + 2400]
        number = i // 2400 + 1
        disabled = bool(struct.unpack_from("<I", tr, 2368)[0] & 8)
        suffix = " (disabled trigger)" if disabled else ""
        for k in range(16):
            o = k * 20
            typ = tr[o + 15]
            if typ == 0:
                break
            if typ in CONDITIONS and not tr[o + 17] & 2:
                ref(struct.unpack_from("<I", tr, o)[0], number, CONDITIONS[typ] + suffix)
        for k in range(64):
            o = 320 + k * 32
            typ = tr[o + 26]
            if typ == 0:
                break
            if typ not in ACTIONS or tr[o + 28] & 2:
                continue
            ref(struct.unpack_from("<I", tr, o)[0], number, ACTIONS[typ] + suffix)
            if typ in (38, 39, 46):
                dest = struct.unpack_from("<I", tr, o + 20)[0]
                ref(dest, number, ACTIONS[typ] + " destination" + suffix)

    locations = sections.get("MRGN", b"")
    unnamed = 0
    for i in range(0, len(locations), 20):
        lid = i // 20 + 1
        if lid not in refs:
            continue
        left, top, right, bottom, sid, _ = struct.unpack_from("<4I2H", locations, i)
        name = strs[sid] if 0 < sid < len(strs) else ""
        if not name:
            unnamed += 1
            continue
        if lid == 64 and name.lower() == "anywhere":
            notes.append("Skipped trigger location 64 (Anywhere): it covers the whole map.")
            continue
        x0, x1 = sorted((max(0, min(W, left / 32)), max(0, min(W, right / 32))))
        y0, y1 = sorted((max(0, min(H, top / 32)), max(0, min(H, bottom / 32))))
        if (x1 - x0) * (y1 - y0) >= 0.8 * W * H:
            notes.append(f"Skipped trigger location {lid} ({name}): it covers at least 80% of the map.")
            continue
        usage = "; ".join(
            f"{u} (trigger{'s' if len(ts) != 1 else ''} {', '.join(map(str, sorted(ts)[:5]))}"
            + (f", +{len(ts) - 5} more" if len(ts) > 5 else "") + ")"
            for u, ts in sorted(refs[lid].items()))
        reason = f"Named location {lid} ({name}) referenced by {usage}."
        if x1 - x0 > 20 or y1 - y0 > 15:
            reason += " The location is larger than one crop; inspect its other parts on the full map."
        add("trigger", name, (x0 + x1) / 2, (y0 + y1) / 2, reason,
            location_id=lid, bounds=[x0, y0, x1, y1])
    if unnamed:
        notes.append(f"Skipped {unnamed} unnamed trigger location(s); only named trigger locations are selected.")

    selected = merge(candidates, (W, H))
    if not selected:
        notes.append("No key locations were found in this map.")
    return dict(map_size=[W, H], crops=selected, notes=notes,
                candidate_count=len(candidates))


def markdown(index):
    def esc(value):
        return str(value).replace("|", "\\|").replace("\n", " ")

    lines = [
        f"# Key-location terrain review: {index['map']}",
        "",
        "Coordinates are tiles from the top-left corner. Each crop is 640×480 pixels.",
        "Static renders are not in-game proof. Review every crop and the full map before delivery.",
        "",
        f"Full map: [{index['full_image']}]({index['full_image']})",
        "",
        "| Crop | Centre | Selected because |",
        "|---|---|---|",
    ]
    for c in index["crops"]:
        link = f"[{c['file']}]({c['file']})"
        reasons = " ".join(r["reason"] for r in c["reasons"])
        lines.append(f"| {link} | {c['x']:g}, {c['y']:g} | {esc(reasons)} |")
    if index["notes"]:
        lines += ["", "## Notes", ""] + [f"- {n}" for n in index["notes"]]
    return "\n".join(lines) + "\n"
