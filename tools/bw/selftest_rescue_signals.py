#!/usr/bin/env python3
"""Self-test for check_rescue_signals: known-good and known-bad synthetic maps."""
import os, sys, struct

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_rescue_signals as C


def act(t, loc=0, player=0, num=0, unit=0, count=0, flags=0x14):
    return struct.pack('<IIIIIIHBBB3x', loc, 0, 0, 0, player, num, unit, t, count, flags)


def cond(t, loc=0, player=0, qty=0, unit=0, cmp=0, res=0, flags=0x10):
    return struct.pack('<IIIHBBBBH', loc, player, qty, unit, cmp, t, res, flags, 0)


class M:
    def __init__(self):
        self.units, self.locs, self.trigs = [], {}, []
        self.own = [6, 5, 3, 3, 3, 0, 0, 0] + [0] * 4
        self.col = list(range(8))
        self.loc('Rescue', 18, 18, 27, 27)
        self.loc('Away', 32, 18, 36, 24)
        self.loc('North', 8, 40, 16, 48)
        self.loc('South', 40, 40, 48, 48)

    def unit(self, t, x, y, o):
        self.units.append(struct.pack('<IHHHHHHBBBBIHHII', len(self.units) + 1,
                                      x * 32 + 16, y * 32 + 16, t, 0, 0, 0x1F, o, 100, 100, 100, 0, 0, 0, 0, 0))

    def loc(self, name, x0, y0, x1, y1):
        self.locs[name] = (len(self.locs) + 1, x0, y0, x1, y1)

    def L(self, name):
        return self.locs[name][0]

    def T(self, cs, acts, owners=(0,)):
        c = b''.join(cs).ljust(320, b'\0')
        a = b''.join(acts).ljust(2048, b'\0')
        pl = bytearray(28)
        for o in owners:
            pl[o] = 1
        self.trigs.append(c + a + bytes(4) + bytes(pl))
        return len(self.trigs) - 1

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
        return {'DIM ': struct.pack('<HH', 64, 64), 'OWNR': bytes(self.own), 'COLR': bytes(self.col),
                'FORC': bytes([0, 1, 0, 2, 3, 3, 3, 3]) + bytes(12), 'STR ': table,
                'MRGN': b''.join(mr), 'UNIT': b''.join(self.units), 'TRIG': b''.join(self.trigs)}


COUNT = 0


def expect(name, m, notes='', fail=(), index=0):
    global COUNT
    res = C.analyze(m.S(), notes, GRID[0])
    text = '\n'.join(C.lines(res))
    if fail is None:
        ok = all(not r[2] for r in res)
    elif fail == ():
        ok = not res[index][2]
    else:
        ok = bool(res[index][2]) and all(f in '\n'.join(res[index][2]) for f in fail)
    if not ok:
        print('FAIL', name)
        print(text)
        sys.exit(1)
    COUNT += 1
    print('ok  ', name)


GRID = [None]


def rescue(activation='Rescue', transfer='Rescue', unit=229, count=0, who=229, cmp=0):
    m = M()
    m.unit(0, 3, 3, 0)
    m.unit(65, 20, 20, 2)
    m.unit(65, 21, 20, 2)
    m.unit(66, 22, 21, 2)
    m.T([cond(3, m.L(activation), 0, 1, who, cmp)],
        [act(48, m.L(transfer), 2, 0, unit, count)])
    return m


expect('whole group joins when any player unit reaches it', rescue(), fail=None)
m = rescue(); m.trigs = []
expect('native engine rescue needs no scripted transfer', m, fail=None)
expect('activation beside the group fails', rescue(activation='Away'), fail=('does not cover',))
expect('transfer region beside the group fails', rescue(transfer='Away'), fail=('contains none',))
expect('transfer of only one unit type fails', rescue(unit=65), fail=('leaves 1',))
expect('limited transfer count fails', rescue(count=1), fail=('transfers only 1',))
expect('hero-only activation fails', rescue(who=77), fail=('specific unit',))
expect('exact-count activation fails', rescue(cmp=10), fail=('exact number',))

m = rescue(activation='Away')
expect('documented rescue exception passes', m,
       'RESCUE_RELIABILITY_OK: P3 :: survivors are freed by activating a remote switch\n', fail=None)
expect('exception without a reason fails', m, 'RESCUE_RELIABILITY_OK: P3 :: ok\n', fail=('does not cover',))

m = rescue()
m.trigs = []
m.T([cond(3, m.L('Away'), 0, 1, 229)], [act(13, num=5, count=4)])
m.T([cond(11, cmp=2, res=5)], [act(48, m.L('Rescue'), 2, 0, 229)])
expect('switch chain follows the original activation location', m, fail=('does not cover',))
m.T([cond(3, m.L('Rescue'), 0, 1, 230)], [act(13, num=5, count=4)])
expect('reliable alternative activation path passes', m, fail=None)

m = rescue()
m.T([cond(22)], [act(38, 64, 0, m.L('Rescue'), 0)])
expect('moving the rescue activation location fails', m, fail=('is moved',))

m = rescue(activation='Away')
r = bytearray(m.trigs[0]); r[320 + 28] |= 2; m.trigs[0] = bytes(r)
expect('disabled transfer is ignored', m, fail=None)

