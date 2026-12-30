# StarCraft: Brood War: triggers, objectives, rewards, rescue and tech

Rules learned from the owner's play-tests and reviews of earlier maps. Follow them unless the design note names an exception with a reason.

Each rule has a stable ID, the rule, **why** it exists (the concrete failure in an earlier map that caused it), how to
**verify** it, and its **enforcement**: `automated` (a check fails the map), `partial` (a check covers part, the rest is
your judgement) or `manual` (no tool can judge it; answer it in the design note and self-review). The rule-to-check
table is `docs/rules/traceability.md`; `python3 tools/check_rule_traceability.py` keeps both in sync.

### BW-OBJECTIVES-BOX-FITS: The objectives box fits and stays short

- **Rule:** Main objectives are short and fit the box; optional objectives are introduced during the mission. Progress counts use a live counter, not rewritten objectives; every objective line is updated or removed when done.
- **Why:** The objectives box overflowed; a finished objective stayed listed.
- **Verify:** Checks: `predelivery:11`. Objective-display checks.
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

### BW-RESCUE-RELIABLE-JOIN: A visible rescuable group joins completely when reached

- **Rule:** Every visible rescuable group must reliably join the player when the player reaches it, including groups near the start. Keep the group together on reachable ground and leave its approach clear. Prefer the engine rescue of a Rescuable player; do not order rescuable groups away before they are found. For a scripted rescue, both the fixed activation location and the Give Units location must cover the whole group with a margin for normal unit movement. Accept at least one reaching player unit of any type; do not require one specific ground hero or an exact number of units. Transfer all members of every unit type in the same rescue. Prove the Give Units actions in the trigger simulation. Test each group separately from every approach, and confirm the join with a short message when it is not otherwise obvious.
- **Why:** A group near the start did not join because the rescue depended on a small location beside it, one specific hero, and a transfer region that did not cover the whole group.
- **Verify:** Checks: `check_rescue_signals`. Check 84 covers scripted transfers, switch chains and, when tileset data is available, ground reachability for groups that only a ground force can reach. Exception: RESCUE_RELIABILITY_OK: <P<n> or location> :: <concrete reason>, also explained to the player in the briefing or in game.
- **Enforcement:** automated

### BW-HERO-COLOUR-BEFORE-AND-AFTER-RESCUE: Heroes keep their distinct colour before and after rescue

- **Rule:** The hero colours of BW-HERO-COLOURS-AND-SLOTS also apply to every placed and trigger-created hero, including starting heroes, named allies and enemy heroes, both before and after the hero joins the player. Keep the colour after joining by using the engine rescue from the hero's own hero slot; handing the hero to the human player with Give Units replaces that colour with the player's colour.
- **Why:** A hero could lose its distinct colour when a trigger transferred it to the player, or a trigger-created hero never received one.
- **Verify:** Checks: `check_rescue_signals`. Check 84 complements check 42 (`check_hero_own_color`); the only exception remains HERO_COLOR_SHARED under BW-HERO-COLOURS-AND-SLOTS.
- **Enforcement:** automated

### BW-SIGNALS-DISTINCT-FIXED-EXPLAINED: Every signal is distinct, explained and fixed in place

- **Rule:** Every teleport, warp-in, reinforcement, discovery and extraction signal has a clear purpose and an explained activation moment. Signals mark only places where something can be triggered (a choice, rescue, extraction or arrival); do not use a plot-only signal that merely burns out. Scripted arrivals follow the existing arrival-origin rule in the section "Mission clarity, start vision, neutral building HP, research hygiene, and escort floor" below, with its ARRIVAL_ORIGIN_OK exception. A randomly chosen extraction place must be announced and readable. Avoid multiple identical warp signals or beacons for different purposes; give each purpose a visibly different structure, beacon type or colour. Show a future signal only when it becomes relevant, or explain it when the player first sees it, especially near the start; ping a newly active destination when it becomes active. Keep every signal at its original position: do not move it, move the location used to create it, or remove and recreate the same signal elsewhere. Remove a signal without relocating it once its purpose is complete. Use separate fixed locations for signals and for dynamic locations such as camera or search areas.
- **Why:** Several identical beacons marked different events, and a signal near the start later appeared in another place without explanation, so the player could not tell what it meant or whether the change was intended.
- **Verify:** Checks: `check_rescue_signals`. Check 84. Declare every beacon and every portal or pylon used as a signal in the design note: SIGNAL: <location> :: <purpose> :: <when it activates and how the player learns it>. Identical signals are allowed only when their declared purpose is the same. Exception: SIGNAL_OK: <location> :: <concrete reason>.
- **Enforcement:** partial

