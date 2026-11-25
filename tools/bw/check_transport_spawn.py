#!/usr/bin/env python3
"""transport_spawn (Cold Reactor t1043): transport-declared / transport-created wave spawns must bind to the transport.
   python3 tools/bw/check_transport_spawn.py MAP.scx|scenario.chk [...]      (exit 1 on FAIL)

In Cold Reactor, three drop sites (Lake Road, Thaw Gully, Cavern Mouth) were declared as 'WAVE_SOURCE: ... :: transport'
and created an Overlord + ground units at a static ground location: the drop units spawned on the ground even when the
Overlord was elsewhere or dead, and played no unload sound.

Rule (FAIL):
  Whenever a wave spawn location is declared as 'WAVE_SOURCE: <loc> :: transport :: ...' in the design note OR a
  non-opening trigger creates both a transport (Overlord 42, Hero Yggdrasill 57, Dropship 11, Shuttle 69) and
  non-transport units at the same location:
    1) Every trigger creating non-transport units at that location must have 'Move Location' (action 38) targeting that
       location onto a transport unit (11, 42, 57, 69) earlier in the same trigger OR in a preceding trigger (e.g. a
       trigger that sets a switch required by this trigger, or an earlier preserved/timed trigger), AND
    2) That trigger must play the unload WAV via 'Play WAV' (action 8; e.g. 'sound\\Misc\\ZOvTra01.wav').

Exemption (design note): 'TRANSPORT_SPAWN_OK: <loc or all> :: <reason>' (at least 4 words).
"""
import sys, os, re, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import path_tool as P
from mission_model import notes_text

TRANSPORTS = {11, 42, 57, 69}
IGNORE_UNITS = {101, 33, 202, 194}

def u32(b, o): return struct.unpack_from('<I', b, o)[0]
def u16(b, o): return struct.unpack_from('<H', b, o)[0]

def _is_opening(c):
    if not c: return True
    for t in c:
        if t[15] == 22: continue
        if t[15] == 12 and u32(t, 8) <= 5 and t[14] in (0, 1, 10): continue
        return False
    return True

def _req_switches(c):
    return {t[16] for t in c if t[15] == 11 and t[14] == 2}

def _set_switches(a):
    return {u32(x, 20) for x in a if x[26] == 13 and x[27] in (4, 6)}

def _ok_map(notes):
    out = []
    for m in re.finditer(r'^\s*TRANSPORT_SPAWN_OK\s*:\s*(.+)$', notes, re.M):
        parts = [p.strip() for p in m.group(1).split('::')]
        if len(parts) >= 2 and len(parts[1].split()) >= 4:
            out.append((parts[0].lower(), parts[1]))
        elif len(parts) == 1 and len(parts[0].split()) >= 4:
            out.append(('all', parts[0]))
    return out

def _exempt(name, ok_list):
    nl = (name or '').strip().lower()
    for target, why in ok_list:
        if target in ('all', '*', nl) or (target and target in nl):
            return why
    return None

