#!/usr/bin/env python3
"""Fixtures for the self-review gate (tools/lib/self_review.py, used by tools/deliver.py): a missing file, a
placeholder, a generic answer, a copied answer, the template hint and a copied self-review must be refused; a concrete
review must pass.   python3 tools/selftest_self_review.py"""
import os, sys, tempfile, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'lib'))
import self_review as SR

GOOD = {
 'Q1': 'At second 0 the camera centres on the Command Center at (26, 73); the screen fades in from black in 2 s, no enemy is within 20 tiles, the nearest Zergling camp sits at (40, 60) behind the ridge.',
 'Q2': 'Rescue at "North Relay": walking takes 75 s past two camps; a lifted Barracks would fly 48 tiles in 40 s, but the relay needs three own troops and the turret at (70, 22) shoots air, so lift-off saves nothing.',
 'Q3': 'Victory fires at 720 s from trigger 77 (countdown 0); no wave or dialogue is scheduled later; after defeat (no Command Center in "Station") every wave trigger is gated by switch 5 and stops.',
 'Q4': 'Easy sends 4 Zerglings at 120 s, Normal 6, Hard 8 plus 2 Hydralisks; no wave ever spawns 0 units because the minimum count is 3 at "North Gate"; Hard was simulated and leaves 30 % of the base standing.',
 'Q5': 'The relay capture runs three times (North, Centre, South Relay); each copy has its own trigger 31-33, its own turret hand-over and its own text; the South copy needed a fix because its location was 2 tiles off.',
 'Q6': 'If the hero Kell dies at (30, 70) the mission ends with defeat text; the Goliath crew is optional; the only Dropship is not needed for any objective, so losing it softlocks nothing.',
 'Q7': 'One exception: SPAWN_SOURCE_OK for "East Pass" because the units arrive by Nydus at (96, 48) which is visible; no metric was raised for a check; dead triggers after 720 s were removed.',
 'Q8': 'Not tested in game: the Nydus arrival timing, voice clip lengths and the AI attack path; checked only in the trigger simulation and static checks; try the east wave at 4:30 first.',
 'Q9': 'Kell speaks through the SCV portrait because he is the station foreman and drives his own SCV (male unit voice, en-US-ChristopherNeural); Oduya, a woman, speaks through the Medic portrait (female unit voice, en-GB-LibbyNeural).',
 'Q10': 'No area stays revealed: the revealer for the "Ravine Camp" talk at 120 s is removed 4 s later with Remove Unit (Map Revealer, player 1), never Remove Unit At Location; the bolt hole at (104, 108) stays visible on purpose, told by the line "I see a fortress".',
 'Q11': 'North waves warp in at the forward gateway at (92, 17) and stop when it falls; east waves leave the Templar Hall at (110, 46); south waves come out of the cave doodad at (90, 76); killing the Nexus at (110, 46) stops the north and east waves.',
 'Q12': 'The last scripted wave comes at 1140 s; victory comes at the 20 minute countdown (1200 s), so the gap is 60 s, and the town AI keeps attacking until then; earliest victory is also 1200 s because it is timed.',
 'Q13': 'Away from the relays: the stranded Goliath crew at (22, 86), the forward gateway at (92, 17), two free expansions at (106, 10) and (106, 80); the north-west corner (0-32, 0-32) stays empty because it is cliff and water.',
 'Q14': 'The optional Goliath crew at (22, 86) costs clearing one Zergling/Hydralisk camp (6 units) and grants 6 Goliaths plus +1 vehicle weapons (Set Score/upgrade or Alan Schezar hero variant), clearly outweighing the effort.',
 'Q15': 'The Signal Corps needs all three relay transmitters active together because interference cancels a single beam; Captain Kell states this in the briefing line before "North Relay" unlocks at 0:15.',
 'Q16': 'The Command Center at (26, 73) must survive because losing it removes the uplink receiver (stated in Objectives at 0:05); no enemy building is invulnerable except the sealed cave gate doodad warned by Oduya.',
 'Q17': 'When "North Relay" flips at 240 s, Oduya immediately transmits a 6 s radio update, centres the camera on (70, 22), starts the 1200 s uplink timer window, and spawns a probe attack from "East Pass" at 255 s.',
 'Q18': 'Capturing each relay requires keeping 3 own troops inside the beacon for 10 s; a flashing ping, displayed countdown notice, and beacon highlight mark the pad at (70, 22) with no hidden cap.',
 'Q19': 'Editor view: rock clusters dress the cliff feet at (40, 60) and the cave mouth at (90, 76), wreckage only at the crashed Dropship (22, 86); the south-west quadrant stays bare plateau because the landing zone needs buildable ground.',
 'Q20': 'Blind-speaker test on the 240 s relay scene: Kell counts costs and never jokes, Oduya asks questions and never uses ranks, swapping their lines is obvious; Kell risks his command if a relay falls and disobeys the retreat order at 600 s.',
 'Q21': 'At second 0 the 6 Marines, 2 Medics with Healing and 4 SCVs at (26, 73) all work in their roles, nothing locked is counted in the power budget; this chapter side objective is capture, after rescue and reach in the previous chapters.',
}
TITLES = {q: t for q, t, h in SR.QUESTIONS + SR.QUESTIONS_BW}
ok = True