### BW-HERO-COLOURS-AND-SLOTS: Important heroes have their own slot and colour

- **Rule:** Commanders, generals and antagonists of the computer get their own player slot and colour; player heroes are rescuable and must-survive triggers match.
- **Why:** An antagonist looked like any other enemy unit.
- **Verify:** Checks: `check_hero_own_color`. Hero-colour check.
- **Enforcement:** automated

### BW-ALLIES-SHARE-VISION: Allies share vision both ways

- **Rule:** Every player allied with a human shares vision both ways, and allied computer players of the same faction share vision with each other by default: allies fighting for the same side see what their allies see. Not sharing vision needs a concrete mission-design reason in the design note (`ALLY_NO_VISION_OK: P<n> :: <reason>` for an ally of a human player; an allied computer pair needs the pair form `ALLY_NO_VISION_OK: P<a>-P<b> :: <reason>`).
- **Why:** An ally fought in permanent darkness on the minimap, and allied enemy players did not share vision with each other.
- **Verify:** Checks: `check_ally_vision`, `predelivery:35`. Ally-vision check over human and computer pairs, force flags and alliance triggers.
- **Enforcement:** automated

### BW-TECH-BY-MISSION: Tech follows Blizzard campaign tiers

- **Rule:** Each mission unlocks a fitting tech tier with matching upgrades. Units that need research (Lurkers need Burrow) are only available with that research. Weapon and armour upgrades of a race go to the same maximum level; an upgrade is only researchable if the player can field units that benefit. Keep a tech tree the user set himself exactly as set. Tech availability follows the normal tier progression by default: if high-tier units are available, lower-tier units of the same tree are available too. Locking a lower-tier unit while higher-tier units are open (Carriers buildable, Shuttles locked) needs a concrete mission-design justification recorded in the design note (`TECH_LOCK_OK: <unit> :: <reason>`) and communicated to the player in the briefing, so it does not read as a bug.
- **Why:** A Forge offered ground weapons but not ground armour; air weapon upgrades existed without air units; and a late-tech mission allowed Carriers but locked the tier-2 Shuttle with no explanation.
- **Verify:** Checks: `predelivery:7`, `predelivery:24`, `check_tech_restriction`, `predelivery:31`. Tech, core-ability, tech-restriction (including inverted locks), and progression checks.
- **Enforcement:** automated

### BW-BASE-LOSS-DEFEAT: Base missions can be lost

- **Rule:** A base mission has a defeat when the base is lost (armed once the first building exists), unless the design note says why not (`NO_BASE_DEFEAT: <reason>`). No defeat condition is ever true at mission start (see GEN-TIMER-EXPIRY-ACTS), and every defeat shows its reason before the defeat screen.
- **Why:** A mission could not be lost after the base died; another was lost during the opening with no reason shown.
- **Verify:** Checks: `check_base_defeat`. Base-defeat, countdown-guard and defeat-reason checks.
- **Enforcement:** automated

### BW-DEFEAT-CONDITIONS-FIT-AND-VARY: Defeat conditions fit the mission and vary

- **Rule:** Vary defeat conditions per campaign and mission design instead of defaulting to "the main building must stand": all buildings must survive, only the heroes, a specific structure, a timer, an escortee, or none. Declare `DEFEAT_CONDITION: <type> :: <why it fits>` in the design note; repeating the previous mission's type needs `DEFEAT_REPEAT_OK: <reason>`. Do not list self-evident conditions as objectives; state only what the player would not assume (a hero who must survive is stated, the main building standing is not, unless that building is the declared specific-structure defeat).
- **Why:** Defeat conditions were formulaic, with a main building that had to survive in mission after mission, written out as an objective although it was obvious.
- **Verify:** Checks: `check_mission_type_variety`, `check_base_defeat`. Declared type against the defeat triggers, repetition against the previous mission, and self-evident objective lines.
- **Enforcement:** automated

### BW-MORPHING-TARGETS: Destroy targets survive morphs

- **Rule:** A kill condition on a building that can morph (Hatchery to Lair to Hive) counts every morph stage.
- **Why:** Destroying a Lair that had morphed from the target Hatchery did not count.
- **Verify:** Checks: `check_morph_chain`. Morph-chain check.
- **Enforcement:** automated

### BW-OBJECTIVE-PATHS-AND-DURATION: Objectives are judged by their real paths and the planned duration

