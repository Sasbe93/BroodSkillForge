#!/usr/bin/env python3
"""Known-bad / known-good fixtures for doodad clusters, distinct characters, starting units,
side-objective variety and general-rule feedback (checks 63, 32, 88, 50 and the feedback triage).

Every case is asserted on its own with its exact expected finding count. Map cases write a real .scx
(MPQ with a scenario.chk as the editor stores it) and call the check's run() on the file; the design
note next to each map is that map's own note, and one case proves another map's note cannot exempt it.
"""
import os, sys, struct, tempfile, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'tools', 'feedback')); os.chdir(ROOT)
import check_doodad_variety as DV, check_characters as CH, check_starting_units as SU
import check_side_objective_variety as SO
from triage_check import evaluate_report, evaluate_issue_text

FAILS = []; COUNT = 0
def case(name, ok, detail=''):
    global COUNT; COUNT += 1
    print(('ok   ' if ok else 'FAIL ') + name + ('' if ok else ' :: ' + str(detail)[:220]))
    if not ok: FAILS.append(name)
def nfail(out, needle=''):
    return sum(1 for l in out if l.startswith('FAIL') and needle in l)

TMP = tempfile.mkdtemp(prefix='design_variety_')
def write_map(path, sections):
    from eudplib.bindings._rust import mpqapi
    chk = b''.join(k.encode('latin1') + struct.pack('<i', len(v)) + v for k, v in sections.items())
    src = path + '.chk'; open(src, 'wb').write(chk)
    m = mpqapi.MPQ.create(path, 16); m.add_file('staredit\\scenario.chk', src)

def unit_rec(uid, owner, x=10, y=10):
    rec = bytearray(36); struct.pack_into('<HHH', rec, 4, x * 32, y * 32, uid); rec[16] = owner
    return bytes(rec)

def sections(units, researched=(), disabled_techs=(), disabled_units=()):
    ownr = bytearray(12); ownr[0] = 6
    ptex = bytearray(12 * 44 * 2 + 44 * 2 + 8 * 44)
    for t in range(44):  # P1: available, researched only when listed; use-default flags off
        ptex[t] = 0 if t in disabled_techs else 1
        ptex[12 * 44 + t] = 1 if t in researched else 0
    puni = bytearray(13 * 228 + 8 * 228)
    for u in range(228): puni[u] = 0 if u in disabled_units else 1
    return {'OWNR': bytes(ownr), 'UNIT': b''.join(units), 'PTEx': bytes(ptex), 'PUNI': bytes(puni),
            'STR ': struct.pack('<H', 0), 'TRIG': b''}

# --- doodad cluster filler (check 63) ---
dense = [(1, x, y) for x in range(20, 26) for y in range(20, 24)]          # 24 in 6x4, density 1.0
case('doodad: large dense cluster on empty ground fails',
     nfail(DV.cluster_filler(dense, ''), 'cluster_filler') == 1, DV.cluster_filler(dense, ''))
case('doodad: declared forest cluster passes',
     nfail(DV.cluster_filler(dense, 'DOODAD_CLUSTER_WHY: 22,21 :: forest :: the old grove shelters the shrine keepers from the wind')) == 0)
case('doodad: cluster dressing a camp (anchor unit) passes',
     nfail(DV.cluster_filler(dense, '', anchors=[(22, 21)])) == 0)
case('doodad: small group passes', nfail(DV.cluster_filler(dense[:10], '')) == 0)
sparse = [(1, 20 + 3 * i, 20 + 3 * (i % 5)) for i in range(24)]            # same count, spread out
case('doodad: sparse scatter of the same count passes', nfail(DV.cluster_filler(sparse, '')) == 0)
case('doodad: justification for another place does not exempt',
     nfail(DV.cluster_filler(dense, 'DOODAD_CLUSTER_WHY: 90,90 :: forest :: the old grove shelters the shrine keepers from the wind')) == 1)
