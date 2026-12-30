#!/usr/bin/env python3
"""Mark included variants in a Brood War map so the delivery check can refuse known faults."""
import re

ID = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_-]*$')


def mark_variant(m, variant, player=0):
    """Mark a variant that is present in this map, so the delivery check can refuse known faults."""
    if not ID.match(variant):
        raise ValueError('variant id must use letters, digits, - or _')
    m.trigs.append(m._pack([player], [m.ALWAYS()], [m.act(47, s=m.S('VARIANT: ' + variant), flags=0x04)]))
