#!/usr/bin/env python3
"""black_tiles: FAIL when the map has null terrain tiles (MTXM tile without a cv5 group or with megatile 0: drawn as
black squares in the game; ScmDraft leaves them after ISOM edits; t1049/t1052).  Repair: tools/bw/fix_black_tiles.py
(intake of user maps does it automatically in scximport.load_scx).
   python3 tools/bw/check_black_tiles.py MAP.scx"""
import sys, os, struct
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib', 'bw')]
from blacktiles import null_tiles

def run(path):
    from scximport import chk_sections
    S, _ = chk_sections(path)
    W, H = struct.unpack('<HH', S['DIM ']); ts = struct.unpack('<H', S['ERA '])[0] % 8
    R = []
    for sec in ('MTXM', 'TILE'):
        if sec not in S: continue
        n = null_tiles(S[sec][:W*H*2], ts)
        if sec == 'TILE' and not n: continue
        xy = [(i % W, i // W) for i in n]
        R.append(('FAIL' if n else 'OK  ') + f' black_tiles: {len(n)} null terrain tile(s) in {sec} (drawn black)' +
                 (f' at {xy[:12]}{" ..." if len(xy) > 12 else ""} - repair with tools/bw/fix_black_tiles.py' if n else ''))
    return R

if __name__ == '__main__':
    bad = False
    for p in sys.argv[1:]:
        print('###', p)
        for l in run(p): print(l); bad |= l.startswith('FAIL')
    sys.exit(1 if bad else 0)
