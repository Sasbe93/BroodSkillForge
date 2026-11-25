#!/usr/bin/env python3
"""takeover_base (Cold Reactor t1043): a base / building group handed over to the player must have real substance.
   python3 tools/bw/check_takeover_base.py MAP.scx|scenario.chk [...]      (exit 1 on FAIL)

In Cold Reactor, a whole fort (18 Terran buildings including a Command Center at 79,39) was handed over via Give Units
to the player with zero minerals nearby (nearest mineral field 43.6 tiles away) and no special asset, giving only a
tactical foothold.

Rule (FAIL):
  Every preplaced building group handed over to a human player via 'Give Units' (action 48) that contains a town hall
  (106, 130, 131, 132, 133, 154) OR at least 3 buildings (>= 3, excluding Start Location 214) must have at least one
  mineral field (176, 177, 178) within 12 tiles of a building in that group (ideally with a Vespene Geyser too).

Exemption (design note): 'TAKEOVER_BARE_OK: <location or base> :: <reason>' (at least 4 words, e.g. a production-only
forward outpost fed by tech/units/story rather than mining).
Limits: inspects preplaced buildings and mineral fields in UNIT; buildings created mid-mission by triggers are not checked.
"""
import sys, os, re, struct, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import path_tool as P
from mission_model import notes_text

HALLS = {106, 130, 131, 132, 133, 154}
MINERALS = {176, 177, 178}
ANY_GROUPS = {229, 231, 232}
MINERAL_R = 12.0
CLUSTER_R = 16.0
MIN_BUILDINGS = 3

def u32(b, o): return struct.unpack_from('<I', b, o)[0]
def u16(b, o): return struct.unpack_from('<H', b, o)[0]

def _trig_owners(v, own):
    out = set()
    for q in own:
        out.update([q] if q < 8 else v.grp(q, ()))
    return out

def _is_building(uid):
    return uid >= 106 and uid < 176 and uid != 214

def _ok_list(notes):
    out = []
    for m in re.finditer(r'^\s*TAKEOVER_BARE_OK\s*:\s*(.+)$', notes, re.M):
        parts = [p.strip() for p in m.group(1).split('::')]
        if len(parts) >= 2 and len(parts[1].split()) >= 4:
            out.append((parts[0].lower(), parts[1]))
        elif len(parts) == 1 and len(parts[0].split()) >= 4:
            out.append(('all', parts[0]))
    return out

def _exempt(lname, cx, cy, ok_list):
    nl = (lname or '').strip().lower()
    for tgt, why in ok_list:
        if tgt in ('all', 'base', '*') or (tgt and (tgt in nl or nl in tgt)):
            return why
        cm = re.search(r'(\d+)\s*,\s*(\d+)', tgt)
        if cm and math.hypot(int(cm.group(1)) - cx, int(cm.group(2)) - cy) <= 20:
            return why
    return None

def _cluster(blds):
    seen = [False] * len(blds)
    groups = []
    for i in range(len(blds)):
        if seen[i]: continue
        seen[i] = True
        st = [i]; grp = []
        while st:
            j = st.pop(); grp.append(blds[j])
            jx, jy = blds[j]['x'] / 32.0, blds[j]['y'] / 32.0
            for k in range(len(blds)):
                if not seen[k] and math.hypot(blds[k]['x'] / 32.0 - jx, blds[k]['y'] / 32.0 - jy) <= CLUSTER_R:
                    seen[k] = True; st.append(k)
        groups.append(grp)
    return groups

def run(path):
    v = P.MapView(path)
    notes = notes_text(path)
    ok_list = _ok_list(notes)
    minerals = [(u['x'] / 32.0, u['y'] / 32.0) for u in v.U if u['id'] in MINERALS]

    takeovers = []
    seen_groups = set()
    for ti, (c, a, own) in enumerate(v.trigs):
        owners = _trig_owners(v, own)
        for x in a:
            if x[26] != 48:
                continue
            loc = u32(x, 0)
            fr_p = u32(x, 16)
            to_p = u32(x, 20)
            uid = u16(x, 24)
            to_set = set(v.grp(to_p, owners))
            if not (to_set & v.hum):
                continue
            if uid not in ANY_GROUPS and not _is_building(uid):
                continue
            fr_set = {11} if fr_p == 11 else set(v.grp(fr_p, owners))
            rect = v.rect(loc)
            whole = v.whole(loc)
            matched = []
            for u in v.U:
                if u['o'] not in fr_set or not _is_building(u['id']):
                    continue
                if uid not in ANY_GROUPS and u['id'] != uid:
                    continue
                if not whole and rect:
                    l, t, r, b = rect
                    if not (l <= u['x'] <= r and t <= u['y'] <= b):
                        continue
                matched.append(u)
            if not matched:
                continue
            for grp in _cluster(matched):
                sig = tuple(sorted((u['x'], u['y'], u['id'], u['o']) for u in grp))
                if sig in seen_groups:
                    continue
                seen_groups.add(sig)
                has_hall = any(u['id'] in HALLS for u in grp)
                if not has_hall and len(grp) < MIN_BUILDINGS:
                    continue
                cx = sum(u['x'] for u in grp) / (32.0 * len(grp))
                cy = sum(u['y'] for u in grp) / (32.0 * len(grp))
                if minerals:
                    dmin = min(math.hypot(u['x'] / 32.0 - mx, u['y'] / 32.0 - my) for u in grp for mx, my in minerals)
                else:
                    dmin = math.inf
                near_min = sum(1 for mx, my in minerals if any(math.hypot(u['x'] / 32.0 - mx, u['y'] / 32.0 - my) <= MINERAL_R for u in grp))
                takeovers.append((ti, v.lname(loc), grp, has_hall, cx, cy, near_min, dmin))

    if not takeovers:
        return ['OK   takeover_base: no multi-building or town-hall base handover to the player']

    bad = []
    ok_n = 0
    for ti, lname, grp, has_hall, cx, cy, near_min, dmin in takeovers:
        if near_min > 0:
            ok_n += 1
            continue
        if _exempt(lname, cx, cy, ok_list):
            ok_n += 1
            continue
        hall_s = ' + town hall' if has_hall else ''
        dist_s = 'no minerals on map' if dmin == math.inf else f'nearest mineral {dmin:.1f} tiles away (> {MINERAL_R:.0f})'
        bad.append(f"trig{ti} '{lname}' ({len(grp)} buildings{hall_s} near {cx:.0f},{cy:.0f}): {dist_s}")

    if bad:
        return ['FAIL takeover_base: handed-over base has no minerals within 12 tiles (lacks real substance): '
                + '; '.join(bad)
                + ' - place minerals (and usually a geyser) within 12 tiles, or justify a non-mining outpost with TAKEOVER_BARE_OK: <location> :: <reason>']

    return [f'OK   takeover_base: {len(takeovers)} handed-over base(s) verified with nearby minerals or TAKEOVER_BARE_OK']

if __name__ == '__main__':
    rc = 0
    for p in sys.argv[1:]:
        print('###', p)
        for l in run(p):
            print(l)
            rc |= l.startswith('FAIL')
    sys.exit(rc)
