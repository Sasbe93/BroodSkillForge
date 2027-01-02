---
name: bw-map-design
description: Use when designing the layout and terrain of a StarCraft Brood War map or mission with BroodSkillForge - isomtool terrain, cliffs, ramps, tilesets, doodads, resources and bases, paths and chokes, ScmDraft compatibility.
---
# Brood War map design

**Classic editor placement (BW-CLASSIC-EDITOR-PLACEMENT):** build resources with mineral_plan, paint_back and res_base, and other objects with Grid/Town placement; never force fixed coordinates onto invalid terrain. Run check 89 on the saved map. If auto_ramps raises an error, follow its tileset guidance and verify the resulting ramps (BW-RAMPS-MATCH-THE-TILESET).

**Before any action, clarify an ambiguous request (GEN-CLARIFY-REFERENT-SCOPE):** if it is unclear which variant, map, mission, sketch, build, file or scope the user means, ask one focused question naming the plausible options, plus "your choice" where delegation is appropriate, and wait; record the answer as CLARIFIED_SCOPE. Decide ordinary design details yourself. **Before building a new map or mission, offer a sketch (GEN-SKETCH-OFFER):** sketch first for approval, build directly, or "your choice". Record SKETCH_CHOICE; proceed without a sketch when the user declines or chooses direct build, and decide from layout risk without asking again when the user delegates.

Guides: `docs/bw-map-design.md`, `docs/bw-terrain-setup.md`, `docs/bw-campaign-design.md` (campaign terrain). Rules: `docs/rules/bw-terrain-and-doodads.md`, `bw-bases-and-resources.md`. UMS / fun maps: `docs/funmap-patterns.md` (optional patterns).

> **Examples are for learning, never for copying.** Do not copy layout, terrain, story, names, numbers or triggers from any example mission, note or case (good or bad). Take only the principle. Accidentally reusing a few general ideas is fine.

## Principles
- Terrain is painted with ISOM brushes through isomtool and the real tileset files (`docs/bw-terrain-setup.md`); a missing tool or data set stops you, no flat fallback.
- Campaign terrain is organic and asymmetric: winding cliffs, plateaus with several ramps, natural edges, no square patches or black tiles; tilesets rotate between missions.
- Every area has its own doodad mix and something to find; wrecks only with a reason; doodads never sit on visible rectangles.
- Resources: only on walkable ground, harvestable from the base, Blizzard gaps to the town hall, staggered arcs, all three mineral types mixed.
- Placement: buildings only on legal buildable ground, never on doodads, resources or units; units stand where they can move.
- If a tool refuses a feature of a tileset, check the official maps of that tileset before believing it.
- Maps open in ScmDraft 2; standard map sizes.

## Check yourself
`python3 tools/bw/predelivery_check.py MAP` (terrain, seam, mineral, placement and doodad checks), `tools/bw/placecheck.py`, top-down preview. For the actual terrain at full resolution, use the optional renderer in `docs/bw-terrain-render.md`. Rule IDs and checks: `docs/rules/traceability.md`. Failure cases: `examples/good-vs-bad/`.

## Doodad identifiers

A CV5 group of type 1 is a doodad even when its doodad id is 0. On Ice, doodad 0 is a full-size 8x5 ramp.
Read doodads by CV5 type and catalogue membership, never by the truthiness of the id (BW-ZERO-IDS-ARE-VALID).
