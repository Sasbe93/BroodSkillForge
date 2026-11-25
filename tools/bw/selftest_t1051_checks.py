#!/usr/bin/env python3
"""Fixtures for the t1051/t1052 checks and fixes: black tiles (check 74 + fix_black_tiles + intake repair),
mineral type mix (check 75, sclib.mix_mineral_types), player slots (check 76, trigsim slot model) and the staged-spawn
preserve fix in sclib (a preserved spawner trigger must stay a timer after staging).
   python3 tools/bw/selftest_t1051_checks.py"""
import os, sys, struct, shutil, tempfile, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
for p in ('tools/bw', 'tools/lib/bw', 'tools/lib'): sys.path.insert(0, os.path.join(ROOT, p))
import sclib
import check_black_tiles as CBT, check_mineral_types as CMT, check_player_slots as CPS
import trigsim
from scximport import chk_sections, load_scx

TMP = tempfile.mkdtemp(prefix='t1051_'); ok = True
def expect(label, lines, want_fail, substr=''):
    global ok
    has_fail = any(l.startswith('FAIL') for l in lines)
    good = has_fail == want_fail and (not substr or any(substr in l for l in lines))
    ok &= good; print(('pass ' if good else 'WRONG') + f' {label}: {lines[0][:110]}')
def truth(label, cond, info=''):
    global ok
    ok &= bool(cond); print(('pass ' if cond else 'WRONG') + f' {label}' + (f' [{info}]' if info else ''))

def base_map(name, minerals=8, mix=True, p4_units=False, p4_slot=False):
    m = sclib.Map(64, 64, 2, 2, seed=7); m.build_terrain()          # ice, like the maps the users edit
    m.ownr = [6, 5, 5, 5 if p4_slot else 0, 0, 0, 0, 0] + [0]*4
    m.side = [1, 0, 0, 1, 7, 7, 7, 7] + [4]*4; m.forces = [0, 1, 1, 1, 3, 3, 3, 3]
    m.unit(sclib.STARTLOC, 12, 50, 0); m.unit(106, 10, 48, 0); m.unit(sclib.STARTLOC, 50, 12, 1); m.unit(131, 48, 10, 1)
    m.unit(sclib.STARTLOC, 50, 50, 2)
    for k in range(minerals): m.unit(176, 4, 40+k, 11)
    if p4_units: m.unit(0, 30, 30, 3)
    if p4_slot: m.unit(sclib.STARTLOC, 30, 12, 3)
    m.mix_minerals = mix; m.startres = {0: (50, 0)}
    m.T([0], [m.ALWAYS()], [m.text('hello')])
    path = os.path.join(TMP, name + '.scx'); m.save(path, name, 'fixture'); return path

