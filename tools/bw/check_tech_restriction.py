#!/usr/bin/env python3
"""tech_restriction: an early or mid campaign mission restricts the player's tech tree; full tech must be declared.
   python3 tools/bw/check_tech_restriction.py MAP.scx [...]      (run from the repository root; exit 1 on FAIL)

Owner feedback: an early-looking mission offered the whole Terran tree (Battlecruiser, Ghost, Nuclear Silo, every
upgrade). Blizzard's campaigns hand out tech chapter by chapter. Brood War has no trigger action for tech: the
restriction lives in the map's Unit / Upgrade / Tech settings (PUNI, PUPx/UPGx, PTEx/TECx; sclib Map.tech).
Design note:
  TECH_LEVEL: <early|mid|late|full> :: <chapter, e.g. M2 of 8, or stand-alone> :: <what the player gets and why>
Measured per human player (available units/buildings of the player's race, upgrade maxima, techs):
  top tier   Terran: Science Facility, Covert Ops, Physics Lab, Nuclear Silo, Ghost, Science Vessel, Battlecruiser,
             Valkyrie, Nuke; Zerg: Hive, Defiler Mound, Ultralisk Cavern, Greater Spire, Nydus Canal, Defiler,
             Ultralisk, Guardian, Devourer; Protoss: Templar Archives, Arbiter Tribunal, Fleet Beacon, High/Dark
             Templar, Archon, Dark Archon, Arbiter, Carrier
  middle     Terran: Factory, Starport, Armory, Machine Shop, Control Tower, Vulture, Siege Tank, Goliath, Wraith,
             Dropship; Zerg: Lair, Spire, Queen's Nest, Mutalisk, Scourge, Queen, Lurker; Protoss: Citadel of Adun,
             Robotics Facility, Stargate, Observatory, Robotics Support Bay, Shuttle, Reaver, Observer, Scout, Corsair
FAIL:
  1 no TECH_LEVEL line (unless the player can produce nothing: no worker, hall or production building, none given)
  2 nothing is restricted (every unit, building, upgrade level and tech of the race available) and the level is not
    'full' (a missing line counts as not full)
  3 early: a top-tier unit or building is available, or more than half of the middle tier
  4 mid: the whole top tier is available (nothing held back)
  5 full: the third field (the reason) is empty
  6 inverted tech lock: a middle-tier unit/building is locked while top-tier tech of the same race is available, or an early-tier entry is locked while higher-tier tech of the same production chain is available
    (Carriers buildable, Shuttles locked). Tech follows the tier progression by default; a deliberate inversion
    needs 'TECH_LOCK_OK: <unit or building> :: <concrete mission-design reason>' in the design note AND the lock
    communicated to the player in the briefing or objectives text (the unit/building named together with its lock), so it does
    not read as a bug.
WARN: early with weapon/armor upgrades above level 1; mission M1/M2 (file name) declared late or full."""
import sys,os,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import mission_model as MM
import json
_T=json.load(open(os.path.join(MM.ROOT,'data','bw','tech','bw_tech_tiers.json')))
TOP={r:set(v) for r,v in _T['top'].items()}; MID={r:set(v) for r,v in _T['middle'].items()}
WEAPON_ARMOR={r:tuple(v) for r,v in _T['weapon_armor'].items()}

def parse_level(text):
    m=re.search(r'TECH_LEVEL:[ \t\r]*(early|mid|middle|late|full)\b[ \t\r]*(?:::[ \t\r]*([^:\n]*?)[ \t\r]*(?:::[ \t\r]*(.*))?)?$',text,re.I|re.M)
    if not m: return None
    lv=m.group(1).lower(); lv='mid' if lv=='middle' else lv
    return dict(level=lv,chapter=(m.group(2) or '').strip(),why=(m.group(3) or '').strip(),raw=m.group(0).strip())

