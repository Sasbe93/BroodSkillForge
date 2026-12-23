#!/usr/bin/env python3
"""Fixtures for the ring-context judgement of ramp and cliff doodads (tools/lib/bw/rampctx.py,: 'the Ice tileset
has no ramps'). The pixel seam limit (DOODAD_EDGE_PEAK 15) rejected every Ice ramp, Blizzard's own included (peaks
47-59); rampctx judges those doodads by the high/low/edge classes of the tiles around them instead.
  python3 tools/bw/selftest_rampctx.py        (exit 1 if a fixture misbehaves; needs the Ice tileset files)
Synthetic 24x24 Ice scenarios, no map files needed:
  good      Ice ramp 0 whose ring has exactly the classes of Blizzard's placements        -> check reports nothing
  flat      the same ramp pasted onto flat low snow                                       -> check FAILs it
  cliff     mine entrance 8 pasted onto flat ground                                       -> check FAILs it
  seams     seams.doodad_seams reports the flat paste as 'ring' and leaves the good ramp alone
Set ICE_REF_CHK to a directory of Blizzard Ice campaign .chk files to also require every placement there to pass."""
import sys, os, struct, glob
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(H))
sys.path.insert(0, H); sys.path.insert(0, os.path.join(ROOT, 'tools', 'lib', 'bw')); os.chdir(ROOT)
import rampctx
from sclib import doodad_catalog_all, TOOLS
ok = True
def expect(name, cond, info=''):
    global ok
    ok &= bool(cond); print(('pass ' if cond else 'WRONG') + f' {name} {info}')