# ---- 74 black tiles: a clean map passes; nulls written into MTXM fail; the fixer repairs only those tiles
good = base_map('clean')
expect('74 clean map', CBT.run(good), False)
from blacktiles import Tileset
d = open(good, 'rb').read()
S, _ = chk_sections(good); W, H = struct.unpack('<HH', S['DIM ']); ts = struct.unpack('<H', S['ERA '])[0] % 8
T = Tileset(ts); mt = bytearray(S['MTXM'][:W*H*2]); holes = [(20, 20), (21, 20), (40, 33)]
for x, y in holes: struct.pack_into('<H', mt, (y*W+x)*2, 0)
import fix_black_tiles as FBT
raw = FBT.chk_raw(good); raw2 = FBT.patch_chk(raw, 'MTXM', bytes(mt))
bad = os.path.join(TMP, 'holes.scx'); shutil.copy(good, bad)
from eudplib.bindings._rust import mpqapi
tc = os.path.join(TMP, 'x.chk'); open(tc, 'wb').write(raw2); mq = mpqapi.MPQ.open(bad); mq.add_file('staredit\\scenario.chk', tc, True); del mq
expect('74 map with 3 null tiles', CBT.run(bad), True, '3 null terrain tile')
fixed = os.path.join(TMP, 'fixed.scx')
r = subprocess.run([sys.executable, 'tools/bw/fix_black_tiles.py', bad, '--out', fixed], capture_output=True, text=True)
expect('74 after fix_black_tiles', CBT.run(fixed), False)
S2, _ = chk_sections(fixed); a, b = S['MTXM'][:W*H*2], S2['MTXM'][:W*H*2]
diff = [(i % W, i // W) for i in range(W*H) if a[2*i:2*i+2] != b[2*i:2*i+2]]
truth('74 fixer changes only the null tiles (neighbours, units, doodads untouched)', set(diff) <= set(holes) and S2['UNIT'] == S['UNIT'] and S2.get('DD2 ') == S.get('DD2 '), diff)
m2, _ = load_scx(bad)
truth('74 intake: scximport.load_scx repairs the null tiles on import', getattr(m2, 'black_fix', None) and len(m2.black_fix) == 3, getattr(m2, 'black_fix', None))

# ---- 75 mineral types
expect('75 eight fields of one type', CMT.run(base_map('mono', mix=False)), True)
expect('75 the same fields mixed by Map.save', CMT.run(base_map('mixed')), False)
before = [(4, 40+k) for k in range(8)]
mm = chk_sections(base_map('mixed2'))[0]['UNIT']
got = [(struct.unpack_from('<H', mm, i+8)[0], struct.unpack_from('<I', mm, i+20)[0]) for i in range(0, len(mm), 36) if struct.unpack_from('<H', mm, i+8)[0] in (176, 177, 178)]
truth('75 mixing keeps count and amounts', len(got) == 8 and len({u for u, _ in got}) >= 2 and len({r for _, r in got}) == 1, got)

# ---- 76 player slots
expect('76 P4 owns units without a start location / OWNR', CPS.run(base_map('noslot', p4_units=True)), True, 'P4')
expect('76 P4 with a start location and OWNR computer', CPS.run(base_map('slot', p4_units=True, p4_slot=True)), False)
s = trigsim.Sim(os.path.join(TMP, 'noslot.scx'))
truth('76 trigsim: units of a closed slot are not created', 3 not in s.active and s.inactive_units == 1)

# ---- sclib staging: a preserved spawner keeps spawning (staged trigger carries Preserve too)
m = sclib.Map(64, 64, 2, 2, seed=7); m.build_terrain()
m.ownr = [6, 5, 5, 0, 0, 0, 0, 0] + [0]*4; m.side = [1, 0, 0, 7, 7, 7, 7, 7] + [4]*4; m.forces = [0, 1, 1, 3, 3, 3, 3, 3]
m.unit(sclib.STARTLOC, 12, 50, 0); m.unit(106, 10, 48, 0); m.unit(sclib.STARTLOC, 50, 12, 1); m.unit(131, 48, 10, 1); m.unit(sclib.STARTLOC, 50, 50, 2)
m.startres = {0: (50, 0)}
li = m.loc('Nest', 40, 40, 44, 44)
m.T([2], [m.cond(3, loc=li, player=1, qty=5, unit=35, cmp=1)], [m.create(1, 35, 1, li), m.wait(20000), m.act(3, flags=0x04)])
p = os.path.join(TMP, 'preserve.scx'); m.save(p, 'preserve', 'fixture')
TR = chk_sections(p)[0]['TRIG']
stag = [t for t in range(0, len(TR), 2400) if TR[t+2372+1] and any(TR[t+320+k*32+26] == 44 for k in range(64))]
truth('sclib: the staged Create Unit trigger of a preserved spawner is preserved too', stag and all(any(TR[t+320+k*32+26] == 3 for k in range(64)) for t in stag), len(stag))
print('ALL OK' if ok else 'SOME WRONG'); sys.exit(0 if ok else 1)
