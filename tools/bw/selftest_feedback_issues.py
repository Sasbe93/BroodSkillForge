#!/usr/bin/env python3
"""Regression fixtures for BroodForge feedback issues (#4, #5, #7, #8, #9, #10, #11, #12, #3, #16).
Run from repo root: python3 tools/bw/selftest_feedback_issues.py (exit 1 on any mismatch)."""
import os, sys, tempfile, shutil

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
os.chdir(ROOT)
sys.path[:0] = [
    os.path.join(ROOT, 'tools'),
    os.path.join(ROOT, 'tools', 'lib'),
    os.path.join(ROOT, 'tools', 'lib', 'bw'),
    os.path.join(ROOT, 'tools', 'bw'),
]

import design_brief as DB
import check_tech_restriction as TR
import sclib

FAILS = []
def expect(name, cond, detail=''):
    if cond:
        print(f'  ok   {name}')
    else:
        print(f'  FAIL {name}: {detail}')
        FAILS.append(f'{name}: {detail}')

# --- Issue #5: per-map design note selection in a multi-chapter campaign folder ---
with tempfile.TemporaryDirectory() as td:
    m1 = os.path.join(td, 'M1_Outpost.scx')
    m2 = os.path.join(td, 'M2_Siege.scx')
    dn1 = os.path.join(td, 'Design_Note_M1_Outpost.md')
    dn2 = os.path.join(td, 'Design_Note_M2_Siege.md')
    sr1 = os.path.join(td, 'Self_Review_M1_Outpost.md')
    sr2 = os.path.join(td, 'Self_Review_M2_Siege.md')
    for p in (m1, m2, dn1, dn2, sr1, sr2):
        open(p, 'w', encoding='utf8').write(os.path.basename(p))
    got2 = DB.select_map_notes(m2)
    expect('issue5: M2 gets only Design_Note_M2_Siege.md (not M1)',
           got2 == [dn2], f'got={got2}')
    got_sr2 = DB.select_map_companion(m2, 'Self_Review')
    expect('issue5: deliver companion picks only M2 Self_Review',
           got_sr2 == [sr2], f'got={got_sr2}')
    m3 = os.path.join(td, 'M3_Final.scx')
    open(m3, 'w', encoding='utf8').write('m3')
    got3 = DB.select_map_notes(m3)
    expect('issue5: M3 without its own note does NOT fall back to sibling M1/M2 notes',
           got3 == [], f'got={got3}')

