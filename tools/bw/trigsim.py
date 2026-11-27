#!/usr/bin/env python3
"""Offline trigger simulator (BW): replays a scripted 'intended playthrough' against the real TRIG/UNIT/MRGN data of a
built .scx and proves the victory action fires (and no defeat fires first). Supports the common condition/action subset
used by campaign missions, including MoveLocation (38), MoveUnit (39), CreateUnitWithProperties (11), SetDeaths (45),
PRESERVE/Wait pacing, and worker-carried powerups (bwgame.h ownership flip).
Usage from a build script:
    import trigsim
    trigsim.prove(MAP, [trigsim.at(150, 'a marine reaches the outpost', trigsim.move(0, 0, 'Outpost')),
                        trigsim.at(600, 'the hatchery dies', trigsim.kill(1, 131, 'Hatchery'))])"""
import struct, sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from placecheck import chk_sections, B
from sclib import *

WORKERS = (7, 41, 64)
POWERUPS_SET = set(POWERUPS)

def grp(g, u):
    if g == ANYUNIT: return u != STARTLOC
    if g == MEN: return u not in B and u != STARTLOC
    if g == BUILDINGS: return u in B and u not in MINERALS + (GEYSER,)
    if g == 232: return u in (106, 111, 113, 114, 131, 132, 133, 154, 160, 167)  # Factories
    return g == u

def cmpok(v, q, c):
    return v >= q if c == 0 else v <= q if c == 1 else v == q

