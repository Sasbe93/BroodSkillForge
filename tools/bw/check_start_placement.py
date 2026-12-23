#!/usr/bin/env python3
"""start_placement: verifies start supply headroom, pre-placed unit/exit clearance, trigger ground spawn locations,
opening-dialogue pause freedom, and recurring speaking hero survival.
   python3 tools/bw/check_start_placement.py MAP.scx [...]      (exit 1 on FAIL)

Rules:
  supply_headroom   FAIL: for each human player starting with a town hall or production building, starting supply
                    cap must sit at least 4 above used supply (cap >= used + 4); WARN if cap > used + 24.
                    Exemption: 'SUPPLY_HEADROOM_OK: <reason>' (4+ words).
  start_placement   FAIL: pre-placed ground units must not overlap a building footprint or sit on unwalkable terrain.
                    Exemption: 'START_PLACEMENT_OK: <x,y> :: <reason>'.
  production_exits  FAIL: pre-placed production buildings must have at least 2 free walkable perimeter exit tiles.
                    Exemption: 'EXIT_BLOCKED_OK: <x,y> :: <reason>'.
  spawn_placement   FAIL: every static Create Unit (action 44/45) location for ground units must have enough free
                    walkable tiles (not unwalkable terrain, buildings, minerals or geysers) for its largest spawn.
                    Exemption: 'SPAWN_PLACEMENT_OK: <loc> :: <reason>'.
  opening_pause     FAIL: opening dialogue triggers (Always or Elapsed Time <= 60 s with Transmission/Display Text)
                    must not call Pause Game (action 5). Exemption: 'OPENING_PAUSE_OK: <reason>'.
  speaker_survival  WARN: recurring speaking human/rescuable heroes (>=2 transmission lines) should be checked by a
                    survival/defeat trigger (Deaths/Command/Bring) or declared 'SPEAKER_SURVIVAL_OK: <name> :: <reason>'.
"""
import json
import math
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [HERE, os.path.join(ROOT, 'tools', 'lib'), os.path.join(ROOT, 'tools', 'lib', 'bw')]

import design_brief as DB
import sclib

IDS = {int(k): v for k, v in json.load(open(os.path.join(ROOT, 'data', 'bw', 'bw_unit_ids.json'))).items()}
HERO_T = {k for k, v in IDS.items() if v.startswith('Hero_')}
AIR = {8, 9, 11, 12, 42, 43, 44, 45, 47, 58, 60, 62, 69, 70, 71, 72, 84,
       17, 21, 22, 27, 28, 29, 55, 56, 57, 80, 81, 82, 86, 88, 98, 99}
SKIP_GROUND = {101, 176, 177, 178, 188, 214, 215, 216, 217, 218, 219, 220, 221, 222, 223, 224, 225, 226, 227, 228}
CRITTERS = {89, 90, 93, 94, 95, 96}
PRODUCTION = {106, 111, 113, 114, 131, 132, 133, 154, 155, 160, 167}
MINERALS_GEYSER = {176, 177, 178, 188}

SUPPLY_CAP = {106: 10, 109: 8, 154: 9, 156: 8, 131: 1, 132: 1, 133: 1, 42: 8}
SUPPLY_USED = {
    0: 1, 1: 1, 2: 2, 3: 2, 5: 2, 7: 1, 8: 2, 9: 2, 11: 2, 12: 6, 32: 1, 34: 1, 58: 2,
    37: 0.5, 38: 1, 39: 4, 41: 1, 43: 2, 44: 2, 45: 2, 46: 2, 47: 0.5, 62: 2, 103: 2,
    60: 2, 61: 2, 64: 1, 65: 2, 66: 2, 67: 2, 68: 4, 69: 2, 70: 3, 71: 4, 72: 6, 83: 4, 84: 1,
}
OK_WORD = re.compile(r"[A-Za-z][\w'-]+")


def _read_sections(path):
    if path.lower().endswith('.chk'):
        d = open(path, 'rb').read()
    else:
        d = bytes(sclib.mpqapi.MPQ.open(path).extract_file('staredit\\scenario.chk'))
    S = {}
    i = 0
    while i + 8 <= len(d):
        k = d[i:i + 4].decode('latin1', errors='replace')
        n = struct.unpack_from('<I', d, i + 4)[0]
        if i + 8 + n > len(d):
            break
        body = d[i + 8:i + 8 + n]
        S[k] = S[k] + body if k in S and k in ('UNIT', 'TRIG') else S.setdefault(k, body)
        i += 8 + n
    return S


