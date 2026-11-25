#!/usr/bin/env python3
"""script_player_ai (Cold Reactor t1043): separate Town/Attack AI computer players from scripted waves and standing guards.
   python3 tools/bw/check_script_player_ai.py MAP.scx|scenario.chk [...]      (exit 1 on FAIL)

In Cold Reactor, P2 ran ZMEx and P3 ran TMEx, AND both also owned far road guards and scripted trigger waves. When a
computer slot runs a Town/Attack AI script, the Brood War AI takes control of idle/newly created units and pulls
guards or interferes with scripted orders.

Rule (FAIL):
  A computer player (OWNR 5) that runs a Town/Attack AI script (Run AI Script / Run AI Script At Location, excluding
  helper scripts like EnBk, VluA, +Vi/-Vi) must NOT also own:
    1) Trigger-ordered scripted units (non-opening Order action 46 for that player), OR
    2) Preplaced mobile ground/air combat units standing > 16 tiles away from all preplaced buildings of that player
       (far road/route guards; units within 16 tiles of that player's own buildings count as base defenders).
  Put standing guards and trigger-scripted waves on a dedicated computer player (OWNR 5) that runs NO Town/Attack AI,
  and document it in the design note: 'SCRIPT_PLAYER: P<n> :: no AI :: <what it owns>'.

Exemption (design note): 'SCRIPT_PLAYER_OK: P<n> :: <reason>' (or P<n>/all, at least 4 words).
Limits: static analysis treats units <= 16 tiles from a player's own preplaced buildings as base defenders and does not
run the BW AI runtime to distinguish units with Hold orders vs idle.
"""
import sys, os, re, struct, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import path_tool as P
from mission_model import notes_text

HELPER = {'Suic','SuiR','Rscu','MvTe','ClrC','Enmy','Ally','VluA','EnBk','StTg','StPt','EnTr','ExTr','NuHe','HaHe','JYDg','DWHe','ReHe','PB3F'}
WORKERS = {7, 41, 64}
HERO_T = {10,16,17,19,20,21,22,23,25,27,28,29,48,49,51,52,53,54,55,56,57,74,75,76,77,78,79,80,81,82,86,87,88,98,99,100,102,104}
IGNORE = {101, 33, 202, 194, 214}
GUARD_DIST = 16.0

def u32(b, o): return struct.unpack_from('<I', b, o)[0]
def u16(b, o): return struct.unpack_from('<H', b, o)[0]

def _trig_owners(v, own):
    out = set()
    for q in own:
        if q < 8:
            out.add(q)
        else:
            out.update(v.grp(q, ()))
    return out

def _is_opening(c):
    if not c: return True
    for t in c:
        if t[15] == 22: continue
        if t[15] == 12 and u32(t, 8) <= 5 and t[14] in (0, 1, 10): continue
        return False
    return True

def _is_town_ai(sc):
    if not sc or sc in HELPER: return False
    if sc.startswith('+Vi') or sc.startswith('-Vi') or sc.startswith('Vi'): return False
    return True

def _ok_players(notes):
    ok = {}
    for m in re.finditer(r'^\s*SCRIPT_PLAYER_OK\s*:\s*(.+)$', notes, re.M):
        parts = [p.strip() for p in m.group(1).split('::')]
        if len(parts) < 2 or len(parts[1].split()) < 4:
            continue
        tgt = parts[0].upper()
        if tgt == 'ALL':
            ok['all'] = parts[1]
        for pm in re.finditer(r'P([1-8])\b', tgt):
            ok[int(pm.group(1)) - 1] = parts[1]
    return ok

def _script_player_docs(notes):
    out = []
    for m in re.finditer(r'^\s*SCRIPT_PLAYER\s*:\s*(.+)$', notes, re.M):
        parts = [p.strip() for p in m.group(1).split('::')]
        if parts:
            pm = re.match(r'P([1-8])\b', parts[0], re.I)
            if pm:
                out.append(int(pm.group(1)) - 1)
    return sorted(set(out))

