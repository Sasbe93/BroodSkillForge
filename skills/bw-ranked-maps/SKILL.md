---
name: bw-ranked-maps
description: Use when building or checking Brood War ranked/melee maps with BroodSkillForge - reference pool, symmetry, mains and naturals, mineral line access, ramps and chokes, diversity dice, ranked checks and delivery.
---
# Brood War ranked maps

Guide: `docs/bw-ranked-maps.md`; general map rules: `docs/bw-map-design.md`. Generators: `tools/ranked/bw/`. Check: `python3 tools/bw/check_ranked_bw.py MAP.scx`. Gate: `python3 tools/deliver.py MAP --ranked`.

> **Examples are for learning, never for copying.** Do not copy layout, terrain, story, names, numbers or triggers from any example mission, note or case (good or bad). Take only the principle. Accidentally reusing a few general ideas is fine.

## Principles
- Model the map on the current ladder pool; measure it, do not guess (`docs/bw-ranked-maps.md` "Reference analysis").
- Symmetry within tolerance; main and natural plateaus keep few doodads so everything is buildable; doodads there only as purposeful cover.
- Resources on walkable ground with open mineral-line access; mineral line shape and base count per the guide.
- No large empty areas; use the diversity dice (`tools/ranked/bw/dice.py`) so maps do not repeat each other.
- Established tricks (neutral buildings at chokes, mineral walking, backdoor lanes) only as the references use them (`tools/ranked/bw/tricks.py`).
- Opens in ScmDraft 2 (`check_scmdraft_open`).
