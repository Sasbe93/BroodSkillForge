#!/usr/bin/env python3
"""starting_units_usable (check 88): every starting unit is meaningfully usable from minute one.
   python3 tools/bw/check_starting_units.py MAP.scx [...]   (run from the repository root; exit 1 on FAIL)

The general rule, not one unit: a unit in the player's starting force must be usable in the role the player
expects from seeing it. It must not be dead weight because its only function is locked behind research, a
missing merge partner, a missing building, missing energy, a locked upgrade or any other prerequisite the
player does not yet have (a caster with no researched spell, a transport that cannot load, a detector that
cannot detect, a siege unit that cannot deploy, a worker that cannot harvest, a hero whose abilities are all
locked, a unit whose attack cannot work against what it faces). The same holds for a starting production
building that cannot produce anything the player is allowed to build.

FAIL (dead weight): a human-owned pre-placed unit with no usable function at mission start - no weapon, no
  researched or by-default ability, no merge partner, and no other function (worker, transport, detector,
  supply). A Lurker that can neither burrow nor use Lurker Aspect cannot attack at all and fails the same way.
  A starting production building whose every trainable unit is disabled fails too.
WARN (role locked): the unit can do something, but a core ability that defines its role is unresearched and
  its research building is not in the starting force (siege mode, lockdown, spider mines, recall/stasis,
  disruption web, overlord transport capacity). Review it: pre-research, hand over the building, or say why.
Exemption, only in the map's own design note, naming the unit and a concrete reason that also says how the
  player is told: 'STARTING_UNIT_OK: <unit name> :: <reason, at least 8 words>'. Delayed usefulness is then a
  documented design decision; power-budget accounting must not count a not-yet-usable unit as combat strength.
Rescued, given and trigger-created units keep their kit under check 24 (core_tech); this check is the
starting force the player already owns at second 0."""
import sys,os,re,struct,json
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0,HERE)
from check_ally_vision import sections,note_files
_J=json.load(open(os.path.join(ROOT,'data','bw','tech','bw_techtree.json')))
UN={int(k):v for k,v in _J['unit_names'].items()}
TECHS={t['id']:t for t in _J['techs']}
CORE={int(k):v for k,v in _J['core_abilities'].items() if not k.startswith('_')}
WEAPONS={int(k):v for k,v in json.load(open(os.path.join(ROOT,'data','bw','tech','bw_weapons.json')))['units'].items()}
WORKERS={7,41,64}; TRANSPORTS={11,69}; DETECTORS={9,22,42,57,84,124,144,162}
SUPPLY={42,57,109,156}; MERGE={67:67,61:61}          # Archon Warp / Dark Archon Meld need a second of the same type
NO_FUNCTION_OK={14,15,33,35,36,59,89,90,93,94,95,96,97,101,105}   # missile, civilian, sweep, larva/egg/cocoon, critters, revealer, disruption field
PRODUCERS={}
for _u in _J['units']:
    for _b in _u.get('produced_by') or []:
        if _u.get('how') in ('train','morph') and _u['id']<106: PRODUCERS.setdefault(_b,[]).append(_u['id'])

def _tech_state(S,p):
    ptex=S.get('PTEx') or b''
    if len(ptex)<12*44*2+44*2+8*44: return lambda t:(True,TECHS[t]['researched_by_default'])
    def state(t):
        df=ptex[12*44*2+44*2+p*44+t]
        av=ptex[12*44*2+t] if df else ptex[p*44+t]
        rs=ptex[12*44*2+44+t] if df else ptex[12*44+p*44+t]
        return bool(av),bool(rs)
    return state

def _unit_available(S,p,uid):
    puni=S.get('PUNI') or b''
    if len(puni)<13*228+8*228: return True
    ud=puni[13*228+p*228:13*228+p*228+228]; gu=puni[12*228:13*228]
    return bool(gu[uid] if ud[uid] else puni[p*228+uid])

def _exemptions(notes):
    out={}
    for m in re.finditer(r'^\s*STARTING_UNIT_OK\s*:\s*([^:\n]+)::\s*(.+)$',notes or '',re.M):
        if len(m.group(2).split())>=8: out[m.group(1).strip().lower()]=m.group(2).strip()
    return out

