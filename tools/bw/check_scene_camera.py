#!/usr/bin/env python3
"""Scene camera checks (review t1040, 'Brine Errand'): map reveals, event cameras and pauses.
   python3 tools/bw/check_scene_camera.py MAP.scx [...]      (run from the repository root; exit 1 on FAIL)

reveal_removed (FAIL): every Map Revealer a trigger creates must really be removed again. Only 'Remove Unit' (24) and
  'Kill Unit' (22) of Map Revealer for the owning player remove it. 'Remove Unit At Location' (25) and 'Kill Unit At
  Location' (23) do NOT: Map Revealers never exist inside a location (staredit.net wiki 'Quirks and nuances', topic 11316).
  In Brine Errand ten revealers at 'North Gate' and 'East Gate' were 'removed' at their location, stayed, and the player saw
  two areas revealed for the whole mission without knowing why.
permanent_reveal (FAIL): a revealer that is never removed needs a design reason the player hears: design note line
  'REVEAL_PERMANENT: <location> :: <reason> :: "<line the player hears>"', and that quoted line must be in the map's
  briefing or in-game text. A REVEAL_PERMANENT_OK comment alone does not explain anything to the player.
reveal_conflict (WARN): 'Remove Unit' removes EVERY Map Revealer of that player, so a temporary reveal of a player that
  also owns a permanent revealer switches the permanent one off.
spawn_after_reveal (FAIL): an event camera that creates a revealer at a gate, centres the view there and removes the
  revealer before the announced units are created (the spawn comes from a switch set after the removal) shows an empty
  spot while the line talks about the enemy. Create the units in the same trigger, before the removal.
pause_frequency (FAIL): Pause Game for scheduled dialogue (Elapsed Time triggers after the opening) at most PAUSE_MAX
  times, never twice within PAUSE_GAP s. Brine Errand paused the game and pulled the camera to a gate ten times in
  ten minutes, also during the rescue walk. Short barks stay live (sclib: a one-line Transmission does not pause).
  Exemption 'PAUSE_OK: <reason>' (e.g. a story mission made of scripted scenes). Thresholds are uncalibrated guesses.
"""
import sys,os,re,struct,math
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import path_tool as P
from mission_model import notes_text

def u32(b,o): return struct.unpack_from('<I',b,o)[0]
def u16(b,o): return struct.unpack_from('<H',b,o)[0]
REVEALER=101; ANY_UNIT=229
REMOVE_ANY={22,24}; REMOVE_AT={23,25}
PAUSE_MAX=4          # scheduled in-mission pauses (uncalibrated)
PAUSE_GAP=120        # seconds between two scheduled pauses (uncalibrated)
OPENING=5            # seconds: triggers at or before this are the opening

def _norm(t): return re.sub(r'[^a-z0-9 ]+',' ',re.sub(r'[\x00-\x1f]','',t or '').lower()).split()

def map_texts(v):
    out=[]
    for c,a,own in v.trigs:
        for x in a:
            if x[26] in (7,9,12) and u32(x,4): out.append(v.st(u32(x,4)))
    S=v.S.get('MBRF',b'')
    for off in range(0,len(S)-len(S)%2400,2400):
        r=S[off:off+2400]
        for k in range(64):
            x=r[320+k*32:352+k*32]
            if x[26] in (3,4) and u32(x,4): out.append(v.st(u32(x,4)))
    return out

def reveal_events(v):
    cr=[]; rm=[]
    for i,(c,a,own) in enumerate(v.trigs):
        perm=any(x[26]==47 and 'REVEAL_PERMANENT_OK' in (v.st(u32(x,4)) or '') for x in a)
        for k,x in enumerate(a):
            uid=u16(x,24)
            if x[26]==44 and uid==REVEALER: cr.append(dict(t=i,k=k,pl=set(v.grp(u32(x,16),own)),loc=u32(x,0),perm=perm))
            elif x[26] in REMOVE_ANY|REMOVE_AT and uid in (REVEALER,ANY_UNIT):
                rm.append(dict(t=i,k=k,pl=set(v.grp(u32(x,16),own)),loc=u32(x,0),at=x[26] in REMOVE_AT))
    return cr,rm

def reveals(v,notes):
    cr,rm=reveal_events(v)
    if not cr: return ['OK   reveal_removed: no Map Revealer created by trigger']
    out=[]; left={}; at_only={}
    for e in cr:
        good=[r for r in rm if not r['at'] and r['pl']&e['pl']]
        if good: continue
        name=v.lname(e['loc'])
        left.setdefault(name,[]).append(e)
        if any(r['at'] and r['pl']&e['pl'] for r in rm): at_only[name]=True
    perm_lines=re.findall(r'^\s*REVEAL_PERMANENT\s*:\s*(.+)$',notes,re.M)
    texts=[' '.join(_norm(t)) for t in map_texts(v)]
    def explained(name):
        for l in perm_lines:
            parts=[p.strip() for p in l.split('::')]
            if len(parts)<3 or parts[0].lower()!=name.lower() or len(parts[1].split())<4: continue
            q=re.search(r'"([^"]{8,})"',parts[2])
            if q and ' '.join(_norm(q.group(1))) in ' '.join(texts): return True
        return False
    bad=[]; okp=[]
    for name,es in left.items():
        if explained(name): okp.append(name); continue
        why=('removed only with Remove/Kill Unit At Location, which never affects a Map Revealer (use Remove Unit)' if name in at_only
             else 'never removed')
        bad.append(f"'{name}': {len(es)} revealer(s) for P{min(es[0]['pl'])+1} (triggers {sorted({e['t'] for e in es})[:8]}) {why}")
    if bad:
        out.append('FAIL reveal_removed: Map Revealers stay for the rest of the mission, so the player sees these areas revealed without a reason: '
                   +'; '.join(bad)+" - remove them with 'Remove Unit(<player>, Map Revealer)' after the scene, or keep them and explain it: "
                   "'REVEAL_PERMANENT: <location> :: <reason> :: \"<line the player hears>\"' (the line must be in the briefing or a transmission)")
    else:
        out.append(f'OK   reveal_removed: every trigger-created Map Revealer is removed again ({len(cr)} created)' if not okp else
                   f'OK   reveal_removed: {len(cr)} Map Revealer(s) created; permanent and explained (REVEAL_PERMANENT): {okp}; every other one is removed again')
    for name in okp:
        pl=left[name][0]['pl']
        if any(not r['at'] and r['pl']&pl for r in rm):
            out.append(f"WARN reveal_conflict: '{name}' is a permanent reveal, but a 'Remove Unit' of Map Revealer for the same player removes it too; give the temporary reveals another player")
    return out

