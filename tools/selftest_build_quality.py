#!/usr/bin/env python3
"""Good and bad fixtures for final-build evidence, variants, runtime tests, computer AI plans and attack sounds.
   python3 tools/selftest_build_quality.py      (exit 1 if a fixture misbehaves)"""
import contextlib
import io
import math
import os
import shutil
import struct
import sys
import tempfile
import unittest
import wave
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'bw'),
                os.path.join(ROOT, 'tools', 'lib'), os.path.join(ROOT, 'tools', 'lib', 'bw')]
import check_build_quality as Q
import runtime_test as T
import deliver
from sclib import Map
from eudplib.bindings._rust import mpqapi


def wav_bytes(amplitude):
    b = io.BytesIO()
    with wave.open(b, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(22050)
        w.writeframes(b''.join(struct.pack('<h', int(amplitude * math.sin(i * 0.2))) for i in range(2205)))
    return b.getvalue()


def archive(path, m):
    encoded = [x.encode('utf8') + b'\0' for x in m.strings[1:]]
    off = 2 + 2 * len(encoded)
    offsets = []
    for e in encoded:
        offsets.append(off)
        off += len(e)
    strings = struct.pack('<H', len(encoded)) + struct.pack(f'<{len(encoded)}H', *offsets) + b''.join(encoded)
    unix = bytearray(4168)
    unix[:228] = b'\1' * 228
    if m.unitnames:
        unix[0] = 0
    parts = [('OWNR', bytes(m.ownr)), ('FORC', bytes(20)), ('STR ', strings), ('MRGN', b''.join(m.mrgn)),
             ('TRIG', b''.join(m.trigs)), ('UNIT', b''.join(m.units)), ('UNIx', bytes(unix))]
    data = b''.join(k.encode() + struct.pack('<I', len(v)) + v for k, v in parts)
    if os.path.exists(path):
        os.remove(path)
    a = mpqapi.MPQ.create(path, 3, 64)
    tmp = path + '.tmp'
    with open(tmp, 'wb') as f:
        f.write(data)
    a.add_file(r'staredit\scenario.chk', tmp)
    os.remove(tmp)
    a.compact()
    del a


def newmap():
    m = Map(64, 64, 0, 0)
    m.ownr[0] = 6
    m.ownr[1] = 5
    m.loc('Gather', 2, 2, 8, 8)
    m.loc('Target', 40, 40, 48, 48)
    return m


class BuildQuality(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name
        self.main = os.path.join(self.d, 'Mission.scx')
        self.test = os.path.join(self.d, 'Verification.scx')
        self.m = newmap()
        self.m.rename(0, 'Rifleman', 50, 0)
        g, target = self.m.L('Gather'), self.m.L('Target')
        self.m.T([1], [self.m.ALWAYS()], [self.m.order(1, 0, g, target), self.m.act(3, flags=4)])
        self.m.T([1], [self.m.cond(2, player=0, qty=2, unit=0, cmp=1)], [self.m.order(1, 0, g, target)])
        self.m.T([0], [self.m.ALWAYS()], [self.m.act(30, flags=4), self.m.act(31, flags=4)])
        T.mark_variant(self.m, 'approved')
        T.mark_variant(self.m, 'alternative')
        self.t = newmap()
        T.add_test(self.t, 'marine-placement', 'The marine squad belongs to player two',
                   [self.t.cond(2, player=1, qty=1, unit=0, cmp=0)], deadline=30)
        self.lines = [
            'BUILD_QUALITY: required',
            'INCLUDED_VARIANT: approved',
            'INCLUDED_VARIANT: alternative',
            'ALTERNATIVE: alternative :: approved',
            'KNOWN_FAULT: broken :: The squad never leaves its starting area',
            'CURRENT_DECISION: marine-placement :: Player two starts with the marine squad',
            'SUPERSEDED_DECISION: old-placement :: Player one previously owned the marine squad',
            'RUNTIME_TEST: Verification.scx',
            'AI_PLAN: repeated :: Send new attack waves until the mission ends',
            'AI_PLAN: finish :: Attack the remaining base when the enemy weakens',
            'AI_PLAN: gather :: Launch assembled groups from the gathering location',
            'AI_PLAN: gas :: Establish mineral mining before taking the first gas',
            'AI_GATHER: Gather',
            'AI_FINISH: P1 :: Target',
            'ATTACK_SOUND: 0 :: stock',
        ]

    def tearDown(self):
        self.tmp.cleanup()

    def drop(self, prefix):
        self.lines = [l for l in self.lines if not l.startswith(prefix)]

    def save(self, bind=True):
        archive(self.main, self.m)
        if bind:
            T.bind_source(self.t, self.main)
        archive(self.test, self.t)
        self.note = '\n'.join(self.lines + [f'BUILD_EVIDENCE: Mission.scx :: {Q.digest(self.main)}']) + '\n'
        with open(os.path.join(self.d, 'Design_Note_Mission.md'), 'w', encoding='utf8') as f:
            f.write(self.note)

    def check(self, bind=True):
        self.save(bind)
        return Q.check(self.main, self.note)[0]

    def fails(self, fragment, bind=True):
        F = self.check(bind)
        self.assertTrue(any(fragment in f for f in F), f'expected {fragment!r}, got {F}')

    def test_good_map_and_packaging(self):
        self.assertEqual(self.check(), [])
        F, info = Q.check(self.main, self.note)
        rep = {'build_quality': {'files': [os.path.relpath(p, self.d) for p in info['files']]}}
        z, _ = deliver.package(self.main, rep, os.path.join(self.d, 'delivery'))
        with zipfile.ZipFile(z) as zf:
            self.assertIn('Mission/Verification.scx', [n.replace('\\', '/') for n in zf.namelist()])

    def test_helper_generates_exclusive_tests(self):
        m = newmap()
        a = T.add_test(m, 'first', 'First decision', [m.cond(2, player=0, qty=1, unit=0)], 20)
        b = T.add_test(m, 'second', 'Second decision', [m.cond(2, player=0, qty=1, unit=0)], 30, start=5)
        self.assertNotEqual(a, b)
        with self.assertRaises(ValueError):
            T.add_test(m, 'bad', 'Always passes', [m.ALWAYS()], 20)
        with self.assertRaises(ValueError):
            T.add_test(m, 'bad', 'Invalid deadline', [m.ET(1)], 0)

    def test_changed_final_file(self):
        self.save()
        T.mark_variant(self.m, 'another')
        archive(self.main, self.m)
        F = Q.check(self.main, self.note)[0]
        self.assertTrue(any('BUILD_EVIDENCE does not match' in f for f in F), F)
        self.drop('BUILD_QUALITY')
        F = Q.check(self.main, '', required=True)[0]
        self.assertTrue(any('BUILD_EVIDENCE is missing' in f for f in F), F)

    def test_warnings(self):
        ws = Q.extract_warnings('OK fine\nWARN narrow passage at the north entrance\n   - detail one\nINFO done\nWARNING second warning')
        self.assertEqual(len(ws), 2)
        self.assertIn('detail one', ws[0])
        note = 'BUILD_QUALITY: required\n'
        self.assertEqual(len(Q.warning_problems(note, ws)), 2)
        for w in ws:
            note += f'REVIEWED_WARN: {Q.warning_id(w)} :: Inspected the passage and confirmed units pass\n'
        self.assertEqual(Q.warning_problems(note, ws), [])
        self.assertTrue(Q.warning_problems('BUILD_QUALITY: required\nREVIEWED_WARN: abc :: ok', ws))

    def test_delivery_gate_and_warnings(self):
        self.save()
        original_gate, original_run = deliver._gate, deliver.run
        state = {'out': 'WARN narrow passage at the north entrance\n'}

        def fake_run(cmd, env=None):
            deliver._GATE_OUTPUTS.append(state['out'])
            return 0, state['out']

        def fake_gate(mp, ranked=False, note=None):
            deliver.run(['unused'])
            return {'game': 'bw', 'problems': [], 'checks': {}}

        try:
            deliver._gate, deliver.run = fake_gate, fake_run
            for ranked in (False, True):
                rep = deliver.gate(self.main, ranked, os.path.join(self.d, 'Design_Note_Mission.md'))
                self.assertTrue(any('unreviewed warning' in p for p in rep['problems']), rep)
            wid = deliver.gate(self.main)['checker_warnings'][0]['id']
            with open(os.path.join(self.d, 'Design_Note_Mission.md'), 'a', encoding='utf8') as f:
                f.write(f'REVIEWED_WARN: {wid} :: Inspected the passage and confirmed units pass\n')
            rep = deliver.gate(self.main)
            self.assertEqual(rep['problems'], [])
            self.assertEqual(rep['checks']['build_quality']['status'], 'OK')
        finally:
            deliver._gate, deliver.run = original_gate, original_run

    def test_known_faulty_variant(self):
        self.lines.append('KNOWN_FAULT: alternative :: The alternative squad loses its attack order')
        self.fails('KNOWN_FAULT: variant alternative')

    def test_known_fault_in_test_map(self):
        T.mark_variant(self.t, 'broken')
        self.fails('KNOWN_FAULT: variant broken')

    def test_approved_alternative_must_remain(self):
        self.drop('ALTERNATIVE')
        self.drop('INCLUDED_VARIANT: approved')
        self.m.trigs = [t for t in self.m.trigs if not any(
            t[320 + i * 32 + 26] == 47 and self.m.strings[struct.unpack_from('<I', t, 324 + i * 32)[0]] == 'VARIANT: approved'
            for i in range(64))]
        self.lines.append('ALTERNATIVE: alternative :: approved')
        self.fails('approved version variant approved')

    def test_alternative_files(self):
        approved = os.path.join(self.d, 'Approved.scx')
        self.lines.append('ALTERNATIVE: Mission.scx :: Approved.scx')
        self.fails('approved version file Approved.scx is missing')
        self.drop('ALTERNATIVE: Mission.scx')
        archive(self.main, self.m)
        other = newmap()
        archive(approved, other)
        self.lines.append('ALTERNATIVE: Mission.scx :: Approved.scx')
        self.assertEqual(self.check(), [])
        shutil.copyfile(self.main, approved)
        F = Q.check(self.main, self.note + 'ALTERNATIVE: Mission.scx :: Approved.scx\n')[0]
        self.assertTrue(any('identical files' in f for f in F), F)

    def test_missing_runtime_test(self):
        self.drop('RUNTIME_TEST')
        self.fails('RUNTIME_TEST is missing')

    def test_declined_runtime_test(self):
        self.drop('RUNTIME_TEST')
        self.lines.append('RUNTIME_TEST: declined :: The user declined an in-game test map')
        self.assertEqual(self.check(), [])

    def test_stale_runtime_test(self):
        self.fails('test map was not built for the current final map', bind=False)

    def test_superseded_test(self):
        T.add_test(self.t, 'old-placement', 'Previous placement', [self.t.ET(5)], 30)
        self.fails('superseded decision old-placement')

    def test_uncovered_decision(self):
        self.lines.append('CURRENT_DECISION: sound-check :: The modified marine keeps its fitting attack sound')
        self.fails('current decision sound-check needs both')
        self.lines.append('RUNTIME_MANUAL: sound-check :: Listen to the marine attack because triggers cannot hear sounds')
        self.assertEqual(self.check(), [])

    def test_unconditional_pass(self):
        t = bytearray(self.t.trigs[0])
        t[:320] = self.t.ALWAYS() + bytes(300)
        self.t.trigs[0] = bytes(t)
        self.fails('is unconditional')

    def test_disabled_failure_trigger(self):
        t = bytearray(self.t.trigs[1])
        struct.pack_into('<I', t, 2368, 8)
        self.t.trigs[1] = bytes(t)
        self.fails('needs both a PASS and a FAIL')

    def test_results_not_in_mission(self):
        T.add_test(self.m, 'marine-placement', 'Duplicate test', [self.m.ET(3)], 10)
        self.fails('delivered mission contains runtime test results')

    def test_leaderboard_results(self):
        for i, t in enumerate(self.t.trigs):
            b = bytearray(t)
            if b[320 + 26] == 9:
                b[320 + 26] = 19
                self.t.trigs[i] = bytes(b)
        self.assertEqual(self.check(), [])

    def test_ai_plan_missing(self):
        self.drop('AI_PLAN: gas')
        self.fails('AI_PLAN gas is missing')

    def test_ai_gather_and_finish(self):
        self.m.trigs[0] = self.m._pack([1], [self.m.ALWAYS()], [self.m.order(1, 0, self.m.L('Gather'), self.m.L('Target'))])
        self.m.trigs[1] = self.m._pack([1], [self.m.ET(30)], [self.m.order(1, 0, self.m.L('Gather'), self.m.L('Target'))])
        F = self.check()
        self.assertTrue(any('AI_GATHER Gather' in f for f in F), F)
        self.assertTrue(any('AI_FINISH P1' in f for f in F), F)

    def test_unrestored_mute(self):
        self.m.trigs[2] = self.m._pack([0], [self.m.ALWAYS()], [self.m.act(30, flags=4)])
        self.fails('never followed by Unmute')

    def test_custom_attack_sounds(self):
        self.drop('ATTACK_SOUND')
        self.fails('ATTACK_SOUND is missing')
        self.lines.append('ATTACK_SOUND: 0 :: custom :: attack.wav')
        p = os.path.join(self.d, 'attack.wav')
        self.fails('audio file is missing')
        with open(p, 'wb') as f:
            f.write(wav_bytes(0))
        self.fails('attack sound is silent')
        with open(p, 'wb') as f:
            f.write(wav_bytes(12000))
        self.assertEqual(self.check(), [])

    def test_path_escape(self):
        self.drop('RUNTIME_TEST')
        self.lines.append('RUNTIME_TEST: ../Outside.scx')
        self.fails('outside the map folder')


if __name__ == '__main__':
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(BuildQuality))
    sys.exit(0 if result.wasSuccessful() else 1)
