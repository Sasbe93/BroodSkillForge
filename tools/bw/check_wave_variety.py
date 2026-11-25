#!/usr/bin/env python3
"""wave_variety (predelivery check 58): scripted enemy waves vary and escalate; copies do not count as content.
   python3 tools/bw/check_wave_variety.py MAP.scx [...]      (run from the repository root; exit 1 on FAIL)

Review map t1031 ('Canopy Vein'): 34 identical wave triggers (the same 4 Marines, 3 Firebats and 2 Medics, alternating
two spawn points for the whole mission) lifted the trigger, spawn and order counts of the quality metric to the band
floor. A player meets the same wave for twenty minutes.

Waves are the Create Unit actions for enemy computer players outside the opening (second > 5), grouped by their Elapsed Time
condition or the second they fire in an idle trigger simulation (tools/bw/trigsim.py; triggers that need an event
are one wave each; the same wave gated on another state of its building counts once). With 5
or more waves the check FAILs when
  - fewer than 3 distinct compositions exist (unit types and counts; the spawn point does not make a wave new), or
  - the waves do not escalate: the last third is neither larger on average than the first third nor brings unit
    types the first third did not have.
Exemption: 'WAVE_VARIETY_OK: <reason>' in the design note (e.g. a fixed garrison relief that is the story).
Waves after a hard victory (opening_review.dead_triggers) do not count.
spawn_source (t1036): a wave that spawns closer than 30 tiles to the player's start units with no enemy building
within 8 tiles and no transport created with it WARNs, two or more FAIL ('SPAWN_SOURCE_OK: <location> :: <reason>').
spawn_visible (t1040, anywhere on the map): every wave spawn location needs a source the player can see and understand:
an enemy or neutral building within 8 tiles (nest, gate, hatchery), a cave / hole / crater / tunnel / floor-hatch doodad
(data/bw/doodad_categories.json 'spawn_source') or a special door/hatch unit within 6 tiles, the map edge within 4 tiles,
or a transport created with the wave (an ambush sprung by a Bring condition of the player is no wave). The design note names it: 'WAVE_SOURCE: <location> :: <building|cave|edge|transport>
:: <what the player sees>', and the named kind must be found there. FAIL: a spawn with no visible source (Brine Errand:
'North Gate' and 'East Gate' were empty desert); FAIL: a WAVE_SOURCE kind that is not there; WARN: no WAVE_SOURCE line.
nest_waves (t1040): a wave that spawns within 16 tiles of an enemy town hall comes from that nest in the player's eyes,
so killing the nest must stop or weaken those waves (a 'Command/Bring <building>' gate, also through switches).
FAIL otherwise, unless 'NEST_WAVES_OK: <location> :: <reason>'. Thresholds are uncalibrated guesses."""
import sys,os,re,math,struct,collections
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); sys.path.insert(0,os.path.join(HERE,'..','lib','bw'))
import path_tool as P
from mission_model import notes_text
import opening_review as O

def u32(b,o): return struct.unpack_from('<I',b,o)[0]
def u16(b,o): return struct.unpack_from('<H',b,o)[0]

def waves(path,v=None,secs=3600):
    v=v or P.MapView(path)
    _,fired,_=O.idle_run(path,secs)
    _tv,dead=O.dead_triggers(path,v)          # waves after a hard victory never come (review t1036)
    per=[]
    for i,(c,a,own) in enumerate(v.trigs):
        if i in dead: continue
        comp=collections.Counter(); srcs=set()
        for x in a:
            if x[26]!=44: continue
            uid=u16(x,24)
            if uid in (101,33) or uid>=228: continue
            if set(v.grp(u32(x,16),own))&v.enemy: comp[uid]+=x[27] or 1; srcs.add(u32(x,0))
        if not comp: continue
        et=[u32(y,8) for y in c if y[15]==12 and y[14] in (0,10)]
        t=max(et) if et else fired.get(i)        # alternatives gated on a morph chain (T_each) share the Elapsed Time
        start=all(y[15]==22 or (y[15]==12 and u32(y,8)<=5) for y in c)
        if (t is not None and t<=5) or (t is None and start): continue
        per.append((t,i,comp,frozenset(srcs)))
    timed=sorted([p for p in per if p[0] is not None],key=lambda p:(p[0],p[1])); untimed=[p for p in per if p[0] is None]
    out=[]
    for t,i,comp,srcs in timed:
        key=(srcs,tuple(sorted(comp.items())))
        if out and t-out[-1]['t']<=5:
            if key in out[-1]['keys']: continue           # the same wave for another state of its building (alternative)
            out[-1]['comp']+=comp; out[-1]['trigs'].append(i); out[-1]['keys'].add(key)
        else: out.append({'t':t,'comp':collections.Counter(comp),'trigs':[i],'keys':{key}})
    known=set().union(*[w['keys'] for w in out]) if out else set()
    for t,i,comp,srcs in sorted(untimed,key=lambda p:p[1]):
        key=(srcs,tuple(sorted(comp.items())))
        if key in known: continue                         # an alternative of a timed wave (switch-gated, never idle-fired)
        known.add(key); out.append({'t':None,'comp':collections.Counter(comp),'trigs':[i],'keys':{key}})
    return out

