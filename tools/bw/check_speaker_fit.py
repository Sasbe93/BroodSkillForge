#!/usr/bin/env python3
"""speaker_fit (review t1040, 'Brine Errand'): who talks fits the character - portrait unit, its unit voice and the TTS voice.
   python3 tools/bw/check_speaker_fit.py MAP.scx [...]      (run from the repository root; exit 1 on FAIL)

Sasbe: 'voices and character names do not match the units and their sound. An SCV talked at the start (signalled by the
blinking unit circle) and was supposed to be a named woman.' In Brine Errand the rescued civilian Sera Quill spoke every
line through the SCV portrait: a man's unit voice and a worker for a named woman.

Read from the map: every Transmission (portrait = its unit type) and the briefing portraits; the speaker is the name before
the ':' of the line. From the design note '## Characters': per character 'Gender: female|male|none' and 'Unit: <unit the
character is or talks through>' (new fields, docs/bw-mission-rules.md). From Voice_Script_<map>.md '## Speaker voices':
the gender of the TTS voice (sclib writes it from the voice name, data/bw/portrait_voices.json).
FAIL
  worker_portrait   a named character (listed in '## Characters', or a two-word name) talks through a worker portrait
                    (SCV, Drone, Probe), unless their Unit field says they are that worker / an engineer / a miner.
  portrait_gender   the character's Gender differs from the portrait's unit voice (data/bw/portrait_voices.json: Medic,
                    Dropship pilot, Kerrigan, Infested Kerrigan and Raszagal sound female; Marine, SCV, Ghost, Firebat,
                    vehicle crews, Raynor, Duke, Mengsk ... male).
  voice_gender      the TTS voice's gender differs from the character's Gender, or from the portrait's unit voice.
  unit_declared     the transmission portrait is not the unit the character's Unit field names.
  fields_missing    a speaking named character has no Gender or no Unit field (design note present).
'unknown' portraits (Civilian, Valkyrie, most Protoss and all Zerg) fit any gender."""
import sys,os,re,json,glob,struct
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import path_tool as P

def u32(b,o): return struct.unpack_from('<I',b,o)[0]
def u16(b,o): return struct.unpack_from('<H',b,o)[0]
DATA=json.load(open(os.path.join(HERE,'..','..','data','bw','portrait_voices.json')))
WORKER_OK=re.compile(r'\b(scv|drone|probe|worker|engineer|miner|mechanic|harvester)\b',re.I)

def portrait_gender(uid):
    for g in ('female','male','creature'):
        if uid in DATA[g]: return g
    return 'unknown'

def tts_name(voice):
    """'en-GB-RyanNeural' -> 'ryan' (edge-tts voice names)"""
    m=re.match(r'^[a-z]{2,3}-[A-Za-z]{2,4}-([A-Za-z]+?)(?:Multilingual)?Neural$',(voice or '').strip())
    return (m.group(1) if m else (voice or '')).lower()

def tts_gender(voice):
    n=tts_name(voice)
    if n in DATA['tts_female']: return 'female'
    if n in DATA['tts_male']: return 'male'
    return None

def speaker_of(text):
    t=P.strip(text); m=re.match(r"^([A-Z][\w'.-]*(?: [A-Z][\w'.-]*){0,3})\s*:",t)
    return m.group(1) if m else None

def map_speakers(v):
    """{speaker: {portrait unit ids}} from Transmissions and briefing (portrait shown before the speaker's first line)"""
    out={}
    for c,a,own in v.trigs:
        for x in a:
            if x[26]==7 and u32(x,4):
                sp=speaker_of(v.st(u32(x,4)))
                if sp: out.setdefault(sp,set()).add(u16(x,24))
    S=v.S.get('MBRF',b''); pend=[]; known=set()
    for off in range(0,len(S)-len(S)%2400,2400):
        r=S[off:off+2400]
        for k in range(64):
            x=r[320+k*32:352+k*32]
            if x[26]==5: pend.append(u16(x,24))
            elif x[26]==3 and u32(x,4):
                sp=speaker_of(v.st(u32(x,4)))
                if sp and sp not in known and pend: out.setdefault(sp,set()).add(pend.pop(0)); known.add(sp)
    return out

