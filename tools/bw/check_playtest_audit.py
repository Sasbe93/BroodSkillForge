#!/usr/bin/env python3
"""Playtest audit checks (predelivery checks 85-87).
   python3 tools/bw/check_playtest_audit.py MAP.scx [...]      (exit 1 on FAIL)

85 editor_variant: the design note records which terrain variant the user chose (TERRAIN_VARIANT:).
86 give_capture: every Give Units action lists what it transfers; buildings it hands to the player must be
   named as an intended reward in the map's own design note.
87 defence_start_army: in a hold/defence mission the placed starting army must not be at least as strong as
   all placed enemy forces together.

Design note lines:
  TERRAIN_VARIANT: <classic|free> :: <reason or user choice>
  GIVE_CAPTURE_OK: <location> :: <concrete reason>
  DEFENCE_START_ARMY_OK: <concrete reason>
"""
import os, re, sys, struct, json

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)

IDS = {int(k): v for k, v in json.load(open(os.path.join(ROOT, 'data', 'bw', 'bw_unit_ids.json'))).items()}
_W = json.load(open(os.path.join(ROOT, 'data', 'bw', 'tech', 'bw_weapons.json')))
WU = {int(k): v for k, v in _W['units'].items()}
WP = {int(k): v for k, v in _W['weapons'].items()}

RESOURCES = {176, 177, 178, 188}
SKIP = RESOURCES | {214, 33, 101, 202}          # resources, start location, spell/marker units
WORKERS = {7, 41, 64}
FACTORIES = {106, 111, 113, 114, 131, 132, 133, 154, 160, 167}
ARMY_RATIO = 1.0      # starting army power >= this times all placed enemy power fails a hold/defence mission
BUILDING_VALUE = 10   # a building the army must destroy adds this, plus its weapon damage


def u32(b, o): return struct.unpack_from('<I', b, o)[0]
def u16(b, o): return struct.unpack_from('<H', b, o)[0]
def building(t): return 106 <= t <= 201 or 203 <= t <= 214


def uname(t):
    return IDS.get(t, 'unit %d' % t).replace('_', ' ')


def matches(g, t):
    if g == 229: return t not in (214,)
    if g == 230: return t < 106 and t not in (33, 101, 202)
    if g == 231: return building(t)
    if g == 232: return t in FACTORIES
    return g == t


def own_note(path):
    """Only the design note that belongs to this map (never a sibling chapter's note)."""
    import glob
    lib = os.path.abspath(os.path.join(HERE, '..', 'lib'))
    if lib not in sys.path:
        sys.path.insert(0, lib)
    import design_brief
    d = os.path.dirname(os.path.abspath(path))
    notes = [f for f in glob.glob(os.path.join(d, '*esign*ote*.md')) if 'SECRET' not in os.path.basename(f).upper()]
    txt = ''
    for f in design_brief.select_map_notes(path):
        if len(notes) == 1 and os.path.basename(f).lower() != 'design_note.md' and f in notes:
            stem = os.path.splitext(os.path.basename(f))[0].lower().replace('design_note', '').strip('_- ')
            base = os.path.splitext(os.path.basename(path))[0].lower()
            if stem and stem not in base and base not in stem and not stem.startswith(base.split('_')[0]):
                continue
        if os.path.exists(f):
            txt += open(f, encoding='utf-8', errors='replace').read() + '\n'
    return txt


def declared(note, key):
    for m in re.finditer(r'^\s*(?:[-*]\s*)?' + re.escape(key) + r'\s*:\s*(.+?)\s*$', note or '', re.M):
        v = m.group(1).strip()
        if v and not re.search(r'<[^>]+>', v):
            return v
    return None


def concrete(text):
    return bool(text) and len(text.split()) >= 3 and not re.search(r'<[^>]+>', text)


