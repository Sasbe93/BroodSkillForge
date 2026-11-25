#!/usr/bin/env python3
"""Fixtures for the checks added after the 'Brine Errand' review (t1040/t1041): each check must FAIL on a Brine-like
synthetic case and pass on a fixed one.
  python3 tools/bw/selftest_t1040_checks.py        (exit 1 if a fixture misbehaves)
Needs the built Outpost Nine (output/example_mission/Example_Mission.scx: python3 tools/bw/example_mission.py --no-checks);
its triggers are patched in memory for the trigger fixtures. Everything else is minimal synthetic data:
  reveal_removed        a revealer removed only with 'Remove Unit At Location' (Brine's ten revealers at two gates)
  spawn_after_reveal    the revealer goes before the announced units appear
  pause_frequency       six wave barks that pause the game every 50 s
  sclib reveal          sclib.reveal() / Map.T() never emit 'Remove Unit At Location' for a Map Revealer
  pressure_tail         the last wave at 15 minutes, an objective victory, a 25-minute slowest finish (Brine)
  doodad_variety        four areas with the same mix, 41 % wreckage (Brine); a dominant doodad
  points_of_interest    everything in one corner; an empty plateau
  speaker_fit           a named woman through the SCV portrait with a man's TTS voice (Sera Quill)
  base_defeat           a base mission without base-loss defeat; a defeat at second 0
  base_copy             an enemy base copied building by building from another map
  wave_variety          28 waves that differ by one unit; a shrinking finale
  spawn_visible         a spawn on open ground vs. one at the map edge
  bypass / route        a guard pack beside an open road (walkable around) vs. one in a corridor; waves on the road
  review_claims         Cursor's Brine self-review answers (pressure, difficulty, guards) against the check data
Set T1039_SCX to the review map (not part of the repository) to see the real checks refuse it."""
import sys, os, copy, struct, collections, math
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(H))
sys.path[:0] = [H, os.path.join(ROOT, 'tools', 'lib', 'bw'), os.path.join(ROOT, 'tools', 'lib')]
os.chdir(ROOT)
import path_tool as P
import check_scene_camera as SC, check_pressure_tail as PT, check_doodad_variety as DV, check_points_of_interest as POI
import check_speaker_fit as SF, check_base_defeat as BD, check_base_copy as BC, check_wave_variety as WV
import check_objective_paths as OP, check_review_claims as RC

EX = os.path.join(ROOT, 'output', 'example_mission', 'Example_Mission.scx')
if not os.path.isfile(EX): print('MISSING built example', EX, '- python3 tools/bw/example_mission.py --no-checks'); sys.exit(1)
ok = True
def fails(out): return [l for l in out if l.startswith('FAIL')]
def expect(name, out, want_fail, want=''):
    global ok
    f = fails(out); good = bool(f) == want_fail and (not want or any(want in l for l in f)); ok &= good
    print(('pass ' if good else 'WRONG') + f" {name}: {'FAIL' if f else 'OK'}  {(f or out or ['-'])[0][:150]}")

def act(t, loc=0, s=0, time=0, player=0, num=0, unit=0, mod=0):
    return struct.pack('<IIIIIIHBBBBH', loc, s, 0, time, player, num, unit, t, mod, 0x04, 0, 0)
def cond(t, loc=0, player=0, qty=0, unit=0, cmp=0, res=0):
    return struct.pack('<IIIHBBBBH', loc, player, qty, unit, cmp, t, res, 0, 0)
v0 = P.MapView(EX); notes0 = ''
LOC = next(i for i, n, *r in v0.locs if n == 'Ravine Camp'); P1, P2 = 0, 1
NOREV = [(c, a, o) for c, a, o in v0.trigs if not any(struct.unpack_from('<H', x, 24)[0] in (101, 229) and x[26] in (22, 23, 24, 25, 44) for x in a)]
def with_trigs(extra, base=True):
    """the example's triggers plus extra; base=False keeps only those without any Map Revealer (their texts stay)"""
    v = copy.copy(v0); v.trigs = (list(v0.trigs) if base else list(NOREV)) + extra; return v

