# Pre-delivery checklist

Tick every line before you hand a map over. The gate checks some lines itself; the rest is your judgement.

- [ ] The design note records SKETCH_CHOICE and any CLARIFIED_SCOPE; any chosen sketch was approved (GEN-SKETCH-OFFER, GEN-CLARIFY-REFERENT-SCOPE).
- [ ] **BLOCKING:** Classic/valid editor map: check 89 passes for resources, buildings, units and doodads, including town-hall spacing and worker access (BW-CLASSIC-EDITOR-PLACEMENT).
- [ ] **BLOCKING:** Every enemy pressure source has a matching producer and tech or an explained visible trigger source (check 90, BW-PRODUCTION-SOURCE-MATCH).
- [ ] If a tool reports that a placed ramp or doodad is missing, verify the doodad id against the tileset: id 0 is valid (BW-ZERO-IDS-ARE-VALID).
- [ ] `python3 tools/deliver.py output/<map>.scx` ends with 0 problems. Deliver only the ZIP it writes, and never edit a check to pass.
- [ ] `python3 tools/check_rule_traceability.py` passes (the gate runs it too).
- [ ] I played the opening in my head from the opening review: nothing is done before the first fight, nobody stands
      idle, the start is not dark.
- [ ] I tested every instance of every scripted mechanic, every difficulty, and every choice branch, statically or in
      simulation, and I wrote down which.
- [ ] Every voice line plays real speech (the voice-audio check passed) and no line is cut off by a cinematic.
- [ ] Quests finish before cinematics, never during one; quest text reveals no reward and no boss mechanic.
- [ ] I looked at the top-down preview and an editor-style view of the whole map (or quadrants): no square patches, no straight shorelines, no empty quarter, no large dense doodad cluster on empty ground without DOODAD_CLUSTER_WHY, edges look like landscape; the self-review records the doodad-distribution judgement (check 63 cluster_filler).
- [ ] Blind-speaker test recorded, CHAPTER_STAKE beat present, speaker distribution reviewed (check 32); every starting unit usable at second 0 or STARTING_UNIT_OK (check 88); side-objective type not repeated from the previous chapter, rescue not in most chapters (check 50).
- [ ] I rendered the final map with `python3 tools/bw/render_terrain.py MAP --key-locations` and visually reviewed
      every crop listed in the index: readable chokepoints and ramps, base layout, resource placement, doodad clutter,
      tileset transitions, and visible, sensible objective sites (BW-KEY-LOCATION-VISUAL-REVIEW, `docs/bw-terrain-render.md`).
      Static renders are not in-game proof.
- [ ] The map opens in the ScmDraft 2 with everything visible.
- [ ] `Self_Review_<map>.md` answers every question with concrete names, places and times of this map, and admits no shortcut.
- [ ] My report says honestly what was not tested in game.
- [ ] `check_colocated`, `check_enemy_answers`, and `check_gates_and_pauses` pass (checks 77-79).
- [ ] Self-review Q15-Q18 answer faction/mechanic logic, survive/lock reasons, the first 60 s after each phase transition, and signalling of non-obvious mechanics.
- [ ] Every fact I report was read from the exact final saved map; every checker WARN is fixed or reviewed (GEN-VERIFY-EXACT-BUILD).
- [ ] The test, preview and delivered maps contain no variant with a known fault, and approved versions remain alongside alternatives (GEN-NO-KNOWN-FAULTY-VARIANTS, GEN-ALTERNATIVES-KEEP-APPROVED).
- [ ] Sound muted by a trigger is restored (BW-MUTED-SOUND-RESTORED).
- [ ] Briefing objectives carry no repeated heading, no place/hero name lists and a target count (BW-BRIEFING-STANDARD); no defeat condition is true at mission start and every defeat shows its reason (GEN-TIMER-EXPIRY-ACTS).

- [ ] **BLOCKING:** Character speech contains no exact timer durations or unit counts unless the map's own design note declares DIALOGUE_EXACT_OK; dialogue density, race voice and repeated introductions were reviewed (check_dialogue_restraint, check 83).
- [ ] **BLOCKING:** Every rescuable group joins completely when reached, heroes keep distinct colours, and every signal is distinct, explained and fixed in place (check_rescue_signals, check 84).
- [ ] **BLOCKING:** The design note records the chosen TERRAIN_VARIANT (check_playtest_audit, check 85).
- [ ] **BLOCKING:** Every Give Units transfer was reviewed against the intended rewards, and every central building's purpose, ownership and defence expectation are clear (check_playtest_audit, check 86; BW-CENTRAL-BUILDINGS-READABLE).
- [ ] **BLOCKING:** A hold, defence or survive mission's starting army is weaker than the enemy forces, or deliberate overpower is justified in the design note (check_playtest_audit, check 87).
