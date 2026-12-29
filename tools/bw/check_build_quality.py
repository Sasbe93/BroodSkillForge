#!/usr/bin/env python3
"""build_quality: final-file evidence, variants, current runtime tests, computer AI plans and attack sounds.
   python3 tools/bw/check_build_quality.py MAP.scx|MAP.scm [--note PATH] [--required]
   python3 tools/bw/check_build_quality.py --inspect MAP
Reads the saved map files. The design note declares the records described in docs/bw-build-quality.md.
Every declaration present is checked. BUILD_QUALITY: required in the design note (or --required) also requires the
records for new maps. Unrestored Mute Unit Speech is checked on every map. Exit 1 on FAIL."""
import hashlib
import io
import os
import re
import shutil
import struct
import subprocess
import sys
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
for p in (HERE, os.path.join(ROOT, 'tools', 'lib')):
    if p not in sys.path:
        sys.path.insert(0, p)

KEYS = ('BUILD_QUALITY', 'BUILD_EVIDENCE', 'REVIEWED_WARN', 'INCLUDED_VARIANT', 'KNOWN_FAULT', 'ALTERNATIVE',
        'CURRENT_DECISION', 'SUPERSEDED_DECISION', 'RUNTIME_TEST', 'RUNTIME_MANUAL', 'AI_PLAN', 'AI_GATHER',
        'AI_FINISH', 'ATTACK_SOUND')
LEADERBOARDS = {17, 18, 19, 20, 21, 33, 34, 35, 36, 37, 40}
RESULT = re.compile(r'^(PASS|FAIL)\s+\[([A-Za-z0-9][A-Za-z0-9_-]*)\]\s*:')
from runtime_test import ID
AI_KEYS = ('repeated', 'finish', 'gather', 'gas')


def u32(b, o):
    return struct.unpack_from('<I', b, o)[0]


