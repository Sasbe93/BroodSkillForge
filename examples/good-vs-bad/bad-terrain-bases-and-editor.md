# Bad examples: terrain, bases, resources and editor (Brood War)

> **Examples are for learning, never for copying.** Do not copy layout, terrain, story, names, numbers or triggers from any case. Accidentally reusing a few general ideas is fine.

Real failure cases, written as bad pattern, why it is bad, correct pattern and the check that catches it. Own text only: no
Blizzard data, no maps, no owner chat details.

### BAD-BW-ONE-DOODAD-MIX: One doodad mix everywhere, and wrecks without a story
- **Bad pattern:** A delivered mission used one doodad mix across the whole map; 41 % of all doodads were wrecks; whole
  quarters and plateaus stood empty.
- **Why it is bad:** The map reads as a pattern, not a place; nothing invites the player to explore.
- **Correct pattern:** Give each area its own look and density, wrecks only with a stated reason (`WRECKAGE_WHY:`), and
  something to find in most areas (a camp, a cache, a guarded spot); declare empty regions only with a reason.
- **Caught by:** `check_doodad_variety`, `check_points_of_interest`
- **Rules:** `BW-DOODAD-MIX-PER-AREA`, `BW-SOMETHING-TO-FIND`

### BAD-BW-ICE-HAS-NO-RAMPS: Believing a tool refusal about a tileset
- **Bad pattern:** The ramp generator and a pixel check rejected every Ice ramp (the border colour steps of real Ice ramps are
  47-59 against dark rock), so an agent concluded that the Ice tileset has no ramps and built an Ice mission without any.
- **Why it is bad:** A tool refusal is not a fact about the game; the official Ice maps use real 8x5 and 6x5 ramps.
- **Correct pattern:** When a tool refuses a tileset feature, measure the official maps of that tileset first; judge ramps by
  their ring context and keep a known-good fixture.
- **Caught by:** `bw_ramp_size`
- **Rules:** `BW-RAMPS-MATCH-THE-TILESET`

### BAD-BW-BLACK-TILES: Black squares after an editor round trip
- **Bad pattern:** A map edited in ScmDraft and handed back carried null terrain tiles that drew as black squares.
- **Why it is bad:** The map looks broken, and the damage hides in the tile data, not in a script.
- **Correct pattern:** Import with the repository importer (repairs the null tiles and reports the coordinates), change only
  those tiles, never neighbours, units or doodads; keep the user's own layout, tech and locations exactly.
- **Caught by:** `check_black_tiles`
- **Rules:** `BW-NO-BLACK-TILES`, `BW-USER-EDITED-MAPS-STAY-AS-EDITED`

### BAD-BW-OPENS-IN-SCMDRAFT-FALSE: An "opens in the editor" check that never ran the editor
- **Bad pattern:** A strict parser written by the same agent passed while ScmDraft refused the map: an unnamed doodad slot
  pointed at an empty tileset entry.
- **Why it is bad:** The check and the generator shared one wrong assumption.
- **Correct pattern:** Run the real tool at least once against a known-bad and a known-good map before trusting a static
  proxy; name every doodad from the tileset data.
- **Caught by:** `check_scmdraft_open`
- **Rules:** `BW-OPENS-IN-SCMDRAFT`

### BAD-BW-MISSING-START-LOCATION: Players that never exist in game
- **Bad pattern:** Two of three enemy brood players had no start location, so the multiplayer lobby closed their slots; the
  simulator created every pre-placed unit, so every simulated test passed while in game those units never existed.
- **Why it is bad:** A mechanic "did nothing" and no static or simulated test could say why.
- **Correct pattern:** Every used player slot has a start location and an owner type; when a mechanic does nothing, check first
  whether its player exists.
- **Caught by:** `check_player_slots`
- **Rules:** `BW-PLAYER-SLOTS-VALID`

### BAD-BW-TEMPLATE-START-BASE: The same ready-made base every mission
- **Bad pattern:** Every Zerg mission started with the same prebuilt base: towers, six to ten bare Creep Colonies, a Queen and
  Lurkers, copied from a template block.
- **Why it is bad:** The player never builds anything; Blizzard's own campaigns vary their starts.
- **Correct pattern:** Choose a start setup deliberately (small core, no base, established) and write `START_SETUP:` with
  its reason; measure it against the last two missions.
- **Caught by:** `check_start_setup`
- **Rules:** `BW-START-SETUP-VARIES`

### BAD-BW-FLAT-MINERAL-COLUMNS: Mineral lines that are flat columns
- **Bad pattern:** Every mineral line was a straight column; a check that accepted "two depths" called it staggered.
- **Why it is bad:** Blizzard lines are curved, staggered arcs in varied shapes, and a refinery touching the Command Center
  looks wrong.
- **Correct pattern:** Measure the shape mix of reference maps; allow at most three flush fields; vary the shape per map and
  mix all three mineral types; keep the Blizzard gaps to hall and geysers.
- **Caught by:** `check_mineral_line_shape`, `check_mineral_types`
- **Rules:** `BW-HALL-AND-MINERAL-GAPS`, `BW-MINERAL-TYPES-MIXED`

### BAD-BW-DETACHED-ADDON: An add-on that only stands beside its building
- **Bad pattern:** Pre-placed ComSat Stations and Silos stood beside their Command Centers but were detached.
- **Why it is bad:** The game reads the unit link (relation bit and serial both ways), not the position.
- **Correct pattern:** Find the real property in maps made with the real editor, link both ways, and test the check against a
  known-bad map.
- **Caught by:** `check_addon_attached`
- **Rules:** `BW-ADDONS-LINKED`

### BAD-BW-COPIED-BASE: An enemy base pasted from an example
- **Bad pattern:** An enemy base block was copied from an example or an earlier map.
- **Why it is bad:** The layout does not fit this terrain, and copied designs look identical.
- **Correct pattern:** Build every enemy base for the map at hand; take only the pipeline from an example.
- **Caught by:** `check_base_copy`
- **Rules:** `BW-ENEMY-BASES-ARE-BUILT-FOR-THE-MAP`