case('doodad: vague justification does not exempt',
     nfail(DV.cluster_filler(dense, 'DOODAD_CLUSTER_WHY: 22,21 :: stuff :: looks nice')) == 1)
two = dense + [(2, x, y) for x in range(60, 66) for y in range(60, 64)]
case('doodad: two unjustified clusters are one finding naming both',
     nfail(DV.cluster_filler(two, '')) == 1 and '62,62' in DV.cluster_filler(two, '')[0], DV.cluster_filler(two, ''))

# --- starting units usable (check 88), real map files ---
def start_case(name, units, want_fail, note='', **kw):
    d = os.path.join(TMP, name.replace(' ', '_')); os.makedirs(d, exist_ok=True)
    mp = os.path.join(d, 'M1_Start.scx'); write_map(mp, sections(units, **kw))
    if note: open(os.path.join(d, 'Design_Note_M1_Start.md'), 'w').write(note)
    out = SU.run(mp)
    case('starting: ' + name, nfail(out, 'starting_units_usable') == want_fail, out)
    return out

start_case('lone High Templar, nothing researched, fails', [unit_rec(67, 0)], 1)
start_case('High Templar with Psionic Storm researched passes', [unit_rec(67, 0)], 0, researched=(19,))
start_case('two High Templars can merge and pass', [unit_rec(67, 0), unit_rec(67, 0, 12)], 0, researched=(23,))
start_case('Defiler with Dark Swarm disabled fails', [unit_rec(46, 0)], 1, disabled_techs=(14, 16))
start_case('Defiler with Dark Swarm researched passes', [unit_rec(46, 0)], 0, researched=(14,))
start_case('Medic with Healing disabled fails', [unit_rec(34, 0)], 1, disabled_techs=(34,))
start_case('Dark Archon with Feedback disabled and Mind Control locked fails', [unit_rec(63, 0)], 1, disabled_techs=(29,))
start_case('Lurker that cannot burrow fails', [unit_rec(103, 0)], 1)
start_case('Lurker with Burrowing researched passes', [unit_rec(103, 0)], 0, researched=(11,))
start_case('Marine, worker, Dropship and Observer pass',
           [unit_rec(0, 0), unit_rec(7, 0, 12), unit_rec(11, 0, 14), unit_rec(84, 0, 16)], 0)
out = start_case('Siege Tank without siege mode or Machine Shop warns, not fails', [unit_rec(5, 0)], 0)
case('starting: siege role locked is a WARN', sum(l.startswith('WARN') and 'Siege Mode' in l for l in out) == 1, out)
out = start_case('Overlord without Ventral Sacs warns, not fails', [unit_rec(42, 0)], 0)
case('starting: overlord transport locked is a WARN', sum(l.startswith('WARN') and 'Ventral Sacs' in l for l in out) == 1, out)
start_case('Gateway that can train nothing fails', [unit_rec(160, 0)],
           1, disabled_units=tuple(range(60, 90)))
start_case('declared delayed usefulness passes', [unit_rec(67, 0)], 0,
           note='STARTING_UNIT_OK: Protoss High Templar :: he is a prisoner escort the briefing says cannot fight until freed\n')
start_case('vague exemption does not pass', [unit_rec(67, 0)], 1,
           note='STARTING_UNIT_OK: Protoss High Templar :: later\n')
# another map's design note must not exempt this map
d = os.path.join(TMP, 'other_note'); os.makedirs(d)
write_map(os.path.join(d, 'M1_Start.scx'), sections([unit_rec(67, 0)]))
open(os.path.join(d, 'Design_Note_M1_Start.md'), 'w').write('# M1 design note without any exemption\n')
open(os.path.join(d, 'Design_Note_M2_Other.md'), 'w').write(
    'STARTING_UNIT_OK: Protoss High Templar :: he is a prisoner escort the briefing says cannot fight until freed\n')
case("starting: another map's note does not exempt",
     nfail(SU.run(os.path.join(d, 'M1_Start.scx'))) == 1, SU.run(os.path.join(d, 'M1_Start.scx')))

