#!/usr/bin/env python3
"""enemy_answers: enemy air or cloaked/burrowed units need a reachable player answer (anti-air, detection).
   python3 tools/bw/check_enemy_answers.py MAP.scx|scenario.chk [...]      (exit 1 on FAIL)

Uses data/bw/tech/bw_weapons.json (air weapon presence) and mission_model.obtainable() for human tech reachability.
Static limits: checks type-level reachability across the mission (preplaced, trigger-created, rescuable, and
producible units/buildings), not the exact minute the player first meets each enemy group.

Rules:
  no_anti_air   FAIL: hostile computer air units exist (excluding fx_burst effects and Map Revealers) but the human
                player has no reachable unit, building, or hero with an anti-air attack or spell.
  no_detection  FAIL: hostile computer permanently cloaked units (Dark Templar, Lurker, Observer, hero DT), pre-cloaked
                or burrowed placed/UPRP units exist, but the human player has no reachable detector.

Exemption (design note): 'ENEMY_ANSWER_OK: <anti-air|detection> :: <reason>' (4+ words) downgrades FAIL to WARN.
"""
import json
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [HERE, os.path.join(ROOT, 'tools', 'lib', 'bw')]

import mission_model as MM

WEAPONS_PATH = os.path.join(ROOT, 'data', 'bw', 'tech', 'bw_weapons.json')
OK_WORD = re.compile(r"[A-Za-z][\w'-]+")

AIR_UNITS = {
    8, 9, 11, 12, 58, 21, 22, 27, 28,           # Terran + heroes (Wraith, Vessel, Dropship, BC, Valkyrie, Tom Kazansky, Magellan, Norad, Hyperion)
    42, 43, 44, 45, 47, 56, 57, 62, 55, 52,     # Zerg + heroes (Overlord, Muta, Guardian, Queen, Scourge, Kukulza Muta/Guard, Devourer, Yggdrasill, Matriarch)
    60, 69, 70, 71, 72, 73, 80, 81, 82, 84, 86, # Protoss + heroes (Corsair, Scout, Carrier, Arbiter, Observer, Mojo, Gantrithor, Danimoth, Raszagal)
}
# Units with permanent/innate cloak or burrow capability on the field
INNATE_CLOAK = {61, 74, 75, 84, 103}  # Dark Templar, Hero DT, Zeratul, Observer, Lurker
# Detectors (standard + hero variants)
DETECTORS = {
    9, 22, 107, 124,       # Science Vessel, Magellan, Comsat Station, Missile Turret
    42, 55, 144,           # Overlord, Yggdrasill, Spore Colony
    84, 162,               # Observer, Photon Cannon
}
# Spell-based anti-air units even without an air weapon entry
SPELL_ANTI_AIR = {9, 67, 79, 78, 88}  # Science Vessel (Irradiate), High Templar (Storm), Tassadar, Aldaris, Artanis
SKIP_UNITS = {101, 214, 215, 216, 217, 218, 219, 220, 221}
FX_MARKER = 0xF05F


def load_air_attackers():
    aa = set(SPELL_ANTI_AIR)
    try:
        data = json.load(open(WEAPONS_PATH, encoding='utf8'))
        for uid_s, rec in data.get('units', {}).items():
            if rec.get('air') is not None:
                aa.add(int(uid_s))
    except Exception:
        # Fallback core set if weapons table missing
        aa.update({0, 1, 3, 4, 8, 12, 34, 38, 43, 47, 60, 62, 66, 68, 70, 71, 72, 124, 144, 162})
    return aa


def read_chk_sections(path):
    if path.lower().endswith('.chk'):
        d = open(path, 'rb').read()
    else:
        import sclib
        m = sclib.mpqapi.MPQ.open(path)
        d = bytes(m.extract_file('staredit\\scenario.chk'))
    s = {}
    i = 0
    while i + 8 <= len(d):
        k = d[i:i + 4].decode('latin1', errors='replace')
        n = struct.unpack_from('<I', d, i + 4)[0]
        body = d[i + 8:i + 8 + n]
        s[k] = s[k] + body if k in s and k in ('UNIT', 'TRIG') else s.setdefault(k, body)
        i += 8 + n
    return s


