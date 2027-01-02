# StarCraft: Brood War: terrain, tilesets and doodads

Rules learned from the owner's play-tests and reviews of earlier maps. Follow them unless the design note names an exception with a reason.

Each rule has a stable ID, the rule, **why** it exists (the concrete failure in an earlier map that caused it), how to
**verify** it, and its **enforcement**: `automated` (a check fails the map), `partial` (a check covers part, the rest is
your judgement) or `manual` (no tool can judge it; answer it in the design note and self-review). The rule-to-check
table is `docs/rules/traceability.md`; `python3 tools/check_rule_traceability.py` keeps both in sync.

### BW-NO-HARD-TILE-SEAMS: No rectangular tile patches or hard seams

- **Rule:** Use only doodads that blend into the ground (no square tile backgrounds); cliffs and rock blocks blend with proper edge tiles; no black tiles.
- **Why:** Statue doodads stood on visible square patches; isolated rock tiles looked like broken cliffs.
- **Verify:** Checks: `predelivery:9`, `predelivery:26`, `check_black_tiles`. Terrain, seam and black-tile checks; look at the preview close up.
- **Enforcement:** partial

### BW-ORGANIC-CAMPAIGN-TERRAIN: Campaign terrain is organic and asymmetric

- **Rule:** Campaign maps use irregular, winding, asymmetric cliffs, plateaus with plenty of ramps (often with enemies on top) and natural edges; no square multiplayer-style blocks. Installation maps are often building-less, branching infiltration mazes.
- **Why:** Square cliff blocks and straight seams looked like a ranked template.
- **Verify:** Checks: `bw_cliff_outlines`, `bw_ramp_size`, `check_doodad_variety`. Cliff, ramp and doodad-variety checks.
- **Enforcement:** partial

### BW-ROTATE-TILESETS-AND-RACES: Rotate tilesets and player races

- **Rule:** Rotate tilesets (Space Platform, Installation, Ash World, Jungle, Desert, Ice, Twilight, Badlands); for test missions draw race and tileset at random and build the story around them.
- **Why:** Too many test maps used Badlands.
- **Verify:** Manual.
- **Enforcement:** manual

### BW-DOODAD-MIX-PER-AREA: Each area has its own doodad mix; wrecks only with a reason

- **Rule:** Give every region of the map its own look: a different doodad mix and density per area, no single mix everywhere. Wreckage and ruins need a story reason (a `WRECKAGE_WHY:` line) and never dominate a map; no tile-patch doodads that sit on visible rectangles. Doodads are placed by place design (landmark, ecology/habitat, route dressing, ruin or battlefield storytelling), never scattered to satisfy a density quota, and a density or coverage metric must not reward or require uniform scattering. A large dense cluster on otherwise empty ground is filler unless the map's own design note declares it as intentional dense dressing (`DOODAD_CLUSTER_WHY: <x,y> :: <forest|ruin|wreck site|habitat|landmark|route dressing> :: <reason>`). Before delivery, review an editor-style view of the whole map (or quadrants) and judge doodad distribution explicitly, not only counts; record that judgement in the self-review.
- **Why:** One doodad mix covered the whole map and wrecks were 41 % of all doodads, so every area looked the same; another mission had two large dense clusters scattered across empty ground that read as filler in the editor view because nobody reviewed the whole map before delivery.
- **Verify:** Checks: `check_doodad_variety`. Region mix, dominant doodad, wreckage reason and cluster_filler (check 63); look at the top-down preview region by region and record the editor-view doodad judgement in the self-review.
- **Enforcement:** automated

### BW-SOMETHING-TO-FIND: Most areas hold something to find; no empty plateaus

- **Rule:** Most regions and plateaus hold a point of interest (a camp, a cache, a ruin, a guarded spot, a scene) or are small by design; large empty regions or plateaus are rare and declared with `EMPTY_AREA_OK:` and a reason.
- **Why:** Quarters and plateaus of a delivered mission were empty and dull.
- **Verify:** Checks: `check_points_of_interest`. Points-of-interest check and the preview.
- **Enforcement:** automated

### BW-RAMPS-MATCH-THE-TILESET: Ramps and cliffs follow the real tileset, not a tool refusal

- **Rule:** When missionkit.auto_ramps cannot find or place the requested ramps, it stops with tileset-specific guidance instead of silently returning no ramps; it warns when only some requested ramps were placed. Fix the cause before continuing: place suitable smaller tileset ramps side by side as a composite ramp where the tileset provides them, reshape the plateau, or use appropriate tileset data. Plateaus have ramps in the sizes and shapes the real tileset uses. When a tool refuses a ramp or cliff on a tileset (for example Ice), verify against the official maps of that tileset before concluding that the tileset has none.
- **Why:** A tool rejected every Ice ramp and an agent wrongly concluded that Ice has no ramps, although the official Ice maps use them.
- **Verify:** Checks: `bw_ramp_size`. Ramp-size check; compare with reference maps of the same tileset.
- **Enforcement:** partial

### BW-ZERO-IDS-ARE-VALID: Never use truthiness to test an identifier when zero is valid