class Sim:
    def __init__(s, path):
        S = chk_sections(path); s.S = S
        s.locs = {}
        strs = S.get('STRx') or S['STR ']
        if 'STRx' in S and S['STRx'] == strs:
            cnt = struct.unpack_from('<I', strs, 0)[0]
            offs = struct.unpack_from(f'<{cnt}I', strs, 4)
            def st(i):
                if i <= 0 or i > cnt: return ''
                o = offs[i-1]
                return strs[o:strs.index(b'\0', o)].decode('utf-8', 'replace')
        else:
            def st(i):
                if i <= 0: return ''
                o = struct.unpack_from('<H', strs, 2*i)[0]
                return strs[o:strs.index(b'\0', o)].decode('utf-8', 'replace')
        for i in range(255 if len(S['MRGN']) >= 255*20 else 64):
            l, t, r, b, nm, _ = struct.unpack_from('<IIIIHH', S['MRGN'], i*20)
            if nm: s.locs[i+1] = [l, t, r, b, st(nm)]
        s.lname = {v[4]: k for k, v in s.locs.items()}
        # unit entry: [owner, uid, x, y, flags, carrier_uid_or_None]
        # when a powerup rides a worker, we link [owner, uid, x, y, flags, carrier_obj]
        s.units = []
        ownr = S.get('OWNR', b'\6'*12)
        sl = {S['UNIT'][i+16] for i in range(0, len(S['UNIT']), 36) if struct.unpack_from('<H', S['UNIT'], i+8)[0] == STARTLOC}
        s.active = {p for p in range(12) if p >= 8 or (p in sl and ownr[p] in (5, 6))}
        s.inactive_units = 0
        for i in range(0, len(S['UNIT']), 36):
            px, py, uid = struct.unpack_from('<HHH', S['UNIT'], i+4); own = S['UNIT'][i+16]
            sfl = struct.unpack_from('<H', S['UNIT'], i+26)[0]
            if uid == STARTLOC: continue
            if own not in s.active: s.inactive_units += 1; continue
            s.units.append([own, uid, px, py, sfl, None])
        s.uprp = []
        if 'UPRP' in S:
            for k in range(len(S['UPRP']) // 20):
                sprpv, prpv, _p, hp, sp, ep, res, hng, sprpf, _u = struct.unpack_from('<HHBBBBIHHI', S['UPRP'], k*20)
                s.uprp.append(sprpf)
        s.trigs = []
        T = S['TRIG']
        for i in range(0, len(T), 2400):
            conds = [struct.unpack_from('<IIIHBBBBH', T, i+k*20) for k in range(16)]
            acts = [struct.unpack_from('<IIIIIIHBBB3x', T, i+320+k*32) for k in range(64)]
            pl = T[i+2372:i+2400]
            active_acts = [a for a in acts if a[7]]
            pres = any(a[7] == 3 for a in active_acts)
            wait_ms = sum(a[3] for a in active_acts if a[7] == 4)
            s.trigs.append(dict(
                c=[c for c in conds if c[5]], a=active_acts,
                p=[j for j in range(8) if pl[j] and j in s.active],
                done=False, idx=i//2400, preserve=pres, wait_s=(wait_ms + 500)//1000,
                ready_at=0, last_t=-1,
            ))
        s.sw = set(); s.deaths = collections.Counter(); s.cd = 0; s.t = 0
        s.log = []; s.result = None; s.spawns = []; s.p1spawns = []
        s.texts = []; s.pings = []; s.owner_wait = {}

    def _sync_carried(s):
        for u in s.units:
            c = u[5]
            if c is not None:
                if c in s.units:
                    u[2], u[3] = c[2], c[3]
                else:
                    u[5] = None

    def _eff_owner(s, u):
        # bwgame.h 18852-18855, 19009-19011: carried non-Flag powerup registers under carrier's owner in Bring
        if u[5] is not None and u[5] in s.units:
            return u[5][0]
        return u[0]

    def inloc(s, u, L):
        if L == 64 or L not in s.locs: return True
        l, t, r, b, _ = s.locs[L]; return l <= u[2] < r and t <= u[3] < b

    def center(s, L):
        l, t, r, b, _ = s.locs[L]; return ((l+r)//2, (t+b)//2)

    def count(s, p, g, L=64, use_bring=False):
        s._sync_carried()
        cnt = 0
        for u in s.units:
            owner = s._eff_owner(u) if (use_bring and u[1] in POWERUPS_SET) else u[0]
            if owner == p and grp(g, u[1]) and s.inloc(u, L):
                cnt += 1
        return cnt

    def kill(s, p, g, L=64, n=0, remove=False):
        s._sync_carried()
        k = 0
        for u in list(s.units):
            eff = s._eff_owner(u) if u[1] in POWERUPS_SET else u[0]
            if (u[0] == p or (remove and eff == p)) and grp(g, u[1]) and s.inloc(u, L) and (n == 0 or k < n):
                s.units.remove(u); k += 1
                if not remove: s.deaths[(u[0], u[1])] += 1
                # drop any powerup carried by killed worker
                for pu in s.units:
                    if pu[5] is u: pu[5] = None
        return k

    def _try_attach_powerup(s, pu, loc):
        for w in s.units:
            if w[1] in WORKERS and s.inloc(w, loc):
                if not any(other[5] is w for other in s.units):
                    pu[5] = w; pu[2], pu[3] = w[2], w[3]; return True
        return False

    def cond(s, c, owner):
        loc, pl, qty, unit, cmp, ct, res, fl, _ = c
        if ct == 22: return True
        if ct == 12: return s.t >= qty
        if ct == 11: return (res in s.sw) == (cmp == 2)
        if ct == 1: return s.cdset and cmpok(s.cd, qty, cmp)
        if ct == 2: return cmpok(s.count(pl, unit, 64, use_bring=False), qty, cmp)
        if ct == 3: return cmpok(s.count(pl, unit, loc, use_bring=True), qty, cmp)
        if ct == 15: return cmpok(sum(v for (p, u), v in s.deaths.items() if p == pl and grp(unit, u)), qty, cmp)
        if ct == 13: return False
        if ct == 5: return cmpok(sum(v for (p, u), v in s.deaths.items() if p != pl and grp(unit, u)), qty, cmp)
        if ct == 23: return False  # Never
        raise ValueError(f'unsupported condition {ct}')

    def act(s, a, owner, ti):
        loc, st_id, wav, time, pl, num, unit, typ, mod, fl = a
        if typ == 1: s.result = s.result or ('VICTORY', s.t, ti)
        elif typ == 2: s.result = s.result or ('DEFEAT', s.t, ti)
        elif typ == 9:
            s.texts.append((s.t, st_id))
        elif typ == 13:
            if mod == 4: s.sw.add(num)
            elif mod == 5: s.sw.discard(num)
        elif typ == 14: s.cd = time; s.cdset = True
        elif typ == 28: s.pings.append((s.t, loc))
        elif typ == 11:  # Create Unit with Properties
            if time != 0xC1A5: s.spawns.append((s.t, pl, unit, mod or 1))
            if pl == 0: s.p1spawns.append((s.t, pl, unit, mod or 1))
            x, y = s.center(loc)
            sfl = s.uprp[num - 1] if 1 <= num <= len(s.uprp) else 0
            if pl < 8:
                for _ in range(mod or 1):
                    nu = [pl, unit, x, y, sfl, None]
                    s.units.append(nu)
                    if unit in POWERUPS_SET: s._try_attach_powerup(nu, loc)
        elif typ == 44:  # Create Unit
            if time != 0xC1A5: s.spawns.append((s.t, pl, unit, mod or 1))
            if pl == 0: s.p1spawns.append((s.t, pl, unit, mod or 1))
            x, y = s.center(loc)
            if pl < 8:
                for _ in range(mod or 1):
                    nu = [pl, unit, x, y, 0, None]
                    s.units.append(nu)
                    if unit in POWERUPS_SET: s._try_attach_powerup(nu, loc)
        elif typ == 45:  # Set Deaths
            if mod == 7: s.deaths[(pl, unit)] = num
            elif mod == 8: s.deaths[(pl, unit)] += num
            elif mod == 9: s.deaths[(pl, unit)] = max(0, s.deaths[(pl, unit)] - num)
        elif typ == 38:  # Move Location: loc = search area, num = target location to move
            s._sync_carried()
            cand = [u for u in s.units if u[0] == pl and grp(unit, u[1]) and s.inloc(u, loc)]
            if cand and num in s.locs:
                ux, uy = cand[0][2], cand[0][3]
                l, t, r, b, nm = s.locs[num]
                w, h = r - l, b - t
                s.locs[num] = [ux - w // 2, uy - h // 2, ux + (w - w // 2), uy + (h - h // 2), nm]
            elif loc in s.locs and num in s.locs:
                cx, cy = s.center(loc)
                l, t, r, b, nm = s.locs[num]
                w, h = r - l, b - t
                s.locs[num] = [cx - w // 2, cy - h // 2, cx + (w - w // 2), cy + (h - h // 2), nm]
        elif typ == 39:  # Move Unit: loc = start_loc, num = dst_loc, mod = count (0=All)
            s._sync_carried()
            x, y = s.center(num)
            k = 0
            for u in s.units:
                if u[0] == pl and grp(unit, u[1]) and s.inloc(u, loc) and (mod == 0 or k < mod):
                    u[2], u[3] = x, y; k += 1
                    if u[1] in POWERUPS_SET: s._try_attach_powerup(u, num)
            s._sync_carried()
        elif typ == 46:
            x, y = s.center(num)
            for u in s.units:
                if u[0] == pl and grp(unit, u[1]) and u[1] not in B and s.inloc(u, loc):
                    u[2], u[3] = x, y
                    if u[4] & 2: u[4] &= ~2  # Attack/Move order unburrows burrowed Zerg
            s._sync_carried()
        elif typ in (22, 24): s.kill(pl, unit, 64, mod, remove=(typ == 24))
        elif typ in (23, 25): s.kill(pl, unit, loc, mod, remove=(typ == 25))
        elif typ == 21: s.kill(pl, unit, 64, mod)
        elif typ == 48:
            k = 0
            for u in s.units:
                if u[0] == pl and grp(unit, u[1]) and s.inloc(u, loc) and (mod == 0 or k < mod):
                    u[0] = num; k += 1

    def run(s, scenario, tmax=3600):
        s.cdset = False; ev = sorted(scenario, key=lambda e: e[0])
        while s.t <= tmax and not s.result:
            while ev and ev[0][0] <= s.t:
                _, f, desc = ev.pop(0); f(s); s.log.append((s.t, desc))
            for tr in s.trigs:
                if tr['done']: continue
                if s.t < tr['ready_at']: continue
                if tr['preserve'] and tr['last_t'] == s.t: continue
                for owner in tr['p']:
                    if s.t < s.owner_wait.get(owner, 0): continue
                    if all(s.cond(c, owner) for c in tr['c']):
                        tr['last_t'] = s.t
                        if not tr['preserve']:
                            tr['done'] = True
                        else:
                            # If preserved trigger has a Wait(ms), pace its next firing cleanly
                            tr['ready_at'] = s.t + max(1, tr['wait_s']) if tr['wait_s'] > 0 else s.t + 1
                        if tr['wait_s'] > 0 and not tr['preserve']:
                            # Non-preserved wait blocks subsequent triggers for that owner briefly
                            s.owner_wait[owner] = s.t + tr['wait_s']
                        s.log.append((s.t, f"trig{tr['idx']} fires"))
                        for a in tr['a']: s.act(a, owner, tr['idx'])
                        break
                if s.result: break
            if s.cdset and s.cd > 0: s.cd -= 1
            s.t += 1
        return s.result

# scenario helpers ------------------------------------------------------
def at(t, desc, f): return (t, f, desc)
def move(p, uid, locname, n=1):
    def f(s):
        L = s.lname[locname]; x, y = s.center(L); k = 0
        if p == 0 and not any(u[0] == 0 and grp(uid, u[1]) for u in s.units):
            for u in s.units:
                if u[0] == 7 and grp(uid, u[1]): u[0] = 0
        for u in s.units:
            if u[0] == p and grp(uid, u[1]) and u[1] not in B and k < n:
                u[2], u[3] = x, y; k += 1
        s._sync_carried()
        assert k >= min(n, 1) or n == 0, f'no unit {uid} of P{p+1} to move'
    return f
def pickup(p, pu_uid, locname=None):
    """Simulate a worker of player p picking up a ground powerup at locname."""
    def f(s):
        L = s.lname[locname] if locname else 64
        pu = next((u for u in s.units if u[1] == pu_uid and u[5] is None and s.inloc(u, L)), None)
        assert pu is not None, f'no ground powerup {pu_uid} at {locname}'
        w = next((u for u in s.units if u[0] == p and u[1] in WORKERS and not any(o[5] is u for o in s.units)), None)
        assert w is not None, f'no free worker of P{p+1} to carry {pu_uid}'
        w[2], w[3] = pu[2], pu[3]
        pu[5] = w
        s._sync_carried()
    return f
def spawn(p, uid, locname, n):
    def f(s):
        x, y = s.center(s.lname[locname])
        for _ in range(n): s.units.append([p, uid, x, y, 0, None])
    return f
def kill(p, uid, locname=None, n=0):
    def f(s): s.kill(p, uid, s.lname[locname] if locname else 64, n)
    return f
def rescue(locname=None, p_src=7, p_dst=0):
    def f(s):
        L = s.lname[locname] if locname else 64
        for u in s.units:
            if u[0] == p_src and s.inloc(u, L): u[0] = p_dst
    return f
def prove(path, scenario, tmax=3600, verbose=False, rescue_at_start=False):
    """rescue_at_start=True: a rescuable (P8) unit standing beside the start units joins at second 1."""
    s = Sim(path)
    def _rescue(si):
        for u in si.units:
            if u[0] == 7: u[0] = 0
    scenario = ([at(1, "the rescuable unit beside the start units joins", _rescue)] if rescue_at_start else []) + list(scenario)
    r = s.run(scenario, tmax)
    if verbose: [print('   ', x) for x in s.log]
    ok = bool(r) and r[0] == 'VICTORY'
    print(f'TRIGSIM {path.split("/")[-1]}: {r}  ({len(s.trigs)} triggers, events {len(scenario)})')
    if not ok:
        [print('   ', x) for x in s.log[-25:]]
        raise SystemExit('TRIGSIM FAILED: victory did not fire')
    s.r = r; return s
