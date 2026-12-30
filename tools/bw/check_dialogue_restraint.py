#!/usr/bin/env python3
"""Check 83: dialogue restraint (playtest feedback on dialogue density and race voice).

Character speech is not a HUD: exact hold durations ("hold for 24 minutes", "hold for twelve minutes"),
exact unit counts ("2 dragoons", "Twelve zealots") and exact enemy counts ("Twenty enemies") belong in
objectives, timers and UI, not in figure speech. Less is more, and each race speaks in its own voice
(a Protoss does not announce timer minutes).

A speaker line is "Name: text" (hyphenated names allowed). Map strings usually start with a colour code
(e.g. '\x03Exarch Vael:\x01 ...'), so control characters 0x00-0x1F are removed before matching.
Objective, hint and other status lines ("Objective: ...") are not figure speech and are not flagged.

FAIL: a speaker line containing an exact minute/second duration or an exact count, unless the map's OWN
design note declares DIALOGUE_EXACT_OK: <reason> (e.g. a character whose trait is counting).
Whether a line only narrates a trivial event is judgement and is reviewed by hand.
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

CTRL = re.compile(r'[\x00-\x1f]')
ONES = r'(?:one|two|three|four|five|six|seven|eight|nine)'
NUMWORD = (r'(?:' + ONES + r'|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|'
           r'twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand)')
NUMBER = r'(?:\d+|' + NUMWORD + r'(?:[- ]' + ONES + r')?)'
DURATION = re.compile(r'\b' + NUMBER + r'\s+(?:minutes?|mins?|seconds?|secs?|hours?)\b', re.I)
UNITS = (r'(?:zealots?|dragoons?|high templar|dark templar|archons?|carriers?|scouts?|corsairs?|reavers?|'
         r'marines?|firebats?|medics?|ghosts?|vultures?|tanks?|goliaths?|wraiths?|battlecruisers?|valkyries?|'
         r'zerglings?|hydralisks?|lurkers?|mutalisks?|ultralisks?|defilers?|queens?|guardians?|devourers?|scourges?|'
         r'enemies|enemy|hostiles?|attackers?|foes|invaders?|units)')
COUNT = re.compile(r'\b' + NUMBER + r'\s+(?:(?:more|enemy|hostile|other)\s+)?' + UNITS + r'\b', re.I)
SPEAKER = re.compile(r"^([A-Z][\w.'\-]*(?: [\w.'\-]+){0,3}):\s+\S")
STATUS = {'objective', 'objectives', 'optional', 'hint', 'tip', 'note', 'mission', 'bonus', 'reward', 'status',
          'warning', 'time', 'secondary', 'primary', 'new objective', 'objectives updated', 'reminder', 'timer'}


def clean(t):
    return ' '.join(CTRL.sub('', str(t)).split())


def speaker_of(s):
    m = SPEAKER.match(s)
    if not m:
        return None
    name = m.group(1)
    if name.lower() in STATUS:
        return None
    return name


def scan_texts(texts, exempt=False):
    out = []
    if exempt:
        return ['OK   dialogue restraint (DIALOGUE_EXACT_OK declared)']
    for t in texts:
        s = clean(t)
        if not speaker_of(s):
            continue
        if DURATION.search(s) or COUNT.search(s):
            out.append('FAIL dialogue_exact: speaker line states exact timer/count '
                       '(objectives/timer/UI carry numbers, figures do not): %r' % s[:140])
    return out or ['OK   dialogue restraint (no exact timer/count in speaker lines)']


def own_note(path):
    """Only the design note that belongs to this map (never a sibling chapter's note)."""
    lib = os.path.abspath(os.path.join(HERE, '..', 'lib'))
    if lib not in sys.path:
        sys.path.insert(0, lib)
    import design_brief
    txt = ''
    import glob
    d = os.path.dirname(os.path.abspath(path))
    notes = [f for f in glob.glob(os.path.join(d, '*esign*ote*.md')) if 'SECRET' not in os.path.basename(f).upper()]
    for f in design_brief.select_map_notes(path):
        # the shared selector falls back to the only note in a folder; a note named for another map is not this map's own
        if len(notes) == 1 and os.path.basename(f).lower() != 'design_note.md' and f in notes:
            stem = os.path.splitext(os.path.basename(f))[0].lower().replace('design_note', '').strip('_- ')
            base = os.path.splitext(os.path.basename(path))[0].lower()
            if stem and stem not in base and base not in stem and not stem.startswith(base.split('_')[0]):
                continue
        if os.path.exists(f):
            txt += open(f, encoding='utf-8', errors='replace').read() + '\n'
    return txt


def run(path):
    exempt = bool(re.search(r'^\s*(?:[-*]\s*)?DIALOGUE_EXACT_OK:\s*\S', own_note(path), re.M))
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