# --- Issue #4: early chapter near-full tech & campaign outline contradiction ---
with tempfile.TemporaryDirectory() as td:
    mp = os.path.join(td, 'M1_Landing.scx')
    m = sclib.Map(64, 64, 0, 1)
    m.mtxm = b'\x00\x00' * (64 * 64); m.isom = b'\x00' * ((64//2+1)*(64+1)*8)
    m.ownr[0] = 6; m.ownr[1] = 5
    m.side[0] = 1; m.side[1] = 0; m.startres = {0: (200, 50)}  # P1 Terran
    m.unit(sclib.STARTLOC, 10, 10, 0)
    m.unit(sclib.STARTLOC, 50, 50, 1)
    m.unit(sclib.CC, 10, 10, 0)
    m.unit(sclib.SCV, 8, 12, 0)
    m.save(mp, 'M1 Landing', 'Early chapter tech fixture')
    open(os.path.join(td, 'Design_Note_M1_Landing.md'), 'w', encoding='utf8').write(
        'TECH_LEVEL: late :: M1 of 6 :: almost full Terran tech tree in chapter 1\n'
    )
    open(os.path.join(td, 'Campaign_Outline.md'), 'w', encoding='utf8').write(
        '- M1 Landing: mid tech tier, Terran outpost defense\n'
    )
    res_bad = '\n'.join(TR.run(mp))
    expect('issue4: M1 late tech contradicting mid outline warns',
           'WARN tech_restriction:' in res_bad and 'campaign outline' in res_bad and 'near-full tech tree' in res_bad,
           res_bad[:240])
    # Fix: restrict to early/mid tech and align with outline
    m2 = sclib.Map(64, 64, 0, 1)
    m2.mtxm = b'\x00\x00' * (64 * 64); m2.isom = b'\x00' * ((64//2+1)*(64+1)*8)
    m2.ownr[0] = 6; m2.ownr[1] = 5
    m2.side[0] = 1; m2.side[1] = 0; m2.startres = {0: (200, 50)}
    m2.unit(sclib.STARTLOC, 10, 10, 0)
    m2.unit(sclib.STARTLOC, 50, 50, 1)
    m2.unit(sclib.CC, 10, 10, 0)
    m2.unit(sclib.SCV, 8, 12, 0)
    # Lock Terran top tier via sclib Map.tech
    m2.tech = dict(player=0, units={0, 2, 3, 5, 7, 32, 106, 109, 110, 111, 112, 113, 122, 124, 125}, upgrades={}, techs=set())
    m2.save(mp, 'M1 Landing', 'Early chapter tech fixture')
    open(os.path.join(td, 'Design_Note_M1_Landing.md'), 'w', encoding='utf8').write(
        'TECH_LEVEL: mid :: M1 of 6 :: Terran infantry and ground vehicles only\n'
    )
    res_ok = '\n'.join(TR.run(mp))
    expect('issue4: M1 aligned mid tech with top tier locked has no WARN/FAIL',
           'FAIL' not in res_ok and 'WARN' not in res_ok, res_ok[:240])


import struct
import check_start_placement as CSP
import check_hero_own_color as CHC

def _mk_map(w=64, h=64):
    m = sclib.Map(w, h, 0, 1)
    m.mtxm = b'\x00\x00' * (w * h)
    m.isom = b'\x00' * ((w // 2 + 1) * (h + 1) * 8)
    m.ownr[0] = 6; m.ownr[1] = 5; m.ownr[6] = 5
    m.side[0] = 1; m.side[1] = 0
    m.startres = {0: (200, 50)}
    m.unit(sclib.STARTLOC, 10, 10, 0)
    m.unit(sclib.STARTLOC, 50, 50, 1)
    return m

# --- Issue #7: supply_headroom (shipped failure: cap 33 vs used 35 -> FAIL; cap 42 vs used 35 -> OK) ---
with tempfile.TemporaryDirectory() as td:
    mp = os.path.join(td, 'SupplyBad.scx')
    m = _mk_map()
    m.unit(sclib.CC, 10, 10, 0)          # +10
    m.unit(sclib.SUPPLY, 16, 10, 0)      # +8
    m.unit(sclib.SUPPLY, 20, 10, 0)      # +8 (cap = 26)
    for k in range(30):                  # 30 marines = 30 used > 26 cap
        m.unit(sclib.MARINE, 25 + (k % 10), 25 + (k // 10), 0)
    m.save(mp, 'SupplyBad', 'Supply headroom failure fixture')
    out_bad = '\n'.join(CSP.run(mp))
    expect('issue7: supply_headroom FAILs when cap < used + 4 (26 vs 30)',
           'FAIL supply_headroom:' in out_bad, out_bad[:220])
    # Fix: fresh map with 4 Supply Depots -> cap 42 vs used 30 (headroom +12)
    m_ok = _mk_map()
    m_ok.unit(sclib.CC, 10, 10, 0)
    for sx in (16, 20, 24, 28):
        m_ok.unit(sclib.SUPPLY, sx, 10, 0)
    for k in range(30):
        m_ok.unit(sclib.MARINE, 25 + (k % 10), 25 + (k // 10), 0)
    m_ok.save(mp, 'SupplyGood', 'Supply headroom pass fixture')
    out_ok = '\n'.join(CSP.run(mp))
    expect('issue7: supply_headroom passes when cap >= used + 4 (42 vs 30)',
           'OK   supply_headroom:' in out_ok, out_ok[:220])

# --- Issue #8: named character overlapping building, blocked production exit, opening Pause Game ---
with tempfile.TemporaryDirectory() as td:
    mp = os.path.join(td, 'StartBad.scx')
    m = _mk_map()
    m.unit(sclib.CC, 10, 10, 0)
    m.unit(sclib.SUPPLY, 16, 10, 0)
    m.unit(sclib.BARRACKS, 30, 30, 0)    # 4x3 at (30..33, 30..32)
    # Overlap: place Marine inside Barracks footprint
    m.unit(sclib.MARINE, 31, 31, 0)
    # Opening Pause Game (action 5) with Display Text (action 9) under Always (cond 22)
    m.T([0], [m.cond(22)], [m.text('Commander: Hold the line.'), m.act(5)])
    m.save(mp, 'StartBad', 'Start placement & pause fixture')
    out_bad = '\n'.join(CSP.run(mp))
    expect('issue8: start_placement FAILs on unit overlapping building footprint',
           'FAIL start_placement:' in out_bad, out_bad[:260])
    expect('issue8: opening_pause FAILs on Pause Game during opening dialogue',
           'FAIL opening_pause:' in out_bad, out_bad[:260])

    # Blocked production exit: surround a 4x3 Barracks at (30,30) with Supply Depots (3x2)
    m_ex = _mk_map()
    m_ex.unit(sclib.CC, 10, 10, 0)
    m_ex.unit(sclib.BARRACKS, 30, 30, 0)
    for bx, by in [(27,28),(30,28),(33,28),(27,30),(34,30),(27,32),(34,32),(27,33),(30,33),(33,33)]:
        m_ex.unit(sclib.SUPPLY, bx, by, 0)
    m_ex.save(mp, 'ExitBad', 'Blocked exit fixture')
    out_ex = '\n'.join(CSP.run(mp))
    expect('issue8: production_exits FAILs when production building is walled in',
           'FAIL production_exits:' in out_ex, out_ex[:260])

# --- Issue #10 & #11: static ground Create Unit over mineral line & human-owned hero colour ---
with tempfile.TemporaryDirectory() as td:
    mp = os.path.join(td, 'SpawnHeroBad.scx')
    m = _mk_map()
    m.unit(sclib.CC, 10, 10, 0)
    m.unit(sclib.SUPPLY, 16, 10, 0)
    # Place minerals covering tiles (40..43, 40..41)
    m.unit(sclib.MINERAL, 40, 40, 11, 1500)
    m.unit(sclib.MINERAL, 42, 40, 11, 1500)
    m.unit(sclib.MINERAL, 40, 41, 11, 1500)
    m.unit(sclib.MINERAL, 42, 41, 11, 1500)
    lid = m.loc('WaveSpawn', 40, 40, 44, 42)
    m.T([1], [m.ET(10)], [m.create(1, sclib.ZERGLING, 6, lid)])
    # Human-owned hero (Jim Raynor Marine = 20) directly on P1
    m.unit(20, 20, 20, 0)
    m.save(mp, 'SpawnHeroBad', 'Spawn placement & human hero fixture')
    out_sp = '\n'.join(CSP.run(mp))
    out_hc = '\n'.join(CHC.run(mp))
    expect('issue10/11: spawn_placement FAILs when ground wave spawns onto mineral line',
           'FAIL spawn_placement:' in out_sp, out_sp[:260])
    expect('issue10/11: hero_own_color FAILs when human player directly owns a hero',
           'FAIL hero_own_color:' in out_hc and 'human' in out_hc, out_hc[:260])

    # Fix: move WaveSpawn to clear walkable ground & move hero to rescuable P8 (OWNR=3) beside a player Marine
    m_ok = _mk_map()
    m_ok.ownr[7] = 3
    m_ok.unit(sclib.CC, 10, 10, 0)
    m_ok.unit(sclib.SUPPLY, 16, 10, 0)
    m_ok.unit(sclib.MARINE, 21, 20, 0)
    m_ok.unit(20, 20, 20, 7)  # rescuable P8 hero beside P1 Marine
    lid_ok = m_ok.loc('WaveSpawn', 45, 45, 49, 49)
    m_ok.T([1], [m_ok.ET(10)], [m_ok.create(1, sclib.ZERGLING, 6, lid_ok)])
    m_ok.save(mp, 'SpawnHeroGood', 'Spawn placement & rescuable hero fixture')
    out_sp_ok = '\n'.join(CSP.run(mp))
    out_hc_ok = '\n'.join(CHC.run(mp))
    expect('issue10/11: spawn_placement passes on clear ground',
           'OK   spawn_placement:' in out_sp_ok, out_sp_ok[:260])
    expect('issue10/11: hero_own_color passes when player hero is on rescuable P8',
           'OK   hero_own_color:' in out_hc_ok, out_hc_ok[:260])


# --- Issue #16: rescuable hero slot painted in the player colour, and trigger-created heroes for the human player ---
with tempfile.TemporaryDirectory() as td:
    mp = os.path.join(td, 'RescuableColour.scx')
    m = _mk_map()
    m.ownr[7] = 3
    m.unit(sclib.CC, 10, 10, 0)
    m.unit(sclib.SUPPLY, 16, 10, 0)
    m.unit(sclib.MARINE, 21, 20, 0)
    m.unit(20, 20, 20, 7)
    m.colr = [0, 1, 2, 3, 4, 5, 6, 0]   # rescuable P8 reuses the human P1 colour
    m.save(mp, 'RescuableColour', 'Issue 16 fixture')
    out16 = '\n'.join(CHC.run(mp))
    expect('issue16: hero_own_color FAILs when a rescuable hero slot has the human player colour',
           'FAIL hero_own_color:' in out16 and 'rescuable' in out16, out16[:260])
    m.colr = [0, 1, 2, 3, 4, 5, 6, 7]
    m.save(mp, 'RescuableColour', 'Issue 16 fixture')
    out16_ok = '\n'.join(CHC.run(mp))
    expect('issue16: hero_own_color passes when the rescuable hero slot has its own colour',
           'OK   hero_own_color:' in out16_ok, out16_ok[:260])
    m2 = _mk_map()
    m2.unit(sclib.CC, 10, 10, 0)
    m2.unit(sclib.SUPPLY, 16, 10, 0)
    lid = m2.loc('HeroSpawn', 20, 20, 24, 24)
    m2.T([0], [m2.ET(5)], [m2.create(0, 20, 1, lid)])
    m2.save(mp, 'TriggerHero', 'Issue 16 trigger fixture')
    out16_t = '\n'.join(CHC.run(mp))
    expect('issue16: hero_own_color FAILs when a hero is created by trigger for the human player',
           'FAIL hero_own_color:' in out16_t and 'created by trigger' in out16_t, out16_t[:260])

import check_mission_clarity as CMC

# --- Issue #3: arrival origin on opposing beacon, overloaded objectives box, adjacent identical doodads ---
with tempfile.TemporaryDirectory() as td:
    mp = os.path.join(td, 'ClarityBad.scx')
    m = _mk_map()
    m.unit(sclib.CC, 10, 10, 0)
    m.unit(sclib.SUPPLY, 16, 10, 0)
    # Human beacon at (35,35), enemy P2 spawns zerglings right onto it with no own-side source
    m.unit(195, 35, 35, 0)  # Special_Terran_Beacon owned by P1
    lid_b = m.loc('BeaconAmbush', 34, 34, 37, 37)
    m.T([1], [m.ET(30)], [m.create(1, sclib.ZERGLING, 4, lid_b)])
    # Overloaded objectives box with stacked completed lines
    m.T([0], [m.ET(5)], [m.obj('1. Secure ridge - done\n2. Clear nest - complete\n3. Hold the line')])
    # 4 identical DD2 doodads tightly clustered at (25,25)..(26,26)
    _did = sorted(sclib.named_doodad_ids(0))[0]
    m.dd2 = [struct.pack('<HHHBB', _did, x*32, y*32, 0, 0) for x, y in ((25,25),(26,25),(25,26),(26,26))]
    m.save(mp, 'ClarityBad', 'Issue 3 fixture')
    out3 = '\n'.join(CMC.run(mp))
    expect('issue3: arrival_origin_side WARNs when enemy spawns at opposing beacon',
           'WARN arrival_origin_side:' in out3, out3[:260])
    expect('issue3: objectives_concise WARNs when completed lines are stacked with active ones',
           'WARN objectives_concise:' in out3, out3[:260])
    expect('issue3: adjacent_identical_doodads WARNs on 4 identical DD2 doodads within 2.5 tiles',
           'WARN adjacent_identical_doodads:' in out3, out3[:260])

    # Fix: move enemy spawn to own-side Hatchery, concise objectives, varied/spaced doodads
    m_ok = _mk_map()
    m_ok.unit(sclib.CC, 10, 10, 0)
    m_ok.unit(sclib.SUPPLY, 16, 10, 0)
    m_ok.unit(131, 45, 45, 1)  # enemy Hatchery
    lid_ok = m_ok.loc('NestWave', 43, 43, 48, 48)
    m_ok.T([1], [m_ok.ET(30)], [m_ok.create(1, sclib.ZERGLING, 4, lid_ok)])
    m_ok.T([0], [m_ok.ET(5)], [m_ok.obj('1. Hold the line')])
    _dids = sorted(sclib.named_doodad_ids(0))
    m_ok.dd2 = [struct.pack('<HHHBB', _dids[0], 25*32, 25*32, 0, 0), struct.pack('<HHHBB', _dids[1], 30*32, 25*32, 0, 0)]
    m_ok.save(mp, 'ClarityGood', 'Issue 3 pass fixture')
    out3_ok = '\n'.join(CMC.run(mp))
    expect('issue3: arrival_origin_side passes with own-side source',
           'OK   arrival_origin_side:' in out3_ok, out3_ok[:260])
    expect('issue3: objectives_concise passes with concise active objectives',
           'OK   objectives_concise:' in out3_ok, out3_ok[:260])
    expect('issue3: adjacent_identical_doodads passes with varied spaced doodads',
           'OK   adjacent_identical_doodads:' in out3_ok, out3_ok[:260])

# --- Issue #9: start shared vision revealing distant objective & visible hostiles beside ally ---
with tempfile.TemporaryDirectory() as td:
    mp = os.path.join(td, 'VisionBad.scx')
    m = _mk_map(96, 96)
    m.ownr[2] = 5  # P3 allied computer
    m.unit(sclib.CC, 10, 10, 0)
    m.unit(sclib.SUPPLY, 16, 10, 0)
    # Ally P3 shares vision from start via Always +Vi2, owns distant destination beacon at (75,75)
    m.unit(195, 75, 75, 2)
    m.unit(sclib.MARINE, 74, 75, 2)
    # Visible enemy P2 Zergling standing right beside P3 at (76,75)
    m.unit(sclib.ZERGLING, 76, 75, 1)
    m.T([0], [m.cond(22)], [m.ally(2, 1), sclib.Map.vision_ai(2, True)])
    m.save(mp, 'VisionBad', 'Issue 9 fixture')
    out9 = '\n'.join(CMC.run(mp))
    expect('issue9: start_vision_reveal WARNs when start vision reveals distant allied destination',
           'WARN start_vision_reveal:' in out9, out9[:260])
    expect('issue9: idle_hostiles_beside_allies WARNs when visible enemy stands beside start-vision ally',
           'WARN idle_hostiles_beside_allies:' in out9, out9[:260])

    # Fix: no start vision (grant later on switch) & enemy is burrowed (state flag 0x0002)
    m_ok = _mk_map(96, 96)
    m_ok.ownr[2] = 5
    m_ok.unit(sclib.CC, 10, 10, 0)
    m_ok.unit(sclib.SUPPLY, 16, 10, 0)
    m_ok.unit(195, 75, 75, 2)
    m_ok.unit(sclib.MARINE, 74, 75, 2)
    m_ok.unit(sclib.ZERGLING, 76, 75, 1, flags=0x0002)  # burrowed
    m_ok.T([0], [m_ok.ET(120)], [m_ok.ally(2, 1), sclib.Map.vision_ai(2, True)])
    m_ok.save(mp, 'VisionGood', 'Issue 9 pass fixture')
    out9_ok = '\n'.join(CMC.run(mp))
    expect('issue9: start_vision_reveal passes when vision is granted later',
           'OK   start_vision_reveal:' in out9_ok, out9_ok[:260])
    expect('issue9: idle_hostiles_beside_allies passes when no start-vision ally exposes idle hostiles',
           'OK   idle_hostiles_beside_allies:' in out9_ok, out9_ok[:260])

# --- Issue #12: destructible neutral shrine without death handler or standing check ---
with tempfile.TemporaryDirectory() as td:
    mp = os.path.join(td, 'NeutralBad.scx')
    m = _mk_map()
    m.unit(sclib.CC, 10, 10, 0)
    m.unit(sclib.SUPPLY, 16, 10, 0)
    # Neutral Xel'Naga Temple (175) at (30,30), NOT invincible
    m.unit(175, 30, 30, 11)
    lid_s = m.loc('Shrine', 28, 28, 33, 33)
    # Capture reward checks only P1 Bring, not whether Temple still stands
    m.T([0], [m.cond(3, loc=lid_s, player=0, qty=1, unit=230, cmp=0)], [m.text('Shrine captured!')])
    m.save(mp, 'NeutralBad', 'Issue 12 fixture')
    out12 = '\n'.join(CMC.run(mp))
    expect('issue12: neutral_building_hp WARNs on destructible neutral temple without death trigger or standing check',
           'WARN neutral_building_hp:' in out12 and 'destructible' in out12, out12[:280])

    # Fix: mark neutral Xel'Naga Temple invincible (flags=0x0010)
    m_ok = _mk_map()
    m_ok.unit(sclib.CC, 10, 10, 0)
    m_ok.unit(sclib.SUPPLY, 16, 10, 0)
    m_ok.unit(175, 30, 30, 11, flags=0x0010)
    lid_ok = m_ok.loc('Shrine', 28, 28, 33, 33)
    m_ok.T([0], [m_ok.cond(3, loc=lid_ok, player=0, qty=1, unit=230, cmp=0)], [m_ok.text('Shrine captured!')])
    m_ok.save(mp, 'NeutralGood', 'Issue 12 pass fixture')
    out12_ok = '\n'.join(CMC.run(mp))
    expect('issue12: neutral_building_hp passes when neutral temple is invincible',
           'OK   neutral_building_hp:' in out12_ok, out12_ok[:260])

# --- Issue #13: unused upgrade (Shuttle Gravitic Drive with Shuttle locked) & escort without residual floor ---
with tempfile.TemporaryDirectory() as td:
    mp = os.path.join(td, 'BalanceBad.scx')
    m = _mk_map()
    m.side[0] = 2  # P1 Protoss
    m.ownr[2] = 5  # P3 allied escort convoy
    m.unit(154, 10, 10, 0)  # Nexus
    m.unit(156, 15, 10, 0)  # Pylon
    m.unit(64, 12, 12, 0)   # Probe
    m.unit(155, 18, 10, 0)  # Robotics Facility
    m.unit(171, 22, 10, 0)  # Robotics Support Bay (researches Gravitic Drive = upgrade 33)
    # Lock Shuttle (69) in PUNI, but leave Gravitic Drive (33) researchable!
    m.tech = dict(player=0, units={64, 65, 66, 83, 154, 155, 156, 157, 160, 164, 166, 171}, upgrades={35: 1, 36: 1, 37: 1}, techs=set())
    # Escort mission: P3 allied convoy ordered to Exit, Bring P3 at Exit; only enemy spawn is gated on enemy Hatchery
    m.unit(131, 45, 45, 1)  # enemy Hatchery
    lid_conv = m.loc('ConvoyStart', 10, 20, 15, 25)
    lid_exit = m.loc('ConvoyExit', 50, 50, 55, 55)
    lid_amb = m.loc('AmbushSpot', 35, 35, 40, 40)
    m.T([0], [m.cond(22)], [m.ally(2, 1)])
    m.T([2], [m.ET(10)], [m.order(2, 229, lid_conv, lid_exit)])
    m.T([0], [m.cond(3, loc=lid_exit, player=2, qty=1, unit=229, cmp=0)], [m.act(1, flags=0x04)])
    # Enemy spawn gated on Command(P2, Hatchery >= 1)
    m.T([1], [m.ET(30), m.cond(2, player=1, qty=1, unit=131, cmp=0)], [m.create(1, sclib.ZERGLING, 4, lid_amb)])
    m.save(mp, 'BalanceBad', 'Issue 13 fixture')
    out13 = '\n'.join(CMC.run(mp))
    expect('issue13: unused_research WARNs when Gravitic Drive is researchable without Shuttle',
           'WARN unused_research:' in out13 and 'Gravitic Drive' in out13, out13[:280])
    expect('issue13: escort_residual_floor WARNs when every enemy spawn is gated on destructible enemy building',
           'WARN escort_residual_floor:' in out13, out13[:280])

    # Fix: lock Gravitic Drive (33: 0) & add an un-gated timed residual escort threat
    m_ok = _mk_map()
    m_ok.side[0] = 2
    m_ok.ownr[2] = 5
    m_ok.unit(154, 10, 10, 0)
    m_ok.unit(156, 15, 10, 0)
    m_ok.unit(64, 12, 12, 0)
    m_ok.unit(155, 18, 10, 0)
    m_ok.unit(171, 22, 10, 0)
    m_ok.tech = dict(player=0, units={64, 65, 66, 83, 154, 155, 156, 157, 160, 164, 166, 171}, upgrades={35: 1, 36: 1, 37: 0}, techs=set())
    m_ok.unit(131, 45, 45, 1)
    lid_conv2 = m_ok.loc('ConvoyStart', 10, 20, 15, 25)
    lid_exit2 = m_ok.loc('ConvoyExit', 50, 50, 55, 55)
    lid_amb2 = m_ok.loc('AmbushSpot', 35, 35, 40, 40)
    m_ok.T([0], [m_ok.cond(22)], [m_ok.ally(2, 1)])
    m_ok.T([2], [m_ok.ET(10)], [m_ok.order(2, 229, lid_conv2, lid_exit2)])
    m_ok.T([0], [m_ok.cond(3, loc=lid_exit2, player=2, qty=1, unit=229, cmp=0)], [m_ok.act(1, flags=0x04)])
    m_ok.T([1], [m_ok.ET(60)], [m_ok.create(1, sclib.ZERGLING, 4, lid_amb2)])  # residual timed threat
    m_ok.save(mp, 'BalanceGood', 'Issue 13 pass fixture')
    out13_ok = '\n'.join(CMC.run(mp))
    expect('issue13: unused_research passes when Gravitic Drive is locked with Shuttle',
           'OK   unused_research:' in out13_ok, out13_ok[:260])
    expect('issue13: escort_residual_floor passes when residual timed threat exists',
           'OK   escort_residual_floor:' in out13_ok, out13_ok[:260])

print(f'RESULT selftest_feedback_issues: {"OK (0 FAIL)" if not FAILS else f"FAIL ({len(FAILS)})"}')
sys.exit(1 if FAILS else 0)
