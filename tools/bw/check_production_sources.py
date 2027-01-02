"""production_sources (predelivery check 90): every enemy pressure source names a producer that can make its units, with
the tech present, or an explained visible trigger source.
   WAVE_SOURCE: <source> :: <building|cave|edge|transport> :: <what the player sees> :: P2 :: <producer> -> <unit, unit> :: tech <building, building>
   WAVE_SOURCE: <source> :: <kind> :: <what the player sees> :: P2 :: trigger -> <unit, unit> :: visible <what the player sees>
   Use P3/P2 when script player P3 owns the wave and P2 owns its buildings. Use tech none when no tech is needed.
   python3 tools/bw/check_production_sources.py MAP.scx|Design_Note_X.md [...]"""
import json
import math
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [HERE, os.path.join(ROOT, 'tools', 'lib'), os.path.join(ROOT, 'tools', 'lib', 'bw'), os.path.join(ROOT, 'tools', 'ranked', 'bw')]

from check_classic_placement import entries, own_notes

T = json.load(open(os.path.join(ROOT, 'data', 'bw', 'tech', 'bw_techtree.json'), encoding='utf8'))
DATA = {u['id']: u for u in T['units']}
IDS = {int(k): v.replace('_', ' ') for k, v in json.load(open(os.path.join(ROOT, 'data', 'bw', 'bw_unit_ids.json'))).items()}
EQ = {int(k): v for k, v in T['equivalents'].items()}
ADDON = {107: 106, 108: 106, 115: 114, 117: 116, 118: 116, 120: 113}
COMBAT_AIR = {8, 12, 43, 44, 60, 62, 70, 71, 72, 58, 47, 45, 9}
USAGE = 'WAVE_SOURCE: <source> :: <kind> :: <what the player sees> :: P2 :: <producer> -> <units> :: tech <buildings|none>'


def norm(s):
    s = re.sub(r'\x03|\x04|\x05|\x06|\x07|\x08|[\x00-\x08\x0e-\x1f]', '', s or '')
    s = s.lower().replace('_', ' ').replace('’', "'").strip().strip('*. ')
    s = re.sub(r'^(?:\d+\s*[x×]?\s+)', '', s)
    s = re.sub(r'^(?:terran|zerg|protoss)\s+', '', s)
    s = re.sub(r'\s*\((?:unit|tank mode)\)', '', s)
    return re.sub(r'\s+', ' ', s).strip()


BUILDINGS, UNITS = {}, {}
for i, u in DATA.items():
    if u['kind'] in ('building', 'addon'):
        BUILDINGS.setdefault(norm(u['name']), i)
    else:
        UNITS.setdefault(norm(u['name']), i)
BUILDINGS.update({'robotics': 155, 'templar hall': 165, 'queen nest': 138})
UNITS.update({'tank': 5, 'siege tank tank mode': 5})


def lookup(table, text):
    n = norm(text)
    if n in table:
        return table[n]
    for cut in (('ies', 'y'), ('es', ''), ('s', '')):
        if n.endswith(cut[0]) and n[:-len(cut[0])] + cut[1] in table:
            return table[n[:-len(cut[0])] + cut[1]]
    return None


def name(i):
    return DATA[i]['name'] if i in DATA else IDS.get(i, 'unit %d' % i)


def variants(i):
    out = {i}
    stack = [i]
    while stack:
        for e in EQ.get(stack.pop(), []):
            if e not in out:
                out.add(e)
                stack.append(e)
    return out


def routes(uid, seen=()):
    """[(building producer, required buildings)] for a unit, following morphs and merges."""
    u = DATA.get(uid)
    if not u or uid in seen:
        return []
    out = []
    req = set(u.get('requires', []))
    for p in u.get('produced_by', []):
        if p in DATA and DATA[p]['kind'] == 'building':
            for b in sorted(variants(p)):
                out.append((b, frozenset(req)))
        elif p in DATA:
            for b, r in routes(p, seen + (uid,)):
                out.append((b, frozenset(req | set(r))))
    return out


def concrete(s, n=4):
    return bool(s) and not re.search(r'<[^>]*>', s) and not re.search(r'\b(TODO|TBD)\b', s, re.I) and len(re.findall(r"[A-Za-z][\w'-]*", s)) >= n


