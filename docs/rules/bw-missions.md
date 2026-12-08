# StarCraft: Brood War: mission, map, tech, briefing and trigger rules

Rules learned from the owner's play-tests and reviews of earlier maps. Follow them unless the design note names an exception with a reason.

Each rule has a stable ID, the rule, **why** it exists (the concrete failure in an earlier map that caused it), how to
**verify** it, and its **enforcement**: `automated` (a check fails the map), `partial` (a check covers part, the rest is
your judgement) or `manual` (no tool can judge it; answer it in the design note and self-review). The rule-to-check
table is `docs/rules/traceability.md`; `python3 tools/check_rule_traceability.py` keeps both in sync.

### BW-STANDARD-MAP-SIZES: Map width and height are standard sizes

- **Rule:** Width and height are each one of 64, 96, 128, 192 or 256 tiles. The UNIS section is 4048 bytes (130 weapons).
- **Why:** A 144x112 map showed minimap unit dots in the wrong places; a 4000-byte UNIS section broke unit settings.
- **Verify:** Checks: `check_scmdraft_open`, `check_bw_rules`. Structural checks; open the map in ScmDraft.
- **Enforcement:** partial

### BW-OPENS-IN-SCMDRAFT: The map opens in ScmDraft 2

- **Rule:** Every delivered map opens in ScmDraft 2 without errors: every DD2 doodad is a named tileset doodad, all sections are valid.
- **Why:** An unnamed doodad slot made ScmDraft abort while the game still loaded the map.
- **Verify:** Checks: `check_scmdraft_open`, `predelivery:34`. ScmDraft-open check (a real ScmDraft run when the harness is installed).
- **Enforcement:** automated

### BW-REAL-UNIT-IDS: Every unit ID is a real Brood War unit

- **Rule:** Verify every placed and trigger-created unit ID against the official unit list before use.
- **Why:** ID 52 (a Defiler hero) was placed where 54 (an Ultralisk hero) was meant.
- **Verify:** Checks: `predelivery:6`. Unit-ID check.
- **Enforcement:** automated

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

### BW-ENEMIES-OUTNUMBER-THE-PLAYER: Enemies start clearly stronger and spread out

- **Rule:** Enemies start with clearly more buildings and units than the player in every mission; later missions spread enemy forces across several bases, outposts and expansions. Routes into enemy mineral lines are protected by terrain or static defence. Destroying all enemy bases is clearly harder than doing the objectives.
- **Why:** Enemy bases were wiped in minutes, which was easier than the intended objective.
- **Verify:** Checks: `check_enemy_base_pressure`. Enemy-base-pressure check; power budget in the design note.
- **Enforcement:** partial

### BW-COMPUTER-AI-RUNS: Computer players with bases run a real AI

- **Rule:** Every computer player with a pre-placed base runs a Blizzard campaign AI script on a town location so it mines, builds and rebuilds. Script-only players own only scripted waves and road guards, declared in the design note.
- **Why:** Generic enemy bases never mined and never reacted.
- **Verify:** Checks: `check_computer_ai`, `check_script_player_ai`. Computer-AI and script-player checks.
- **Enforcement:** automated

### BW-SAME-FACTION-ENEMIES-OFTEN: Several enemy players of one faction are normal

- **Rule:** Not every mission needs several enemy races; two or more computer players of the same faction are common. Enemy factions fighting each other is rare and needs a story reason.
- **Why:** Missions mixed three races without any story reason.
- **Verify:** Manual.
- **Enforcement:** manual

### BW-DETECTION-AGAINST-CLOAK: Enemies detect when the player can cloak

- **Rule:** If the player has cloaked or burrowed units, enemies have mobile detectors and static detectors in their bases, unless missing detection is deliberate mission design.
- **Why:** Dark Templar trivialised a mission without any detector.
- **Verify:** Manual: compare player tech with enemy rosters.
- **Enforcement:** manual

### BW-NO-WORKER-RAIDS: Enemy workers stay home

- **Rule:** Attack-wave triggers never pick up workers (filter worker unit types); computer scouting with workers is limited.
- **Why:** Enemy SCVs wandered through the player base with an attack wave.
- **Verify:** Manual: read the wave triggers.
- **Enforcement:** manual

### BW-WAVES-REACH-THE-BASE: Attack waves attack into the base