def _overlap(v,l1,l2):
    a=v.rect(l1); b=v.rect(l2)
    if not a or not b: return False
    return a[0]<b[2] and b[0]<a[2] and a[1]<b[3] and b[1]<a[3]

def spawn_after_reveal(v,notes):
    bad=[]
    cond_sw={}
    for j,(c,a,own) in enumerate(v.trigs):
        for y in c:
            if y[15]==11 and y[14]==2: cond_sw.setdefault(y[16],[]).append(j)
    for i,(c,a,own) in enumerate(v.trigs):
        revs=[(k,u32(x,0)) for k,x in enumerate(a) if x[26]==44 and u16(x,24)==REVEALER]
        if not revs: continue
        for k0,loc in revs:
            if not any(x[26]==10 and _overlap(v,u32(x,0),loc) for x in a): continue      # no event camera on it
            rk=next((k for k,x in enumerate(a) if k>k0 and x[26] in REMOVE_ANY|REMOVE_AT and u16(x,24) in (REVEALER,ANY_UNIT)),None)
            if rk is None: continue
            def enemy_spawn(acts,own_,lim=None):
                return any(x[26]==44 and u16(x,24)!=REVEALER and set(v.grp(u32(x,16),own_))&v.enemy and _overlap(v,u32(x,0),loc)
                           for x in (acts if lim is None else acts[:lim]))
            if enemy_spawn(a,own,rk): continue
            later=[]
            for x in a[rk:]:
                if x[26]==13 and x[27] in (4,6):
                    for j in cond_sw.get(u32(x,20),[]):
                        if enemy_spawn(v.trigs[j][1],v.trigs[j][2]): later.append(j)
            if later: bad.append(f"trigger {i} at '{v.lname(loc)}': the revealer is removed before the units appear (spawn in trigger(s) {sorted(set(later))[:4]})")
    if not bad: return ['OK   spawn_after_reveal: event cameras show their units while the revealer is there']
    ok=re.findall(r'SPAWN_AFTER_REVEAL_OK\s*:\s*(.+)',notes)
    if ok and len(ok[0].split())>=4: return [f'OK   spawn_after_reveal: {len(bad)} case(s) - SPAWN_AFTER_REVEAL_OK ({ok[0][:80]})']
    return ['FAIL spawn_after_reveal: the camera shows an empty spot while the line announces the enemy: '+'; '.join(bad[:6])
            +(f' ... {len(bad)} total' if len(bad)>6 else '')+' - create the units before the revealer goes (same trigger)']

def pause_times(v,fired=None):
    """[(second, trigger)] of Pause Game actions in triggers scheduled after the opening (Elapsed Time or idle fire time)"""
    out=[]
    for i,(c,a,own) in enumerate(v.trigs):
        if not any(x[26]==5 for x in a): continue
        et=[u32(y,8) for y in c if y[15]==12 and y[14] in (0,10)]
        t=max(et) if et else (fired or {}).get(i)
        if t is None or t<=OPENING: continue
        # player-driven scene (objective reached, unit lost), not scheduled - an Elapsed Time next to it only arms it
        if any(y[15] in (2,3,4,5,15) for y in c): continue
        out.append((t,i))
    return sorted(out)

def pause_frequency(v,notes,fired=None):
    pt=pause_times(v,fired)
    gaps=[b[0]-a[0] for a,b in zip(pt,pt[1:])]
    F=[]
    if len(pt)>PAUSE_MAX: F.append(f'{len(pt)} scheduled pauses (max {PAUSE_MAX})')
    short=[g for g in gaps if g<PAUSE_GAP]
    if short: F.append(f'{len(short)} pause(s) within {PAUSE_GAP} s of the previous one (shortest gap {min(short):.0f} s)')
    head=f"pause_frequency: {len(pt)} scheduled pause(s) after the opening at {[t for t,_ in pt][:12]} s"
    if not F: return ['OK   '+head]
    ok=re.findall(r'PAUSE_OK\s*:\s*(.+)',notes)
    if ok and len(ok[0].split())>=4: return [f'OK   {head} - PAUSE_OK ({ok[0][:80]})']
    return ['FAIL '+head+': '+'; '.join(F)+" - each pause stops the game and pulls the camera away; keep wave barks live (one line, no pause) or 'PAUSE_OK: <reason>'"]

def run(path):
    v=P.MapView(path); notes=notes_text(path)
    try:
        import opening_review as O
        _,fired,_=O.idle_run(path,1200)
    except Exception: fired={}
    return reveals(v,notes)+spawn_after_reveal(v,notes)+pause_frequency(v,notes,fired)

if __name__=='__main__':
    rc=0
    for p in sys.argv[1:]:
        print('###',p)
        for l in run(p): print(l); rc|=l.startswith('FAIL')
    sys.exit(rc)
