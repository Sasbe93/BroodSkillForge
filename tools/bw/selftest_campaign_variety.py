#!/usr/bin/env python3
"""Known-bad / known-good fixtures for campaign variety, briefing objectives, defeat guards,
inverted tech locks and allied computer vision (predelivery checks 35, 36, 47, 54, 66).

Every case is asserted on its own. Map cases build a real .scx with the repository builder
(tools/lib/bw/sclib.py) and read it back through the same check entry points the gate uses.
   python3 tools/bw/selftest_campaign_variety.py      (exit 1 if a fixture misbehaves)"""
import os, sys, shutil, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
for p in ('tools/bw', 'tools/lib/bw', 'tools/lib'):
    sys.path.insert(0, os.path.join(ROOT, p))
import sclib
import missionkit as K
import check_ally_vision as AV
import check_base_defeat as BD
import check_mission_type_variety as MV
import check_story_delivery as SD
import check_tech_restriction as TR

FAILS = []
COUNT = 0

def case(name, ok, info=''):
    global COUNT
    COUNT += 1
    print(('ok   ' if ok else 'FAIL ') + name + (f' [{info}]' if info and not ok else ''))
    if not ok:
        FAILS.append(name)

def has(lines, substr, status='FAIL'):
    return sum(1 for l in lines if l.startswith(status) and substr in l)

TMP = tempfile.mkdtemp(prefix='campaign_variety_')
SEQ = [0]

NOTE = """MISSION_TYPE: destroy-targets :: time-limit :: 2
START_POSITION: {sector} :: the approach comes from the story entry point
MISSION_HOOK: {hook} :: it differs from the previous chapters in layout
DEFEAT_CONDITION: {defeat} :: it fits the pressure of this mission
TECH_LEVEL: late :: stand-alone :: late tier for the fixture mission
{extra}"""

def make(note=None, start=(8, 56), briefing='- Destroy the 2 hatcheries.',
         objectives='- Destroy the 2 hatcheries.', motif=False, countdown='start',
         defeat_reason=True, defeat_wait=True, absence=None, forces=None, forceflags=None,
         ally_no_vision=(), extra_trigs=(), tech=None, name=None, folder=None):
    SEQ[0] += 1
    d = folder or os.path.join(TMP, f'case{SEQ[0]}')
    os.makedirs(d, exist_ok=True)
    name = name or 'M2_Fixture'
    m = sclib.Map(64, 64, 0, 0, seed=7)
    m.build_terrain()
    m.ownr = [6, 5, 5, 0, 0, 0, 0, 0] + [0] * 4
    m.side = [2, 0, 0, 7, 7, 7, 7, 7] + [4] * 4
    m.forces = forces or [0, 1, 1, 3, 3, 3, 3, 3]
    if forceflags is not None:
        m.forceflags = forceflags
    m.ally_no_vision = set(ally_no_vision)
    sx, sy = start
    m.unit(sclib.STARTLOC, sx, sy, 0)
    m.unit(154, sx, max(2, sy - 2), 0)          # Nexus
    m.unit(64, sx + 2, max(2, sy - 2), 0)       # Probe
    m.unit(sclib.STARTLOC, 54, 8, 1)
    m.unit(131, 54, 10, 1)                      # enemy Hatchery
    m.unit(sclib.STARTLOC, 54, 54, 2)
    if motif:
        m.unit(174, 32, 32, 11)                 # neutral Protoss Temple
        m.unit(156, 36, 32, 11)                 # neutral Pylon
    m.startres = {0: (500, 0)}
    if tech is not None:
        m.tech = tech
    m.T([0], [m.ALWAYS()], [m.obj(objectives)])
    if countdown == 'start':
        m.T([0], [m.ALWAYS()], [m.act(14, time=600, mod=7, flags=4)])
    elif countdown == 'late':
        m.T([0], [m.ALWAYS()], [m.text('Opening dialogue.'), m.wait(20000),
                                m.act(14, time=600, mod=7, flags=4)])
    reason = [m.text('\x06Time has run out.')] if defeat_reason else []
    if defeat_reason and defeat_wait:
        reason.append(m.wait(2000))
    conds = [m.cond(1, qty=0, cmp=10)]          # countdown exactly 0
    if countdown == 'guarded':
        conds.append(m.SW(9, True))
        m.T([0], [m.ALWAYS()], [m.text('Opening dialogue.'), m.wait(20000),
                                m.act(14, time=600, mod=7, flags=4), m.setsw(9)])
    m.T([0], conds, reason + [m.act(2, flags=4)])
    m.T([0], [m.cond(2, player=0, qty=0, unit=231, cmp=10)],
        [m.text('\x06The base has fallen.'), m.wait(2000), m.act(2, flags=4)])
    if absence is not None:
        m.T([0], [m.cond(2, player=0, qty=0, unit=absence, cmp=10)],
            [m.text('\x06The escort is lost.'), m.wait(2000), m.act(2, flags=4)])
    for players, c, a in extra_trigs:
        m.T(players, c, a)
    m.B([m.b_obj(briefing)] + m.b_end((0,)))
    path = os.path.join(d, name + '.scx')
    m.save(path, name, 'fixture')
    if note is not None:
        pre = name.split('_')[0]
        with open(os.path.join(d, f'{pre}_Design_Note.md'), 'w') as f:
            f.write(note)
    return path

