#!/usr/bin/env python3
"""Saved-map fixtures for classic editor placement and loud ramp failures."""
import contextlib
import io
import os
import shutil
import struct
import sys
import tempfile
import warnings
from unittest import mock

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path[:0] = [os.path.join(ROOT, p) for p in ('tools/bw', 'tools/lib/bw', 'tools/lib', 'tools/ranked/bw')]
import check_classic_placement as C
import missionkit as K
import sclib

TMP = tempfile.mkdtemp(prefix='classic_placement_')
W = H = 64
CAT, CV5 = sclib.doodad_catalog_all(0)
COUNT = 0
FAILS = []


def find_tile(walkable, buildable=None, height=0):
    for g in range(1, len(CV5) // 52):
        typ, f = struct.unpack_from('<HH', CV5, g * 52)
        if typ != 1 and struct.unpack_from('<H', CV5, g * 52 + 20)[0]:
            if (not f & 4) == walkable and (buildable is None or (not f & 128) == buildable) and f & 0x600 == height:
                return g * 16
    raise AssertionError('no matching terrain')


GROUND = find_tile(True, True)
BLOCKED = find_tile(False, False)
UNBUILDABLE = find_tile(True, False)
HIGH = find_tile(True, True, 0x400)


class Fixture:
    def __init__(self):
        self.m = sclib.Map(W, H, 0, 2)
        self.grid = [GROUND] * (W * H)
        self.m.isom = b'\0' * ((W // 2 + 1) * (H + 1) * 8)
        self.m.dd2 = []
        self.m.ownr = [6, 5, 0, 0, 0, 0, 0, 0] + [0] * 4
        self.m.side = [1, 0] + [7] * 10
        self.m.startres = {0: (200, 50)}
        self.m.unit(sclib.STARTLOC, 18, 20, 0)
        self.m.unit(106, 20, 20, 0)
        self.m.unit(176, 12, 20, 11, 1500)
        self.m.unit(188, 20, 13, 11, 5000)
        self.m.unit(7, 18, 21, 0)

    def put(self, x, y, t):
        self.grid[y * W + x] = t

    def doodad(self, did, x0, y0, record=True, paint=True):
        c = CAT[did]
        for r in range(c['h']):
            for col in range(c['w']):
                off = (c['g'] + r) * 52 + 20 + col * 2
                if paint and struct.unpack_from('<H', CV5, off)[0]:
                    self.put(x0 + col, y0 + r, (c['g'] + r) * 16 + col)
        if record:
            self.m.dd2.append(struct.pack('<HHHBB', did, (x0 + c['w'] // 2) * 32, (y0 + c['h'] // 2) * 32, 0, 0))

    def save(self, note='TERRAIN_VARIANT: classic :: editor-compatible placement'):
        global COUNT
        COUNT += 1
        d = os.path.join(TMP, str(COUNT))
        os.makedirs(d)
        self.m.mtxm = struct.pack(f'<{W * H}H', *self.grid)
        path = os.path.join(d, 'Fixture.scx')
        with open(os.path.join(d, 'Design_Note_Fixture.md'), 'w', encoding='utf8') as f:
            f.write(note + '\n')
        with contextlib.redirect_stdout(io.StringIO()):
            self.m.save(path, 'Fixture', 'Placement fixture')
        return path


def expect(label, f, bad=None, note=None):
    path = f.save() if note is None else f.save(note)
    lines = C.run(path)
    failed = any(x.startswith('FAIL') for x in lines)
    good = (not failed) if bad is None else (failed and any(bad in x for x in lines if x.startswith('FAIL')))
    check(label, good, lines)


def check(label, good, detail=''):
    print(('ok   ' if good else 'FAIL ') + label)
    if not good:
        print('     ', detail)
        FAILS.append(label)


def main():
    f = Fixture()
    f.m.gas_building(110, 0, 20, 13)
    f.m.unit(8, 40, 40, 0)
    f.put(40, 40, BLOCKED)
    f.doodad(0, 44, 44)
    f.doodad(4, 50, 44)
    expect('valid base, gas building, air unit and doodads 0 and 4 pass', f)

    for uid, label in ((177, 'mineral field'), (178, 'mineral field'), (188, 'geyser'), (111, 'building')):
        for terrain, name, text in ((BLOCKED, 'impassable terrain', 'unwalkable'), (UNBUILDABLE, 'unbuildable terrain', 'not buildable'), (0, 'void', 'void')):
            f = Fixture()
            if uid == 188:
                f.m.units.pop(3)
                f.m.unit(uid, 40, 12, 11, 5000)
                f.put(40, 12, terrain)
            else:
                f.m.unit(uid, 40, 12, 11 if uid in C.MINERALS else 0)
                f.put(40, 12, terrain)
            expect('%s on %s fails' % (label, name), f, text)

    f = Fixture(); f.put(12, 20, BLOCKED)
    expect('script-forced mineral on impassable ground fails', f, 'mineral_plan')
    f = Fixture(); f.m.unit(111, 62, 40, 0)
    expect('building outside map fails', f, 'outside the map')
    f = Fixture(); f.m.unit(111, 1200, 1200, 0, pixel=True)
    expect('misaligned building fails', f, 'not aligned')
    f = Fixture(); f.m.unit(111, 40, 30, 0); f.put(40, 30, HIGH)
    expect('building across elevations fails', f, 'more than one elevation')
    f = Fixture(); f.m.unit(176, 12, 20, 11, 1500)
    expect('overlapping resources fail', f, 'overlaps')
    f = Fixture(); f.m.unit(0, 40, 40, 0); f.put(40, 40, BLOCKED)
    expect('ground unit on impassable terrain fails', f, 'unwalkable')
    f = Fixture(); f.m.unit(0, 40, 40, 0); f.put(40, 40, 0)
    expect('ground unit on void fails', f, 'void')
    f = Fixture(); f.m.unit(0, 21, 21, 0)
    expect('ground unit inside a building fails', f, 'stands inside')
    f = Fixture(); f.doodad(0, 44, 44); f.m.unit(111, 44, 44, 0)
    expect('building on doodad 0 fails', f, 'is a doodad')
    f = Fixture(); f.doodad(4, 44, 44, paint=False)
    expect('doodad without matching terrain fails', f, 'does not show this doodad')
    f = Fixture(); f.doodad(0, 44, 44); f.doodad(0, 44, 44)
    expect('overlapping doodads fail', f, 'overlaps doodad 0')
    invalid = next(i for i in range(1000) if i not in CAT)
    from scximport import chk_sections
    S = dict(chk_sections(Fixture().save())[0])
    S['DD2 '] = S.get('DD2 ', b'') + struct.pack('<HHHBB', invalid, 40 * 32, 40 * 32, 0, 0)
    bad = C.analyse(S)
    check('doodad absent from tileset fails', any('not a doodad' in x for x in bad), bad)
    f = Fixture(); f.put(18, 20, BLOCKED)
    expect('blocked town-hall ring fails', f, 'town hall needs')
    f = Fixture(); f.m.unit(176, 17, 21, 11, 1500)
    expect('mineral too close to town hall fails', f, 'free tile(s) to the town hall')
    f = Fixture(); f.m.unit(188, 40, 40, 11, 5000)
    for y in range(39, 43):
        for x in range(39, 45):
            if not (39 < x < 45 and x >= 40 and x < 44 and 39 < y < 42):
                f.put(x, y, BLOCKED)
    expect('fully enclosed geyser fails', f, 'workers cannot reach')
    f = Fixture()
    for x in range(10, 16):
        f.put(x, 18, BLOCKED); f.put(x, 22, BLOCKED)
    for y in range(18, 23):
        f.put(10, y, BLOCKED); f.put(15, y, BLOCKED)
    expect('mineral cut off from its town hall fails', f, 'workers cannot walk')

    f = Fixture(); f.put(12, 20, BLOCKED)
    expect('valid variant is enforced like classic', f, 'unwalkable', 'TERRAIN_VARIANT: valid :: editor-compatible placement')
    fresh = Fixture(); fresh.put(12, 20, BLOCKED)
    path = fresh.save('TERRAIN_VARIANT: free :: user chose flexible terrain')
    lines = C.run(path)
    check('free variant keeps its own placement rules', not any(x.startswith('FAIL') for x in lines), lines)
    with open(os.path.join(os.path.dirname(path), 'Design_Note_Fixture.md'), 'w', encoding='utf8') as fh:
        fh.write('TERRAIN_VARIANT: classic :: editor-compatible placement\n')
    import predelivery_check
    with contextlib.redirect_stdout(io.StringIO()):
        lines = predelivery_check.run_safe(path)
    check('predelivery runs classic placement', any(x.startswith('FAIL classic_placement') for x in lines), [x for x in lines if 'classic' in x])

    def plateau(ts=0):
        m = sclib.Map(128, 96, ts, 2, seed=4242)
        m.blob(100, 24, 15, 3, 0.3)
        m.build_terrain()
        return m, K.TerrainInfo(m)

    m, ti = plateau()
    got = K.auto_ramps(m, ti, 100, 24, 15, angles=[135, 200], need=2)
    check('automatic ramps still place full-size ramps', len(got) == 2, got)

    for ts in (0, 3, 4, 5):
        m, ti = plateau(0)
        m.ts = ts
        try:
            with mock.patch.object(K, 'ramp_ids', return_value=[]), mock.patch.object(K.rampctx, 'load', return_value=None):
                K.auto_ramps(m, ti, 100, 24, 15, angles=[135, 200], need=2)
            check('missing full-size ramps fail on tileset %d' % ts, False)
        except RuntimeError as e:
            check('missing full-size ramps fail on tileset %d' % ts, sclib.TSNAMES[ts] in str(e) and 'no full-size ramp' in str(e), e)
        except Exception as e:
            check('missing full-size ramps fail on tileset %d' % ts, False, repr(e))

    m, ti = plateau()
    with mock.patch.object(K, 'place_ramp', return_value=None), mock.patch.object(K.rampctx, 'place_ramp_ctx', return_value=None):
        try:
            K.auto_ramps(m, ti, 100, 24, 15, angles=[135], need=1)
            check('no usable ramp position fails', False)
        except RuntimeError as e:
            check('no usable ramp position fails', 'no ramp could be placed' in str(e), e)
    m, ti = plateau()
    check('zero requested ramps does nothing', K.auto_ramps(m, ti, 100, 24, 15, angles=[], need=0) == [])
    m, ti = plateau()
    calls = [0]
    real = K.place_ramp
    ctx_real = K.rampctx.place_ramp_ctx

    def limited(fn):
        def inner(*a, **kw):
            if calls[0]:
                return None
            r = fn(*a, **kw)
            if r:
                calls[0] += 1
            return r
        return inner

    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter('always')
        with mock.patch.object(K, 'place_ramp', side_effect=limited(real)), mock.patch.object(K.rampctx, 'place_ramp_ctx', side_effect=limited(ctx_real)):
            got = K.auto_ramps(m, ti, 100, 24, 15, angles=[135, 200], need=2)
    check('partial ramp placement warns', len(got) == 1 and any('placed only 1 of 2' in str(w.message) for w in ws), (got, ws))


if __name__ == '__main__':
    try:
        main()
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    print('SELFTEST', 'FAIL' if FAILS else 'PASS', len(FAILS))
    sys.exit(1 if FAILS else 0)
