#!/usr/bin/env python3
"""rescue_signals: scripted rescues transfer the whole group when the player reaches it, heroes keep a distinct
colour, and teleport/objective signals are distinct, explained and stay in place.
   python3 tools/bw/check_rescue_signals.py MAP.scx [...]      (exit 1 on FAIL)

Design note:
  SIGNAL: <location> :: <purpose> :: <when it activates and how the player learns it>
  RESCUE_RELIABILITY_OK: <P<n> or location> :: <concrete reason>
  SIGNAL_OK: <location> :: <concrete reason>
Hero colour exceptions use the existing HERO_COLOR_SHARED line.
Native Rescuable players join through the engine when approached; scripted Give Units transfers are checked here.
"""
import os, sys, re, struct, json, collections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

IDS = {int(k): v for k, v in json.load(open(os.path.join(ROOT, 'data', 'bw', 'bw_unit_ids.json'))).items()}
HEROES = {k for k, v in IDS.items() if v.startswith('Hero_')}
BEACONS = set(range(194, 200))
LANDMARKS = {134, 156, 160, 173, 174, 175, 189, 204}  # Nydus, Pylon, Gateway, crystal, temples, Warp Gate, hatch
RESOURCES = {176, 177, 178, 188}
IGNORE = RESOURCES | BEACONS | {33, 101, 202, 214}
FACTORIES = {106, 111, 113, 114, 131, 132, 133, 154, 160, 167}
AIR = {8, 9, 11, 12, 42, 43, 44, 45, 47, 58, 60, 62, 69, 70, 71, 72, 84,
       17, 21, 22, 27, 28, 29, 55, 56, 57, 80, 81, 82, 86, 88, 98, 99}
CLUSTER = 6 * 32
CREATE = (11, 44)


def u32(b, o): return struct.unpack_from('<I', b, o)[0]
def u16(b, o): return struct.unpack_from('<H', b, o)[0]
def building(t): return 106 <= t <= 201 or 203 <= t <= 214


def matches(g, t):
    if g == 229: return t != 214
    if g == 230: return t < 106 and t not in (33, 101, 202)
    if g == 231: return building(t)
    if g == 232: return t in FACTORIES
    return g == t


def declarations(notes, key):
    out = []
    pat = re.compile(r'^\s*(?:[-*]\s*)?(' + re.escape(key) + r')\s*:\s*(.+?)\s*$', re.M)
    for m in pat.finditer(notes or ''):
        out.append([p.strip() for p in m.group(2).strip().split('::')])
    return out


def concrete(text):
    return bool(text) and len(text.split()) >= 3 and not re.search(r'<[^>]+>', text)


