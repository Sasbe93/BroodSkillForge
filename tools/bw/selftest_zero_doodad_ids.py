#!/usr/bin/env python3
"""Regression fixtures: CV5 type 1 doodads are recognised whatever their doodad id, including id 0."""
import ast
import contextlib
import io
import json
import os
import re
import shutil
import struct
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
os.chdir(ROOT)
sys.path[:0] = [os.path.join(ROOT, p) for p in ('tools/bw', 'tools/lib/bw', 'tools/lib', 'tools/ranked/bw')]
import sclib
import resback
import rampctx
import predelivery_check as P
import bw_ramp_size
import ramp_clusters
import ramp_survey
import terrain_keylocs
import quality_metrics

FAILS = []
COUNT = 0


def eq(name, got, want):
    global COUNT
    COUNT += 1
    if got == want:
        print('ok   ' + name)
    else:
        print(f'FAIL {name}: got {got!r}, expected {want!r}')
        FAILS.append(name)


def doodad_truth_tests(source, filename):
    """Return lines where a CV5 doodad id is tested for truthiness."""
    tree = ast.parse(source, filename)
    names = {'did'}
    headers = {}
    for n in ast.walk(tree):
        if isinstance(n, (ast.Assign, ast.For, ast.AnnAssign)):
            value = n.value if not isinstance(n, ast.For) else n.iter
            text = ast.unparse(value) if value is not None else ''
            targets = n.targets if isinstance(n, ast.Assign) else [n.target]
            if re.search(r"""['"]<9H['"]""", text):
                for t in targets:
                    if isinstance(t, (ast.Tuple, ast.List)) and len(t.elts) >= 7 and isinstance(t.elts[6], ast.Name):
                        names.add(t.elts[6].id)
                    elif isinstance(t, ast.Name):
                        headers.setdefault(t.id, set()).add(6)
    found = []

    def walk(n):
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not):
            walk(n.operand)
        elif isinstance(n, ast.BoolOp):
            for v in n.values:
                walk(v)
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == 'bool' and n.args:
            walk(n.args[0])
        elif isinstance(n, ast.Name) and n.id in names and isinstance(n.ctx, ast.Load):
            found.append(n.lineno)
        elif (isinstance(n, ast.Subscript) and isinstance(n.value, ast.Name) and n.value.id in headers
              and isinstance(n.slice, ast.Constant) and n.slice.value in headers[n.value.id]):
            found.append(n.lineno)

    for n in ast.walk(tree):
        if isinstance(n, (ast.If, ast.While, ast.IfExp)):
            # Nested conditional statements are visited separately; whole expressions may overlap.
            walk(n.test)
        elif isinstance(n, (ast.Assign, ast.Return)):
            v = n.value
            if isinstance(v, ast.BoolOp):
                walk(v)
        elif isinstance(n, ast.comprehension):
            for c in n.ifs:
                walk(c)
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == 'bool':
            walk(n)
    return sorted(set(found))


TMP = tempfile.mkdtemp(prefix='zero_doodad_')
SERIAL = 0
W = H = 64


def tiles(ts):
    with open(resback.TS + resback.ERA[ts] + '.cv5', 'rb') as f:
        return f.read()


def header(d, g):
    return struct.unpack_from('<9H', d, g * 52)


