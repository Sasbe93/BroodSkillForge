#!/usr/bin/env python3
"""player_slots (t1051): in a Use Map Settings game the lobby opens a slot for P1-P8 only when that player has a start
location and OWNR is human (6) or computer (5). A player without one is not in the game: its pre-placed units are never
created (P12 neutrals, minerals, geysers and critters of P9-P12 always are) and its triggers never run. Cold Reactor v3
lost Rurik (P4), the feral brood (P6) and both trigger Ursadons (P7/P8) that way: killing the Ursadons spawned nothing.
FAIL: a player P1-P8 owns pre-placed units or triggers, or is the target of Create Unit/Give Units, but has no start
location or a closed/unused OWNR. FAIL: Create Unit for P9-P12 (BW never creates those; create, then Give).
    python3 tools/bw/check_player_slots.py MAP.scx"""
import sys, os, struct
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib', 'bw')]
STARTLOC = 214

def run(path):
    from scximport import chk_sections
    S, _ = chk_sections(path); U = S['UNIT']; T = S.get('TRIG', b''); ownr = S.get('OWNR', b'\6'*12)
    sl = {U[i+16] for i in range(0, len(U), 36) if struct.unpack_from('<H', U, i+8)[0] == STARTLOC}
    need = {}
    for i in range(0, len(U), 36):
        o = U[i+16]; u = struct.unpack_from('<H', U, i+8)[0]
        if o < 8 and u != STARTLOC: need.setdefault(o, set()).add('pre-placed units')
    bad_create = []
    for t in range(0, len(T), 2400):
        pl = T[t+2372:t+2400]; owners = [j for j in range(8) if pl[j]]
        acts = [struct.unpack_from('<IIIIIIHBBB3x', T, t+320+k*32) for k in range(64)]
        if any(a[7] for a in acts):
            for o in owners: need.setdefault(o, set()).add('triggers')
        for loc, st, wav, tm, p, num, unit, typ, mod, fl in acts:
            if typ == 44:
                if p < 8: need.setdefault(p, set()).add('Create Unit target')
                elif 8 <= p <= 11 and unit not in (176, 177, 178, 188): bad_create.append((t//2400, p+1, unit))
            if typ == 48 and num < 8: need.setdefault(num, set()).add('Give Units target')
    R = []
    miss = [(p+1, sorted(w), 'no start location' if p not in sl else f'OWNR {ownr[p]}') for p, w in sorted(need.items())
            if p not in sl or ownr[p] not in (5, 6)]
    for p, w, why in miss:
        R.append(f'FAIL player_slots: P{p} has {", ".join(w)} but {why} - the slot is closed in a UMS game, so its units never '
                 f'appear and its triggers never run (give it a start location and OWNR computer/human)')
    for ti, p, u in bad_create[:10]:
        R.append(f'FAIL player_slots: trigger {ti} creates unit {u} for P{p} - BW cannot create units for P9-P12 (create for a real player, then Give)')
    if not R: R.append(f'OK   player_slots: every used player P1-P8 has a start location and an open slot ({sorted(p+1 for p in need)})')
    return R

if __name__ == '__main__':
    bad = False
    for p in sys.argv[1:]:
        print('###', p)
        for l in run(p): print(l); bad |= l.startswith('FAIL')
    sys.exit(1 if bad else 0)
