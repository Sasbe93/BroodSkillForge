"""Import a user-edited .scx/.scm into a sclib.Map, keeping the user's terrain, doodads, units and locations
(t1048: Sasbe edited Cold Reactor in ScmDraft and asked for a rework ON his map, not a rebuild from the generator).

    m, raw = load_scx(path)        # Map with mtxm/isom/dd2/units/locations/players from the file
    ... add units, locations, triggers, briefing with the normal sclib API ...
    m.keep_sections.update(...)    # optional extra overrides
    m.save(out, title, desc)       # THG2/TILE/MASK/UPRP/UPUS of the user's map are written back unchanged

Strings, triggers and the briefing are NOT imported (the mission script writes them again); location names are.
Null terrain tiles (MTXM 0 = black squares ScmDraft leaves when an ISOM edit has no matching tile) are reported by
repaired on import (fix_black=True, blacktiles.repair: edge-matched replacement of only those tiles, neighbours
unchanged; TILE nulls are synced from MTXM); m.black_fix lists (x, y, old, new). Check: tools/bw/check_black_tiles.py."""
import struct, os
import sclib

def chk_sections(path):
    from eudplib.bindings._rust import mpqapi
    d = bytes(mpqapi.MPQ.open(path).extract_file('staredit\\scenario.chk'))
    out = {}; order = []; i = 0
    while i + 8 <= len(d):
        k = d[i:i+4].decode('latin1'); n = struct.unpack_from('<i', d, i+4)[0]
        if n < 0 or i + 8 + n > len(d): break
        if k not in out: order.append(k)
        out[k] = d[i+8:i+8+n]; i += 8 + n
    return out, order

def chk_strings(S):
    if 'STRx' in S:
        st = S['STRx']; c = struct.unpack_from('<I', st)[0]; offs = struct.unpack_from(f'<{c}I', st, 4)
    else:
        st = S['STR ']; c = struct.unpack_from('<H', st)[0]; offs = struct.unpack_from(f'<{c}H', st, 2)
    return [''] + [st[o:].split(b'\0')[0].decode('utf-8', 'replace') for o in offs]

def load_scx(path, keep=('THG2', 'TILE', 'MASK', 'UPRP', 'UPUS'), fix_black=True):
    S, _ = chk_sections(path); strs = chk_strings(S)
    W, H = struct.unpack('<HH', S['DIM ']); ts = struct.unpack('<H', S['ERA '])[0] % 8
    m = sclib.Map(W, H, ts, 2)
    m.mtxm = S['MTXM']; m.isom = S['ISOM']
    m.dd2 = [S['DD2 '][i:i+8] for i in range(0, len(S.get('DD2 ', b'')), 8)]
    m.units = [S['UNIT'][i:i+36] for i in range(0, len(S['UNIT']), 36)]
    m._ser = max([struct.unpack_from('<I', u, 0)[0] for u in m.units] + [0])
    m.ownr = list(S['OWNR']); m.side = list(S['SIDE']); m.colr = list(S.get('COLR', bytes(range(8))))
    f = S['FORC']; m.forces = list(f[:8]); m.forceflags = list(f[16:20])
    m.forcenames = [strs[struct.unpack_from('<H', f, 8+2*i)[0]] if struct.unpack_from('<H', f, 8+2*i)[0] < len(strs) else '' for i in range(4)]
    for i in range(255):
        x0, y0, x1, y1, sn, fl = struct.unpack_from('<IIIIHH', S['MRGN'], i*20)
        if i == 63: continue
        if not sn and not (x0 or y0 or x1 or y1): continue
        name = strs[sn] if 0 < sn < len(strs) else f'Location {i+1}'
        m.mrgn[i] = struct.pack('<IIIIHH', x0, y0, x1, y1, m.S(name), fl)
        m.locs[name] = (i+1, x0/32, y0/32, x1/32, y1/32)
    m.keep_sections = {k: S[k] for k in keep if k in S}
    m.black_fix = []
    if fix_black:   # intake rule (t1049/t1052): black squares ScmDraft left are repaired on import, only those tiles
        import blacktiles
        T = blacktiles.Tileset(ts)
        m.mtxm, m.black_fix = blacktiles.repair(m.mtxm, W, H, T)
        if 'TILE' in m.keep_sections:
            m.keep_sections['TILE'] = blacktiles.sync_tile(m.mtxm, m.keep_sections['TILE'][:W*H*2], W, H, T)
        if m.black_fix: print(f'scximport: repaired {len(m.black_fix)} black (null) terrain tile(s): ' + ', '.join(f'({x},{y})' for x, y, _, _ in m.black_fix))
        assert not blacktiles.null_tiles(m.mtxm, T), 'null tiles left after repair'
    return m, S