- **Rule:** Declare `TARGET_DURATION:` and `OBJECTIVE_PATHS:` for every main and side objective, with path length, travel time, threats or waves and why it is a challenge. About one encounter per 1-2 minutes of an objective's budget (at least two on rescue, reach or escort routes); survive waves every 60-120 s from more than one direction; the main objective cannot be finished before the first wave or path encounter.
- **Why:** A rescue was 15 seconds there and back over empty ground and the first wave arrived after victory.
- **Verify:** Checks: `check_objective_paths`. Objective-path check.
- **Enforcement:** automated

### BW-OBJECTIVE-SHORTCUTS-BLOCKED: The player's own means cannot skip an objective

- **Rule:** Think through lift-off, flight, transports, recall and cloak against every objective and block each vector or accept it with a reason (`OBJECTIVE_SHORTCUTS:` / `SHORTCUT_OK:`). A destroy objective needs anti-air on every side when the player can field ground-attacking flyers. Defend places, not buildings that can fly away.
- **Why:** A reach mission was won by lifting a Barracks to the target; a defence was won by lifting off and waiting.
- **Verify:** Checks: `check_objective_shortcuts`. Shortcut check.
- **Enforcement:** automated

### BW-REWARDS-COME-FROM-THE-WORLD: Rewards have a visible in-world source and match the effort

- **Rule:** Name the in-world source of every reward (`REWARD_WHY:`): freed prisoners join, a captured depot gives its stored resources, a saved scientist unlocks tech. No flat resources for unrelated deeds, no ranking of reward types, and an optional reward clearly outweighs its effort. Optional objectives have a real, noticeable effect; units the player gains matter later, ideally against enemies they counter.
- **Why:** One or two plain units for a hard optional detour felt pointless; a second energy structure was redundant.
- **Verify:** Checks: `check_review_claims`. Self-review claim check; design-note lines.
- **Enforcement:** partial

### BW-SIDE-OBJECTIVES-VARY: Side objectives and mission types vary

- **Rule:** Choose side objectives from a varied list (rescue, capture, protect, reach or hold, escort, ally, secret, collect, choice, destroy, or none), following from the place, faction and story beat of that chapter; at most one destroy side objective per mission. Do not repeat the same side-objective type in consecutive chapters, and do not use rescue in most chapters of a campaign, unless the campaign design explicitly justifies it (`SIDE_OBJECTIVE_REPEAT_OK:` with a concrete reason). Rescue is one type among many, not the default. A rescue needs a specific reason in that chapter (`RESCUE_WHY: <name> :: <who is stranded> :: <why they matter> :: <what changes>`), not just bonus units. The design note names the type and how it differs from the previous chapters. Neighbouring missions do not share a mission type pattern.
- **Why:** Several missions in a row used "destroy a hatchery for resources"; later every mission seemed to contain something to rescue, and missions felt monotonous and interchangeable.
- **Verify:** Checks: `check_side_objective_variety`, `check_mission_type_variety`. Check 50 fails a repeated type in consecutive chapters, rescue in most known chapters, and a rescue without RESCUE_WHY; the self-review flags repeated objective types across the campaign.
- **Enforcement:** automated

### BW-ALLIANCE-STARTS-WITH-THE-STORY: An alliance brings everything an ally has, at the right moment

- **Rule:** When a mission allies a player, give everything a Blizzard ally has (vision both ways, allied victory, no friendly fire, AI behaviour) and attach it to the moment the alliance starts in the story, not to mission start. Turn it off again when the alliance ends.
- **Why:** Vision was given at mission start because a truce flag was set, showing the ally's area before the pact.
- **Verify:** Checks: `check_ally_vision`. Ally-vision check.
- **Enforcement:** partial

### BW-PLAYER-ARMY-IS-NOT-HIJACKED: Triggers do not drive the player's army

- **Rule:** Timed triggers never order the human player's own units; the mission does not take control away by repeated pauses either (`SCRIPTED_PLAYER_ORDER_OK:` only with a reason).
- **Why:** Timers sent the player's Zealots to the front only so a check saw a scripted effect.
- **Verify:** Checks: `check_check_gaming`. Anti-gaming check.
- **Enforcement:** automated

### BW-NOTHING-AFTER-VICTORY: No content after the hard victory; victory is reachable

- **Rule:** Waves and triggers that can only run after the hard victory are removed. Objectives and victory triggers are verified to fire in the trigger simulation; chain the next mission so it loads after victory.
- **Why:** Twenty-eight triggers were scheduled after a victory that came at 12 minutes.
- **Verify:** Checks: `opening_review`. Opening-review and trigger simulation.
- **Enforcement:** automated

### BW-RESCUED-UNITS-KEEP-THEIR-KIT: Rescued and handed-over units are usable

