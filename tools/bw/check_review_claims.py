#!/usr/bin/env python3
"""review_claims (t1041): what the self-review claims must match what the checks measure.
   python3 tools/bw/check_review_claims.py MAP.scx [...]      (run from the repository root; exit 1 on FAIL)

Cursor's self-review of Brine Errand claimed 'packs keep leaving ... until that victory or defeat actually fires' (Q3) while
the last wave came at about 912 s; it called identical difficulties 'playable' (Q4); it computed 94 tiles / 31 s for the
rescue but assumed the guard packs block the way (Q2), and a detour of 100 tiles walks around them.
Reads Self_Review_<map>.md (tools/lib/self_review.py); no self-review = nothing to compare (deliver.py refuses it anyway).
FAIL 'self-review claim contradicts data' when
  pressure    an answer claims the pressure / the waves continue until the end (victory, defeat, the mission ends), and
              check_pressure_tail finds a dead tail
  difficulty  Q4 claims difficulties that differ, but the map has no difficulty mechanism (a switch named Easy / Normal /
              Hard / Difficulty in SWNM, or a 'DIFFICULTY:' trigger comment); or the map has one and Q4 names no concrete
              difference (a number next to a difficulty name)
  guards      Q2 says guards block / must be fought, and check_objective_paths finds guard packs the player walks around
              with a detour of at most 20 %; or guard packs are on an objective route and Q2 gives no detour length
              ('detour', 'walk around', 'bypass' with a tile count)
  reward      Q14 claims a hero/custom-unit reward when no hero or custom unit exists on the map, claims no optional
              objectives while SIDE_OBJECTIVE / optional rewards exist, or omits REWARD_SMALL_OK on a <=2 plain-unit reward"""
import sys,os,re,struct
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); sys.path.insert(0,os.path.join(HERE,'..','lib'))
import self_review as SR

PRESSURE_CLAIM=re.compile(r"\b(keep|keeps|kept|continue|continues|continuing|never stop|do(?:es)? not stop|last|lasts)\b[^.]{0,80}\b(until|till|to)\b[^.]{0,40}\b(victory|defeat|the end|end of the mission|mission ends|fires|is won|is lost)\b|"
                          r"\bpressure\b[^.]{0,40}\b(until|to)\b[^.]{0,20}\b(end|victory)\b",re.I)
DIFF_CLAIM=re.compile(r"\b(easy|normal|hard|insane|difficult(?:y|ies))\b",re.I)
ONE_DIFF=re.compile(r"\b(one|single|only one|no)\s+(difficulty|difficulty level|setting)\b|\bno difficulty\b|\bdifficult(?:y|ies) (?:are|is) (?:the same|identical)\b",re.I)
CONCRETE_DIFF=re.compile(r"\b(easy|normal|hard|insane)\b[^.]{0,60}\d|\d[^.]{0,60}\b(easy|normal|hard|insane)\b",re.I)
GUARD_CLAIM=re.compile(r"\b(guard|guards|pack|packs|picket|pickets|garrison)\b[^.]{0,80}\b(block|blocks|blocking|must be (?:fought|killed|cleared)|have to (?:fight|kill|clear)|cannot (?:be )?(?:passed|avoided|bypassed)|force|forces|in the way|bar the way)\b",re.I)
DETOUR=re.compile(r"\b(detour|walk(?:ed|s)? around|bypass(?:ed|es)?|go around|around them)\b[^.]{0,80}\d+\s*tiles?|\d+\s*tiles?[^.]{0,80}\b(detour|walk(?:ed|s)? around|bypass(?:ed|es)?|go around|around them)\b",re.I)

def _quote(a,m): return a[max(0,m.start()-30):m.end()+20].replace('\n',' ').strip()

