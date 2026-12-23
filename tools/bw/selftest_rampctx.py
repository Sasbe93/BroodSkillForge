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


# Twilight ring-context fixtures (issue #14): 8x7 temple ramps 154/155/161/162, 6x4 ramps 0/1, 4x4 cliffs 156/157/163/164
try:
    TW = 7; tw_ctx = rampctx.load(TW)
    expect('twilight: ramp_context_twilight.json loads', tw_ctx is not None)
    tw_cv5 = open(f'{TOOLS}/tileset/twilight.cv5', 'rb').read()
    def tw_group_of(types):
        for g in range(len(tw_cv5)//52):
            if struct.unpack_from('<H', tw_cv5, g*52)[0] in types and struct.unpack_from('<H', tw_cv5, g*52+20)[0]: return g
        raise SystemExit('no twilight cv5 group for %s' % (types,))
    TW_G = {'H': tw_group_of({16}), 'L': tw_group_of({15}), 'E': tw_group_of({32})}
    tw_cat, _ = doodad_catalog_all(TW)
    def tw_scenario(did, ring_from_template, bg='L'):
        c = tw_cat[did]; x0, y0 = 8, 8; cl = [bg]*(W*Hh)
        if ring_from_template:
            for k, want in tw_ctx['ramps'][str(did)]['ring'].items():
                dx, dy = map(int, k.split(',')); cl[(y0+dy)*W+x0+dx] = want
        mt = [TW_G[c_]*16 for c_ in cl]
        for r in range(c['h']):
            for col in range(c['w']):
                if struct.unpack_from('<H', tw_cv5, (c['g']+r)*52+20+col*2)[0]: mt[(y0+r)*W+x0+col] = (c['g']+r)*16+col
        return {'DIM ': struct.pack('<HH', W, Hh), 'ERA ': struct.pack('<H', TW), 'MTXM': struct.pack(f'<{W*Hh}H', *mt),
                'DD2 ': struct.pack('<HHHBB', did, x0*32+c['w']*16, y0*32+c['h']*16, 12, 0)}

    for did in (154, 155, 161, 162, 0, 1):
        expect(f'twilight: is_ramp({did}) is True', rampctx.is_ramp(tw_ctx, did))
    for did in (156, 157, 163, 164):
        expect(f'twilight: is_ramp({did}) is False (cliff deco)', not rampctx.is_ramp(tw_ctx, did))

    for did in (154, 155, 161, 162):
        sg = tw_scenario(did, True)
        bad_g, judged_g = rampctx.check(sg)
        expect(f'twilight good: ramp {did} in valid ring passes rampctx/seams/peaks',
               not bad_g and judged_g and not seams.doodad_seams(sg) and not seams.doodad_peaks(sg, 15.0),
               str((bad_g, seams.doodad_seams(sg), seams.doodad_peaks(sg, 15.0))))
        sb_lo = tw_scenario(did, False, bg='L')
        sb_hi = tw_scenario(did, False, bg='H')
        expect(f'twilight flat: ramp {did} on flat low/high ground fails seams with ring',
               any('ring' in str(b[-1]) for b in seams.doodad_seams(sb_lo))
               and any('ring' in str(b[-1]) for b in seams.doodad_seams(sb_hi)))

    # Negative: wrong cliff orientation (154 placed into 155's ring) must FAIL
    c154 = tw_cat[154]; x0 = y0 = 8; cl_wrong = ['L']*(W*Hh)
    for k, want in tw_ctx['ramps']['155']['ring'].items():
        dx, dy = map(int, k.split(',')); cl_wrong[(y0+dy)*W+x0+dx] = want
    mt_w = [TW_G[c_]*16 for c_ in cl_wrong]
    s_wrong = {'DIM ': struct.pack('<HH', W, Hh), 'ERA ': struct.pack('<H', TW), 'MTXM': struct.pack(f'<{W*Hh}H', *mt_w),
               'DD2 ': struct.pack('<HHHBB', 154, x0*32+c154['w']*16, y0*32+c154['h']*16, 12, 0)}
    expect('twilight wrong-orientation: ramp 154 in 155 ring fails seams',
           any('ring' in str(b[-1]) for b in seams.doodad_seams(s_wrong)), str(seams.doodad_seams(s_wrong)))

    # Negative: non-context Twilight doodad pasted onto wrong ground still fails raw pixel seams & peaks
    g_flag = tw_group_of({15}); c_nc = tw_cat[75]; x0 = y0 = 8; mt_nc = [g_flag*16]*(W*Hh)
    for r in range(c_nc['h']):
        for col in range(c_nc['w']):
            if struct.unpack_from('<H', tw_cv5, (c_nc['g']+r)*52+20+col*2)[0]: mt_nc[(y0+r)*W+x0+col] = (c_nc['g']+r)*16+col
    s_nc = {'DIM ': struct.pack('<HH', W, Hh), 'ERA ': struct.pack('<H', TW), 'MTXM': struct.pack(f'<{W*Hh}H', *mt_nc),
            'DD2 ': struct.pack('<HHHBB', 75, x0*32+c_nc['w']*16, y0*32+c_nc['h']*16, 12, 0)}
    expect('twilight non-context doodad 75 on flagstones still fails pixel seams & peaks',
           bool(seams.doodad_seams(s_nc)) and bool(seams.doodad_peaks(s_nc, 15.0)),
           str((seams.doodad_seams(s_nc), seams.doodad_peaks(s_nc, 15.0))))

    import sclib, missionkit as MK
    if os.path.exists(sclib._isomtool()):
        m = sclib.Map(96, 96, TW, 15)
        rampctx.iso_poly(m, [(28, 22), (68, 22), (76, 30), (68, 56), (28, 56), (20, 48)], 16)
        m.build_terrain()
        ramps = MK.auto_ramps(m, MK.TerrainInfo(m), 48, 38, 18, angles=[180, 0, 90, 270], need=2)
        sec = {'DIM ': struct.pack('<HH', m.W, m.H), 'ERA ': struct.pack('<H', m.ts), 'MTXM': m.mtxm, 'DD2 ': b''.join(m.dd2)}
        expect('missionkit.auto_ramps places Twilight FLAG->HFLAG ramps via rampctx with 0 seams & 0 peaks',
               len(ramps) >= 2 and not seams.doodad_seams(sec) and not seams.doodad_peaks(sec, 15.0),
               str((ramps, seams.doodad_seams(sec), seams.doodad_peaks(sec, 15.0))))

    tw_ref = os.environ.get('TWILIGHT_REF_CHK')
    if tw_ref:
        from check_start_setup import read_chk, sections
        for p in sorted(glob.glob(os.path.join(tw_ref, '*.chk'))):
            S = sections(read_chk(p))
            if struct.unpack('<H', S['ERA '])[0] & 7 != TW: continue
            bad, judged = rampctx.check(S)
            expect(f'Blizzard Twilight {os.path.basename(p)[:40]}: all {len(judged)} context doodads pass', not bad, str(bad)[:120])
except Exception as e:
    expect('twilight rampctx tests ran', False, repr(e)[:160])

print('RESULT selftest_rampctx:', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
