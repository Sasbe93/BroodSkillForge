#!/usr/bin/env python3
"""doodad_variety ('Brine Errand'): the dressing differs between areas, and wreckage needs a story reason.
   python3 tools/bw/check_doodad_variety.py MAP.scx [...]      (run from the repository root; exit 1 on FAIL)

Owner: 'the doodads were the same everywhere. Was it meant to be a battlefield, or why were so many destroyed Terran units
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
Brine Errand 0.69, Canopy Vein 0.67, Soot Vespers 0.54. All thresholds are uncalibrated guesses from these few maps.
  cluster_filler (FAIL): a large dense doodad cluster (connected within CLUSTER_LINK tiles, at least CLUSTER_MIN
    pieces, at least CLUSTER_DENSITY pieces per bounding-box tile) on otherwise empty ground (no unit or building
    within CLUSTER_ANCHOR tiles of its bounding box) with no design-note justification. Doodads are placed by
    place design (landmark, habitat, route dressing, ruin or battlefield storytelling), never scattered to
    satisfy a density quota; a density/coverage metric must not reward uniform scattering. Intentional dense
    dressing is declared in the map's own design note as
    'DOODAD_CLUSTER_WHY: <x,y> :: <forest|ruin|wreck site|habitat|landmark|route dressing> :: <reason>' with the
    cluster centre within CLUSTER_WHY_DIST tiles and a concrete reason; an unrelated note never exempts it."""
import sys,os,re,math,json,struct,itertools,collections
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import path_tool as P
from mission_model import notes_text
from check_wave_variety import doodads,tileset,doodad_cats

REGION=32; MIN_REGION=8
SAME_MAX=0.55
DOMINANT_MAX=0.50
WRECK_SHARE=0.15; WRECK_MAX=20
CLUSTER_LINK=2.0; CLUSTER_MIN=18; CLUSTER_DENSITY=0.30; CLUSTER_ANCHOR=4; CLUSTER_WHY_DIST=8
CLUSTER_KINDS=('forest','ruin','wreck','habitat','landmark','route','garden','grove','field','cemetery','battlefield')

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

def clusters(D):
    """connected doodad groups (linkage CLUSTER_LINK tiles); each: dict(n, bbox, centre, density)"""
    pts=[(float(x),float(y)) for _,x,y in D]; seen=[False]*len(pts); out=[]
    for i,p in enumerate(pts):
        if seen[i]: continue
        stack=[i]; seen[i]=True; comp=[]
        while stack:
            j=stack.pop(); comp.append(pts[j])
            for k,q in enumerate(pts):
                if not seen[k] and max(abs(q[0]-pts[j][0]),abs(q[1]-pts[j][1]))<=CLUSTER_LINK:
                    seen[k]=True; stack.append(k)
        xs=[c[0] for c in comp]; ys=[c[1] for c in comp]
        bbox=(min(xs),min(ys),max(xs),max(ys)); area=max(1.0,(bbox[2]-bbox[0]+1)*(bbox[3]-bbox[1]+1))
        out.append(dict(n=len(comp),bbox=bbox,centre=((bbox[0]+bbox[2])/2,(bbox[1]+bbox[3])/2),density=len(comp)/area))
    return out

def cluster_filler(D,notes,anchors=()):
    """large dense clusters on empty ground need a DOODAD_CLUSTER_WHY line in the map's own design note"""
    whys=[]
    for m in re.finditer(r'^\s*DOODAD_CLUSTER_WHY\s*:\s*(\d+)\s*,\s*(\d+)\s*::\s*([^:\n]+)::\s*(.+)$',notes or '',re.M):
        kind,reason=m.group(3).strip().lower(),m.group(4).strip()
        if any(k in kind for k in CLUSTER_KINDS) and len(reason.split())>=6:
            whys.append((int(m.group(1)),int(m.group(2)),kind,reason))
    bad=[]; justified=[]
    for c in clusters(D):
        if c['n']<CLUSTER_MIN or c['density']<CLUSTER_DENSITY: continue
        x0,y0,x1,y1=c['bbox']
        if any(x0-CLUSTER_ANCHOR<=ax<=x1+CLUSTER_ANCHOR and y0-CLUSTER_ANCHOR<=ay<=y1+CLUSTER_ANCHOR for ax,ay in anchors):
            continue  # dressing around a camp, base or scene: a designed place, not empty ground
        cx,cy=c['centre']
        w=next((w for w in whys if abs(w[0]-cx)<=CLUSTER_WHY_DIST and abs(w[1]-cy)<=CLUSTER_WHY_DIST),None)
        (justified if w else bad).append((c,w))
    if bad:
        desc=', '.join(f"{c['n']} doodads at {c['centre'][0]:.0f},{c['centre'][1]:.0f} (density {c['density']:.2f}/tile)" for c,_ in bad)
        return [f'FAIL cluster_filler: large dense doodad cluster(s) on otherwise empty ground: {desc} - doodads follow '
                'place design (landmark, habitat, route dressing, ruin/battlefield storytelling), not a density quota; '
                'remove or redesign the cluster, or declare intentional dense dressing in this map\'s design note as '
                "'DOODAD_CLUSTER_WHY: <x,y> :: <forest|ruin|wreck site|habitat|landmark|route dressing> :: <reason>'"]
    if justified:
        return ['OK   cluster_filler: '+', '.join(f"{c['n']} doodads at {c['centre'][0]:.0f},{c['centre'][1]:.0f} declared as {w[2]}" for c,w in justified)]
    return ['OK   cluster_filler: no large dense doodad cluster on empty ground']

def judge(D,cats,notes,anchors=()):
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
    out+=cluster_filler(D,notes,anchors)
    return out

def run(path):
    v=P.MapView(path)
    anchors=[(u['x']/32,u['y']/32) for u in v.U if u['id'] not in (101,214,176,177,178,188)]
    return judge(doodads(v),doodad_cats().get(tileset(v),{}),notes_text(path),anchors)

if __name__=='__main__':
    rc=0
    for p in sys.argv[1:]:
        print('###',p)
        for l in run(p): print(l); rc|=l.startswith('FAIL')
    sys.exit(rc)
