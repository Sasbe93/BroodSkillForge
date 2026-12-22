#!/usr/bin/env python3
"""gates_and_pauses: unexplained invulnerable targets and long silent waits after objective completion.
   python3 tools/bw/check_gates_and_pauses.py MAP.scx|scenario.chk [...]      (exit 1 on FAIL)

Static limits: inspects UNIT/UPRP invincibility flags and TRIG Set Invincibility / Set Mission Objectives / Wait /
Set Countdown Timer actions. Cannot verify runtime camera position or whether an unrelated trigger speaks at the same second.

Rules:
  invuln_unexplained          FAIL: a non-critter, non-effect-only unit/building (not killed in the same trigger) is
                              preplaced invincible (UNIT flag 0x10), created invincible (UPRP flag 0x10), or set
                              invincible via action 43 mod=4, with no explanation in objectives, transmissions,
                              display text, or comments mentioning invulnerability/shield/protection/locked/sealed or
                              the unit name.
  dead_pause_after_objectives FAIL: a trigger sets Mission Objectives (action 12) with completion wording and waits
                              > 20 s (action 4) or starts a countdown > 20 s (action 14) without feedback (transmission,
                              display text, camera move, ping, WAV, victory, or defeat) in the same trigger.

Exemptions (design note):
  'GATE_SIGNAL_OK: <target> :: <reason>' (4+ words)
  'DEAD_PAUSE_OK: <target> :: <reason>' (4+ words)
"""
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [HERE, os.path.join(ROOT, 'tools', 'lib', 'bw')]

import mission_model as MM
import path_tool as PT

OK_WORD = re.compile(r"[A-Za-z][\w'-]+")
# Critters, powerups, beacons, minerals, geysers, map revealers, start locations, sprites
IGNORE_INVULN = {
    89, 90, 93, 94, 95, 96, 101, 176, 177, 178, 188,
    214, 215, 216, 217, 218, 219, 220, 221, 222, 223, 224, 225, 226, 227, 228,
}
INVULN_HINT = re.compile(
    r'\b(invulnerab|shield|seal(?:ed)?|lock(?:ed)?|protect(?:ed)?|untouchab|immune|cannot be (?:harmed|destroyed|killed)|can\x27t be (?:harmed|destroyed|killed))',
    re.I,
)
COMPLETE_WORD = re.compile(r'\b(complete[ds]?|done|accomplished|cleared|secured|destroyed|rescued|finished)\b', re.I)
FX_MARKER = 0xF05F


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


def load_ok(text, tag):
    out = []
    for m in re.finditer(tag + r':\s*([^:\n]+?)\s*::\s*([^\n]+)', text or '', re.I):
        if len(OK_WORD.findall(m.group(2))) >= 4 and '<' not in m.group(2):
            out.append((m.group(1).strip().lower(), m.group(2).strip()))
    return out


def match_ok(ok_list, label):
    lbl = label.lower()
    for pat, why in ok_list:
        if pat == 'all' or pat in lbl:
            return why
    return None


def is_clean_text(s):
    return re.sub(r'[\x00-\x09\x0b-\x1f]', '', s or '').strip()


