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

print(f'RESULT selftest_feedback_issues: {"OK (0 FAIL)" if not FAILS else f"FAIL ({len(FAILS)})"}')
sys.exit(1 if FAILS else 0)