def find_doodad(d, did):
    for g in range(len(d) // 52):
        h = header(d, g)
        if h[0] == 1 and h[6] == did:
            return g, h[7], h[8]
    raise AssertionError(f'no doodad {did}')


def ground(d, height):
    for g in range(len(d) // 52):
        t, f = struct.unpack_from('<2H', d, g * 52)
        level = 2 if f & 0x400 else 1 if f & 0x200 else 0
        if t != 1 and not f & 4 and level == height:
            return g
    raise AssertionError('no ground')


def make_map(ts, doodads, flat=False, dd2_only=False, dd2_flags=0):
    """Save a real .scx with the repository builder. doodads: (doodad id or raw terrain marker, x, y)."""
    global SERIAL
    SERIAL += 1
    d = tiles(ts)
    low, high = ground(d, 0), ground(d, 2)
    edge = 30
    flat_ground = ground(d, 1) if flat else low
    grid = [[flat_ground if flat else (low if y >= edge else high) for _ in range(W)] for y in range(H)]
    dd = []
    for did, x0, y0 in doodads:
        if did == 'terrain':
            for y in range(y0, y0 + 5):
                for x in range(x0, x0 + 8):
                    grid[y][x] = low if (flat or y >= edge) else high
            continue
        g, w, h = find_doodad(d, did)
        y0 = edge - h // 2 if y0 is None else y0
        if dd2_only:
            dd.append(struct.pack('<HHHBB', did, (x0 * 32 + (w // 2) * 32), edge * 32, 12, dd2_flags))
            continue
        for r in range(h):
            for c in range(w):
                grid[y0 + r][x0 + c] = g + r
    m = sclib.Map(W, H, ts, 0)
    m.mtxm = struct.pack(f'<{W * H}H', *(g * 16 for row in grid for g in row))
    m.isom = b'\0' * ((W // 2 + 1) * (H + 1) * 8)
    m.dd2 = dd
    m.ownr[0] = 6
    m.ownr[1] = 5; m.side[1] = 0
    m.startres = {0: (200, 50)}
    m.side[0] = 1
    m.unit(sclib.STARTLOC, 8, 52, 0)
    path = os.path.join(TMP, f'Case{SERIAL}.scx')
    with contextlib.redirect_stdout(io.StringIO()):
        m.save(path, f'Case{SERIAL}', 'Doodad identifier fixture')
    return path


def preview(path):
    s = P.secs(path)
    ts = struct.unpack('<H', s['ERA '][:2])[0] & 7
    idx = terrain_keylocs.select(s, tiles(ts), ts)
    return [(r['reason']) for c in idx['crops'] for r in c['reasons'] if r['category'] == 'ramp']


def sizes(cl):
    return [tuple(c[:2]) for c in cl]


def check(path):
    return bw_ramp_size.check(path)[0]


def status(F):
    return len(F), [f[len('ramp_size: '):] if f.startswith('ramp_size: ') else f for f in F]


def synthetic():
    """Exercise the same files without depending on installed game tilesets."""
    d = os.path.join(TMP, 'synthetic')
    os.makedirs(d)
    data = bytearray(52 * 2048)

    def put(g, typ, flags, did, w, h):
        for r in range(max(1, h if typ == 1 else 1)):
            struct.pack_into('<9H', data, (g + r) * 52, typ, flags, 0, 0, 0, 0, did, w, h)

    put(1, 0, 0x400, 0, 0, 0)
    put(2, 0, 0, 0, 0, 0)
    put(10, 1, 0x200, 900, 8, 5)
    put(20, 1, 0x200, 901, 8, 5)
    put(30, 1, 0x200, 902, 4, 4)
    put(40, 1, 0x200, 0, 8, 5)
    put(50, 16, 0x200, 0, 8, 5)   # terrain group with ramp-like dimensions is still not a doodad
    put(60, 1, 0x200, 0, 3, 3)
    with open(os.path.join(d, 'badlands.cv5'), 'wb') as f:
        f.write(data)

    from eudplib.bindings._rust import mpqapi

    base = make_map(6, [])
    s0 = dict(P.secs(base))

    def path_for(groups, extra_dd=b''):
        global SERIAL
        SERIAL += 1
        grid = [[1 if y < 30 else 2 for _ in range(W)] for y in range(H)]
        for x0, g, w, h in groups:
            for r in range(h):
                for c in range(w):
                    grid[28 + r][x0 + c] = g + r if header(data, g)[0] == 1 else g
        s = dict(s0)
        s['ERA '] = struct.pack('<H', 0)
        s['MTXM'] = struct.pack(f'<{W * H}H', *(g << 4 for row in grid for g in row))
        s['TILE'] = s['MTXM']
        s['DD2 '] = extra_dd
        chk = b''.join(k.encode('latin1') + struct.pack('<I', len(v)) + v for k, v in s.items())
        p = os.path.join(d, f'S{SERIAL}.scx')
        with open(p + '.chk', 'wb') as f:
            f.write(chk)
        m = mpqapi.MPQ.create(p, 16)
        m.add_file('staredit\\scenario.chk', p + '.chk')
        del m
        return p

    old = resback.TS
    try:
        p = {
            'zero': path_for([(10, 40, 8, 5)]),
            'one': path_for([(10, 10, 8, 5)]),
            'small': path_for([(10, 40, 8, 5), (40, 30, 4, 4)]),
            'terrain': path_for([(10, 50, 8, 5)]),
            'tiny': path_for([(10, 60, 3, 3)]),
            'dd': path_for([], struct.pack('<HHHBB', 900, 14 * 32, 30 * 32, 12, 0)),
            'ddzero': path_for([], struct.pack('<HHHBB', 0, 14 * 32, 30 * 32, 12, 0)),
            'dddisabled': path_for([], struct.pack('<HHHBB', 0, 14 * 32, 30 * 32, 12, 0x80)),
        }
        resback.TS = d + os.sep
        for label in ('zero', 'one'):
            eq(f'synthetic {label}: ramp sizes', sizes(bw_ramp_size.clusters(p[label])), [(8, 5)])
            eq(f'synthetic {label}: gate', check(p[label]), [])
            eq(f'synthetic {label}: ranked clusters', sizes(ramp_clusters.clusters(p[label])), [(8, 5)])
            eq(f'synthetic {label}: preview', len(preview(p[label])), 1)
        did0 = 0
        eq('synthetic zero: metrics', quality_metrics.terrain(P.secs(p['zero']), W, H)[1:3], (40, {did0}))
        eq('synthetic nonzero: metrics', quality_metrics.terrain(P.secs(p['one']), W, H)[1:3], (40, {900}))
        surv = ramp_survey.ramps(p['zero'])
        eq('synthetic zero: survey ids', sorted({k[1] for k in surv}), [0])
        F = check(p['small'])
        eq('synthetic small ramp still fails', (len(F), [f.removeprefix('ramp_size: ').split(' - ')[0] for f in F]),
           (1, ['small ramps [(4, 4)]']))
        for label in ('terrain', 'tiny'):
            eq(f'synthetic {label}: no clusters', bw_ramp_size.clusters(p[label]), [])
            eq(f'synthetic {label}: no ranked clusters', ramp_clusters.clusters(p[label]), [])
            F = check(p[label])
            eq(f'synthetic {label}: gate fails', (len(F), sum('no ramps at all' in f for f in F)), (1, 1))
            eq(f'synthetic {label}: preview', preview(p[label]), [])
        eq('synthetic terrain: metrics', quality_metrics.terrain(P.secs(p['terrain']), W, H)[1:3], (0, set()))
        eq('synthetic terrain: survey', dict(ramp_survey.ramps(p['terrain'])), {})
        eq('synthetic DD2 nonzero preview', len(preview(p['dd'])), 1)
        eq('synthetic DD2 zero preview', len(preview(p['ddzero'])), 1)
        eq('synthetic disabled DD2 zero preview', preview(p['dddisabled']), [])
        return p
    finally:
        resback.TS = old


def real():
    for ts in range(8):
        d = tiles(ts)
        g, w, h = find_doodad(d, 0)
        p = make_map(ts, [(0, 12, None)])
        used = sum(1 for t in struct.unpack(f'<{W*H}H', P.secs(p)['MTXM']) if header(d, t >> 4)[0] == 1)
        eq(f'{resback.ERA[ts]}: metrics count doodad 0',
           quality_metrics.terrain(P.secs(p), W, H)[1:3], (used, {0}))
        eq(f'{resback.ERA[ts]}: survey counts doodad 0',
           sorted({k[1] for k in ramp_survey.ramps(p)}), [0])

    for label, did in (('zero', 0), ('nonzero', 1)):
        p = make_map(6, [(did, 12, None)])
        eq(f'ice {label}: ramp sizes', sizes(bw_ramp_size.clusters(p)), [(8, 5)])
        eq(f'ice {label}: ramp-size gate', check(p), [])
        eq(f'ice {label}: ranked clusters', sizes(ramp_clusters.clusters(p)), [(8, 5)])
        eq(f'ice {label}: preview', len(preview(p)), 1)

    p = make_map(6, [(0, 12, None)], dd2_only=True)
    eq('ice DD2-only zero: preview', len(preview(p)), 1)
    p = make_map(6, [(1, 12, None)], dd2_only=True)
    eq('ice DD2-only nonzero: preview', len(preview(p)), 1)

    p = make_map(6, [(0, 12, 40)], flat=True)
    eq('ice flat zero doodad: no ramp', bw_ramp_size.clusters(p), [])
    F = check(p)
    eq('ice flat zero doodad: gate', (len(F), sum('no ramps at all' in f for f in F)), (1, 1))
    eq('ice flat zero doodad: preview', preview(p), [])

    p = make_map(6, [])
    F = check(p)
    eq('ice no ramps: gate', (len(F), sum('no ramps at all' in f for f in F)), (1, 1))

    p = make_map(6, [(0, 12, None), (8, 40, None)])
    eq('ice cliff decoration 8 stays excluded', sizes(bw_ramp_size.clusters(p)), [(8, 5)])
    eq('ice ramp 0 plus cliff decoration: gate', check(p), [])

    p = make_map(7, [(0, 12, None)])
    eq('twilight zero is a small 6x4 ramp', sizes(bw_ramp_size.clusters(p)), [(6, 4)])
    F = check(p)
    eq('twilight small zero ramp fails', (len(F), sorted(f.removeprefix('ramp_size: ').split(';')[0].split(' - ')[0] for f in F)),
       (2, ['only 0/1 ramps normal size (>=8x5)', 'small ramps [(6, 4)]']))


def main():
    try:
        for source, name, want in (
            ("if typ == 1 and did:\n pass\n", 'bad name', 1),
            ("hd = struct.unpack_from('<9H', d, 0)\nok = hd[0] == 1 and hd[6]\n", 'bad header', 1),
            ("hd = struct.unpack_from('<9H', d, 0)\nif hd[0] == 1 and not bool(hd[6]): pass\n", 'bad bool', 1),
            ("if typ == 1 and did not in cliff: pass\n", 'membership', 0),
            ("if did is not None and did == 0: pass\n", 'explicit', 0),
            ("if not sid: pass\n", 'other value', 0),
        ):
            eq('source scan: ' + name, len(doodad_truth_tests(source, '<fixture>')), want)
        bad = []
        for base, dirs, files in os.walk(os.path.join(ROOT, 'tools')):
            dirs[:] = [x for x in dirs if x not in ('__pycache__', 'tileset')]
            for fn in files:
                if not fn.endswith('.py') or fn.startswith('selftest'):
                    continue
                path = os.path.join(base, fn)
                with open(path, encoding='utf8', errors='replace') as f:
                    src = f.read()
                if not re.search(r'9H|\bdid\b', src):
                    continue
                try:
                    hits = doodad_truth_tests(src, path)
                except SyntaxError:
                    continue
                bad += [f'{os.path.relpath(path, ROOT)}:{n}' for n in hits]
        eq('repository tools never test CV5 doodad ids for truthiness', bad, [])

        real_available = all(os.path.isfile(os.path.join(resback.TS, t + '.cv5')) for t in resback.ERA)
        if not real_available:
            raise SystemExit('FAIL selftest_zero_doodad_ids: install the tileset files (docs/bw-terrain-setup.md)')
        synthetic()
        real()
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    print(f'RESULT selftest_zero_doodad_ids: {COUNT - len(FAILS)}/{COUNT} passed')
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
