"""Delivery gate: package a map only when every check passes and the design note is complete.

This is the ONLY supported way to hand a map, mission or campaign chapter to a user. It refuses (exit 1) when
  - no design note sits next to the map (Design_Note*.md) or a required line/section is missing,
  - any check reports a FAIL or crashes (tools/bw/predelivery_check.py; ranked maps: tools/bw/check_ranked_bw.py),
  - a mission is far below the reference quality band in several rows (tools/bw/quality_metrics.py,
    docs/quality-bar.md) without a `QUALITY_BAND_OK: <reason>` line in the design note,
  - delivered text (design note, voice script) is not English,
  - the map has no provenance record, no logged prompt, or an unrecorded human edit (tools/provenance.py verify,
    docs/provenance.md),
  - the map is not your own build: an old test map ('Chapter Test', 'Trigger Test', 'Test Map', 'Main Run', the old
    'ModSkillForge' name), a repository example ('EXAMPLE:' title), or a map with no build recorded in its provenance
    record (stamped only: a file found on the machine or made elsewhere),
  - the self-review is missing, unanswered, a placeholder, generic or copied (Self_Review_<map>.md from
    templates/Self_Review_template.md; tools/lib/self_review.py),
  - an exception line (*_OK) in the design note has no concrete reason (all of them are listed in the report),
  - the terrain has black (null) tiles in MTXM or TILE (tools/bw/check_black_tiles.py; repair with
    tools/bw/fix_black_tiles.py; ScmDraft imports are repaired on intake by scximport.load_scx),
  - the final file, variants, AI plan or sound muting fail the build-quality check, or a warning of a new
    map has no recorded review (tools/bw/check_build_quality.py, docs/bw-build-quality.md),
  - the opening review fails (tools/bw/opening_review.py: enemies in the start base, rescuables under fire, a quest
    already done with nobody moving); its idle-playthrough timeline is packed as OPENING_REVIEW.txt.
On success it writes output/delivery/<map>_delivery.zip with the map, the design note, the voice script, the
PNG previews and GATE_REPORT.json (what ran, the result of every check, the repository commit). Files with SECRET in
their name are never packed. The gate cannot judge how the map looks or plays: say what was not tested in-game.

usage (from the repository root):
  python3 tools/deliver.py output/MyMission.scx            # campaign mission
  python3 tools/deliver.py output/MyMelee.scx --ranked     # ranked / melee map (no design note needed)
  options: --note PATH (design note elsewhere), --out DIR, --check-only (run the gate, write no zip)
"""
import sys, os, re, glob, json, subprocess, tempfile, zipfile, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'lib'))
from check_summary import classify, summarise

REQUIRED_COMMON = [
    (r'^\s*TARGET_DURATION:', 'TARGET_DURATION: line (planned length and a time budget per objective)'),
    (r'^\s*OBJECTIVE_PATHS:', 'OBJECTIVE_PATHS: line for every main and side objective'),
    (r'^\s*TECH_LEVEL:', 'TECH_LEVEL: line (tech tree restricted to the chapter)'),
    (r'^#+\s*Characters', '## Characters section'),
]
REQUIRED = {
    'bw': REQUIRED_COMMON + [
        (r'^\s*MISSION_TYPE:', 'MISSION_TYPE: line'),
        (r'^\s*START_SETUP:', 'START_SETUP: line'),
    ],
}
GERMAN = re.compile(r'[äöüÄÖÜß]|\b(und|nicht|der|das|mit|wird|sind|oder|auch|werden|eine|einen|Einheit|Aufgabe|Spieler)\b')   # case-sensitive: 'MIT' licence is English
TEST_TITLE = re.compile(r'chapter test|trigger test|test ?map|testmap|main run|\bdebug\b|vibemodforge|modskillforge|\bwip\b', re.I)
QUALITY_REFUSE_ROWS = 4   # rows below the reference band that refuse a mission without QUALITY_BAND_OK (docs/quality-bar.md)


def preflight(game):
    """Dependencies the checks need. Without them many checks crash or skip, so the gate stops first
    (external/README.md says where each comes from)."""
    out = []
    if game == 'bw':
        iso = os.environ.get('ISOMTOOL') or os.path.join(ROOT, 'tools', 'lib', 'bw', 'isomtool')
        if not (os.path.isfile(iso) or os.path.isfile(iso + '.exe')):
            out.append('missing isomtool (python3 tools/bw/build_isomtool.py, docs/bw-terrain-setup.md)')
    return out