# ---- reveal_removed (Brine: sclib appended 'Remove Unit At Location' after every revealer)
bad = [([cond(12, qty=200, cmp=0)], [act(44, loc=LOC, player=P1, num=1, unit=101), act(4, time=4000), act(25, loc=LOC, player=P1, unit=101)], {0})]
good = [([cond(12, qty=200, cmp=0)], [act(44, loc=LOC, player=P1, num=1, unit=101), act(4, time=4000), act(24, player=P1, unit=101)], {0})]
expect('reveal_removed: revealer removed At Location (Brine)', SC.reveals(with_trigs(bad, False), ''), True, 'At Location')
expect('reveal_removed: revealer removed with Remove Unit', SC.reveals(with_trigs(good, False), ''), False)
perm = [([cond(12, qty=200, cmp=0)], [act(44, loc=LOC, player=P1, num=1, unit=101)], {0})]
expect('reveal_removed: permanent, no reason', SC.reveals(with_trigs(perm, False), ''), True, 'never removed')
line = next(t for t in SC.map_texts(v0) if len(SC._norm(t)) >= 6)
q = ' '.join(SC._norm(line)[:8])
expect('reveal_removed: permanent with REVEAL_PERMANENT and a line the player hears',
       SC.reveals(with_trigs(perm, False), f'REVEAL_PERMANENT: Ravine Camp :: the camp stays in sight for the whole rescue :: "{q}"\n'), False)
# ---- spawn_after_reveal: camera and revealer, removed, the units come a trigger later
sab = [([cond(12, qty=300, cmp=0)], [act(44, loc=LOC, player=P1, num=1, unit=101), act(10, loc=LOC), act(24, player=P1, unit=101), act(13, num=200, mod=4)], {0}),
       ([cond(11, res=200, cmp=2)], [act(44, loc=LOC, player=P2, num=4, unit=37)], {1})]
sab = [(c, a, o) for c, a, o in sab]
sab[1] = ([struct.pack('<IIIHBBBBH', 0, 0, 0, 0, 2, 11, 200, 0, 0)], sab[1][1], {1})
expect('spawn_after_reveal: revealer gone before the units appear', SC.spawn_after_reveal(with_trigs(sab), ''), True)
sag = [([cond(12, qty=300, cmp=0)], [act(44, loc=LOC, player=P1, num=1, unit=101), act(10, loc=LOC), act(44, loc=LOC, player=P2, num=4, unit=37), act(24, player=P1, unit=101)], {0})]
expect('spawn_after_reveal: units created before the revealer goes', SC.spawn_after_reveal(with_trigs(sag), ''), False)
# ---- pause_frequency
pb = [([cond(12, qty=t, cmp=0)], [act(5), act(6)], {0}) for t in range(100, 400, 50)]
pg = [([cond(12, qty=t, cmp=0)], [act(5), act(6)], {0}) for t in (300, 700)]
v_np = copy.copy(v0); v_np.trigs = [(c, a, o) for c, a, o in v0.trigs if not any(x[26] == 5 for x in a)]
vb = copy.copy(v_np); vb.trigs = v_np.trigs + pb; vg = copy.copy(v_np); vg.trigs = v_np.trigs + pg
expect('pause_frequency: six barks that pause every 50 s', SC.pause_frequency(vb, ''), True)
expect('pause_frequency: two scenes 400 s apart', SC.pause_frequency(vg, ''), False)
# ---- sclib: no 'Remove Unit At Location' for revealers
import sclib
m = sclib.Map(64, 64, 0, 0, seed=1); m.loc('Here', 10, 10, 14, 14)
acts = m.reveal(P1, m.L('Here'))
kinds = [a[26] for a in acts]
expect('sclib.reveal removes with Remove Unit (24), never At Location (23/25)', ['FAIL x'] if (25 in kinds or 23 in kinds or 24 not in kinds) else ['OK'], False)

