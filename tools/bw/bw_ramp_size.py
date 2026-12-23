"""ramp_size: ramp clusters = connected tiles of ramp-sized doodad groups (>=4x3, CV5 type 1) touching a walkable level change.
Size = bounding box (long side, short side) in tiles.
Cliff decorations listed as non-ramps in data/bw/ramp_context_<tileset>.json (Ice cave mouths, ice falls, mine entrances,
crevasses: 4x4 and 2x3 doodads set into a cliff face) are not ramps: their coarse cv5 tile flags say 'walkable high
ground', so without a vf4 file they looked like 4x4 ramps and Blizzard's own Ice maps (EXPZerg Bonus, EXPZerg02)
failed with 'small ramps [(4, 4)]'."""
import sys,struct,os,numpy as np
from scipy import ndimage as nd
sys.path.insert(0,'tools/bw')
import predelivery_check as P, base_elevation as BE, resback
sys.path.insert(0,'tools/lib/bw')
import rampctx
def clusters(path):
    S=P.secs(path);h,w=BE.heights(S);H,W=h.shape
    era=struct.unpack('<H',S['ERA '][:2])[0]&7
    cv5=open(resback.TS+resback.ERA[era]+'.cv5','rb').read()
    mt=np.array(struct.unpack(f'<{W*H}H',(S.get('MTXM') or S['TILE'])[:2*W*H])).reshape(H,W)
    big=np.zeros((H,W),bool); ctx=rampctx.load(era)
    cliff={int(k) for k in (ctx or {}).get('ramps',{}) if not rampctx.is_ramp(ctx,int(k))}
    for g in np.unique(mt>>4):
        if g*52+18>len(cv5): continue
        typ,f,ov,scr,sn,u,did,dw,dh=struct.unpack_from('<9H',cv5,int(g)*52)
        if typ==1 and did and dw>=4 and dh>=3 and did not in cliff: big|=(mt>>4)==g
    ch=np.zeros((H,W),bool)
    for dy,dx in((0,1),(1,0)):
        a=w[:H-dy,:W-dx]&w[dy:,dx:]&(h[:H-dy,:W-dx]!=h[dy:,dx:]); ch[:H-dy,:W-dx]|=a; ch[dy:,dx:]|=a
    lab,n=nd.label(big,structure=np.ones((3,3)));out=[]
    for k in range(1,n+1):
        z=lab==k
        if not (z&ch).any(): continue
        ys,xs=np.nonzero(z); a,b=int(np.ptp(xs))+1,int(np.ptp(ys))+1
        if (z&w).sum()<6: continue
        out.append((max(a,b),min(a,b),int((z&ch).sum()),float(xs.mean()),float(ys.mean())))
    return sorted(out,reverse=True)
if __name__=='__main__':
    for p in sys.argv[1:]:
        try: c=clusters(p)
        except Exception as e: continue
        print(f'{os.path.basename(p)[:24]:24s} {len(c)} {c[:12]}')
def check(path):
    c=[x for x in clusters(path) if x[2]>=4]; ok=[x for x in c if x[0]>=8 and x[1]>=5]; F=[]
    # documented exemptions (small ramps the map owner placed himself in ScmDraft and wants kept):
    # <map>.ramp_ok.json beside the map: {"ramps":[{"at":[x,y],"reason":"..."}]}; a cluster within 4 tiles is exempt (printed)
    exf=os.path.splitext(path)[0]+'.ramp_ok.json'; ex=[]
    if os.path.exists(exf):
        import json
        for e in json.load(open(exf)).get('ramps',[]):
            hit=[x for x in c if x[0]<8 and abs(x[3]-e['at'][0])<=4 and abs(x[4]-e['at'][1])<=4]
            if hit and len(e.get('reason','').split())>=4: ex.append(f'EXEMPT ramp_size: small ramp {hit[0][:2]} at {tuple(e["at"])} - {e["reason"]}')
            c=[x for x in c if x not in hit]
    I=ex+[f'ramp_size ramps: {len(ok)}/{len(c)} ramp clusters normal size (>=8x5 tiles; calibrated on Remastered tilesets, classic/small-ramp tilesets use composite pairs); sizes {[x[:2] for x in c][:10]} (refs 18/19 >=35%, main ramps 8x6..16x11)']
    if not c: F.append('ramp_size: no ramps at all - bases on elevation need real full-size ramps')
    elif len(ok)<0.35*len(c): F.append(f'ramp_size: only {len(ok)}/{len(c)} ramps normal size (>=8x5); small ramps not allowed - use composite/large ramp groups')
    small=[x[:2] for x in c if x[0]<8]
    if small and len(c)<=8: F.append(f'ramp_size: small ramps {small} - use normal-size ramps only')
    return F,I