def find_note(mp, explicit=None):
    if explicit: return explicit if os.path.isfile(explicit) else None
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'lib'))
    import design_brief as _DB
    c = _DB.select_map_notes(mp)
    return c[0] if c else None


def note_problems(game, text):
    return [why for rx, why in REQUIRED[game] if not re.search(rx, text, re.M | re.I)]


def english_problems(path):
    out = []
    for i, line in enumerate(open(path, encoding='utf8', errors='replace'), 1):
        if line.lstrip().startswith(('```', '    ')): continue
        m = GERMAN.search(line)
        if m: out.append(f'{os.path.basename(path)}:{i}: non-English text "{m.group(0)}"')
    return out


_GATE_OUTPUTS = None


def run(cmd, env=None):
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, env=env, timeout=7200)
    out = p.stdout + p.stderr
    if _GATE_OUTPUTS is not None:
        _GATE_OUTPUTS.append(out)
    return p.returncode, out


def build_quality(mp, ranked, note, rep, outputs):   # gate:build_quality
    """Check the saved map, its variants; collect every checker warning."""
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'bw'))
    try:
        import check_build_quality as Q
        nf = find_note(mp, note)
        text = Q.note_for(mp, nf) if nf else ''
        F, info = Q.check(os.path.abspath(mp), text)
        warnings = []
        for out in outputs:
            warnings += Q.extract_warnings(out)
        warnings += list(rep.get('warnings', []))
        warnings = list(dict.fromkeys(warnings))
        F += Q.warning_problems(text, warnings)
        rep['build_quality'] = {'sha256': info['sha256'], 'files': [
            os.path.relpath(f, os.path.dirname(os.path.abspath(mp))).replace(os.sep, '/') for f in info['files']]}
        rep['checker_warnings'] = [{'id': Q.warning_id(w), 'warning': w} for w in warnings]
        for w in warnings:
            if w not in rep.get('warnings', []):
                rep.setdefault('warnings', []).append(f'{w} [warning id {Q.warning_id(w)}]')
            else:
                rep['warnings'][rep['warnings'].index(w)] = f'{w} [warning id {Q.warning_id(w)}]'
    except Exception as e:
        F = [f'build_quality check crashed: {type(e).__name__}: {e}']
    rep['checks']['build_quality'] = {'status': 'FAIL' if F else 'OK', 'fails': F}
    rep['problems'] += ['build_quality: ' + f for f in F]


def gate(mp, ranked=False, note=None):
    global _GATE_OUTPUTS
    previous = _GATE_OUTPUTS
    _GATE_OUTPUTS = []
    try:
        rep = _gate(mp, ranked, note)
        outputs = _GATE_OUTPUTS
    finally:
        _GATE_OUTPUTS = previous
    if rep.get('game') == 'bw':
        build_quality(mp, ranked, note, rep, outputs)
    return rep


def black_tiles(mp, rep):
    """black (null) terrain tiles refuse every map, mission or ranked (ScmDraft edits left black patches)"""
    rc, out = run([sys.executable, 'tools/bw/check_black_tiles.py', os.path.abspath(mp)])
    fails = [l for l in out.splitlines() if l.startswith('FAIL')]
    crash = 'Traceback (most recent call last)' in out
    rep['checks']['black_tiles'] = {'status': 'CRASH' if crash else 'FAIL' if fails or rc else 'OK', 'fails': fails[:5]}
    if fails or rc or crash:
        rep['problems'].append('black tiles: null terrain tiles drawn black - repair with python3 tools/bw/fix_black_tiles.py MAP --png (keeps neighbours, units and doodads)')


