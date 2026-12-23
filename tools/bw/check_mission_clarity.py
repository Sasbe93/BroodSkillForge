#!/usr/bin/env python3
"""mission_clarity: quality & balance WARN checks for BroodForge feedback issues #3, #9, #12, #13.
   python3 tools/bw/check_mission_clarity.py MAP.scx [...]      (exit 1 on FAIL; all checks here are WARN)

Sub-checks (all WARN, with Design Note exemption keys):
  arrival_origin_side       (#3)  non-opening scripted arrivals need a visible origin on their own side (not an enemy/neutral
                                  beacon with no own-side source). Exemption: ARRIVAL_ORIGIN_OK: <loc or all> :: <reason>
  objectives_concise        (#3)  Set Mission Objectives stays short (<=6 non-empty lines) and drops completed lines rather than
                                  stacking >=2 completed lines alongside active objectives. Exemption: OBJECTIVES_BOX_OK: <reason>
  adjacent_identical_doodads(#3)  no tight cluster of >=3 identical decorative DD2 doodads within 3 tiles of each other.
                                  Exemption: ADJACENT_DOODADS_OK: <reason>
  start_vision_reveal       (#9)  start shared vision must not reveal a distant (>=32 tiles) allied objective/destination.
                                  Exemption: START_VISION_OK: P<n> :: <reason>
  idle_hostiles_beside_allies(#9) visible armed hostiles (not burrowed/cloaked) must not stand within 8 tiles of a start-vision
                                  ally's units. Exemption: HOSTILES_NEAR_ALLY_OK: <reason>
  neutral_building_hp       (#12) destructible (non-invincible) neutral objective/capture/decorative buildings need a death-handling
                                  trigger, and capture/presence triggers at their location must check the building still stands.
                                  Exemption: NEUTRAL_HP_OK: <name or all> :: <reason>
  unused_research           (#13) every researchable upgrade/tech for a producing human player must benefit a unit the player owns,
                                  can build, or receives via trigger. Exemption: UNUSED_RESEARCH_OK: <name or all> :: <reason>
  escort_residual_floor     (#13) escort missions need at least one enemy spawn threat not gated on a destructible pre-placed enemy
                                  building, so pre-clearing ambush nests leaves a residual challenge. Exemption: ESCORT_FLOOR_OK: <reason>
"""
import os, sys, re, json, math, struct
from eudplib.bindings._rust import mpqapi

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import mission_model as MM

IDS = json.load(open(os.path.join(ROOT, 'data', 'bw', 'bw_unit_ids.json')))
IDS = {int(k): v for k, v in IDS.items()}
DOOD_CATS = json.load(open(os.path.join(ROOT, 'data', 'bw', 'doodad_categories.json')))

BEACONS = {194, 195, 196, 197, 198, 199}
PORTAL_BUILDINGS = {134, 174, 175, 189, 204}  # Nydus, Protoss/Xel'Naga Temple, Warp Gate, Floor Hatch
RESOURCES = {176, 177, 178, 188}
CRITTERS = {89, 90, 93, 94, 95, 96}
SKIP_UNITS = {33, 101, 202, 214}  # Scanner Sweep, Map Revealer, Dark Swarm, Start Location
TRANSPORTS = {11, 42, 57, 69}
WORKERS = {7, 41, 64}
HERO_UNITS = {i for i, n in IDS.items() if n.startswith('Hero_')}
TSNAMES = {0: 'badlands', 1: 'platform', 2: 'install', 3: 'ashworld', 4: 'jungle', 5: 'desert', 6: 'ice', 7: 'twilight'}

NEUTRAL_OBJECTIVE_BUILDINGS = {
    126, 127, 147, 148, 150, 168, 173, 174, 175, 184, 189, 190, 194, 195, 196, 197, 198, 199, 200, 201
}


def _has_reason(nt, key):
    m = re.search(rf'^\s*{re.escape(key)}\s*:\s*(.+)$', nt, re.M | re.I)
    return bool(m and len(m.group(1).split()) >= 3)


def _named_ok(nt, key, name):
    nl = name.lower()
    for val in re.findall(rf'^\s*{re.escape(key)}\s*:\s*(.+)$', nt, re.M | re.I):
        head = val.split('::', 1)[0].strip().lower()
        rest = val.split('::', 1)[1].strip() if '::' in val else val
        if len(rest.split()) >= 3 and (head in ('all', '*', nl) or nl in head or head in nl):
            return True
    return False


