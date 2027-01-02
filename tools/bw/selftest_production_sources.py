#!/usr/bin/env python3
"""Saved-map and sketch fixtures: enemy pressure units match their production buildings and tech."""
import contextlib
import io
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path[:0] = [os.path.join(ROOT, p) for p in ('tools/bw', 'tools/lib/bw', 'tools/lib', 'tools/ranked/bw')]
import check_production_sources as C
import sclib

TMP = tempfile.mkdtemp(prefix='production_sources_')
COUNT = 0
FAILS = []


def B(n):
    i = C.lookup(C.BUILDINGS, n)
    assert i is not None, n
    return i


def scenario(buildings=(), waves=(), player=1, addons=(), ai=False, far=False):
    m = sclib.Map(96, 96, 0, 2)
    m.build_terrain()
    m.ownr = [6, 5, 5, 0, 0, 0, 0, 0] + [0] * 4
    m.side = [1, 2, 2] + [7] * 9
    m.forces = [0, 1, 1, 3, 3, 3, 3, 3]
    m.startres = {0: (200, 50)}
    m.hyper = False
    m.unit(sclib.STARTLOC, 8, 86, 0)
    m.unit(106, 8, 80, 0)
    for k, b in enumerate(buildings):
        x = (4 if far else 48) + (k % 5) * 8
        y = (4 if far else 48) + (k // 5) * 8
        m.unit(B(b), x, y, 1)
        for parent, addon in addons:
            if parent == b:
                m.addon(B(addon), x, y, 1)
    m.loc('Enemy Base', 44, 44, 90, 90)
    m.loc('Other Base', 30, 4, 38, 12)
    acts = []
    for u in waves:
        i = C.lookup(C.UNITS, u)
        assert i is not None, u
        acts.append(m.create(player, i, 1, m.L('Enemy Base')))
    if acts:
        m.T([0], [m.ET(120)], acts)
    if ai:
        m.town_ai(1, 'ZMEx', (60, 60))
    return m


def audit(producer, units, tech='none', player='P2', source='Enemy Base'):
    return 'WAVE_SOURCE: %s :: building :: enemy units march out from the base buildings :: %s :: %s -> %s :: tech %s' % (
        source, player, producer, units, tech)


def save(m, lines, strict=True):
    global COUNT
    COUNT += 1
    d = os.path.join(TMP, str(COUNT))
    os.makedirs(d)
    p = os.path.join(d, 'Fixture.scx')
    with open(os.path.join(d, 'Design_Note_Fixture.md'), 'w', encoding='utf8') as f:
        f.write(('BUILD_QUALITY: required\n' if strict else '') + '\n'.join(lines) + '\n')
    with contextlib.redirect_stdout(io.StringIO()):
        m.save(p, 'Fixture', 'Production fixture')
    return p


def check(label, lines, bad=None):
    failed = [x for x in lines if x.startswith('FAIL')]
    good = not failed if bad is None else any(bad.lower() in x.lower() for x in failed)
    print(('ok   ' if good else 'FAIL ') + label)
    if not good:
        print('     ', lines)
        FAILS.append(label)


def case(label, m, lines, bad=None, strict=True):
    check(label, C.run(save(m, lines, strict)), bad)


PTOSS = ['Nexus', 'Pylon', 'Gateway', 'Cybernetics Core', 'Stargate', 'Fleet Beacon', 'Arbiter Tribunal']


def main():
    case('Protoss Stargate with tech produces combat air', scenario(PTOSS, ['Scout', 'Carrier', 'Arbiter']),
         [audit('Stargate', 'Scouts, Carriers, Arbiters', 'Fleet Beacon, Arbiter Tribunal')])
    for producer in ('Gateway', 'Observatory', 'Cybernetics Core', 'Robotics Facility'):
        case('Protoss %s cannot produce combat air' % producer, scenario(PTOSS + ['Observatory', 'Robotics Facility']),
             [audit(producer, 'combat air')], 'does not produce combat air')
        case('Protoss %s cannot produce Scouts' % producer, scenario(PTOSS + ['Observatory', 'Robotics Facility']),
             [audit(producer, 'Scouts')], 'cannot produce')
    case('Robotics Facility supports Observers', scenario(['Nexus', 'Robotics Facility', 'Observatory'], ['Observer']),
         [audit('Robotics Facility', 'Observers', 'Observatory')])
    case('Carrier needs Fleet Beacon in the audit', scenario(PTOSS, ['Carrier']),
         [audit('Stargate', 'Carriers')], 'Fleet Beacon')
    case('listed Fleet Beacon must exist on the map', scenario(PTOSS[:5], ['Carrier']),
         [audit('Stargate', 'Carriers', 'Fleet Beacon')], 'lacks required')
    case('producer far from the claimed base fails', scenario(['Gateway'], ['Zealot'], far=True),
         [audit('Gateway', 'Zealots')], 'within 16 tiles')
    case('another player owning the producer does not count', scenario([], ['Zealot']),
         [audit('Gateway', 'Zealots')], 'has no')

    case('Terran Factory with attached Machine Shop', scenario(['Factory'], ['Siege Tank (Tank Mode)'], addons=[('Factory', 'Machine Shop')]),
         [audit('Factory', 'Tanks', 'Machine Shop')])
    case('Terran tank without declared Machine Shop fails', scenario(['Factory'], ['Siege Tank (Tank Mode)'], addons=[('Factory', 'Machine Shop')]),
         [audit('Factory', 'Tanks')], 'Machine Shop')
    case('Terran detached Machine Shop fails', scenario(['Factory', 'Machine Shop'], ['Siege Tank (Tank Mode)']),
         [audit('Factory', 'Tanks', 'Machine Shop')], 'not attached')
    case('Terran Starport supports Battlecruisers', scenario(['Starport', 'Science Facility'], ['Battlecruiser'],
         addons=[('Starport', 'Control Tower'), ('Science Facility', 'Physics Lab')]),
         [audit('Starport', 'Battlecruisers', 'Control Tower, Physics Lab')])
    case('Terran Barracks cannot produce tanks', scenario(['Barracks'], ['Siege Tank (Tank Mode)']),
         [audit('Barracks', 'Tanks')], 'cannot produce')

    zerg = ['Lair', 'Spawning Pool', 'Hydralisk Den']
    case('Zerg Lair produces for a script player', scenario(zerg, ['Zergling', 'Hydralisk'], player=2),
         [audit('Lair', 'Zerglings, Hydralisks', 'Spawning Pool, Hydralisk Den', player='P3/P2')])
    case('Zerg AI without audit fails', scenario(zerg, ai=True), [], 'runs an enemy AI')
    case('Zerg AI with audit passes', scenario(zerg, ai=True), [audit('Lair', 'Hydralisks', 'Hydralisk Den')])
    case('Zerg missing tech fails', scenario(['Hatchery'], ['Hydralisk']),
         [audit('Hatchery', 'Hydralisks', 'Hydralisk Den')], 'lacks required')

    trigger = 'WAVE_SOURCE: Enemy Base :: cave :: the player sees units emerge from the cave mouth :: P2 :: trigger -> Marines :: visible units walk out of the open cave as reinforcements'
    case('explained visible trigger source passes', scenario([], ['Marine']), [trigger])
    case('trigger source without explanation fails', scenario([], ['Marine']), [trigger.split(' :: visible')[0] + ' :: visible x'], 'trigger source needs')
    case('auditing another location does not cover a wave', scenario(['Gateway'], ['Zealot']),
         [audit('Gateway', 'Zealots', source='Other Base')], 'no production or trigger audit')
    case('undeclared unit in an actual wave fails', scenario(['Gateway', 'Cybernetics Core'], ['Zealot', 'Dragoon']),
         [audit('Gateway', 'Zealots')], 'no production or trigger audit')
    legacy = 'WAVE_SOURCE: Enemy Base :: building :: enemy units leave the base'
    case('new map requires detailed audit', scenario(['Gateway'], ['Zealot']), [legacy], 'does not name its producer')
    case('older map remains compatible', scenario(['Gateway'], ['Zealot']), [legacy], strict=False)
    case('map without enemy pressure passes', scenario([]), ['WAVE_SOURCE: none :: no enemy pressure in this exploration mission'])

    d = os.path.join(TMP, 'sketch')
    os.makedirs(d)
    p = os.path.join(d, 'Sketch.md')
    for label, text, want in (
        ('good sketch passes', audit('Stargate', 'Carriers', 'Fleet Beacon'), 0),
        ('bad sketch fails', audit('Gateway', 'Carriers'), 1),
        ('legacy sketch fails', legacy, 1),
    ):
        with open(p, 'w', encoding='utf8') as f:
            f.write(text + '\n')
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools/bw/check_production_sources.py'), p], capture_output=True, text=True)
        check(label, [] if r.returncode == want else ['FAIL unexpected exit %d: %s' % (r.returncode, r.stdout + r.stderr)])

    path = save(scenario(['Gateway'], ['Scout']), [audit('Gateway', 'Scouts')])
    import predelivery_check
    with contextlib.redirect_stdout(io.StringIO()):
        lines = predelivery_check.run_safe(path)
    own = [x for x in lines if 'production_sources' in x]
    check('predelivery runs production source check', own, 'cannot produce')


if __name__ == '__main__':
    try:
        main()
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    print('SELFTEST', 'FAIL' if FAILS else 'PASS', len(FAILS))
    sys.exit(1 if FAILS else 0)