- **Rule:** In campaign and ranked maps, tools distinguish a missing identifier from a valid identifier with the value zero. Use the format's own existence marker or membership in the catalogue, and compare optional values explicitly with `None`; use 0 only as a sentinel when the game format defines it as one. Every CV5 tile group of type 1 is a doodad, including doodad id 0, which is an 8x5 ramp on Ice. Ramps are still judged by their size, elevation change and the tileset's list of cliff decorations.
- **Why:** The ramp-size check skipped every doodad with id 0, so an Ice map whose only ramp was doodad 0 failed with "no ramps at all". The same test hid that doodad from ranked analysis, terrain previews and doodad metrics.
- **Verify:** Checks: `bw_ramp_size`. Ramp detection counts zero and nonzero doodad ids alike; the CI regression test `tools/bw/selftest_zero_doodad_ids.py` checks generated maps on every tileset and scans the repository tools for doodad-id truthiness tests. Other identifier types are checked in code review.
- **Enforcement:** partial

### BW-EACH-MISSION-LOOKS-NEW: Every mission map looks clearly different from the previous one

- **Rule:** The whole map (terrain layout, tileset, overall look), not only the start layout, is clearly different from the previous mission. Never build a new mission on a reused or near-identical terrain base; the start position varies between missions instead of always sitting at the bottom (GEN-VARY-START-POSITION), and each chapter has a distinct hook, layout idea and objective structure instead of a repeated landmark motif.
- **Why:** Two neighbouring missions looked very similar, and missions felt monotonous with the same start corner and the same temple-and-pylon motif.
- **Verify:** Checks: `check_mission_type_variety`. Start sector, hook and temple/pylon motif are compared with the previous mission; the rest is manual: compare the previews of neighbouring missions and say how they differ in the design note.
- **Enforcement:** partial

### BW-NO-GENERATOR-LOOK: No multiplayer-style symmetry in campaign maps

- **Rule:** Campaign terrain is not symmetric for balance. Use winding, irregular cliffs and uneven plateau shapes.
- **Why:** Square, mirrored layouts made for balance read as a ranked map, not a campaign place.
- **Verify:** Checks: `bw_cliff_outlines`. Cliff-outline check and the preview.
- **Enforcement:** partial

### BW-TERRAIN-VARIANT-USER-CHOICE: The user chooses the terrain variant before building

- **Rule:** Apply GEN-IDEA-FEASIBILITY-BRIEFING to terrain whenever the variant is not already specified: present classic editor placement (ISOM cliffs, stock ramps, `placecheck`) and free design with other ramps and their trade-offs. Build the chosen variant and record it as TERRAIN_VARIANT: <classic|free> :: <reason or user choice>. Never silently ignore placement rules.
- **Why:** Terrain was generated with one variant by default, so the user could not choose an approach that affects editor compatibility, ramp readability, pathing and appearance.
- **Verify:** Checks: `check_playtest_audit`. Check 85 requires a valid TERRAIN_VARIANT line in maps whose design note declares BUILD_QUALITY; older maps without that declaration record it when updated. Whether the built terrain follows the chosen variant is reviewed with `placecheck` and the top-down preview.
- **Enforcement:** partial

### BW-KEY-LOCATION-VISUAL-REVIEW: Review full-resolution crops of every key location before delivery

- **Rule:** Before delivering a campaign or ranked map, render the exact final map with `python3 tools/bw/render_terrain.py MAP --key-locations` (`docs/bw-terrain-render.md`). Visually review every crop listed in the index for design quality: readable chokepoints and ramps, base layout, resource placement, doodad clutter, tileset transitions, and objective sites that are visible and sensible. Add manual crops for any other important places. Fix problems in the map and rerender after changes. Static renders are not in-game proof.
- **Why:** A full-map or minimap-style preview is too small to judge the terrain at the scale the player sees.
- **Verify:** Manual review of every crop in `<map>_key_locations.md`; record findings in the self-review. The selection itself is tested by `tools/bw/selftest_terrain_keylocs.py`.
- **Enforcement:** manual

### Tileset generation and composite ramps
- Quality-band doodad diversity (`distinct_doodad_types`) and ramp-size expectations (`>=8x5`) were calibrated on Remastered tileset data; classic 1.16 tilesets have smaller doodad catalogs (document classic-tileset gaps with `QUALITY_BAND_OK: <reason>`).
- On tilesets whose ramp doodads are only small (e.g. Ashworld 6x6 ramps), a normal-size ramp is built as an adjacent composite pair. `place_ramp` reserves only the ramp footprint and ignores edges touching already-placed ramp cells, and `seams.py` skips the internal interface between adjacent ramp-sized doodads so composite pairs are not penalized as seams.

### BW-CLASSIC-EDITOR-PLACEMENT: Classic maps use valid editor placement for every object

- **Rule:** When the map's own design note declares TERRAIN_VARIANT classic or valid, every mineral field, geyser, building, unit and doodad passes editor placement validity. Never force resources onto cliffs, water, void or impassable tiles with manual coordinates. Create resource lines with mineral_plan, paint_back and res_base, and place other objects with Grid or Town placement. Buildings and resources stand aligned on buildable ground of one elevation without overlaps; ground units stand on walkable ground; doodads match the tileset and the terrain beneath them. Keep the town-hall ring and resource spacing, and make sure workers can walk from each nearby town hall to its resources and mine them. The free variant retains its existing placement rules.
- **Why:** An interim minimap showed mineral fields on impassable terrain after resource lines were written at fixed coordinates.
- **Verify:** Checks: `check_classic_placement`, `gate:editor_and_production`, `predelivery:89`. Check 89 reads the saved map.
- **Enforcement:** automated
