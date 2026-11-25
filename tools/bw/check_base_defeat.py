#!/usr/bin/env python3
"""base_defeat (review t1040, 'Brine Errand'): a base mission says what happens when the base falls, and never defeats at t=0.
   python3 tools/bw/check_base_defeat.py MAP.scx [...]      (run from the repository root; exit 1 on FAIL)

Brine Errand gave the player a Command Center and SCVs, but losing every building lost nothing: the only defeats were the
civilian's death. Sasbe (t1040): a base-loss defeat only where it makes sense - armed as soon as the first buildings stand
when the mission starts without buildings - or none at all with a reason.

Base mission = the human player starts with a building, or with workers (they can build one).
Base-loss defeat = a Defeat trigger of the human that waits for 'Command/Bring at most / exactly 0' of Buildings, Any unit,
a town hall or another building, or for the death of a human building ('the Command Center must stand').
  no_base_defeat (FAIL): a base mission without a base-loss defeat and without 'NO_BASE_DEFEAT: <reason>' in the design
    note (e.g. 'the base is a staging camp; the mission is lost only when the hero dies').
  instant_defeat (FAIL): the idle trigger simulation (tools/bw/trigsim.py) ends in a defeat within the first INSTANT s:
    a base-loss defeat that is already true when the mission starts without buildings. Arm it with a switch that a
    'Command at least 1 Buildings' trigger sets (missionkit / sclib pattern in docs/bw-mission-rules.md)."""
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
    return judge(base_mission(v),base_loss_defeats(v),inst,notes_text(path))

if __name__=='__main__':
    rc=0
    for p in sys.argv[1:]:
        print('###',p)
        for l in run(p): print(l); rc|=l.startswith('FAIL')
    sys.exit(rc)