def _gate(mp, ranked=False, note=None):
    rep = {'map': os.path.basename(mp), 'time': datetime.datetime.now().astimezone().isoformat(timespec='seconds'),
           'problems': [], 'checks': {}, 'mode': None}
    ext = os.path.splitext(mp)[1].lower()
    game = 'bw' if ext in ('.scx', '.scm') else None
    if not game:
        rep['problems'].append(f'unsupported map type {ext} (StarCraft: Brood War .scx/.scm; a campaign: run the gate on every mission)'); return rep
    rep['game'] = game
    try: rep['commit'] = subprocess.check_output(['git', '-C', ROOT, 'rev-parse', '--short', 'HEAD'], text=True).strip()
    except Exception: rep['commit'] = None
    try: rep['dirty'] = bool(subprocess.check_output(['git', '-C', ROOT, 'status', '--porcelain', '--', 'tools', 'data'], text=True).strip())
    except Exception: rep['dirty'] = None
    black_tiles(mp, rep)
    if ranked:
        rep['mode'] = 'ranked'
        planning_choices(mp, note, rep, ranked=True)
        editor_and_production(mp, note, rep)
        provenance(mp, rep)
        
        tool = 'tools/bw/check_ranked_bw.py'
        rc, out = run([sys.executable, tool, mp])
        st, fails = classify(out)
        if rc != 0 and st == 'OK': st = 'FAIL'; fails = [f'{tool} exited {rc}']
        rep['checks']['ranked'] = {'status': st, 'fails': fails[:20]}
        if st in ('FAIL', 'CRASH'): rep['problems'].append(f'ranked check: {st} ({len(fails)} findings)')
        return rep
    rep['mode'] = 'mission'
    rep['problems'] += preflight(game)
    provenance(mp, rep)
    nf = find_note(mp, note)
    if not nf:
        rep['problems'].append('no design note next to the map (Design_Note_<map>.md from templates/Design_Note_template.md)')
        text = ''
    else:
        rep['note'] = os.path.basename(nf); text = open(nf, encoding='utf8', errors='replace').read()
        for p in note_problems(game, text): rep['problems'].append('design note lacks ' + p)
        design_brief(text, rep)
        planning_choices(mp, note, rep)
        editor_and_production(mp, note, rep)
        for p in english_problems(nf)[:5]: rep['problems'].append(p)
    for vs in glob.glob(os.path.join(os.path.dirname(os.path.abspath(mp)), 'Voice_Script*.md')):
        for p in english_problems(vs)[:3]: rep['problems'].append(p)
    foreign_map(mp, rep)
    self_review(mp, rep, text)
    exceptions(text, rep)
    voice_audio(mp, rep)
    traceability(rep)
    rc, out = run([sys.executable, 'tools/bw/opening_review.py', os.path.abspath(mp), '--timeline'])
    rep['opening_review'] = out
    of = [l for l in out.splitlines() if l.startswith('FAIL')]
    rep['checks']['opening_review'] = {'status': 'CRASH' if 'Traceback' in out else 'FAIL' if of else 'OK', 'fails': of[:10]}
    if of or 'Traceback' in out: rep['problems'].append(f'opening_review: {len(of)} FAIL line(s) - what the player meets in the first minutes (tools/bw/opening_review.py --timeline)')
    rc, out = run([sys.executable, 'tools/bw/predelivery_check.py', os.path.abspath(mp)])
    fails = [l for l in out.splitlines() if l.startswith('FAIL')]
    crash = 'Traceback (most recent call last)' in out
    rep['checks']['predelivery_check'] = {'status': 'CRASH' if crash else 'FAIL' if fails or rc else 'OK', 'fails': fails[:40]}
    if fails or rc or crash: rep['problems'].append(f'predelivery_check: {len(fails)} FAIL line(s)' + (' and a crash' if crash else ''))
    rc, out = run([sys.executable, 'tools/bw/quality_metrics.py', os.path.abspath(mp), '--json'])
    try:
        qm = json.loads(out[out.index('{'):]); rep['quality_metrics'] = qm
        low = qm.get('below_band', [])
        ok = re.search(r'^\s*QUALITY_BAND_OK:\s*(\S.*)$', text, re.M)
        if ok and 'repository example' in ok.group(1).lower() and os.path.splitext(os.path.basename(mp))[0] not in example_maps():
            rep['problems'].append('QUALITY_BAND_OK copied from a repository example: only the example missions may use that reason; '
                                   'build a mission that reaches the band (docs/quality-bar.md) or give your own reason')
        if len(qm.get('on_floor', [])) >= 5:
            rep.setdefault('warnings', []).append(f'quality rows on the band floor: {", ".join(qm["on_floor"])} (built for the metric?)')
        if len(low) >= QUALITY_REFUSE_ROWS and not ok:
            rep['problems'].append(f'{len(low)} quality rows below the reference band ({", ".join(low)}); '
                                   'see docs/quality-bar.md, or explain with QUALITY_BAND_OK: <reason>')
    except Exception:
        rep['problems'].append('quality_metrics.py failed: ' + out[-300:])
    return rep


def map_title(mp):
    """(scenario title, description) from SPRP"""
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'bw')); sys.path.insert(0, os.path.join(ROOT, 'tools', 'lib', 'bw'))
    import struct, check_story_delivery as C
    S = C._sections(mp); st = C._strings(S); sp = S.get('SPRP', b'\0' * 4)
    t, d = struct.unpack_from('<HH', sp)
    return st.get(t, ''), st.get(d, '')


