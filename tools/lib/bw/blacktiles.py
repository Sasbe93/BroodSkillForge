"""Black (null) terrain tiles: find and repair.  (t1049/t1052/t1060/t1085)

A MTXM tile is 'null' when its cv5 group does not exist or its megatile index is 0: StarCraft draws it as a black
square. ScmDraft leaves such tiles when an ISOM brush edit has no matching tile. repair() replaces ONLY those tiles
with a terrain tile (no doodad group) matching the dominant surrounding CV5 terrain_type whose 1-pixel borders best
match the existing neighbours (sum of absolute RGB differences, averaged over known sides, small bonus for tiles the
map already uses); it iterates from cluster edges inwards. Neighbouring tiles, ISOM, doodads and units stay untouched.

    from blacktiles import null_tiles, repair
    idx = null_tiles(mtxm_bytes, tileset)                 # list of tile indices (y*W+x)
    new_mtxm, report = repair(mtxm_bytes, W, H, tileset)  # report: [(x, y, old_tile, new_tile)]
Apply the same values to TILE (the editor copy of MTXM) so ScmDraft shows the repair too (scximport does this)."""
import os, struct, collections
import numpy as np
TOOLS = os.path.dirname(os.path.abspath(__file__))
TSNAMES = ['badlands', 'platform', 'install', 'ashworld', 'jungle', 'desert', 'ice', 'twilight']