def characters(notes):
    """{name: {'gender':..,'unit':..}} from '## Characters' (### Name + '- Field: value')"""
    m=re.search(r'^##\s+Characters\b(.*?)(?=^##\s|\Z)',notes,re.M|re.S)
    out={}
    if not m: return out
    for blk in re.split(r'^###\s+',m.group(1),flags=re.M)[1:]:
        name=blk.splitlines()[0].strip(); d={}
        for f,val in re.findall(r'^\s*-\s*(Gender|Unit)\s*:\s*(.+)$',blk,re.M|re.I): d[f.lower()]=val.strip()
        out[name]=d
    return out

def voice_genders(path):
    d=os.path.dirname(os.path.abspath(path)); b=os.path.splitext(os.path.basename(path))[0]
    out={}
    for f in glob.glob(os.path.join(d,f'Voice_Script_{b}*.md')) or glob.glob(os.path.join(d,'Voice_Script*.md')):
        T=open(f,encoding='utf8',errors='ignore').read()
        sec=T.split('## Speaker voices')[1].split('## Lines')[0] if '## Speaker voices' in T else ''
        for name,g in re.findall(r'(?m)^- \*\*(.+?)\*\*: (female|male)\b',sec): out[name]=g
    return out

def _match(chars,sp):
    for n,d in chars.items():
        if n==sp or n.endswith(' '+sp) or sp.endswith(' '+n) or sp in n.split(): return n,d
    return None,None

def judge(spk,chars,voices,has_note):
    F=[];W=[]
    for sp,units in sorted(spk.items()):
        cname,cd=_match(chars,sp)
        named=bool(cname) or len(sp.split())>=2
        g=(cd or {}).get('gender','').lower().split()[0] if (cd or {}).get('gender') else None
        unitf=(cd or {}).get('unit','')
        vg=voices.get(sp) or voices.get(cname or '')
        for u in sorted(units):
            pg=portrait_gender(u); un=P.uname(u)
            if named and u in DATA['workers'] and not WORKER_OK.search(unitf):
                F.append(f"worker_portrait: '{sp}' talks through the {un} portrait - a named character is no worker; give them their own unit (Civilian, Medic, a hero) or say why in 'Unit:'")
            if g in ('female','male') and pg in ('female','male') and g!=pg:
                F.append(f"portrait_gender: '{sp}' is {g} (Characters) but the {un} portrait has a {pg} unit voice")
            if vg and pg in ('female','male') and vg!=pg:
                F.append(f"voice_gender: '{sp}' has a {vg} TTS voice but the {un} portrait unit sounds {pg}")
            if unitf and not WORKER_OK.search(unitf) and un.lower().split()[-1] not in unitf.lower() and not any(w.lower() in un.lower() for w in re.findall(r'[A-Za-z]{4,}',unitf)):
                F.append(f"unit_declared: '{sp}' talks through {un}, but the design note says 'Unit: {unitf}'")
        if g in ('female','male') and vg and vg!=g: F.append(f"voice_gender: '{sp}' is {g} (Characters) but has a {vg} TTS voice")
        if has_note and named and (not cd or not cd.get('gender') or not cd.get('unit')):
            F.append(f"fields_missing: speaking character '{sp}' needs 'Gender:' and 'Unit:' in the design note's '## Characters' entry")
    if not spk: return ['OK   speaker_fit: no speaking characters']
    if F: return ['FAIL speaker_fit: '+'; '.join(dict.fromkeys(F))]
    return [f'OK   speaker_fit: {len(spk)} speaker(s); portraits, unit voices, TTS voices and the character list agree']

def run(path):
    from mission_model import notes_text
    v=P.MapView(path); notes=notes_text(path)
    return judge(map_speakers(v),characters(notes),voice_genders(path),bool(notes.strip()))

if __name__=='__main__':
    rc=0
    for p in sys.argv[1:]:
        print('###',p)
        for l in run(p): print(l); rc|=l.startswith('FAIL')
    sys.exit(rc)