def _strings(S):
    st = S.get('STRx') or S.get('STR ', b'')
    if not st:
        return {}
    wide = 'STRx' in S
    c = struct.unpack_from('<I' if wide else '<H', st)[0]
    w = 4 if wide else 2
    out = {}
    for i in range(c):
        o = struct.unpack_from('<I' if wide else '<H', st, w + i * w)[0]
        if o < len(st):
            out[i + 1] = st[o:].split(b'\0')[0].decode('utf-8', 'replace')
    return out


def _custom_names(S, STR):
    u = S.get('UNIx') or S.get('UNIS')
    if not u:
        return {}
    n = 228
    off = n + n * 4 + n * 2 + n + n * 2 + n * 2 + n * 2
    out = {}
    for t in range(n):
        if t < len(u) and u[t] == 0 and off + t * 2 + 2 <= len(u):
            sid = struct.unpack_from('<H', u, off + t * 2)[0]
            if sid and STR.get(sid):
                out[t] = STR[sid].strip()
    return out


def _note_text(path):
    return '\n'.join(open(f, encoding='utf8', errors='replace').read() for f in DB.select_map_notes(path))


def _has_reason(text, key):
    m = re.search(key + r':\s*([^\n]+)', text or '', re.I)
    return bool(m and len(OK_WORD.findall(m.group(1))) >= 4 and '<' not in m.group(1))


def _coord_ok(text, key, tx, ty):
    for m in re.finditer(key + r':\s*(\d+)\s*,\s*(\d+)\s*::\s*([^\n]+)', text or '', re.I):
        if len(OK_WORD.findall(m.group(3))) >= 4 and '<' not in m.group(3):
            if math.hypot(tx - int(m.group(1)), ty - int(m.group(2))) <= 3.0:
                return True
    return False


def _named_ok(text, key, target):
    tl = (target or '').strip().lower()
    for m in re.finditer(key + r':\s*([^:\n]+?)\s*::\s*([^\n]+)', text or '', re.I):
        if len(OK_WORD.findall(m.group(2))) >= 4 and '<' not in m.group(2):
            k = m.group(1).strip().lower()
            if k in ('*', 'all') or k == tl or (k and k in tl):
                return True
    return False