def write(d, A, name='Self_Review_Fix.md'):
    open(os.path.join(d, name), 'w').write('# Self review\n\n' + '\n'.join(f'## {q} {TITLES[q]}\n{a}\n' for q, a in A.items()))


def expect(label, A, want, others=False):
    want_fail = bool(want)
    global ok
    d = tempfile.mkdtemp(prefix='sr_'); mp = os.path.join(d, 'Fix.scx'); open(mp, 'w').write('x')
    oth = []
    if A is not None: write(d, A)
    if others:
        d2 = tempfile.mkdtemp(prefix='sr2_'); write(d2, GOOD, 'Self_Review_Other.md'); oth = [os.path.join(d2, 'Self_Review_Other.md')]
    pr = SR.problems(mp, {'Kell', 'Station'}, 'bw', '', oth)
    good = (bool(pr) == want_fail) and (not want_fail or any(want in p for p in pr)); ok &= good
    print(('pass ' if good else 'WRONG') + f' {label}: {"REFUSED" if pr else "OK"}  {(pr or ["-"])[0][:120]}')
    shutil.rmtree(d, ignore_errors=True)


expect('concrete self-review', GOOD, '')
expect('missing file', None, 'no self-review')
expect('one question missing', {k: v for k, v in GOOD.items() if k != 'Q6'}, 'lacks Q6')
expect('placeholder answer', dict(GOOD, Q3='<what happens after victory> TODO'), 'placeholder')
expect('too short', dict(GOOD, Q4='All difficulties are fine.'), 'too short')
expect('generic answer', dict(GOOD, Q5='Every scripted mechanic was checked carefully and works as intended for every instance in the whole mission, nothing was found that could break, all good and tested thoroughly by me.'), 'generic')
expect('copied answer', dict(GOOD, Q8=GOOD['Q7']), 'copies the answer')
expect('template hint as answer', dict(GOOD, Q1=SR.QUESTIONS[0][2] + ' ' + SR.QUESTIONS[0][2]), 'template hint')
expect("copied from another map's self-review", GOOD, 'copies 21 answers', others=True)
expect('BW question missing (Q11 wave sources)', {k: v for k, v in GOOD.items() if k != 'Q11'}, 'lacks Q11')
expect('BW question missing (Q14 reward weight)', {k: v for k, v in GOOD.items() if k != 'Q14'}, 'lacks Q14')
expect('BW question missing (Q17 phase transition)', {k: v for k, v in GOOD.items() if k != 'Q17'}, 'lacks Q17')
#: Cursor's Brine Errand self-review admitted content added to reach a metric (Q7)
BRINE_Q7 = ('The design note has no *_OK line. I added the later ultralisk mixes because a slow walk home still needed pressure after '
            '10 minutes, and that also carried the action count over the band. They are not copies of the two-zergling pack.')
expect('admits content added for a metric (Brine Q7)', dict(GOOD, Q7=BRINE_Q7), 'admits content added')
expect('padding admission', dict(GOOD, Q7='One exception: SPAWN_SOURCE_OK for "East Pass" at (96, 48); I padded the wave triggers with two extra copies per gate so the trigger count reaches the band at 40 triggers before delivery.'), 'admits content added')
expect('negated metric talk is fine', dict(GOOD, Q7='No exception lines; doodad types sit at 23 and triggers at 67, and I did not pad anything to get over the band; the Nydus at (96, 48) is visible.'), '')
print('SELFTEST', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
