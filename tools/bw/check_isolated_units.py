#!/usr/bin/env python3
"""isolated_units (Cold Reactor t1047): ground units must not sit stranded on unramped/unreachable terrain.
   python3 tools/bw/check_isolated_units.py MAP.scx|scenario.chk [...]      (exit 1 on FAIL)

In Cold Reactor, Zerg ground units stood on cliffs/plateaus with no ramp leading there, just idling and adding nothing
to the mission.

Rule (FAIL):
  Flood-fill ground walkability (walkgrid + static doodad/resource blockers, ignoring destructible enemy buildings)
  from the human player's start (Start Location / hall / unit). Any non-air, non-building computer ground unit
  (OWNR 5) in a terrain component unreachable from the human start is a FAIL unless exempted in the design note with
  'ISOLATED_UNIT_OK: <x,y|group> :: <purpose>' (e.g. drop/transport target reachable by air/drop, scripted scene, or
  ranged high-ground defenders threatening a path below).
  Additionally emits a WARN when such isolated units are ranged and a reachable walkable tile lies within their weapon
  range (likely intended high-ground defenders that only need ISOLATED_UNIT_OK if deliberate).

Limits: static walkability check does not detect trigger-opened blockers/bridges or player transport/air access.
"""
import sys, os, re, math, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'lib', 'bw'))
import path_tool as P, rampctx, sclib
from check_ranked_bw import walkgrid, dij, near_walk
from mission_model import notes_text

# Flying units, air heroes, airborne cocoons (59), and non-unit spell/revealer objects (<106)
AIR_OR_SPECIAL = {
    8, 9, 11, 12, 14, 21, 22, 28, 29, 33, 42, 43, 44, 45, 47, 49,
    55, 56, 57, 58, 59, 60, 62, 69, 70, 71, 72, 73, 80, 82, 84, 85,
    86, 88, 91, 92, 94, 98, 101, 105,
}
# Ground unit weapon ranges in tiles (max range incl. standard range upgrade where relevant)
RANGED_RANGE = {
    0: 5, 1: 7, 2: 5, 3: 6, 5: 7, 16: 7, 17: 6, 19: 5, 20: 5,
    23: 7, 25: 12, 30: 12, 38: 5, 53: 5, 66: 6, 78: 6, 81: 8, 83: 8,
    100: 7, 103: 6, 104: 7,
}
CLUSTER_R = 10.0

def _ok_list(notes):
    out = []
    for m in re.finditer(r'^\s*ISOLATED_UNIT_OK\s*:\s*(.+)$', notes, re.M):
        parts = [p.strip() for p in m.group(1).split('::')]
        if len(parts) >= 2 and len(parts[1].split()) >= 3:
            out.append((parts[0].lower(), parts[1]))
        elif len(parts) == 1 and len(parts[0].split()) >= 4:
            out.append(('all', parts[0]))
    return out

def _exempt(u, ok_list, v):
    ux, uy = u['x'] / 32.0, u['y'] / 32.0
    un = P.uname(u['id']).lower()
    for tgt, why in ok_list:
        if tgt in ('all', '*'):
            return why
        for cm in re.finditer(r'(\d+)\s*,\s*(\d+)', tgt):
            if math.hypot(int(cm.group(1)) - ux, int(cm.group(2)) - uy) <= 14.0:
                return why
        li = v.loc_by_name(tgt)
        if li is not None and not v.whole(li):
            rect = v.rect(li)
            if rect and rect[0] - 64 <= u['x'] <= rect[2] + 64 and rect[1] - 64 <= u['y'] <= rect[3] + 64:
                return why
        if tgt in un:
            return why
    return None

def _cluster(units):
    seen = [False] * len(units)
    groups = []
    for i in range(len(units)):
        if seen[i]: continue
        seen[i] = True
        st = [i]; grp = []
        while st:
            j = st.pop(); grp.append(units[j])
            jx, jy = units[j]['x'] / 32.0, units[j]['y'] / 32.0
            for k in range(len(units)):
                if not seen[k] and math.hypot(units[k]['x'] / 32.0 - jx, units[k]['y'] / 32.0 - jy) <= CLUSTER_R:
                    seen[k] = True; st.append(k)
        groups.append(grp)
    return groups

def _walk_grid_clean(v):
    W, H, wk, _ = walkgrid(v.S)
    # Reuse v.wk (already has apply_blockers) as base, and on tilesets without minitile .vf4
    # (e.g. Ice), block non-ramp cliff doodads (like did=8 cave walls) from bridging across cliffs.
    grid = [row[:] for row in v.wk]
    ts = struct.unpack('<H', v.S['ERA '])[0] % 8
    ctx = rampctx.load(ts)
    if not walkgrid.minitile and ctx:
        cat, _ = sclib.doodad_catalog_all(ts)
        dd = v.S.get('DD2 ', b'')
        for i in range(0, len(dd) - len(dd) % 8, 8):
            did, px, py, _, _ = struct.unpack_from('<HHHBB', dd, i)
            if str(did) in ctx['ramps'] and not rampctx.is_ramp(ctx, did):
                c = cat.get(did)
                if c:
                    x0, y0 = px // 32 - c['w'] // 2, py // 32 - c['h'] // 2
                    for yy in range(max(0, y0), min(H, y0 + c['h'])):
                        for xx in range(max(0, x0), min(W, x0 + c['w'])):
                            grid[yy][xx] = False
    return grid