def _walk_grid(S, W, H):
    ts = struct.unpack('<H', S['ERA '][:2])[0] & 7 if 'ERA ' in S else 0
    cv5_path = os.path.join(sclib.TOOLS, 'tileset', f'{sclib.TSNAMES[ts]}.cv5')
    if not os.path.isfile(cv5_path) or 'MTXM' not in S:
        return None
    cv5 = open(cv5_path, 'rb').read()
    mtxm = S['MTXM']
    if len(mtxm) < W * H * 2:
        return None
    walk = [[True] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            tid = struct.unpack_from('<H', mtxm, (y * W + x) * 2)[0]
            off = (tid >> 4) * 52 + 2
            if off + 2 <= len(cv5):
                f = struct.unpack_from('<H', cv5, off)[0]
                if ts == 2 and (f & 0x80) and not (f & 0x01):
                    f |= 0x0004
                if f & 4:
                    walk[y][x] = False
    return walk


def _bsize(uid):
    if uid in sclib.BUILDSIZE:
        return sclib.BUILDSIZE[uid]
    if uid in (176, 177, 178):
        return (2, 1)
    if uid == 188:
        return (4, 2)
    if 106 <= uid <= 202:
        return (3, 2)
    return None


def _building_tiles(u):
    sz = _bsize(u['id'])
    if not sz:
        return set()
    w, h = sz
    x0 = (u['x'] - w * 16) // 32
    y0 = (u['y'] - h * 16) // 32
    return {(x0 + dx, y0 + dy) for dx in range(w) for dy in range(h)}


def run(path):
    S = _read_sections(path)
    W, H = struct.unpack('<HH', S['DIM '][:4])
    ownr = S['OWNR']
    STR = _strings(S)
    cnames = _custom_names(S, STR)
    nt = _note_text(path)
    walk = _walk_grid(S, W, H)

    U = S.get('UNIT', b'')
    units = []
    for i in range(0, len(U) - len(U) % 36, 36):
        x, y, uid = struct.unpack_from('<HHH', U, i + 4)
        units.append({'x': x, 'y': y, 'tx': x // 32, 'ty': y // 32, 'id': uid, 'o': U[i + 16]})

    M = S.get('MRGN', b'')
    locs = {}
    for idx in range(len(M) // 20):
        x1, y1, x2, y2, sid = struct.unpack_from('<IIIIH', M, idx * 20)
        if x1 or y1 or x2 or y2:
            locs[idx + 1] = (x1, y1, x2, y2, STR.get(sid, f'loc#{idx+1}'))

    T = S.get('TRIG', b'')
    trigs = []
    for i in range(0, len(T) - len(T) % 2400, 2400):
        r = T[i:i + 2400]
        conds = [r[k * 20:k * 20 + 20] for k in range(16) if r[k * 20 + 15]]
        acts = [r[320 + k * 32:352 + k * 32] for k in range(64) if r[320 + k * 32 + 26]]
        players = [p for p in range(8) if r[2372 + p]]
        trigs.append((conds, acts, players))

    out = []
    hum = [p for p in range(8) if ownr[p] == 6]
    active = {p for p in range(8) if ownr[p] in (5, 6)}

    # 1. supply_headroom
    always_created = {p: [] for p in hum}
    for conds, acts, _ in trigs:
        if all(c[15] == 22 for c in conds):  # Always-only start trigger
            for a in acts:
                if a[26] in (11, 44):
                    pl = struct.unpack_from('<I', a, 16)[0]
                    uid = struct.unpack_from('<H', a, 24)[0]
                    cnt = a[27] or 1
                    if pl in always_created:
                        always_created[pl].extend([uid] * cnt)
    sup_fails, sup_warns, sup_info = [], [], []
    for p in hum:
        pu = [u['id'] for u in units if u['o'] == p] + always_created[p]
        if not any(uid in PRODUCTION for uid in pu):
            continue
        cap = sum(SUPPLY_CAP.get(uid, 0) for uid in pu)
        used = sum(SUPPLY_USED.get(uid, 0) for uid in pu)
        head = cap - used
        sup_info.append(f'P{p+1} {used:g}/{cap:g} (headroom {head:+g})')
        if not _has_reason(nt, 'SUPPLY_HEADROOM_OK'):
            if head < 4:
                sup_fails.append(f'P{p+1} starts with supply {used:g}/{cap:g} (headroom {head:+g} < +4; need cap >= used + 4 or SUPPLY_HEADROOM_OK: <reason>)')
            elif head > 24:
                sup_warns.append(f'P{p+1} starts with excess supply headroom {used:g}/{cap:g} (headroom {head:+g} > +24; trim prebuilt supply or add SUPPLY_HEADROOM_OK: <reason>)')
    if sup_fails:
        out.append('FAIL supply_headroom: ' + '; '.join(sup_fails))
    elif sup_warns:
        out.append('WARN supply_headroom: ' + '; '.join(sup_warns))
    else:
        out.append('OK   supply_headroom: ' + (', '.join(sup_info) if sup_info else 'no base-building human start'))

    # Precompute building & resource footprints
    b_tiles = {}  # (tx, ty) -> list of unit dicts
    for u in units:
        if u['id'] in SKIP_GROUND and u['id'] not in MINERALS_GEYSER:
            continue
        tiles = _building_tiles(u)
        for txy in tiles:
            b_tiles.setdefault(txy, []).append(u)

    # 2. start_placement (pre-placed ground units vs building footprints & unwalkable terrain)
    sp_fails = []
    for u in units:
        uid = u['id']
        if uid in AIR or uid in SKIP_GROUND or uid in CRITTERS or _bsize(uid) is not None:
            continue
        tx, ty = u['tx'], u['ty']
        if _coord_ok(nt, 'START_PLACEMENT_OK', tx, ty):
            continue
        nm = cnames.get(uid, IDS.get(uid, str(uid)))
        hit = [b for b in b_tiles.get((tx, ty), []) if b['id'] not in MINERALS_GEYSER]
        if hit:
            bnm = IDS.get(hit[0]['id'], str(hit[0]['id']))
            sp_fails.append(f'P{u["o"]+1} {nm} at ({tx},{ty}) overlaps {bnm} footprint')
        elif walk is not None and 0 <= tx < W and 0 <= ty < H and not walk[ty][tx]:
            sp_fails.append(f'P{u["o"]+1} {nm} at ({tx},{ty}) stands on unwalkable terrain')
    if sp_fails:
        out.append(f'FAIL start_placement: {len(sp_fails)} pre-placed ground unit(s) blocked: ' + '; '.join(sp_fails[:6]))
    else:
        out.append('OK   start_placement: all pre-placed ground units stand on clear walkable ground')

    # 3. production_exits
    ex_fails = []
    prod_cnt = 0
    for u in units:
        if u['id'] not in PRODUCTION or u['o'] not in active:
            continue
        prod_cnt += 1
        sz = _bsize(u['id'])
        w, h = sz
        x0 = (u['x'] - w * 16) // 32
        y0 = (u['y'] - h * 16) // 32
        if _coord_ok(nt, 'EXIT_BLOCKED_OK', x0, y0):
            continue
        free_ring = 0
        for dy in range(-1, h + 1):
            for dx in range(-1, w + 1):
                if 0 <= dx < w and 0 <= dy < h:
                    continue
                rx, ry = x0 + dx, y0 + dy
                if not (0 <= rx < W and 0 <= ry < H):
                    continue
                if walk is not None and not walk[ry][rx]:
                    continue
                if (rx, ry) in b_tiles:
                    continue
                free_ring += 1
        if free_ring < 2:
            nm = IDS.get(u['id'], str(u['id']))
            ex_fails.append(f'P{u["o"]+1} {nm} at ({x0},{y0}) has only {free_ring} free walkable exit tile(s)')
    if ex_fails:
        out.append(f'FAIL production_exits: {len(ex_fails)} production building(s) blocked: ' + '; '.join(ex_fails[:6]))
    else:
        out.append(f'OK   production_exits: {prod_cnt} production building(s) checked, all have clear walkable exits')

    # 4. spawn_placement (static Create Unit ground spawn locations)
    moved_locs = set()
    for _, acts, _ in trigs:
        for a in acts:
            if a[26] == 38:  # Move Location
                moved_locs.add(struct.unpack_from('<I', a, 20)[0])
    spawn_max = {}  # loc_id -> (max_count, sample_unit_name)
    for _, acts, _ in trigs:
        per_loc = {}
        for a in acts:
            if a[26] in (11, 44):
                lid = struct.unpack_from('<I', a, 0)[0]
                uid = struct.unpack_from('<H', a, 24)[0]
                cnt = a[27] or 1
                if lid == 64 or lid in moved_locs or lid not in locs:
                    continue
                if uid in AIR or uid in SKIP_GROUND or _bsize(uid) is not None:
                    continue
                per_loc[lid] = (per_loc.get(lid, (0, ''))[0] + cnt, IDS.get(uid, str(uid)))
        for lid, (cnt, unm) in per_loc.items():
            if cnt > spawn_max.get(lid, (0, ''))[0]:
                spawn_max[lid] = (cnt, unm)
    spawn_fails = []
    for lid, (cnt, unm) in sorted(spawn_max.items()):
        x1, y1, x2, y2, lname = locs[lid]
        if _named_ok(nt, 'SPAWN_PLACEMENT_OK', lname):
            continue
        tx1, ty1 = max(0, min(x1, x2) // 32), max(0, min(y1, y2) // 32)
        tx2, ty2 = min(W - 1, max(0, max(x1, x2) - 1) // 32), min(H - 1, max(0, max(y1, y2) - 1) // 32)
        if tx2 < tx1: tx2 = tx1
        if ty2 < ty1: ty2 = ty1
        free_tiles = 0
        blocked_res = 0
        unwalk_tiles = 0
        total_tiles = 0
        for ty in range(ty1, ty2 + 1):
            for tx in range(tx1, tx2 + 1):
                total_tiles += 1
                if walk is not None and not walk[ty][tx]:
                    unwalk_tiles += 1
                    continue
                if (tx, ty) in b_tiles:
                    if any(b['id'] in MINERALS_GEYSER for b in b_tiles[(tx, ty)]):
                        blocked_res += 1
                    continue
                free_tiles += 1
        need = min(cnt, 4) if cnt > 1 else 1
        if free_tiles < need:
            why = []
            if unwalk_tiles: why.append(f'{unwalk_tiles}/{total_tiles} unwalkable')
            if blocked_res: why.append(f'{blocked_res} mineral/geyser')
            spawn_fails.append(f"'{lname}' ({tx1},{ty1})..({tx2},{ty2}) spawns up to {cnt} ground unit(s) ({unm}) but has only {free_tiles} free tile(s) ({', '.join(why) or 'occupied by buildings'})")
    if spawn_fails:
        out.append(f'FAIL spawn_placement: {len(spawn_fails)} trigger ground spawn location(s) blocked: ' + '; '.join(spawn_fails[:6]))
    else:
        out.append(f'OK   spawn_placement: {len(spawn_max)} static ground Create Unit location(s) checked, all on clear walkable ground')

    # 5. opening_pause & speaker_survival
    pause_fails = []
    for ti, (conds, acts, _) in enumerate(trigs):
        is_open = all(c[15] == 22 for c in conds) or any(c[15] == 12 and struct.unpack_from('<I', c, 8)[0] <= 60 for c in conds)
        has_talk = any(a[26] in (7, 9) for a in acts)
        has_pause = any(a[26] == 5 for a in acts)
        if is_open and has_talk and has_pause and not _has_reason(nt, 'OPENING_PAUSE_OK'):
            pause_fails.append(f'trig{ti} calls Pause Game during opening dialogue')
    if pause_fails:
        out.append('FAIL opening_pause: ' + '; '.join(pause_fails[:4]) + ' (opening dialogue must run live without pausing)')
    else:
        out.append('OK   opening_pause: no Pause Game in opening dialogue triggers')

    # speaker_survival: recurring speaking human/rescuable heroes
    hum_resc = {p for p in range(8) if ownr[p] in (3, 6)}
    hero_cnt = {}
    for u in units:
        if u['o'] in hum_resc and u['id'] not in SKIP_GROUND:
            hero_cnt[(u['id'], u['o'])] = hero_cnt.get((u['id'], u['o']), 0) + 1
    placed_heroes = []
    for (uid, o), k in hero_cnt.items():
        if uid in HERO_T or (uid in cnames and uid < 106 and k == 1):
            placed_heroes.append((uid, o, cnames.get(uid, IDS.get(uid, str(uid)))))
    trans_texts = []
    for _, acts, _ in trigs:
        for a in acts:
            if a[26] == 7:
                sid = struct.unpack_from('<I', a, 4)[0]
                if sid in STR:
                    trans_texts.append(STR[sid])
    tracked_uids = set()
    for conds, _, _ in trigs:
        for c in conds:
            if c[15] in (2, 3, 4):  # Command, Bring, Deaths
                tracked_uids.add(struct.unpack_from('<H', c, 12)[0])
    surv_warns = []
    for uid, o, nm in placed_heroes:
        if _named_ok(nt, 'SPEAKER_SURVIVAL_OK', nm):
            continue
        short = nm.split()[-1] if len(nm.split()) > 1 else nm
        speaks = sum(1 for txt in trans_texts if re.search(rf'\b{re.escape(nm)}\b|\b{re.escape(short)}\b', txt, re.I))
        if speaks >= 2 and uid not in tracked_uids:
            surv_warns.append(f'{nm} (P{o+1}) speaks in {speaks} transmissions but has no survival/death trigger (add Defeat on death or SPEAKER_SURVIVAL_OK: {nm} :: <reason>)')
    if surv_warns:
        out.append('WARN speaker_survival: ' + '; '.join(surv_warns[:4]))
    else:
        out.append(f'OK   speaker_survival: {len(placed_heroes)} human/rescuable hero(es) checked')

    return out


if __name__ == '__main__':
    rc = 0
    for p in sys.argv[1:]:
        print('###', p)
        for l in run(p):
            print(l)
            if l.startswith('FAIL'):
                rc |= 1
    sys.exit(rc)
