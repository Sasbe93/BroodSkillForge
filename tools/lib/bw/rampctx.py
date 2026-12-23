"""Context-matched ramp and cliff doodads (Owner feedback: "the Ice tileset has no ramps").

The pixel seam test (sclib._doodad_edge, seams.doodad_peaks, DOODAD_EDGE_PEAK=15) is right for flat decoration, but wrong
for ramp and cliff doodads on tilesets whose cliffs are dark rock against white ground: Blizzard's own Ice ramps measure
border steps of 47-59, so missionkit.auto_ramps/place_ramp found no Ice ramp at all and check 26 failed every Blizzard
Ice campaign map. A ramp or cliff doodad fits when the ring of tiles around it has the classes (high / low / edge) that
Blizzard's own placements of the same doodad have: data/bw/ramp_context_<tileset>.json.

    ctx = load(ts)                       # None when the tileset has no table (then the pixel test stays in charge)
    cl = classes(ts, mtxm, W, H, ctx)    # 'H'/'L'/'E' per tile
    ring_match(ctx, cl, W, H, did, x, y) # 0..1 share of ring tiles that match the template (x, y = top-left tile)
    need(ctx, did)                       # match a placement must reach (ramps 0.86, cliffs 0.95); the check accepts >= 0.65
    place_ramp_ctx(m, spot, top, ...)    # missionkit.auto_ramps fallback: best-matching ramp that links top and low ground
    place_cliff_ctx(m, spot, dids, ...)  # cave mouth / mine entrance in a cliff face
"""
import json, math, os, struct
import sclib
from sclib import doodad_catalog_all, TOOLS, TSNAMES
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'data', 'bw')
RAMP_NEED, CLIFF_NEED = 0.86, 0.95   # placement: what a clean generated placement reaches
CHECK_NEED = 0.65   # check 26: every ramp/cliff on Blizzard's 4 Ice campaign maps scores >= 0.65 (they hand-blend around
                    # some); a ramp pasted onto flat ground or the wrong cliff side scores about 0.3-0.5
_C = {}

def load(ts):
    if ts not in _C:
        p = os.path.join(DATA, f'ramp_context_{TSNAMES[ts]}.json')
        _C[ts] = json.load(open(p)) if os.path.exists(p) else None
    return _C[ts]

def is_ramp(ctx, did):
    return len(ctx['ramps'][str(did)]['ring']) >= 24          # 8x7/8x5/6x5/6x4 ramps have a 24-34 tile ring, 4x5/4x4/2x3 cliffs 14-22

def need(ctx, did): return RAMP_NEED if is_ramp(ctx, did) else CLIFF_NEED

def classes(ts, mtxm, W, H, ctx):
    cv5 = open(f'{TOOLS}/tileset/{TSNAMES[ts]}.cv5', 'rb').read()
    hi, lo = set(ctx['high']), set(ctx['low']); mt = struct.unpack(f'<{W*H}H', mtxm[:W*H*2]); out = []
    for v in mt:
        o = (v >> 4)*52
        t = struct.unpack_from('<H', cv5, o)[0] if o+2 <= len(cv5) else 0
        out.append('H' if t in hi else 'L' if t in lo else 'E')
    return out

def ring_match(ctx, cl, W, H, did, x, y):
    ring = ctx['ramps'][str(did)]['ring']; ok = n = 0
    for k, want in ring.items():
        dx, dy = map(int, k.split(',')); X, Y = x+dx, y+dy
        if not (0 <= X < W and 0 <= Y < H): continue          # map edge: not counted
        n += 1; ok += cl[Y*W+X] == want
    return ok/n if n else 0.0

def _cands(m, ctx, cl, dids, spot, radius, used, nd):
    cat, _ = doodad_catalog_all(m.ts); sx, sy = spot; out = []
    for did in dids:
        c = cat[did]; w, h = c['w'], c['h']; th = nd if nd is not None else need(ctx, did)
        for y in range(max(1, sy-radius), min(m.H-h-1, sy+radius+1)):
            for x in range(max(1, sx-radius), min(m.W-w-1, sx+radius+1)):
                if any((x+a, y+b) in used for a in range(w) for b in range(h)): continue
                s = ring_match(ctx, cl, m.W, m.H, did, x, y)
                if s >= th: out.append((-s, math.hypot(x-sx, y-sy), did, x, y))
    return sorted(out)

def _paste(m, did, x, y, mt, used, margin):
    cat, cv5 = doodad_catalog_all(m.ts); c = cat[did]; w, h = c['w'], c['h']
    for r in range(h):
        for col in range(w):
            if struct.unpack_from('<H', cv5, (c['g']+r)*52+20+col*2)[0]: mt[(y+r)*m.W+x+col] = (c['g']+r)*16+col
    for a in range(-margin, w+margin):
        for b in range(-margin, h+margin): used.add((x+a, y+b))
    if not hasattr(m, 'dd2'): m.dd2 = []
    m.dd2.append(struct.pack('<HHHBB', did, x*32+w*16, y*32+h*16, 12, 0))
    m.mtxm = struct.pack(f'<{m.W*m.H}H', *mt); m.ramp_cells = used