def run(path):
    v = P.MapView(path)
    notes = notes_text(path)
    ok_map = _ok_players(notes)
    doc_sp = _script_player_docs(notes)

    ai_players = {}  # p -> set of scripts
    ordered_by = {}  # p -> list of trig indices
    for ti, (c, a, own) in enumerate(v.trigs):
        owners = _trig_owners(v, own)
        opening = _is_opening(c)
        for x in a:
            ty = x[26]
            if ty in (15, 16):
                try:
                    sc = struct.pack('<I', u32(x, 20)).decode('ascii', 'replace')
                except Exception:
                    sc = ''
                if _is_town_ai(sc):
                    for p in owners:
                        if p in v.comp:
                            ai_players.setdefault(p, set()).add(sc)
            elif ty == 46 and not opening:
                uid = u16(x, 24)
                if uid in IGNORE:
                    continue
                for p in v.grp(u32(x, 16), owners):
                    if p in v.comp:
                        ordered_by.setdefault(p, []).append(ti)

    if not ai_players:
        return ['OK   script_player_ai: no computer player runs a Town/Attack AI script']

    # Preplaced buildings & mobile combat units per AI player
    buildings = {p: [] for p in ai_players}
    combat = {p: [] for p in ai_players}
    for u in v.U:
        p = u['o']
        if p not in ai_players:
            continue
        uid = u['id']
        if uid >= 106 and uid != 214:
            buildings[p].append((u['x'] / 32.0, u['y'] / 32.0))
        elif uid < 106 and uid not in WORKERS and uid != 42 and uid not in HERO_T and uid not in IGNORE:
            combat[p].append(u)

    bad = []
    for p in sorted(ai_players):
        if p in ok_map or 'all' in ok_map:
            continue
        issues = []
        trigs = sorted(set(ordered_by.get(p, [])))
        if trigs:
            issues.append(f"trigger Order actions in trig{trigs[:6]}{'...' if len(trigs) > 6 else ''}")
        blds = buildings[p]
        far = []
        for u in combat[p]:
            ux, uy = u['x'] / 32.0, u['y'] / 32.0
            if not blds:
                far.append((ux, uy, u['id'], 999.0))
            else:
                d = min(math.hypot(ux - bx, uy - by) for bx, by in blds)
                if d > GUARD_DIST:
                    far.append((ux, uy, u['id'], d))
        if far:
            sample = ', '.join(f"u{uid}@({x:.0f},{y:.0f})" for x, y, uid, _ in far[:4])
            issues.append(f"{len(far)} preplaced unit(s) > {GUARD_DIST:.0f} tiles from P{p+1} buildings ({sample})")
        if issues:
            scs = ','.join(sorted(ai_players[p]))
            bad.append(f"P{p+1} (runs {scs}) also owns {' + '.join(issues)}")

    if bad:
        return ['FAIL script_player_ai: Town/Attack AI player(s) also own scripted waves or far standing guards: '
                + '; '.join(bad)
                + ' - move scripted waves and road/route guards to a dedicated computer player (OWNR 5) with NO Town AI '
                + '(SCRIPT_PLAYER: P<n> :: no AI :: <what it owns>), or exempt with SCRIPT_PLAYER_OK: P<n> :: <reason>']

    ai_desc = ', '.join(f"P{p+1}({','.join(sorted(ai_players[p]))})" for p in sorted(ai_players))
    sp_desc = f"; no-AI script players: {', '.join(f'P{p+1}' for p in doc_sp)}" if doc_sp else ''
    return [f'OK   script_player_ai: Town/Attack AI players [{ai_desc}] keep scripted orders and far guards separated{sp_desc}']

if __name__ == '__main__':
    rc = 0
    for p in sys.argv[1:]:
        print('###', p)
        for l in run(p):
            print(l)
            rc |= l.startswith('FAIL')
    sys.exit(rc)