# ---- pressure_tail (Brine: waves every 32 s until 912 s, objective victory, no repeating spawn)
TD = 'TARGET_DURATION: 20 :: Easy 18 / Hard 25 :: Rescue=20\n'
W = [{'t': t} for t in range(80, 913, 32)]
expect('pressure_tail: last wave 912 s, objective victory, slowest finish 25 min (Brine)', PT.judge(W, [(61, None)], ['ZMEx'], [], TD), True)
expect('pressure_tail: waves until 1400 s', PT.judge(W + [{'t': 1400}], [(61, None)], [], [], TD), False)
expect('pressure_tail: a preserved trigger keeps spawning', PT.judge(W, [(61, None)], [], [70], TD), False)
expect('pressure_tail: no TARGET_DURATION at all', PT.judge(W, [(61, None)], [], [], ''), True)
expect('pressure_tail: timed victory 600 s after the last wave', PT.judge(W, [(61, 1512)], [], [], TD), True)

# ---- doodad_variety
cats = {'wreckage': [900, 901], 'remains': [950]}
same = [(d, rx * 32 + 5 + k % 20, ry * 32 + 5 + k // 20) for rx, ry in ((0, 0), (1, 0), (0, 1), (1, 1)) for k, d in enumerate([10] * 6 + [11] * 5 + [900] * 7)]
expect('doodad_variety: four areas with the same mix, 39 % wreckage (Brine)', DV.judge(same, cats, ''), True, 'region_sameness')
expect('doodad_variety: wreckage over the cap without WRECKAGE_WHY', DV.judge(same, cats, ''), True, 'wreckage_reason')
diff = []
for j, (rx, ry) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1))):
    for k in range(12): diff.append((20 + j * 10 + k % 5, rx * 32 + 5 + k, ry * 32 + 5))
expect('doodad_variety: every area its own mix, no wreckage', DV.judge(diff, cats, ''), False)
carpet = [(10, 5 + k, 5) for k in range(9)] + [(11, 5, 6), (12, 6, 6)] + diff[12:]
expect('doodad_variety: one doodad is 82 % of an area', DV.judge(carpet, cats, ''), True, 'region_dominant')
expect('doodad_variety: wreckage with WRECKAGE_WHY', [l for l in DV.judge(same, cats, 'WRECKAGE_WHY: the convoy was shot down here last week, the briefing names the crash site\n') if 'wreckage' in l], False)

# ---- points_of_interest (Brine: 5 of 12 areas empty, three bare plateaus)
Wd = Hd = 96; wk = [[True] * Wd for _ in range(Hd)]; flat = [[0] * Wd for _ in range(Hd)]
corner = [(5, 5, 'Zerg Hatchery'), (10, 8, 'Zerg Zergling')]
expect('points_of_interest: everything in one corner', POI.judge(Wd, Hd, wk, flat, corner, '', (3, 3)), True, 'empty_regions')
spread = [(16 + 32 * i, 16 + 32 * j, 'Zerg Zergling') for i in range(3) for j in range(3)]
expect('points_of_interest: something in every area', POI.judge(Wd, Hd, wk, flat, spread, '', (3, 3)), False)
plat = [[1 if 40 <= x < 60 and 40 <= y < 60 else 0 for x in range(Wd)] for y in range(Hd)]
spread2 = [p for p in spread if not (40 <= p[0] < 60 and 40 <= p[1] < 60)] + [(48, 70, 'Zerg Hydralisk')]
expect('points_of_interest: a 400-tile plateau with nothing on it', POI.judge(Wd, Hd, wk, plat, spread2, '', (3, 3)), True, 'empty_plateaus')

# ---- speaker_fit (Brine: Sera Quill, a named woman, talks through the SCV with a man's voice)
expect('speaker_fit: named woman through the SCV portrait (Brine)', SF.judge({'Sera Quill': {7}}, {}, {'Sera Quill': 'male'}, False), True, 'worker_portrait')
expect('speaker_fit: female character, Marine portrait', SF.judge({'Ilse Varn': {0}}, {'Ilse Varn': {'gender': 'female', 'unit': 'Marine'}}, {'Ilse Varn': 'female'}, True), True, 'portrait_gender')
expect('speaker_fit: speaker without Gender/Unit in the note', SF.judge({'Holt Vey': {0}}, {'Holt Vey': {}}, {}, True), True, 'fields_missing')
expect('speaker_fit: woman through the Dropship pilot, female voice, fields set',
       SF.judge({'Sera Quill': {11}}, {'Sera Quill': {'gender': 'female', 'unit': 'Dropship pilot portrait'}}, {'Sera Quill': 'female'}, True), False)