def run(path):
    v = P.MapView(path)
    notes = notes_text(path)
    ok_list = _ok_map(notes)

    # 1) Transport locations declared in WAVE_SOURCE: <loc> :: transport :: ...
    declared_names = []
    for m in re.finditer(r'^\s*WAVE_SOURCE\s*:\s*(.+)$', notes, re.M):
        parts = [p.strip() for p in m.group(1).split('::')]
        if len(parts) >= 2 and parts[1].lower().startswith('transport'):
            declared_names.append(parts[0])

    loc_by_lower = {}
    for li, nm, *_ in v.locs:
        if nm:
            loc_by_lower[nm.strip().lower()] = li

    transport_locs = set()
    for nm in declared_names:
        li = loc_by_lower.get(nm.lower())
        if li is not None:
            transport_locs.add(li)

    # 2) Also detect any non-opening trigger location where both a transport and ground/other units are created
    #    or Move Location onto a transport targets that location
    trig_info = []
    for ti, (c, a, own) in enumerate(v.trigs):
        opening = _is_opening(c)
        cr_tp = set()
        cr_units = []
        mv_locs = {}  # loc -> earliest action index
        has_wav = False
        for k, x in enumerate(a):
            ty = x[26]
            if ty == 8:
                has_wav = True
            elif ty == 38:
                uid = u16(x, 24)
                dst = u32(x, 20)
                if uid in TRANSPORTS or uid == 229:
                    mv_locs.setdefault(dst, k)
            elif ty == 44:
                uid = u16(x, 24)
                loc = u32(x, 0)
                tm = u32(x, 12)
                pl = u32(x, 16)
                if tm in (0xC1A5, 0xF05F) or uid in IGNORE_UNITS:
                    continue
                if uid in TRANSPORTS:
                    cr_tp.add(loc)
                else:
                    cr_units.append((k, loc, pl, uid))
        trig_info.append(dict(
            ti=ti, opening=opening, req_sw=_req_switches(c), set_sw=_set_switches(a),
            cr_tp=cr_tp, cr_units=cr_units, mv_locs=mv_locs, has_wav=has_wav,
            preserved=any(x[26] == 4 for x in [])  # not needed; check preceding switches/triggers
        ))

    for info in trig_info:
        if info['opening']:
            continue
        for loc in info['cr_tp']:
            if any(l == loc for _, l, _, _ in info['cr_units']):
                transport_locs.add(loc)

    # Also find locations that already have Move Location onto a transport
    mv_by_loc = {}
    for info in trig_info:
        for loc, k in info['mv_locs'].items():
            mv_by_loc.setdefault(loc, []).append((info['ti'], k, info['set_sw']))

    if not transport_locs:
        return ['OK   transport_spawn: no transport wave sources or transport+unit drop spawns']

    bad = []
    checked = 0
    for info in trig_info:
        if info['opening']:
            continue
        ti = info['ti']
        for k, loc, pl, uid in info['cr_units']:
            if loc not in transport_locs:
                continue
            lname = v.lname(loc)
            if _exempt(lname, ok_list):
                continue
            checked += 1
            # Move Location in same trigger before Create Unit, OR in an earlier trigger / switch-setter trigger
            mv_same = loc in info['mv_locs'] and info['mv_locs'][loc] < k
            mv_prev = any(
                (t2 < ti) or bool(sw2 & info['req_sw'])
                for (t2, _, sw2) in mv_by_loc.get(loc, [])
            )
            miss = []
            if not (mv_same or mv_prev):
                miss.append('no Move Location onto transport unit before Create Unit')
            if not info['has_wav']:
                miss.append('no Play WAV in trigger')
            if miss:
                bad.append(f"trig{ti} at '{lname}' (loc {loc}, unit {uid}): {' and '.join(miss)}")

    if bad:
        return ['FAIL transport_spawn: transport drop spawn(s) not bound to transport / missing unload sound: '
                + '; '.join(bad[:8]) + (f' ... ({len(bad)} total)' if len(bad) > 8 else '')
                + ' - use Move Location (act 38) onto the transport (e.g. Hero Yggdrasill 57 / Overlord 42) + Play WAV (e.g. sound\\Misc\\ZOvTra01.wav), or missionkit.overlord_drop(); exempt with TRANSPORT_SPAWN_OK: <loc> :: <reason>']

    ex_note = f' ({len(ok_list)} exempt)' if ok_list else ''
    return [f'OK   transport_spawn: {len(transport_locs)} transport drop location(s), {checked} drop spawn(s) bound via Move Location + Play WAV{ex_note}']

if __name__ == '__main__':
    rc = 0
    for p in sys.argv[1:]:
        print('###', p)
        for l in run(p):
            print(l)
            rc |= l.startswith('FAIL')
    sys.exit(rc)