def measure(S,p):
    race=MM.race_of(S,p)
    units,ups,techs=MM.tech_of(S,p)
    roster={u for u,d in MM.UNITS.items() if d['race']==race and d['how']!='auto' and not str(d['how']).startswith('tech:')}
    upg={g:d['max_level'] for g,d in MM.UPGS.items() if d['race']==race}
    tch={t for t,d in MM.TECHS.items() if d.get('race')==race}
    av_u=roster&units
    av_up=sum(min(ups.get(g,0),mx) for g,mx in upg.items()); all_up=sum(upg.values())
    av_t={t for t in tch if techs.get(t,(False,False))[0] or techs.get(t,(False,False))[1]}
    return dict(race=race,roster=roster,units=av_u,up=(av_up,all_up),ups=ups,techs=(len(av_t),len(tch)),
                full=(av_u==roster and av_up==all_up and len(av_t)==len(tch)))

TIER_RANK={'early':0,'mid':1,'late':2,'full':3}
def mission_no(path, lv=None):
    m=re.match(r'M[A-Z]?(\d+)[_.]',os.path.basename(path),re.I)
    if m: return int(m.group(1))
    if lv and lv.get('chapter'):
        m=re.search(r'\b(?:M[A-Z]?|Chapter\s*|Mission\s*)(\d+)\b',lv['chapter'],re.I)
        if m: return int(m.group(1))
    return None

def outline_tech_level(path, chapter_no):
    """If a Campaign_Outline*.md sits beside the map or in its parent folder, extract the chapter's stated tech tier."""
    if chapter_no is None: return None
    import glob as _glob
    d=os.path.dirname(os.path.abspath(path))
    outs=sorted(set(_glob.glob(os.path.join(d,'Campaign_Outline*.md'))+_glob.glob(os.path.join(os.path.dirname(d),'Campaign_Outline*.md'))))
    for f in outs:
        if 'SECRET' in os.path.basename(f).upper(): continue
        txt=open(f,encoding='utf8',errors='replace').read()
        for line in txt.splitlines():
            if re.search(rf'\b(?:M[A-Z]?|Chapter\s*|Mission\s*){chapter_no}(?:[^0-9]|$)',line,re.I):
                m=re.search(r'\b(early|mid|middle|late|full)(?:[-\s]+(?:tier\s+)?)?tech\b|\btech(?:\s+tier|\s+level)?\s*[:=]?\s*(early|mid|middle|late|full)\b',line,re.I)
                if m:
                    t=(m.group(1) or m.group(2)).lower()
                    return ('mid' if t=='middle' else t, os.path.basename(f))
    return None

def tech_lock_exemptions(notes):
    """{lowercase unit/building name: reason} from TECH_LOCK_OK lines with a concrete reason"""
    return {m.group(1).strip().lower():m.group(2).strip()
            for m in re.finditer(r'TECH_LOCK_OK:\s*([^:\n]+?)\s*::\s*(\S.*)',notes or '')
            if len(m.group(2).split())>=4}
def player_texts(M):
    """briefing and objectives text the player reads (MBRF text/objectives, Set Mission Objectives)"""
    import struct as _st
    out=[]
    for blob,types in ((M.S.get('MBRF',b''),(3,4)),(M.S.get('TRIG',b''),(12,))):
        for t in range(0,len(blob)-len(blob)%2400,2400):
            r=blob[t:t+2400]
            for i in range(64):
                x=r[320+i*32:352+i*32]
                if x[26] in types: out.append(M.v.st(_st.unpack_from('<I',x,4)[0]))
    return re.sub(r'[\x00-\x1f]',' ','\n'.join(out)).lower()
LOCK_WORDS = ('lock', 'unavailable', 'cannot', "can't", 'can not', 'disabled', 'not available', 'no ')

