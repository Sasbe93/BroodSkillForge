#!/usr/bin/env python3
"""Main-base resource count check for Brood War maps (WARN only, never FAIL).

Emits a WARN when the human player's main base has 2 or more vespene geysers within
12 tiles (384 px) of the human player's Start Location (or fallback main town hall),
unless the Design Note justifies it with 'MAIN_BASE_RESOURCES: <reason>' (4+ words).
A preplaced gas building (Refinery/Extractor/Assimilator) sitting on a Vespene Geyser
counts as the same geyser site, not two.
Radius 12 tiles (384 px) matches predelivery_check.py base-resource proximity.
Applies to missions, campaigns, and all other maps. Always exits 0.
Usage: check_main_base_resources.py MAP.scx [...]"""
import math
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [HERE, os.path.join(ROOT, 'tools', 'lib', 'bw')]
import mission_model as MM
from check_colocated import read_chk_sections

GEYSER = 188
GAS_BUILDINGS = {110, 149, 157}  # Refinery, Extractor, Assimilator
HALLS = {106, 131, 132, 133, 154}  # CC, Hatchery, Lair, Hive, Nexus
START_LOC = 214
MAIN_BASE_RADIUS_PX = 12 * 32  # 384 px (12 tiles), matching predelivery_check.py
GAS_ON_GEYSER_PX = 64.0  # 2 tiles
THRESHOLD = 2
OK_WORD = re.compile(r"[A-Za-z][\w'-]+")


def _justification(notes):
    m = re.search(r'^\s*MAIN_BASE_RESOURCES:\s*(.*)$', notes or '', re.M)
    if not m:
        return None
    reason = m.group(1).strip()
    if '<' in reason or len(OK_WORD.findall(reason)) < 4:
        return None
    return reason


def _parse_units_and_ownr(S):
    ownr = list(S.get('OWNR', b''))
    raw = S.get('UNIT', b'')
    units = []
    for i in range(0, len(raw) - 35, 36):
        _, x, y, uid, _, state, _, owner = struct.unpack_from('<IHHHHHHH', raw, i)
        owner = raw[i + 16]
        units.append((x, y, uid, owner))
    return units, ownr


def run(path, notes=None):
    try:
        S = read_chk_sections(path)
    except Exception as e:
        return [f'WARN main_base_resources: cannot read {path}: {e}']
    if notes is None:
        notes = '' if path.lower().endswith('.chk') else MM.notes_text(path)

    units, ownr = _parse_units_and_ownr(S)
    human_players = {p for p in range(min(8, len(ownr))) if ownr[p] == 6}

    # Find human player's Start Location, fallback to P0 Start Location or human/P0 town hall
    anchors = [u for u in units if u[2] == START_LOC and u[3] in human_players]
    if not anchors:
        anchors = [u for u in units if u[2] == START_LOC and u[3] == 0]
    if not anchors:
        anchors = [u for u in units if u[2] in HALLS and (u[3] in human_players or (not human_players and u[3] == 0))]
    if not anchors:
        anchors = [u for u in units if u[2] == START_LOC][:1]
    if not anchors:
        return ['OK   main_base_resources: no player start location or main town hall found, 0 WARN']

    ax, ay = anchors[0][0], anchors[0][1]
    geysers = [u for u in units if u[2] == GEYSER and math.hypot(u[0] - ax, u[1] - ay) <= MAIN_BASE_RADIUS_PX]
    gas_blds = [u for u in units if u[2] in GAS_BUILDINGS and math.hypot(u[0] - ax, u[1] - ay) <= MAIN_BASE_RADIUS_PX]

    # Distinct geyser sites: every 188 geyser plus any standalone gas building not sitting on a 188
    sites = [(u[0], u[1]) for u in geysers]
    for g in gas_blds:
        if not any(math.hypot(g[0] - sx, g[1] - sy) <= GAS_ON_GEYSER_PX for sx, sy in sites):
            sites.append((g[0], g[1]))

    if len(sites) >= THRESHOLD:
        why = _justification(notes)
        coords = ', '.join(f'({x // 32},{y // 32})' for x, y in sites)
        if why:
            return [
                f'OK   main_base_resources: {len(sites)} vespene geysers in main base [{coords}] '
                f'justified (MAIN_BASE_RESOURCES: {why})'
            ]
        return [
            f'WARN main_base_resources: player main base at ({ax // 32},{ay // 32}) has {len(sites)} '
            f'vespene geysers within {MAIN_BASE_RADIUS_PX // 32} tiles (threshold {THRESHOLD}+): {coords} '
            f"(add 'MAIN_BASE_RESOURCES: <reason>' in the Design Note if intentional)"
        ]
    return [
        f'OK   main_base_resources: {len(sites)} vespene geyser(s) in main base within '
        f'{MAIN_BASE_RADIUS_PX // 32} tiles (threshold {THRESHOLD}+), 0 WARN'
    ]


if __name__ == '__main__':
    for p in sys.argv[1:]:
        print('###', p)
        for line in run(p):
            print(line)
    sys.exit(0)