m = M(); m.unit(65, 20, 20, 2)
m.T([cond(3, m.L('Away'), 2, 1, 65)], [act(48, m.L('Rescue'), 2, 0, 229)])
expect('condition on missing rescuable units fails', m, fail=('not met',))

m = M(); m.unit(0, 3, 3, 0); m.unit(65, 50, 50, 2)
g = [[x < 32 for x in range(64)] for y in range(64)]
GRID[0] = (64, 64, g)
expect('unreachable native rescue group fails', m, fail=('no ground route',))
g2 = [[True] * 64 for _ in range(64)]
GRID[0] = (64, 64, g2)
expect('reachable native rescue group passes', m, fail=None)
GRID[0] = None

m = M(); m.unit(77, 20, 20, 3); m.unit(0, 3, 3, 0); m.unit(65, 50, 50, 1)
expect('hero with a distinct colour passes', m, fail=None)
m.col[3] = m.col[1]
expect('hero sharing an enemy army colour fails', m, fail=('same colour',), index=1)
m = M(); m.col[3] = m.col[0]
m.T([cond(22)], [act(44, m.L('Rescue'), 3, 0, 77, 1)])
expect('trigger-created rescuable hero in player colour fails', m, fail=('same colour',), index=1)
m = M(); m.unit(77, 20, 20, 3)
m.T([cond(3, m.L('Rescue'), 0, 1, 229)], [act(48, m.L('Rescue'), 3, 0, 77)])
expect('giving a hero to the player loses its colour', m, fail=('normal player colour',), index=1)
expect('existing hero colour exception applies', m,
       'HERO_COLOR_SHARED: P4 :: no free colour remains in this mission\n', index=1)

NOTES = ('SIGNAL: North :: reinforcements :: shown at mission start and explained in the briefing\n'
         'SIGNAL: South :: extraction :: appears after rescue with a message and minimap ping\n')


def signals(a=196, b=198):
    m = M()
    m.unit(a, 10, 42, 11)
    m.unit(b, 42, 42, 11)
    return m


expect('distinct explained signals pass', signals(), NOTES, fail=None)
expect('distinct portal and pylon signals pass', signals(189, 156), NOTES, fail=None)
expect('identical signals with different purposes fail', signals(196, 196), NOTES, fail=('identical signals',), index=2)
expect('identical signals for the same purpose pass', signals(196, 196),
       NOTES.replace('extraction', 'reinforcements'), fail=None)
expect('unexplained signal fails', signals(), NOTES.splitlines()[0], fail=('no SIGNAL line',), index=2)
expect('placeholder signal explanation fails', signals(),
       NOTES + 'SIGNAL: Rescue :: <purpose> :: <when it activates and how the player learns it>\n',
       fail=('SIGNAL line needs',), index=2)
expect('signal declaration without a marker fails', signals(),
       NOTES + 'SIGNAL: Rescue :: arrival :: shown when the player reaches the eastern ridge\n',
       fail=('contains no beacon',), index=2)

m = signals(196, 196)
m.units[1] = struct.pack('<IHHHHHHBBBBIHHII', 2, 42 * 32 + 16, 42 * 32 + 16, 196, 0, 0, 0x1F, 0, 100, 100, 100, 0, 0, 0, 0, 0)
expect('different colours distinguish the same beacon type', m, NOTES, fail=None)

m = signals()
m.T([cond(22)], [act(39, m.L('North'), 11, m.L('Away'), 196)])
expect('moving a beacon fails', m, NOTES, fail=('moves signal',), index=2)
expect('documented signal exception passes', m, NOTES + 'SIGNAL_OK: North :: the travelling flare is explained in the briefing\n',
       index=2)

m = signals()
m.T([cond(22)], [act(38, m.L('North'), 11, m.L('North'), 196)])
expect('moving a declared signal location fails', m, NOTES, fail=('moves the signal location',), index=2)

m = M()
m.T([cond(22)], [act(44, m.L('North'), 11, 0, 196, 1)])
m.T([cond(12, qty=30)], [act(25, m.L('North'), 11, 0, 196), act(44, m.L('Away'), 11, 0, 196, 1)])
expect('removing and recreating a signal elsewhere fails', m,
       NOTES.splitlines()[0] + '\nSIGNAL: Away :: reinforcements :: shown later in the mission with a message\n',
       fail=('recreates it',), index=2)

m = signals()
m.T([cond(22)], [act(25, m.L('North'), 11, 0, 196)])
expect('removing a completed signal passes', m, NOTES, fail=None)

m = M()
m.T([cond(22)], [act(44, m.L('North'), 11, 0, 196, 1), act(13, num=7, count=4)])
m.T([cond(11, cmp=2, res=7)], [act(25, m.L('North'), 11, 0, 196), act(13, num=8, count=4)])
m.T([cond(11, cmp=2, res=8)], [act(44, m.L('South'), 11, 0, 196, 1)])
expect('switch-linked relocation fails', m, NOTES.replace('extraction', 'reinforcements'),
       fail=('recreates it',), index=2)

print(f'selftest_rescue_signals: {COUNT} passed')