- **Rule:** Waves target a location inside the player base and are re-ordered periodically until they die; they never idle in front of the base. Five or more waves need at least three compositions and visible escalation; the climax escalates above earlier waves.
- **Why:** Waves stopped at the base entrance; 34 copies of one wave trigger padded a metric.
- **Verify:** Checks: `check_wave_variety`, `check_pressure_tail`. Wave-variety and pressure-tail checks.
- **Enforcement:** automated

### BW-VISIBLE-WAVE-SOURCES: Waves come from a source the player can see

- **Rule:** Every wave spawns at a visible source (map edge, cave or hole doodad, nest or gate building, transport drop) and transport waves drop for real.
- **Why:** Units appeared beside the player out of nothing.
- **Verify:** Checks: `check_transport_spawn`. Transport-spawn check; design note WAVE_SOURCE lines.
- **Enforcement:** partial

### BW-TECH-BY-MISSION: Tech follows Blizzard campaign tiers

- **Rule:** Each mission unlocks a fitting tech tier with matching upgrades. Units that need research (Lurkers need Burrow) are only available with that research. Weapon and armour upgrades of a race go to the same maximum level; an upgrade is only researchable if the player can field units that benefit. Keep a tech tree the user set himself exactly as set.
- **Why:** A Forge offered ground weapons but not ground armour; air weapon upgrades existed without air units.
- **Verify:** Checks: `predelivery:7`, `predelivery:24`, `check_tech_restriction`, `predelivery:31`. Tech, core-ability, tech-restriction and progression checks.
- **Enforcement:** automated

### BW-ADDONS-LINKED: Pre-placed add-ons are attached

- **Rule:** Every pre-placed Terran add-on is linked to its parent building in the unit data, not only standing beside it.
- **Why:** A pre-placed Machine Shop belonged to no Factory.
- **Verify:** Checks: `check_addon_attached`, `predelivery:4`. Add-on check.
- **Enforcement:** automated

### BW-BRIEFING-STANDARD: Briefings follow the Blizzard standard

- **Rule:** Objectives are shown at briefing start. Gaps between speakers are about 0.5-1 s, never 5-10 s. A speaking portrait talks for the whole line; speakers who join later appear only from then. Terminology is StarCraft, never Warcraft. Text uses high-contrast colour codes only. The "End of Briefing." line is centred.
- **Why:** Briefings had 10 s gaps, dark unreadable speaker names, a Warcraft term and a left-aligned end line.
- **Verify:** Checks: `predelivery:8`, `check_story_delivery`. Dialogue-gap and text-contrast checks; play the briefing.
- **Enforcement:** partial

### BW-OBJECTIVES-BOX-FITS: The objectives box fits and stays short

- **Rule:** Main objectives are short and fit the box; optional objectives are introduced during the mission. Progress counts use a live counter, not rewritten objectives; every objective line is updated or removed when done.
- **Why:** The objectives box overflowed; a finished objective stayed listed.
- **Verify:** Checks: `predelivery:11`. Objective-display checks.
- **Enforcement:** automated

### BW-DIALOGUE-SEQUENTIAL-AND-LOUD: Voice lines play one after another, louder than units

- **Rule:** Dialogue and voice lines never overlap, play louder than unit sounds, and the game pauses during important dialogue and resumes after the audio.
- **Why:** Two transmissions talked over each other during a battle.
- **Verify:** Checks: `predelivery:8`, `check_voice_delivery`. Dialogue-gap and voice checks.
- **Enforcement:** partial

### BW-SPEAKER-UNIT-FITS: The portrait unit fits the speaker

- **Rule:** Each named character speaks through a unit whose portrait and voice fit (no SCV portrait for an officer, no male unit for a woman).
- **Why:** A named woman spoke through an SCV.
- **Verify:** Checks: `check_speaker_fit`. Speaker-fit check.
- **Enforcement:** automated

### BW-CAMERA-SHOWS-THE-EVENT: Camera moves show what they point at

- **Rule:** Reveal vision at a camera target before any pause or dialogue starts; ping the minimap; never jump into black unexplored area. Temporary reveals are removed afterwards with Remove Unit.
- **Why:** The camera showed an empty spot because units vanished when the game paused before vision existed.
- **Verify:** Checks: `check_scene_camera`, `check_scene_view`, `predelivery:28`, `predelivery:13`. Scene-camera, scene-view and reveal checks.
- **Enforcement:** automated

