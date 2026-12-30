#!/usr/bin/env python3
"""Known-good / known-bad fixtures for checks 85-87 (editor variant, Give Units captures, defence starting army).
Every case is asserted on its own."""
import os, sys, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_playtest_audit as C

FAILS = []
N = 0


def case(name, ok, detail=''):
    global N
    N += 1
    print(('ok   ' if ok else 'FAIL ') + name + ('' if ok else '\n' + detail))
    if not ok:
        FAILS.append(name)


def act(t, loc=0, player=0, num=0, unit=0, count=0):
    return struct.pack('<IIIIIIHBBB3x', loc, 0, 0, 0, player, num, unit, t, count, 0x14)


class M:
    def __init__(self):
        self.units, self.locs, self.trigs = [], {}, []
        self.own = [6, 5, 3, 0, 0, 0, 0, 7] + [0] * 4

    def unit(self, t, x, y, o):
        self.units.append(struct.pack('<IHHHHHHBBBBIHHII', len(self.units) + 1,
                                      x * 32 + 16, y * 32 + 16, t, 0, 0, 0x1F, o, 100, 100, 100, 0, 0, 0, 0, 0))

    def loc(self, name, x0, y0, x1, y1):
        self.locs[name] = (len(self.locs) + 1, x0, y0, x1, y1)
        return self.locs[name][0]

    def T(self, acts):
        a = b''.join(acts).ljust(2048, b'\0')
        pl = bytearray(28)
        pl[0] = 1
        self.trigs.append(bytes(320) + a + bytes(4) + bytes(pl))

    def S(self):
        names = list(self.locs)
        table = struct.pack('<H', len(names))
        offsets, body = [], b''
        start = 2 + 2 * len(names)
        for n in names:
            offsets.append(start + len(body))
            body += n.encode() + b'\0'
        table += b''.join(struct.pack('<H', o) for o in offsets) + body
        mr = [bytes(20) for _ in range(256)]
        for i, (n, v) in enumerate(self.locs.items()):
            _, x0, y0, x1, y1 = v
            mr[i] = struct.pack('<IIIIHH', x0 * 32, y0 * 32, x1 * 32, y1 * 32, i + 1, 0)
        return {'DIM ': struct.pack('<HH', 64, 64), 'OWNR': bytes(self.own), 'COLR': bytes(range(8)),
                'FORC': bytes([0, 1, 2, 3, 3, 3, 3, 2]) + bytes(12), 'STR ': table,
                'MRGN': b''.join(mr), 'UNIT': b''.join(self.units), 'TRIG': b''.join(self.trigs)}


def res(m, note):
    return '\n'.join(C.analyze(m.S(), note))


def has(text, prefix, word):
    return any(l.startswith(prefix) and word in l for l in text.splitlines())


# 85 editor variant
REQ = 'BUILD_QUALITY: required\n'
case('new map without TERRAIN_VARIANT fails', has(res(M(), REQ), 'FAIL', 'editor_variant'))
case('new map with classic variant passes', not has(res(M(), REQ + 'TERRAIN_VARIANT: classic :: user chose classic placement\n'), 'FAIL', 'editor_variant'))
case('new map with free variant passes', not has(res(M(), REQ + 'TERRAIN_VARIANT: free :: user chose free design\n'), 'FAIL', 'editor_variant'))
case('unknown variant name fails', has(res(M(), REQ + 'TERRAIN_VARIANT: maybe :: undecided\n'), 'FAIL', 'editor_variant'))
case('placeholder variant fails', has(res(M(), REQ + 'TERRAIN_VARIANT: <classic|free> :: <user choice>\n'), 'FAIL', 'editor_variant'))
case('older map without BUILD_QUALITY is not failed', not has(res(M(), ''), 'FAIL', 'editor_variant'))


# 86 Give Units captures
def rescue(extra_building=True):
    m = M()
    l = m.loc('Shrine', 20, 20, 28, 28)
    m.unit(65, 22, 22, 7)
    m.unit(65, 23, 22, 7)
    if extra_building:
        m.unit(174, 25, 25, 7)      # Protoss Temple
    m.T([act(48, l, 7, 0, 229)])
    return m


NOTE = 'REWARD_WHY: Reach the shrine :: the stranded squad joins you\n'
r = res(rescue(), NOTE)
case('Give Units that also hands over a building fails', has(r, 'FAIL', 'give_capture'), r)
case('the audit lists every captured unit', 'Protoss Zealot (P8)' in r and 'Protoss Temple (P8)' in r, r)
case('Give Units of units only passes', not has(res(rescue(False), NOTE), 'FAIL', 'give_capture'))
case('building named as reward in the design note passes',
     not has(res(rescue(), NOTE + 'REWARD_WHY: Shrine :: the temple joins you as a reward\n'), 'FAIL', 'give_capture'))
case('declared capture exception passes',
     not has(res(rescue(), NOTE + 'GIVE_CAPTURE_OK: Shrine :: the temple transfer is announced in the briefing\n'), 'FAIL', 'give_capture'))
case('capture exception without a reason fails',
     has(res(rescue(), NOTE + 'GIVE_CAPTURE_OK: Shrine :: ok\n'), 'FAIL', 'give_capture'))
m = rescue()
m.trigs = []
l = m.locs['Shrine'][0]
m.T([act(48, l, 7, 1, 229)])
case('Give Units to a computer player is not audited', not has(res(m, NOTE), 'FAIL', 'give_capture'))


# 87 defence starting army
HOLD = 'MISSION_TYPE: hold :: waves :: 1\n'


def defence(marines, zerglings, hatcheries=1):
    m = M()
    for i in range(marines):
        m.unit(0, 5 + i % 8, 5 + i // 8, 0)
    for i in range(zerglings):
        m.unit(37, 40 + i % 8, 40 + i // 8, 1)
    for i in range(hatcheries):
        m.unit(131, 50 + 4 * i, 50, 1)
    return m


r = res(defence(24, 6), HOLD)
case('defence mission whose starting army outweighs all enemies fails', has(r, 'FAIL', 'defence_start_army'), r)
case('defence mission with a stronger enemy passes', not has(res(defence(4, 30, 3), HOLD), 'FAIL', 'defence_start_army'))
case('non-defence mission is not judged', not has(res(defence(24, 6), 'MISSION_TYPE: conquest :: waves :: 1\n'), 'FAIL', 'defence_start_army'))
case('declared deliberate overpower passes',
     not has(res(defence(24, 6), HOLD + 'DEFENCE_START_ARMY_OK: the overwhelming force is the story premise\n'), 'FAIL', 'defence_start_army'))
case('overpower exception without a reason fails',
     has(res(defence(24, 6), HOLD + 'DEFENCE_START_ARMY_OK: yes\n'), 'FAIL', 'defence_start_army'))
case('survive mission type is judged too', has(res(defence(24, 6), 'MISSION_TYPE: survive :: waves :: 1\n'), 'FAIL', 'defence_start_army'))

print('RESULT ' + ('FAIL: ' + '; '.join(FAILS) if FAILS else 'OK') + ' (%d cases)' % N)
sys.exit(1 if FAILS else 0)
