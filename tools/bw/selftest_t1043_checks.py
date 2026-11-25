#!/usr/bin/env python3
"""Fixtures for Cold Reactor checks 69-73 (t1043, t1047), Q14 review claims, and sclib/missionkit helpers.
   python3 tools/bw/selftest_t1043_checks.py
"""
import os, sys, shutil, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bw'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'lib', 'bw'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'lib'))

import sclib, missionkit as K
import check_transport_spawn as CTS
import check_script_player_ai as CSPA
import check_takeover_base as CTB
import check_bunker_occupancy as CBO
import check_isolated_units as CIU
import check_review_claims as CRC

TMP = tempfile.mkdtemp(prefix='t1043_')
ok = True

def expect(label, lines, want_fail, substr='', want_warn=None):
    global ok
    has_fail = any(l.startswith('FAIL') for l in lines)
    has_warn = any(l.startswith('WARN') for l in lines)
    good = (has_fail == want_fail) and (not substr or any(substr in l for l in lines))
    if want_warn is not None:
        good &= (has_warn == want_warn)
    ok &= good
    print(('pass ' if good else 'WRONG') + f' {label}: {lines[0][:110]}')

def base_map(ts=0, fill=2):
    m = sclib.Map(64, 64, ts, fill, seed=7)
    m.build_terrain()
    m.ownr = [6, 5, 5, 0, 0, 0, 0, 0] + [0]*4
    m.side = [1, 0, 0, 7, 7, 7, 7, 7] + [4]*4
    m.forces = [0, 1, 1, 3, 3, 3, 3, 3]
    m.unit(sclib.STARTLOC, 12, 50, 0)
    m.unit(106, 10, 48, 0)
    m.startres = {0: (300, 100)}
    m.hyper = False
    return m

def write_case(name, m, notes=''):
    d = os.path.join(TMP, name)
    os.makedirs(d, exist_ok=True)
    mp = os.path.join(d, f'{name}.scx')
    dn = os.path.join(d, f'Design_Note_{name}.md')
    open(dn, 'w').write(notes)
    m.save(mp, name, name)
    return mp, dn

# 1. check_transport_spawn (69) + missionkit.overlord_drop + sclib.validate built-in sound\
m = base_map()
m.loc('Drop Site', 24, 24, 28, 28)
m.T([1], [m.ET(120)], [m.create(1, 42, 1, m.L('Drop Site')), m.create(1, 37, 3, m.L('Drop Site'))])
mp, dn = write_case('tp_bad', m, 'WAVE_SOURCE: Drop Site :: transport :: static spawn without moveloc or wav\n')
expect('transport_spawn: static drop without Move Location/WAV', CTS.run(mp), True, 'no Move Location')

open(dn, 'w').write('WAVE_SOURCE: Drop Site :: transport :: exempted test\nTRANSPORT_SPAWN_OK: Drop Site :: units drop onto beacon directly\n')
expect('transport_spawn: TRANSPORT_SPAWN_OK exempts', CTS.run(mp), False)

m2 = base_map()
m2.unit(57, 26, 26, 2)  # Hero Yggdrasill for P3
m2.loc('Drop Site', 24, 24, 28, 28)
m2.loc('Target', 10, 48, 16, 54)
K.overlord_drop(m2, 2, 'Drop Site', [(37, 4)], order_to='Target', conds=[m2.ET(120)])
mp2, _ = write_case('tp_good', m2, 'WAVE_SOURCE: Drop Site :: transport :: Hero Yggdrasill unload\n')
vinfo = sclib.validate(mp2)
expect('transport_spawn: missionkit.overlord_drop passes check + validate()', CTS.run(mp2), False)
assert vinfo['wavs'] >= 1, vinfo

# 2. check_script_player_ai (70)
m = base_map()
m.unit(131, 48, 12, 1)
m.town_ai(1, 'ZMEx', (48, 12))
m.unit(37, 20, 40, 1)  # far unit > 16 tiles on AI player P2
m.loc('Gate', 44, 16, 48, 20)
m.loc('Player', 10, 48, 16, 54)
K.waves(m, 1, [120], m.L('Gate'), m.L('Player'), [(37, 3)])
mp, dn = write_case('sp_bad', m, '')
expect('script_player_ai: AI player P2 owns far guard and waves', CSPA.run(mp), True, 'P2 (runs ZMEx)')

open(dn, 'w').write('SCRIPT_PLAYER_OK: P2 :: intentional single-slot test fixture for script player\n')
expect('script_player_ai: SCRIPT_PLAYER_OK exempts', CSPA.run(mp), False)

m2 = base_map()
m2.unit(131, 48, 12, 1)
m2.town_ai(1, 'ZMEx', (48, 12))
m2.unit(37, 20, 40, 2)  # far unit on P3 (no AI)
m2.loc('Gate', 44, 16, 48, 20)
m2.loc('Player', 10, 48, 16, 54)
K.waves(m2, 2, [120], m2.L('Gate'), m2.L('Player'), [(37, 3)])
mp2, _ = write_case('sp_good', m2, 'SCRIPT_PLAYER: P3 :: no AI :: scripted waves and road guards\n')
expect('script_player_ai: dedicated P3 no-AI slot passes', CSPA.run(mp2), False)

# 3. check_takeover_base (71)
m = base_map()
m.loc('Empty Fort', 34, 24, 52, 38)
for uid, x, y in [(106, 42, 30), (111, 38, 30), (109, 38, 34), (113, 46, 30)]:
    m.unit(uid, x, y, 2)
m.T([0], [m.ET(60)], [m.act(48, loc=m.L('Empty Fort'), player=2, unit=229, num=0, flags=0x04)])
mp, dn = write_case('tb_bad', m, '')
expect('takeover_base: handed-over base without minerals', CTB.run(mp), True, 'no minerals within 12 tiles')

