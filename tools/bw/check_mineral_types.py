#!/usr/bin/env python3
"""mineral_types (Sasbe t1051): a map uses all three mineral field types (176 Type 1, 177 Type 2, 178 Type 3) mixed
for visual variety, also inside each mineral line. FAIL: the map has 7+ fields and only one type (or a type used by
less than 15 % of the fields of a map with 12+ fields); WARN: a line of 4+ fields (fields within 6 tiles) uses one type.
Exception: MINERAL_TYPES_OK: <reason> in the design note.   python3 tools/bw/check_mineral_types.py MAP.scx"""
import sys, os, struct, glob, re
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib', 'bw')]
T = (176, 177, 178)

def run(path):
    from scximport import chk_sections
    S, _ = chk_sections(path); U = S['UNIT']
    F = [(struct.unpack_from('<H', U, i+8)[0], struct.unpack_from('<H', U, i+4)[0]/32, struct.unpack_from('<H', U, i+6)[0]/32)
         for i in range(0, len(U), 36) if struct.unpack_from('<H', U, i+8)[0] in T]
    note = ' '.join(open(f, encoding='utf-8', errors='replace').read() for f in glob.glob(os.path.join(os.path.dirname(os.path.abspath(path)), 'Design_Note*.md')))
    ok = re.search(r'MINERAL_TYPES_OK\s*:\s*\S.{10,}', note)
    if not F: return ['OK   mineral_types: no mineral fields']
    cnt = {t: sum(1 for f in F if f[0] == t) for t in T}
    used = [t for t in T if cnt[t]]
    bad = (len(F) >= 7 and len(used) == 1) or (len(F) >= 12 and any(cnt[t] < 0.15*len(F) for t in T))
    # mineral lines: clusters of fields within 6 tiles
    cl = []
    for f in F:
        hit = [c for c in cl if any(abs(f[1]-g[1]) <= 6 and abs(f[2]-g[2]) <= 6 for g in c)]
        if hit:
            for c in hit[1:]: hit[0].extend(c); cl.remove(c)
            hit[0].append(f)
        else: cl.append([f])
    mono = [(round(min(g[1] for g in c)), round(min(g[2] for g in c)), len(c)) for c in cl if len(c) >= 4 and len({g[0] for g in c}) == 1]
    R = [('OK  ' if not bad or ok else 'FAIL') + f' mineral_types: {len(F)} fields, Type 1/2/3 = {cnt[176]}/{cnt[177]}/{cnt[178]}'
         + (' (MINERAL_TYPES_OK)' if bad and ok else ' - mix all three types for visual variety (same amounts)' if bad else '')]
    if mono and not ok: R.append(f'WARN mineral_types: {len(mono)} mineral line(s) use one type only (x, y, fields): {mono[:8]}')
    return R

if __name__ == '__main__':
    bad = False
    for p in sys.argv[1:]:
        print('###', p)
        for l in run(p): print(l); bad |= l.startswith('FAIL')
    sys.exit(1 if bad else 0)