def run(path):
    v=P.MapView(path)
    notes=notes_text(path)
    return judge(waves(path,v),notes)+spawn_source(v,path,notes)+spawn_visible(v,path,notes)+nest_waves(v,path,notes)

SPAWN_MIN=30          # tiles from the player's start units/buildings
SOURCE_R=8            # tiles: an enemy building (hatchery, gate, nydus, ...) near the spawn explains it
DROPS={11,69,42}      # Dropship, Shuttle, Overlord created with the wave: a drop

def spawn_source(v,path,notes):
    """review t1036: waves appeared out of thin air a few screens from the player's front. A wave that spawns
    closer than SPAWN_MIN tiles to the player's start units, with no enemy building within SOURCE_R tiles of the spawn
    and no transport created with it, WARNs; two or more such waves FAIL. 'SPAWN_SOURCE_OK: <location> :: <reason>'."""
    import mission_model as MM
    _tv,dead=O.dead_triggers(path,v)
    front=[(u['x']/32,u['y']/32) for u in v.U if u['o'] in v.hum and u['id'] not in (214,)]
    if not front: return []
    blds=[(u['x']/32,u['y']/32) for u in v.U if u['o'] in v.enemy and MM.is_building(u['id'])]
    bad={}
    for i,(c,a,own) in enumerate(v.trigs):
        if i in dead: continue
        if all(y[15]==22 or (y[15]==12 and u32(y,8)<=5) for y in c): continue     # opening placement
        ids=[u16(x,24) for x in a if x[26]==44 and set(v.grp(u32(x,16),own))&v.enemy]
        if not ids or set(ids)&DROPS: continue
        for x in a:
            if x[26]!=44 or not set(v.grp(u32(x,16),own))&v.enemy: continue
            c0=v.lcenter(u32(x,0))
            if not c0: continue
            d=min(math.hypot(c0[0]-f[0],c0[1]-f[1]) for f in front)
            if d>=SPAWN_MIN or any(math.hypot(c0[0]-b[0],c0[1]-b[1])<=SOURCE_R for b in blds): continue
            bad.setdefault(v.lname(u32(x,0)),[d,0]); bad[v.lname(u32(x,0))][1]+=1
    ok=[l for l in re.findall(r'SPAWN_SOURCE_OK\s*:\s*(.+)',notes) if len(l.split('::')[-1].split())>=4]
    bad={k:x for k,x in bad.items() if not any(k.lower() in l.lower() for l in ok)}
    if not bad: return [f'OK   spawn_source: no wave appears out of nowhere within {SPAWN_MIN} tiles of the player']
    n=sum(x[1] for x in bad.values())
    msg=(f"spawn_source: {n} wave spawn(s) appear out of nowhere within {SPAWN_MIN} tiles of the player's start units with no enemy "
         f"building (hatchery, gate, nydus) within {SOURCE_R} tiles and no transport: "+', '.join(f"'{k}' ({x[0]:.0f} tiles, {x[1]}x)" for k,x in bad.items())
         +" - spawn at an enemy base, a nydus or the map edge, or drop them; or explain 'SPAWN_SOURCE_OK: <location> :: <reason>'")
    return [('FAIL ' if n>=2 else 'WARN ')+msg]

CLUSTER_L1=2          # waves with the same unit types whose counts differ by at most 2 units in total are 'the same wave'
CLUSTER_SHARE=5       # need at least max(3, waves / CLUSTER_SHARE) such clusters (uncalibrated, review t1040)

def clusters(W):
    """group near-identical compositions: same unit-type set and L1 distance of the counts <= CLUSTER_L1 to the cluster's first wave"""
    C=[]
    for w in W:
        for c in C:
            r=c[0]['comp']
            if set(r)==set(w['comp']) and sum(abs(r[u]-w['comp'][u]) for u in r)<=CLUSTER_L1: c.append(w); break
        else: C.append([w])
    return C