- **Rule:** Units the player gains use the player's tech settings and keep their abilities; a rescued caster with every spell disabled is useless. Allied and rescuable non-hero units and buildings stay neutral until a trigger hands them over; only hero units use the rescuable colour.
- **Why:** A rescued High Templar had no spells.
- **Verify:** Checks: `predelivery:24`. Core-ability check.
- **Enforcement:** partial

### BW-STARTING-UNITS-USABLE: Every starting unit is usable from minute one

- **Rule:** Every unit in the player's starting force is meaningfully usable from minute one, in the role the player would expect from seeing it. A starting unit must not be dead weight because its only function is locked behind research, a missing partner or merge unit, a missing building, missing energy, a locked upgrade, or any other prerequisite the player does not yet have - a caster with no researched spell, a transport that cannot load, a detector that cannot detect yet, a siege or artillery unit that cannot deploy, a worker that cannot harvest, a hero whose abilities are all locked, or a unit whose attack does not work against the enemies it is placed against. The same holds for a starting production building that cannot produce anything. Either the unit starts usable, starts with its prerequisite met, or is not in the starting force. Delayed usefulness is allowed only as documented mission design: the design note justifies it (`STARTING_UNIT_OK: <unit> :: <reason>`) and the player is told. Power-budget accounting must not count a not-yet-usable unit as combat strength.
- **Why:** Starting forces repeatedly included a single normal caster who could do nothing useful until an ability was researched or a second unit was trained to merge with; until then the unit was dead weight in the starting army. The defect is general, not one unit's.
- **Verify:** Checks: `check_starting_units`. Check 88 fails dead weight (no weapon, no researched or by-default ability, no merge partner, no other function; a producer that can produce nothing) and warns when a core role is locked at minute one. Energy, targeting against the placed enemies and the power-budget exclusion are reviewed in the self-review.
- **Enforcement:** partial

### BW-CHOICE-SIGNALS-ARE-CLEAR: Choices and difficulty beacons are consistent

- **Rule:** Choice beacons use distinct colours per option, are reachable, and the text names which colour means which choice. Difficulty beacons are optional per campaign, but when used they appear in every map of the campaign and really change difficulty; never move a location the user placed.
- **Why:** A recentred "Hard" location made the hard level unselectable.
- **Verify:** Manual: verify each location against the source map.
- **Enforcement:** manual

### BW-PROGRESS-HOLDS-ITS-OWN-COUNTER: Progress counts use a live counter

- **Rule:** Show progress counts (units controlled, repairs done) with a live on-screen counter or countdown, and count every unit that qualifies; change objective text only when necessary. Track a repair by the target's real hit points or by a counter, both are fine.
- **Why:** Mind-controlled units were not counted at all.
- **Verify:** Checks: `predelivery:11`. Objective-display check.
- **Enforcement:** partial

### BW-GATES-AND-DEAD-PAUSES: Explain invulnerable targets and avoid silent post-objective waits

- **Rule:** Non-critter, non-effect units or buildings set invincible must be explained in objectives, transmissions, display text, or comments (or marked `GATE_SIGNAL_OK: <target> :: <reason>`). Never follow completed objectives with a silent `Wait` or countdown longer than 20 s without immediate feedback (`DEAD_PAUSE_OK: <target> :: <reason>`).
- **Why:** Unexplained invulnerability and silent waits feel broken to players.
- **Verify:** Checks: `check_gates_and_pauses`. Gates-and-pauses check.
- **Enforcement:** partial

### BW-DESIGN-COHERENCE-BRIEF: Explicit systems, rescues, choices and main reserve

- **Rule:** Every design note states `SYSTEM_VALUE`, `RESCUE_BUDGET`, `CHOICE_INTEGRITY`, and `MAIN_BASE_RESERVE` with concrete values, and self-review questions Q15-Q18 cover faction logic, survive/lock reasons, the first 60 s after phase transitions, and signalling of non-obvious mechanics.
- **Why:** Technical checks alone cannot prove that systems, choices, and story logic hold together.
- **Verify:** Checks: `gate:design_brief`. Design brief and self-review Q15-Q18.
- **Enforcement:** automated

### Early-chapter tech progression and outline agreement
- Early campaign chapters (M1–M2) must not offer a near-full tech tree: keep top-tier units/buildings held back so later chapters still grow.
- The map's `TECH_LEVEL` in its Design Note must not exceed the tech tier specified for that chapter in `Campaign_Outline*.md`.

