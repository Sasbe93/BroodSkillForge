# StarCraft: Brood War: enemies, computer AI, waves and difficulty

Rules learned from the owner's play-tests and reviews of earlier maps. Follow them unless the design note names an exception with a reason.

Each rule has a stable ID, the rule, **why** it exists (the concrete failure in an earlier map that caused it), how to
**verify** it, and its **enforcement**: `automated` (a check fails the map), `partial` (a check covers part, the rest is
your judgement) or `manual` (no tool can judge it; answer it in the design note and self-review). The rule-to-check
table is `docs/rules/traceability.md`; `python3 tools/check_rule_traceability.py` keeps both in sync.

### BW-ENEMIES-OUTNUMBER-THE-PLAYER: Enemies start clearly stronger and spread out

- **Rule:** Enemies start with clearly more buildings and units than the player in every mission; later missions spread enemy forces across several bases, outposts and expansions. Routes into enemy mineral lines are protected by terrain or static defence. Destroying all enemy bases is clearly harder than doing the objectives.
- **Why:** Enemy bases were wiped in minutes, which was easier than the intended objective.
- **Verify:** Checks: `check_enemy_base_pressure`. Enemy-base-pressure check; power budget in the design note.
- **Enforcement:** partial

### BW-DEFENCE-START-ARMY-SIZED-FOR-HOLDING: A defence mission gives a starting army sized for holding

- **Rule:** In a hold, defence or survive mission, size the starting force for holding rather than conquering, in addition to BW-ENEMIES-OUTNUMBER-THE-PLAYER. The starting army alone must not be able to destroy every enemy. Compare both sides in POWER_BUDGET, including what the enemy can field early.
- **Why:** A defence mission was far too easy because the starting army could destroy every enemy instead of defending; the imbalance was already visible in the editor.
- **Verify:** Checks: `check_playtest_audit`. Check 87 compares the human player's placed units with the placed enemy forces and their buildings when MISSION_TYPE is hold, defence or survive, and reports early enemy trigger creations. Deliberate overpower: DEFENCE_START_ARMY_OK: <concrete reason>.
- **Enforcement:** automated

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

### BW-BUNKERS-MANNED: Bunkers are manned

- **Rule:** Pre-placed bunkers are occupied; infantry beside a bunker enters it.
- **Why:** Empty bunkers stood next to idle Marines.
- **Verify:** Checks: `check_bunker_occupancy`. Bunker check.
- **Enforcement:** automated

### BW-DIFFICULTY-MATCHES-POSITION: Difficulty fits the campaign position, and defence phases always send waves

- **Rule:** Missions are hard from the first one and rise over the campaign. A hold or defence phase sends waves from spawn triggers that do not depend on surviving AI bases, so wiping the enemy early cannot silence the phase. Enemy bases are not wiped easily early on. Difficulty levels differ in wave size and, where the mission uses them, in the AI script tier.
- **Why:** A fifth mission was too easy: the player destroyed all enemies before the defence phase and no wave came.
- **Verify:** Opening review and self-review answers; judge by play.
- **Enforcement:** manual

### BW-NO-SINGLE-BASE-SWITCHES-OFF-PRESSURE: Pressure comes from at least two independent sources

- **Rule:** No single enemy base, reachable over ground and not the victory target, can switch off every attack when it is destroyed. Keep pressure alive until the victory can fire (`PRESSURE_SINGLE_OK:` only by design).
- **Why:** One nearby hatchery fed all waves and the AI; killing it early ended the mission's tension.
- **Verify:** Checks: `check_enemy_base_pressure`, `check_pressure_tail`. Enemy-base-pressure and pressure-tail checks.
- **Enforcement:** automated

### BW-ENEMY-OBJECTIVES-AND-ROUTES-GUARDED: Objectives, outposts and routes into mineral lines are guarded

- **Rule:** Outposts and objective sites are heavily guarded, and routes into enemy mineral lines are protected by chokes, cliffs or static defence. Every enemy faction has extra bases even in early missions. Guards the player can simply walk around are no encounter: place them on the route.
- **Why:** An outpost could be reached and finished by walking around its two guards.
- **Verify:** Checks: `check_objective_paths`, `check_enemy_base_pressure`. Objective-path and enemy-base-pressure checks.
- **Enforcement:** partial

### BW-NO-STRANDED-GROUND-UNITS: Computer ground units are never stranded