def foreign_map(mp, rep):   # gate:example_copy
    """refuse maps that are not the agent's own build (an old instrumented test map, title 'Chapter Test
    (Main Run)', author ModSkillForge, passed many static checks in review)"""
    base = os.path.splitext(os.path.basename(mp))[0]
    try: title, desc = map_title(mp)
    except Exception as e: rep['problems'].append(f'map title unreadable: {e!r}'); return
    rep['title'] = title
    if TEST_TITLE.search(title) or TEST_TITLE.search(desc):
        rep['problems'].append(f'map title/description {title!r} names an old test map or the old repository: never deliver an existing '
                               'map (old test maps, other agents\' files, files found on the machine); build your own with the builders')
    if base not in example_maps() and (title.upper().startswith('EXAMPLE') or ('example mission (broodskillforge)' in desc.lower() or 'example mission (vibebroodforge)' in desc.lower())):
        rep['problems'].append(f'map {title!r} is a repository example: build your own mission (examples show the structure only)')
    try:
        sys.path.insert(0, os.path.join(ROOT, 'tools', 'lib')); import forge_provenance as P
        rec, _, _ = P.read_map(mp)
        if rec and P.summarize(rec)['summary'].get('build_count', 0) == 0:
            rep['problems'].append('the provenance record has no build: the map was stamped, not built with the repository builders '
                                   '(a file found on the machine or made elsewhere is not your result)')
        if rec:
            ag = ' '.join(P.summarize(rec)['summary'].get('agents', []))
            if 'unknown' in ag.lower():
                rep.setdefault('warnings', []).append(f'provenance agent version is unknown ({ag}): log your real agent version, never guess the model')
    except Exception as e:
        rep['provenance_error'] = repr(e)


def example_maps():
    """map names of the repository examples (tools/bw/example_mission.py, tools/bw/examples/ex_*.py)"""
    names = {'Example_Mission'}
    for f in glob.glob(os.path.join(ROOT, 'tools', 'bw', 'examples', 'ex_*.py')):
        names.add('Ex_' + '_'.join(w.capitalize() for w in os.path.basename(f)[3:-3].split('_')))
    return names



def editor_and_production(mp, note, rep):   # gate:editor_and_production
    """Apply classic placement and production audits to an explicitly supplied design note."""
    if not note:
        return
    fails = []
    try:
        sys.path.insert(0, os.path.join(ROOT, 'tools', 'bw'))
        import check_classic_placement as CP
        import check_production_sources as PS
        from scximport import chk_sections
        with open(note, encoding='utf-8-sig', errors='replace') as f:
            text = f.read()
        S = None
        if CP.is_classic(text):
            S = chk_sections(mp)[0]
            fails += [x for x in CP.report(CP.analyse(S)) if x.startswith('FAIL')]
        if PS.required(text) or any(len(l.split('::')) > 3 for l in CP.entries(text, 'WAVE_SOURCE')):
            S = S if S is not None else chk_sections(mp)[0]
            fails += [x for x in PS.report(PS.analyse(S, text)) if x.startswith('FAIL')]
    except Exception as e:
        fails.append('editor_and_production crashed: %s: %s' % (type(e).__name__, e))
    rep['checks']['editor_and_production'] = {'status': 'FAIL' if fails else 'OK', 'fails': fails[:20]}
    rep['problems'] += fails


def planning_choices(mp, note, rep, ranked=False):   # gate:planning_choices
    """Recorded sketch choice and clarifications; a sketch itself is never required."""
    try:
        sys.path.insert(0, os.path.join(ROOT, 'tools'))
        import planning_choices as PC
        nf = find_note(mp, note)
        pr = []
        if nf and ranked and not note:
            base = os.path.splitext(os.path.basename(mp))[0].lower()
            if os.path.basename(nf).lower() not in ('design_note_' + base + '.md', base + '_design_note.md'):
                nf = None
        if nf:
            with open(nf, encoding='utf-8-sig', errors='replace') as f:
                pr = PC.problems(f.read(), required=True)
    except Exception as e:
        pr = ['planning_choices crashed: %s: %s' % (type(e).__name__, e)]
    rep['checks']['planning_choices'] = {'status': 'FAIL' if pr else 'OK', 'fails': pr[:10]}
    rep['problems'] += pr


