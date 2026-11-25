#!/usr/bin/env python3
"""points_of_interest (review t1040, 'Brine Errand'): there is something to find all over the map, not only on the
objective route. python3 tools/bw/check_points_of_interest.py MAP.scx [...]   (run from the repository root; exit 1 on FAIL)

Sasbe: 'apart from the two Zerg bases and the person to rescue there was not much to discover.'

Points of interest (POIs) read from the map: every unit not owned by a human player (enemy bases, guard packs, neutral
or rescuable units, resources, power-ups, special buildings; not critters, start locations or Map Revealers), human units
placed more than 20 tiles from the start (a stranded squad), and the locations the triggers wait for (Bring / Command
conditions: objectives, side objectives, scenes). POIs within SITE_R tiles of each other are one site.
  empty_regions (FAIL): the map is cut into REGION x REGION tile areas; an area with at least a third walkable ground and
    no site is empty. More than EMPTY_SHARE of the walkable areas empty = FAIL. Put something there (a ruin with a
    cache, a side objective, a guarded expansion, an ambush, a lore scene) or shrink the map.
  empty_plateaus (FAIL): a raised plateau (one connected level-1+ area of at least PLATEAU_MIN walkable tiles, not the
    player's start) with no POI on it: the player climbs up and finds nothing.
Exemption: 'EMPTY_AREA_OK: <area> :: <reason>' (e.g. an open plain that is the battlefield of the waves).
Thresholds are uncalibrated guesses from Brine Errand (5 of 12 areas empty), Canopy Vein (6 of 12) and Soot
Vespers (8 of 12) (see docs/bw-mission-rules.md)."""
import sys,os,re,math,struct,collections
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import path_tool as P
from mission_model import notes_text
from check_ranked_bw import walkgrid

def u32(b,o): return struct.unpack_from('<I',b,o)[0]
def u16(b,o): return struct.unpack_from('<H',b,o)[0]
REGION=32; SITE_R=8; EMPTY_SHARE=0.40; PLATEAU_MIN=150
SKIP={214,101,89,90,93,94,95,96,33}
STRAY=20

def pois(v):
    out=[]
    for u in v.U:
        if u['id'] in SKIP: continue
        x,y=u['x']/32,u['y']/32
        if u['o'] in v.hum:
            if math.hypot(x-v.start[0],y-v.start[1])>STRAY: out.append((x,y,'stray '+P.uname(u['id'])))
            continue
        out.append((x,y,P.uname(u['id'])))
    for c,a,own in v.trigs:
        for y in c:
            if y[15] in (2,3) and u32(y,0) and not v.whole(u32(y,0)):
                c0=v.lcenter(u32(y,0))
                if c0: out.append((c0[0],c0[1],'location '+v.lname(u32(y,0))))
    return out

def components(W,H,mask):
    seen=[[False]*W for _ in range(H)]; comps=[]
    for y in range(H):
        for x in range(W):
            if mask[y][x] and not seen[y][x]:
                q=[(x,y)]; seen[y][x]=True; cells=[]
                while q:
                    a,b=q.pop(); cells.append((a,b))
                    for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                        X,Y=a+dx,b+dy
                        if 0<=X<W and 0<=Y<H and mask[Y][X] and not seen[Y][X]: seen[Y][X]=True; q.append((X,Y))
                comps.append(cells)
    return comps

def sites(PO):
    out=[]
    for x,y,n in PO:
        for t in out:
            if math.hypot(t[0]-x,t[1]-y)<=SITE_R: t[2].append(n); break
        else: out.append([x,y,[n]])
    return out

def _centre(c): return (sum(a for a,_ in c)/len(c),sum(b for _,b in c)/len(c))

def judge(W,H,wk,lvl,PO,notes,start=None):
    S=sites(PO); regs=[]; empty=[]
    for ry in range(0,H,REGION):
        for rx in range(0,W,REGION):
            wt=sum(1 for y in range(ry,min(H,ry+REGION)) for x in range(rx,min(W,rx+REGION)) if wk[y][x])
            if wt<REGION*REGION/3: continue
            regs.append((rx,ry))
            if not any(rx<=t[0]<rx+REGION and ry<=t[1]<ry+REGION for t in S): empty.append((rx,ry))
    high=[[wk[y][x] and lvl[y][x]>0 for x in range(W)] for y in range(H)]
    plats=[c for c in components(W,H,high) if len(c)>=PLATEAU_MIN]
    bare=[c for c in plats if not any((int(x),int(y)) in set(c) for x,y,_ in PO)]
    if start: bare=[c for c in bare if not any(abs(a-start[0])<=2 and abs(b-start[1])<=2 for a,b in c)]
    ok=[l for l in re.findall(r'EMPTY_AREA_OK\s*:\s*(.+)',notes) if len(l.split('::')[-1].split())>=4]
    share=len(empty)/max(1,len(regs))
    head=f'empty_regions: {len(S)} sites of interest; {len(empty)} of {len(regs)} walkable {REGION}x{REGION} areas have none ({share:.0%}, max {EMPTY_SHARE:.0%})'
    out=[]
    if share<=EMPTY_SHARE: out.append('OK   '+head)
    elif ok: out.append(f'OK   {head} - EMPTY_AREA_OK ({ok[0][:80]})')
    else: out.append('FAIL '+head+': empty areas at '+', '.join(f'{x}-{x+REGION},{y}-{y+REGION}' for x,y in empty)
                     +' - put something to find there (a cache, a side objective, a guarded expansion, an ambush, a lore scene) or shrink the map')
    if bare and not ok: out.append('FAIL empty_plateaus: '+', '.join(f'plateau of {len(c)} tiles at {_centre(c)[0]:.0f},{_centre(c)[1]:.0f}' for c in bare[:5])+' has nothing on it - the player climbs up and finds nothing')
    else: out.append(f'OK   empty_plateaus: {len(plats)} plateau(s) of {PLATEAU_MIN}+ tiles, none empty'+(' (EMPTY_AREA_OK)' if bare else ''))
    return out

def run(path):
    v=P.MapView(path)
    W,H,wk,lvl=walkgrid(v.S)
    return judge(W,H,wk,lvl,pois(v),notes_text(path),v.start)

if __name__=='__main__':
    rc=0
    for p in sys.argv[1:]:
        print('###',p)
        for l in run(p): print(l); rc|=l.startswith('FAIL')
    sys.exit(rc)