def place_ramp_ctx(m, spot, top, dids=None, radius=8, need_=None):
    """the ramp doodad whose Blizzard ring context best matches the map near spot (x, y = top-left tile) and whose
    walkable tiles link `top` (set of tile indices of the plateau, see plateau_top) to walkable ground outside it.
    Returns (did, x, y, match) or None."""
    ctx = load(m.ts); assert ctx, f'no ramp context table for tileset {m.ts}'
    if dids is None: dids = [int(k) for k in ctx['ramps'] if is_ramp(ctx, int(k))]
    cat, cv5 = doodad_catalog_all(m.ts); cl = classes(m.ts, m.mtxm, m.W, m.H, ctx)
    mt = list(struct.unpack(f'<{m.W*m.H}H', m.mtxm)); used = getattr(m, 'ramp_cells', set())
    fl = lambda tid: struct.unpack_from('<H', cv5, (tid >> 4)*52+2)[0]
    def nb(k):
        cx, cy = k % m.W, k//m.W
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if 0 <= cx+dx < m.W and 0 <= cy+dy < m.H: yield (cy+dy)*m.W+cx+dx
    for ns, _, did, x, y in _cands(m, ctx, cl, dids, spot, radius, used, need_):
        c = cat[did]; w, h = c['w'], c['h']
        nw = {(y+r)*m.W+x+col: (c['g']+r)*16+col for r in range(h) for col in range(w)
              if struct.unpack_from('<H', cv5, (c['g']+r)*52+20+col*2)[0]}
        wk = {k for k, v in nw.items() if not fl(v) & 4}
        seed = [k for k in wk if any(n not in nw and n in top for n in nb(k))]
        seen = set(seed); st = list(seed)
        while st:
            k = st.pop()
            for n in nb(k):
                if n in wk and n not in seen: seen.add(n); st.append(n)
        if not seed or not any(n not in nw and n not in top and not fl(mt[n]) & 4 for k in seen for n in nb(k)): continue
        _paste(m, did, x, y, mt, used, 2)
        return (did, x, y, round(-ns, 2))
    return None

def place_cliff_ctx(m, spot, dids, radius=6, need_=None):
    """a cliff doodad (cave mouth, mine entrance, ice fall) where its Blizzard ring context matches"""
    ctx = load(m.ts); assert ctx, f'no ramp context table for tileset {m.ts}'
    cl = classes(m.ts, m.mtxm, m.W, m.H, ctx); mt = list(struct.unpack(f'<{m.W*m.H}H', m.mtxm)); used = getattr(m, 'ramp_cells', set())
    c = _cands(m, ctx, cl, dids, spot, radius, used, need_)
    if not c: return None
    ns, _, did, x, y = c[0]; _paste(m, did, x, y, mt, used, 0)
    return (did, x, y, round(-ns, 2))

def plateau_top(m, ti, cx, cy, max_top=4000):
    """walkable high-ground tiles connected to (cx, cy) (any raised level); asserts the plateau is closed (no ramp yet)"""
    from collections import deque
    top = {cy*m.W+cx}; q = deque([(cx, cy)]); hi = ti.lvl(cx, cy) != 0
    assert ti.walk(cx, cy) and hi, ('plateau seed is not walkable high ground', cx, cy)
    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x+dx, y+dy; k = ny*m.W+nx
            if 0 <= nx < m.W and 0 <= ny < m.H and k not in top and ti.walk(nx, ny) and (ti.lvl(nx, ny) != 0) == hi:
                top.add(k); q.append((nx, ny))
    assert len(top) < max_top, ('plateau top not isolated', cx, cy, len(top))
    return top

def check(sec):
    """check-26 replacement for context doodads: [(did, (x, y), match, need)] of ramp/cliff doodads whose ring does not fit,
    and the set of DD2 indices that were judged here (seams.py skips their pixel test)."""
    W, H = struct.unpack('<HH', sec['DIM ']); ts = struct.unpack('<H', sec['ERA '])[0] & 7
    ctx = load(ts); bad = []; judged = set()
    if not ctx: return bad, judged
    cat, _ = doodad_catalog_all(ts); cl = None; dd = sec.get('DD2 ', b'')
    for j in range(0, len(dd), 8):
        did, px, py = struct.unpack_from('<HHH', dd, j)
        if str(did) not in ctx['ramps'] or did not in cat: continue
        if cl is None: cl = classes(ts, sec['MTXM'], W, H, ctx)
        c = cat[did]; x0, y0 = px//32-c['w']//2, py//32-c['h']//2
        s = ring_match(ctx, cl, W, H, did, x0, y0); judged.add(j//8)
        if s < CHECK_NEED: bad.append((did, (x0, y0), round(s, 2), CHECK_NEED))
    return bad, judged

def iso_poly(m, pts, terrain):
    """paint an ISOM brush on every diamond whose centre lies inside polygon pts (tile coords). Plateau faces along
    the iso diagonals (slope 1/2: dx = 2*dy) become the straight cliff runs that 8x5 ramps and cave mouths need;
    blob() faces are too ragged for them."""
    def inside(x, y):
        c = False; n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]; x2, y2 = pts[(i+1) % n]
            if (y1 > y) != (y2 > y) and x < x1+(y-y1)*(x2-x1)/(y2-y1): c = not c
        return c
    for dy in range(0, m.H+1):
        for dx in range(0, m.W//2+1):
            if (dx+dy) % 2 == 0 and inside(dx*2, dy): m.paint.append((dx, dy, terrain, 1))
