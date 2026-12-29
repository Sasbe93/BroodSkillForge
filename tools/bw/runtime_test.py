#!/usr/bin/env python3
"""Add trigger-based PASS/FAIL tests for current design decisions to a separate Brood War test map."""
import hashlib
import re
import struct

ID = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_-]*$')


def file_hash(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def bind_source(m, source, player=0):
    """Record which saved main map this test map was built for (a comment, invisible in game)."""
    # Replace an earlier binding, which is stored as its own comment-only trigger.
    kept = []
    for t in m.trigs:
        a = t[320:352]
        sid = struct.unpack_from('<I', a, 4)[0]
        if a[26] == 47 and sid < len(m.strings) and m.strings[sid].startswith('SOURCE_SHA256: ') \
                and not any(t[320 + i * 32 + 26] for i in range(1, 64)):
            continue
        kept.append(t)
    m.trigs[:] = kept
    comment = 'SOURCE_SHA256: ' + file_hash(source)
    m.trigs.append(m._pack([player], [m.ALWAYS()], [m.act(47, s=m.S(comment), flags=0x04)]))


def mark_variant(m, variant, player=0):
    """Mark a variant that is present in this map, so the delivery check can refuse known faults."""
    if not ID.match(variant):
        raise ValueError('variant id must use letters, digits, - or _')
    m.trigs.append(m._pack([player], [m.ALWAYS()], [m.act(47, s=m.S('VARIANT: ' + variant), flags=0x04)]))


def used_switches(m):
    used = {m.LOCK}
    for t in m.trigs:
        for i in range(16):
            c = t[i * 20:(i + 1) * 20]
            if c[15] == 11:
                used.add(c[16])
        for i in range(64):
            a = t[320 + i * 32:352 + i * 32]
            if a[26] == 13:
                used.add(struct.unpack_from('<I', a, 20)[0])
    return used


def add_test(m, decision, description, conditions, deadline, player=0, start=0):
    """Add one test. The test passes when all conditions hold, and fails when the deadline passes first.
    Returns the zero-based switch used by the test. Use only on a separate test map."""
    if not ID.match(decision):
        raise ValueError('decision id must use letters, digits, - or _')
    if not description.strip():
        raise ValueError('a test needs a description')
    conditions = list(conditions)
    if not any(c[15] != 22 for c in conditions):
        raise ValueError('a test needs a measurable condition, not only Always')
    if not isinstance(start, int) or not isinstance(deadline, int) or start < 0 or deadline <= start:
        raise ValueError('start and deadline must be whole seconds with deadline > start >= 0')
    if len(conditions) + 1 + (1 if start else 0) > 16:
        raise ValueError('too many conditions for one Brood War trigger')
    used = used_switches(m)
    free = [i for i in range(150) if i not in used]
    if not free:
        raise ValueError('no free switch for this test: split the tests over several test maps')
    sw = free[0]
    clear = m.SW(sw, False)
    begin = [m.ET(start)] if start else []
    m.T([player], [clear] + begin + conditions,
        [m.text(f'PASS [{decision}]: {description}'), m.setsw(sw, True)])
    m.T([player], [clear, m.ET(deadline)],
        [m.text(f'FAIL [{decision}]: {description}'), m.setsw(sw, True)])
    return sw