def _reach_grid(v, grid):
    starts = [(u['x'] / 32, u['y'] / 32) for u in v.U if u['o'] in v.hum and u['id'] == P.SLOC]
    if not starts:
        starts = [(u['x'] / 32, u['y'] / 32) for u in v.U if u['o'] in v.hum and u['id'] in P.HALLS]
    if not starts:
        starts = [(u['x'] / 32, u['y'] / 32) for u in v.U if u['o'] in v.hum]
    if not starts:
        return None
    seeds = [q for q in (near_walk(v.W, v.H, grid, int(x), int(y)) for x, y in starts) if q]
    return dij(v.W, v.H, grid, seeds) if seeds else None

def _threatens_reachable(u, D, v):
    rng = RANGED_RANGE.get(u['id'])
    if not rng:
        return False
    ux, uy = u['x'] // 32, u['y'] // 32
    r2 = (rng + 0.5) ** 2
    for dy in range(-rng - 1, rng + 2):
        ty = uy + dy
        if not (0 <= ty < v.H): continue
        for dx in range(-rng - 1, rng + 2):
            tx = ux + dx
            if not (0 <= tx < v.W): continue
            if dx * dx + dy * dy <= r2 and D[ty][tx] < math.inf:
                return True
    return False

def run(path):
    v = P.MapView(path)
    notes = notes_text(path)
    ok_list = _ok_list(notes)
    grid = _walk_grid_clean(v)
    D = _reach_grid(v, grid)
    if D is None:
        return ['OK   isolated_units: no human start tile to flood-fill from']

    bad = []
    ranged_near = []
    exempt_n = 0
    for u in v.U:
        if u['o'] not in v.comp:
            continue
        uid = u['id']
        if uid >= 106 or uid in AIR_OR_SPECIAL or uid == 214:
            continue
        tx, ty = max(0, min(v.W - 1, u['x'] // 32)), max(0, min(v.H - 1, u['y'] // 32))
        spot = (tx, ty) if grid[ty][tx] else near_walk(v.W, v.H, grid, tx, ty, r=2)
        if spot and D[spot[1]][spot[0]] < math.inf:
            continue
        if _exempt(u, ok_list, v):
            exempt_n += 1
            continue
        bad.append(u)
        if _threatens_reachable(u, D, v):
            ranged_near.append(u)

    if not bad:
        ex = f' ({exempt_n} exempt via ISOLATED_UNIT_OK)' if exempt_n else ''
        return [f'OK   isolated_units: every computer ground unit is on terrain reachable on foot from human start{ex}']

    groups = _cluster(bad)
    desc = []
    for g in groups[:8]:
        cx = sum(u['x'] for u in g) / (32.0 * len(g))
        cy = sum(u['y'] for u in g) / (32.0 * len(g))
        names = {}
        for u in g:
            nm = P.uname(u['id']).replace('Zerg ', '').replace('Terran ', '').replace('Protoss ', '')
            names[nm] = names.get(nm, 0) + 1
        ns = ', '.join(f'{c}x {k}' for k, c in sorted(names.items()))
        desc.append(f"P{g[0]['o']+1} near ({cx:.0f},{cy:.0f}): {ns}")

    out = [
        f"FAIL isolated_units: {len(bad)} computer ground unit(s) in {len(groups)} group(s) on terrain unreachable on foot from human start: "
        + '; '.join(desc) + (f' ... ({len(groups)} groups total)' if len(groups) > 8 else '')
        + ' - add a ramp, move them to reachable ground, or justify with ISOLATED_UNIT_OK: <x,y|group> :: <purpose>'
    ]
    if ranged_near:
        rg = _cluster(ranged_near)
        rdesc = ', '.join(
            f"{len(g)}x near ({sum(u['x'] for u in g)/(32*len(g)):.0f},{sum(u['y'] for u in g)/(32*len(g)):.0f})"
            for g in rg[:5]
        )
        out.append(
            f"WARN isolated_units: {len(ranged_near)} isolated unit(s) are ranged and have reachable ground within weapon range ({rdesc}) "
            "- likely intended cliff defenders; add ISOLATED_UNIT_OK: <x,y> :: <purpose> if deliberate"
        )
    return out

if __name__ == '__main__':
    rc = 0
    for p in sys.argv[1:]:
        print('###', p)
        for l in run(p):
            print(l)
            rc |= l.startswith('FAIL')
    sys.exit(rc)
