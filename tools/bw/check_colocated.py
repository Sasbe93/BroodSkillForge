#!/usr/bin/env python3
"""colocated: catches stacked resources, buildings, or units sharing the same coordinates.
   python3 tools/bw/check_colocated.py MAP.scx|scenario.chk [...]      (exit 1 on FAIL)

Rules (UNIT section; skips Start Locations 214, Map Revealers 101, and effect-only players with no living units):
  colocated_resource  FAIL: two mineral fields (176-178) or two geysers/gas buildings (188/110/149/157), or a mineral
                      field and another resource/building, with overlapping BW footprints (mineral 2x1 tiles = 64x32 px, geyser/gas 4x2 tiles = 128x64 px). A gas building (110/149/157) sitting
                      on top of a Vespene Geyser (188) is expected and allowed.
  colocated_building  FAIL: two non-addon buildings within 32 px (1 tile), excluding a gas building on its geyser.
  colocated_unit      WARN: two non-building units of the same owner within 16 px (0.5 tile).

Exemption (design note): 'COLOCATED_OK: <x,y> :: <reason>' (4+ words) downgrades FAIL to WARN (coordinates in tiles).
"""
import math
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [HERE, os.path.join(ROOT, 'tools', 'lib', 'bw')]

import mission_model as MM

MINERALS = {176, 177, 178}
GEYSER = 188
GAS_BUILDINGS = {110, 149, 157}
RESOURCES = MINERALS | {GEYSER} | GAS_BUILDINGS
ADDONS = {107, 108, 115, 117, 118, 120}
SKIP_UNITS = {101, 214, 215, 216, 217, 218, 219, 220, 221}
OK_WORD = re.compile(r"[A-Za-z][\w'-]+")


def read_chk_sections(path):
    data = open(path, 'rb').read() if path.lower().endswith('.chk') else None
    if data is None:
        import sclib
        return sclib.read_sections(path) if hasattr(sclib, 'read_sections') else _read_mpq_chk(path)
    return _parse_sections(data)


def _read_mpq_chk(path):
    import sclib
    m = sclib.mpqapi.MPQ.open(path)
    return _parse_sections(bytes(m.extract_file('staredit\\scenario.chk')))


def _parse_sections(d):
    s = {}
    i = 0
    while i + 8 <= len(d):
        k = d[i:i + 4].decode('latin1', errors='replace')
        n = struct.unpack_from('<I', d, i + 4)[0]
        body = d[i + 8:i + 8 + n]
        s[k] = s[k] + body if k in s and k in ('UNIT', 'TRIG') else s.setdefault(k, body)
        i += 8 + n
    return s


def load_ok_coords(text):
    out = []
    for m in re.finditer(r'COLOCATED_OK:\s*(\d+)\s*,\s*(\d+)\s*::\s*([^\n]+)', text or '', re.I):
        if len(OK_WORD.findall(m.group(3))) >= 4 and '<' not in m.group(3):
            out.append((int(m.group(1)), int(m.group(2)), m.group(3).strip()))
    return out


def is_exempt(ok_list, tx, ty):
    for ox, oy, why in ok_list:
        if math.hypot(tx - ox, ty - oy) <= 3.0:
            return why
    return None


def parse_units(S):
    U = S.get('UNIT', b'')
    out = []
    for k in range(len(U) // 36):
        o = k * 36
        x, y, uid = struct.unpack_from('<HHH', U, o + 4)
        owner = U[o + 16]
        state = struct.unpack_from('<H', U, o + 26)[0]
        if uid in SKIP_UNITS:
            continue
        out.append((x, y, uid, owner, state))
    return out


def is_gas_on_geyser(a, b):
    return (a[2] in GAS_BUILDINGS and b[2] == GEYSER) or (b[2] in GAS_BUILDINGS and a[2] == GEYSER)


def run(path, notes=None):
    try:
        S = read_chk_sections(path)
    except Exception as e:
        return [f'FAIL colocated: cannot read {path}: {e}']
    if notes is None:
        notes = '' if path.lower().endswith('.chk') else MM.notes_text(path)
    ok_list = load_ok_coords(notes)
    units = parse_units(S)
    fails, warns = [], []

    # Group slightly via simple sweep on x to keep O(n^2) fast even on huge maps
    units.sort(key=lambda u: u[0])
    seen_pairs = set()
    for i in range(len(units)):
        ax, ay, auid, ao, _ = units[i]
        a_res = auid in RESOURCES
        a_bld = MM.is_building(auid)
        for j in range(i + 1, len(units)):
            bx, by, buid, bo, _ = units[j]
            dx = bx - ax
            if dx > 128:
                break
            dy = abs(by - ay)
            d = math.hypot(dx, dy)
            if is_gas_on_geyser(units[i], units[j]):
                continue
            b_res = buid in RESOURCES
            b_bld = MM.is_building(buid)
            tx, ty = (ax + bx) / 64.0, (ay + by) / 64.0
            key = (auid, buid, round(tx), round(ty))
            if key in seen_pairs:
                continue
            # Exact BW footprint overlap: mineral fields are 2x1 tiles (64x32 px), geysers/gas are 4x2 tiles (128x64 px).
            res_overlap = False
            if a_res and b_res:
                aw, ah = (64, 32) if auid in MINERALS else (128, 64)
                bw, bh = (64, 32) if buid in MINERALS else (128, 64)
                res_overlap = dx < (aw + bw) / 2 and dy < (ah + bh) / 2
            if res_overlap:
                seen_pairs.add(key)
                msg = (f'colocated_resource: P{ao+1} {MM.uname(auid)} and P{bo+1} {MM.uname(buid)} '
                       f'at ({tx:.0f},{ty:.0f}) overlap ({dx}x{dy} px apart)')
                why = is_exempt(ok_list, tx, ty)
                (warns if why else fails).append(msg + (f' [COLOCATED_OK: {why}]' if why else ''))
            elif not (a_res and b_res) and a_bld and b_bld and d <= 32 and auid not in ADDONS and buid not in ADDONS:
                seen_pairs.add(key)
                msg = (f'colocated_building: P{ao+1} {MM.uname(auid)} and P{bo+1} {MM.uname(buid)} '
                       f'at ({tx:.0f},{ty:.0f}) are {d:.0f} px apart (limit >32 px)')
                why = is_exempt(ok_list, tx, ty)
                (warns if why else fails).append(msg + (f' [COLOCATED_OK: {why}]' if why else ''))
            elif not a_bld and not b_bld and not a_res and not b_res and ao == bo and d <= 16:
                seen_pairs.add(key)
                warns.append(f'colocated_unit: P{ao+1} {MM.uname(auid)} and {MM.uname(buid)} '
                             f'at ({tx:.0f},{ty:.0f}) are {d:.0f} px apart')

    out = [f'FAIL {f}' for f in fails] + [f'WARN {w}' for w in warns]
    if not fails:
        out.append(f'OK   colocated: {len(units)} unit(s)/resource(s) checked, 0 FAIL, {len(warns)} WARN')
    return out


if __name__ == '__main__':
    rc = 0
    for p in sys.argv[1:]:
        print('###', p)
        for line in run(p):
            print(line)
            if line.startswith('FAIL'):
                rc = 1
    sys.exit(rc)