def judge(S,notes):
    ownr=S.get('OWNR') or b''; U=S.get('UNIT') or b''
    units=[(U[i+16],struct.unpack_from('<H',U,i+8)[0],struct.unpack_from('<HH',U,i+4)) for i in range(0,len(U)-len(U)%36,36)]
    ex=_exemptions(notes); fails=[]; warns=[]; checked=0
    for p in range(8):
        if p>=len(ownr) or ownr[p]!=6: continue
        mine=[u for u in units if u[0]==p]; counts={}
        for _,uid,_pos in mine: counts[uid]=counts.get(uid,0)+1
        state=_tech_state(S,p)
        for _o,uid,(x,y) in mine:
            if uid in NO_FUNCTION_OK or uid==214: continue
            checked+=1; name=UN.get(uid,f'unit {uid}')
            exempt=any(k in name.lower() or name.lower() in k for k in ex)
            if uid>=106:  # starting building: a producer that can produce nothing is dead weight
                trainable=PRODUCERS.get(uid,[])
                if trainable and not any(_unit_available(S,p,t) for t in trainable) and not exempt:
                    fails.append(f'P{p+1} {name} at {x//32},{y//32} cannot produce anything: every unit it trains is disabled - '
                                 'enable a unit, hand over a working building, or declare STARTING_UNIT_OK with a reason')
                continue
            usable=[]
            w=WEAPONS.get(uid,{})
            if w.get('ground') is not None or w.get('air') is not None: usable.append('weapon')
            if uid in WORKERS: usable.append('harvests and builds')
            if uid in TRANSPORTS: usable.append('loads units')
            if uid in DETECTORS: usable.append('detects')
            if uid in SUPPLY: usable.append('provides supply')
            if uid in (72,82,83,81): usable.append('carrier/reaver armament')   # interceptors/scarabs are built in game
            abilities=[t for t in TECHS.values() if uid in (t.get('users') or [])]
            ready=[t['name'] for t in abilities if state(t['id'])[1]]
            if ready: usable.append('researched ability: '+', '.join(ready))
            if uid in MERGE and counts.get(MERGE[uid],0)>=2 and state(23 if uid==67 else 28)[1]:
                usable.append('merge partner present')
            if uid==103 and not (state(11)[1] or state(32)[1]):
                usable=[u for u in usable if u!='weapon']   # a Lurker attacks only burrowed
            if not usable:
                if not exempt:
                    locked=', '.join(t['name'] for t in abilities) or 'its defining ability'
                    fails.append(f'P{p+1} {name} at {x//32},{y//32} is dead weight at mission start: no weapon and no usable '
                                 f'function (locked: {locked}) - pre-research its ability, add its merge partner or prerequisite, '
                                 'remove it from the starting force, or declare STARTING_UNIT_OK naming how the player is told; '
                                 'do not count it as combat strength in the power budget')
                continue
            for t in CORE.get(uid,[]):
                d=TECHS[t]; av,rs=state(t)
                if av and not rs and not d['researched_by_default'] and d['researched_at'] not in counts and not exempt:
                    warns.append(f'P{p+1} {name} at {x//32},{y//32}: core ability {d["name"]} is unresearched and '
                                 f'{UN.get(d["researched_at"],"its research building")} is not in the starting force - the role '
                                 'the player expects is locked at minute one')
            if uid in (42,57):
                pupx=S.get('PUPx') or b''
                vent=0
                if len(pupx)>=12*61*2+61*2+8*61:
                    df=pupx[12*61*2+61*2+p*61+24]
                    vent=pupx[12*61*2+24] if df else pupx[p*61+24]
                if not vent and not exempt:
                    warns.append(f'P{p+1} {name} at {x//32},{y//32}: transport capacity (Ventral Sacs) is not upgraded - it detects '
                                 'and provides supply, but it cannot load units at minute one')
    out=[]
    out.append(('FAIL ' if fails else 'OK   ')+f'starting_units_usable: {checked} starting unit(s)/building(s) checked, '
               f'{len(fails)} dead weight'+(''.join('\n     - '+f for f in fails)))
    for w in warns: out.append('WARN starting_units_usable: '+w)
    return out

def run(path):
    from eudplib.bindings._rust import mpqapi
    S=sections(bytes(mpqapi.MPQ.open(path).extract_file('staredit\\scenario.chk')))
    notes=''
    for f in note_files(path):
        try: notes+='\n'+open(f,encoding='utf8',errors='replace').read()
        except OSError: pass
    return judge(S,notes)

if __name__=='__main__':
    rc=0
    for p in sys.argv[1:]:
        print('###',p)
        for l in run(p): print(l); rc|=l.startswith('FAIL')
    sys.exit(rc)