expect('speaker_fit: foreman who drives his SCV (Unit says so)', SF.judge({'Bram Kell': {7}}, {'Bram Kell': {'gender': 'male', 'unit': 'SCV: the foreman drives his own SCV'}}, {'Bram Kell': 'male'}, True), False)
expect('speaker_fit: TTS name parse (Ryan is male, not Aria)', ['OK'] if SF.tts_gender('en-GB-RyanNeural') == 'male' and SF.tts_gender('en-US-AriaNeural') == 'female' else ['FAIL parse'], False)

# ---- base_defeat (Brine: a base, no base-loss defeat)
expect('base_defeat: base mission without base-loss defeat (Brine)', BD.judge(True, [], None, ''), True, 'no_base_defeat')
expect('base_defeat: NO_BASE_DEFEAT with a reason', BD.judge(True, [], None, 'NO_BASE_DEFEAT: the mission is lost when the archivist falls; the camp only trains the escort\n'), False)
expect('base_defeat: base-loss defeat true at second 0', BD.judge(True, [12], 0, ''), True, 'instant_defeat')
expect('base_defeat: base-loss defeat armed later', BD.judge(True, [12], None, ''), False)

# ---- base_copy (Brine's bases = Soot Vespers' bases)
sig = frozenset((dx, dy, u) for dx, dy, u in [(-8, 2, 142), (-6, 8, 135), (-11, 6, 139), (-12, 14, 146), (-4, 16, 146)])
expect('base_copy: the same enemy base in another map', ['FAIL x'] if BC.compare([((50, 20), sig)], [((40, 30), sig)]) else ['OK'], True)
other = frozenset((dx + 3, dy - 2, u) for dx, dy, u in sig)
expect('base_copy: a different layout', ['FAIL x'] if BC.compare([((50, 20), sig)], [((40, 30), other)]) else ['OK'], False)

import tempfile, shutil
_td = tempfile.mkdtemp(prefix='bc_test_')
try:
    os.makedirs(os.path.join(_td, 'a')); os.makedirs(os.path.join(_td, 'b'))
    _fa = os.path.join(_td, 'a', 'map.scx'); _fb = os.path.join(_td, 'b', 'map.scx')
    open(_fa, 'wb').close(); open(_fb, 'wb').close()
    c_no = BC.candidates(_fa)
    expect('base_copy: neighbour folder is NOT scanned by default', ['FAIL neighbour scanned'] if os.path.realpath(_fb) in c_no else ['OK'], False)
    c_ex = BC.candidates(_fa, extra=[_fb])
    expect('base_copy: --against IS scanned and output/ is scanned', ['OK'] if (os.path.realpath(_fb) in c_ex and os.path.realpath(EX) in c_ex) else ['FAIL missing'], False)
finally:
    shutil.rmtree(_td, ignore_errors=True)