def note(sector='bottom-left', hook='a timed strike at two hatcheries', defeat='base-loss', extra=''):
    return NOTE.format(sector=sector, hook=hook, defeat=defeat, extra=extra)

try:
    # ---- briefing objectives (check 36): heading, length, enumerations, counts
    def bprobs(text):
        return SD.briefing_objective_problems([text])
    case('briefing: repeated Objectives heading fails',
         len(bprobs('\x04Objectives:\x01\n- Destroy the 2 hatcheries.')) == 1)
    case('briefing: German heading fails', len(bprobs('Ziele:\n- Destroy the 2 hatcheries.')) == 1)
    case('briefing: counted targets pass', bprobs('- Destroy the 2 hatcheries.') == [])
    case('briefing: spelled-out count passes', bprobs('- Capture all three relay stations.') == [])
    case('briefing: plural targets without a count fail',
         any('how many' in p for p in bprobs('- Destroy the hatcheries.')))
    case('briefing: named target list fails',
         any('named targets' in p for p in bprobs('- Destroy the West Nest and the East Nest.')))
    case('briefing: hero name enumeration fails',
         any('enumerates' in p for p in bprobs('- Alpha One, Bravo Two and Charlie Three must survive.')))
    case('briefing: heroes named collectively pass', bprobs('- The heroes must survive.') == [])
    case('briefing: overlong line fails',
         any('characters' in p for p in bprobs('- ' + 'word ' * 30)))
    case('briefing: singular target passes', bprobs('- Destroy the Hatchery.') == [])
    bad_brief = make(note(), briefing='\x04Objectives:\x01\n- Destroy the hatcheries.')
    case('briefing: map file reports the heading and the missing count',
         has(SD.run(bad_brief), 'briefing objectives') == 1)


    case('briefing: lowercase words after and are not a name list',
         bprobs('- Destroy the hydralisks and use a flanking route.') == [])
    case('briefing: counted unit types joined by and pass',
         bprobs('Destroy 3 Hatcheries and Pylons.') == [])
    case('briefing: singular Nexus does not require a count',
         bprobs('- Destroy the enemy Nexus before the timer runs out.') == [])
    case('briefing: two named places still fail',
         any('named targets' in p for p in bprobs('- Destroy the West Nest and the East Nest.')))

    # ---- campaign variety (check 47): start position, hook/motif, defeat condition
    good = make(note())
    out = MV.run(good, prev=[])
    case('variety: declared start, hook and defeat pass', has(out, 'campaign_variety', 'OK') == 1, out)
    bare = make('MISSION_TYPE: destroy-targets :: time-limit :: 2\n')
    out = MV.run(bare, prev=[])
    case('variety: missing declarations fail',
         has(out, 'campaign_variety') == 1 and 'START_POSITION' in out[-1]
         and 'MISSION_HOOK' in out[-1] and 'DEFEAT_CONDITION' in out[-1], out)
    mismatch = make(note(sector='top-right'))
    case('variety: declared sector contradicting the map fails',
         'sits bottom-left' in MV.run(mismatch, prev=[])[-1])
    clock = make(note(sector="11 o'clock"), start=(8, 8))
    case('variety: clock position matches the measured sector',
         has(MV.run(clock, prev=[]), 'campaign_variety', 'OK') == 1)
    # previous mission in the same folder: same sector / motif / hook / defeat
    d = os.path.join(TMP, 'campaign')
    prev = make(note(), motif=True, name='M1_Fixture', folder=d)
    cur = make(note(), motif=True, name='M2_Fixture', folder=d)
    out = MV.run(cur, prev=[prev])
    case('variety: repeated sector, motif, hook and defeat all fail',
         all(s in out[-1] for s in ('same start sector', 'temple with a neutral pylon',
                                    'MISSION_HOOK repeats', 'same defeat condition')), out)
    justified = make(note(extra='START_POSITION_REPEAT_OK: the story returns to the same landing zone\n'
                                'MOTIF_REPEAT_OK: the temple is the campaign landmark revisited\n'
                                'DEFEAT_REPEAT_OK: the base is the campaign home throughout\n'),
                     motif=True, name='M2_Fixture', folder=d)
    # hook still repeats word for word, so only that one remains
    out = MV.run(justified, prev=[prev])
    case('variety: reasoned repeats pass, identical hook still fails',
         'same start sector' not in out[-1] and 'MISSION_HOOK repeats' in out[-1], out)
    varied = make(note(sector='top-left', hook='a rescue under a closing storm', defeat='timer'),
                  start=(8, 8), name='M2_Fixture', folder=d)
    case('variety: varied sector, hook and defeat pass against the previous mission',
         has(MV.run(varied, prev=[prev]), 'campaign_variety', 'OK') == 1)
    obvious = make(note(), objectives='- Destroy the 2 hatcheries.\n- The Nexus must stand.')
    case('variety: self-evident main-building objective fails',
         'self-evident defeat' in MV.run(obvious, prev=[])[-1])
    specific = make(note(defeat='specific-structure'),
                    objectives='- Destroy the 2 hatcheries.\n- The Nexus must stand.')
    # no specific-structure defeat trigger in this fixture: mismatch, but no obvious-line complaint
    out = MV.run(specific, prev=[])
    case('variety: specific-structure declaration lifts the obvious-line rule',
         'self-evident' not in out[-1], out)

    # ---- defeat guards and visible reason (check 66)
    out = BD.run(good)
    case('defeat: countdown set at start passes the guard',
         has(out, 'countdown_defeat_guard', 'OK') == 1, out)
    case('defeat: reason shown with a wait passes',
         has(out, 'defeat_reason_visible', 'OK') == 1, out)
    late = make(note(), countdown='late')
    out = BD.run(late)
    case('defeat: late-initialised countdown without a guard fails',
         has(out, 'countdown_defeat_guard') == 1 and 'true at t=0' in ''.join(out), out)
    guarded = make(note(), countdown='guarded')
    case('defeat: switch-guarded late countdown passes',
         has(BD.run(guarded), 'countdown_defeat_guard', 'OK') == 1)
    noreason = make(note(), defeat_reason=False)
    case('defeat: no reason shown fails',
         has(BD.run(noreason), 'defeat_reason_visible') == 1)
    nowait = make(note(), defeat_wait=False)
    case('defeat: reason without a reading wait fails',
         'cannot read it' in ''.join(BD.run(nowait)))
    absent = make(note(), absence=67)            # High Templar the player does not own
    case('defeat: absence defeat for a unit not owned at start fails',
         'does not own at mission start' in ''.join(BD.run(absent)))
    owned = make(note(), absence=64)            # Probe, placed at start
    case('defeat: absence defeat for an owned unit passes the guard',
         has(BD.run(owned), 'countdown_defeat_guard', 'OK') == 1)

    # ---- inverted tech locks (check 54)
    locked = make(note(), tech=K.tech_level('Protoss', 'late', drop={69}))
    out = TR.run(locked)
    case('tech: Shuttle locked while Carrier tier is open fails',
         any('inverted tech lock' in l and 'Shuttle' in l for l in out), out)
    unlocked = make(note(), tech=K.tech_level('Protoss', 'late', drop={169, 72}))
    out = TR.run(unlocked)
    case('tech: Shuttle available with late tier passes',
         not any('inverted tech lock' in l for l in out), out)
    justified_lock = make(note(extra='TECH_LOCK_OK: Shuttle :: the mission is built around ground movement only\n'),
                          briefing='- Destroy the 2 hatcheries. No Shuttles can be warped in.',
                          tech=K.tech_level('Protoss', 'late', drop={69}))
    out = TR.run(justified_lock)
    case('tech: justified lock told to the player passes',
         not any('inverted tech lock' in l for l in out), out)
    silent_lock = make(note(extra='TECH_LOCK_OK: Shuttle :: the mission is built around ground movement only\n'),
                       tech=K.tech_level('Protoss', 'late', drop={69}))
    out = TR.run(silent_lock)
    case('tech: justified but unannounced lock fails',
         any('do not say that Shuttle is locked' in l for l in out), out)

    # ---- allied computer vision (check 35)
    # builder would add the shared-vision flag itself; ally_no_vision stops it, the note stays silent
    force_bad = make(note(), forces=[0, 1, 1, 3, 3, 3, 3, 3], forceflags=[0, 2, 0, 0],
                     ally_no_vision={1})
    out = AV.run(force_bad)
    case('vision: allied computer force without shared vision fails',
         has(out, 'ally_shared_vision') == 1, out)
    force_good = make(note(), forces=[0, 1, 1, 3, 3, 3, 3, 3], forceflags=[0, 2, 0, 0])
    case('vision: allied computer force with shared vision passes',
         has(AV.run(force_good), 'ally_shared_vision', 'OK') == 1)
    trig_bad = make(note(), ally_no_vision={2},
                    extra_trigs=[([1], [sclib.Map.cond(22, flags=0)],
                                  [sclib.Map.act(57, player=2, unit=1, flags=4)])])
    out = AV.run(trig_bad)
    case('vision: computer alliance by trigger without vision fails',
         has(out, 'ally_shared_vision') == 1, out)
    m2 = sclib.Map(64, 64, 0, 0)
    trig_good = make(note(), extra_trigs=[
        ([1], [m2.ALWAYS()], [m2.ally(2, 1)]),
        ([2], [m2.ALWAYS()], [m2.ally(1, 1)]),
    ])
    case('vision: computer alliance with vision both ways passes',
         has(AV.run(trig_good), 'ally_shared_vision', 'OK') == 1)
    pair_exempt = make(note(extra='ALLY_NO_VISION_OK: P2-P3 :: the two broods hunt blind by design here\n'),
                       forces=[0, 1, 1, 3, 3, 3, 3, 3], forceflags=[0, 2, 0, 0],
                       ally_no_vision={1})
    case('vision: documented computer-pair exception passes',
         has(AV.run(pair_exempt), 'ally_shared_vision', 'OK') == 1)

    # ---- review follow-up: force-owned defeats, switch protection, predecessor notes, sidecars
    import types
    M = sclib.Map
    C, A = M.cond, M.act
    always = C(22)
    zero = C(1, qty=0, cmp=10)
    defeat_reason = [A(9, s=1), A(4, time=2000), A(2)]
    late_timer = A(14, time=600, mod=7)
    def mock_view(trigs, forces=(0, 1, 1, 3, 3, 3, 3, 3)):
        v = types.SimpleNamespace(trigs=[(list(c), list(a), set(o)) for o, c, a in trigs],
                                  hum={0}, U=[], forces=list(forces))
        v.grp = lambda p, own: [p]
        v.st = lambda i: 'The mission is lost.' if i == 1 else ''
        return v
    def guards(trigs, forces=(0, 1, 1, 3, 3, 3, 3, 3)):
        g, r = BD.defeat_problems(mock_view(trigs, forces))
        return len(g), len(r)
    late = ([0], [always], [A(4, time=20000), late_timer])
    for owner in (0, 13, 17, 18, 19, 20, 21):
        if owner == 13:
            continue
        forces = [owner - 18 if owner >= 18 else 0, 3, 3, 3, 3, 3, 3, 3]
        got = guards([late, ([owner], [zero], [A(2)])], forces)
        case(f'defeat: unguarded countdown defeat for owner {owner} containing the human fails', got == (1, 1), got)
    for owner in (19, 20, 21, 1):
        got = guards([late, ([owner], [zero], [A(2)])], (0, 3, 2, 3, 3, 3, 3, 3) if owner == 1 else
                     (0, owner - 18, owner - 18, 0, 0, 0, 0, 0))
        case(f'defeat: defeat trigger for owner {owner} without the human is not flagged', got == (0, 0), got)
    sw = lambda n: C(11, cmp=2, res=n)
    setsw = lambda n: A(13, num=n, mod=4, flags=4)
    countdown_armed = ([0], [always], [A(4, time=20000), late_timer, setsw(9)])
    got = guards([countdown_armed, ([0], [zero, sw(9)], defeat_reason)])
    case('defeat: switch set after the countdown protects the defeat', got == (0, 0), got)
    got = guards([late, ([0], [always], [setsw(9)]), ([0], [zero, sw(9)], defeat_reason)])
    case('defeat: switch set at mission start does not protect the defeat', got == (1, 0), got)
    got = guards([([0], [always], [setsw(9), A(4, time=20000), late_timer]), ([0], [zero, sw(9)], defeat_reason)])
    case('defeat: switch set before the countdown does not protect the defeat', got == (1, 0), got)
    got = guards([late, ([0], [zero, sw(9)], defeat_reason)])
    case('defeat: switch that no trigger sets does not protect the defeat', got == (1, 0), got)
    got = guards([countdown_armed, ([0], [sw(9)], [setsw(10)]), ([0], [zero, sw(10)], defeat_reason)])
    case('defeat: chained switch after an armed switch protects the defeat', got == (0, 0), got)
    absent = C(2, player=0, qty=0, unit=65, cmp=10)
    got = guards([([0], [C(2, player=0, qty=1, unit=65, cmp=0)], [setsw(11)]), ([0], [absent, sw(11)], defeat_reason)])
    case('defeat: switch armed when a unit appears protects a unit-absence defeat', got == (0, 0), got)
    got = guards([([0], [always], [setsw(11)]), ([0], [absent, sw(11)], defeat_reason)])
    case('defeat: switch set at start does not protect a unit-absence defeat', got == (1, 0), got)

    d = os.path.join(TMP, 'markdown_predecessor')
    cur = make(note(), name='M2_Fixture', folder=d)
    md = os.path.join(d, 'previous.md')
    with open(md, 'w') as f:
        f.write(note())
    out = MV.campaign_variety(cur, [md])
    text = chr(10).join(out)
    case('variety: markdown predecessor with repeated start, hook and defeat fails',
         len(out) == 1 and out[0].startswith('FAIL') and len([l for l in out[0].splitlines() if '- ' in l[:7]]) == 3
         and all(k in text for k in ('same start sector', 'MISSION_HOOK repeats', 'same defeat condition')), out)
    with open(md, 'w') as f:
        f.write(note(sector='top-left', hook='defend the northern ridge', defeat='timer'))
    out = MV.campaign_variety(cur, [md])
    case('variety: markdown predecessor with different start, hook and defeat passes', len(out) == 1 and out[0].startswith('OK'), out)

    d = os.path.join(TMP, 'sidecar_only')
    cur = make(None, name='M2_Fixture', folder=d)
    with open(os.path.join(d, 'build_info.json'), 'w') as f:
        f.write(note())
    out = MV.campaign_variety(cur, [])
    text = chr(10).join(out)
    case('variety: shared sidecar cannot declare the start, hook or defeat',
         len(out) == 1 and out[0].startswith('FAIL') and all(('lacks' in text and k in text) for k in ('START_POSITION', 'MISSION_HOOK', 'DEFEAT_CONDITION')), out)
    with open(os.path.join(d, 'Design_Note_M2_Fixture.md'), 'w') as f:
        f.write(note())
    with open(os.path.join(d, 'build_info.json'), 'w') as f:
        f.write(note(sector='top-right'))
    out = MV.campaign_variety(cur, [])
    case('variety: own design note passes despite a conflicting sidecar', len(out) == 1 and out[0].startswith('OK'), out)

    d1 = os.path.join(TMP, 'sidecar_repeat1')
    d2 = os.path.join(TMP, 'sidecar_repeat2')
    prevmap = make(note(), name='M1_Fixture', folder=d1)
    cur = make(note(), name='M2_Fixture', folder=d2)
    with open(os.path.join(d2, 'build_info.json'), 'w') as f:
        f.write('START_POSITION_REPEAT_OK: the story returns to the same base' + chr(10))
    out = MV.campaign_variety(cur, [prevmap])
    case('variety: sidecar cannot grant a repeat exemption',
         sum(1 for l in out if l.startswith('FAIL') and 'same start sector' in l) == 1, out)

    late_units = set(TR.TOP['Protoss']) | set(TR.MID['Protoss']) | TR.early_roster('Protoss')
    shuttle = 69
    zealot = next(u for u in TR.early_roster('Protoss') if TR.MM.uname(u) == 'Protoss Zealot')
    # A middle-tier Zerg Lurker requires the lower-tier Hydralisk.
    lurker = next(u for u in TR.MID['Zerg'] if TR.MM.uname(u) == 'Zerg Lurker')
    hydra = next(u for u in TR.early_roster('Zerg') if TR.MM.uname(u) == 'Zerg Hydralisk')
    out = TR.inverted_locks('Zerg', {lurker} | (TR.early_roster('Zerg') - {hydra}), '', '')
    case('tech: early-tier Hydralisk locked while its middle-tier Lurker is open fails',
         len(out) == 1 and 'Hydralisk' in out[0], out)
    mid_only = (set(TR.MID['Protoss']) | TR.early_roster('Protoss')) - {zealot}
    out = TR.inverted_locks('Protoss', mid_only, '', '')
    case('tech: Zealot locked with only unrelated middle-tier production open passes', out == [], out)
    templar = next(u for u in TR.TOP['Protoss'] if TR.MM.uname(u) == 'Protoss High Templar')
    out = TR.inverted_locks('Protoss', mid_only | {templar} | set(TR.TOP['Protoss']), '', '')
    case('tech: early-tier Zealot locked while higher-tier Gateway units are open fails',
         len(out) == 1 and 'Zealot' in out[0], out)
    out = TR.inverted_locks('Protoss', mid_only | {zealot}, '', '')
    case('tech: all lower tiers available passes', out == [], out)
    exemption = 'TECH_LOCK_OK: Shuttle :: this mission has no transport mechanic'
    out = TR.inverted_locks('Protoss', late_units - {shuttle}, exemption, 'escort the enemy shuttle')
    case('tech: merely naming the locked unit in the briefing fails',
         len(out) == 1 and 'do not say that Shuttle' in out[0], out)
    out = TR.inverted_locks('Protoss', late_units - {shuttle}, exemption, 'shuttles cannot be warped in during this mission')
    case('tech: briefing that states the lock passes', out == [], out)
    case('briefing: named places still fail when a count is stated',
         sum('named targets' in p for p in bprobs('- Destroy the 2 bases at West Nest and East Nest.')) == 1)

finally:
    shutil.rmtree(TMP, ignore_errors=True)

print('RESULT ' + ('FAIL: ' + '; '.join(FAILS) if FAILS else 'OK') + f' ({COUNT} cases)')
sys.exit(1 if FAILS else 0)
