"""terrain seam check: tile-only doodads are pasted as hard rectangles (ISOM itself always blends).
For each DD2 doodad compare the colour of its outer minitile ring with the touching minitiles of the
neighbouring tiles. Blended/ground-matching doodads score ~1.5-4.5; visible rectangles score >6
(LY3 screenshot: the rock patch and dark plating scored 13-26)."""
import sys,struct,numpy as np
sys.path.insert(0,'tools/lib/bw')
import sclib, rampctx
_F={}
def tilefeat(mtxm,W,H,ts,cv5):
    if ts not in _F: _F[ts]=sclib._megafeat(ts)
    F=_F[ts]; mt=struct.unpack(f'<{W*H}H',mtxm)
    mega=np.array([struct.unpack_from('<H',cv5,(v>>4)*52+20+(v&15)*2)[0] if (v>>4)*52+52<=len(cv5) else 0 for v in mt]).reshape(H,W)
    return F[np.minimum(mega,len(F)-1)].reshape(H,W,4,4,3)
def border_edges(f,x0,y0,w,h,skip=None):
    H,W=f.shape[:2]; e=[]; sk=skip or ()
    for y in range(y0,y0+h):
        if 0<x0<W and 0<=y<H and (x0-1,y) not in sk: e.append(float(np.abs(f[y,x0-1,:,3]-f[y,x0,:,0]).mean()))
        if 0<x0+w<W and 0<=y<H and (x0+w,y) not in sk: e.append(float(np.abs(f[y,x0+w-1,:,3]-f[y,x0+w,:,0]).mean()))
    for x in range(x0,x0+w):
        if 0<y0<H and 0<=x<W and (x,y0-1) not in sk: e.append(float(np.abs(f[y0-1,x,3,:]-f[y0,x,0,:]).mean()))
        if 0<y0+h<H and 0<=x<W and (x,y0+h) not in sk: e.append(float(np.abs(f[y0+h-1,x,3,:]-f[y0+h,x,0,:]).mean()))
    return e
def _ramp_doodad_cells(dd,cat):
    """Map each ramp-sized DD2 index (>=5x4) to its tile footprint so composite ramp halves do not seam-penalize each other."""
    by_idx={}
    for j in range(0,len(dd),8):
        did,px,py=struct.unpack_from('<HHH',dd,j); c=cat.get(did)
        if not c or c['w']<5 or c['h']<4: continue
        x0=px//32-c['w']//2; y0=py//32-c['h']//2
        by_idx[j//8]={(x0+a,y0+b) for a in range(c['w']) for b in range(c['h'])}
    return by_idx
def rect_score(f,x0,y0,w,h):
    e=border_edges(f,x0,y0,w,h)
    return float(np.mean(e)) if e else 0.0
def _ice_deco_ok(ts,e,thr=6.0):
    # On Ice (ts==6), bright snow (~153) beside dark rock/rubble art (~40) gives 25-88 colour steps where the art
    # crosses a bounding-box edge, even when the doodad sits on its native terrain. A true wrong-ground paste (Snow on
    # Dirt/Ice, High Snow on Low Snow) matches 0/n edges, whereas Blizzard's Ice deco placements match >=1/3 (>=2 edges).
    return ts==6 and len(e)>=4 and sum(v<=thr for v in e)>=max(2,len(e)/3)
def doodad_seams(sec,thr=6.0):
    W,H=struct.unpack('<HH',sec['DIM ']);ts=struct.unpack('<H',sec['ERA '])[0]&7
    cv5=open(f'{sclib.TOOLS}/tileset/{sclib.TSNAMES[ts]}.cv5','rb').read()
    cat,_=sclib.doodad_catalog_all(ts); f=tilefeat(sec['MTXM'],W,H,ts,cv5); bad=[]
    dd=sec.get('DD2 ',b'')
    # ramp/cliff doodads of a tileset with a context table (Ice: dark rock against white snow, Blizzard's own ramps step
    # 47-59) are judged by their ring context, not by colour steps (rampctx.check)
    cbad,judged=rampctx.check(sec); bad+=[(did,xy,0,0,f'ring {s}<{n}') for did,xy,s,n in cbad]
    rcells=_ramp_doodad_cells(dd,cat)
    for j in range(0,len(dd),8):
        idx=j//8; did,px,py=struct.unpack_from('<HHH',dd,j); c=cat.get(did)
        if not c or idx in judged: continue
        skip=set().union(*(cells for k,cells in rcells.items() if k!=idx)) if idx in rcells else None
        x0=px//32-c['w']//2; y0=py//32-c['h']//2; e=border_edges(f,x0,y0,c['w'],c['h'],skip=skip)
        sc=float(np.mean(e)) if e else 0.0
        if sc>thr and not _ice_deco_ok(ts,e,thr): bad.append((did,(x0,y0),c['w'],c['h'],round(sc,1)))
    return bad

def doodad_peaks(sec,thr=15.0):
    """max single border-edge colour step per tile doodad; >thr = visible hard seam (measured: ramp/rock blocks 16-28)"""
    W,H=struct.unpack('<HH',sec['DIM ']);ts=struct.unpack('<H',sec['ERA '])[0]&7
    cv5=open(f'{sclib.TOOLS}/tileset/{sclib.TSNAMES[ts]}.cv5','rb').read()
    cat,_=sclib.doodad_catalog_all(ts); f=tilefeat(sec['MTXM'][:W*H*2],W,H,ts,cv5); bad=[]
    dd=sec.get('DD2 ',b'')
    _cbad,judged=rampctx.check(sec)   # context doodads: reported once, by doodad_seams
    rcells=_ramp_doodad_cells(dd,cat)
    for j in range(0,len(dd),8):
        idx=j//8; did,px,py=struct.unpack_from('<HHH',dd,j); c=cat.get(did)
        if not c or idx in judged: continue
        skip=set().union(*(cells for k,cells in rcells.items() if k!=idx)) if idx in rcells else None
        x0=px//32-c['w']//2; y0=py//32-c['h']//2; w,h=c['w'],c['h']; e=border_edges(f,x0,y0,w,h,skip=skip)
        if e and max(e)>thr and not _ice_deco_ok(ts,e): bad.append((did,(x0,y0),round(float(max(e)),1)))
    return bad
