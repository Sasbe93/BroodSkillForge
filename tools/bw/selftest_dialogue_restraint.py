#!/usr/bin/env python3
"""Known-bad / known-good fixtures for check 83 (dialogue restraint)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_dialogue_restraint import scan_texts

bad = scan_texts(['Orun: Hold both bastions for 24 minutes.',
                  'Kaelis: Three zealots and 2 dragoons approach.'])
# 'Three' spelled out is judgement; the digit count must FAIL
assert any(l.startswith('FAIL') for l in bad), bad
good = scan_texts(['Orun: Hold until the lane opens.',
                   'Hold out for 24 minutes until the fleet warp lane opens.',
                   'Kaelis: They come again. Stand ready.'])
assert all(l.startswith('OK') for l in good), good
exempt = scan_texts(['Velune: 24 minutes. I counted every one.'], exempt=True)
assert all(l.startswith('OK') for l in exempt), exempt
print('RESULT OK')