SRC_DOODAD_R=6       # tiles: a cave/hole doodad this close explains a spawn
EDGE_R=4             # tiles from the map border: units walk in from off the map
NEST_R=16            # tiles: a spawn this close to an enemy town hall reads as 'from that nest'
SOURCE_UNITS={201,204,205,206,207,208}   # Overmind Cocoon, Floor Hatch, (Right) Upper Level Door, (Right) Pit Door
KINDS=('building','cave','edge','transport')

def doodad_cats():
    import json
    return json.load(open(os.path.join(HERE,'..','..','data','bw','doodad_categories.json')))['tilesets']

def tileset(v):
    names=['badlands','platform','install','ashworld','jungle','desert','ice','twilight']
    return names[struct.unpack('<H',v.S['ERA '][:2])[0]&7]

def doodads(v):
    """[(doodad id, x tile, y tile)] of placed tile doodads (DD2)"""
    d=v.S.get('DD2 ',b''); return [(u16(d,i),u16(d,i+2)/32,u16(d,i+4)/32) for i in range(0,len(d)-7,8)]

def wave_spawns(v,path):
    """[(trigger, location id, (x,y) centre, has transport)] of enemy creations outside the opening (one per trigger and location)"""
    _tv,dead=O.dead_triggers(path,v); out=[]
    for i,(c,a,own) in enumerate(v.trigs):
        if i in dead or all(y[15]==22 or (y[15]==12 and u32(y,8)<=5) for y in c): continue
        if any(y[15]==3 and set(v.grp(u32(y,4),own))&v.hum for y in c): continue    # an ambush sprung by the player, not a wave
        cr=[x for x in a if x[26]==44 and set(v.grp(u32(x,16),own))&v.enemy and u16(x,24) not in (101,33) and u16(x,24)<228]
        drop=any(u16(x,24) in DROPS for x in cr)
        for loc in sorted({u32(x,0) for x in cr}):
            c0=v.lcenter(loc)
            if c0 and not v.whole(loc): out.append((i,loc,c0,drop))
    return out

def sources_at(v,c0,drop,cats):
    import mission_model as MM
    found=set()
    if drop: found.add('transport')
    if any(u['o'] not in v.hum and (MM.is_building(u['id']) and u['id']!=214) and math.hypot(u['x']/32-c0[0],u['y']/32-c0[1])<=SOURCE_R for u in v.U): found.add('building')
    if any(u['id'] in SOURCE_UNITS and math.hypot(u['x']/32-c0[0],u['y']/32-c0[1])<=SRC_DOODAD_R for u in v.U): found.add('cave')
    src=set(cats.get(tileset(v),{}).get('spawn_source',[]))
    if any(d in src and math.hypot(x-c0[0],y-c0[1])<=SRC_DOODAD_R for d,x,y in doodads(v)): found.add('cave')
    if min(c0[0],c0[1],v.W-c0[0],v.H-c0[1])<=EDGE_R: found.add('edge')
    return found

def spawn_visible(v,path,notes):
    sp=wave_spawns(v,path)
    if not sp: return ['OK   spawn_visible: no scripted wave spawns']
    cats=doodad_cats(); per={}
    for i,loc,c0,drop in sp:
        e=per.setdefault(v.lname(loc),{'n':0,'found':set(),'c':c0}); e['n']+=1; e['found']|=sources_at(v,c0,drop,cats)
    decl={}
    for l in re.findall(r'^\s*WAVE_SOURCE\s*:\s*(.+)$',notes,re.M):
        parts=[x.strip() for x in l.split('::')]
        if len(parts)>=3 and len(parts[2].split())>=3: decl[parts[0].lower()]=parts[1].lower()
    ok=[l for l in re.findall(r'SPAWN_SOURCE_OK\s*:\s*(.+)',notes) if len(l.split('::')[-1].split())>=4]
    F=[];W=[]
    for name,e in per.items():
        if any(name.lower() in l.lower() for l in ok): continue
        if not e['found']:
            F.append(f"'{name}' ({e['n']} wave trigger(s), at {e['c'][0]:.0f},{e['c'][1]:.0f}): no building, cave/hole doodad, map edge or transport there - the units appear out of empty ground"); continue
        k=decl.get(name.lower())
        if k is None: W.append(f"'{name}' (source found: {', '.join(sorted(e['found']))}) has no 'WAVE_SOURCE: {name} :: <kind> :: <what the player sees>' line")
        elif not any(kk in k for kk in e['found']): F.append(f"'{name}': the design note says '{k}' but the map has {', '.join(sorted(e['found']))} there")
    out=[]
    if F: out.append('FAIL spawn_visible: '+'; '.join(F[:6])+f' - spawn waves at a cave or hole doodad, a nest or gate building, the map edge or from a transport, and name it in a WAVE_SOURCE line (or SPAWN_SOURCE_OK: <location> :: <reason>)')
    if W: out.append('WARN spawn_visible: '+'; '.join(W[:6]))
    return out or [f'OK   spawn_visible: {len(per)} wave spawn location(s), each with a visible source named in the design note']