def parse_uprp_flags(S):
    raw = S.get('UPRP', b'')
    flags = {}
    for i in range(len(raw) // 20):
        o = i * 20
        sprpvalid = struct.unpack_from('<H', raw, o)[0]
        sprpflag = struct.unpack_from('<H', raw, o + 14)[0]
        flags[i + 1] = (sprpvalid, sprpflag)
    return flags


def load_exemptions(text):
    out = {}
    for m in re.finditer(r'ENEMY_ANSWER_OK:\s*(anti-air|detection)\s*::\s*([^\n]+)', text or '', re.I):
        if len(OK_WORD.findall(m.group(2))) >= 4 and '<' not in m.group(2):
            out[m.group(1).lower()] = m.group(2).strip()
    return out


def player_roles(S):
    ownr = S.get('OWNR', b'')
    humans = {p for p in range(min(8, len(ownr))) if ownr[p] == 6}
    enemies = {p for p in range(min(8, len(ownr))) if ownr[p] == 5}
    rescuable = {p for p in range(min(8, len(ownr))) if ownr[p] == 3}
    if not humans:
        humans = {0}
    return humans, enemies, rescuable


def run(path, notes=None):
    try:
        S = read_chk_sections(path)
    except Exception as e:
        return [f'FAIL enemy_answers: cannot read {path}: {e}']
    if notes is None:
        notes = '' if path.lower().endswith('.chk') else MM.notes_text(path)
    exempt = load_exemptions(notes)
    aa_ids = load_air_attackers()
    humans, enemies, rescuable = player_roles(S)
    uprp = parse_uprp_flags(S)

    enemy_air, enemy_cloak = set(), set()
    player_units = set()
    player_placed = set()

    # Preplaced units
    U = S.get('UNIT', b'')
    for k in range(len(U) // 36):
        o = k * 36
        uid = struct.unpack_from('<H', U, o + 8)[0]
        owner = U[o + 16]
        state = struct.unpack_from('<H', U, o + 26)[0]
        if uid in SKIP_UNITS or uid >= 203:
            continue
        if owner in humans:
            player_units.add(uid)
            player_placed.add(uid)
        elif owner in rescuable:
            player_units.add(uid)
        elif owner in enemies:
            if uid in AIR_UNITS:
                enemy_air.add(uid)
            if uid in INNATE_CLOAK or (state & 0x01) or (state & 0x02):
                enemy_cloak.add(uid)

    # Trigger-created units (skip fx_burst marker 0xF05F)
    T = S.get('TRIG', b'')
    for k in range(len(T) // 2400):
        tr = T[k * 2400:(k + 1) * 2400]
        for j in range(64):
            a = tr[320 + j * 32:320 + (j + 1) * 32]
            act = a[26]
            if act == 0:
                continue
            if act in (44, 11):
                time_val = struct.unpack_from('<I', a, 12)[0]
                if time_val == FX_MARKER:
                    continue
                pl = struct.unpack_from('<I', a, 16)[0]
                uid = struct.unpack_from('<H', a, 24)[0]
                if uid in SKIP_UNITS or uid >= 203:
                    continue
                if pl in humans or pl in rescuable:
                    player_units.add(uid)
                elif pl in enemies:
                    if uid in AIR_UNITS:
                        enemy_air.add(uid)
                    cloaked_or_burrowed = False
                    if act == 11:
                        pidx = struct.unpack_from('<I', a, 20)[0]
                        sv, sf = uprp.get(pidx, (0, 0))
                        if (sv & 0x01 and sf & 0x01) or (sv & 0x02 and sf & 0x02):
                            cloaked_or_burrowed = True
                    if uid in INNATE_CLOAK or cloaked_or_burrowed:
                        enemy_cloak.add(uid)

    # Reachable production via PUNI / techtree if base exists
    for h in humans:
        try:
            obt = MM.obtainable(S, h, player_placed)
            if obt:
                player_units.update(obt)
        except Exception:
            pass

    fails, warns = [], []
    if enemy_air and not (player_units & aa_ids):
        names = ', '.join(sorted(MM.uname(u) for u in enemy_air))
        msg = f'no_anti_air: hostile air unit(s) [{names}] present but player has no reachable anti-air'
        if 'anti-air' in exempt:
            warns.append(f'{msg} [ENEMY_ANSWER_OK: {exempt["anti-air"]}]')
        else:
            fails.append(msg)

    if enemy_cloak and not (player_units & DETECTORS):
        names = ', '.join(sorted(MM.uname(u) for u in enemy_cloak))
        msg = f'no_detection: hostile cloaked/burrowed unit(s) [{names}] present but player has no reachable detector'
        if 'detection' in exempt:
            warns.append(f'{msg} [ENEMY_ANSWER_OK: {exempt["detection"]}]')
        else:
            fails.append(msg)

    out = [f'FAIL {f}' for f in fails] + [f'WARN {w}' for w in warns]
    if not fails:
        out.append(f'OK   enemy_answers: air={len(enemy_air)} cloaked={len(enemy_cloak)} '
                   f'player_pool={len(player_units)} (0 FAIL, {len(warns)} WARN)')
    return out


if __name__ == '__main__':
    rc = 0
    for p in sys.argv[1:]:
        print('###', p)
        for line in run(p):
            print(line)
            if line.startswith('FAIL'):
                rc = 1
    sys.exit(rc)