def split(s):
    return [x.strip() for x in re.split(r',|;|\s+\+\s+|\s+and\s+', s) if x.strip()]


def parse(note):
    """Return (records, failures, legacy source names)."""
    records, F, legacy = [], [], []
    for raw in entries(note, 'WAVE_SOURCE'):
        p = [x.strip() for x in raw.split('::')]
        src = p[0]
        if len(p) <= 3:
            legacy.append(src)
            continue
        if len(p) != 6:
            F.append("'%s': expected six fields: %s" % (src, USAGE))
            continue
        if any(re.search(r'<[^>]*>', x) or not x for x in p):
            F.append("'%s': empty field or template placeholder; fill in every field" % src)
            continue
        m = re.fullmatch(r'P([1-8])(?:\s*/\s*P([1-8]))?', p[3], re.I)
        if not m:
            F.append("'%s': player must be P1-P8, or P3/P2 for a script player using another player's buildings; found %r" % (src, p[3]))
            continue
        player = int(m.group(1)) - 1
        owner = int(m.group(2)) - 1 if m.group(2) else player
        if '->' not in p[4]:
            F.append("'%s': write '<producer> -> <units>' or 'trigger -> <units>'" % src)
            continue
        prod, us = [x.strip() for x in p[4].split('->', 1)]
        trigger = prod.lower() == 'trigger'
        units = []
        bad = False
        categories = []
        for x in split(us):
            i = lookup(UNITS, x)
            if i is not None:
                units.append(i)
                continue
            n = norm(x)
            if n in ('combat air', 'air units', 'combat aircraft', 'air force', 'air army'):
                categories.append(x)
            else:
                F.append("'%s': unknown unit type %r; name specific units" % (src, x))
                bad = True
        if not units and not categories:
            F.append("'%s': no unit types named" % src)
            bad = True
        tech = []
        if trigger:
            vm = re.match(r'visible\s+(.+)$', p[5], re.I)
            if not vm or not concrete(vm.group(1)):
                F.append("'%s': trigger source needs 'visible <what the player sees at the spawn and why the units come from there>'" % src)
            if categories:
                F.append("'%s': name the specific unit types of the trigger spawn" % src)
            records.append(dict(src=src, player=player, owner=owner, trigger=True, producer=None, units=units, tech=[]))
            continue
        pid = lookup(BUILDINGS, prod)
        if pid is None:
            F.append("'%s': unknown producer building %r" % (src, prod))
            continue
        tm = re.match(r'tech\s+(.+)$', p[5], re.I)
        if not tm:
            F.append("'%s': last field must be 'tech <building, building>' or 'tech none'" % src)
            bad = True
        elif tm.group(1).strip().lower() != 'none':
            for x in split(tm.group(1)):
                b = lookup(BUILDINGS, x)
                if b is None:
                    F.append("'%s': unknown tech building %r" % (src, x))
                    bad = True
                else:
                    tech.append(b)
        if p[1].lower() not in ('building', 'cave', 'edge', 'transport'):
            F.append("'%s': unknown source kind %r" % (src, p[1]))
            bad = True
        for c in categories:
            race = DATA[pid]['race']
            possible = sorted({b for u in COMBAT_AIR if u in DATA and DATA[u]['race'] == race for b, _r in routes(u)})
            if pid in possible:
                F.append("'%s': %s can produce combat air, but name the specific unit types instead of %r so that their tech can be checked" % (src, name(pid), c))
            else:
                F.append("'%s': %s does not produce %s; use %s and name specific unit types" % (src, name(pid), c, ', '.join(name(b) for b in possible)))
        needed = set()
        for u in units:
            rr = [r for b, r in routes(u) if b == pid]
            if not rr:
                possible = list(dict.fromkeys(b for b, _r in routes(u)))
                F.append("'%s': %s cannot produce %s; possible producers: %s. Name the right producer or declare an explained visible trigger source"
                         % (src, name(pid), name(u), ', '.join(name(b) for b in possible) or 'none (trigger source)'))
                continue
            needed |= set(rr[0])
        listed = set(tech) | {pid}
        for r in sorted(needed):
            if not any(r in variants(x) or x in variants(r) for x in listed):
                F.append("'%s': %s is required for the claimed units but is not listed under tech" % (src, name(r)))
        records.append(dict(src=src, player=player, owner=owner, trigger=False, producer=pid, units=units,
                            tech=sorted(set(tech) | needed), bad=bad))
    return records, F, legacy