def digest(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def normalize(text):
    return re.sub(r'[\x00-\x08\x0b-\x1f]', '', text).strip()


def warning_id(text):
    return hashlib.sha256(re.sub(r'\s+', ' ', text.strip()).encode('utf8')).hexdigest()[:12]


def extract_warnings(text):
    out = []
    current = None
    for line in (text or '').splitlines():
        if re.match(r'^\s*WARN(?:ING)?\b', line):
            if current is not None:
                out.append(current)
            current = re.sub(r'^\s*WARN(?:ING)?\b\s*:?\s*', '', line).strip()
        elif current is not None and re.match(r'^\s{2,}-\s+', line):
            current += ' ' + line.strip()
        else:
            if current is not None:
                out.append(current)
            current = None
    if current is not None:
        out.append(current)
    return list(dict.fromkeys(out))


def archive_file(path, name):
    from eudplib.bindings._rust import mpqapi
    m = mpqapi.MPQ.open(path)
    try:
        return bytes(m.extract_file(name))
    finally:
        del m


def read_map(path):
    if path.lower().endswith('.chk'):
        with open(path, 'rb') as f:
            d = f.read()
    else:
        d = archive_file(path, r'staredit\scenario.chk')
    S = {}
    i = 0
    while i + 8 <= len(d):
        k = d[i:i + 4].decode('latin1')
        n = struct.unpack_from('<i', d, i + 4)[0]
        if n < 0 or i + 8 + n > len(d):
            raise ValueError(f'invalid CHK section {k!r} in {os.path.basename(path)}')
        part = d[i + 8:i + 8 + n]
        S[k] = S.get(k, b'') + part if k == 'TRIG' else part
        i += 8 + n
    strings = {}
    if 'STRx' in S and len(S['STRx']) >= 4:
        st, width, head = S['STRx'], 4, 4
        count = struct.unpack_from('<I', st, 0)[0]
    else:
        st, width, head = S.get('STR ', b''), 2, 2
        count = struct.unpack_from('<H', st, 0)[0] if len(st) >= 2 else 0
    for j in range(1, count + 1):
        pos = head + (j - 1) * width
        if pos + width > len(st):
            break
        o = int.from_bytes(st[pos:pos + width], 'little')
        if not o or o >= len(st):
            continue
        e = st.find(b'\0', o)
        strings[j] = st[o:e if e >= 0 else len(st)].decode('utf8', 'replace')
    T = S.get('TRIG', b'')
    if len(T) % 2400:
        raise ValueError(f'TRIG has an incomplete trigger in {os.path.basename(path)}')
    forces = S.get('FORC', b'')
    triggers = []
    for k in range(0, len(T), 2400):
        t = T[k:k + 2400]
        owners = set()
        for p in range(8):
            f = forces[p] if p < len(forces) else 255
            if t[2372 + p] or t[2372 + 17] or (f < 4 and t[2372 + 18 + f]):
                owners.add(p)
        conds = [t[c * 20:(c + 1) * 20] for c in range(16) if t[c * 20 + 15] and not t[c * 20 + 17] & 2]
        acts = [t[320 + a * 32:352 + a * 32] for a in range(64)
                if t[320 + a * 32 + 26] and not t[320 + a * 32 + 28] & 2]
        triggers.append({'index': k // 2400, 'conds': conds, 'acts': acts, 'owners': owners,
                         'flags': u32(t, 2368)})
    M = S.get('MRGN', b'')
    locations = {}
    for j in range(len(M) // 20):
        l, top, r, b = struct.unpack_from('<IIII', M, j * 20)
        sid = struct.unpack_from('<H', M, j * 20 + 16)[0]
        if sid in strings:
            locations[strings[sid]] = j + 1
    return {'sections': S, 'strings': strings, 'triggers': triggers, 'locations': locations, 'path': path}


def active(m):
    return [t for t in m['triggers'] if not t['flags'] & 8 and t['owners']]


def records(text):
    R = {k: [] for k in KEYS}
    fence = False
    for line in (text or '').splitlines():
        if line.lstrip().startswith(chr(96) * 3):
            fence = not fence
            continue
        if fence:
            continue
        m = re.match(r'^\s*(?:[-*]\s+)?(' + '|'.join(KEYS) + r')\s*:\s*(.*?)\s*$', line)
        if m:
            R[m.group(1)].append([x.strip() for x in m.group(2).split('::')])
    return R


def concrete(text, words=1):
    return bool(text) and not re.search(r'<[^>]*>', text) and len(re.findall(r"[\w'-]+", text)) >= words \
        and text.strip().lower() not in ('todo', 'tbd', 'placeholder', 'none')


def local_file(base, name):
    if not name or os.path.isabs(name) or re.match(r'^[A-Za-z]:', name):
        return None
    root = os.path.abspath(base)
    p = os.path.abspath(os.path.join(root, name.replace('\\', os.sep)))
    if os.path.commonpath([root, p]) != root:
        return None
    return p


def sound_problems(m, audio=None):
    """Unrestored muting halves combat volume. Declared custom attack audio is checked by audio_problem()."""
    F = []
    own = m['sections'].get('OWNR', b'')
    for t in active(m):
        muted = False
        for a in t['acts']:
            if a[26] == 30:
                muted = True
            elif a[26] == 31:
                muted = False
        if muted:
            # A cutscene may restore sound in a later trigger; require at least one restoring trigger per owner.
            missing = []
            for p in sorted(t['owners']):
                if own and p < len(own) and own[p] not in (5, 6):
                    missing.append(p)
                    continue
                if not any(p in o['owners'] and any(a[26] == 31 for a in o['acts']) for o in active(m)):
                    missing.append(p)
            if missing:
                F.append(f"trigger #{t['index']}: Mute Unit Speech is never followed by Unmute Unit Speech for "
                         + ', '.join(f'P{p + 1}' for p in missing) + ' (combat sounds stay at half volume)')
    return F


def audio_problem(data, name):
    if not data:
        return f'{name}: audio file is missing or empty'
    try:
        with wave.open(io.BytesIO(data), 'rb') as w:
            sw = w.getsampwidth()
            raw = w.readframes(w.getnframes())
        if sw == 1:
            silent = all(abs(b - 128) <= 1 for b in raw)
        elif sw in (2, 3, 4):
            peak = 0
            # Sampling the whole file is fine for short attack effects; inspect every frame's samples.
            for i in range(0, len(raw) - sw + 1, sw):
                v = abs(int.from_bytes(raw[i:i + sw], 'little', signed=True))
                if v > peak:
                    peak = v
                    if peak > (2 ** (8 * sw - 1)) * 0.003:
                        break
            silent = peak <= (2 ** (8 * sw - 1)) * 0.003
        else:
            return f'{name}: unsupported WAV sample width'
        return f'{name}: attack sound is silent' if silent else None
    except (wave.Error, EOFError):
        pass
    ff = shutil.which('ffmpeg')
    if not ff:
        return f'{name}: audio cannot be decoded (install FFmpeg to check this format)'
    p = subprocess.run([ff, '-v', 'error', '-i', 'pipe:0', '-f', 's16le', '-ac', '1', 'pipe:1'],
                       input=data, capture_output=True, timeout=60)
    if p.returncode or not p.stdout:
        return f'{name}: audio cannot be decoded'
    return audio_wave_problem(p.stdout, name)


def audio_wave_problem(raw, name):
    peak = max((abs(v[0]) for v in struct.iter_unpack('<h', raw[:len(raw) // 2 * 2])), default=0)
    return f'{name}: attack sound is silent' if peak <= 98 else None


def results(m):
    out = []
    for t in active(m):
        for a in t['acts']:
            if a[26] == 9 or a[26] in LEADERBOARDS:
                s = normalize(m['strings'].get(u32(a, 4), ''))
                r = RESULT.match(s)
                if r:
                    out.append((r.group(1), r.group(2), t))
                elif re.match(r'^(PASS|FAIL)\s*\[', s):
                    out.append(('INVALID', s, t))
    return out


def comments(m):
    return [normalize(m['strings'].get(u32(a, 4), '')) for t in active(m) for a in t['acts'] if a[26] == 47]


def meaningful(c):
    return any(x[15] != 22 for x in c)


def switch_guards(t):
    clear = {c[16] for c in t['conds'] if c[15] == 11 and c[14] == 3}
    sets = {u32(a, 20) for a in t['acts'] if a[26] == 13 and a[27] == 4}
    return clear & sets


def owner_player(x, t):
    p = u32(x, 16)
    return set(t['owners']) if p == 13 else {p}


def check(path, note_text='', required=False):
    """Return (failures, info). info['files'] lists companion files that must be included in the delivery."""
    F = []
    files = []
    R = records(note_text)
    base = os.path.dirname(os.path.abspath(path))
    m = read_map(path)
    required = required or bool(R['BUILD_QUALITY'])
    if R['BUILD_QUALITY'] and any(x != ['required'] for x in R['BUILD_QUALITY']):
        F.append('BUILD_QUALITY must be: BUILD_QUALITY: required')

    def bad_shape(key, n):
        good = []
        for x in R[key]:
            if len(x) != n or any(not v for v in x):
                F.append(f'{key}: expected {n} non-empty part(s) separated by " :: ": {" :: ".join(x)}')
            else:
                good.append(x)
        return good

    own = m['sections'].get('OWNR', b'')
    humans = {p for p in range(min(8, len(own))) if own[p] == 6}
    computers = {p for p in range(min(8, len(own))) if own[p] == 5}
    main_hash = digest(path)

    # 1. Evidence of the exact saved file
    ev = bad_shape('BUILD_EVIDENCE', 2)
    if required and not ev:
        F.append('BUILD_EVIDENCE is missing: inspect the final map and record its file name and SHA-256')
    if ev:
        if len(ev) != 1:
            F.append('BUILD_EVIDENCE: write exactly one line for the delivered map')
        for name, h in ev:
            if name != os.path.basename(path) or h.lower() != main_hash:
                F.append(f'BUILD_EVIDENCE does not match the final file {os.path.basename(path)} '
                         f'(actual SHA-256 {main_hash}); inspect this file again')

    # Runtime test file
    tests = []
    declined = False
    rt = R['RUNTIME_TEST']
    if required and not rt:
        F.append('RUNTIME_TEST is missing: every new map needs a separate trigger-based test map')
    for x in rt:
        if len(x) == 2 and x[0].lower() == 'declined':
            declined = True
            if not concrete(x[1], 4):
                F.append('RUNTIME_TEST declined needs the concrete reason (4+ words)')
            continue
        if len(x) != 1 or not x[0]:
            F.append('RUNTIME_TEST: use RUNTIME_TEST: <relative test map> or RUNTIME_TEST: declined :: <reason>')
            continue
        p = local_file(base, x[0])
        if not p or not os.path.isfile(p) or os.path.splitext(p)[1].lower() not in ('.scx', '.scm'):
            F.append(f'RUNTIME_TEST file is missing or outside the map folder: {x[0]}')
            continue
        if os.path.samefile(p, path):
            F.append('RUNTIME_TEST must be a separate map, not the delivered mission itself')
            continue
        tests.append(read_map(p))
        files.append(p)
    if declined and len(rt) > 1:
        F.append('RUNTIME_TEST cannot be both declined and declare a test map')

    # 2 and 3. Variants and alternatives
    maps = [(os.path.basename(path), m)] + [(os.path.basename(t['path']), t) for t in tests]
    included = {x[0].lower() for x in bad_shape('INCLUDED_VARIANT', 1)}
    for name, mm in maps:
        included.add(name.lower())
        for c in comments(mm):
            v = re.match(r'^VARIANT:\s*(\S+)\s*$', c)
            if v:
                included.add(v.group(1).lower())
    for name, fault in bad_shape('KNOWN_FAULT', 2):
        if not concrete(fault, 2):
            F.append(f'KNOWN_FAULT {name}: describe the unresolved fault')
        hit = name.lower() in included or os.path.basename(name.replace('\\', '/')).lower() in included
        p = local_file(base, name)
        if not hit and p and os.path.isfile(p):
            h = digest(p)
            hit = any(digest(mm['path']) == h for _, mm in maps)
        if hit:
            F.append(f'KNOWN_FAULT: variant {name} is included but its fault is unresolved: {fault}')
    # A test map may carry its own markers; check independent test-map notes as well.
    for t in tests:
        import design_brief
        self_notes = design_brief.select_map_notes(t['path'])
        for n in self_notes:
            stem = os.path.splitext(os.path.basename(t['path']))[0].lower()
            if stem not in os.path.basename(n).lower():
                continue
            with open(n, encoding='utf8', errors='replace') as f:
                tr = records(f.read())
            for x in tr['KNOWN_FAULT']:
                if len(x) == 2 and x[0].lower() in included:
                    F.append(f'KNOWN_FAULT: test map includes faulty variant {x[0]}: {x[1]}')

    for new, approved in bad_shape('ALTERNATIVE', 2):
        if new.lower() == approved.lower():
            F.append(f'ALTERNATIVE {new}: the alternative and the approved version must be different')
            continue
        for label, v in (('alternative', new), ('approved version', approved)):
            if v.lower().endswith(('.scx', '.scm')):
                p = local_file(base, v)
                if not p or not os.path.isfile(p):
                    F.append(f'ALTERNATIVE: {label} file {v} is missing; keep the approved version alongside it')
                elif v.lower() in {x[0].lower() for x in R['KNOWN_FAULT'] if x}:
                    F.append(f'ALTERNATIVE: {label} {v} has a known fault')
                elif p not in files and os.path.abspath(p) != os.path.abspath(path):
                    files.append(p)
            elif v.lower() not in included:
                F.append(f'ALTERNATIVE: {label} variant {v} is not included; keep the approved version alongside it')
        if new.lower().endswith(('.scx', '.scm')) and approved.lower().endswith(('.scx', '.scm')):
            a, b = local_file(base, new), local_file(base, approved)
            if a and b and os.path.isfile(a) and os.path.isfile(b) and digest(a) == digest(b):
                F.append(f'ALTERNATIVE: {new} and {approved} are identical files')

    # 4. Runtime tests assert current decisions
    current = {}
    for x in bad_shape('CURRENT_DECISION', 2):
        if not ID.match(x[0]) or not concrete(x[1], 2):
            F.append(f'CURRENT_DECISION needs an id and a concrete decision: {" :: ".join(x)}')
        if x[0] in current:
            F.append(f'CURRENT_DECISION {x[0]} is declared twice')
        current[x[0]] = x[1]
    superseded = set()
    for x in bad_shape('SUPERSEDED_DECISION', 2):
        superseded.add(x[0])
        if x[0] in current:
            F.append(f'decision {x[0]} is both current and superseded; give the changed decision a new id')
    manual = {}
    for x in bad_shape('RUNTIME_MANUAL', 2):
        manual[x[0]] = x[1]
        if not concrete(x[1], 4):
            F.append(f'RUNTIME_MANUAL {x[0]} needs instructions and a reason why standard triggers cannot test it')
        if x[0] not in current:
            F.append(f'RUNTIME_MANUAL {x[0]} does not name a current decision')
    if required and not current:
        F.append('CURRENT_DECISION is missing: list the current design decisions to test')

    if any(results(m)):
        F.append(f'{os.path.basename(path)}: the delivered mission contains runtime test results; move them to a separate test map')
    found = {}
    for tmap in tests:
        name = os.path.basename(tmap['path'])
        cs = [c.split(':', 1)[1].strip().lower() for c in comments(tmap) if c.startswith('SOURCE_SHA256:')]
        if cs != [main_hash]:
            F.append(f'{name}: test map was not built for the current final map {os.path.basename(path)}; rebuild and rebind it')
        town = tmap['sections'].get('OWNR', b'')
        for kind, did, t in results(tmap):
            if kind == 'INVALID':
                F.append(f'{name}: malformed test result {did!r}')
                continue
            found.setdefault(did, {}).setdefault(kind, []).append(t)
            if did in superseded:
                F.append(f'{name}: runtime test asserts superseded decision {did}')
            elif did not in current:
                F.append(f'{name}: runtime test {did} does not match any CURRENT_DECISION')
            if not any(p < len(town) and town[p] == 6 for p in t['owners']):
                F.append(f'{name}: runtime test {did} does not show its result to a human player')
            if any(a[26] == 3 for a in t['acts']) or t['flags'] & 4:
                F.append(f'{name}: runtime test {did} is preserved and can repeat its result')
            real = [c for c in t['conds'] if c[15] != 22]
            if not real:
                F.append(f'{name}: runtime test {kind} {did} is unconditional')
            elif kind == 'FAIL' and not any(c[15] in (1, 12) for c in real):
                F.append(f'{name}: runtime test {did} FAIL needs a time limit')
        F += [f'{name}: {x}' for x in sound_problems(tmap)]
    if tests:
        for did in current:
            pair = found.get(did, {})
            if did in manual and not pair:
                continue
            if 'PASS' not in pair or 'FAIL' not in pair:
                F.append(f'current decision {did} needs both a PASS and a FAIL trigger in the runtime test')
                continue
            for p in pair['PASS']:
                for f in pair['FAIL']:
                    if not (switch_guards(p) & switch_guards(f)):
                        F.append(f'runtime test {did}: PASS and FAIL need one shared switch so only one result appears')
                        break

    # 5. Computer AI plans
    plans = {}
    for k, v in bad_shape('AI_PLAN', 2):
        plans[k] = v
        if k not in AI_KEYS:
            F.append(f'AI_PLAN: unknown item {k}; use ' + ', '.join(AI_KEYS))
        if not concrete(v, 4):
            F.append(f'AI_PLAN {k}: write a concrete plan (4+ words)')
    if required and computers:
        for k in AI_KEYS:
            if k not in plans:
                F.append(f'AI_PLAN {k} is missing for this map with computer players')

    def attacks(t):
        out = []
        for a in t['acts']:
            if a[26] == 46 and a[27] == 2 and owner_player(a, t) & computers:
                out.append(a)
        return out

    def preserved(t):
        return bool(t['flags'] & 4 or any(a[26] == 3 for a in t['acts']))

    for (loc,) in bad_shape('AI_GATHER', 1):
        li = m['locations'].get(loc)
        if li is None:
            F.append(f'AI_GATHER location {loc!r} does not exist in the final map')
            continue
        ok = False
        for t in active(m):
            if not preserved(t):
                continue
            for a in attacks(t):
                if u32(a, 0) in (li, 64) and u32(a, 20) not in (0, li) and u32(a, 20) != 64:
                    if u32(a, 24) != 0 or struct.unpack_from('<H', a, 24)[0] == 0:
                        ok = True
        if not ok:
            F.append(f'AI_GATHER {loc}: no preserved trigger orders computer units from there to attack another location')

    for player, loc in bad_shape('AI_FINISH', 2):
        pm = re.fullmatch(r'P([1-8])', player)
        li = m['locations'].get(loc)
        if not pm or li is None:
            F.append(f'AI_FINISH {player} :: {loc}: unknown player or location')
            continue
        target = int(pm.group(1)) - 1
        ok = False
        for t in active(m):
            weak = any(c[15] in (2, 3, 15) and u32(c, 4) == target and
                       ((c[15] in (2, 3) and c[14] in (1, 10)) or (c[15] == 15 and c[14] == 0))
                       for c in t['conds'])
            if weak and any(u32(a, 20) == li for a in attacks(t)):
                ok = True
        if not ok:
            F.append(f'AI_FINISH {player}: no trigger sends a computer attack to {loc} when {player} is weakened')

    # 6. Attack sounds
    F += sound_problems(m)
    unix = m['sections'].get('UNIx') or m['sections'].get('UNIS') or b''
    custom = {i for i in range(min(228, len(unix))) if unix[i] == 0}
    declared = set()
    for x in R['ATTACK_SOUND']:
        if len(x) < 2 or not x[0].isdigit():
            F.append('ATTACK_SOUND: use ATTACK_SOUND: <unit id> :: stock or ATTACK_SOUND: <unit id> :: custom :: <audio file>')
            continue
        uid = int(x[0])
        declared.add(uid)
        if uid >= 228:
            F.append(f'ATTACK_SOUND: unit id {uid} is not a Brood War unit')
        elif len(x) == 2 and x[1] == 'stock':
            continue
        elif len(x) == 3 and x[1] == 'custom':
            p = local_file(base, x[2])
            data = b''
            if p and os.path.isfile(p):
                with open(p, 'rb') as f:
                    data = f.read()
            problem = audio_problem(data, x[2])
            if problem:
                F.append(f'ATTACK_SOUND unit {uid}: {problem}')
        else:
            F.append(f'ATTACK_SOUND unit {uid}: non-stock sounds need a custom audio file; silent attacks are refused')
    if required:
        import json
        with open(os.path.join(ROOT, 'data', 'bw', 'tech', 'bw_weapons.json'), encoding='utf8') as f:
            db = json.load(f)
        for uid in sorted(custom):
            u = db['units'].get(str(uid), {})
            if (u.get('ground') is not None or u.get('air') is not None) and uid not in declared:
                F.append(f'ATTACK_SOUND is missing for modified armed unit {uid}')

    return list(dict.fromkeys(F)), {'files': list(dict.fromkeys(os.path.abspath(f) for f in files)),
                                    'required': required, 'sha256': main_hash}


def warning_problems(text, warnings):
    R = records(text)
    F = []
    reviewed = {}
    for x in R['REVIEWED_WARN']:
        if len(x) < 2 or not concrete(' :: '.join(x[1:]), 4):
            F.append('REVIEWED_WARN needs a warning id and a concrete resolution (4+ words)')
        else:
            reviewed[x[0].lower()] = x
    warnings = list(dict.fromkeys(warnings))
    if R['BUILD_QUALITY']:
        for w in warnings:
            wid = warning_id(w)
            if wid not in reviewed:
                F.append(f'unreviewed warning {wid}: {w} - fix it or add REVIEWED_WARN: {wid} :: <concrete resolution>')
    return F


def note_for(path, explicit=None):
    if explicit:
        with open(explicit, encoding='utf8', errors='replace') as f:
            return f.read()
    import design_brief
    out = []
    for p in design_brief.select_map_notes(path):
        with open(p, encoding='utf8', errors='replace') as f:
            out.append(f.read())
    return '\n'.join(out)



def main(argv):
    a = list(argv)
    if not a or a[0] in ('-h', '--help'):
        print(__doc__)
        return 2
    note = None
    required = '--required' in a
    if required:
        a.remove('--required')
    if '--note' in a:
        i = a.index('--note')
        note = a[i + 1]
        del a[i:i + 2]
    if a and a[0] == '--inspect':
        p = a[1]
        m = read_map(p)
        U = m['sections'].get('UNIT', b'')
        print(f'BUILD_EVIDENCE: {os.path.basename(p)} :: {digest(p)}')
        print(f'INFO size {os.path.getsize(p)} bytes; {len(U) // 36} placed units; {len(m["triggers"])} triggers')
        counts = {}
        for i in range(0, len(U) - len(U) % 36, 36):
            key = (U[i + 16] + 1, struct.unpack_from('<H', U, i + 8)[0])
            counts[key] = counts.get(key, 0) + 1
        for (owner, uid), n in sorted(counts.items()):
            print(f'INFO P{owner} unit {uid}: {n}')
        for t in m['triggers']:
            for act in t['acts']:
                if act[26] in (9,) or act[26] in LEADERBOARDS:
                    s = normalize(m['strings'].get(u32(act, 4), ''))
                    if re.match(r'^(PASS|FAIL)\b', s):
                        print(f'INFO trigger #{t["index"]}: {s}')
        return 0
    rc = 0
    for p in a:
        try:
            F, _ = check(p, note_for(p, note), required)
        except Exception as e:
            F = [f'build_quality check crashed: {type(e).__name__}: {e}']
        for f in F:
            print('FAIL ' + f)
        print(f'RESULT build_quality: {"FAIL" if F else "PASS"} ({len(F)} problem(s)) {os.path.basename(p)}')
        rc |= bool(F)
    return rc


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))