#!/usr/bin/env python3
"""Known-bad / known-good fixtures for check 83 (dialogue restraint).

Every case is asserted on its own. The map cases write a real .scx (MPQ with a scenario.chk whose STR
section holds colour-coded strings, as the editor stores them) and call run() on the file.
"""
import os, sys, struct, tempfile, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_dialogue_restraint import scan_texts, run

FAILS = []
COUNT = 0


def case(name, ok):
    global COUNT
    COUNT += 1
    print(('ok   ' if ok else 'FAIL ') + name)
    if not ok:
        FAILS.append(name)


def bad(texts, exempt=False):
    return any(l.startswith('FAIL') for l in scan_texts(texts, exempt))


def good(texts, exempt=False):
    return all(l.startswith('OK') for l in scan_texts(texts, exempt))


case('digit minutes in a speaker line fail', bad(['Orun: Hold both bastions for 24 minutes.']))
case('digit unit count in a speaker line fails', bad(['Kaelis: 2 dragoons approach.']))
case('colour-coded speaker line fails', bad(['\x03Exarch Vael:\x01 Hold the gate for 24 minutes.']))
case('colour code before the colon fails', bad(['\x04Captain Ilse Varn\x01: Hold for 12 minutes.']))
case('spelled-out minutes fail', bad(['\x03Orun:\x01 Hold the line for twelve minutes.']))
case('spelled-out unit count fails', bad(['Kaelis: Twelve zealots approach.']))
case('compound spelled-out count fails', bad(['Kaelis: Twenty-two marines are gone.']))
case('count without a unit name fails', bad(['\x03Kaelis:\x01 Twenty enemies gather below.']))
case('digit count without a unit name fails', bad(['Kaelis: 30 hostiles are coming.']))
case('hyphenated speaker fails', bad(['Jin-Ho: Hold for 5 minutes.']))
case('speaker line without numbers passes', good(['Orun: Hold until the lane opens.', 'Kaelis: They come again. Stand ready.']))
case('objective text without a speaker passes', good(['Hold out for 24 minutes until the fleet warp lane opens.']))
case('colour-coded Objective line passes', good(['\x04Objective:\x01 Hold for 24 minutes.', 'Objectives: Destroy 3 hatcheries.']))
case('declared exemption passes', good(['Velune: 24 minutes. I counted every one.'], exempt=True))


def str_section(strings):
    n = len(strings)
    head = 2 + 2 * n
    offs, body = [], b''
    for s in strings:
        offs.append(head + len(body))
        body += s.encode('latin1') + b'\0'
    return struct.pack('<H', n) + b''.join(struct.pack('<H', o) for o in offs) + body


def write_map(path, strings):
    from eudplib.bindings._rust import mpqapi
    st = str_section(strings)
    chk = b'STR ' + struct.pack('<i', len(st)) + st
    src = path + '.chk'
    open(src, 'wb').write(chk)
    m = mpqapi.MPQ.create(path, 16)
    m.add_file('staredit\\scenario.chk', src)


TMP = tempfile.mkdtemp(prefix='dialogue_restraint_')
try:
    camp = os.path.join(TMP, 'campaign')
    os.makedirs(camp)
    badmap = os.path.join(camp, 'M2_Hold.scx')
    write_map(badmap, ['\x04Objectives:\x01\n- Hold for 24 minutes.',
                       '\x03Exarch Vael:\x01 Hold the shrine for 24 minutes.',
                       '\x03Jin-Ho:\x01 Twenty enemies are coming.'])
    res = run(badmap)
    case('run() on a real colour-coded map reports FAIL', sum(l.startswith('FAIL') for l in res) == 2)
    case('run() on a real map does not flag the Objective line', not any('Objectives' in l for l in res))

    goodmap = os.path.join(camp, 'M3_Calm.scx')
    write_map(goodmap, ['\x04Objectives:\x01\n- Hold for 24 minutes.',
                        '\x03Exarch Vael:\x01 Hold the shrine until the warp lane opens.'])
    case('run() on a real colour-coded good map reports OK', all(l.startswith('OK') for l in run(goodmap)))

    # a sibling chapter's note must not exempt this map
    open(os.path.join(camp, 'Design_Note_M3_Calm.md'), 'w').write('DIALOGUE_EXACT_OK: the counter character\n')
    case("a sibling map's exemption does not apply", any(l.startswith('FAIL') for l in run(badmap)))
    open(os.path.join(camp, 'Design_Note_M2_Hold.md'), 'w').write('DIALOGUE_EXACT_OK: the speaker is a counter by trait\n')
    case("the map's own exemption applies", all(l.startswith('OK') for l in run(badmap)))
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print('RESULT ' + ('FAIL: ' + '; '.join(FAILS) if FAILS else 'OK') + ' (%d cases)' % COUNT)
sys.exit(1 if FAILS else 0)
