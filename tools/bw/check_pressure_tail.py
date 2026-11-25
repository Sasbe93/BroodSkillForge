#!/usr/bin/env python3
"""pressure_tail (review t1040, 'Brine Errand'): the pressure lasts until the mission can actually end.
   python3 tools/bw/check_pressure_tail.py MAP.scx [...]      (run from the repository root; exit 1 on FAIL)

Sasbe: 'after the 15 minutes not much happens any more ... up to then nicely demanding, then very boring'. Brine Errand
sent its last scripted wave at 912 s; the victory needed the player to walk the rescued civilian home, which takes as long
as it takes. Everything after the last wave was a dead tail.

Read from the map: the scripted waves (check_wave_variety.waves: enemy Create Unit triggers after the opening, timed by
their Elapsed Time condition or an idle trigger simulation) and the victory triggers.
  timed victory (the victory waits for Elapsed Time / a countdown): FAIL when it comes more than TAIL_MAX s after the last
    wave (the player waits out a quiet clock).
  objective victory (the player has to do something): the mission is unfinished until the player does it, however long
    that takes. Pressure must still exist then. OK when one of these holds:
      - an open-ended source: a preserved trigger that keeps creating enemy units (a campaign town AI does NOT count by
        itself: Brine Errand ran ZMEx with ten drones and two hatcheries, and Sasbe still met nothing after the last
        wave; whether and when a town script attacks cannot be read from the map),
      - every wave fires on the player's own progress (none is on a clock): the pressure follows the player,
      - the last timed wave comes at or after the slowest planned finish (the largest of the Normal / Easy / Hard minutes
        of TARGET_DURATION) minus TAIL_MAX s.
    FAIL otherwise ('the last wave comes at X s, but the slowest planned finish is Y s / the mission has no timer').
    One wave on the player's progress (Brine Errand: one wave when the civilian is freed) does not cover a clock that ran
    out long before: a slow player meets nothing between the last timed wave and that event.
Exemption: 'PRESSURE_TAIL_OK: <reason>' (e.g. a quiet epilogue walk that is the story, announced to the player, or a town
AI whose attacks you watched in a test run - say when they came).
TAIL_MAX is an uncalibrated guess (three minutes of nothing in a mission that was demanding before)."""
import sys,os,re,struct
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import path_tool as P
from mission_model import notes_text
import opening_review as O

def u32(b,o): return struct.unpack_from('<I',b,o)[0]
def u16(b,o): return struct.unpack_from('<H',b,o)[0]
TAIL_MAX=180

def ai_script(x): return x[20:24].decode('latin-1','replace')

def attacking_ai(v):
    """enemy campaign town AIs (<race><level>Cx / Ex, custom level scripts); reported, not counted as pressure"""
    out=[]
    for c,a,own in v.trigs:
        for x in a:
            if x[26] in (15,16) and set(v.grp(u32(x,16),own) if x[26]==16 else own)&v.enemy:
                sc=ai_script(x)
                if re.match(r'^[TZP][LMHI][CE]x$',sc) or sc[1:3]=='CU': out.append(sc)
    return out

def repeating_spawner(v):
    return [i for i,(c,a,own) in enumerate(v.trigs) if any(x[26]==3 for x in a)
            and any(x[26]==44 and set(v.grp(u32(x,16),own))&v.enemy and u16(x,24) not in (101,33) and u16(x,24)<228 for x in a)]

def victories(v,fired):
    """[(trigger, timed second or None)]"""
    out=[]
    for i,(c,a,own) in enumerate(v.trigs):
        if not own&v.hum and not any(p in v.hum for p in own): continue
        if not any(x[26]==1 for x in a): continue
        et=[u32(y,8) for y in c if y[15]==12 and y[14] in (0,10)]
        timed=bool(et) or any(y[15]==1 for y in c)
        player=any(y[15] in (2,3,4,5,15) for y in c) or any(y[15]==11 for y in c)
        t=max(et) if et else (fired.get(i) if timed else None)
        out.append((i,t if timed and not (player and not et) else None))
    return out

def easy_seconds(notes):
    m=re.search(r'^\s*TARGET_DURATION\s*:\s*([\d.]+)\s*(?:::\s*([^:\n]*))?',notes,re.M)
    if not m: return None,None
    normal=float(m.group(1))*60
    alt=[float(x)*60 for x in re.findall(r'(?:easy|hard)\s*([\d.]+)',m.group(2) or '',re.I)]
    return normal,max([normal]+alt)

def judge(W,vic,ai,rep,notes):
    timed=[w for w in W if w['t'] is not None]; event=[w for w in W if w['t'] is None]
    if not W: return ['OK   pressure_tail: no scripted waves (objective_paths / enemy_base_pressure judge the pressure)']
    last=max((w['t'] for w in timed),default=0)
    ok=[l for l in re.findall(r'PRESSURE_TAIL_OK\s*:\s*(.+)',notes) if len(l.split())>=4]
    def res(fail,msg):
        if fail and ai: msg+=f' (town AI {", ".join(sorted(set(ai)))} runs, but town AIs are not counted: PRESSURE_TAIL_OK if you saw it attack late in a test)'
        if fail and ok: return [f'OK   pressure_tail: {msg} - PRESSURE_TAIL_OK ({ok[0][:80]})']
        return [('FAIL ' if fail else 'OK   ')+'pressure_tail: '+msg]
    tv=[t for _i,t in vic if t is not None]
    if vic and len(tv)==len(vic):
        gap=min(tv)-last
        return res(gap>TAIL_MAX,f'timed victory at {min(tv):.0f} s, last wave at {last:.0f} s ({gap:.0f} s of nothing before the end, max {TAIL_MAX})')
    if rep: return res(False,f'a preserved trigger keeps creating enemy units (trigger {rep[0]}): pressure until the end')
    if event and not timed: return res(False,f'all {len(event)} wave(s) fire on the player\'s own progress: the pressure follows the player')
    normal,easy=easy_seconds(notes)
    if easy is None:
        return res(True,f'the last scripted wave comes at {last:.0f} s, the mission ends only when the player finishes the objective, and nothing attacks after that '
                   '(no repeating spawn; no TARGET_DURATION to compare with) - keep pressure until the victory can fire')
    return res(last<easy-TAIL_MAX,f'last scripted wave at {last:.0f} s, slowest planned finish (TARGET_DURATION, largest) {easy:.0f} s; after that nothing attacks while the objective is unfinished'
               +(' - keep pressure until the victory can fire: waves on the player\'s progress (e.g. when the escort starts), a repeating spawn until the victory' if last<easy-TAIL_MAX else ''))

def run(path):
    import check_wave_variety as CW
    v=P.MapView(path); notes=notes_text(path)
    _,fired,_=O.idle_run(path,3600)
    return judge(CW.waves(path,v),victories(v,fired),attacking_ai(v),repeating_spawner(v),notes)

if __name__=='__main__':
    rc=0
    for p in sys.argv[1:]:
        print('###',p)
        for l in run(p): print(l); rc|=l.startswith('FAIL')
    sys.exit(rc)