# --- characters: bible, stake, speaker distribution (check 32) ---
CAST = """## Characters
### Captain Varn
- Trait: precise
- Goal: bring her crew home
- Weakness: carries every loss personally
- Voice: low, even
- Fingerprint: short orders, names the cost, never jokes about the dead
- Relationship: distrusts Okafor since the convoy ambush
- Change: learns to delegate by the finale
- Tone: serious
- Moments: the briefing order
### Sergeant Okafor
- Trait: warm
- Goal: keep the road open
- Weakness: cannot leave anyone behind
- Voice: rough, dry
- Fingerprint: proverbs and questions, never uses ranks
- Relationship: owes Varn his life and resents it
- Change: stops volunteering for every rescue
- Tone: wry
- Moments: the road ambush
### Adept Selun
- Trait: curious
- Goal: read the reef signal
- Weakness: second-guesses herself
- Voice: light, quick
- Fingerprint: asks what things mean, never states a certainty
- Relationship: idolises Varn, fears Okafor's pity
- Change: speaks first in the finale
- Tone: anxious
- Moments: the signal scene
CHAPTER_STAKE: Captain Varn :: she loses her command if the convoy falls :: she disobeys the retreat order and owns it
"""
def char_case(name, note, script, want_fail, needle=''):
    d = os.path.join(TMP, 'char_' + name.replace(' ', '_')); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'Design_Note.md'), 'w').write(note)
    open(os.path.join(d, 'Voice_Script.md'), 'w').write(script)
    fails, warns, speakers = CH.run(d)
    got = sum(1 for f in fails if needle in f)
    case('characters: ' + name, got == want_fail, fails)

script3 = '\n'.join(['**Varn:** Hold the road.'] * 3 + ['**Okafor:** Aye, Captain.'] * 3 + ['**Selun:** The signal again.'] * 3)
char_case('full bible, stake and three voices pass', CAST, script3, 0)
char_case('missing fingerprint/relationship/change fails',
          CAST.replace('- Fingerprint: short orders, names the cost, never jokes about the dead\n', '')
              .replace('- Relationship: distrusts Okafor since the convoy ambush\n', '')
              .replace('- Change: learns to delegate by the finale\n', ''),
          script3, 1, 'character-bible')
char_case('no chapter stake fails',
          CAST.replace('CHAPTER_STAKE: Captain Varn :: she loses her command if the convoy falls :: she disobeys the retreat order and owns it\n', ''),
          script3, 1, 'CHAPTER_STAKE')
char_case('stake for a character without an entry fails',
          CAST.replace('CHAPTER_STAKE: Captain Varn', 'CHAPTER_STAKE: Admiral Nobody'), script3, 1, 'CHAPTER_STAKE')
script2 = '\n'.join(['**Varn:** Hold the road.'] * 5 + ['**Okafor:** Aye, Captain.'] * 5)
char_case('same two voices carry a three-character cast fails', CAST, script2, 1, 'same 2 voice')
char_case('declared two-voice chapter passes',
          CAST + 'SPEAKER_CAST_OK: Selun is captured for this whole chapter and cannot speak\n', script2, 0)

# --- side-objective variety (check 50), real map files with design notes ---
def side_map(d, stem, note):
    os.makedirs(d, exist_ok=True)
    mp = os.path.join(d, stem + '.scx'); write_map(mp, sections([unit_rec(0, 0)]))
    open(os.path.join(d, 'Design_Note_' + stem + '.md'), 'w').write(note)
    return mp

d = os.path.join(TMP, 'side')
rescue_note = ('SIDE_OBJECTIVE: Free the survey crew :: rescue :: units\n'
               'RESCUE_WHY: Free the survey crew :: the stranded survey crew :: they mapped the only safe lane :: their charts open the shortcut\n')