def design_brief(text, rep):   # gate:design_brief
    """the design brief lines (TARGET_DURATION, POWER_BUDGET, FIRST_CONTACT, VARIETY; tools/lib/design_brief.py)"""
    import design_brief as DB
    pr = DB.problems(text)
    rep['checks']['design_brief'] = {'status': 'FAIL' if pr else 'OK', 'fails': pr[:10]}
    rep['problems'] += pr


def voice_audio(mp, rep):   # gate:voice_audio
    """voice files are real speech: no silence, tones, stubs or one file for every line (tools/lib/voice_audio.py)"""
    import voice_audio as VA
    d = os.path.dirname(os.path.abspath(mp)); files = {}
    try: files.update(VA.from_archive(mp))
    except Exception as e: rep.setdefault('warnings', []).append(f'voice_audio could not read the map archive: {e}')
    for sub in ('voice', 'Voice', 'sounds', 'Sounds'):
        if os.path.isdir(os.path.join(d, sub)): files.update({sub + '/' + k: v for k, v in VA.from_folder(os.path.join(d, sub)).items()})
    pr = VA.problems(files)
    rep['checks']['voice_audio'] = {'status': 'FAIL' if pr else 'OK', 'fails': pr[:10], 'files': len(files)}
    if pr: rep['problems'].append(f'voice audio: {len(pr)} problem(s): ' + '; '.join(pr[:3]))


def traceability(rep):   # gate:traceability
    """every rule in docs/rules has a check or is manual, and the table is current (tools/check_rule_traceability.py)"""
    rc, out = run([sys.executable, 'tools/check_rule_traceability.py'])
    rep['checks']['rule_traceability'] = {'status': 'OK' if rc == 0 else 'FAIL', 'fails': [l for l in out.splitlines() if l.startswith('FAIL')][:10]}
    if rc != 0: rep['problems'].append('repository rule traceability fails (tools/check_rule_traceability.py): fix the repository, not the map')

EXC_LINE = re.compile(r'^\s*([A-Z][A-Z0-9_]*_OK)\b[:\s]*(.*)$', re.M)


def exceptions(text, rep):   # gate:exception_reason
    """every *_OK exception line of the design note goes into the report; placeholder or thin reasons refuse"""
    ex = []
    for k, why in EXC_LINE.findall(text or ''):
        reason = why.split('::')[-1].strip()
        ex.append({'key': k, 'line': (k + ': ' + why.strip())[:300]})
        if re.search(r'<[^>]{1,40}>', why) or len(re.findall(r"[\w'-]+", reason)) < 4:
            rep['problems'].append(f'exception {k} needs a concrete reason (4+ words, no placeholder): {why.strip()[:120]!r}')
    rep['exceptions'] = ex


def self_review_vocab(mp, note_text):
    v = set()
    try:
        sys.path.insert(0, os.path.join(ROOT, 'tools', 'bw')); import path_tool
        mv = path_tool.MapView(os.path.abspath(mp))
        for l in mv.locs: v |= {l[1]} | set(re.findall(r'[A-Za-z][\w-]{3,}', l[1]))
    except Exception: pass
    v |= set(re.findall(r'\b[A-Z][a-z]{3,}(?:\s[A-Z][a-z]{3,})?\b', note_text or ''))      # names from the design note
    return v


def self_review(mp, rep, note_text):   # gate:self_review
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'lib')); import self_review as SR
    tpl = ''
    try: tpl = open(os.path.join(ROOT, 'templates', 'Self_Review_template.md'), encoding='utf8').read()
    except Exception: pass
    others = [f for f in glob.glob(os.path.join(ROOT, 'output', '**', 'Self_Review*.md'), recursive=True)]
    pr = SR.problems(mp, self_review_vocab(mp, note_text), 'bw', tpl, others)
    rep['checks']['self_review'] = {'status': 'FAIL' if pr else 'OK', 'fails': pr[:10]}
    rep['problems'] += pr
    f = SR.find(mp)
    if f: rep['self_review'] = os.path.basename(f)