def nest_waves(v,path,notes):
    import mission_model as MM
    from check_enemy_base_pressure import gates_of
    halls=[(u['x']/32,u['y']/32) for u in v.U if u['o'] in v.enemy and u['id'] in MM.HALLS]
    if not halls: return ['OK   nest_waves: no enemy town hall']
    M=MM.Model(path); M._setters=M.switch_setters(); memo={}
    ok=[l for l in re.findall(r'NEST_WAVES_OK\s*:\s*(.+)',notes) if len(l.split('::')[-1].split())>=4]
    bad={}; good=0
    for i,loc,c0,drop in wave_spawns(v,path):
        near=[h for h in halls if math.hypot(h[0]-c0[0],h[1]-c0[1])<=NEST_R]
        if not near or drop: continue
        cl=gates_of(M,i,memo)
        pos=set().union(*cl) if cl else set()
        if any(math.hypot(p[0]-h[0],p[1]-h[1])<=NEST_R for p in pos for h in near): good+=1; continue
        name=v.lname(loc)
        if any(name.lower() in l.lower() for l in ok): continue
        bad.setdefault(name,[]).append(i)
    if not bad: return [f'OK   nest_waves: {good} wave trigger(s) next to an enemy hall, each stops when its nest falls']
    return ['FAIL nest_waves: waves spawn next to an enemy town hall but keep coming when it is destroyed: '
            +'; '.join(f"'{k}' (triggers {t[:6]}{' ...' if len(t)>6 else ''})" for k,t in bad.items())
            +" - gate them on the hall ('Command at least 1 Hatchery', missionkit waves(alts=m.target_stands(...))) or 'NEST_WAVES_OK: <location> :: <reason>'"]

def judge(W,notes):
    """W: [{'t': seconds or None, 'comp': Counter(unit id -> count)}] in time order"""
    if len(W)<5: return [f'OK   wave_variety: {len(W)} scripted wave(s) (the rule starts at 5)']
    sig=lambda w: tuple(sorted(w['comp'].items()))
    distinct=len({sig(w) for w in W})
    C=clusters(W); need=max(3,math.ceil(len(W)/CLUSTER_SHARE))
    k=max(1,len(W)//3); first,mid,last=W[:k],W[k:len(W)-k] or W[:k],W[-k:]
    size=lambda ws: sum(sum(w['comp'].values()) for w in ws)/len(ws)
    t_first={u for w in first for u in w['comp']}; t_last={u for w in last for u in w['comp']}
    t_mid={u for w in mid for u in w['comp']}
    grows=size(last)>size(first) or bool(t_last-t_first)
    F=[]
    if distinct<3: F.append(f'only {distinct} distinct wave composition(s) in {len(W)} waves (need 3): the same wave again and again, e.g. '+', '.join(f'{n}x {P.uname(u)}' for u,n in sorted(W[0]['comp'].items())))
    elif len(C)<need: F.append(f'only {len(C)} groups of really different waves in {len(W)} (need {need}): waves that differ by one or two units are the same wave for the player (largest group: {max(len(c) for c in C)}x '
                              +', '.join(f'{n} {P.uname(u)}' for u,n in sorted(max(C,key=len)[0]['comp'].items()))+')')
    if not grows: F.append(f'no escalation: the last {k} wave(s) average {size(last):.1f} units vs {size(first):.1f} in the first {k}, and bring no new unit type')
    elif size(last)<size(mid) and not (t_last-t_mid): F.append(f'the finale shrinks: the last {k} wave(s) average {size(last):.1f} units vs {size(mid):.1f} in the middle third and bring no new unit type')
    ok=[l for l in re.findall(r'WAVE_VARIETY_OK\s*:\s*(.+)',notes) if len(l.split())>=4]
    head=f'wave_variety: {len(W)} waves, {distinct} distinct compositions in {len(C)} groups, first/middle/last third {size(first):.1f} / {size(mid):.1f} / {size(last):.1f} units'
    if F and ok: return [f'OK   {head} - WAVE_VARIETY_OK ({ok[0][:80]})']
    return [('FAIL ' if F else 'OK   ')+head+''.join('\n     - '+f for f in F)]

if __name__=='__main__':
    rc=0
    for p in sys.argv[1:]:
        print('###',p)
        for l in run(p): print(l); rc|=l.startswith('FAIL')
    sys.exit(rc)