def null_tiles(mtxm, cv5):
    """indices of MTXM tiles whose cv5 group is missing or whose megatile is 0 (drawn black in the game)"""
    ng = len(cv5)//52; out = []
    for i, t in enumerate(struct.unpack(f'<{len(mtxm)//2}H', mtxm)):
        g, v = (t >> 4) & 0x7FF, t & 15
        if g >= ng or struct.unpack_from('<H', cv5, g*52+20+v*2)[0] == 0: out.append(i)
    return out

def unit_rec(raw, owner=None, flags=None, uid=None, px=None, py=None, res=None):
    """copy of a 36-byte UNIT record with changed owner/state flags/type/position/resources"""
    b = bytearray(raw)
    if owner is not None: b[16] = owner
    if uid is not None: struct.pack_into('<H', b, 8, uid)
    if px is not None: struct.pack_into('<H', b, 4, px)
    if py is not None: struct.pack_into('<H', b, 6, py)
    if res is not None: struct.pack_into('<I', b, 20, res)
    if flags is not None:
        struct.pack_into('<H', b, 26, flags)
        struct.pack_into('<H', b, 12, struct.unpack_from('<H', b, 12)[0] | (0x1F if flags else 0))
    return bytes(b)

def patch_player_tech(sec, player, units_off=(), units_on=(), techs_res=(), techs_off=(), upg_start=None, upg_max=None):
    """per-player override inside generated PUNI/PTEx/PUPx bytes (sclib.tech_sections output).
    sec: dict with 'PUNI','PTEx','PUPx' (bytearrays). The player stops using the global defaults."""
    puni, ptex, pupx = sec['PUNI'], sec['PTEx'], sec['PUPx']
    # PUNI: 12x228 avail, 228 global, 12x228 use-default
    for u in range(228):
        if puni[228*12+228+player*228+u]:   # was default: copy global
            puni[player*228+u] = puni[228*12+u]
        puni[228*12+228+player*228+u] = 0
    for u in units_off: puni[player*228+u] = 0
    for u in units_on: puni[player*228+u] = 1
    # PTEx: 12x44 avail, 12x44 researched, 44 global avail, 44 global res, 12x44 use-default
    A, R, GA, GR, D = 0, 12*44, 24*44, 24*44+44, 24*44+88
    if ptex[D+player*44]:
        for t in range(44): ptex[A+player*44+t] = ptex[GA+t]; ptex[R+player*44+t] = ptex[GR+t]
    for t in range(44): ptex[D+player*44+t] = 0
    for t in techs_res: ptex[A+player*44+t] = 1; ptex[R+player*44+t] = 1
    for t in techs_off: ptex[A+player*44+t] = 0; ptex[R+player*44+t] = 0
    # PUPx: 12x61 max, 12x61 start, 61 global max, 61 global start, 12x61 use-default
    MX, ST, GM, GS, DF = 0, 12*61, 24*61, 24*61+61, 24*61+122
    if pupx[DF+player*61]:
        for g in range(61): pupx[MX+player*61+g] = pupx[GM+g]; pupx[ST+player*61+g] = pupx[GS+g]
    for g in range(61): pupx[DF+player*61+g] = 0
    for g, lv in (upg_max or {}).items(): pupx[MX+player*61+g] = lv
    for g, lv in (upg_start or {}).items():
        pupx[ST+player*61+g] = lv; pupx[MX+player*61+g] = max(pupx[MX+player*61+g], lv)

def tech_keep(m, patches):
    """generated tech sections (sclib.tech_sections(m.tech)) + per-player patches -> m.keep_sections
    (PUNI, PTEx, PUPx and the vanilla UPGR/PTEC copies). patches: {player: dict(kwargs of patch_player_tech)}"""
    pupx, ptex, puni, ptec = sclib.tech_sections(getattr(m, 'tech', None))
    sec = dict(PUNI=bytearray(puni), PTEx=bytearray(ptex), PUPx=bytearray(pupx))
    for p, kw in patches.items(): patch_player_tech(sec, p, **kw)
    px = bytes(sec['PTEx']); rows = lambda o, n: [px[o+i*44:o+i*44+24] for i in range(n)]
    ptec = b''.join(rows(0, 12)) + b''.join(rows(12*44, 12)) + px[24*44:24*44+24] + px[24*44+44:24*44+68] + b''.join(rows(24*44+88, 12))
    assert len(ptec) == 912
    m.keep_sections.update(PUNI=bytes(sec['PUNI']), PTEx=px, PUPx=bytes(sec['PUPx']),
                           UPGR=sclib._vanilla_pupg(bytes(sec['PUPx'])), PTEC=ptec)
