#!/usr/bin/env python3
"""check_characters.py MAP.scx or DIR  -- character check (rules GEN-MEMORABLE-CHARACTERS, BW-CHARACTERS-DISTINCT).
FAIL: Design_Note lacks '## Characters', or a speaking named character lacks an entry with all fields
      Trait / Goal (want) / Weakness (fear or flaw) / Voice / Fingerprint (vocabulary, sentence shape,
      what they never say) / Relationship (to at least one other character) / Change (how they change across
      chapters) / Tone / Moments (Quirk optional); or the whole cast shares one Tone; or the design note has
      no 'CHAPTER_STAKE: <character> :: <what they personally stand to lose or gain> :: <the beat where that
      stake changes: a decision, loss or disagreement, not only objective exposition>' line; or a cast of 3+
      named characters lets the same two voices carry every dialogue line (SPEAKER_CAST_OK: <reason> exempts
      a deliberately two-voice chapter).
WARN: every character of a cast of 3+ has a Quirk (not everyone needs a tic; others stand out by personality).
WARN: a main character (>=3 lines) has < 3 non-functional lines (lines without objective/order words).
The blind-speaker test itself (cover the names; swapped lines must be noticeable) and continuity of character
(grudges, debts, changed trust from earlier chapters) are judgement: the self-review records them."""
import sys, os, re, glob
FIELDS = ['Trait', 'Goal', 'Weakness', 'Voice', 'Fingerprint', 'Relationship', 'Change', 'Tone', 'Moments']
GENERIC = {'voice', 'station ai', 'narrator', 'soldier', 'peasant', 'guard', 'scout', 'messenger', 'system'}
OBJ = re.compile(r"\b(destroy|kill|defend|hold|protect|escort|guard|find|build|clear|take|reach|bring|rescue|free|attack|gather|burn|break|survive|go|move|come|follow|light|north|south|east|west|gate|camp|base|objective|wave|minutes?|seconds?)\b", re.I)

def run(arg):
    arg = os.path.abspath(arg); D = arg if os.path.isdir(arg) else os.path.dirname(arg)
    stem = '' if os.path.isdir(arg) else os.path.splitext(os.path.basename(arg))[0]
    notes = sorted(glob.glob(os.path.join(D, 'Design_Note*.md')))
    pick = [n for n in notes if stem and n.endswith('_' + stem + '.md')] or [n for n in notes if '.bak' not in n]
    note = pick[0] if pick else None
    lines = {}
    for f in glob.glob(os.path.join(D, '**', '*.md'), recursive=True) + glob.glob(os.path.join(D, 'src', '*.py')):
        if 'SECRET' in f or 'Design_Note' in f: continue
        for name, t in re.findall(r"\*\*([A-Z][\w' .-]{1,40}):\*\*\s*(.+)", open(f, errors='ignore').read()):
            lines.setdefault(name.strip(), []).append(t)
    speakers = [n for n in lines if n.lower() not in GENERIC and not n.lower().startswith('the voice')]
    fails, warns = [], []
    ents = {}
    if not note:
        fails.append('no Design_Note found')
    else:
        body = open(note, errors='ignore').read()
        m = re.search(r'^##\s+Characters\b(.*?)(?=^##\s|\Z)', body, re.M | re.S)
        if not m:
            fails.append(f"{os.path.basename(note)}: no '## Characters' section")
        else:
            sec = m.group(1)
            blocks = re.split(r'^(?:###\s+|-\s+\*\*)', sec, flags=re.M)[1:]
            for b in blocks:
                nm = re.split(r'\*\*|\n|\(|:', b, 1)[0].strip()
                ents[nm] = b
            tons = set(); ticks = 0
            for nm, b in ents.items():
                miss = [f for f in FIELDS if not re.search(r'\b' + f + r'\b\s*[:*]', b, re.I)]
                if miss: fails.append(f'Character {nm}: missing character-bible fields {miss} '
                                       '(want, fear/flaw, relationship, speech fingerprint and change make a person, not a name)')
                tk = re.search(r'\b(?:Quirk|Tick)\b\s*[:*]+\s*([^\n]*)', b)
                if tk and tk.group(1).strip().strip('*').strip().lower() not in ('', '-', 'none', '—'): ticks += 1
                t = re.search(r'\bTone?\b\s*[:*]+\s*([^\n,;.]+)', b)
                if t: tons.add(t.group(1).strip().lower())
            for sp in speakers:
                first = sp.split()[0].lower()
                if not any(first in e.lower() for e in ents):
                    fails.append(f'speaking character {sp!r} has no Characters entry')
            if len(ents) >= 3 and ticks >= len(ents):
                warns.append(f'every character ({ticks}) has a Quirk; tics are optional, let some stand out by personality (character_profile)')
            if len(ents) >= 3 and len(tons) <= 1:
                fails.append(f'cast shares a single Ton {tons} (mix serious/funny/cynical...)')
        stake = [m for m in re.finditer(r'^\s*CHAPTER_STAKE\s*:\s*([^:\n]+)::\s*([^:\n]+)::\s*(.+)$', body, re.M)
                 if len(m.group(2).split()) >= 4 and len(m.group(3).split()) >= 4]
        if not stake:
            fails.append("no 'CHAPTER_STAKE: <character> :: <what they personally stand to lose or gain> :: <beat where "
                         "that stake changes>' line: each chapter states a personal stake beyond the military objective, "
                         'shown changing in a decision, loss or disagreement, not only objective exposition')
        elif ents and not any(any(part.lower() in e.lower() for part in m.group(1).split() if len(part) > 2)
                              for m in stake for e in ents):
            fails.append(f"CHAPTER_STAKE names {stake[0].group(1).strip()!r}, who has no Characters entry: the stake must belong to a named character")
        total = sum(len(lines[s]) for s in speakers)
        cast_ok = any(len(m.group(1).split()) >= 6
                      for m in re.finditer(r'^\s*SPEAKER_CAST_OK\s*:\s*(.+)$', body, re.M))
        if len(ents) >= 3 and total >= 8 and len(speakers) <= 2 and not cast_ok:
            fails.append(f'the same {len(speakers)} voice(s) ({", ".join(speakers)}) carry all {total} dialogue lines of a '
                         f'{len(ents)}-character cast: vary who speaks - give secondary characters the lines where they have '
                         'something at stake, and let main characters sometimes be silent, wrong or in conflict '
                         '(SPEAKER_CAST_OK: <reason> only for a deliberately two-voice chapter)')
    for sp in speakers:
        L = lines[sp]
        if len(L) >= 3:
            nf = [l for l in L if l and not OBJ.search(l)]
            if len(nf) < 3: warns.append(f'{sp}: only {len(nf)}/{len(L)} non-functional lines')
    return fails, warns, speakers

# CLI (kept at module level, as before, so predelivery check 32 can run this file as a script)
fails, warns, speakers = run(sys.argv[1]) if __name__ == '__main__' else ([], [], [])
for f in fails: print('FAIL', f)
for w in warns: print('WARN', w)
print('RESULT', 'FAIL' if fails else ('WARN' if warns else 'PASS'), f'check_characters ({len(speakers)} speakers)') if __name__ == '__main__' else None
sys.exit(1 if fails else 0) if __name__ == '__main__' else None