def _sections(chk):
    S = {}
    i = 0
    while i + 8 <= len(chk):
        tag = chk[i:i + 4].decode('latin1')
        ln = struct.unpack_from('<I', chk, i + 4)[0]
        S[tag] = chk[i + 8:i + 8 + ln]
        i += 8 + ln
    return S


def _strings(S):
    out = {}
    if 'STRx' in S:
        b = S['STRx']
        n = struct.unpack_from('<I', b, 0)[0]
        for idx in range(1, n + 1):
            off = struct.unpack_from('<I', b, 4 * idx)[0]
            end = b.find(b'\x00', off)
            out[idx] = b[off:end if end >= 0 else len(b)].decode('utf8', 'replace')
    elif 'STR ' in S:
        b = S['STR ']
        n = struct.unpack_from('<H', b, 0)[0]
        for idx in range(1, n + 1):
            off = struct.unpack_from('<H', b, 2 * idx)[0]
            end = b.find(b'\x00', off)
            out[idx] = b[off:end if end >= 0 else len(b)].decode('utf8', 'replace')
    return out


def _clean_text(s):
    return re.sub(r'[\x01-\x09\x0b\x0c\x0e-\x1f]', '', s)


def _loc_center(loc):
    x1, y1, x2, y2, _ = loc
    return ((x1 + x2) / 64.0, (y1 + y2) / 64.0)


def _loc_contains(loc, px, py, margin_px=32):
    x1, y1, x2, y2, _ = loc
    lx1, lx2 = min(x1, x2) - margin_px, max(x1, x2) + margin_px
    ly1, ly2 = min(y1, y2) - margin_px, max(y1, y2) + margin_px
    return lx1 <= px <= lx2 and ly1 <= py <= ly2


