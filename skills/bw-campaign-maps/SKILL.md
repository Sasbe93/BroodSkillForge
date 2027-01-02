---
name: bw-campaign-maps
description: Use when planning, building, fixing or delivering StarCraft Brood War (.scx) campaign missions or campaigns with BroodSkillForge - campaign outline, chapter choice, design note, objective paths and duration, tech per chapter, briefing and voice, rewards, delivery gate.
---
# Brood War campaign maps

**Enemy pressure (BW-PRODUCTION-SOURCE-MATCH):** in every sketch and design note, give each enemy base, outpost and wave source its actual Terran, Zerg or Protoss producer, unit types and tech, or an explained visible trigger source. Check planned sources with python3 tools/bw/check_production_sources.py on the note, and the saved map with check 90.

**Before any action, clarify an ambiguous request (GEN-CLARIFY-REFERENT-SCOPE):** if it is unclear which variant, map, mission, sketch, build, file or scope the user means, ask one focused question naming the plausible options, plus "your choice" where delegation is appropriate, and wait; record the answer as CLARIFIED_SCOPE. Decide ordinary design details yourself. **Before building a new map or mission, offer a sketch (GEN-SKETCH-OFFER):** sketch first for approval, build directly, or "your choice". Record SKETCH_CHOICE; proceed without a sketch when the user declines or chooses direct build, and decide from layout risk without asking again when the user delegates.

Entry point and mandatory order: `AGENTS.md` ("Mandatory" and "Campaign mission"). This skill only orients you.

> **Examples are for learning, never for copying.** Do not copy layout, terrain, story, names, numbers or triggers from any example mission, note or case (good or bad). Take only the principle. Accidentally reusing a few general ideas is fine.

## Do this, in order
1. Read `docs/lessons.md`, `docs/bw-mission-rules.md`, `docs/quality-bar.md`, `docs/rules/` (index: `docs/rules/traceability.md`), `docs/checklists/pre-build.md`.
2. Campaign outline first (`docs/campaign-design-catalog.md`: gameplay patterns and story patterns, two separate lists), pick the chapter, then the design note from `templates/Design_Note_template.md`. Decisions: `docs/decision-logic.md`.
3. Guides: `docs/bw-campaign-design.md`, `docs/bw-map-design.md`, `docs/bw-terrain-setup.md`, `docs/voice-delivery-markup.md`.
4. Trace every objective path against the planned duration (`TARGET_DURATION:`, `OBJECTIVE_PATHS:`, `tools/bw/path_tool.py`), block or justify shortcuts, give pressure two independent sources, restrict tech per chapter (`TECH_LEVEL:`).
5. Build with `tools/lib/bw/sclib.py` and `missionkit.py` (structure of an example only: `docs/bw-example-missions.md`); briefing with speaking portraits; every story line voiced.
6. `python3 tools/bw/predelivery_check.py MAP`, `tools/bw/placecheck.py`, `tools/bw/trigsim.py`, `tools/bw/opening_review.py MAP --timeline`, `tools/bw/quality_metrics.py`, self-review.
7. `python3 tools/deliver.py output/<map>.scx`; deliver only its ZIP.

## Rules that decide most reviews
- Enemies start clearly stronger and spread over several bases; the first fight comes before the main objective can finish; difficulty fits the chapter position.
- Rewards come from a visible in-world source (`REWARD_WHY:`); side objectives vary; at most one destroy side objective, never in neighbouring missions; destroy targets that can morph count the whole chain.
- Things that exist in the world are pre-placed; only arrivals spawn, from a source the player can see.
- Briefing: objectives at the start, short gaps between speakers, StarCraft terminology, high-contrast text, centred "End of Briefing.".
- A new rule applies to future maps; never rebuild a delivered map unless asked (`docs/decision-logic.md`, section 6).

## Proof level
Static checks and the trigger simulation are predictions. Say what was not tested in the game.
