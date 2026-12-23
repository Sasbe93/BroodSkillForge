#!/usr/bin/env python3
"""Regression fixtures for BroodForge feedback issues (#4, #5, #7, #8, #9, #10, #11, #12, #3).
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

print(f'RESULT selftest_feedback_issues: {"OK (0 FAIL)" if not FAILS else f"FAIL ({len(FAILS)})"}')
sys.exit(1 if FAILS else 0)
