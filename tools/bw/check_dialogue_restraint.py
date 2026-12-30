#!/usr/bin/env python3
"""Check 83: dialogue restraint (playtest feedback, BroodSkillForge issues 17-21).

Character speech is not a HUD: exact hold durations ("hold for 24 minutes"),
exact unit counts and narration of every small attack belong in objectives,
timers and UI, not in figure speech. Less is more, and each race speaks in
its own voice (a Protoss does not announce timer minutes).

FAIL: a speaker line ("Name: text") containing an exact minute/second
duration or an exact count of named combat units, unless the Design_Note
declares DIALOGUE_EXACT_OK: <reason> (e.g. a character whose trait is
counting). Objective/timer lines without a speaker are not flagged.
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

DURATION = re.compile(r'\b\d+\s*(minutes?|mins?|seconds?|secs?)\b', re.I)
UNITS = (r'(zealots?|dragoons?|high templar|dark templar|archons?|carriers?|scouts?|corsairs?|'
         r'marines?|firebats?|medics?|ghosts?|vultures?|tanks?|goliaths?|wraiths?|battlecruisers?|'
         r'zerglings?|hydralisks?|lurkers?|mutalisks?|ultralisks?|defilers?|queens?|guardians?|devourers?)')
COUNT = re.compile(r'\b\d+\s+' + UNITS + r'\b', re.I)
SPEAKER = re.compile(r'^[A-Z][A-Za-z\'\- ]{1,30}:\s+\S')

def scan_texts(texts, exempt=False):
    out = []
    if exempt:
        return ['OK   dialogue restraint (DIALOGUE_EXACT_OK declared)']
    for t in texts:
        s = ' '.join(str(t).split())
        if not SPEAKER.match(s):
            continue
        if DURATION.search(s) or COUNT.search(s):
            out.append('FAIL dialogue_exact: speaker line states exact timer/count '
                       '(objectives/timer/UI carry numbers, figures do not): %r' % s[:140])
    return out or ['OK   dialogue restraint (no exact timer/count in speaker lines)']

def run(path):
    import glob
    note = ''
    for p in glob.glob(os.path.join(os.path.dirname(os.path.abspath(path)), 'Design_Note*.md')):
        note += open(p, encoding='utf-8', errors='replace').read()
    exempt = 'DIALOGUE_EXACT_OK:' in note
    try:
        import check_story_delivery as csd
        texts = list(csd._strings(csd._sections(path)).values())
    except Exception as e:
        return ['FAIL dialogue restraint check crashed: %r' % (e,)]
    return scan_texts(texts, exempt)

if __name__ == '__main__':
    rc = 0
    for p in sys.argv[1:]:
        for line in run(p):
            print(line)
            rc |= line.startswith('FAIL')
    sys.exit(rc)
