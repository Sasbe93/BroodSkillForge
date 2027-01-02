"""classic_placement (predelivery check 89): in a map whose own design note declares TERRAIN_VARIANT: classic (or valid),
every mineral field, geyser, building, unit and doodad has a valid editor footprint and resources can be mined.
   python3 tools/bw/check_classic_placement.py MAP.scx [...]      (exit 1 on FAIL; the CLI always runs the check)"""
import json
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [HERE, os.path.join(ROOT, 'tools', 'lib'), os.path.join(ROOT, 'tools', 'lib', 'bw'), os.path.join(ROOT, 'tools', 'ranked', 'bw')]

import sclib

MINERALS = {176, 177, 178}
GEYSER = 188
GAS = {110, 149, 157}
RESOURCES = MINERALS | {GEYSER}
HALLS = {106, 130, 131, 132, 133, 154}
# Markers and effects are not physical objects placed on the terrain.
MARKERS = {33, 101, 202, 214}
IDS = {int(k): v.replace('_', ' ') for k, v in json.load(open(os.path.join(ROOT, 'data', 'bw', 'bw_unit_ids.json'))).items()}
AIR = {8, 9, 11, 12, 17, 21, 22, 27, 28, 29, 42, 43, 44, 45, 47, 55, 56, 57, 58, 60, 62, 69, 70, 71, 72, 73, 80, 81, 82, 84, 86, 88, 98, 99}
ORTH = ((1, 0), (-1, 0), (0, 1), (0, -1))
TICK = chr(96)


def own_notes(path):
    """Only notes named for this map. A generic note counts only when it is the folder's only note."""
    ap = os.path.abspath(path)
    d = os.path.dirname(ap)
    base = os.path.splitext(os.path.basename(ap))[0].lower()
    exact = {('design_note_%s.md' % base), ('%s_design_note.md' % base)}
    files = sorted(os.listdir(d)) if os.path.isdir(d) else []
    chosen = [f for f in files if f.lower() in exact]
    if not chosen:
        design = [f for f in files if f.lower().startswith('design_note') and f.lower().endswith('.md')]
        maps = [f for f in files if f.lower().endswith(('.scx', '.scm', '.w3x', '.w3m', '.sc2map'))]
        if [f.lower() for f in design] == ['design_note.md'] and len(maps) <= 1:
            chosen = design
    return '\n'.join(open(os.path.join(d, f), encoding='utf-8-sig', errors='replace').read() for f in chosen)


def clean(note):
    return re.sub(r'<!--.*?-->', '', note or '', flags=re.S)


def entries(note, key):
    out = []
    pat = re.compile(r'^[ \t]*(?:[-*][ \t]+)?(?:\[[ xX]\][ \t]*)?' + TICK + '?' + re.escape(key) + TICK + '?[ \t]*:[ \t]*(.*?)[ \t]*\r?$', re.M)
    for m in pat.finditer(clean(note)):
        out.append(m.group(1).strip().strip(TICK).strip())
    return out


def is_classic(note):
    return any(v.split('::')[0].strip().strip(TICK + '*_ ').lower() in ('classic', 'valid') for v in entries(note, 'TERRAIN_VARIANT'))