def run(path, notes=None):
    try:
        S = read_chk_sections(path)
    except Exception as e:
        return [f'FAIL gates_and_pauses: cannot read {path}: {e}']
    if notes is None:
        notes = '' if path.lower().endswith('.chk') else MM.notes_text(path)
    gate_ok = load_ok(notes, 'GATE_SIGNAL_OK')
    pause_ok = load_ok(notes, 'DEAD_PAUSE_OK')

    strs = PT.strings(S) if 'STR ' in S or 'STRx' in S else None
    def get_str(sid):
        if strs is None or sid <= 0:
            return ''
        if callable(strs):
            return is_clean_text(strs(sid))
        if isinstance(strs, dict):
            return is_clean_text(strs.get(sid, ''))
        return is_clean_text(strs[sid - 1]) if sid <= len(strs) else ''

    ownr = S.get('OWNR', b'')
    active_players = {p for p in range(min(8, len(ownr))) if ownr[p] in (3, 5, 6)}
    uprp = parse_uprp_flags(S)

    # Collect all mission text from triggers so we know if invulnerability is ever explained
    all_text_blobs = []
    trig_rows = []
    T = S.get('TRIG', b'')
    for k in range(len(T) // 2400):
        tr = T[k * 2400:(k + 1) * 2400]
        acts = [tr[320 + j * 32:320 + (j + 1) * 32] for j in range(64)]
        acts = [a for a in acts if a[26] != 0]
        if not acts:
            continue
        texts = []
        for a in acts:
            if a[26] in (7, 9, 12, 47):
                txt = get_str(struct.unpack_from('<I', a, 4)[0])
                if txt:
                    texts.append((a[26], txt))
                    if a[26] in (7, 9, 12):
                        all_text_blobs.append(txt)
        trig_rows.append((k, acts, texts))
    global_text = '\n'.join(all_text_blobs)

    fails, warns = [], []
    sites = 0

    # 1. Preplaced invincible units (UNIT state flag 0x10)
    U = S.get('UNIT', b'')
    reported_preplaced = set()
    for k in range(len(U) // 36):
        o = k * 36
        x, y, uid = struct.unpack_from('<HHH', U, o + 4)
        owner = U[o + 16]
        state = struct.unpack_from('<H', U, o + 26)[0]
        if not (state & 0x10) or uid in IGNORE_INVULN or owner not in active_players:
            continue
        if uid in reported_preplaced:
            continue
        reported_preplaced.add(uid)
        sites += 1
        un = MM.uname(uid)
        short = un.split('_', 1)[-1].replace('_', ' ').lower()
        explained = bool(INVULN_HINT.search(global_text)) or (short and short in global_text.lower())
        if not explained:
            msg = f'invuln_unexplained: P{owner+1} preplaced {un} at ({x//32},{y//32}) is invincible with no in-game explanation'
            why = match_ok(gate_ok, f'{un} {x//32},{y//32}')
            (warns if why else fails).append(msg + (f' [GATE_SIGNAL_OK: {why}]' if why else ''))

    # 2. Trigger Set Invincibility / Create invincible / Dead pauses after objective completion
    for k, acts, texts in trig_rows:
        # Ignore fx_burst triggers that kill units in the same trigger
        killed = {(struct.unpack_from('<I', a, 16)[0], struct.unpack_from('<H', a, 24)[0]) for a in acts if a[26] in (22, 23)}
        is_fx = any(struct.unpack_from('<I', a, 12)[0] == FX_MARKER for a in acts if a[26] == 44)
        has_feedback = any(a[26] in (1, 2, 7, 8, 9, 10, 36) for a in acts)
        trig_text = '\n'.join(t for act, t in texts if act in (7, 9, 12))
        has_comment_ok = any('REVEAL_PERMANENT_OK' not in t and 'INVULN_OK' in t for act, t in texts if act == 47)

        for a in acts:
            act = a[26]
            pl = struct.unpack_from('<I', a, 16)[0]
            uid = struct.unpack_from('<H', a, 24)[0]
            if act == 43 and a[27] == 4 and not is_fx and uid not in IGNORE_INVULN and (pl, uid) not in killed and pl in active_players:
                sites += 1
                un = MM.uname(uid)
                explained = has_feedback or has_comment_ok or bool(INVULN_HINT.search(global_text))
                if not explained:
                    msg = f'invuln_unexplained: trigger {k} makes P{pl+1} {un} invincible with no dialogue, objective, or ping'
                    why = match_ok(gate_ok, f'trigger {k} {un}')
                    (warns if why else fails).append(msg + (f' [GATE_SIGNAL_OK: {why}]' if why else ''))
            elif act == 11 and not is_fx and uid not in IGNORE_INVULN and (pl, uid) not in killed and pl in active_players:
                pidx = struct.unpack_from('<I', a, 20)[0]
                sv, sf = uprp.get(pidx, (0, 0))
                if (sv & 0x10) and (sf & 0x10):
                    sites += 1
                    un = MM.uname(uid)
                    explained = has_feedback or has_comment_ok or bool(INVULN_HINT.search(global_text))
                    if not explained:
                        msg = f'invuln_unexplained: trigger {k} creates invincible P{pl+1} {un} with no dialogue, objective, or ping'
                        why = match_ok(gate_ok, f'trigger {k} {un}')
                        (warns if why else fails).append(msg + (f' [GATE_SIGNAL_OK: {why}]' if why else ''))

        # Dead pause after objective completion wording in same trigger
        has_obj_complete = any(act == 12 and COMPLETE_WORD.search(t) for act, t in texts)
        if has_obj_complete and not has_feedback:
            long_wait = max([struct.unpack_from('<I', a, 12)[0] / 1000.0 for a in acts if a[26] == 4] + [0.0])
            long_cd = max([struct.unpack_from('<I', a, 12)[0] for a in acts if a[26] == 14] + [0])
            if long_wait > 20.0 or long_cd > 20:
                sites += 1
                dur = f'{long_wait:.0f} s Wait' if long_wait > 20.0 else f'{long_cd} s countdown'
                msg = f'dead_pause_after_objectives: trigger {k} marks objectives complete then runs {dur} without feedback'
                why = match_ok(pause_ok, f'trigger {k}')
                (warns if why else fails).append(msg + (f' [DEAD_PAUSE_OK: {why}]' if why else ''))

    out = [f'FAIL {f}' for f in fails] + [f'WARN {w}' for w in warns]
    if not fails:
        out.append(f'OK   gates_and_pauses: {sites} gate/pause site(s) checked, 0 FAIL, {len(warns)} WARN')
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