def provenance(mp, rep):
    """hidden provenance record (docs/provenance.md): prompts logged, no unrecorded human edit"""
    rc, out = run([sys.executable, 'tools/provenance.py', 'verify', os.path.abspath(mp)])
    lines = [l for l in out.splitlines() if l.startswith(('OK', 'WARN', 'FAIL'))]
    rep['checks']['provenance'] = {'status': 'FAIL' if rc else 'OK', 'fails': [l for l in lines if l.startswith('FAIL')]}
    if rc: rep['problems'].append('provenance: ' + '; '.join(l for l in lines if l.startswith('FAIL'))[:400]
                                  or 'provenance verify failed: ' + out[-300:])
    try:
        sys.path.insert(0, os.path.join(ROOT, 'tools', 'lib')); import forge_provenance as P
        rec, _, loc = P.read_map(mp)
        if rec: rep['provenance'] = dict(P.summarize(rec)['summary'], stored_in=loc, record_id=rec.get('record_id'))
    except Exception as e: rep['provenance_error'] = repr(e)


def package(mp, rep, outdir):
    d = os.path.dirname(os.path.abspath(mp)); base = os.path.splitext(os.path.basename(mp))[0]
    files = [mp]
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'lib'))
    import design_brief as _DB
    for pfx in ('Design_Note', 'Self_Review', 'Voice_Script'):
        files += _DB.select_map_companion(mp, pfx)
    for pat in ('Campaign_Outline*.md', base + '*.png'):
        files += glob.glob(os.path.join(d, pat))
    files = [f for f in dict.fromkeys(os.path.abspath(f) for f in files) if 'SECRET' not in os.path.basename(f).upper()]
    companions = []
    for rel in rep.get('build_quality', {}).get('files', []):
        f = os.path.abspath(os.path.join(d, rel))
        if os.path.commonpath([d, f]) != d:
            raise ValueError('companion file is outside the map folder')
        if any('SECRET' in part.upper() for part in rel.replace('\\', '/').split('/')):
            raise ValueError('companion file is marked SECRET and cannot be packed')
        if f not in files:
            files.append(f)
            companions.append((f, rel))
    archives = dict(companions)
    os.makedirs(outdir, exist_ok=True)
    zp = os.path.join(outdir, base + '_delivery.zip')
    with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
        for f in files: z.write(f, os.path.join(base, archives.get(f, os.path.basename(f))))
        if rep.get('opening_review'): z.writestr(os.path.join(base, 'OPENING_REVIEW.txt'), rep['opening_review'])
        z.writestr(os.path.join(base, 'GATE_REPORT.json'), json.dumps({k: v for k, v in rep.items() if k != 'opening_review'}, indent=1))
    return zp, files


def main():
    a = sys.argv[1:]
    if not a or a[0] in ('-h', '--help'): print(__doc__); sys.exit(2)
    note = None; outdir = os.path.join(ROOT, 'output', 'delivery')
    if '--note' in a: i = a.index('--note'); note = a[i + 1]; del a[i:i + 2]
    if '--out' in a: i = a.index('--out'); outdir = a[i + 1]; del a[i:i + 2]
    ranked = '--ranked' in a; check_only = '--check-only' in a
    maps = [x for x in a if not x.startswith('--')]
    rc = 0
    for mp in maps:
        if not os.path.isfile(mp): print(f'REFUSED {mp}: file not found'); rc = 1; continue
        rep = gate(mp, ranked, note)
        rep['verdict'] = 'PASS' if not rep['problems'] else 'REFUSED'
        print(f'### {mp}')
        for p in rep['problems']: print('  FAIL', p)
        for k, v in rep.get('checks', {}).items():
            if v['status'] in ('FAIL', 'CRASH') and v['fails']: print(f'    {k}: {v["fails"][0][:200]}')
        for w in rep.get('warnings', []): print('  WARN', w)
        if rep.get('dirty'): print('  WARN tools/ or data/ have uncommitted changes: the report names the commit, not your edits')
        if rep['problems']:
            print(f'RESULT deliver: REFUSED ({len(rep["problems"])} problem(s)). Fix them and run the gate again; never deliver around it.')
            rc = 1; continue
        if check_only:
            print('RESULT deliver: PASS (check only, nothing packed)'); continue
        zp, files = package(mp, rep, outdir)
        print(f'RESULT deliver: PASS -> {os.path.relpath(zp, ROOT)} ({len(files)} files + GATE_REPORT.json)')
        print('  Read OPENING_REVIEW.txt in the ZIP (what the player meets in the first minutes) before you report.')
        print('  Tell the user what was NOT tested in-game (the checks are static or simulated).')
        if rep.get('exceptions'): print(f'  {len(rep["exceptions"])} exception line(s) (*_OK) are listed in GATE_REPORT.json: name them in your report.')
        print('  Recommended before you hand it over: an independent review by a fresh agent (docs/review-prompt.md).')
    sys.exit(rc)


if __name__ == '__main__':
    main()