# ---- wave_variety
C = collections.Counter
w28 = [{'t': 80 + 32 * i, 'comp': C({37: 2 + i % 2, 38: 1 + (i // 2) % 2})} for i in range(28)]
expect('wave_variety: 28 waves that differ by a unit or two', WV.judge(w28, ''), True, 'groups')
shrink = [{'t': i, 'comp': c} for i, c in enumerate([C({37: 3}), C({38: 3}), C({39: 1}), C({37: 8, 38: 4}), C({38: 8, 37: 4}), C({39: 3, 37: 6}), C({37: 2, 38: 1}), C({38: 2}), C({37: 3, 38: 1})])]
expect('wave_variety: the finale shrinks', WV.judge(shrink, ''), True, 'finale shrinks')
grow = [{'t': i, 'comp': c} for i, c in enumerate([C({37: 3}), C({38: 3}), C({37: 2, 38: 2}), C({39: 1, 37: 4}), C({38: 6}), C({37: 8, 39: 1}), C({38: 5, 39: 2}), C({37: 10, 38: 4}), C({39: 3, 38: 6})])]
expect('wave_variety: different waves that grow', WV.judge(grow, ''), False)

# ---- spawn_visible: open ground vs. map edge (sources_at)
vs = copy.copy(v0); vs.U = [u for u in v0.U if u['o'] in v0.hum]
expect('spawn_visible: spawn on open ground', ['FAIL none'] if not WV.sources_at(vs, (60, 60), False, {}) else ['OK'], True)
expect('spawn_visible: spawn at the map edge', ['FAIL none'] if 'edge' not in WV.sources_at(vs, (vs.W - 2, 40), False, {}) else ['OK'], False)
expect('spawn_visible: wave created with a transport', ['FAIL none'] if 'transport' not in WV.sources_at(vs, (60, 60), True, {}) else ['OK'], False)

# ---- bypass and route threat (synthetic walk grid)
class G: pass
def grid(corridor):
    g = G(); g.W = g.H = 60; g.wk = [[(not corridor) or (28 <= y <= 31) for x in range(60)] for y in range(60)]; return g
for corridor, want in ((False, True), (True, False)):
    g = grid(corridor); seg, L, a, b = P.pathfind(g.W, g.H, g.wk, (2, 30), (57, 30))
    by = OP.bypassable(g, ('start_to_target', (2, 30), (57, 30), 0, seg, L), ['unit Zerg Zergling at (30,30)'])
    expect('bypass: guard pack on ' + ('a 4-tile corridor' if corridor else 'open ground beside the road'), ['FAIL bypassable'] if by else ['OK'], want)
o = {'paths': [('start_to_target', (2, 30), (57, 30), 0, [(x, 30) for x in range(2, 58)], 55)]}
far = [{'origin': (30, 2), 'dest': (2, 2), 'seg': [(30 - k, 2) for k in range(29)], 'label': 'w'}]
road = [{'origin': (57, 31), 'dest': (2, 31), 'seg': [(57 - k, 31) for k in range(56)], 'label': 'w'}]
expect('route_threat: waves far from the rescue route', ['FAIL x'] if len(OP.route_threat(o, far * 2, (2, 30))) < 2 else ['OK'], True)
expect('route_threat: waves that march down the route', ['FAIL x'] if len(OP.route_threat(o, road * 2, (2, 30))) < 2 else ['OK'], False)

# ---- review_claims: Cursor's Brine self-review against the data
BRINE = {
 'Q2': 'The walk from the Landing (24, 70) to the Brine Pen (116, 80) is 94 tiles, about 31 seconds of walking, through three Zerg packs near (48, 72), (72, 74) and (96, 76).',
 'Q3': 'Packs keep leaving the North Gate and the East Gate on their elapsed-time triggers until that victory or defeat actually fires.',
 'Q4': 'There is no per-difficulty branch and no spawn of 0. Easy, normal and hard therefore meet the same compositions.',
}
r = RC.judge(BRINE, True, 'pressure_tail fails: last wave 912 s, slowest finish 1500 s', False, ['unit Zerg Zergling at (48,72)'], True)
expect('review_claims: Brine Q3 claims pressure until the end', r, True, 'pressure')
expect('review_claims: Brine Q4 talks difficulties without a mechanism', r, True, 'difficulty')
expect('review_claims: Brine Q2 gives no detour for guarded routes', r, True, 'detour')
FIXED = {'Q2': 'The walk is 94 tiles; the three packs stand on open ground and could be walked around with a detour of 6 tiles, so they charge the road when the player passes.',
         'Q3': 'The last scripted wave comes at 1400 s, the slowest planned finish is 1500 s.',
         'Q4': 'One difficulty: Brood War custom maps have no engine difficulty and this map builds none.'}
expect('review_claims: honest answers', RC.judge(FIXED, False, '', False, [], True), False)

# ---- the review map itself (optional, outside the repository)
T1039 = os.environ.get('T1039_SCX')
if T1039 and os.path.isfile(T1039):
    for name, fn in [('reveal_removed', lambda: SC.reveals(P.MapView(T1039), '')), ('pressure_tail', lambda: PT.run(T1039)),
                     ('doodad_variety', lambda: DV.run(T1039)), ('points_of_interest', lambda: POI.run(T1039)),
                     ('speaker_fit', lambda: SF.run(T1039)), ('base_defeat', lambda: BD.run(T1039))]:
        expect(f'review map: {name}', fn(), True)
else: print('skip review-map fixture (set T1039_SCX=<map.scx>)')
print('SELFTEST', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