class Data:
    def __init__(self, S):
        from check_hero_own_color import strings, custom_names
        self.S = S
        self.st = strings(S)
        self.names = custom_names(S)
        self.W, self.H = struct.unpack('<HH', S['DIM '])
        self.own = list(S['OWNR']) + [0] * 12
        self.col = list(S.get('COLR', bytes(range(8))))[:8]
        self.col += list(range(len(self.col), 8))
        self.forces = list((S.get('FORC', b'') + bytes(20))[:8])
        self.hum = {p for p in range(8) if self.own[p] == 6}
        self.resc = {p for p in range(8) if self.own[p] == 3}
        MR = S.get('MRGN', b'')
        self.locs = {}
        for i in range(len(MR) // 20):
            l, t, r, b, n, _ = struct.unpack_from('<IIIIHH', MR, i * 20)
            if l != r or t != b or n:
                self.locs[i + 1] = (l, t, r, b, self.st.get(n, ''))
        U = S.get('UNIT', b'')
        self.units = []
        for i in range(len(U) // 36):
            x, y, t = struct.unpack_from('<HHH', U, i * 36 + 4)
            valid = u16(U, i * 36 + 14)
            state = u16(U, i * 36 + 26) & valid
            self.units.append(dict(n=i, id=t, x=x, y=y, o=U[i * 36 + 16], state=state))
        self.trigs = []
        T = S.get('TRIG', b'')
        for off in range(0, len(T) - len(T) % 2400, 2400):
            r = T[off:off + 2400]
            c = [r[k * 20:(k + 1) * 20] for k in range(16) if r[k * 20 + 15] and not r[k * 20 + 17] & 2]
            a = [r[320 + k * 32:352 + k * 32] for k in range(64)
                 if r[320 + k * 32 + 26] and not r[320 + k * 32 + 28] & 2]
            ex = set()
            for q in range(28):
                if not r[2372 + q]:
                    continue
                if q < 8: ex.add(q)
                elif q == 17: ex.update(range(8))
                elif 18 <= q <= 21: ex.update(p for p in range(8) if self.forces[p] == q - 18)
            if any(x[15] == 23 for x in c) or not ex:
                continue  # Never, or no executing player
            self.trigs.append(dict(i=off // 2400 + 1, c=c, a=a, own=ex))

    def players(self, p, tr):
        if 0 <= p <= 11: return {p}
        if p == 13: return set(tr['own'])
        if p == 17: return set(range(8)) | {11}
        if p == 16: return {11}
        if 18 <= p <= 21: return {q for q in range(8) if self.forces[q] == p - 18}
        if p == 15: return {q for q in range(8) if any(self.forces[q] == self.forces[o] for o in tr['own'])}
        if p == 14: return {q for q in range(8) if all(self.forces[q] != self.forces[o] for o in tr['own'])}
        return set()

    def rect(self, l):
        if l == 64: return (0, 0, self.W * 32, self.H * 32)
        r = self.locs.get(l)
        if r and r[2] > r[0] and r[3] > r[1]: return r[:4]
        return None

    def area(self, l):
        r = self.rect(l)
        return (r[2] - r[0]) * (r[3] - r[1]) if r else 0

    def inside(self, x, y, l):
        r = self.rect(l)
        return bool(r and r[0] <= x < r[2] and r[1] <= y < r[3])

    def at(self, u, l): return self.inside(u['x'], u['y'], l)

    def lname(self, l):
        if l == 64: return 'Anywhere'
        r = self.locs.get(l)
        return r[4] if r and r[4] else f'Location {l}'

    def unit(self, u):
        return f"{self.names.get(u['id']) or IDS.get(u['id'], str(u['id']))} P{u['o'] + 1} at ({u['x'] // 32},{u['y'] // 32})"

    def hero(self, t):
        return t in HEROES or (t in self.names and t < 106 and t not in IGNORE)

    def selected(self, a, tr, units):
        ps = self.players(u32(a, 16), tr)
        g = u16(a, 24)
        return [u for u in units if u['o'] in ps and matches(g, u['id'])
                and (a[26] in (22, 24) or self.at(u, u32(a, 0)))]


def distance_to_rect(x, y, r):
    dx = max(r[0] - x, 0, x - (r[2] - 1))
    dy = max(r[1] - y, 0, y - (r[3] - 1))
    return max(dx, dy)


def reachable_grid(S):
    """Terrain grid for reachability checks. None when the tileset data is unavailable."""
    try:
        import check_ranked_bw as R
    except ImportError:
        return None
    if 'ERA ' not in S or 'MTXM' not in S:
        return None
    ts = R.TS[u16(S['ERA '], 0) % 8]
    old = (R.TD, dict(R.VF4))
    base = os.path.join(ROOT, 'tools', 'lib', 'bw', 'tileset')
    if not os.path.isfile(os.path.join(base, ts + '.cv5')):
        return None
    try:
        R.TD = base
        R.VF4 = {k: os.path.join(ROOT, v) for k, v in old[1].items()}
        W, H, wk, _ = R.walkgrid(S)
    finally:
        R.TD, R.VF4 = old
    return W, H, wk


def flood(grid, starts):
    W, H, wk = grid
    seen = set()
    q = collections.deque()
    for x, y in starts:
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                p = (x + dx, y + dy)
                if 0 <= p[0] < W and 0 <= p[1] < H and wk[p[1]][p[0]] and p not in seen:
                    seen.add(p); q.append(p)
    while q:
        x, y = q.popleft()
        for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= p[0] < W and 0 <= p[1] < H and wk[p[1]][p[0]] and p not in seen:
                seen.add(p); q.append(p)
    return seen


def hero_exempt(notes, name, *players):
    for p in declarations(notes, 'HERO_COLOR_SHARED'):
        if len(p) >= 2 and len(p[1]) >= 3:
            if p[0].lower() in {name.lower(), *[f'p{x + 1}' for x in players]}:
                return True
    return False


def analyze(S, notes='', grid=None):
    d = Data(S)
    rescue, colour, signal = [], [], []

    def exempt(key, *names):
        wanted = {str(n).lower() for n in names if n is not None}
        return any(len(p) == 2 and p[0].lower() in wanted and concrete(p[1])
                   for p in declarations(notes, key))

    # ---- rescue ----
    for u in d.units:
        if u['o'] in d.resc and u['id'] not in IGNORE:
            if not (0 <= u['x'] < d.W * 32 and 0 <= u['y'] < d.H * 32):
                if not exempt('RESCUE_RELIABILITY_OK', f"P{u['o'] + 1}"):
                    rescue.append(f'{d.unit(u)} is outside the map and cannot be reached')

    moved = {u32(a, 20) for tr in d.trigs for a in tr['a'] if a[26] == 38}
    setters = collections.defaultdict(list)
    for tr in d.trigs:
        for a in tr['a']:
            if a[26] == 13 and a[27] in (4, 6):
                setters[u32(a, 20)].append(tr)

    def activation(tr, seen=frozenset()):
        """Alternative activation paths, following switches back to the triggers that set them."""
        seen = seen | {tr['i']}
        paths = [[(c, tr) for c in tr['c'] if c[15] == 3]]
        for c in tr['c']:
            if c[15] == 11 and c[14] == 2:
                src = [s for s in setters.get(c[16], []) if s['i'] not in seen]
                if not src:
                    continue
                alts = [q for s in src for q in activation(s, seen)]
                paths = [p + q for p in paths for q in alts][:32]
        return paths

    def positive(c):
        return c[14] in (0, 2, 10) and u32(c, 8) >= 1

    def cluster(units, seeds):
        group = {u['n']: u for u in seeds}
        q = list(seeds)
        while q:
            a = q.pop()
            for b in units:
                if b['n'] in group or b['o'] != a['o']:
                    continue
                if max(abs(a['x'] - b['x']), abs(a['y'] - b['y'])) <= CLUSTER:
                    group[b['n']] = b
                    q.append(b)
        return list(group.values())

    eligible = [u for u in d.units if u['id'] not in IGNORE and u['o'] not in d.hum]
    for tr in d.trigs:
        gives = [a for a in tr['a'] if a[26] == 48 and d.players(u32(a, 20), tr) & d.hum]
        if not gives:
            continue
        selected = {}
        for a in gives:
            l = u32(a, 0)
            src = d.players(u32(a, 16), tr)
            rece = d.players(u32(a, 20), tr)
            if not d.rect(l):
                if src & d.resc and not exempt('RESCUE_RELIABILITY_OK', *[f'P{o + 1}' for o in src]):
                    rescue.append(f"trigger {tr['i']}: Give Units uses an invalid location {l}")
                continue
            got = [u for u in d.selected(a, tr, eligible) if u['o'] not in rece]
            if not got:
                g = u16(a, 24)
                near = [u for u in eligible if u['o'] in src and u['o'] in d.resc and matches(g, u['id'])]
                # A transfer of units created by triggers is not a misplaced transfer of the placed group.
                creates = any(x[26] in CREATE and matches(g, u16(x, 24)) and d.players(u32(x, 16), t2) & src
                              for t2 in d.trigs for x in t2['a'])
                if creates:
                    near = []
                if near and not exempt('RESCUE_RELIABILITY_OK', d.lname(l), *[f"P{u['o'] + 1}" for u in near]):
                    rescue.append(f"trigger {tr['i']}: Give Units at '{d.lname(l)}' contains none of the rescuable units "
                                  f"({', '.join(d.unit(u) for u in near[:3])})")
                continue
            for u in got:
                selected[u['n']] = u
                if d.hero(u['id']):
                    for h in rece & d.hum:
                        nm = d.names.get(u['id'], IDS.get(u['id'], str(u['id'])))
                        if not hero_exempt(notes, nm, u['o']):
                            colour.append(f"trigger {tr['i']}: Give Units hands hero {nm} to human P{h + 1}, "
                                          f"which shows it in the normal player colour; let the engine rescue it from its own hero slot")

        by_owner = collections.defaultdict(list)
        for u in selected.values():
            by_owner[u['o']].append(u)
        for o, seeds in by_owner.items():
            keys = [f'P{o + 1}'] + [d.lname(u32(a, 0)) for a in gives]
            if exempt('RESCUE_RELIABILITY_OK', *keys):
                continue
            is_rescue = o in d.resc or (o != 11 and not all(building(u['id']) for u in seeds))
            if o in d.resc:
                # The whole visible rescuable group must join, whatever its unit types.
                pool = [u for u in eligible if u['o'] == o]
            elif is_rescue:
                types = {u16(a, 24) for a in gives if o in d.players(u32(a, 16), tr)}
                pool = [u for u in eligible if u['o'] == o and any(matches(g, u['id']) for g in types)
                        and not building(u['id'])]
            else:
                pool = seeds
            group = cluster(pool, seeds)

            covered = set()
            for a in gives:
                got = [u for u in d.selected(a, tr, d.units) if d.players(u32(a, 20), tr) - {u['o']}]
                mine = [u for u in got if u['o'] == o]
                if not mine:
                    continue
                covered.update(u['n'] for u in mine)
                if is_rescue and a[27] and a[27] < len(got):
                    rescue.append(f"trigger {tr['i']}: Give Units transfers only {a[27]} of {len(got)} matching units; use All")
            missing = [u for u in group if u['n'] not in covered]
            if missing:
                rescue.append(f"trigger {tr['i']}: rescue leaves {len(missing)} neighbouring unit(s) behind: "
                              + ', '.join(d.unit(u) for u in missing[:4]))

            if not is_rescue:
                continue  # neutral rewards and building takeovers may be granted by a separate event
            path_errors = []
            for path in activation(tr):
                errs = []
                for c, owner_tr in path:
                    cp = d.players(u32(c, 4), owner_tr)
                    l = u32(c, 0)
                    g = u16(c, 12)
                    if not positive(c):
                        continue
                    if cp & d.hum:
                        r = d.rect(l)
                        if not r:
                            errs.append(f"trigger {tr['i']}: activation uses an invalid location {l}")
                            continue
                        if l in moved:
                            errs.append(f"trigger {tr['i']}: activation location '{d.lname(l)}' is moved by a trigger; "
                                        f"give the rescue its own fixed location")
                        # Buildings block their footprint; allow the rescuer to stand up to 4 tiles away from a building.
                        out = [u for u in group if not d.at(u, l)
                               and distance_to_rect(u['x'], u['y'], r) > (4 * 32 if building(u['id']) else 32)]
                        if out:
                            errs.append(f"trigger {tr['i']}: activation location '{d.lname(l)}' does not cover the rescued group "
                                        f"({', '.join(d.unit(u) for u in out[:3])})")
                        if is_rescue and c[14] in (2, 10):
                            errs.append(f"trigger {tr['i']}: activation at '{d.lname(l)}' requires an exact number of player units; "
                                        f"use at least 1")
                        if is_rescue and g < 228 and d.hero(g):
                            errs.append(f"trigger {tr['i']}: activation at '{d.lname(l)}' requires the specific unit "
                                        f"{d.names.get(g) or IDS.get(g, str(g))}; accept any reaching player unit")
                    elif o in cp:
                        present = [u for u in d.units if u['o'] in cp and matches(g, u['id']) and d.at(u, l)]
                        later = any(a[26] in CREATE and o in d.players(u32(a, 16), t2) and matches(g, u16(a, 24))
                                    for t2 in d.trigs for a in t2['a'])
                        if not d.rect(l) or (c[14] == 0 and len(present) < u32(c, 8) and not later):
                            errs.append(f"trigger {tr['i']}: condition at '{d.lname(l)}' is not met by the units to be rescued")
                path_errors.append(errs)
            # One reliable alternative activation path is enough.
            if path_errors and all(path_errors):
                rescue.extend(min(path_errors, key=len))

    # ---- hero colours not covered by check_hero_own_color ----
    active = {p for p in range(8) if d.own[p] in (3, 5, 6)}
    hero_slots = set()
    placed_slots = set()
    for u in d.units:
        if u['o'] in d.resc and u['id'] not in IGNORE and d.hero(u['id']):
            hero_slots.add((u['id'], u['o']))
            placed_slots.add((u['id'], u['o']))
    for tr in d.trigs:
        for a in tr['a']:
            t = u16(a, 24)
            if a[26] in CREATE and t < 228 and t not in IGNORE and d.hero(t):
                for p in d.players(u32(a, 16), tr) & d.resc:
                    hero_slots.add((t, p))
    for t, o in sorted(hero_slots):
        nm = d.names.get(t, IDS.get(t, str(t)))
        if hero_exempt(notes, nm, o):
            continue
        same = []
        for p in sorted(active - {o}):
            if d.col[p] != d.col[o]:
                continue
            if p in d.hum and (t, o) in placed_slots:
                continue  # check_hero_own_color already reports this
            normal = any(u['o'] == p and u['id'] not in IGNORE and not d.hero(u['id']) for u in d.units)
            if normal or p in d.hum:
                same.append(p)
        if same:
            colour.append(f"hero {nm} (P{o + 1}) has the same colour as normal units of "
                          + ', '.join(f'P{p + 1}' for p in same))

    # ---- terrain reachability ----
    if grid is not None:
        starts = [(u['x'] // 32, u['y'] // 32) for u in d.units
                  if u['o'] in d.hum and (u['id'] == 214 or (u['id'] < 106 and u['id'] not in AIR and u['id'] not in IGNORE))]
        other_routes = any(u['o'] in d.hum and u['id'] in AIR for u in d.units) or any(
            (a[26] in CREATE and u16(a, 24) in AIR and d.players(u32(a, 16), tr) & d.hum)
            or (a[26] == 39 and d.players(u32(a, 16), tr) & (d.hum | d.resc))
            for tr in d.trigs for a in tr['a'])
        if starts and not other_routes:
            seen = flood(grid, starts)
            for u in d.units:
                if u['o'] not in d.resc or u['id'] in IGNORE or u['id'] in AIR:
                    continue
                if not (0 <= u['x'] < d.W * 32 and 0 <= u['y'] < d.H * 32):
                    continue
                x, y = u['x'] // 32, u['y'] // 32
                rad = 4 if building(u['id']) else 2
                if not any((x + dx, y + dy) in seen for dx in range(-rad, rad + 1) for dy in range(-rad, rad + 1)):
                    if not exempt('RESCUE_RELIABILITY_OK', f"P{u['o'] + 1}"):
                        rescue.append(f"{d.unit(u)}: no ground route from the human start reaches this rescuable unit")

    check_signals(d, notes, signal, exempt)

    def dedupe(xs): return list(dict.fromkeys(xs))
    return [
        ('FAIL ' if rescue else 'OK   ', 'rescue_reliability: rescuable groups join completely when the player reaches them', dedupe(rescue)),
        ('FAIL ' if colour else 'OK   ', 'hero_signal_colour: heroes remain distinguishable after creation and rescue', dedupe(colour)),
        ('FAIL ' if signal else 'OK   ', 'signal_clarity: signals are distinct, explained and fixed in place', dedupe(signal)),
    ]


def lines(results):
    return [status + head + ''.join('\n     - ' + e for e in errs) for status, head, errs in results]


def check_signals(d, notes, out, exempt):
    signals = []
    for u in d.units:
        if u['id'] in BEACONS:
            signals.append(dict(u, loc=None, created=False))
    created = []
    for tr in d.trigs:
        for k, a in enumerate(tr['a']):
            if a[26] in CREATE and u16(a, 24) in BEACONS:
                l = u32(a, 0)
                r = d.rect(l)
                for p in sorted(d.players(u32(a, 16), tr)):
                    if not r:
                        out.append(f"trigger {tr['i']}: signal is created at an invalid location {l}")
                        continue
                    s = dict(n=100000 + len(signals), id=u16(a, 24), x=(r[0] + r[2]) // 2,
                             y=(r[1] + r[3]) // 2, o=p, loc=l, created=True, tr=tr, k=k, state=0)
                    signals.append(s)
                    created.append((s, tr, k))

    decl = []
    for p in declarations(notes, 'SIGNAL'):
        if len(p) != 3 or not p[0] or not p[1] or not concrete(p[2]) or any(re.search(r'<[^>]+>', x) for x in p):
            out.append('SIGNAL line needs <location> :: <purpose> :: <when it activates and how the player learns it>: '
                       + ' :: '.join(p))
            continue
        ids = [l for l in d.locs if d.lname(l).lower() == p[0].lower() and d.rect(l)]
        if p[0].lower() == 'anywhere':
            ids = [64]
        if not ids:
            out.append(f"SIGNAL names unknown location '{p[0]}'")
            continue
        for l in ids:
            decl.append(dict(loc=l, purpose=p[1].lower(), text=p[2]))

    # Declared portal/pylon landmarks are signals too.
    for e in decl:
        l = e['loc']
        if any(d.at(s, l) or (s['created'] and s['loc'] == l) for s in signals):
            continue
        marks = []
        for u in d.units:
            if u['id'] in LANDMARKS and d.at(u, l):
                marks.append(dict(u, loc=None, created=False))
        for tr in d.trigs:
            for k, a in enumerate(tr['a']):
                if a[26] in CREATE and u16(a, 24) in LANDMARKS:
                    r = d.rect(u32(a, 0))
                    if r:
                        cx, cy = (r[0] + r[2]) // 2, (r[1] + r[3]) // 2
                        if d.inside(cx, cy, l) or u32(a, 0) == l:
                            for p in sorted(d.players(u32(a, 16), tr)):
                                marks.append(dict(n=100000 + len(signals) + len(marks), id=u16(a, 24), x=cx, y=cy,
                                                  o=p, loc=u32(a, 0), created=True, tr=tr, k=k, state=0))
        if not marks:
            out.append(f"SIGNAL location '{d.lname(l)}' contains no beacon, portal or landmark")
        else:
            r = d.rect(l)
            cx, cy = (r[0] + r[2]) // 2, (r[1] + r[3]) // 2
            marks.sort(key=lambda m: (m['x'] - cx) ** 2 + (m['y'] - cy) ** 2)
            signals.extend(marks[:1])

    for s in signals:
        ds = [e for e in decl if d.at(s, e['loc']) or (s['created'] and s['loc'] == e['loc'])]
        ds.sort(key=lambda e: d.area(e['loc']))
        s['decl'] = ds[0] if ds else None
        candidates = sorted((l for l in d.locs if l != 64 and d.at(s, l)), key=d.area)
        if s['decl']:
            s['label'] = d.lname(s['decl']['loc'])
        elif s['created']:
            s['label'] = d.lname(s['loc'])
        elif candidates:
            s['label'] = d.lname(candidates[0])
        else:
            s['label'] = f"Location at ({s['x'] // 32},{s['y'] // 32})"

    def skip(s):
        return exempt('SIGNAL_OK', s['label'])

    def same_place(a, b):
        return max(abs(a['x'] - b['x']), abs(a['y'] - b['y'])) <= 2 * 32

    def visual(s):
        colour = d.col[s['o']] if s['o'] < 8 else ('other', s['o'])
        return s['id'], colour

    def add(s, msg):
        if not skip(s):
            out.append(msg)

    for s in signals:
        if not s['decl']:
            add(s, f"{d.unit(s)} ('{s['label']}'): no SIGNAL line names its purpose and activation moment")
        if not (0 <= s['x'] < d.W * 32 and 0 <= s['y'] < d.H * 32):
            add(s, f"{d.unit(s)} is outside the map")

    for i, a in enumerate(signals):
        for b in signals[i + 1:]:
            if same_place(a, b) or visual(a) != visual(b):
                continue
            if a['decl'] and b['decl'] and a['decl']['purpose'] == b['decl']['purpose']:
                continue
            if not (skip(a) or skip(b)):
                out.append(f"identical signals at '{a['label']}' and '{b['label']}': "
                           f"use a distinct portal, pylon, landmark, beacon type or colour for each purpose")

    for tr in d.trigs:
        for a in tr['a']:
            typ = a[26]
            l = u32(a, 0)
            if typ == 39:
                ps = d.players(u32(a, 16), tr)
                g = u16(a, 24)
                for s in signals:
                    if s['o'] not in ps or not matches(g, s['id']):
                        continue
                    hit = l == 64 or d.at(s, l) or (s['created'] and l == s['loc'])
                    dest = u32(a, 20)
                    if hit and dest != l and not (d.rect(dest) and d.rect(dest) == d.rect(l)):
                        add(s, f"trigger {tr['i']}: moves signal at '{s['label']}' to '{d.lname(dest)}'; keep signals fixed")
            elif typ == 38:
                dest = u32(a, 20)
                for s in signals:
                    if (s['created'] and s['loc'] == dest) or (s['decl'] and s['decl']['loc'] == dest):
                        add(s, f"trigger {tr['i']}: moves the signal location '{d.lname(dest)}'; "
                               f"use a separate fixed location for the signal")

    # Removing a signal and creating the same kind elsewhere relocates it.
    removals = []
    for tr in d.trigs:
        for k, a in enumerate(tr['a']):
            if a[26] in (22, 23, 24, 25):
                ps = d.players(u32(a, 16), tr)
                g = u16(a, 24)
                l = u32(a, 0)
                for s in signals:
                    if s['o'] in ps and matches(g, s['id']) and (
                            a[26] in (22, 24) or l == 64 or d.at(s, l) or (s['created'] and s['loc'] == l)):
                        removals.append((s, tr, k))

    for s, old_tr, old_k in removals:
        for n, new_tr, new_k in created:
            if n is s or n['id'] != s['id']:
                continue
            if old_tr is new_tr and old_k > new_k:
                continue
            if same_place(s, n):
                continue
            related = old_tr is new_tr
            set_old = {u32(x, 20) for x in old_tr['a'] if x[26] == 13 and x[27] in (4, 6)}
            need_new = {c[16] for c in new_tr['c'] if c[15] == 11 and c[14] == 2}
            set_new = {u32(x, 20) for x in new_tr['a'] if x[26] == 13 and x[27] in (4, 6)}
            need_old = {c[16] for c in old_tr['c'] if c[15] == 11 and c[14] == 2}
            related = related or bool(set_old & need_new or set_new & need_old) or (
                bool(old_tr['c']) and old_tr['c'] == new_tr['c'])
            if not related and s['decl'] and n.get('decl'):
                related = s['decl']['purpose'] == n['decl']['purpose']
            if related and not (skip(s) or skip(n)):
                out.append(f"trigger {new_tr['i']}: removes signal at '{s['label']}' and recreates it at '{n['label']}'; "
                           f"keep each signal at its original position")


def run(path):
    from eudplib.bindings._rust import mpqapi
    from check_hero_own_color import sections, note
    data = bytes(mpqapi.MPQ.open(path).extract_file('staredit\\scenario.chk'))
    S = sections(data)
    return lines(analyze(S, note(path), reachable_grid(S)))


if __name__ == '__main__':
    rc = 0
    for p in sys.argv[1:]:
        print('###', p)
        for line in run(p):
            print(line)
            rc |= int(line.startswith('FAIL'))
    sys.exit(rc)