class Tileset:
    def __init__(s, ts):
        name = TSNAMES[ts] if isinstance(ts, int) else ts
        T = os.path.join(TOOLS, 'tileset', name)
        s.cv5 = open(T + '.cv5', 'rb').read(); s.vr4 = open(T + '.vr4', 'rb').read(); s.wpe = open(T + '.wpe', 'rb').read()
        s.vx4 = open(T + '.vx4ex', 'rb').read() if os.path.exists(T + '.vx4ex') else None
        if s.vx4 is None: s.vx4_16 = open(T + '.vx4', 'rb').read()
        s.pal = np.array([[s.wpe[i*4], s.wpe[i*4+1], s.wpe[i*4+2]] for i in range(256)], np.uint8)
        s.ng = len(s.cv5) // 52; s._c = {}
    def terrain_type(s, t):
        g = (t >> 4) & 0x7FF
        if g >= s.ng: return None
        return struct.unpack_from('<H', s.cv5, g*52)[0]
    def mega(s, t):
        g, v = (t >> 4) & 0x7FF, t & 15
        if g >= s.ng: return None
        return struct.unpack_from('<H', s.cv5, g*52+20+v*2)[0]
    def is_null(s, t): return s.mega(t) in (None, 0)
    def rgb(s, t):
        if t in s._c: return s._c[t]
        mi = s.mega(t); buf = np.zeros((32, 32), np.uint8)
        if mi:
            for j in range(16):
                if s.vx4 is not None: r = struct.unpack_from('<I', s.vx4, mi*64+j*4)[0]; fl, mn = r & 1, r >> 1
                else: r = struct.unpack_from('<H', s.vx4_16, mi*32+j*2)[0]; fl, mn = r & 1, r >> 1
                blk = np.frombuffer(s.vr4[mn*64:mn*64+64], np.uint8).reshape(8, 8)
                if fl: blk = blk[:, ::-1]
                buf[(j//4)*8:(j//4)*8+8, (j % 4)*8:(j % 4)*8+8] = blk
        im = s.pal[buf]; s._c[t] = im; return im
    def candidates(s):
        out, seen = [], set()
        for g in range(2, s.ng):
            typ = struct.unpack_from('<H', s.cv5, g*52)[0]
            if typ == 1: continue                      # doodad groups never fill terrain holes
            for v in range(16):
                mi = struct.unpack_from('<H', s.cv5, g*52+20+v*2)[0]
                if mi and mi not in seen: seen.add(mi); out.append((g << 4) | v)
        return out

def null_tiles(mtxm, ts):
    T = ts if isinstance(ts, Tileset) else Tileset(ts)
    return [i for i, t in enumerate(struct.unpack(f'<{len(mtxm)//2}H', mtxm)) if T.is_null(t)]

def _dominant_terrain_types(x, y, W, H, mt, fixed, nullset, T):
    """Weighted CV5 terrain_type of non-null, non-doodad neighbours (orthogonal weight 2, diagonal weight 1)."""
    for rad in (1, 2, 3):
        weights = collections.Counter()
        for dy in range(-rad, rad + 1):
            for dx in range(-rad, rad + 1):
                if dx == 0 and dy == 0: continue
                nx, ny = x + dx, y + dy
                if not (0 <= nx < W and 0 <= ny < H): continue
                j = ny * W + nx
                if j in nullset and j not in fixed: continue
                t = fixed.get(j, mt[j])
                tt = T.terrain_type(t)
                if tt is None or tt == 1: continue
                wt = 2 if (abs(dx) + abs(dy) == 1) else 1
                weights[tt] += wt
        if weights:
            top_w = weights.most_common(1)[0][1]
            return {tt for tt, w in weights.items() if w == top_w}
    return None

def repair(mtxm, W, H, ts, E=1):
    T = ts if isinstance(ts, Tileset) else Tileset(ts)
    mt = list(struct.unpack(f'<{W*H}H', mtxm)); nulls = [i for i, t in enumerate(mt) if T.is_null(t)]
    if not nulls: return mtxm, []
    C = T.candidates(); imgs = np.stack([T.rgb(t).astype(np.int32) for t in C])
    cand_tt = np.array([T.terrain_type(t) for t in C])
    used = set(mt); bonus = np.array([0.0 if t in used else 2.0 for t in C])
    # Exact adjacent border strips (without mirror-reversing E>1 across the seam)
    eL, eR, eT, eB = imgs[:, :, :E, :], imgs[:, :, -E:, :], imgs[:, :E, :, :], imgs[:, -E:, :, :]
    nullset = set(nulls); fixed = {}
    for _ in range(8):
        progressed = False
        # Process boundary null tiles (most known orthogonal neighbours) first so clusters fill cleanly inward
        order = sorted([i for i in nulls if i not in fixed], key=lambda i: -sum(
            1 for dx, dy in ((-1,0),(1,0),(0,-1),(0,1))
            if 0 <= (i%W)+dx < W and 0 <= (i//W)+dy < H and (((i//W)+dy)*W+(i%W)+dx not in nullset or ((i//W)+dy)*W+(i%W)+dx in fixed)))
        for i in order:
            x, y = i % W, i // W; cost = np.zeros(len(C)); nn = 0
            def nb(xx, yy):
                if not (0 <= xx < W and 0 <= yy < H): return None
                j = yy*W+xx
                if j in nullset and j not in fixed: return None
                return T.rgb(fixed.get(j, mt[j])).astype(np.int32)
            n = nb(x-1, y)
            if n is not None: cost += np.abs(eL - n[None, :, -E:, :]).mean(axis=(1, 2, 3)); nn += 1
            n = nb(x+1, y)
            if n is not None: cost += np.abs(eR - n[None, :, :E, :]).mean(axis=(1, 2, 3)); nn += 1
            n = nb(x, y-1)
            if n is not None: cost += np.abs(eT - n[None, -E:, :, :]).mean(axis=(1, 2, 3)); nn += 1
            n = nb(x, y+1)
            if n is not None: cost += np.abs(eB - n[None, :E, :, :]).mean(axis=(1, 2, 3)); nn += 1
            if nn == 0: continue
            dom_tts = _dominant_terrain_types(x, y, W, H, mt, fixed, nullset, T)
            score = cost / nn + bonus
            if dom_tts:
                mask = np.isin(cand_tt, list(dom_tts))
                if mask.any():
                    score = np.where(mask, score, 1e9)
            fixed[i] = C[int(np.argmin(score))]
            progressed = True
        if not progressed: break
    rep = [(i % W, i // W, mt[i], fixed[i]) for i in nulls if i in fixed]
    for i, t in fixed.items(): mt[i] = t
    return struct.pack(f'<{W*H}H', *mt), rep

def render(mtxm, W, ts, box):
    T = ts if isinstance(ts, Tileset) else Tileset(ts)
    mt = struct.unpack(f'<{len(mtxm)//2}H', mtxm); x0, y0, x1, y1 = box
    out = np.zeros(((y1-y0)*32, (x1-x0)*32, 3), np.uint8)
    for y in range(y0, y1):
        for x in range(x0, x1): out[(y-y0)*32:(y-y0+1)*32, (x-x0)*32:(x-x0+1)*32] = T.rgb(mt[y*W+x])
    return out

def before_after_png(before, after, W, H, ts, fixed_xy, png):
    """sheet of every cluster of repaired tiles: before | after | after with the repaired tiles outlined red"""
    from PIL import Image, ImageDraw
    T = ts if isinstance(ts, Tileset) else Tileset(ts); cl = []
    for p in sorted(fixed_xy):
        for c in cl:
            if any(abs(p[0]-q[0]) <= 4 and abs(p[1]-q[1]) <= 4 for q in c): c.append(p); break
        else: cl.append([p])
    panels = []
    for c in cl:
        xs, ys = [p[0] for p in c], [p[1] for p in c]
        box = (max(0, min(xs)-3), max(0, min(ys)-3), min(W, max(xs)+4), min(H, max(ys)+4))
        ia, ib = Image.fromarray(render(before, W, T, box)), Image.fromarray(render(after, W, T, box)); ic = ib.copy(); d = ImageDraw.Draw(ic)
        for x, y in c: d.rectangle([(x-box[0])*32, (y-box[1])*32, (x-box[0]+1)*32-1, (y-box[1]+1)*32-1], outline=(255, 0, 0), width=2)
        w, h = ia.size; P = Image.new('RGB', (w*3+20, h+18), (30, 30, 30)); P.paste(ia, (0, 18)); P.paste(ib, (w+10, 18)); P.paste(ic, (2*w+20, 18))
        ImageDraw.Draw(P).text((2, 2), f'tiles x {box[0]}..{box[2]-1}, y {box[1]}..{box[3]-1}: before | after | after (repaired tiles red)', fill=(255, 255, 0))
        panels.append(P)
    if not panels: return None
    Wd = max(p.width for p in panels); Hd = sum(p.height+6 for p in panels)
    sheet = Image.new('RGB', (Wd, Hd)); y = 0
    for p in panels: sheet.paste(p, (0, y)); y += p.height+6
    k = min(1.0, 2400/sheet.height); sheet = sheet.resize((max(1, int(sheet.width*k)), max(1, int(sheet.height*k)))); sheet.save(png)
    return len(cl)

def sync_tile(mtxm, tile, W, H, ts):
    """TILE (the editor's copy) with every null entry replaced by the MTXM tile at that spot: ScmDraft redraws and
    only re-writes TILE when ISOM changes, so leaving TILE null leaves ScmDraft showing black."""
    T = ts if isinstance(ts, Tileset) else Tileset(ts)
    mt = struct.unpack(f'<{W*H}H', mtxm); tl = list(struct.unpack(f'<{W*H}H', tile))
    return struct.pack(f'<{W*H}H', *[mt[i] if T.is_null(tl[i]) else tl[i] for i in range(W*H)])