def lock_communicated(texts, short, name):
    """The briefing communicates the lock only when the unit is named together with a lock word."""
    blob = texts or ''
    for sentence in re.split(r'[.!\n]', blob):
        if short.lower() not in sentence and name.lower() not in sentence:
            continue
        if any(w in sentence for w in LOCK_WORDS):
            return True
    return False

def early_roster(race):
    roster = {u for u, d in MM.UNITS.items() if d['race'] == race and d['how'] not in ('auto',) and not str(d['how']).startswith('tech:')}
    return roster - TOP[race] - MID[race]

def _dependencies(h):
    """Transitive production and requirement dependencies, excluding generic construction workers."""
    seen = set()
    todo = [h]
    while todo:
        d = MM.UNITS.get(todo.pop())
        if not d:
            continue
        nxt = list(d.get('requires') or []) + [p for p in d.get('produced_by') or [] if p not in (7, 41, 64)]
        for n in nxt:
            if n != h and n not in seen:
                seen.add(n)
                todo.append(n)
    return seen

def same_production_chain(race, low, high):
    """An early-tier entry belongs to the chain of a higher-tier entry when one depends on the other
    or both units are produced by the same production building (for Zerg, the same branch building)."""
    if low in _dependencies(high):
        return True
    d = MM.UNITS[low]
    hd = MM.UNITS[high]
    if high in (d.get('produced_by') or []) and d.get('how') == 'train':
        return True  # e.g. Interceptors produced by Carriers
    if d['kind'] == 'unit' and hd['kind'] == 'unit' and set(d['produced_by']) & set(hd['produced_by']):
        if race != 'Zerg':
            return True
        return bool(set(d['requires']) & (_dependencies(high) | set(hd['requires'])))
    return False

def inverted_locks(race, units, notes, texts):
    """Lower-tier locks while higher-tier tech of the same race is open, without a justified, communicated exception."""
    higher_open = bool(TOP[race] & units) or bool(MID[race] & units)
    if not higher_open:
        return []
    ex = tech_lock_exemptions(notes)
    out = []
    candidates = []
    if TOP[race] & units:
        candidates += [(u, 'middle') for u in sorted(MID[race] - units)]
    if (TOP[race] & units) or (MID[race] & units):
        higher = sorted((TOP[race] | MID[race]) & units)
        equivalents = {131: [132, 133], 132: [133], 141: [137]}
        candidates += [(u, 'early') for u in sorted(early_roster(race) - units)
                       if not any(e in units for e in equivalents.get(u, []))
                       and any(same_production_chain(race, u, h) for h in higher)]
    for u, tier in candidates:
        name = MM.uname(u)
        short = name.replace(race + ' ', '')
        reason = ex.get(name.lower()) or ex.get(short.lower())
        if tier == 'early':
            open_names = [h for h in sorted((TOP[race] | MID[race]) & units) if same_production_chain(race, u, h)]
        else:
            open_names = sorted(TOP[race] & units)
        shown = ', '.join(MM.uname(t).replace(race + ' ', '') for t in open_names[:4])
        if not reason:
            out.append(f"inverted tech lock: {name} ({tier} tier) is locked while higher-tier {race} tech is available "
                       f"({shown}) - unlock it, "
                       f"or justify the lock with 'TECH_LOCK_OK: {short} :: <mission-design reason>' and tell the player in the briefing")
        elif not lock_communicated(texts, short, name):
            out.append(f"inverted tech lock: {name} is locked with a TECH_LOCK_OK reason, but the briefing/objectives do not say that {short} is locked or unavailable - "
                       "communicate the lock to the player so it does not read as a bug")
    return out