def has(available, b):
    return any(x in available for x in variants(b))


def attached(a, p):
    if ADDON.get(a['id']) != p['id'] or a['o'] != p['o']:
        return False
    linked = bool(a.get('rel', 0) & 0x200 and p.get('rel', 0) & 0x200 and a.get('link') == p.get('serial') and p.get('link') == a.get('serial'))
    return linked or (abs((a['x'] - p['x']) - 96) <= 2 and abs((a['y'] - p['y']) - 16) <= 2)


def distance(rect, u):
    l, t, r, b = rect
    dx = max(l - u['x'], 0, u['x'] - r)
    dy = max(t - u['y'], 0, u['y'] - b)
    return math.hypot(dx, dy) / 32


def required(note):
    return any(v.lower().startswith('required') for v in entries(note, 'BUILD_QUALITY'))


def analyse(S, note):
    import check_playtest_audit as A
    records, F, legacy = parse(note)
    m = A.Map(S)
    units = m.units
    raw = S.get('UNIT', b'')
    for n, u in enumerate(units):
        u['serial'] = struct.unpack_from('<I', raw, n * 36)[0]
        u['rel'] = struct.unpack_from('<H', raw, n * 36 + 10)[0]
        u['link'] = struct.unpack_from('<I', raw, n * 36 + 32)[0]
    strict = required(note)
    locs = {}
    for i, loc in m.locs.items():
        locs.setdefault(loc[4].strip().lower(), i)

    for r in records:
        src = r['src']
        if r['player'] not in m.enemies():
            F.append("'%s': P%d is not an enemy computer player" % (src, r['player'] + 1))
        if r['trigger']:
            continue
        owned = [u for u in units if u['o'] == r['owner']]
        avail = {u['id'] for u in owned}
        producers = [u for u in owned if u['id'] == r['producer']]
        li = locs.get(src.strip().lower())
        if li is not None:
            nearby = [u for u in producers if distance(m.locs[li][:4], u) <= 16]
            if producers and not nearby:
                F.append("'%s': P%d has %s, but none within 16 tiles of this source; name the producer of this base or outpost"
                         % (src, r['owner'] + 1, name(r['producer'])))
            producers = nearby
        if not producers and not any(src_msg.startswith("'%s': P%d has " % (src, r['owner'] + 1)) for src_msg in F):
            F.append("'%s': P%d has no %s on the map; place the producer or correct the design note" % (src, r['owner'] + 1, name(r['producer'])))
        for b in r['tech']:
            if not has(avail, b):
                F.append("'%s': P%d lacks required or listed tech building %s" % (src, r['owner'] + 1, name(b)))
            elif b in ADDON:
                candidates = [u for u in owned if u['id'] == b]
                parents = producers if ADDON[b] == r['producer'] else [u for u in owned if u['id'] == ADDON[b]]
                if not any(attached(a, p) for a in candidates for p in parents):
                    F.append("'%s': %s is not attached to %s of P%d" % (src, name(b), name(ADDON[b]), r['owner'] + 1))

    if strict or records:
        for src in legacy:
            if src.lower() == 'none' and not records:
                continue
            if strict and not any(r['src'].lower() == src.lower() for r in records):
                F.append("'%s': WAVE_SOURCE does not name its producer and unit types; use %s, or 'trigger -> <units> :: visible ...'" % (src, USAGE))

        # Every actual enemy wave must be covered by the audit of its own location.
        TR = S.get('TRIG', b'')
        audited_none = any(re.match(r'^none\s*::', l, re.I) for l in entries(note, 'WAVE_SOURCE'))
        missing = {}
        enemy = m.enemies()
        for off in range(0, len(TR) - len(TR) % 2400, 2400):
            tr = TR[off:off + 2400]
            conds = [tr[k * 20:(k + 1) * 20] for k in range(16) if tr[k * 20 + 15]]
            owners = {q for q in range(8) if tr[2372 + q]}
            for k in range(64):
                a = tr[320 + k * 32:352 + k * 32]
                if a[26] not in (11, 44) or a[28] & 2:
                    continue
                loc, spec, uid = struct.unpack_from('<I', a, 0)[0], struct.unpack_from('<I', a, 16)[0], struct.unpack_from('<H', a, 24)[0]
                if uid >= 228 or uid in (33, 101):
                    continue
                ps = m.resolve(spec)
                if spec == 13:
                    ps = owners
                for p in sorted(ps & enemy):
                    lname = m.locs[loc][4] if loc in m.locs else 'location %d' % loc
                    here = [r for r in records if r['src'].strip().lower() == lname.strip().lower() and r['player'] == p]
                    if any(uid in r['units'] for r in here):
                        continue
                    # A transport created together with a drop is part of that drop.
                    actions = [tr[320 + j * 32:352 + j * 32] for j in range(64)]
                    others = [struct.unpack_from('<H', x, 24)[0] for x in actions if x[26] in (11, 44) and not x[28] & 2 and struct.unpack_from('<H', x, 24)[0] != uid]
                    if uid in (11, 42, 69) and any(any(o in r['units'] for r in here) for o in others):
                        continue
                    # Units placed at game start are initial setup, not pressure waves.
                    initial = bool(conds) and all(c[15] == 22 or (c[15] == 12 and struct.unpack_from('<I', c, 8)[0] <= 5) for c in conds)
                    if initial:
                        continue
                    missing.setdefault((lname, p), set()).add(uid)
        for (lname, p), us in sorted(missing.items()):
            F.append("'%s': trigger creates %s for P%d, which no production or trigger audit lists for this source and player"
                     % (lname, ', '.join(name(u) for u in sorted(us)), p + 1))
        if strict:
            ai = set()
            for off in range(0, len(TR) - len(TR) % 2400, 2400):
                tr = TR[off:off + 2400]
                owners = {q for q in range(8) if tr[2372 + q]}
                for k in range(64):
                    a = tr[320 + k * 32:352 + k * 32]
                    if a[26] in (15, 16, 47) and not a[28] & 2:
                        spec = struct.unpack_from('<I', a, 16)[0]
                        ai |= (m.resolve(spec) if spec == 17 or 18 <= spec <= 21 or (spec < 8 and spec != 0) else owners) & enemy
            for p in sorted(ai):
                if not any(p in (r['player'], r['owner']) for r in records):
                    F.append("P%d runs an enemy AI but no WAVE_SOURCE audit names its producers and units; add one per enemy base or outpost" % (p + 1))
    return F


