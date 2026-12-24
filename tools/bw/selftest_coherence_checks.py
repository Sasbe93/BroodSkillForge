#!/usr/bin/env python3
"""Selftest for BroodSkillForge design-coherence checks (colocated, enemy_answers, gates_and_pauses).
   python3 tools/bw/selftest_coherence_checks.py"""
import os
import struct
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import check_colocated as CC
import check_main_base_resources as CMBR
import check_enemy_answers as EA
import check_gates_and_pauses as GP

FAILS = []


def chk_sec(tag, data):
    return tag.encode('latin1') + struct.pack('<I', len(data)) + data


def build_str(strings):
    # 1-based string table
    n = len(strings)
    offs = []
    blob = bytearray()
    cur = 2 + 2 * n
    for s in strings:
        offs.append(cur)
        b = s.encode('utf8') + b'\x00'
        blob += b
        cur += len(b)
    return struct.pack('<H', n) + b''.join(struct.pack('<H', o) for o in offs) + bytes(blob)


def unit_rec(x_tile, y_tile, uid, owner, state=0):
    b = bytearray(36)
    struct.pack_into('<HHH', b, 4, x_tile * 32, y_tile * 32, uid)
    b[16] = owner
    struct.pack_into('<H', b, 26, state)
    return bytes(b)


def act_rec(act, loc=0, s=0, wav=0, time=0, player=0, num=0, unit=0, mod=0, flags=0):
    return struct.pack('<IIIIIIHBBB', loc, s, wav, time, player, num, unit, act, mod, flags) + b'\x00\x00\x00'


def trig_rec(acts):
    b = bytearray(2400)
    for i, a in enumerate(acts[:64]):
        b[320 + i * 32:320 + (i + 1) * 32] = a
    return bytes(b)


def write_chk(tmp, name, units=(), trigs=(), strings=(), ownr=None, uprp=b''):
    if ownr is None:
        ownr = bytes([6, 5, 0, 0, 0, 0, 0, 0, 0, 0, 0, 4])
    data = b''.join([
        chk_sec('DIM ', struct.pack('<HH', 64, 64)),
        chk_sec('OWNR', ownr),
        chk_sec('STR ', build_str(strings)),
        chk_sec('UNIT', b''.join(units)),
        chk_sec('TRIG', b''.join(trigs)),
    ] + ([chk_sec('UPRP', uprp)] if uprp else []))
    p = os.path.join(tmp, name)
    open(p, 'wb').write(data)
    return p


def expect(name, out, want_fail):
    has_fail = any(l.startswith('FAIL') for l in out)
    ok = has_fail == want_fail
    print(('  ok   ' if ok else '  FAIL ') + name + (f'  [{out[0][:90]}]' if out else ''))
    if not ok:
        FAILS.append(name)