def difficulty_mechanism(path):
    import path_tool as P
    v=P.MapView(path)
    sw=v.S.get('SWNM',b'')
    names=[v.st(struct.unpack_from('<I',sw,i*4)[0]) for i in range(len(sw)//4) if struct.unpack_from('<I',sw,i*4)[0]]
    if any(re.search(r'easy|normal|hard|difficult',n or '',re.I) for n in names): return True
    for c,a,own in v.trigs:
        for x in a:
            if x[26]==47 and re.search(r'DIFFICULTY\s*:',v.st(struct.unpack_from('<I',x,4)[0]) or ''): return True
    return False

HERO_CLAIM=re.compile(r"\b(custom(?:ised|ized)?\s+hero|hero\s+variant|alan\s+schezar|renamed\s+hero|hero\s+unit)\b",re.I)
NO_OPT_CLAIM=re.compile(r"\bno\s+optional\s+(?:objectives?|rewards?|secrets?)\b",re.I)

def _reward_info(path,notes):
    import path_tool as P
    v=P.MapView(path)
    HERO_T={10,16,17,19,20,21,22,23,25,27,28,29,48,49,51,52,53,54,55,56,57,74,75,76,77,78,79,80,81,82,86,87,88,98,99,100,102,104}
    unix=v.S.get('UNIx',b'\1'*228)
    cust={i for i in range(228) if i<len(unix) and unix[i]==0}
    has_hero_or_custom=any(u['id'] in HERO_T or u['id'] in cust for u in v.U)
    if not has_hero_or_custom:
        for c,a,own in v.trigs:
            for x in a:
                if x[26]==44 and (struct.unpack_from('<H',x,24)[0] in HERO_T or struct.unpack_from('<H',x,24)[0] in cust):
                    has_hero_or_custom=True
    has_side=bool(re.search(r'^\s*(?:SIDE_OBJECTIVE|REWARD_WHY)\s*:',notes,re.M))
    has_small_ok=bool(re.search(r'^\s*REWARD_SMALL_OK\s*:',notes,re.M))
    return dict(has_hero_or_custom=has_hero_or_custom,has_side=has_side,has_small_ok=has_small_ok)

def judge(A,pressure_fail,pressure_msg,has_diff,bypassed,guarded,reward_info=None):
    F=[]
    for q in ('Q3','Q12','Q7','Q5'):
        a=A.get(q) or ''; m=PRESSURE_CLAIM.search(a)
        if m and pressure_fail:
            F.append(f'pressure: {q} says "...{_quote(a,m)}..." but {pressure_msg}'); break
    a4=A.get('Q4') or ''
    if a4:
        if not has_diff and DIFF_CLAIM.search(a4) and not ONE_DIFF.search(a4):
            F.append('difficulty: Q4 talks about difficulties, but the map has no difficulty mechanism (no Easy/Normal/Hard/Difficulty switch, '
                     "no 'DIFFICULTY:' trigger comment) - Brood War custom maps have no engine difficulty: build one or write 'one difficulty'")
        if has_diff and not CONCRETE_DIFF.search(a4):
            F.append('difficulty: the map has a difficulty mechanism, but Q4 names no concrete difference (a number per difficulty: wave size, timer, units)')
    a2=A.get('Q2') or ''
    if a2:
        m=GUARD_CLAIM.search(a2)
        if m and bypassed: F.append(f'guards: Q2 says "...{_quote(a2,m)}..." but the player walks around {bypassed[0]}')
        if guarded and not DETOUR.search(a2): F.append('guards: guard packs stand on objective routes, but Q2 gives no detour length (can they be walked around? how many tiles?)')
    a14=A.get('Q14') or ''
    if a14 and reward_info is not None:
        if HERO_CLAIM.search(a14) and not reward_info.get('has_hero_or_custom'):
            F.append('reward: Q14 claims a hero/custom-unit reward, but the map has no hero or customised unit')
        if NO_OPT_CLAIM.search(a14) and reward_info.get('has_side'):
            F.append('reward: Q14 claims there are no optional objectives/rewards, while SIDE_OBJECTIVE/REWARD_WHY exists in the design note')
        if reward_info.get('has_small_ok') and 'REWARD_SMALL_OK' not in a14:
            F.append('reward: design note has REWARD_SMALL_OK, which Q14 should explain honestly')
    if not F: return ['OK   review_claims: the self-review agrees with the check data (pressure, difficulty, guards, reward)']
    return ['FAIL review_claims: self-review claim contradicts data: '+'; '.join(F)]

def run(path):
    f=SR.find(path)
    if not f: return ['OK   review_claims: no self-review next to the map (deliver.py refuses that separately)']
    A=SR.answers(open(f,encoding='utf8',errors='replace').read())
    import check_pressure_tail as PT
    pt=PT.run(path)[-1]
    import path_tool as P, check_objective_paths as OP
    v,objs,_w=P.analyze(path,png=None); byp=[]; guarded=False
    for o in objs:
        OP.path_encounters(o,v)
        guarded=guarded or any(enc for enc in (o.get('encounters') or []))
        for kind,lab,b in o.get('bypassed') or []: byp.append(f"{lab} ({b[0]:.0f} instead of {b[1]:.0f} tiles, '{o['name'][:40]}')")
    from mission_model import notes_text
    notes=notes_text(path)
    return judge(A,pt.startswith('FAIL'),pt.split('pressure_tail: ',1)[-1][:160],difficulty_mechanism(path),byp,guarded,_reward_info(path,notes))

if __name__=='__main__':
    rc=0
    for p in sys.argv[1:]:
        print('###',p)
        for l in run(p): print(l); rc|=l.startswith('FAIL')
    sys.exit(rc)
