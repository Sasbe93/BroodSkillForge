#!/usr/bin/env python3
"""Repair black (null) terrain tiles of a user-supplied map (t1049/t1052).
   python3 tools/bw/fix_black_tiles.py MAP.scx [--out FIXED.scx] [--png before_after.png] [--json report.json]
Lists every null tile; with --out writes a copy whose MTXM and TILE have ONLY those tiles replaced by the best
edge-matched terrain tile (blacktiles.repair); everything else in the file (ISOM, doodads, sprites, units, triggers,
strings) stays byte-identical. Mission builders that import a map with scximport.load_scx get the same repair
automatically (m.black_fix lists it; pass it to the self-review). Never edits the input file."""
import sys, os, struct, json, argparse, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'lib', 'bw'), HERE]
from blacktiles import repair, before_after_png, Tileset, sync_tile

def chk_raw(path):
    from eudplib.bindings._rust import mpqapi
    return bytes(mpqapi.MPQ.open(path).extract_file('staredit\\scenario.chk'))

def patch_chk(d, sec, new):
    """replace the LAST section named sec (BW reads the last one) with same-size bytes"""
    i, last = 0, None
    while i + 8 <= len(d):
        k = d[i:i+4].decode('latin1'); n = struct.unpack_from('<i', d, i+4)[0]
        if k == sec: last = (i+8, n)
        i += 8 + max(n, 0)
    if not last: return d
    o, n = last; assert len(new) <= n
    return d[:o] + new + d[o+len(new):]

def main(a):
    d = chk_raw(a.map)
    from scximport import chk_sections
    S, _ = chk_sections(a.map); W, H = struct.unpack('<HH', S['DIM ']); ts = struct.unpack('<H', S['ERA '])[0] % 8; T = Tileset(ts)
    new, rep = repair(S['MTXM'][:W*H*2], W, H, T)
    print(f'{a.map}: {len(rep)} null tile(s)'); [print(f'  ({x}, {y}) {old:#06x} -> {nt:#06x}') for x, y, old, nt in rep]
    if a.json: json.dump([dict(x=x, y=y, old=old, new=nt) for x, y, old, nt in rep], open(a.json, 'w'), indent=1)
    if a.png and rep: before_after_png(S['MTXM'][:W*H*2], new, W, H, T, [(x, y) for x, y, _, _ in rep], a.png); print('wrote', a.png)
    if a.out and (rep or ('TILE' in S and sync_tile(new, S['TILE'][:W*H*2], W, H, T) != S['TILE'][:W*H*2])):
        d2 = patch_chk(d, 'MTXM', new)
        if 'TILE' in S:
            d2 = patch_chk(d2, 'TILE', sync_tile(new, S['TILE'][:W*H*2], W, H, T))
        shutil.copy(a.map, a.out)
        from eudplib.bindings._rust import mpqapi
        import tempfile
        tmp = tempfile.mktemp(suffix='.chk'); open(tmp, 'wb').write(d2)
        mq = mpqapi.MPQ.open(a.out); mq.add_file('staredit\\scenario.chk', tmp, True); del mq; os.remove(tmp)
        print('wrote', a.out, '(only MTXM/TILE changed)')
    return 0

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('map'); p.add_argument('--out'); p.add_argument('--png'); p.add_argument('--json')
    sys.exit(main(p.parse_args()))
