#!/usr/bin/env python3
"""bunker_occupancy (Cold Reactor t1043): bunkers meant to be manned must load infantry via AI script EnBk.
   python3 tools/bw/check_bunker_occupancy.py MAP.scx|scenario.chk [...]      (exit 1 on FAIL)

In Cold Reactor, a Terran bunker had Marines placed outside it and no 'Enter Closest Bunker' (EnBk) script, so the
Marines stood next to an empty bunker instead of firing from inside it.

Rules:
  FAIL when:
    1) Design note describes units inside/manning a bunker (e.g. 'in the bunker', 'manned bunker', 'bunker garrison')
       while the map has Bunkers (125) and no 'EnBk' (Enter Closest Bunker) AI script runs, OR
    2) A trigger Orders infantry (0 Marine, 1 Ghost, 32 Firebat, 34 Medic, or Men/Any) of a bunker's owner onto a
       location covering a Bunker (125) whose owner has no 'EnBk' covering that bunker.
  WARN when:
    Preplaced Bunker (125) has >= 2 same-owner infantry within 5 tiles and no 'EnBk' covering it (infantry standing
    beside a bunker stay outside unless 'EnBk' runs; use missionkit.load_bunker(m, player, loc) or document BUNKER_OK).

Exemption (design note): 'BUNKER_OK: <x,y or all> :: <reason>' (at least 4 words).
Limits: static check cannot inspect in-game bunker cargo or verify units walked into the bunker before combat.
"""
import sys, os, re, struct, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import path_tool as P
from mission_model import notes_text

BUNKER = 125
INFANTRY = {0, 1, 32, 34}
INFANTRY_OR_GROUP = INFANTRY | {229, 230}
NEAR_R = 5.0

def u32(b, o): return struct.unpack_from('<I', b, o)[0]
def u16(b, o): return struct.unpack_from('<H', b, o)[0]

def _trig_owners(v, own):
    out = set()
    for q in own:
        out.update([q] if q < 8 else v.grp(q, ()))
    return out

def _ok_list(notes):
    out = []
    for m in re.finditer(r'^\s*BUNKER_OK\s*:\s*(.+)$', notes, re.M):
        parts = [p.strip() for p in m.group(1).split('::')]
        if len(parts) >= 2 and len(parts[1].split()) >= 4:
            out.append((parts[0].lower(), parts[1]))
        elif len(parts) == 1 and len(parts[0].split()) >= 4:
            out.append(('all', parts[0]))
    return out

def _exempt(bx, by, ok_list):
    for tgt, why in ok_list:
        if tgt in ('all', '*'):
            return why
        cm = re.search(r'(\d+)\s*,\s*(\d+)', tgt)
        if cm and math.hypot(int(cm.group(1)) - bx, int(cm.group(2)) - by) <= 8:
            return why
    return None

GARRISON_RE = re.compile(
    r'\b(?:in|inside|into|garrisoned\s+in)\s+(?:the\s+|a\s+|an\s+|its\s+|each\s+|every\s+)?bunkers?\b'
    r'|\bmanned\s+bunkers?\b|\bbunker\s+garrison\b',
    re.I
)
NEG_RE = re.compile(r'\b(?:no|not|never|without|empty|unmanned|vacant|abandoned|outside|beside|around)\b[^.!?\n]{0,25}$', re.I)