def analyse(S):
    """Return a list of failure messages for the sections of one map."""
    import placecheck
    W, H = struct.unpack('<HH', S['DIM '][:4])
    ts = struct.unpack('<H', S['ERA '][:2])[0] & 7
    cat, cv5 = sclib.doodad_catalog_all(ts)
    mt = struct.unpack(f'<{W * H}H', S['MTXM'][:2 * W * H])
    B = placecheck.B

    def tile(x, y):
        if not (0 <= x < W and 0 <= y < H):
            return None
        t = mt[y * W + x]
        g = t >> 4
        if t == 0 or (g + 1) * 52 > len(cv5):
            return None
        typ, f = struct.unpack_from('<HH', cv5, g * 52)
        if ts == 2 and f & 0x80 and not f & 0x01:
            f |= 0x0004
        return typ, f

    F = []

    def fail(uid, x, y, msg):
        F.append('%s at tile (%d,%d): %s' % (uid if isinstance(uid, str) else IDS.get(uid, 'unit %d' % uid), x, y, msg))

    dood = {}
    dd = S.get('DD2 ', b'')
    if len(dd) % 8:
        F.append('DD2 doodad section has an incomplete record')
    for i in range(0, len(dd) - len(dd) % 8, 8):
        did, px, py, _own, disabled = struct.unpack_from('<HHHBB', dd, i)
        if disabled:
            continue
        c = cat.get(did)
        label = 'doodad %d' % did
        if not c:
            fail(label, px // 32, py // 32, 'not a doodad of tileset %s; place a doodad from this tileset' % sclib.TSNAMES[ts])
            continue
        w, h = c['w'], c['h']
        x0, y0 = px // 32 - w // 2, py // 32 - h // 2
        problems = []
        for r in range(h):
            for col in range(w):
                off = (c['g'] + r) * 52 + 20 + col * 2
                mg = struct.unpack_from('<H', cv5, off)[0] if off + 2 <= len(cv5) else 0
                if not mg:
                    continue
                x, y = x0 + col, y0 + r
                if tile(x, y) is None:
                    problems.append('tile (%d,%d) is outside the map or void' % (x, y))
                    continue
                got = mt[y * W + x]
                if got != (c['g'] + r) * 16 + col:
                    hg = struct.unpack_from('<9H', cv5, (got >> 4) * 52)
                    if not (hg[0] == 1 and hg[6] == did and (got & 15) == col):
                        problems.append('tile (%d,%d) does not show this doodad' % (x, y))
                if (x, y) in dood:
                    problems.append('overlaps doodad %d at tile (%d,%d)' % (dood[(x, y)], x, y))
                dood[(x, y)] = did
        if problems:
            fail(label, px // 32, py // 32, '; '.join(problems[:3]) + '; replace or move the doodad with Grid/Town placement')

    U = []
    raw = S.get('UNIT', b'')
    if len(raw) % 36:
        F.append('UNIT section has an incomplete record')
    for i in range(0, len(raw) - len(raw) % 36, 36):
        px, py, uid = struct.unpack_from('<HHH', raw, i + 4)
        U.append(dict(id=uid, x=px, y=py, o=raw[i + 16]))

    occ = {}
    for n, u in enumerate(U):
        uid = u['id']
        if uid not in B:
            continue
        w, h = B[uid]
        x0, y0 = u['x'] // 32 - w // 2, u['y'] // 32 - h // 2
        u.update(fp=(x0, y0, w, h), n=n)
        problems = []
        elev = set()
        left, top = 2 * u['x'] - 32 * w, 2 * u['y'] - 32 * h
        if left % 64 or top % 64:
            problems.append('footprint is not aligned to the tile grid')
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                t = tile(x, y)
                if t is None:
                    problems.append('tile (%d,%d) is outside the map or void' % (x, y))
                    continue
                typ, f = t
                if f & 0x0004:
                    problems.append('tile (%d,%d) is unwalkable (cliff, water or impassable terrain)' % (x, y))
                elif f & 0x0080 and not (ts == 2 and u['o'] != 0 and f & 0x0001 and uid not in RESOURCES):
                    problems.append('tile (%d,%d) is not buildable' % (x, y))
                if typ == 1 or (x, y) in dood:
                    problems.append('tile (%d,%d) is a doodad' % (x, y))
                elev.add(f & 0x0600)
                prev = occ.get((x, y))
                if prev is not None:
                    p = U[prev]
                    gas_pair = ({p['id'], uid} & {GEYSER}) and ({p['id'], uid} & GAS) and (p['x'], p['y']) == (u['x'], u['y'])
                    if not gas_pair:
                        problems.append('overlaps %s at tile (%d,%d)' % (IDS.get(p['id'], str(p['id'])), x, y))
                else:
                    occ[(x, y)] = n
        if len(elev) > 1:
            problems.append('footprint spans more than one elevation')
        if problems:
            hint = 'use mineral_plan, paint_back and res_base' if uid in RESOURCES else 'use Grid/Town placement'
            fail(uid, u['x'] // 32, u['y'] // 32, '; '.join(list(dict.fromkeys(problems))[:3]) + '; move it onto flat buildable ground: ' + hint)

    def ring(u, m=1, diagonal=True):
        x0, y0, w, h = u['fp']
        out = []
        for y in range(y0 - m, y0 + h + m):
            for x in range(x0 - m, x0 + w + m):
                if x0 <= x < x0 + w and y0 <= y < y0 + h:
                    continue
                if not diagonal and not (x0 <= x < x0 + w or y0 <= y < y0 + h):
                    continue
                out.append((x, y))
        return out

    def open_ground(x, y):
        t = tile(x, y)
        return t is not None and not t[1] & 4 and (x, y) not in occ

    # Mining and walking use the ground left free by buildings and resources.
    comp = {}
    cid = 0
    for y in range(H):
        for x in range(W):
            if (x, y) in comp or not open_ground(x, y):
                continue
            comp[(x, y)] = cid
            stack = [(x, y)]
            while stack:
                a, b = stack.pop()
                for dx, dy in ORTH:
                    p = (a + dx, b + dy)
                    if p not in comp and open_ground(*p):
                        comp[p] = cid
                        stack.append(p)
            cid += 1

    for u in U:
        uid = u['id']
        if uid in B or uid in MARKERS:
            continue
        x, y = u['x'] // 32, u['y'] // 32
        if not (0 <= x < W and 0 <= y < H):
            fail(uid, x, y, 'outside the map; move the unit inside the map')
        elif uid in AIR:
            continue
        elif tile(x, y) is None:
            fail(uid, x, y, 'stands on void terrain; move the unit to walkable ground')
        elif tile(x, y)[1] & 4:
            fail(uid, x, y, 'stands on unwalkable terrain (cliff, water or impassable doodad); move the unit to walkable ground')
        elif (x, y) in occ:
            fail(uid, x, y, 'stands inside %s; move the unit with Grid/Town placement' % IDS.get(U[occ[(x, y)]]['id'], 'a building'))

    def gap(a, b):
        ax, ay, aw, ah = a['fp']
        bx, by, bw, bh = b['fp']
        return max(bx - (ax + aw), ax - (bx + bw), by - (ay + ah), ay - (by + bh), 0)

    halls = [u for u in U if u['id'] in HALLS and 'fp' in u]
    for h in halls:
        bad = []
        for x, y in ring(h, 2):
            t = tile(x, y)
            if t is None or t[1] & 0x84 or t[0] == 1 or (x, y) in dood:
                bad.append((x, y))
        if bad:
            fail(h['id'], h['x'] // 32, h['y'] // 32, 'town hall needs a free 2-tile ring; blocked tiles %s; move the hall or clear the tiles' % bad[:4])

    for u in U:
        if u['id'] not in RESOURCES and u['id'] not in GAS:
            continue
        if u['id'] in GAS and any(v['id'] == GEYSER and (v['x'], v['y']) == (u['x'], u['y']) for v in U):
            continue
        access = {comp[p] for p in ring(u, 1, diagonal=False) if p in comp}
        near = [h for h in halls if abs(u['x'] - h['x']) <= 13 * 32 and abs(u['y'] - h['y']) <= 13 * 32]
        if u['id'] in GAS:
            near = [h for h in near if h['o'] == u['o']] or near
        minimum = 2 if u['id'] in MINERALS else 3
        for h in near:
            if gap(u, h) < minimum:
                fail(u['id'], u['x'] // 32, u['y'] // 32,
                     'only %d free tile(s) to the town hall at (%d,%d); keep at least %d' % (gap(u, h), h['x'] // 32, h['y'] // 32, minimum))
        if not access:
            fail(u['id'], u['x'] // 32, u['y'] // 32, 'no free walkable tile beside it; workers cannot reach and mine it')
        elif near:
            hx = [h for h in near if access & {comp[p] for p in ring(h, 1, diagonal=False) if p in comp}]
            if not hx:
                fail(u['id'], u['x'] // 32, u['y'] // 32,
                     'workers cannot walk between it and the nearby town hall; move the resource line or connect the ground with a ramp')
    return F


def report(F):
    if not F:
        return ['OK   classic_placement: resources, buildings, units and doodads have valid editor placements']
    return ['FAIL classic_placement: %s' % f for f in F]


def run(path):
    if not is_classic(own_notes(path)):
        return ['OK   classic_placement: not a classic editor variant; not applied']
    from scximport import chk_sections
    S, _ = chk_sections(path)
    return report(analyse(S))


if __name__ == '__main__':
    from scximport import chk_sections
    rc = 0
    for p in sys.argv[1:]:
        try:
            out = report(analyse(chk_sections(p)[0]))
        except Exception as e:
            out = ['FAIL classic_placement: %s: %s' % (type(e).__name__, e)]
        print('\n'.join(out))
        rc |= int(any(l.startswith('FAIL') for l in out))
    sys.exit(rc)