def main():
    with tempfile.TemporaryDirectory(prefix='vbf_coh_') as tmp:
        # 1. check_colocated
        p_bad_res = write_chk(tmp, 'col_bad_res.chk', units=[
            unit_rec(10, 10, 176, 11),
            unit_rec(11, 10, 176, 11),
        ])
        expect('colocated: two minerals 1 tile apart -> FAIL', CC.run(p_bad_res), True)
        expect('colocated: COLOCATED_OK downgrades FAIL to WARN', CC.run(p_bad_res, 'COLOCATED_OK: 10,10 :: stacked mineral cluster intentionally placed'), False)

        p_gas_ok = write_chk(tmp, 'col_gas_ok.chk', units=[
            unit_rec(20, 20, 188, 11),  # geyser
            unit_rec(20, 20, 110, 0),   # refinery on geyser
            unit_rec(30, 30, 176, 11),  # distant mineral
        ])
        expect('colocated: refinery on geyser -> OK', CC.run(p_gas_ok), False)

        p_arc_ok = write_chk(tmp, 'col_arc_ok.chk', units=[
            unit_rec(10, 10, 176, 11),
            unit_rec(11, 11, 177, 11),  # staggered diagonal arc (32,32 px): valid BW mineral line
            unit_rec(10, 12, 178, 11),
        ])
        expect('colocated: staggered mineral arc -> OK', CC.run(p_arc_ok), False)

        p_bad_bld = write_chk(tmp, 'col_bad_bld.chk', units=[
            unit_rec(15, 15, 106, 0),
            unit_rec(15, 15, 111, 0),
        ])
        expect('colocated: stacked CC + Barracks -> FAIL', CC.run(p_bad_bld), True)

        # 2. check_enemy_answers
        p_no_aa = write_chk(tmp, 'ea_no_aa.chk', units=[
            unit_rec(10, 10, 2, 0),    # Vulture (ground only)
            unit_rec(30, 30, 43, 1),   # Enemy Mutalisk
        ])
        expect('enemy_answers: enemy air vs Vulture only -> FAIL', EA.run(p_no_aa), True)
        expect('enemy_answers: ENEMY_ANSWER_OK anti-air -> OK', EA.run(p_no_aa, 'ENEMY_ANSWER_OK: anti-air :: scripted air chase ends before combat'), False)

        p_aa_ok = write_chk(tmp, 'ea_aa_ok.chk', units=[
            unit_rec(10, 10, 0, 0),    # Marine (hits air)
            unit_rec(30, 30, 43, 1),   # Enemy Mutalisk
        ])
        expect('enemy_answers: enemy air vs Marine -> OK', EA.run(p_aa_ok), False)

        p_no_det = write_chk(tmp, 'ea_no_det.chk', units=[
            unit_rec(10, 10, 0, 0),    # Marine (no detection)
            unit_rec(30, 30, 61, 1),   # Enemy Dark Templar
        ])
        expect('enemy_answers: enemy Dark Templar vs Marine only -> FAIL', EA.run(p_no_det), True)

        p_det_ok = write_chk(tmp, 'ea_det_ok.chk', units=[
            unit_rec(10, 10, 0, 0),    # Marine
            unit_rec(12, 10, 124, 0),  # Missile Turret (detector)
            unit_rec(30, 30, 61, 1),   # Enemy Dark Templar
        ])
        expect('enemy_answers: enemy Dark Templar vs Turret -> OK', EA.run(p_det_ok), False)

        # 3. check_gates_and_pauses
        p_inv_bad = write_chk(tmp, 'gp_inv_bad.chk', units=[
            unit_rec(25, 25, 130, 1, state=0x10),  # Invincible enemy Infested CC
        ])
        expect('gates_and_pauses: unexplained invincible building -> FAIL', GP.run(p_inv_bad), True)
        expect('gates_and_pauses: GATE_SIGNAL_OK clears FAIL', GP.run(p_inv_bad, 'GATE_SIGNAL_OK: 25,25 :: cutscene prop protected until phase two'), False)

        p_inv_ok = write_chk(tmp, 'gp_inv_ok.chk',
            units=[unit_rec(25, 25, 130, 1, state=0x10)],
            strings=['The enemy station is shielded and cannot be harmed until the relay falls.'],
            trigs=[trig_rec([act_rec(9, s=1)])],
        )
        expect('gates_and_pauses: explained invincible building -> OK', GP.run(p_inv_ok), False)

        p_pause_bad = write_chk(tmp, 'gp_pause_bad.chk',
            strings=['Main objective complete.'],
            trigs=[trig_rec([act_rec(12, s=1), act_rec(4, time=35000)])],
        )
        expect('gates_and_pauses: completed objective + 35 s silent Wait -> FAIL', GP.run(p_pause_bad), True)

        p_pause_ok = write_chk(tmp, 'gp_pause_ok.chk',
            strings=['Main objective complete.', 'Evac shuttle arriving now.'],
            trigs=[trig_rec([act_rec(12, s=1), act_rec(9, s=2), act_rec(4, time=35000)])],
        )
        expect('gates_and_pauses: completed objective + message + Wait -> OK', GP.run(p_pause_ok), False)

        # 4. check_main_base_resources (WARN only, never FAIL)
        def expect_warn(label, lines, want_warn):
            has_fail = any(l.startswith('FAIL') for l in lines)
            has_warn = any(l.startswith('WARN') for l in lines)
            ok = (not has_fail) and (has_warn == want_warn)
            print(('  ok   ' if ok else '  FAIL ') + label + ('' if ok else f' -> {lines}'))
            if not ok:
                FAILS.append(label)

        p_mbr_bad = write_chk(tmp, 'mbr_bad.chk', units=[
            unit_rec(20, 20, 214, 0),   # P1 Start Location
            unit_rec(24, 20, 188, 11),  # Geyser 1 (4 tiles)
            unit_rec(20, 25, 188, 11),  # Geyser 2 (5 tiles)
        ])
        expect_warn('main_base_resources: 2 geysers in main base -> WARN (no FAIL)', CMBR.run(p_mbr_bad), True)
        expect_warn(
            'main_base_resources: 2 geysers with MAIN_BASE_RESOURCES -> OK',
            CMBR.run(p_mbr_bad, 'MAIN_BASE_RESOURCES: twin geysers support an air-heavy tech mission'),
            False,
        )

        p_mbr_ok = write_chk(tmp, 'mbr_ok.chk', units=[
            unit_rec(20, 20, 214, 0),   # P1 Start Location
            unit_rec(24, 20, 188, 11),  # Geyser 1
            unit_rec(24, 20, 110, 0),   # Refinery on Geyser 1 (same site)
            unit_rec(50, 20, 188, 11),  # Distant expansion geyser (30 tiles)
        ])
        expect_warn('main_base_resources: 1 geyser (+ refinery on it + distant expansion) -> OK', CMBR.run(p_mbr_ok), False)

    print('RESULT selftest_coherence_checks:', 'OK (0 FAIL)' if not FAILS else f'FAIL ({len(FAILS)}): {FAILS}')
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