open(dn, 'w').write('TAKEOVER_BARE_OK: Empty Fort :: forward logistics hub supplied by convoy\n')
expect('takeover_base: TAKEOVER_BARE_OK exempts', CTB.run(mp), False)

m2 = base_map()
m2.loc('Rich Fort', 34, 24, 52, 38)
for uid, x, y in [(106, 42, 30), (111, 38, 30), (109, 38, 34)]:
    m2.unit(uid, x, y, 2)
m2.unit(sclib.MINERAL, 36, 28, 11, 1500)
m2.T([0], [m2.ET(60)], [m2.act(48, loc=m2.L('Rich Fort'), player=2, unit=229, num=0, flags=0x04)])
mp2, _ = write_case('tb_good', m2, '')
expect('takeover_base: handed-over base with mineral within 12 tiles passes', CTB.run(mp2), False)

# 4. check_bunker_occupancy (72) + missionkit.load_bunker
m = base_map()
m.unit(125, 36, 36, 2)
for dx in (-1, 0, 1):
    m.unit(0, 36 + dx, 39, 2)
mp, dn = write_case('bk_warn', m, 'A bunker blocks the north road with three marines.\n')
expect('bunker_occupancy: nearby marines without EnBk -> WARN (no FAIL)', CBO.run(mp), False, 'WARN', want_warn=True)

open(dn, 'w').write('Three marines garrisoned in the bunker guard the road.\n')
expect('bunker_occupancy: design note claims garrison in bunker without EnBk -> FAIL', CBO.run(mp), True, 'in the bunker')

m2 = base_map()
m2.unit(125, 36, 36, 2)
for dx in (-1, 0, 1):
    m2.unit(0, 36 + dx, 39, 2)
m2.loc('Bunk', 34, 34, 38, 38)
m2.T([2], [m2.ET(10)], [m2.order(2, 0, m2.L('Bunk'), m2.L('Bunk'))])
mp2, _ = write_case('bk_ord', m2, '')
expect('bunker_occupancy: Order infantry onto tight bunker loc without EnBk -> FAIL', CBO.run(mp2), True, 'without EnBk')

m3 = base_map()
m3.unit(125, 36, 36, 2)
for dx in (-1, 0, 1):
    m3.unit(0, 36 + dx, 39, 2)
K.load_bunker(m3, 2, (36, 36))
mp3, _ = write_case('bk_good', m3, 'Three marines garrisoned in the bunker guard the road.\n')
expect('bunker_occupancy: missionkit.load_bunker passes cleanly', CBO.run(mp3), False, want_warn=False)

# 5. check_isolated_units (73)
m = sclib.Map(64, 64, 0, 2, seed=11)  # Badlands (has badlands.vf4)
m.blob(48, 16, 10, 3, 0.0)           # isolated HDIRT plateau (no ramp)
m.build_terrain()
m.ownr = [6, 5, 0, 0, 0, 0, 0, 0] + [0]*4
m.side = [1, 0, 7, 7, 7, 7, 7, 7] + [4]*4
m.forces = [0, 1, 3, 3, 3, 3, 3, 3]
m.unit(sclib.STARTLOC, 12, 50, 0)
m.unit(106, 10, 48, 0)
m.startres = {0: (300, 100)}
m.hyper = False
m.unit(37, 48, 16, 1)  # Zergling deep inside isolated plateau
mp, dn = write_case('iso_bad', m, '')
expect('isolated_units: zergling on unramped plateau -> FAIL', CIU.run(mp), True, 'unreachable on foot')

m_rng = sclib.Map(64, 64, 0, 2, seed=11)
m_rng.blob(48, 16, 10, 3, 0.0)
m_rng.build_terrain()
m_rng.ownr = [6, 5, 0, 0, 0, 0, 0, 0] + [0]*4
m_rng.side = [1, 0, 7, 7, 7, 7, 7, 7] + [4]*4
m_rng.forces = [0, 1, 3, 3, 3, 3, 3, 3]
m_rng.unit(sclib.STARTLOC, 12, 50, 0)
m_rng.unit(106, 10, 48, 0)
m_rng.startres = {0: (300, 100)}
m_rng.hyper = False
m_rng.unit(38, 42, 20, 1)  # Hydralisk near cliff edge within range of reachable ground
mp_rng, dn_rng = write_case('iso_rng', m_rng, '')
expect('isolated_units: ranged unit near cliff edge -> FAIL + WARN', CIU.run(mp_rng), True, 'unreachable on foot', want_warn=True)

open(dn_rng, 'w').write('ISOLATED_UNIT_OK: 42,20 :: high-ground Hydralisk ambushes guarding the valley approach below\n')
expect('isolated_units: ISOLATED_UNIT_OK exempts', CIU.run(mp_rng), False, want_warn=False)

# 6. check_review_claims Q14
m_nohero = base_map()
mp_nh, dn_nh = write_case('rc_q14', m_nohero, 'SIDE_OBJECTIVE: Bunker Cache :: reach :: reward\n')
sr_path = os.path.join(os.path.dirname(mp_nh), 'Self_Review_rc_q14.md')
open(sr_path, 'w').write(
    '# Self review\n\n'
    '## Q14 Reward weight vs effort\n'
    'Clearing the camp at (30, 30) gives a customised hero Alan Schezar variant to aid the assault.\n'
)
expect('review_claims: Q14 claims Alan Schezar hero when none exists -> FAIL', CRC.run(mp_nh), True, 'no hero or customised unit')

shutil.rmtree(TMP, ignore_errors=True)
print('SELFTEST', 'PASS' if ok else 'FAIL')
sys.exit(0 if ok else 1)
