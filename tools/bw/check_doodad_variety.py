#!/usr/bin/env python3
"""doodad_variety (review t1040, 'Brine Errand'): the dressing differs between areas, and wreckage needs a story reason.
   python3 tools/bw/check_doodad_variety.py MAP.scx [...]      (run from the repository root; exit 1 on FAIL)

Sasbe: 'the doodads were the same everywhere. Was it meant to be a battlefield, or why were so many destroyed Terran units
shown?' Brine Errand: 420 doodads of 23 types scattered evenly over the whole map, 42 % of them wrecks, bones and scrap.
The global type count of the quality metric (distinct_doodad_types) cannot see this.

The map is cut into REGION x REGION tile areas; areas with at least MIN_REGION doodads are compared.
  region_sameness (FAIL): the mean cosine similarity of the areas' doodad-id mixes is above SAME_MAX: every area is
    dressed with the same mix, so nothing tells one place from another. Give areas their own dressing (a ruined
    district, a rock field, a quiet plateau), e.g. missionkit.dress(themes=True).
  region_dominant (FAIL): one doodad id makes up more than DOMINANT_MAX of an area with at least 10 doodads (a pasted
    carpet of the same rock).
  wreckage_reason (FAIL): wrecks, destroyed vehicles and scrap (data/bw/doodad_categories.json 'wreckage') make up more
    than WRECK_SHARE of the doodads or more than WRECK_MAX pieces, and the design note has no
    'WRECKAGE_WHY: <what battle or crash left them, and where the player sees that in the story>' line.
    Bones ('remains') are reported, not capped: they are natural in jungle and badlands.
Calibration: ladder reference maps (refmaps/bw/set) region sameness 0.33-0.40, the repo examples 0.39-0.53,
Brine Errand 0.69, Canopy Vein 0.67, Soot Vespers 0.54. All thresholds are uncalibrated guesses from these few maps."""
import sys,os,re,math,json,struct,itertools,collections
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import path_tool as P
from mission_model import notes_text
from check_wave_variety import doodads,tileset,doodad_cats

REGION=32; MIN_REGION=8
SAME_MAX=0.55
DOMINANT_MAX=0.50
WRECK_SHARE=0.15; WRECK_MAX=20

def _cos(a,b):
    k=set(a)|set(b); n=sum(a[x]*b[x] for x in k)
    return n/math.sqrt(sum(v*v for v in a.values())*sum(v*v for v in b.values()))

def measure(D):
    reg=collections.defaultdict(collections.Counter)
    for d,x,y in D: reg[(int(x)//REGION,int(y)//REGION)][d]+=1
    R={k:c for k,c in reg.items() if sum(c.values())>=MIN_REGION}
    cs=[_cos(a,b) for a,b in itertools.combinations(R.values(),2)]
    same=sum(cs)/len(cs) if cs else 0.0
    dom=[(k,c.most_common(1)[0][0],c.most_common(1)[0][1]/sum(c.values())) for k,c in R.items() if sum(c.values())>=10]
    return R,same,dom

def judge(D,cats,notes):
    out=[]
    R,same,dom=measure(D)
    if len(R)<3: out.append(f'OK   region_sameness: only {len(R)} area(s) with {MIN_REGION}+ doodads')
    else:
        msg=f'region_sameness: mean similarity of the doodad mix between {len(R)} areas = {same:.2f} (max {SAME_MAX})'
        out.append(('FAIL ' if same>SAME_MAX else 'OK   ')+msg+(' - every area has the same dressing; give areas their own look (missionkit.dress(themes=True) or hand-placed groups)' if same>SAME_MAX else ''))
    bad=[d for d in dom if d[2]>DOMINANT_MAX]
    out.append(('FAIL ' if bad else 'OK   ')+'region_dominant: '+(', '.join(f'area {k[0]*REGION},{k[1]*REGION}: doodad {i} is {s:.0%}' for k,i,s in bad)+f' (max {DOMINANT_MAX:.0%})' if bad
               else f'no area is a carpet of one doodad (max share {max([d[2] for d in dom],default=0):.0%})'))
    wr=set(cats.get('wreckage',[])); rm=set(cats.get('remains',[]))
    nw=sum(1 for d,_,_ in D if d in wr); nr=sum(1 for d,_,_ in D if d in rm); n=max(1,len(D))
    why=[l for l in re.findall(r'^\s*WRECKAGE_WHY\s*:\s*(.+)$',notes,re.M) if len(l.split())>=6]
    over=nw>WRECK_MAX or nw/n>WRECK_SHARE
    head=f'wreckage_reason: {nw} wreck/scrap doodads ({nw/n:.0%} of {len(D)}), {nr} bones'
    if not over: out.append('OK   '+head)
    elif why: out.append(f'OK   {head} - WRECKAGE_WHY ({why[0][:80]})')
    else: out.append('FAIL '+head+f' (max {WRECK_SHARE:.0%} or {WRECK_MAX} without a reason) - the map looks like a battlefield; '
                     "say which battle or crash left the wrecks and where the story shows it ('WRECKAGE_WHY: ...'), or dress it with "
                     'rocks, plants and ruins (missionkit.dress keeps wreckage out unless wreckage=True)')
    return out

def run(path):
    v=P.MapView(path)
    return judge(doodads(v),doodad_cats().get(tileset(v),{}),notes_text(path))

if __name__=='__main__':
    rc=0
    for p in sys.argv[1:]:
        print('###',p)
        for l in run(p): print(l); rc|=l.startswith('FAIL')
    sys.exit(rc)