class Map:
    def __init__(self, S):
        import check_story_delivery as csd
        self.S = S
        self.st = csd._strings(S)
        self.own = list(S.get('OWNR', bytes(12)))[:8]
        F = S.get('FORC', b'')
        self.force = list(F[:8]) if len(F) >= 8 else [0] * 8
        self.fflags = list(F[16:20]) if len(F) >= 20 else [0] * 4
        MR = S.get('MRGN', b'')
        self.locs = {}
        for i in range(len(MR) // 20):
            l, t, r, b, n, _ = struct.unpack_from('<IIIIHH', MR, i * 20)
            if l != r or t != b or n:
                self.locs[i + 1] = (l, t, r, b, self.st.get(n, '') or 'location %d' % (i + 1))
        U = S.get('UNIT', b'')
        self.units = []
        for i in range(len(U) // 36):
            x, y, t = struct.unpack_from('<HHH', U, i * 36 + 4)
            self.units.append(dict(id=t, x=x, y=y, o=U[i * 36 + 16]))
        self.gives = []
        self.creates = []
        T = S.get('TRIG', b'')
        for off in range(0, len(T) - len(T) % 2400, 2400):
            r = T[off:off + 2400]
            for k in range(64):
                a = r[320 + k * 32:352 + k * 32]
                if not a[26] or a[28] & 2:
                    continue
                if a[26] == 48:
                    self.gives.append(dict(i=off // 2400 + 1, loc=u32(a, 0), src=u32(a, 16), dst=u32(a, 20),
                                           unit=u16(a, 24), count=a[27]))
                if a[26] in (11, 44):
                    self.creates.append(dict(owner=u32(a, 16), unit=u16(a, 24), count=a[27]))

    def human(self):
        return {p for p in range(8) if self.own[p] == 6}

    def allied_with_human(self):
        hum = self.human()
        out = set(hum) | {p for p in range(8) if self.own[p] == 3}
        for p in range(8):
            f = self.force[p]
            if self.own[p] in (5, 6) and f < 4 and self.fflags[f] & 2 and any(self.force[h] == f for h in hum):
                out.add(p)
        return out

    def enemies(self):
        side = self.allied_with_human()
        return {p for p in range(8) if self.own[p] == 5 and p not in side}

    def resolve(self, spec, trig_owner=None):
        if spec < 8: return {spec}
        if spec == 17: return set(range(8))
        if 18 <= spec <= 21:
            return {p for p in range(8) if self.force[p] == spec - 18}
        return set()


def power(t):
    u = WU.get(t, {})
    dmg = 0
    for k in ('ground', 'air'):
        w = u.get(k)
        if w is not None and int(w) in WP:
            dmg = max(dmg, WP[int(w)].get('dmg', 0))
    if building(t):
        return BUILDING_VALUE + dmg
    if t in WORKERS:
        return 2
    return max(dmg, 3)


def check_editor_variant(note):
    v = declared(note, 'TERRAIN_VARIANT')
    required = bool(declared(note, 'BUILD_QUALITY'))
    if v is None:
        if required:
            return ['FAIL editor_variant: the design note does not record the terrain variant the user chose; present '
                    'both variants before building (classic editor placement: ISOM cliffs, stock ramps, placecheck; '
                    'free design with other ramps) and record TERRAIN_VARIANT: <classic|free> :: <user choice>']
        return ['OK   editor_variant (map predates BUILD_QUALITY: required; record TERRAIN_VARIANT for new maps)']
    kind = v.split('::')[0].strip().lower()
    if kind not in ('classic', 'free'):
        return ['FAIL editor_variant: TERRAIN_VARIANT must start with classic or free, found %r' % v[:80]]
    return ['OK   editor_variant (TERRAIN_VARIANT: %s)' % v[:80]]


def names_in_note(note, t):
    n = uname(t).lower()
    words = [w for w in re.split(r'[ _]', n) if w not in ('terran', 'protoss', 'zerg', 'hero', 'special', 'building')]
    short = ' '.join(words)
    text = (note or '').lower().replace('_', ' ')
    return bool(short) and (short in text or (len(words) > 1 and words[-1] in text and words[-1] not in ('colony',)))


def check_give_capture(m, note):
    out = []
    hum = m.human()
    bad = []
    listed = 0
    for g in m.gives:
        dst = m.resolve(g['dst'])
        if not (dst & hum):
            continue
        L = m.locs.get(g['loc'])
        if not L:
            continue
        src = m.resolve(g['src']) - dst
        inside = [u for u in m.units if u['o'] in src and L[0] <= u['x'] <= L[2] and L[1] <= u['y'] <= L[3]
                  and matches(g['unit'], u['id']) and u['id'] not in RESOURCES and u['id'] != 214]
        if g['count']:
            inside = inside[:g['count']] if g['unit'] != 229 else inside
        if not inside:
            continue
        listed += 1
        summary = ', '.join(sorted('%s (P%d)' % (uname(u['id']), u['o'] + 1) for u in inside))
        out.append('INFO give_capture: trigger %d gives %s in "%s" to the player: %s' % (g['i'], 'all' if not g['count'] else g['count'], L[4], summary))
        blds = sorted({u['id'] for u in inside if building(u['id'])})
        missing = [b for b in blds if not names_in_note(note, b)]
        if missing:
            ex = declared(note, 'GIVE_CAPTURE_OK')
            if ex and ex.lower().startswith(L[4].lower()) and concrete(ex.split('::', 1)[-1] if '::' in ex else ''):
                continue
            bad.append('trigger %d: Give Units in "%s" also hands %s to the player, but the design note does not '
                       'name %s as an intended reward; transfer only the intended units, or announce the building '
                       'capture as a reward (or declare GIVE_CAPTURE_OK: %s :: <concrete reason>)'
                       % (g['i'], L[4], ', '.join(uname(b) for b in missing), 'it' if len(missing) == 1 else 'them', L[4]))
    for b in bad:
        out.append('FAIL give_capture: ' + b)
    if not bad:
        out.append('OK   give_capture (%d Give Units action(s) to the player audited)' % listed)
    return out


def check_defence_army(m, note):
    mt = declared(note, 'MISSION_TYPE') or ''
    kind = mt.split('::')[0].strip().lower()
    if not re.search(r'hold|defen|surviv', kind):
        return ['OK   defence_start_army (not a hold/defence mission: MISSION_TYPE %r)' % kind]
    side = m.allied_with_human()
    hum = m.human()
    start = [u for u in m.units if u['o'] in hum and u['id'] not in SKIP and not building(u['id'])]
    enemy_players = m.enemies()
    enemy = [u for u in m.units if u['o'] in enemy_players and u['id'] not in SKIP]
    sp = sum(power(u['id']) for u in start)
    ep = sum(power(u['id']) for u in enemy)
    early = sum(power(c['unit']) * max(c['count'], 1) for c in m.creates if c['owner'] < 8 and c['owner'] in enemy_players
                and c['unit'] < 228)
    info = 'INFO defence_start_army: starting army power %d (%d units), placed enemy power %d (%d units/buildings), enemy trigger creations add %d' % (
        sp, len(start), ep, len(enemy), early)
    if not enemy:
        return [info, 'OK   defence_start_army (no placed enemy forces)']
    if sp >= ARMY_RATIO * ep:
        ex = declared(note, 'DEFENCE_START_ARMY_OK')
        if concrete(ex):
            return [info, 'OK   defence_start_army (deliberate overpower declared: %s)' % ex[:80]]
        return [info, 'FAIL defence_start_army: the starting army (power %d) is at least as strong as all placed enemy '
                'forces (power %d); in a hold/defence mission it could march out and destroy the enemy, so size it for '
                'holding (or declare DEFENCE_START_ARMY_OK: <concrete reason>)' % (sp, ep)]
    return [info, 'OK   defence_start_army (starting army power %d < placed enemy power %d)' % (sp, ep)]


def analyze(S, note):
    m = Map(S)
    return check_editor_variant(note) + check_give_capture(m, note) + check_defence_army(m, note)


def run(path):
    import check_story_delivery as csd
    try:
        S = csd._sections(path)
    except Exception as e:
        return ['FAIL playtest audit cannot read the map: %r' % (e,)]
    return analyze(S, own_note(path))


if __name__ == '__main__':
    rc = 0
    for p in sys.argv[1:]:
        print('###', p)
        for line in run(p):
            print(line)
            rc |= line.startswith('FAIL')
    sys.exit(rc)
