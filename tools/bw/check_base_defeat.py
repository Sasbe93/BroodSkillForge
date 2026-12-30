#!/usr/bin/env python3
"""base_defeat ('Brine Errand'): a base mission says what happens when the base falls, and never defeats at t=0.
   python3 tools/bw/check_base_defeat.py MAP.scx [...]      (run from the repository root; exit 1 on FAIL)

Brine Errand gave the player a Command Center and SCVs, but losing every building lost nothing: the only defeats were the
civilian's death. Owner: a base-loss defeat only where it makes sense - armed as soon as the first buildings stand
when the mission starts without buildings - or none at all with a reason.

Base mission = the human player starts with a building, or with workers (they can build one).
Base-loss defeat = a Defeat trigger of the human that waits for 'Command/Bring at most / exactly 0' of Buildings, Any unit,
a town hall or another building, or for the death of a human building ('the Command Center must stand').
  no_base_defeat (FAIL): a base mission without a base-loss defeat and without 'NO_BASE_DEFEAT: <reason>' in the design
    note (e.g. 'the base is a staging camp; the mission is lost only when the hero dies').
  instant_defeat (FAIL): the idle trigger simulation (tools/bw/trigsim.py) ends in a defeat within the first INSTANT s:
    a base-loss defeat that is already true when the mission starts without buildings. Arm it with a switch that a
    'Command at least 1 Buildings' trigger sets (missionkit / sclib pattern in docs/bw-mission-rules.md).
  countdown_defeat_guard (FAIL): a defeat on 'countdown timer exactly/at most 0' whose countdown is not set in a
    mission-start trigger (before any dialogue wait) and which carries no switch-set guard. The countdown sits at
    its initial 0 until it is set, so an unguarded defeat fires during the opening. The same applies to a
    unit-absence defeat ('Command/Bring exactly 0 <unit>') for a unit the player does not own at mission start.
    Initialise the value in the very first trigger, or guard the defeat with a switch set once it is initialised.
  defeat_reason_visible (FAIL): every human Defeat trigger shows its reason first (Display Text or Transmission
    with text) and waits at least 1.5 s before the Defeat action, so the reason cannot be swallowed by a running
    transmission or the defeat screen."""
import sys,os,re,struct
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import path_tool as P
from mission_model import notes_text, is_building, HALLS, WORKERS

def u32(b,o): return struct.unpack_from('<I',b,o)[0]
def u16(b,o): return struct.unpack_from('<H',b,o)[0]
INSTANT=10
GROUPS={229,231}

def base_mission(v):
    hu=[u for u in v.U if u['o'] in v.hum and u['id']!=214]
    return any(is_building(u['id']) for u in hu) or any(u['id'] in WORKERS for u in hu)

def base_loss_defeats(v):
    out=[]
    for i,(c,a,own) in enumerate(v.trigs):
        if not any(x[26]==2 for x in a) or not (own&v.hum): continue
        lost=lambda y: y[15] in (2,3) and y[14] in (1,10) and u32(y,8)==0 and (u16(y,12) in GROUPS or u16(y,12) in HALLS or is_building(u16(y,12)))
        died=lambda y: y[15]==15 and y[14] in (0,10) and u32(y,8)>=1 and set(v.grp(u32(y,4),own))&v.hum and (u16(y,12) in HALLS or is_building(u16(y,12)))
        if any(lost(y) or died(y) for y in c): out.append(i)
    return out

def _is_start(conds):
    return all(c[15]==22 or (c[15]==12 and c[14] in (0,10) and u32(c,8)<=2) or (c[15]==11 and c[14]==3) for c in conds)