### Start placement, supply headroom, trigger spawns, and hero colour
- **Supply headroom (`check_start_placement`):** every base-building human start must provide starting supply cap at least 4 above used supply (`cap >= used + 4`, and not overbuilt past `used + 24`, unless justified with `SUPPLY_HEADROOM_OK: <reason>`). A traceability row is never enough by itself: verify the named check actually computes the property with a regression fixture.
- **Pre-placed units & production exits:** pre-placed ground units (especially named characters) must stand on clear walkable ground without overlapping building footprints, and every production building must have at least 2 free walkable perimeter exit tiles.
- **Opening dialogue & speaking heroes:** opening dialogue runs live without calling `Pause Game`; recurring speaking human/rescuable heroes should have a survival/defeat trigger or `SPEAKER_SURVIVAL_OK: <name> :: <reason>`.
- **Trigger spawn locations:** every static `Create Unit` ground spawn location must sit on reserved free walkable ground (never unwalkable terrain, buildings, or mineral lines) sized for its largest creation.
- **Player hero colour:** player heroes belong to a rescuable hero-colour player (`OWNR=3`) beside the start, rescued immediately, rather than owned directly by the human player (`check_hero_own_color`). The rescuable slot must itself use a colour different from the human player's colour, and a hero created by trigger for the human player counts as human-owned. This rule blocks delivery: `check_hero_own_color` reports FAIL, and the delivery gate refuses any map with a FAIL. The only exception is `HERO_COLOR_SHARED: <hero> :: <reason>` in the design note, used narrowly and with a real reason.

### Mission clarity, start vision, neutral building HP, research hygiene, and escort floor (`check_mission_clarity`)
- **Scripted arrival origins & presentation (#3):** every scripted arrival needs a visible origin belonging to its own side (enemies must not materialize at opposing/neutral beacons with no own-side building, cave, portal, map edge, or transport; exempt with `ARRIVAL_ORIGIN_OK: <loc> :: <reason>`). Named characters must be introduced at first speech. Keep `Set Mission Objectives` concise (<= 6 non-empty lines) and drop completed lines instead of stacking them alongside active objectives (`OBJECTIVES_BOX_OK: <reason>`). Do not place >= 4 identical decorative DD2 doodads tightly side by side — mix variants and space repeats (`ADJACENT_DOODADS_OK: <reason>`).
- **Start shared vision & hostiles beside allies (#9):** start shared vision must not reveal a distant (>= 32 tiles) allied objective or destination — grant vision when it becomes necessary (`START_VISION_OK: P<n> :: <reason>`). Visible armed enemy units must not stand pre-placed beside start-vision allied units without fighting — hide/burrow/cloak/fog them or spawn/unburrow them when needed (`HOSTILES_NEAR_ALLY_OK: <reason>`).
- **Neutral building HP promise (#12):** stock HP on objective, capture, or decorative neutral buildings is a promise to the player. Either make them invincible (with an in-game reason the player hears) or handle their destruction in triggers (objective failed/removed, reward lost, dialogue) and verify the building still stands in capture/presence triggers (`NEUTRAL_HP_OK: <unit or all> :: <reason>`).
- **Unused research & escort residual floor (#13):** every researchable upgrade or tech for a producing human player must benefit a unit the player owns, can build, or receives via trigger — locking a unit locks its upgrades (`UNUSED_RESEARCH_OK: <name> :: <reason>`). Escort missions need at least one enemy spawn threat independent of destructible pre-placed enemy buildings so pre-clearing ambush sources yields an easier phase, never an empty one (`ESCORT_FLOOR_OK: <reason>`).

### BW-TRANSFERS-GIVE-ONLY-INTENDED-REWARDS: Transfers hand over only what the design note promises

- **Rule:** A Give Units or rescue action transfers only the intended units. Never let it silently hand over nearby buildings. If a building is meant to change owner, list it in the design note as an intended reward and announce the capture in the briefing or in game, with the building's function and whether it must be defended. Compare every unit and building inside the transfer location with the intended reward.
- **Why:** A rescue trigger transferred everything in its location, including a central building, although only the stranded squad was meant to join.
- **Verify:** Checks: `check_playtest_audit`. Check 86 lists every transfer to the player and fails when a transferred building is not named in the map's own design note. Native engine rescues and transfers involving other owners are reviewed by hand. Exception: GIVE_CAPTURE_OK: <location> :: <concrete reason>.
- **Enforcement:** partial

### BW-CENTRAL-BUILDINGS-READABLE: Prominent central buildings state their purpose and ownership

- **Rule:** Following GEN-EXPLAIN-TIMERS-AND-HAZARDS, a prominent central building such as a temple or archives also tells the player who owns it and why, and whether the player must defend it. State this in the briefing, the objectives or at first contact.
- **Why:** A player could not tell what a central building was for, why it belonged to the player, or whether it had to be defended.
- **Verify:** Manual: read the briefing, objectives and first-contact lines.
- **Enforcement:** manual