TS = 6; W = Hh = 24; ctx = rampctx.load(TS)
cv5 = open(f'{TOOLS}/tileset/ice.cv5', 'rb').read()
def group_of(types):
    for g in range(len(cv5)//52):
        if struct.unpack_from('<H', cv5, g*52)[0] in types and struct.unpack_from('<H', cv5, g*52+20)[0]: return g
    raise SystemExit('no cv5 group for %s' % (types,))
G = {'H': group_of(set(ctx['high'])), 'L': group_of(set(ctx['low'])), 'E': group_of({0, 1, 6, 7, 14})}
cat, _ = doodad_catalog_all(TS)

def scenario(did, ring_from_template):
    c = cat[did]; x0, y0 = 8, 8; cl = ['L']*(W*Hh)
    if ring_from_template:
        for k, want in ctx['ramps'][str(did)]['ring'].items():
            dx, dy = map(int, k.split(',')); cl[(y0+dy)*W+x0+dx] = want
    mt = [G[c_]*16 for c_ in cl]
    S = {'DIM ': struct.pack('<HH', W, Hh), 'ERA ': struct.pack('<H', TS), 'MTXM': struct.pack(f'<{W*Hh}H', *mt),
         'DD2 ': struct.pack('<HHHBB', did, x0*32+c['w']*16, y0*32+c['h']*16, 12, 0)}
    return S

bad, judged = rampctx.check(scenario(0, True))
expect('good: Ice ramp 0 in a Blizzard-like ring passes', not bad and judged, str(bad))
bad, judged = rampctx.check(scenario(0, False))
expect('flat: Ice ramp 0 on flat snow fails', bad and bad[0][2] < rampctx.CHECK_NEED, str(bad))
bad, judged = rampctx.check(scenario(8, False))
expect('cliff: mine entrance 8 on flat snow fails', bad, str(bad))
try:
    import seams
    out_good = seams.doodad_seams(scenario(0, True)) if hasattr(seams, 'doodad_seams') else None
    out_bad = seams.doodad_seams(scenario(0, False)) if hasattr(seams, 'doodad_seams') else None
    if out_good is not None:
        expect('seams: good ramp not reported', not [b for b in out_good if b[0] == 0], str(out_good)[:120])
        expect("seams: flat paste reported as 'ring'", any('ring' in str(b[-1]) for b in out_bad), str(out_bad)[:120])
except Exception as e:
    expect('seams: doodad_seams runs on the synthetic scenario', False, repr(e)[:160])

# Ice deco doodad false positives vs real wrong-ground pastes (check 26)
try:
    import json as _j
    _dc = _j.load(open(os.path.join(ROOT, 'data', 'bw', 'doodad_categories.json')))
    expect('doodad_categories: Ice mine entrance 8 in spawn_source', 8 in _dc['tilesets']['ice']['spawn_source'])
    import seams
    def deco_scenario(bg_types, did):
        g = group_of(bg_types); c = cat[did]; x0 = y0 = 8; mt = [g*16]*(W*Hh)
        for r in range(c['h']):
            for col in range(c['w']):
                if struct.unpack_from('<H', cv5, (c['g']+r)*52+20+col*2)[0]: mt[(y0+r)*W+x0+col] = (c['g']+r)*16+col
        return {'DIM ': struct.pack('<HH', W, Hh), 'ERA ': struct.pack('<H', TS), 'MTXM': struct.pack(f'<{W*Hh}H', *mt),
                'DD2 ': struct.pack('<HHHBB', did, x0*32+c['w']*16, y0*32+c['h']*16, 12, 0)}
    s_good = deco_scenario({2}, 60)
    expect('ice deco on native snow not flagged by seams/peaks', not seams.doodad_seams(s_good) and not seams.doodad_peaks(s_good),
           str((seams.doodad_seams(s_good), seams.doodad_peaks(s_good))))
    for lbl, bg, did in [('snow rock 60 on dirt', {8}, 60), ('snow rock 59 on ice', {4}, 59)]:
        s_bad = deco_scenario(bg, did)
        expect(f'wrong-ground {lbl} still fails seams & peaks', seams.doodad_seams(s_bad) and seams.doodad_peaks(s_bad))
    import sclib, missionkit as MK
    if os.path.exists(sclib._isomtool()):
        m = sclib.Map(96, 96, TS, 2)
        rampctx.iso_poly(m, [(28, 22), (68, 22), (76, 30), (68, 56), (28, 56), (20, 48)], 3)
        m.build_terrain()
        ramps = MK.auto_ramps(m, MK.TerrainInfo(m), 48, 38, 18, angles=[180, 0, 90, 270], need=2)
        sec = {'DIM ': struct.pack('<HH', m.W, m.H), 'ERA ': struct.pack('<H', m.ts), 'MTXM': m.mtxm, 'DD2 ': b''.join(m.dd2)}
        expect('missionkit.auto_ramps places Ice ramps via rampctx with 0 seams', len(ramps) >= 2 and not seams.doodad_seams(sec), str(ramps))
except Exception as e:
    expect('ice deco / auto_ramps tests ran', False, repr(e)[:160])

ref = os.environ.get('ICE_REF_CHK')
if ref:
    from check_start_setup import read_chk, sections
    for p in sorted(glob.glob(os.path.join(ref, '*.chk'))):
        S = sections(read_chk(p))
        if struct.unpack('<H', S['ERA '])[0] & 7 != TS: continue
        bad, judged = rampctx.check(S)
        expect(f'Blizzard {os.path.basename(p)[:40]}: all {len(judged)} context doodads pass', not bad, str(bad)[:120])
# composite ramp interface regression (issue #6): touching border between two ramp-sized doodads is skipped
import numpy as np
_f = np.zeros((16, 20, 4, 4, 3), dtype=np.float32)
_f[:, 10:, :, :, :] = 40.0  # sharp colour jump across x=9|10 interface between two 6x6 ramp halves
_e_raw = seams.border_edges(_f, 4, 4, 6, 6)
_skip = {(10 + a, 4 + b) for a in range(6) for b in range(6)}
_e_comp = seams.border_edges(_f, 4, 4, 6, 6, skip=_skip)
expect('composite ramp interface skipped by seams.border_edges',
      max(_e_raw) > 15.0 and (not _e_comp or max(_e_comp) < 1.0),
      (round(max(_e_raw), 1), round(max(_e_comp), 1) if _e_comp else 0.0))

print('RESULT selftest_rampctx:', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