m2 = side_map(d, 'M2_Beta', rescue_note)
m1 = side_map(d, 'M1_Alpha', rescue_note)
case('side: rescue in consecutive chapters fails', nfail(SO.run(m2, prev=[m1])) == 1, SO.run(m2, prev=[m1]))
reach = side_map(d, 'M3_Gamma', 'SIDE_OBJECTIVE: Reach the overlook :: reach :: info\n')
case('side: rescue after a reach chapter passes', nfail(SO.run(m2, prev=[reach])) == 0, SO.run(m2, prev=[reach]))
case('side: same destroy type in consecutive chapters still fails',
     nfail(SO.run(side_map(d, 'M4_Delta', 'SIDE_OBJECTIVE: Break the post :: destroy :: info\n'),
                  prev=[side_map(d, 'M5_Eps', 'SIDE_OBJECTIVE: Break the depot :: destroy :: info\n')])) == 1)
case('side: rescue without RESCUE_WHY fails',
     nfail(SO.run(side_map(d, 'M6_Zeta', 'SIDE_OBJECTIVE: Free the crew :: rescue :: units\n'), prev=[])) == 1)
case('side: justified repeat passes',
     nfail(SO.run(m2, prev=[m1])) == 1 and
     nfail(SO.run(side_map(d, 'M7_Eta', rescue_note + 'SIDE_OBJECTIVE_REPEAT_OK: the campaign is one continuous evacuation and each rescue changes the route\n'),
                  prev=[m1])) == 0)
# rescue in most chapters: current rescue, previous reach/rescue/rescue (no consecutive repeat at the seam)
p1 = side_map(d, 'M8_Theta', 'SIDE_OBJECTIVE: Reach the shrine :: reach :: info\n')
p2 = side_map(d, 'M9_Iota', rescue_note); p3 = side_map(d, 'M10_Kappa', rescue_note)
out = SO.run(m2, prev=[p1, p2, p3])
case('side: rescue in most chapters fails', nfail(out) == 1 and 'most' in out[0] or 'of the last' in out[0], out)
out = SO.run(reach, prev=[p2, p1, p3])
case('side: varied types across chapters pass', nfail(out) == 0, out)

# --- feedback states the general rule (triage) ---
base = {'normalized_message': 'a lone starting caster could do nothing in the opening fight',
        'evidence': 'observed in the opening minutes of a playtest, the unit had no usable command',
        'rationale': 'dead weight in a starting force is a defect in any mission, not taste',
        'scope': 'campaign missions with a pre-placed starting force'}
r = evaluate_report(dict(base))
case('feedback: no general rule warns', any(w.startswith('missing-general-rule') for w in r['quality_warnings']), r)
case('feedback: no neighbouring variants warns', any(w.startswith('missing-neighbouring-variants') for w in r['quality_warnings']), r)
r = evaluate_report(dict(base, general_rule=base['normalized_message'], neighbouring_variants='other casters checked'))
case('feedback: general rule repeating the case warns', any(w.startswith('general-rule-too-specific') for w in r['quality_warnings']), r)
r = evaluate_report(dict(base,
    general_rule='every starting unit must be meaningfully usable from minute one whatever its function is gated behind',
    neighbouring_variants='casters, transports, detectors, siege units, workers and heroes of all three races checked'))
case('feedback: general rule plus variants pass clean', r['quality_warnings'] == [], r)
body = ('### Summary\nA lone caster was useless.\n\n### General rule\nEvery starting unit must be usable from '
        'minute one in its expected role.\n\n### Neighbouring variants checked\nAll races and gated roles.\n\n'
        '### Evidence\nOpening fight observed directly in play.\n\n### Design rationale\nDead weight is a defect.\n\n'
        '### Mission scope\nCampaign missions.\n')
r = evaluate_issue_text('Starting units must be usable from minute one', body, is_quality=True)
case('feedback: issue text with general rule sections passes',
     not any('general-rule' in w or 'neighbouring' in w for w in r['quality_warnings']), r)

shutil.rmtree(TMP, ignore_errors=True)
print(f'{COUNT - len(FAILS)}/{COUNT} cases pass')
sys.exit(1 if FAILS else 0)
