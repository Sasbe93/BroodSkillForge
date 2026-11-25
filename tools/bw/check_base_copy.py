#!/usr/bin/env python3
"""base_copy (review t1040): enemy bases are built for this map, not pasted from an example or an earlier map.
   python3 tools/bw/check_base_copy.py MAP.scx [--against DIR_OR_MAP ...]      (run from the repository root; exit 1 on FAIL)

Brine Errand's east Zerg base (hatchery at 106,41.5, creep colonies at 102,46 and 110,46, pool at 112.5,43, town location
'AI Town P2 104,40' = 92,32-116,52) is the same base, tile for tile, as in the agent's previous map Soot Vespers.

A base = an enemy town hall plus the enemy buildings within BASE_R tiles; its signature = the set of (dx, dy, unit) of those
buildings relative to the hall (half-tile rounding). Compared against: every other .scx under output/ (examples and the agent's earlier outputs), any examples/ folder,
earlier missions of the same series (`M1..M<n-1>` in the same folder), and any `--against` paths (never arbitrary
neighbour folders on disk).
FAIL: a base shares at least MIN_COMMON buildings (same unit at the same offset from its hall) with a base of another map and
those make up CONTAIN or more of the smaller base - wherever it stands (Brine Errand's west base sits 4 tiles left of Soot
Vespers' and lacks two of its buildings: 5 of 5 identical; the east base: 4 of 5).
Exemption: 'BASE_COPY_OK: <map> :: <reason>' (a sequel mission returning to the same base on purpose, told in the story).
Thresholds are uncalibrated guesses."""
import sys,os,re,glob,math
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import path_tool as P
from mission_model import notes_text, is_building, HALLS

BASE_R=14; MIN_COMMON=4; CONTAIN=0.8
ROOT=os.path.abspath(os.path.join(HERE,'..','..'))
_CACHE={}

def bases(path):
    if path in _CACHE: return _CACHE[path]
    try: v=P.MapView(path)
    except Exception: _CACHE[path]=[]; return []
    out=[]
    halls=[u for u in v.U if u['o'] in v.enemy and u['id'] in HALLS]
    for h in halls:
        hx,hy=h['x']/32,h['y']/32
        sig=frozenset((round((u['x']/32-hx)*2)/2,round((u['y']/32-hy)*2)/2,u['id']) for u in v.U
                      if u['o']==h['o'] and is_building(u['id']) and u['id']!=214 and math.hypot(u['x']/32-hx,u['y']/32-hy)<=BASE_R)
        out.append(((hx,hy),sig))
    _CACHE[path]=out; return out

def candidates(path,extra=()):
    import check_start_setup as CS
    me=os.path.realpath(path); out=set()
    for base in (os.path.join(ROOT,'output'), os.path.join(ROOT,'examples')):
        if os.path.isdir(base):
            for f in glob.glob(os.path.join(base,'**','*.scx'),recursive=True): out.add(os.path.realpath(f))
    for f in CS.previous_missions(me, 20): out.add(os.path.realpath(f))
    for e in extra:
        out|={os.path.realpath(f) for f in (glob.glob(os.path.join(e,'**','*.scx'),recursive=True) if os.path.isdir(e) else [e])}
    out.discard(me)
    return sorted(out)

def compare(mine,theirs):
    hits=[]
    for (p1,s1) in mine:
        for (p2,s2) in theirs:
            com=len(s1&s2)
            if com>=MIN_COMMON and com/min(len(s1),len(s2))>=CONTAIN: hits.append((p1,p2,com/min(len(s1),len(s2)),len(s1)))
    return hits

def judge(path,others,notes):
    mine=bases(path); F=[]
    ok=[l for l in re.findall(r'BASE_COPY_OK\s*:\s*(.+)',notes) if len(l.split('::')[-1].split())>=4]
    for o in others:
        for p1,p2,j,n in compare(mine,bases(o)):
            nm=os.path.basename(o)
            if any(nm.lower() in l.lower() or os.path.basename(os.path.dirname(o)).lower() in l.lower() for l in ok): continue
            F.append(f'enemy base at {p1[0]:.1f},{p1[1]:.1f} ({n} buildings) = base at {p2[0]:.1f},{p2[1]:.1f} in {os.path.relpath(o)} ({j:.0%} identical)')
    if not mine: return ['OK   base_copy: no enemy town hall']
    if F: return ['FAIL base_copy: '+'; '.join(F[:4])+(f' ... {len(F)} total' if len(F)>4 else '')+" - build this map's bases for its terrain and story (or 'BASE_COPY_OK: <map> :: <reason>')"]
    return [f'OK   base_copy: {len(mine)} enemy base(s), none copied from {len(others)} other map(s)']

def run(path,extra=()):
    return judge(path,candidates(path,extra),notes_text(path))

if __name__=='__main__':
    a=sys.argv[1:]; extra=[]
    while '--against' in a:
        i=a.index('--against'); extra.append(a[i+1]); del a[i:i+2]
    rc=0
    for p in a:
        print('###',p)
        for l in run(p,extra): print(l); rc|=l.startswith('FAIL')
    sys.exit(rc)