- **Rule:** Computer ground units never stand on unramped plateaus or cliffs without a ground path to the player; place them where they can move.
- **Why:** Units stood trapped on an unreachable ledge.
- **Verify:** Checks: `check_isolated_units`. Isolated-unit check.
- **Enforcement:** automated

### BW-BURROWED-STARTS-REALLY-BURROWED: Pre-placed burrowed units start burrowed

- **Rule:** A pre-placed unit meant to start burrowed has the burrowed flag and its owner has Burrow available (or sits on a wildlife/script player that does); verify the state in the opening review.
- **Why:** Zerglings set to start burrowed appeared unburrowed.
- **Verify:** Opening review; play the first seconds in the simulator.
- **Enforcement:** manual

### BW-SCRIPT-PLAYERS-ARE-SEPARATE: Scripted waves and standing guards use their own player

- **Rule:** Scripted waves and road guards belong to a dedicated computer player without AI (`SCRIPT_PLAYER:`), different in colour from the attacking waves, and separate from Town/Attack AI players.
- **Why:** The AI hijacked scripted units; guards and waves shared one colour.
- **Verify:** Checks: `check_script_player_ai`. Script-player check.
- **Enforcement:** automated

### BW-ENEMY-ANSWERS: Reachable player answers for enemy air and cloaked units

- **Rule:** If hostile computer forces include air units, permanently cloaked units, or pre-cloaked/burrowed units, the player must have a reachable anti-air unit/building/spell or detector (preplaced, trigger-given, rescuable, or producible). Document deliberate exceptions with `ENEMY_ANSWER_OK: <anti-air|detection> :: <reason>`.
- **Why:** Maps without anti-air or detection leave enemies uncounterable.
- **Verify:** Checks: `check_enemy_answers`. Enemy-answers check.
- **Enforcement:** automated

### BW-AI-SUSTAINED-ATTACK-AND-ECONOMY: Computer players keep attacking and finish weakened enemies

- **Rule:** Computer players attack in repeated waves through the early, mid and late game, not once. When the opponent is weakened, send a follow-up attack against its remaining units and buildings. Every group sent to a gather point launches after a condition or time limit and does not stay idle there. Use real Run AI Script / Run AI Script At Location ids for town players and Order (Attack) triggers for dedicated script players. Detection remains covered by BW-DETECTION-AGAINST-CLOAK.
- **Why:** A computer player that attacks only once, leaves a weakened enemy alive or waits forever at a gather point stops providing a fair contest.
- **Verify:** Checks: `check_build_quality`. Requires an AI_PLAN for each item and checks declared AI_GATHER and AI_FINISH triggers; stock AI behaviour itself must be watched in game. See docs/bw-build-quality.md.
- **Enforcement:** partial

### BW-PRODUCTION-SOURCE-MATCH: Enemy production buildings match the claimed pressure units

- **Rule:** In every mission type, every enemy base, outpost, sketch and design-note pressure source lists the buildings that can actually produce or support its claimed units, with their tech prerequisites, or an explicitly explained visible trigger-spawn source. This applies to Terran, Zerg and Protoss. Write one WAVE_SOURCE audit per source and producer: WAVE_SOURCE: <source> :: <building|cave|edge|transport> :: <what the player sees> :: P2 :: <producer> -> <unit, unit> :: tech <building, building>. Use tech none when no tech is needed, and P3/P2 when script player P3 owns the wave and P2 owns its buildings. For a trigger source write :: P2 :: trigger -> <unit, unit> :: visible <what the player sees and why the units come from there>. Gateways make ground units; combat air comes from Stargates, with Fleet Beacon for Carriers and Arbiter Tribunal for Arbiters. Robotics Facilities and Observatories support Observers, Shuttles and Reavers; Cybernetics Cores provide upgrades and prerequisites. Terran add-ons must be attached, and Zerg larvae need the matching tech buildings.
- **Why:** Mission plans promised combat air from Gateways or Observatories, and advanced units without the technology that enables them, so the player could not read where the pressure came from.
- **Verify:** Checks: `check_production_sources`, `gate:editor_and_production`, `predelivery:90`. Check 90 compares the audit with data/bw/tech/bw_techtree.json, placed buildings and triggers. Run python3 tools/bw/check_production_sources.py on a sketch or design note before building. Required for BUILD_QUALITY: required; older maps add the audit when updated.
- **Enforcement:** automated