### BW-HAZARDS-SHOWN-WITH-DEATH-EFFECTS: Hazards are visible and hit everyone

- **Rule:** Show hazards with an effect-only neutral player: create one air unit per location and kill it at once so its death animation marks the area. Natural hazards hit every faction in the zone unless the story says otherwise.
- **Why:** An invisible hazard killed units without any visible cause.
- **Verify:** Checks: `predelivery:16`, `predelivery:17`. Effect-player checks.
- **Enforcement:** automated

### BW-RESCUE-PLAUSIBLE: Rescue scenes are plausible and rescues trigger

- **Rule:** Rescuable units never stand peacefully next to hostile units in range; survivors are entrenched or hidden. Heroes gained mid-mission come from a Rescuable player; a hero rescued at the start stands beside a player unit.
- **Why:** Prisoners stood unharmed beside Zerg; a start hero could not be rescued.
- **Verify:** Checks: `predelivery:22`, `predelivery:14`, `predelivery:27`. Rescue checks.
- **Enforcement:** automated

### BW-HERO-COLOURS-AND-SLOTS: Important heroes have their own slot and colour

- **Rule:** Commanders, generals and antagonists of the computer get their own player slot and colour; player heroes are rescuable and must-survive triggers match.
- **Why:** An antagonist looked like any other enemy unit.
- **Verify:** Checks: `check_hero_own_color`. Hero-colour check.
- **Enforcement:** automated

### BW-ALLIES-SHARE-VISION: Allies share vision both ways

- **Rule:** Every player allied with a human shares vision both ways.
- **Why:** An ally fought in permanent darkness on the minimap.
- **Verify:** Checks: `check_ally_vision`, `predelivery:35`. Ally-vision check.
- **Enforcement:** automated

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

### BW-EXPANSIONS-VARY: Expansions vary; no free melee natural

- **Rule:** Do not default to a same-looking, easily reachable natural next to the main; expansions vary in placement, are contested or guarded, and are close and free only sometimes.
- **Why:** Every mission had the same free natural.
- **Verify:** Checks: `bw_natural`. Natural-expansion checks.
- **Enforcement:** partial

### BW-ROTATE-TILESETS-AND-RACES: Rotate tilesets and player races

- **Rule:** Rotate tilesets (Space Platform, Installation, Ash World, Jungle, Desert, Ice, Twilight, Badlands); for test missions draw race and tileset at random and build the story around them.
- **Why:** Too many test maps used Badlands.
- **Verify:** Manual.
- **Enforcement:** manual

### BW-BUNKERS-MANNED: Bunkers are manned

- **Rule:** Pre-placed bunkers are occupied; infantry beside a bunker enters it.
- **Why:** Empty bunkers stood next to idle Marines.
- **Verify:** Checks: `check_bunker_occupancy`. Bunker check.
- **Enforcement:** automated

### BW-BASE-LOSS-DEFEAT: Base missions can be lost

- **Rule:** A base mission has a defeat when the base is lost (armed once the first building exists).
- **Why:** A mission could not be lost after the base died.
- **Verify:** Checks: `check_base_defeat`. Base-defeat check.
- **Enforcement:** automated

### BW-MORPHING-TARGETS: Destroy targets survive morphs

- **Rule:** A kill condition on a building that can morph (Hatchery to Lair to Hive) counts every morph stage.
- **Why:** Destroying a Lair that had morphed from the target Hatchery did not count.
- **Verify:** Checks: `check_morph_chain`. Morph-chain check.
- **Enforcement:** automated

### BW-TAKEOVER-BASES-HAVE-RESOURCES: Handed-over bases have resources

- **Rule:** A base handed to the player has minerals within reach, or a stated reason.
- **Why:** A rescued base had nothing to mine.
- **Verify:** Checks: `check_takeover_base`. Takeover check.
- **Enforcement:** automated

### BW-PLAYER-SLOTS-VALID: Player slots match their use

- **Rule:** Every player slot that owns units is set up (human, computer, rescuable, neutral) and matches its triggers.
- **Why:** Units belonged to an undefined player.
- **Verify:** Checks: `check_player_slots`. Player-slot check.
- **Enforcement:** automated