def report(F, n=''):
    if F:
        return ['FAIL production_sources: %s' % f for f in F]
    return ['OK   production_sources: %s' % (n or 'every audited pressure source matches its producer and tech or is an explained visible trigger source')]


def run(path):
    note = own_notes(path)
    if not required(note) and not any(len(l.split('::')) > 3 for l in entries(note, 'WAVE_SOURCE')):
        return ['OK   production_sources: older map without BUILD_QUALITY; add the audit when updating it']
    from scximport import chk_sections
    S, _ = chk_sections(path)
    return report(analyse(S, note))


if __name__ == '__main__':
    rc = 0
    for p in sys.argv[1:]:
        try:
            if p.lower().endswith('.md'):
                note = open(p, encoding='utf-8-sig').read()
                rec, F, legacy = parse(note)
                for src in legacy:
                    if src.lower() != 'none':
                        F.append("'%s': no producer and unit types; use %s" % (src, USAGE))
                if not rec and not F:
                    F.append('no WAVE_SOURCE audit found')
                out = report(F, 'planned sources are consistent; the built map is checked at delivery')
            else:
                out = run(p)
        except Exception as e:
            out = ['FAIL production_sources: %s: %s' % (type(e).__name__, e)]
        print('\n'.join(out))
        rc |= int(any(l.startswith('FAIL') for l in out))
    sys.exit(rc)