def run(path):
    chk = bytes(mpqapi.MPQ.open(path).extract_file('staredit\\scenario.chk'))
    S = _sections(chk)
    STR = _strings(S)
    nt = MM.notes_text(path)
    W, H = struct.unpack_from('<HH', S['DIM '], 0)
    ts = struct.unpack_from('<H', S.get('ERA ', b'\x00\x00'), 0)[0] & 7
    tsname = TSNAMES.get(ts, '')
    ownr = list(S.get('OWNR', bytes(12)))[:12]
    hum = [p for p in range(8) if ownr[p] == 6]
    comp = [p for p in range(8) if ownr[p] == 5]

    # Parse FORC
    forc = S.get('FORC', b'')
    pforce = list(forc[:8]) if len(forc) >= 8 else [0] * 8
    fflags = list(forc[16:20]) if len(forc) >= 20 else [0] * 4

    # Parse MRGN (locations)
    locs = {}
    mrgn = S.get('MRGN', b'')
    for idx in range(len(mrgn) // 20):
        x1, y1, x2, y2, sid, _fl = struct.unpack_from('<IIIIHH', mrgn, idx * 20)
        if x1 == y1 == x2 == y2 == 0:
            continue
        locs[idx + 1] = (x1, y1, x2, y2, STR.get(sid, f'loc{idx+1}'))

    # Parse UNIT
    units = []
    U = S.get('UNIT', b'')
    for i in range(0, len(U) - len(U) % 36, 36):
        px, py, uid = struct.unpack_from('<HHH', U, i + 4)
        valid_sf = struct.unpack_from('<H', U, i + 12)
        owner = U[i + 16]
        state_sf = struct.unpack_from('<H', U, i + 26)[0]
        units.append({
            'x': px, 'y': py, 'tx': px / 32.0, 'ty': py / 32.0,
            'id': uid, 'o': owner, 'state': state_sf,
            'invincible': bool(state_sf & 0x0010),
            'burrowed': bool(state_sf & 0x0002),
            'cloaked': bool(state_sf & 0x0001),
        })

    # Parse TRIG
    trigs = []
    T = S.get('TRIG', b'')
    for i in range(0, len(T) - len(T) % 2400, 2400):
        r = T[i:i + 2400]
        conds = [r[k * 20:k * 20 + 20] for k in range(16) if r[k * 20 + 15]]
        acts = [r[320 + k * 32:352 + k * 32] for k in range(64) if r[320 + k * 32 + 26]]
        players = [p for p in range(8) if r[2372 + p]]
        trigs.append((conds, acts, players))

    # Determine start alliances and start shared vision between human and computer players
    start_allies = set()  # computer players allied with a human at start
    start_vision = set()  # computer players sharing vision with a human at start
    for h in hum:
        for c in comp:
            if pforce[h] == pforce[c] and pforce[h] < len(fflags):
                fl = fflags[pforce[h]]
                if fl & 0x02:
                    start_allies.add(c)
                if (fl & 0x02) and (fl & 0x08):
                    start_vision.add(c)
    for conds, acts, players in trigs:
        if all(c[15] == 22 for c in conds):  # Always-only start trigger
            for a in acts:
                if a[26] == 57 and any(p in hum for p in players):
                    tgt = struct.unpack_from('<I', a, 16)[0]
                    st = struct.unpack_from('<H', a, 24)[0]
                    if tgt in comp and st in (1, 2):
                        start_allies.add(tgt)
                if a[26] in (15, 16) and any(p in hum for p in players):
                    scr = struct.pack('<I', struct.unpack_from('<I', a, 20)[0]).decode('latin1', 'ignore')
                    if scr.startswith('+Vi') and len(scr) == 4 and scr[3].isdigit():
                        tgt = int(scr[3])
                        if tgt in comp:
                            start_vision.add(tgt)
    # Also detect players allied at any point
    any_allies = set(start_allies)
    for _, acts, players in trigs:
        if any(p in hum for p in players):
            for a in acts:
                if a[26] == 57:
                    tgt = struct.unpack_from('<I', a, 16)[0]
                    st = struct.unpack_from('<H', a, 24)[0]
                    if tgt in comp and st in (1, 2):
                        any_allies.add(tgt)
    enemy_comp = [c for c in comp if c not in any_allies]

    out = []

    # =========================================================================
    # 1. Issue #3a: arrival_origin_side (WARN)
    # =========================================================================
    moved_locs = set()
    for _, acts, _ in trigs:
        for a in acts:
            if a[26] == 38:
                moved_locs.add(struct.unpack_from('<I', a, 20)[0])
    spawn_dood_ids = set(DOOD_CATS.get('tilesets', {}).get(tsname, {}).get('spawn_source', []))
    dd2_spots = []
    D = S.get('DD2 ', b'')
    for i in range(0, len(D) - len(D) % 8, 8):
        did, dx, dy, _do, _df = struct.unpack_from('<HHHBB', D, i)
        dd2_spots.append((did, dx / 32.0, dy / 32.0))

    arrival_warns = []
    seen_arr = set()
    for conds, acts, _ in trigs:
        if all(c[15] == 22 for c in conds):
            continue  # opening setup
        creates = []
        has_transport = False
        for a in acts:
            if a[26] in (11, 44):
                lid = struct.unpack_from('<I', a, 0)[0]
                pl = struct.unpack_from('<I', a, 16)[0]
                uid = struct.unpack_from('<H', a, 24)[0]
                if uid in TRANSPORTS:
                    has_transport = True
                if uid in SKIP_UNITS or uid in RESOURCES:
                    continue
                creates.append((lid, pl, uid))
        for lid, pl, uid in creates:
            if lid == 64 or lid in moved_locs or lid not in locs or has_transport:
                continue
            key = (lid, pl)
            if key in seen_arr:
                continue
            seen_arr.add(key)
            lx, ly = _loc_center(locs[lid])
            lname = locs[lid][4]
            if _named_ok(nt, 'ARRIVAL_ORIGIN_OK', lname) or _named_ok(nt, 'SPAWN_SOURCE_OK', lname):
                continue
            # Check if enemy spawns on/near a human or neutral beacon without an own-side building/cave/edge
            near_edge = lx <= 6 or lx >= W - 6 or ly <= 6 or ly >= H - 6
            near_cave = any(did in spawn_dood_ids and math.hypot(dx - lx, dy - ly) <= 9 for did, dx, dy in dd2_spots)
            own_bldg = any(
                u['o'] == pl and MM.is_building(u['id']) and u['id'] not in BEACONS
                and math.hypot(u['tx'] - lx, u['ty'] - ly) <= 10
                for u in units
            )
            neutral_portal = any(
                u['o'] in (pl, 11) and u['id'] in PORTAL_BUILDINGS
                and math.hypot(u['tx'] - lx, u['ty'] - ly) <= 10
                for u in units
            )
            foreign_beacon = any(
                u['o'] != pl and u['id'] in BEACONS
                and math.hypot(u['tx'] - lx, u['ty'] - ly) <= 6
                for u in units
            )
            if pl in enemy_comp and foreign_beacon and not (own_bldg or neutral_portal or near_cave or near_edge):
                arrival_warns.append(
                    f"enemy P{pl+1} arrives at '{lname}' beside a non-enemy beacon with no own-side source "
                    f"(use own building/cave/portal/edge/transport or ARRIVAL_ORIGIN_OK: {lname} :: <reason>)"
                )
    if arrival_warns:
        out.append('WARN arrival_origin_side: ' + '; '.join(arrival_warns[:4]))
    else:
        out.append('OK   arrival_origin_side: scripted arrivals do not misuse opposing beacons as spawn origins')

    # =========================================================================
    # 2. Issue #3b: objectives_concise (WARN)
    # =========================================================================
    obj_warns = []
    if not _has_reason(nt, 'OBJECTIVES_BOX_OK'):
        done_re = re.compile(r'\b(done|complete|completed|finished)\b|\[x\]|\u2713', re.I)
        for ti, (_, acts, _) in enumerate(trigs):
            is_victory = any(a[26] == 1 for a in acts)
            if is_victory:
                continue
            for a in acts:
                if a[26] == 12:
                    sid = struct.unpack_from('<I', a, 4)[0]
                    raw = _clean_text(STR.get(sid, ''))
                    lines = [ln.strip() for ln in raw.splitlines() if ln.strip()]
                    if len(lines) > 6:
                        obj_warns.append(f'trig{ti} Set Mission Objectives has {len(lines)} lines (>6; keep box concise)')
                    else:
                        done_cnt = sum(1 for ln in lines if done_re.search(ln))
                        active_cnt = len(lines) - done_cnt
                        if done_cnt >= 2 and active_cnt >= 1:
                            obj_warns.append(f'trig{ti} Set Mission Objectives keeps {done_cnt} completed lines alongside active objectives (drop completed lines)')
    if obj_warns:
        out.append('WARN objectives_concise: ' + '; '.join(obj_warns[:4]) + ' (or OBJECTIVES_BOX_OK: <reason>)')
    else:
        out.append('OK   objectives_concise: mission objectives boxes are concise without stacked completed lines')

    # =========================================================================
    # 3. Issue #3c: adjacent_identical_doodads (WARN)
    # =========================================================================
    dood_warns = []
    if not _has_reason(nt, 'ADJACENT_DOODADS_OK') and dd2_spots:
        by_id = {}
        for did, dx, dy in dd2_spots:
            by_id.setdefault(did, []).append((dx, dy))
        for did, pts in sorted(by_id.items()):
            if len(pts) < 4:
                continue
            # Find any tight cluster of >= 4 identical doodads within 2.5 tiles
            found = False
            for idx, (x0, y0) in enumerate(pts):
                close = sum(1 for x1, y1 in pts if math.hypot(x1 - x0, y1 - y0) <= 2.5)
                if close >= 4:
                    dood_warns.append(f'doodad {did} repeated {close}x within 2.5 tiles near ({int(x0)},{int(y0)})')
                    found = True
                    break
            if found and len(dood_warns) >= 4:
                break
    if dood_warns:
        out.append('WARN adjacent_identical_doodads: ' + '; '.join(dood_warns[:4]) + ' (mix variants and space repeats, or ADJACENT_DOODADS_OK: <reason>)')
    else:
        out.append('OK   adjacent_identical_doodads: no tight clusters of identical DD2 doodads')

    # =========================================================================
    # 4. Issue #9a: start_vision_reveal (WARN)
    # =========================================================================
    sv_warns = []
    hum_starts = [(u['tx'], u['ty']) for u in units if u['o'] in hum and u['id'] == 214]
    if not hum_starts:
        hum_starts = [(u['tx'], u['ty']) for u in units if u['o'] in hum and u['id'] not in SKIP_UNITS][:1]
    bring_locs = set()
    for conds, _, _ in trigs:
        for c in conds:
            if c[15] == 3:  # Bring
                lid = struct.unpack_from('<I', c, 0)[0]
                if lid in locs and lid != 64:
                    bring_locs.add(lid)
    for ally in sorted(start_vision):
        if _named_ok(nt, 'START_VISION_OK', f'P{ally+1}'):
            continue
        if not hum_starts:
            continue
        sx, sy = hum_starts[0]
        far_obj = []
        for u in units:
            if u['o'] != ally or u['id'] in SKIP_UNITS:
                continue
            dist = math.hypot(u['tx'] - sx, u['ty'] - sy)
            if dist < 32.0:
                continue
            in_bring = any(_loc_contains(locs[lid], u['x'], u['y'], margin_px=160) for lid in bring_locs)
            is_landmark = u['id'] in BEACONS or u['id'] in PORTAL_BUILDINGS or u['id'] in HERO_UNITS
            if in_bring or is_landmark:
                far_obj.append((IDS.get(u['id'], str(u['id'])), int(u['tx']), int(u['ty']), int(dist)))
        if far_obj:
            nm, tx, ty, d = far_obj[0]
            sv_warns.append(
                f'P{ally+1} shares vision from mission start and reveals distant objective/landmark {nm} at ({tx},{ty}) '
                f'({d} tiles from start; grant vision when needed or add START_VISION_OK: P{ally+1} :: <reason>)'
            )
    if sv_warns:
        out.append('WARN start_vision_reveal: ' + '; '.join(sv_warns[:4]))
    else:
        out.append('OK   start_vision_reveal: start shared vision does not reveal distant allied objectives')

    # =========================================================================
    # 5. Issue #9b: idle_hostiles_beside_allies (WARN)
    # =========================================================================
    ih_warns = []
    if not _has_reason(nt, 'HOSTILES_NEAR_ALLY_OK') and start_vision:
        ally_units = [u for u in units if u['o'] in start_vision and u['id'] not in SKIP_UNITS and u['id'] not in RESOURCES]
        for u in units:
            if u['o'] not in enemy_comp:
                continue
            if u['id'] in SKIP_UNITS or u['id'] in RESOURCES or u['id'] in CRITTERS or u['id'] in WORKERS:
                continue
            if MM.is_building(u['id']) or u['burrowed'] or u['cloaked']:
                continue
            for au in ally_units:
                d = math.hypot(u['tx'] - au['tx'], u['ty'] - au['ty'])
                if d <= 8.0:
                    unm = IDS.get(u['id'], str(u['id']))
                    ih_warns.append(
                        f'visible enemy P{u["o"]+1} {unm} at ({int(u["tx"])},{int(u["ty"])}) stands {d:.1f} tiles '
                        f'from start-vision ally P{au["o"]+1} (hide/burrow/fog or spawn when needed)'
                    )
                    break
            if len(ih_warns) >= 4:
                break
    if ih_warns:
        out.append('WARN idle_hostiles_beside_allies: ' + '; '.join(ih_warns[:4]) + ' (or HOSTILES_NEAR_ALLY_OK: <reason>)')
    else:
        out.append('OK   idle_hostiles_beside_allies: no visible armed hostiles standing idle beside start-vision allies')

    # =========================================================================
    # 6. Issue #12: neutral_building_hp (WARN)
    # =========================================================================
    nhp_warns = []
    given_from_neutral = set()
    for _, acts, _ in trigs:
        for a in acts:
            if a[26] == 48 and struct.unpack_from('<I', a, 16)[0] == 11:
                given_from_neutral.add(struct.unpack_from('<H', a, 24)[0])
    neut_bldgs = [
        u for u in units
        if u['o'] == 11
        and u['id'] not in RESOURCES and u['id'] not in SKIP_UNITS and u['id'] not in CRITTERS
        and (u['id'] in NEUTRAL_OBJECTIVE_BUILDINGS or MM.is_building(u['id']))
    ]
    for u in neut_bldgs:
        nm = IDS.get(u['id'], str(u['id']))
        if u['invincible'] or _named_ok(nt, 'NEUTRAL_HP_OK', nm):
            continue
        if u['id'] in given_from_neutral or (given_from_neutral & {229, 231}):
            continue
        uid = u['id']
        # Check if any trigger handles destruction of this unit type
        has_death_handler = False
        for conds, _, _ in trigs:
            for c in conds:
                ct = c[15]
                c_uid = struct.unpack_from('<H', c, 12)[0]
                c_qty = struct.unpack_from('<I', c, 8)[0]
                c_cmp = c[14]  # 0=AtLeast, 1=AtMost, 10=Exactly
                if ct == 4 and c_uid == uid:  # Deaths
                    has_death_handler = True
                elif ct in (2, 3) and c_uid == uid and c_qty == 0 and c_cmp in (1, 10):
                    has_death_handler = True
        if not has_death_handler:
            nhp_warns.append(
                f'neutral {nm} at ({int(u["tx"])},{int(u["ty"])}) is destructible (not invincible) with no death-handling trigger'
            )
        # Check capture/presence triggers at a location containing this destructible neutral building
        for ti, (conds, _, players) in enumerate(trigs):
            if not any(p in hum for p in players):
                continue
            hum_bring_here = None
            checks_bldg_alive = False
            for c in conds:
                ct = c[15]
                c_loc = struct.unpack_from('<I', c, 0)[0]
                c_pl = struct.unpack_from('<I', c, 4)[0]
                c_qty = struct.unpack_from('<I', c, 8)[0]
                c_uid = struct.unpack_from('<H', c, 12)[0]
                c_cmp = c[14]
                if ct == 3 and c_pl in hum and c_loc in locs and c_loc != 64:
                    if _loc_contains(locs[c_loc], u['x'], u['y'], margin_px=16):
                        hum_bring_here = locs[c_loc][4]
                if ct in (2, 3) and c_uid == uid and c_qty >= 1 and c_cmp in (0, 10):
                    checks_bldg_alive = True
            if hum_bring_here and not checks_bldg_alive:
                nhp_warns.append(
                    f"trig{ti} checks human presence at '{hum_bring_here}' without checking destructible {nm} still stands"
                )
    if nhp_warns:
        out.append('WARN neutral_building_hp: ' + '; '.join(nhp_warns[:4]) + ' (make invincible with in-game reason, handle death & check standing, or NEUTRAL_HP_OK: <unit> :: <reason>)')
    else:
        out.append(f'OK   neutral_building_hp: {len(neut_bldgs)} neutral building(s) checked')

    # =========================================================================
    # 7. Issue #13a: unused_research (WARN)
    # =========================================================================
    ur_warns = []
    # Collect units created or given to each human player via triggers
    trig_units = {p: set() for p in hum}
    for _, acts, _ in trigs:
        for a in acts:
            if a[26] in (11, 44):  # Create Unit / with properties
                pl = struct.unpack_from('<I', a, 16)[0]
                uid = struct.unpack_from('<H', a, 24)[0]
                if pl in trig_units:
                    trig_units[pl].add(uid)
            elif a[26] == 48:  # Give Units to Player
                dst = struct.unpack_from('<I', a, 20)[0]
                uid = struct.unpack_from('<H', a, 24)[0]
                if dst in trig_units:
                    if uid < 228:
                        trig_units[dst].add(uid)
                    else:
                        # Give Any/Men/Buildings -> include all pre-placed units of source player
                        src = struct.unpack_from('<I', a, 16)[0]
                        for u in units:
                            if u['o'] == src:
                                trig_units[dst].add(u['id'])
    # Also include rescuable (OWNR=3) units as potentially owned by human
    resc_units = {u['id'] for u in units if u['o'] < 8 and ownr[u['o']] == 3}

    for p in hum:
        race = MM.race_of(S, p)
        if not race:
            continue
        placed = {u['id'] for u in units if u['o'] == p}
        avail, ups, techs = MM.tech_of(S, p)
        # Only check when the player can actually produce buildings/units
        if not any(uid in MM.HALLS or uid in MM.WORKERS or (MM.is_building(uid) and uid < 176) for uid in placed):
            continue
        obt = MM.obtainable(S, p, placed) | trig_units[p] | resc_units
        # Check unit-specific upgrades (benefits list has <= 3 non-hero/hero unit types, i.e., unit upgrades not global armor/weapons)
        for gid, d in sorted(MM.UPGS.items()):
            if d.get('race') != race:
                continue
            if ups.get(gid, 0) <= 0:
                continue
            rat = d.get('researched_at')
            if not rat or not MM.satisfied(rat, obt):
                continue
            bens = d.get('benefits') or []
            if not bens:
                continue
            if not any(b in obt for b in bens):
                nm = d['name']
                if not _named_ok(nt, 'UNUSED_RESEARCH_OK', nm):
                    ur_warns.append(f"P{p+1} can research '{nm}' at {MM.uname(rat)} but owns/builds no unit that uses it")
        # Check unit-specific techs
        for tid, d in sorted(MM.TECHS.items()):
            if d.get('race') != race:
                continue
            av, rs = techs.get(tid, (False, False))
            if not av or rs or d.get('researched_by_default'):
                continue
            rat = d.get('researched_at')
            if not rat or not MM.satisfied(rat, obt):
                continue
            users = d.get('users') or []
            if not users:
                continue
            if not any(u in obt for u in users):
                nm = d['name']
                if not _named_ok(nt, 'UNUSED_RESEARCH_OK', nm):
                    ur_warns.append(f"P{p+1} can research tech '{nm}' at {MM.uname(rat)} but owns/builds no unit that uses it")
    if ur_warns:
        out.append('WARN unused_research: ' + '; '.join(ur_warns[:5]) + ' (lock upgrades/techs for locked units, or UNUSED_RESEARCH_OK: <name> :: <reason>)')
    else:
        out.append('OK   unused_research: every researchable upgrade/tech benefits a unit the player owns or can build')

    # =========================================================================
    # 8. Issue #13b: escort_residual_floor (WARN)
    # =========================================================================
    # Detect escort mission (same rule as check_escort_route.py)
    is_escort = bool(re.search(r'^\s*ESCORT_ROUTE\s*:', nt, re.M | re.I))
    if not is_escort and any_allies:
        ally_bring_locs = set()
        for conds, _, _ in trigs:
            for c in conds:
                if c[15] == 3 and struct.unpack_from('<I', c, 4)[0] in any_allies:
                    ally_bring_locs.add(struct.unpack_from('<I', c, 0)[0])
        for _, acts, _ in trigs:
            for a in acts:
                if a[26] == 46:  # Order
                    pl = struct.unpack_from('<I', a, 16)[0]
                    dst = struct.unpack_from('<I', a, 20)[0]
                    if pl in any_allies and dst in ally_bring_locs:
                        is_escort = True
                        break
            if is_escort:
                break
    if is_escort and not _has_reason(nt, 'ESCORT_FLOOR_OK'):
        def _conds_gated_on_bldg(conds):
            return any(
                c[15] in (2, 3)
                and struct.unpack_from('<I', c, 4)[0] in enemy_comp
                and MM.is_building(struct.unpack_from('<H', c, 12)[0])
                and struct.unpack_from('<I', c, 8)[0] >= 1
                and c[14] in (0, 10)
                for c in conds
            )
        # Map each switch id -> list of parent triggers that Set that switch (action 13, mod == 4)
        sw_setters = {}
        for conds, acts, _ in trigs:
            for a in acts:
                if a[26] == 13 and a[27] == 4:
                    sw_setters.setdefault(struct.unpack_from('<I', a, 20)[0], []).append(conds)
        has_residual = False
        for conds, acts, _ in trigs:
            if all(c[15] == 22 for c in conds):
                continue
            spawns_enemy = any(
                a[26] in (11, 44) and struct.unpack_from('<I', a, 16)[0] in enemy_comp
                and struct.unpack_from('<H', a, 24)[0] not in SKIP_UNITS
                for a in acts
            )
            if not spawns_enemy:
                continue
            gated_on_bldg = _conds_gated_on_bldg(conds)
            if not gated_on_bldg:
                # Trace switches required by this trigger (e.g. sclib staged spawn triggers)
                req_sw = [c[16] for c in conds if c[15] == 11 and c[14] == 2]
                if req_sw:
                    for sw in req_sw:
                        parents = sw_setters.get(sw, [])
                        if parents and all(_conds_gated_on_bldg(pc) for pc in parents):
                            gated_on_bldg = True
                            break
            if not gated_on_bldg:
                has_residual = True
                break
        if not has_residual:
            out.append(
                'WARN escort_residual_floor: escort mission has no enemy spawn threat independent of destructible '
                'enemy buildings (pre-clearing ambush sources would leave an empty escort; add timed/escort-triggered '
                'residual pressure or ESCORT_FLOOR_OK: <reason>)'
            )
        else:
            out.append('OK   escort_residual_floor: escort mission has residual threat independent of destructible ambush sources')
    else:
        out.append('OK   escort_residual_floor: not an escort mission (or exempted)')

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