def run(path,M=None):
    M=M or MM.Model(path)
    lv=parse_level(M.notes)
    out=[]
    for p in M.hum:
        ms=measure(M.S,p); race=ms['race']
        if race not in TOP: continue
        top_av=sorted(TOP[race]&ms['units']); mid_av=sorted(MID[race]&ms['units'])
        info=(f"P{p+1} {race}: {len(ms['units'])}/{len(ms['roster'])} units+buildings, upgrade levels {ms['up'][0]}/{ms['up'][1]}, "
              f"techs {ms['techs'][0]}/{ms['techs'][1]}; top tier available {len(top_av)}/{len(TOP[race])}"
              +(f" ({', '.join(MM.uname(u).replace(race+' ','') for u in top_av[:6])}{' ...' if len(top_av)>6 else ''})" if top_av else '')
              +f"; middle tier {len(mid_av)}/{len(MID[race])}")
        F=[]; W=[]
        produce=MM.can_produce(M,p)
        if not produce:
            out.append(f"OK   tech_restriction: {info}; the player owns no worker, hall or production building and gets none, so tech settings do not matter"+(f" [{lv['raw']}]" if lv else ''))
            continue
        if lv is None:
            F.append("design note lacks 'TECH_LEVEL: <early|mid|late|full> :: <chapter, e.g. M2 of 8, or stand-alone> :: <what the player gets and why>'")
        level=lv['level'] if lv else None
        if ms['full'] and level!='full':
            F.append("nothing is restricted: every unit, building, upgrade level and tech of the race is available. Hand out tech chapter by chapter (Unit/Upgrade/Tech settings, sclib Map.tech) or declare 'TECH_LEVEL: full :: ... :: <reason>'")
        if level=='early':
            if top_av: F.append(f"TECH_LEVEL early, but top-tier tech is available: {', '.join(MM.uname(u) for u in top_av)}")
            if len(mid_av)*2>len(MID[race]): F.append(f"TECH_LEVEL early, but {len(mid_av)}/{len(MID[race])} middle-tier units/buildings are available ({', '.join(MM.uname(u) for u in mid_av)})")
            hi=[MM.UPN[g] for g in WEAPON_ARMOR[race] if ms['ups'].get(g,0)>1]
            if hi: W.append(f"TECH_LEVEL early with weapon/armor upgrades above level 1: {', '.join(hi)}")
        if level=='mid' and len(top_av)==len(TOP[race]):
            F.append(f"TECH_LEVEL mid, but the whole top tier is available ({', '.join(MM.uname(u) for u in top_av)}); hold some of it back")
        if level=='full' and not lv['why']:
            F.append("TECH_LEVEL full needs a reason in its third field (why this mission gives the whole tree)")
        F+=inverted_locks(race,ms['units'],M.notes,player_texts(M))
        n=mission_no(path, lv)
        if n is not None and n<=2:
            if level in ('late','full'): W.append(f"mission M{n} declares TECH_LEVEL {level}; early chapters normally restrict tech")
            if len(top_av)>=max(1,len(TOP[race])-1) or len(ms['units'])*100>=len(ms['roster'])*85:
                W.append(f"early chapter M{n} offers a near-full tech tree ({len(ms['units'])}/{len(ms['roster'])} units+buildings, {len(top_av)}/{len(TOP[race])} top tier); hold back late tech so later chapters still grow")
        out_lv=outline_tech_level(path, n)
        if out_lv and level and TIER_RANK.get(level,0)>TIER_RANK.get(out_lv[0],0):
            W.append(f"campaign outline ({out_lv[1]}) specifies '{out_lv[0]}' tech for M{n}, but Design_Note declares TECH_LEVEL '{level}' - tech availability must match outline progression")
        out.append(('FAIL' if F else 'OK  ')+f" tech_restriction: {info}"+(f" [{lv['raw'][:160]}]" if lv else '')+''.join('\n     - '+f for f in F))
        if W: out.append('WARN tech_restriction:'+''.join('\n     - '+w for w in W))
    return out or ['OK   tech_restriction: no human player with a BW race']

if __name__=='__main__':
    rc=0
    for p in sys.argv[1:]:
        print('###',p)
        for l in run(p): print(l); rc|=l.startswith('FAIL')
    sys.exit(rc)
