# StarCraft: Brood War: bases, resources and start setups

Rules learned from the owner's play-tests and reviews of earlier maps. Follow them unless the design note names an exception with a reason.

Each rule has a stable ID, the rule, **why** it exists (the concrete failure in an earlier map that caused it), how to
**verify** it, and its **enforcement**: `automated` (a check fails the map), `partial` (a check covers part, the rest is
your judgement) or `manual` (no tool can judge it; answer it in the design note and self-review). The rule-to-check
table is `docs/rules/traceability.md`; `python3 tools/check_rule_traceability.py` keeps both in sync.

Visual review of bases and resources in full-resolution terrain crops: see BW-KEY-LOCATION-VISUAL-REVIEW in `docs/rules/bw-terrain-and-doodads.md`.

### BW-LEGAL-PLACEMENT: Buildings, resources and units stand on legal ground

- **Rule:** Buildings of every player stand only on buildable ground and never overlap doodads, buildings, resources or units. Minerals and geysers sit on buildable ground, never on water, lava or a doodad. Units stand on ground from which they can reach their objective; no stuck units on cliffs.
- **Why:** A natural geyser sat on a doodad and could not take a refinery; units stood trapped on an unreachable ledge.
- **Verify:** Checks: `bw_resource_ground`, `bw_reach`, `check_isolated_units`. Placement, reach and isolated-unit checks.
- **Enforcement:** automated

### BW-WORKERS-AT-THE-HALL: Start workers stand at the main building or already mine

- **Rule:** At mission start workers stand right next to the main building or already mine between it and the minerals; computer workers of pre-placed bases mine from the first second.
- **Why:** Start workers stood idle far away from the hall.
- **Verify:** Checks: `check_computer_ai`. Computer-AI check; look at the opening.
- **Enforcement:** partial

### BW-START-RESOURCES-SET: Starting resources are set deliberately

- **Rule:** Every human player gets an explicit Set Resources (minerals AND gas) at mission start; pre-placed gas buildings carry gas.
- **Why:** The player started with nothing while only the computers received resources; a pre-placed refinery was empty because the default amount is 0.
- **Verify:** Checks: `predelivery:1`, `predelivery:2`. Start-resource and gas checks.
- **Enforcement:** automated

### BW-ENEMY-RESOURCES-AND-MINERAL-LINES: Enemy bases are rich and mineral lines are Blizzard arcs

- **Rule:** Computer bases get large resource amounts. Mineral lines are staggered arcs like Blizzard maps, never straight flush rows, with the standard hall-to-geyser and hall-to-mineral gaps; mix mineral field sizes.
- **Why:** Straight mineral rows and starving computer bases looked amateurish and stopped the enemy early.
- **Verify:** Checks: `predelivery:5`, `check_mineral_line_shape`, `check_mineral_types`, `predelivery:21`. Mineral-line, hall-gap and mineral-type checks.
- **Enforcement:** automated

### BW-EXPANSIONS-VARY: Expansions vary; no free melee natural

- **Rule:** Do not default to a same-looking, easily reachable natural next to the main; expansions vary in placement, are contested or guarded, and are close and free only sometimes.
- **Why:** Every mission had the same free natural.
- **Verify:** Checks: `bw_natural`. Natural-expansion checks.
- **Enforcement:** partial

### BW-TAKEOVER-BASES-HAVE-RESOURCES: Handed-over bases have resources

- **Rule:** A base handed to the player has minerals within reach, or a stated reason.
- **Why:** A rescued base had nothing to mine.
- **Verify:** Checks: `check_takeover_base`. Takeover check.
- **Enforcement:** automated

### BW-ADDONS-LINKED: Pre-placed add-ons are attached

- **Rule:** Every pre-placed Terran add-on is linked to its parent building in the unit data, not only standing beside it.
- **Why:** A pre-placed Machine Shop belonged to no Factory.
- **Verify:** Checks: `check_addon_attached`, `predelivery:4`. Add-on check.
- **Enforcement:** automated

### BW-START-SETUP-VARIES: The start setup is a design decision and varies between missions

- **Rule:** Declare `START_SETUP:` (type and reason) in the design note: build-up from a small core, no-base squad, established base or small base. Missions vary their setup like Blizzard campaigns, and never copy a ready-made base with many towers and units; the player must build things himself. A harder mission may start with a small ready base of more units and resources, never a template.
- **Why:** Every mission started with the same prebuilt base, so the player never built anything.
- **Verify:** Checks: `check_start_setup`. Start-setup check.
- **Enforcement:** automated

### BW-HALL-AND-MINERAL-GAPS: Town hall gaps follow the Blizzard layout

- **Rule:** Keep the Blizzard gaps between town hall, geysers and minerals (geysers 3-5 tiles, minerals 2-4 tiles) and a free ring around every hall (no water, cliffs or doodads); a refinery never touches the hall. Mineral lines are staggered arcs in varied shapes per map, and each pre-placed gas building has a same-owner hall within 12 tiles.
- **Why:** A refinery touched its Command Center; every mineral line was a flat column.
- **Verify:** Checks: `predelivery:21`, `check_mineral_line_shape`, `predelivery:25`. Gap, mineral-shape and gas-hall checks.
- **Enforcement:** automated

### BW-MINERAL-TYPES-MIXED: All three mineral field types are mixed

- **Rule:** Mix Mineral Field types 1, 2 and 3 with equal amounts for visual variety; never one variant only.
- **Why:** A map used one mineral model everywhere.
- **Verify:** Checks: `check_mineral_types`. Mineral-type check.
- **Enforcement:** automated

### BW-ENEMY-BASES-ARE-BUILT-FOR-THE-MAP: Enemy bases are built for this map

- **Rule:** Enemy bases are laid out for the mission and never copied from an example or an earlier output; the layout fits the terrain and leaves enough build space.
- **Why:** A base block was pasted from an earlier mission.
- **Verify:** Checks: `check_base_copy`. Base-copy check.
- **Enforcement:** automated

### BW-NO-COLOCATED-PLACEMENTS: No overlapping resources or buildings

- **Rule:** Never stack mineral fields, geysers, gas buildings, or non-addon buildings on the same coordinates (a gas building on top of its geyser is expected). Document intentional overlaps with `COLOCATED_OK: <x,y> :: <reason>`.
- **Why:** Overlapping placements silently hide duplicated resources or structures.
- **Verify:** Checks: `check_colocated`. Co-located placement check.
- **Enforcement:** automated

### BW-MAIN-BASE-RESOURCES: Main-base vespene geyser count

- **Rule:** A player's main base (within 12 tiles / 384 px of the human player's Start Location or main town hall) normally has one vespene geyser. Two or more vespene geysers emit a `WARN` unless justified in the Design Note with `MAIN_BASE_RESOURCES: <reason>` (4+ words). Applies to missions, campaigns, and all other maps; never a `FAIL`.
- **Why:** Multiple main-base geysers silently double early gas income unless explicitly intended by the map design.
- **Verify:** Checks: `check_main_base_resources`. Main-base resource count check (WARN only).
- **Enforcement:** partial