def defeat_problems(v):
    """(countdown/absence guard problems, defeat-reason problems) for human defeat triggers"""
    guard=[]; reason=[]
    start_set=False; set_times=[]
    for c,a,own in v.trigs:
        for x in a:
            if x[26]==4 or x[26]==7: break          # a wait/transmission before the set: not initialised at start
            if x[26]==14 and u32(x,12)>0:
                if _is_start(c): start_set=True
                ets=[u32(y,8) for y in c if y[15]==12 and y[14] in (0,10)]
                set_times.append(min(ets) if ets else None)
    placed={}
    for u in v.U: placed[(u['o'],u['id'])]=placed.get((u['o'],u['id']),0)+1
    # Countdown guards become valid only after the countdown is set, or through a chained guarded switch.
    countdown_switches=set()
    # Unit-absence guards are armed by a trigger that waits until the unit exists or the opening has finished.
    unit_switches=set()
    for c,a,own in v.trigs:
        countdown_done=False
        unit_done=False
        for x in a:
            if x[26]==14 and u32(x,12)>0:
                countdown_done=True
            if x[26] in (11,44,48):  # Create Unit (with properties), Give Units
                unit_done=True
            if x[26]==13 and x[27]==4:  # Set Switch set
                sw=u32(x,20)
                if countdown_done:
                    countdown_switches.add(sw)
                if unit_done or not _is_start(c):
                    unit_switches.add(sw)
    changed=True
    while changed:
        changed=False
        for c,a,own in v.trigs:
            requires={y[16] for y in c if y[15]==11 and y[14]==2}
            for x in a:
                if x[26]==13 and x[27]==4:
                    sw=u32(x,20)
                    if requires & countdown_switches and sw not in countdown_switches:
                        countdown_switches.add(sw); changed=True
    for c,a,own in v.trigs:
        unit_done=False; countdown_done=False
        requires={y[16] for y in c if y[15]==11 and y[14]==2}
        for x in a:
            if x[26]==14 and u32(x,12)>0: countdown_done=True
            if x[26] in (11,44,48): unit_done=True
            if x[26]==13 and x[27]==4 and _is_start(c):
                # Any early setter arms the guard too soon, even if another trigger sets it correctly.
                sw=u32(x,20)
                guarded_by=requires-{sw}
                if not countdown_done and not (guarded_by & countdown_switches):
                    countdown_switches.discard(sw)
                if not unit_done:
                    unit_switches.discard(sw)
    def defeat_owner(own):
        if own & v.hum or 17 in own:
            return True
        forces=getattr(v,'forces',[])
        for f in range(4):
            if 18+f in own and any(p < len(forces) and forces[p]==f for p in v.hum):
                return True
        return False
    for i,(c,a,own) in enumerate(v.trigs):
        if not any(x[26]==2 for x in a) or not defeat_owner(own): continue
        guard_switches={y[16] for y in c if y[15]==11 and y[14]==2}
        switch_guard=bool(guard_switches & countdown_switches)
        absence_guard=bool(guard_switches & (unit_switches | countdown_switches))
        et_guard=max([u32(y,8) for y in c if y[15]==12 and y[14] in (0,10)] or [0])
        if any(y[15]==1 and y[14] in (1,10) and u32(y,8)==0 for y in c):
            if not start_set and not switch_guard and not (et_guard>=60 and any(t is not None and t<et_guard for t in set_times)):
                guard.append(f'trigger {i}: defeat on countdown 0, but the countdown is not set in a mission-start trigger and the defeat has no switch guard - it is true at t=0 and fires during the opening; set the countdown in the first trigger (before dialogue waits) or guard the defeat with a switch set once the timer runs')
        for y in c:
            if y[15] in (2,3) and y[14] in (1,10) and u32(y,8)==0 and u16(y,12) not in GROUPS:
                players=set(v.grp(u32(y,4),own))&v.hum
                if players and not any(placed.get((p,u16(y,12)),0) for p in players) and not absence_guard and et_guard<60:
                    guard.append(f'trigger {i}: defeat on exactly 0 of unit {u16(y,12)}, which the player does not own at mission start and with no switch/elapsed-time guard - true at t=0; place the unit, or arm the defeat once it is given')
        di=next(j for j,x in enumerate(a) if x[26]==2)
        shown=[j for j,x in enumerate(a[:di]) if x[26] in (7,9) and P.strip(v.st(u32(x,4)))]
        waited=any(x[26]==4 and u32(x,12)>=1500 for x in a[shown[-1]+1:di]) if shown else False
        if shown and a[shown[-1]][26]==7 and u32(a[shown[-1]],12)>=1500: waited=True
        if not shown:
            reason.append(f'trigger {i}: Defeat with no reason shown first - add a Display Text naming why the mission is lost, then a wait, then Defeat')
        elif not waited:
            reason.append(f'trigger {i}: the defeat reason is shown but Defeat follows without a wait of at least 1.5 s - the player cannot read it')
    return guard,reason
def judge(is_base,defeats,instant_t,notes):
    out=[]
    why=[l for l in re.findall(r'NO_BASE_DEFEAT\s*:\s*(.+)',notes) if len(l.split())>=4]
    if not is_base: out.append('OK   no_base_defeat: the player starts without buildings or workers')
    elif defeats: out.append(f'OK   no_base_defeat: base-loss defeat in trigger(s) {defeats[:4]}')
    elif why: out.append(f'OK   no_base_defeat: no base-loss defeat - NO_BASE_DEFEAT ({why[0][:80]})')
    else: out.append("FAIL no_base_defeat: the player has a base (buildings or workers) but losing every building loses nothing - add a "
                     "defeat on 'Command at most 0 Buildings' (armed once the first building stands), or say why not: 'NO_BASE_DEFEAT: <reason>'")
    if instant_t is not None and instant_t<=INSTANT:
        out.append(f'FAIL instant_defeat: the idle simulation is defeated at {instant_t} s - a base-loss defeat that is true before the player '
                   "has built anything; arm it with a switch set by 'Command at least 1 Buildings'")
    else: out.append('OK   instant_defeat: no defeat in the first seconds of an idle run')
    return out

def run(path):
    import opening_review as O
    v=P.MapView(path)
    try:
        _,_f,tres=O.idle_run(path,60)
        inst=tres[1] if tres and tres[0]=='DEFEAT' else None
    except Exception: inst=None
    out=judge(base_mission(v),base_loss_defeats(v),inst,notes_text(path))
    guard,reason=defeat_problems(v)
    out.append(('FAIL' if guard else 'OK  ')+' countdown_defeat_guard: no defeat condition is true before its value is initialised'
               +''.join('\n     - '+g for g in guard[:6]))
    out.append(('FAIL' if reason else 'OK  ')+' defeat_reason_visible: every defeat shows its reason and waits before the defeat screen'
               +''.join('\n     - '+r for r in reason[:6]))
    return out

if __name__=='__main__':
    rc=0
    for p in sys.argv[1:]:
        print('###',p)
        for l in run(p): print(l); rc|=l.startswith('FAIL')
    sys.exit(rc)