def run(path):
    v = P.MapView(path)
    notes = notes_text(path)
    ok_list = _ok_list(notes)

    bunkers = [u for u in v.U if u['id'] == BUNKER]
    if not bunkers:
        return ['OK   bunker_occupancy: no bunkers on map']

    enbk_runs = []  # (owners_set, rect_or_None)
    order_to_bunker = []
    for ti, (c, a, own) in enumerate(v.trigs):
        owners = _trig_owners(v, own)
        for x in a:
            ty = x[26]
            if ty in (15, 16):
                try:
                    sc = struct.pack('<I', u32(x, 20)).decode('ascii', 'replace')
                except Exception:
                    sc = ''
                if sc == 'EnBk':
                    rect = v.rect(u32(x, 0)) if ty == 16 else None
                    if ty == 16 and v.whole(u32(x, 0)):
                        rect = None
                    enbk_runs.append((owners, rect))
            elif ty == 46:
                uid = u16(x, 24)
                dst = u32(x, 20)
                if uid in INFANTRY_OR_GROUP and not v.whole(dst):
                    rect = v.rect(dst)
                    lname = (v.lname(dst) or '').lower()
                    if rect and ((rect[2] - rect[0] <= 8 * 32 and rect[3] - rect[1] <= 8 * 32) or 'bunker' in lname):
                        pl_set = set(v.grp(u32(x, 16), owners))
                        order_to_bunker.append((ti, pl_set, rect, dst))

    def has_enbk(b):
        for owners, rect in enbk_runs:
            if b['o'] not in owners:
                continue
            if rect is None:
                return True
            l, t, r, bot = rect
            if l - 32 <= b['x'] <= r + 32 and t - 32 <= b['y'] <= bot + 32:
                return True
        return False

    fails = []
    warns = []

    # 1) Design note claims units are inside/manning bunkers but no EnBk runs
    if not enbk_runs and not any(t in ('all', '*') for t, _ in ok_list):
        for line in notes.splitlines():
            if re.match(r'^\s*[A-Z0-9_]+\s*:', line):
                continue
            for m in GARRISON_RE.finditer(line):
                pre = line[max(0, m.start() - 35):m.start()]
                if NEG_RE.search(pre):
                    continue
                fails.append(f'design note mentions "{m.group(0)}" while {len(bunkers)} Bunker(s) have no EnBk AI script')
                break
            if fails:
                break

    # 2) Trigger Orders infantry onto a bunker without EnBk
    for ti, pl_set, (l, t, r, bot), dst in order_to_bunker:
        for b in bunkers:
            if b['o'] not in pl_set:
                continue
            if l <= b['x'] <= r and t <= b['y'] <= bot:
                bx, by = b['x'] / 32.0, b['y'] / 32.0
                if not has_enbk(b) and not _exempt(bx, by, ok_list):
                    fails.append(f"trig{ti} orders P{b['o']+1} infantry to '{v.lname(dst)}' on Bunker at ({bx:.0f},{by:.0f}) without EnBk")

    # 3) Preplaced infantry standing beside a bunker without EnBk
    for b in bunkers:
        bx, by = b['x'] / 32.0, b['y'] / 32.0
        if has_enbk(b) or _exempt(bx, by, ok_list):
            continue
        near = [u for u in v.U if u['o'] == b['o'] and u['id'] in INFANTRY and math.hypot(u['x'] / 32.0 - bx, u['y'] / 32.0 - by) <= NEAR_R]
        if len(near) >= 2:
            warns.append(f"WARN bunker_occupancy: P{b['o']+1} Bunker at ({bx:.0f},{by:.0f}) has {len(near)} preplaced infantry within {NEAR_R:.0f} tiles and no EnBk (use missionkit.load_bunker or add BUNKER_OK: {bx:.0f},{by:.0f} :: <reason>)")

    out = []
    if fails:
        out.append('FAIL bunker_occupancy: bunker(s) expected to be manned have no EnBk (Enter Closest Bunker) script: '
                   + '; '.join(fails) + ' - run AI script EnBk at the bunker location (missionkit.load_bunker) or exempt with BUNKER_OK: <x,y|all> :: <reason>')
    else:
        out.append(f'OK   bunker_occupancy: {len(bunkers)} bunker(s), {len(enbk_runs)} EnBk script run(s)')
    out.extend(warns)
    return out

if __name__ == '__main__':
    rc = 0
    for p in sys.argv[1:]:
        print('###', p)
        for l in run(p):
            print(l)
            rc |= l.startswith('FAIL')
    sys.exit(rc)
