# Game-independent rules (all campaigns)

Rules that hold for every campaign the owner builds (Warcraft III, StarCraft: Brood War, StarCraft II), stated by him as general or stated without a game restriction. Game-specific rules are in the other files here.

Each rule has a stable ID, the rule, **why** it exists (the concrete failure in an earlier map that caused it), how to
**verify** it, and its **enforcement**: `automated` (a check fails the map), `partial` (a check covers part, the rest is
your judgement) or `manual` (no tool can judge it; answer it in the design note and self-review). The rule-to-check
table is `docs/rules/traceability.md`; `python3 tools/check_rule_traceability.py` keeps both in sync.

### GEN-BUILD-ONLY-WHAT-WAS-ASKED: Build what was asked, do not invent extras

- **Rule:** Implement the requested mission, mechanic or change and nothing on top of it. No extra mechanics, set pieces or systems the user did not ask for and the outline does not need (an "abandoned burning base" for flavour, a bonus minigame, a new resource). If you think something is missing, propose it in your report instead of building it.
- **Why:** A mission got an unrequested burning abandoned command center as decoration with its own trigger logic; the reviewer rejected it as noise that had nothing to do with the request.
- **Verify:** Design note lists each mechanic with its source (request, outline, or a rule here). Reviewer reads the list.
- **Enforcement:** manual

### GEN-RULE-LEVELS: Four rule levels and exceptions with reasons

- **Rule:** Rules come in four levels with this precedence: fixed rules (always) > mission design (a per-mission deviation, written with its reason in the design note) > campaign rules (optional, chosen per campaign, listed in the campaign's design note) > classic standards (Blizzard campaign defaults). Every deviation from a classic standard is a named exception line with a concrete reason of at least four words of its own.
- **Why:** Agents silenced checks with exception lines like "INCOME_OK: by design" and copied other maps' exception lines.
- **Verify:** Checks: `check_check_gaming`. The gate refuses thin or placeholder exception reasons and lists every exception in its report.
- **Enforcement:** automated

### GEN-CLARIFY-REFERENT-SCOPE: Clarify ambiguous referents and scope before acting

- **Rule:** Before acting, when the user's intent, referent or scope is ambiguous, ask one focused clarification question and wait. Do not guess which variant, map, mission, sketch, build, file or earlier option is meant, and do not widen or narrow the scope from one item to several or from several to one. Name the plausible referents or scopes as options and include "your choice" where delegation is appropriate. Proceed only after the user answers or explicitly delegates with "your choice", and record the result as CLARIFIED_SCOPE in the Design Note or work report: <ambiguous request> :: <chosen referent and scope> :: <user answer or your choice>. This includes A/B comparisons, sketch-first versus direct-build instructions, map, mission and file references, one-versus-all requests, repairs versus feedback, and replies to earlier option prompts or messages. If the referent and scope are clear, ordinary design details remain the agent's own decisions (GEN-DECIDE-AND-DEFEND); do not turn them into option menus.
- **Why:** A guessed referent can change the wrong variant or map, undo a comparison or test setup, and waste a build; one focused question is cheaper.
- **Verify:** Checks: `planning_choices`, `gate:planning_choices`. CLARIFIED_SCOPE records name the resolved referent and the user's answer; the question itself is checked in the workflow.
- **Enforcement:** partial

### GEN-SKETCH-OFFER: Offer an optional map sketch before building

- **Rule:** Before building any new map or mission (campaign, no-base or hero, base-building, level-based, multiplayer, ranked or custom), ask the user whether to make a map sketch first, unless the user already stated the choice. Offer three options: sketch first for approval, build directly, or "your choice". If the user declines or chooses a direct build, proceed without a sketch. If the user says "your choice", decide from the layout risk, document that decision and do not ask again. Record the choice as SKETCH_CHOICE in the Design Note or, for a map without one, in the work report, combined with the clarification question when both are needed. A sketch is never mandatory and its absence never blocks building or delivery. Only a chosen sketch is shown for approval before building; when repairing an existing map, keep its recorded choice or record that it is an existing map. A chosen sketch has a legend distinguishing walls or no-pathing areas, elevation levels, impassable water, shallow or walkable water, gorges or ravines, and ramps. It marks the main route, route choices and shortcuts, larger chambers or places, and objective and gate positions. Keep these generic layout elements separate from mission-design extras such as bases, nests, relays, shrines and rescues; extras are optional and are not template requirements. Routes never cross impassable terrain except through a usable ramp, bridge or shallow crossing. When the sketch shows enemy pressure, name the producing buildings and tech of each enemy source or its visible trigger source (BW-PRODUCTION-SOURCE-MATCH).
- **Why:** Some users want to approve a layout before a full build, while others want the map built at once.
- **Verify:** Checks: `planning_choices`, `gate:planning_choices`. SKETCH_CHOICE and, only for a chosen sketch, the recorded sketch fields are checked; review the drawn sketch yourself.
- **Enforcement:** partial

### GEN-DECIDE-AND-DEFEND: Decide design details yourself, defend sound designs

- **Rule:** Choose settings, mechanics, models, effect units and other implementation details yourself and build them; do not hand the user a menu of options. When a well-founded design is questioned, explain why it is right before offering to change it. Ask only when the request itself is ambiguous (for example which mission is meant; see GEN-CLARIFY-REFERENT-SCOPE), and offer the optional sketch before a new map (GEN-SKETCH-OFFER).
- **Why:** Asking the user to pick every option slowed work down; once an intended, correct design was changed only because the user had misread it.
- **Verify:** Report shows decisions made and their reasons; no open "which do you prefer" lists.
- **Enforcement:** manual

### GEN-MEMORABLE-CHARACTERS: Memorable characters with traits, goals and flaws

- **Rule:** Every campaign needs characters with unique traits, a goal, a flaw or inner conflict, and moments that reveal who they are (dialogue, banter, choices, conflict between characters). Each recurring character has a character bible: want, fear or flaw, a relationship to at least one other character, a speech fingerprint (vocabulary, sentence shape, what they never say), and how they change across chapters. Mix temperaments across the cast and vary who speaks; each chapter states a personal stake for a named character beyond the military objective, shown changing in a dialogue beat. Audible tics or running gags only for humorous characters or a humorous campaign; otherwise subtle habits. Characters can also stand out through spite, arrogance, loyalty, fear, ambition. The self-review records the blind-speaker test (cover the names; swapped lines must be noticeable).
- **Why:** Early campaigns had interchangeable speakers who only stated objectives; the reviewer could not tell them apart. Later feedback said the same again in stronger form: same voices in every scene, no characterization, nothing personal at stake, a meaningless story.
- **Verify:** Checks: `check_characters`. Design note "## Characters" bible fields and CHAPTER_STAKE; checked for presence and speaker distribution, quality is manual.
- **Enforcement:** partial

### GEN-NO-LARGE-EMPTY-AREAS: No large empty areas

- **Rule:** An area of about a quarter of the map or more without enemies or content should be rare. Fill large regions with enemy bases, outposts, units, creep camps (WC3), story-relevant scenes or something worth exploring. Every reachable region needs a reason to go there.
- **Why:** Several maps had big empty fields between start and objective; the reviewer called them dull and lifeless.
- **Verify:** Checks: `empty_area_bw`, `check_points_of_interest`. Quarter/region emptiness checks; then look at the preview yourself.
- **Enforcement:** partial

### GEN-DIALOGUE-MATCHES-MAP: Dialogue matches what is on the map

- **Rule:** Every unit, building, place or direction mentioned in dialogue, quest or objective text must really exist and be where the text says. Cross-check dialogue against placement before delivery.
- **Why:** Lines mentioned traders, a battle and a lab that were not on the map, or were in another direction.
- **Verify:** Checks: `check_story_delivery`. Mention checks compare named objects with placed objects; directions are manual.
- **Enforcement:** partial

### GEN-MENTIONED-EVENTS-HAPPEN: Announced events happen visibly

- **Rule:** An event announced in dialogue, a transmission, quest or timer text (a battle, fog, a flood, a retreat, an arrival) must actually happen on the map where the player can see it.
- **Why:** A transmission described an ongoing battle the player never saw; a quest promised mist that never appeared.
- **Verify:** Checks: `predelivery:13`. Announced-event checks look for the matching effect or trigger; whether it is visible is manual.
- **Enforcement:** partial

### GEN-PREPLACE-WHAT-EXISTS: Things that exist in the world are pre-placed

- **Rule:** Prisons, labs, bases and other objects that logically exist are on the map from the start. Spawning by trigger is only for things that actually arrive (drops, reinforcements through a gate, a summon) and always with a visible source.
- **Why:** A containment lab appeared out of nowhere when a dialogue mentioned it.
- **Verify:** Checks: `check_transport_spawn`. Spawn-origin checks flag creation of buildings and units without a visible source; review spawns in the design note.
- **Enforcement:** partial

### GEN-SPAWNS-FEW-STAGGERED: Trigger spawns: few, staggered, justified

- **Rule:** Avoid creating many units by trigger. Big waves come from real producing enemy bases. Trigger spawns are allowed when done skilfully: small groups one after another, at spots with verified free space, each with a visible reason (cave, portal, drop ship, nydus, map edge road). Alarm or wave spawns have a hard cap.
- **Why:** Maps dumped large unit blobs out of empty ground at once; units also appeared stacked on blocked cells.
- **Verify:** Checks: `check_transport_spawn`, `check_start_placement`, `predelivery:17`. Spawn cap, free walkable ground, and origin checks.
- **Enforcement:** partial

### GEN-SUPPLY-HEADROOM: Start with enough supply and a little headroom

- **Rule:** At mission start the player has supply for every starting unit plus some headroom (pre-placed depots, pylons, overlords, farms), but only moderately above the used supply (about 23 used -> cap about 30, not 60). Starting short of supply only when the story and mission design call for it.
- **Why:** One mission started over the cap so nothing could be trained; another started with 60 cap at 23 used, which removed all economy decisions.
- **Verify:** Checks: `check_start_placement`. Start-supply headroom check computes used vs cap.
- **Enforcement:** automated

### GEN-RESOURCES-BACK-TO-WALL: Resources sit with their backs to a wall

- **Rule:** Mineral fields, geysers, gold mines and harvest trees normally have their backs against cliffs, water or dense doodads, never free-standing in open ground. The backing element varies per site and fits the terrain. Every resource sits on walkable, buildable ground inside the playable area and is harvestable from a base spot.
- **Why:** Mineral lines floated in open ground; a geyser sat on a doodad and could not be built on; minerals below the playable edge could not be mined, which made an optional objective impossible.
- **Verify:** Checks: `bw_resource_ground`. Resource ground and backing checks; look at each base in the preview.
- **Enforcement:** partial

### GEN-ENEMY-HAS-OUTPOSTS: Enemies own more than one base

- **Rule:** Enemy factions normally have expansions, outposts or extra bases besides their main base, even in early missions, unless the mission design deliberately says otherwise. In later missions enemy forces are spread over several bases across the map.
- **Why:** Missions with one weak enemy base were finished long before any pressure built up.
- **Verify:** Checks: `check_enemy_base_pressure`. Design note ROSTER/base list; enemy-base-pressure checks count independent pressure sources.
- **Enforcement:** partial

### GEN-ORGANIC-MAP-EDGES: Map edges are varied, plausible landscape

- **Rule:** Edges mix forest, cliffs, water, mountains (fitting the tileset) and continue the landscape; never one uniform ring or straight seam. They need not be closed: plausible openings such as roads leading out are welcome. Rivers flow in from and out of the edge, never dead-end at trees or rocks.
- **Why:** Maps were boxed in by a single tree wall or straight cliff band; a river ended in a wall of rocks.
- **Verify:** Checks: `bw_edge_doodads`. Edge checks measure variety and tree-wall share; look at the preview.
- **Enforcement:** partial

### GEN-TARGET-DURATION-AND-THREAT-BUDGET: Planned duration drives the threat budget

- **Rule:** Every mission declares TARGET_DURATION with a per-objective budget. Threats scale with it: about one encounter or wave every 1-2 minutes; rescue/reach/escort paths have at least two threat sites; survive phases get a wave every 1-2 minutes from more than one direction; the main objective cannot be completed before the first threat. Judge every objective by tracing the real map path (route, waves, travel time).
- **Why:** Missions ended after a short, safe walk; a hold objective was finished before the first wave arrived.
- **Verify:** Checks: `check_objective_paths`. Objective-path checks trace routes and count encounters against the budget.
- **Enforcement:** automated

### GEN-FIRST-CONTACT-BEFORE-COMPLETION: First contact before the main objective can be done

- **Rule:** The player meets real opposition before the main objective can be completed. A main objective that can be finished without one fight is a design fault, not a fast mission.
- **Why:** A relay-activation objective was complete about 80 seconds before the first wave even spawned.
- **Verify:** Checks: `gate:design_brief`, `check_objective_paths`. Design brief line FIRST_CONTACT (gate); objective-path checks.
- **Enforcement:** automated

### GEN-RESCUE-NOT-DEFAULT: Rescue and prisoner quests are not a default

- **Rule:** Prisoner and rescue objectives are mission design, used only when the story truly needs them. Rescue is one side-objective type among many, not a default: do not repeat the same side-objective type in consecutive chapters and do not use rescue in most chapters of a campaign unless the campaign design explicitly justifies it. A rescue has a specific reason in its chapter - who is stranded, why they matter, and what changes because they were rescued - not just bonus units.
- **Why:** Rescue quests appeared in mission after mission and became predictable; every mission containing something to rescue made chapters feel monotonous and interchangeable.
- **Verify:** Checks: `check_side_objective_variety`. Side-objective variety across the campaign, including rescue frequency and RESCUE_WHY.
- **Enforcement:** partial

### GEN-CLEAR-OBJECTIVES: Objectives are unambiguous and changes are announced

- **Rule:** Objectives are always unambiguous. Whenever they change mid-mission, show a clear in-game notice (message, sound, ping) so the player does not have to open the objectives screen.
- **Why:** Players missed new objectives that were only written into the log.
- **Verify:** Checks: `check_story_delivery`. Quest message checks (WC3); objective change triggers are reviewed in the opening review (BW).
- **Enforcement:** partial

### GEN-DESTROYED-BUILDINGS-DIE: Destroyed buildings die, they are not removed

- **Rule:** Buildings destroyed by script die normally (kill), never silent removal, so they do not stay on the map or in the fog as ghost "last seen" buildings.
- **Why:** Removed buildings lingered in the fog of war as if they still stood.
- **Verify:** Script review.
- **Enforcement:** manual

### GEN-ORGANIC-REWARDS: Rewards follow from the story

- **Rule:** A quest reward is something that makes sense in the mission's story (a guarded cache, a grateful ally, a captured base, a recovered weapon), never flat money for killing three bandits. Resources are fine when the objective really yields them. Every reward has a REWARD_WHY line. Rewards match the effort: hard optionals deserve strong rewards.
- **Why:** Optional objectives paid "+300 minerals" for destroying a nydus canal; two plain units for a hard optional felt meagre.
- **Verify:** Checks: `check_story_delivery`. REWARD_WHY lines checked; weight vs effort answered in the self-review.
- **Enforcement:** partial

### GEN-NO-SPOILERS-IN-OBJECTIVES: Quest text never reveals rewards or boss mechanics

- **Rule:** Quest and objective text never names the reward in advance ("reward: 300 gold"), and never spoils boss mechanics. Rewards stay a surprise; describe them vaguely at most.
- **Why:** Quest texts listed the exact reward item and gold, and a quest description explained the boss's phases.
- **Verify:** Grep quest/objective strings for "reward", amounts and item names before delivery.
- **Enforcement:** manual

### GEN-OPTIONAL-REVEALED-DURING-PLAY: Optional objectives appear during play

- **Rule:** Optional objectives are revealed during the mission through a fitting event (discovering a place or character, a character mentioning it) after some play time, not at mission start, and then added to the objectives list as a short line. Hint them before the player reaches the place.
- **Why:** Side quests were dumped on the player during the intro, all at once.
- **Verify:** Checks: `predelivery:30`. Quest-reveal timing checks.
- **Enforcement:** automated

### GEN-OBJECTIVE-CLEANUP: Finished objectives clean up their hints

- **Rule:** Once an objective is completed, its on-screen hint, counter, info text or objective line is updated or removed.
- **Why:** An info text about a finished objective stayed on screen for the rest of the mission.
- **Verify:** Checks: `predelivery:11`. Progress-display cleanup checks.
- **Enforcement:** automated

### GEN-VARY-QUEST-STRUCTURE: Vary objective structure and type

- **Rule:** Do not default to one main quest plus two side quests. Vary per mission: several main objectives, 0-3+ side quests, objectives added or changed mid-mission. Main objectives vary too (hold, escort, rescue, retrieve, stealth, stop a ritual, capture points, assassinate, escape); base destruction only when the story fits. Neighbouring missions use different objective types. Each chapter declares `MISSION_HOOK: <what makes this mission distinct> :: <how it differs from the previous chapters>`; the same landmark/objective motif (for example a temple with a neutral pylon) is not reused in neighbouring missions without `MOTIF_REPEAT_OK: <reason>`. Layout, objectives and set pieces must not feel interchangeable between chapters.
- **Why:** A campaign repeated "destroy three buildings within a time limit" in two neighbouring missions, and missions felt monotonous: always a bottom start, always the same temple-and-pylon motif.
- **Verify:** Checks: `check_mission_type_variety`, `check_side_objective_variety`. Mission-type, hook and motif variety checks across the campaign folder (BW); manual in WC3.
- **Enforcement:** partial

### GEN-NO-ATTACK-WARNINGS: No attack warnings by default

- **Rule:** Default is no "enemy attack incoming" warnings and no announced attack timing. Use them only occasionally with an explicit design reason or as a deliberate campaign feature.
- **Why:** Every mission announced every wave; it removed tension and became a habit.
- **Verify:** Checks: `predelivery:19`. Announcement checks flag attack-warning texts unless an ANNOUNCE_OK reason exists.
- **Enforcement:** automated

### GEN-VARIED-BASE-ELEVATION: Bases at normal or varied elevation

- **Rule:** Bases default to normal or varied elevation. A high-ground base with one narrow ramp only when the mission logic justifies it, and only occasionally per campaign.
- **Why:** Enemy bases sat on a raised plateau with one narrow passage in almost every mission.
- **Verify:** Checks: `predelivery:20`. Base-elevation checks compare a base with its surroundings and earlier missions.
- **Enforcement:** automated

### GEN-VARY-INTRO-CONCEPTS: Vary intro concepts by story

- **Rule:** Do not always show the enemy base and then the player's base. Choose the intro per story (hero dialogue in the landscape, arrival, ongoing attack, flashback, enemy-only scene, minimal intro) and justify it in the design note.
- **Why:** Intros followed the same two-shot template in every mission.
- **Verify:** Design note intro line; manual.
- **Enforcement:** manual

### GEN-DIALOGUE-TIMING: Dialogue lines follow each other closely and never overlap

- **Rule:** At most about one second between spoken lines; interruptions follow immediately. Lines never overlap and are never cut off: the next line or a cinematic waits for the running line's real duration plus a short gap. Longer pauses only when someone afterwards schemes with the player.
- **Why:** Five-to-ten second gaps between speakers; a death line was cut off by the cinematic that started 0.5 s later.
- **Verify:** Checks: `predelivery:8`. Dialogue gap checks (BW); voice delivery checks (WC3); timing review in the opening review.
- **Enforcement:** partial

### GEN-EXPLAIN-TIMERS-AND-HAZARDS: Every timer, special building and hazard is explained and marked

- **Rule:** Never show an unexplained countdown or mechanic building. Each visible timer and special building has a clearly announced purpose. Hazard zones and important areas are marked in the play area itself (visible effects, warning text with sound, an all-clear notice), not only on the minimap.
- **Why:** A countdown ran with no explanation; a hazard zone existed only as a minimap ping the player never watched.
- **Verify:** Checks: `predelivery:12`. Countdown and mechanic-reason checks; visibility is manual.
- **Enforcement:** partial

### GEN-TIMER-EXPIRY-ACTS: A timer that runs out does what it announced

- **Rule:** Every visible timer's expiry triggers its announced effect promptly and noticeably. Every loss countdown has a visible timer window with the remaining time. Test timer expiry before delivery. A defeat trigger must never be true at mission start: initialise a countdown (or any defeat-relevant value) in the very first trigger, before dialogue waits, or guard the defeat with a switch set once the value is initialised; the countdown otherwise sits at its initial 0 and the defeat fires during the opening. Every defeat shows its reason first and waits long enough to read it before the defeat screen.
- **Why:** A timer reached zero and nothing happened; a loss condition ran without any visible countdown; and a mission was lost after about 24 seconds with no reason shown, because the countdown was only set at the end of the opening dialogue.
- **Verify:** Checks: `predelivery:12`, `check_base_defeat`. Countdown and defeat-guard/reason checks.
- **Enforcement:** automated

### GEN-CHOICE-BEACON-COLORS: Choice beacons use distinct colours

- **Rule:** Choice beacons or signals use one distinct colour per option (StarCraft campaign standard), are reachable, and the text names which colour means which choice.
- **Why:** Two beacons looked identical and the text did not say which was which.
- **Verify:** Manual: walk to each beacon; read the text.
- **Enforcement:** manual

### GEN-NO-DEAD-SPEAKERS: Dead characters do not speak

- **Rule:** Dialogue never comes from a dead speaker. Use story units or unit-type transmissions, revive or protect the hero, or branch the lines, as Blizzard did.
- **Why:** A character killed earlier kept delivering lines.
- **Verify:** Dead-speaker check (WC3); manual elsewhere.
- **Enforcement:** manual

### GEN-TEST-EVERY-INSTANCE: Test every instance of a scripted mechanic

- **Rule:** Each scripted mechanic is tested per instance (every cage, prisoner, beacon, gate), not only the first of several identical objects.
- **Why:** The first cage worked; the others released nothing.
- **Verify:** Self-review question on per-instance testing; trigger test maps where available.
- **Enforcement:** manual

### GEN-PLAUSIBLE-HAZARDS: Hazards are plausible and deal real damage

- **Rule:** Think through who a map-wide hazard affects: natural hazards hit every faction in the zone unless the story explains an exception. Damage is real damage; never implement damage by setting HP to a percentage (that heals units already below it). Claimed traits (e.g. frost immunity) are shown in game.
- **Why:** A frost hazard set units to a fixed HP percentage and healed the badly hurt ones.
- **Verify:** Checks: `predelivery:15`. HP-setting check (BW); manual review of hazard scripts.
- **Enforcement:** partial

### GEN-UNITS-HAVE-A-PURPOSE: Every new unit has a visible purpose, explained on first sight

- **Rule:** Every new custom unit has a clear gameplay purpose (attack, abilities, or an obvious role explained in its tooltip). When a special unit or mechanic can be met before its explanation, the explanation triggers no later than the first sighting.
- **Why:** Inert units stood around with no apparent use; a mechanic was explained only at a far location.
- **Verify:** Unit tooltip/role checks (WC3). Brood War: SHOWCASE lines checked by tools/bw/check_showcase.py, which the gate does not run yet; run it yourself.
- **Enforcement:** manual

### GEN-ANTICIPATE-THE-PLAYER: Anticipate what a player will do

- **Rule:** Design for what a player would really do: kill a suspected traitor's assets early, fly or lift buildings to a target, burrow, teleport, walk around guards. Handle it in the design.
- **Why:** Objectives were cheesed by lifting a building and flying it to the target region.
- **Verify:** Checks: `check_objective_shortcuts`. Objective-shortcut checks per player ability.
- **Enforcement:** automated

### GEN-NO-AIR-INDOORS: Air units only where plausible

- **Rule:** No air units in installation or indoor missions. Outdoor escape missions with enemy air need much stronger anti-air for the player. Check that every air unit's presence fits the plot.
- **Why:** A flying hero appeared in an indoor escape mission.
- **Verify:** Manual review of roster vs tileset.
- **Enforcement:** manual

### GEN-FACTION-COLOURS-AND-HEROES: Fixed faction colours, distinct hero colours, sturdy objectives

- **Rule:** Each faction keeps a fixed, fitting colour across the campaign; heroes stand out by colour; objective buildings are sturdy; plot-critical targets stay invulnerable until they are meant to be destroyed; allies share vision and fight actively; target locations are marked.
- **Why:** A plot-critical structure died before its scene; allies stood idle.
- **Verify:** Checks: `check_hero_own_color`, `check_ally_vision`. Player colour checks; manual review.
- **Enforcement:** partial

### GEN-VARY-START-POSITION: Vary the player start position between missions

- **Rule:** The player does not always start at the bottom of the map. Choose the start position from the mission design (approach direction, enemy placement, expansion layout, story entry point): top-left, top-centre, top-right, middle and clock positions such as 11, 1 or 2 o'clock are all valid. Declare `START_POSITION: <sector or clock position> :: <design reason>` in the design note, and place enemy bases, expansions and objectives relative to the chosen start, never copied from a bottom-start template. Repeating the previous mission's sector needs `START_POSITION_REPEAT_OK: <reason>`.
- **Why:** Every mission started bottom-left, which made a campaign predictable and wasted layout possibilities.
- **Verify:** Checks: `check_mission_type_variety`. The measured sector of the human start location must match the declaration and differ from the previous mission; placement relative to the start is judged in the self-review.
- **Enforcement:** partial

### GEN-MAP-LOOKS-DIFFERENT: Each mission looks clearly different from the previous one

- **Rule:** Each mission's whole map (layout, palette, doodad families, lighting, landmarks), not only the start layout, is clearly different from the previous mission. Never build on a reused or near-identical terrain base or terrain preset. Every map gets its own start layout.
- **Why:** Two chapters looked the same because the second chapter's terrain generator was copied from the first with only the seed changed.
- **Verify:** Checks: `gate:design_brief`, `check_base_copy`. Design brief VARIETY_VS_PREVIOUS line (gate); manual comparison of previews.
- **Enforcement:** partial

### GEN-NON-SQUARE-OK: Map dimensions follow the mission

- **Rule:** Maps need not be square (128x96, 192x128 are welcome). Size follows content: a mission with few ideas gets a smaller, denser map; size generally grows with campaign progress.
- **Why:** A third mission was smaller than the first two without a reason.
- **Verify:** Manual.
- **Enforcement:** manual

### GEN-PRAISED-IDEA-NOT-COPIED: A praised idea is not copied into every mission

- **Rule:** When the user praises a mechanic, reuse it only occasionally and think fresh each time. Praise is not a template.
- **Why:** A praised energy-restoring structure started appearing in every following mission.
- **Verify:** Manual.
- **Enforcement:** manual

### GEN-FRESH-SIDE-QUESTS: Side quests are fresh and come from the story

- **Rule:** Side quests are varied and creative, thought up from each mission's story; never picked from a fixed list of used quest types. Optional objectives have a real, noticeable effect; units the player rescues or takes over matter later, ideally against enemies they counter.
- **Why:** A second energy structure as an optional was redundant because the first already did the job.
- **Verify:** Checks: `check_side_objective_variety`. Manual; side-objective variety check (BW).
- **Enforcement:** partial

### GEN-INTRODUCE-DESTRUCTIBLE-TARGETS: Notable destructible targets are introduced first

- **Rule:** A notable destructible structure (a temple in the map centre) is introduced in the briefing, objectives or dialogue before the player can find and destroy it, and destroying it has a clear, communicated consequence.
- **Why:** Players destroyed a central structure that had never been mentioned; nothing told them what it changed.
- **Verify:** Manual.
- **Enforcement:** manual

### GEN-STRAY-TILES: No stray terrain patches

- **Rule:** No random isolated terrain patches (a square of water in dirt, a lone tile of another texture) and no doodads or decals that show hard-edged square backgrounds. Scan for stray tiles and inspect close-ups before delivery.
- **Why:** An automated rectangle check passed, but the reviewer still found blocky square patches in the preview.
- **Verify:** Checks: `seams`, `predelivery:26`. Tile patch checks; then look at close-ups yourself.
- **Enforcement:** partial

### GEN-DOODADS-HAVE-A-STORY: Story-implying doodads need their people

- **Rule:** Campfires, tents and camps are justified by nearby units (neutral, creeps or enemies), never placed alone. Notable standalone doodads (pillars, statues, shrines, ruins) need a purpose: a camp, a quest location or a story object.
- **Why:** Lone tents and a single statue in an empty clearing made places feel random.
- **Verify:** Checks: `bw_zone_doodads`. Doodad purpose checks (WC3); manual (BW).
- **Enforcement:** partial

### GEN-SECOND-HERO-VIA-STORY: Extra heroes join through the main story

- **Rule:** Many missions give the player a second (sometimes third) hero introduced in a story-fitting way (joins, rescued, arrives mid-mission). Gaining a hero is never an optional side quest; it happens through the main storyline.
- **Why:** A second hero was hidden behind an optional quest most players skipped.
- **Verify:** Manual (design note heroes section).
- **Enforcement:** manual

### GEN-HERO-AND-INFILTRATION-MISSIONS: Sometimes hero or infiltration missions

- **Rule:** Chapters are sometimes hero missions or infiltration missions (no base, small squad, stealth) for variety. Whether a base-less mission has only heroes or heroes with units is decided per mission. Infiltration maps need a guided path with chokepoints, a hard cap on alarm spawns, and stealth for at most half of the chapter.
- **Why:** Campaigns that were only base building felt the same mission after mission.
- **Verify:** Manual.
- **Enforcement:** manual

### GEN-ESCORT-ROUTES-DANGEROUS: Escort and escape routes are traced and dangerous

- **Rule:** In escort, flee or route missions trace every route before building. The escort route is long and leads through dangerous ground so the player has to act; each escape route can be intercepted without breaking an enemy base and does not share the enemy wave corridor.
- **Why:** A 22-tile safe escort route needed no player action; an escape route ran straight between two enemy bases.
- **Verify:** Checks: `check_escort_route`. Escort route checks.
- **Enforcement:** automated

### GEN-TECH-GROWS: Each mission unlocks more tech, campaign-style

- **Rule:** Tech follows the Blizzard campaign model: each mission unlocks a fitting tier with matching upgrades, more than the previous mission. Same tech only as justified mission design (a hero-only mission). Early missions restrict the tech tree to the chapter's level. A mission that gives the whole tech tree declares TECH_LEVEL full with a reason on the same line; the following lines never supply a missing reason.
- **Why:** Two consecutive missions had identical tech; an early mission offered the full tree.
- **Verify:** Checks: `check_tech_restriction`, `predelivery:31`. Tech progression checks across the campaign folder.
- **Enforcement:** automated

### GEN-VOICE-DELIVERY-NOTES: Voice lines carry emotion and delivery notes

- **Rule:** Voiced lines need emotion, emphasis and natural pauses (one-word clauses are not rushed). Use the TTS engine's prosody options and always write delivery notes (emphasis words, pauses, emotion, tempo) into the dialogue script so better voice tools can use them later. Voice lines are louder than unit sounds.
- **Why:** Flat, rushed TTS lines; no notes for a later re-recording.
- **Verify:** Checks: `check_voice_delivery`. Voice delivery markup checks.
- **Enforcement:** automated

### GEN-RESPECT-DELIVERED-AND-EDITED: Never redo delivered maps or overwrite the user's edits

- **Rule:** A new rule applies to future builds only. Never regenerate or rebuild a delivered map without the user's explicit OK; fixes that follow from test-run results the user sent are allowed. "Check this" means verify and report, not change. In maps the user edited, keep his resource amounts, tech settings, locations and layout exactly; unusual values are intentional.
- **Why:** A rebuild replaced the user's editor changes; a recentered location made a difficulty unselectable.
- **Verify:** Checks: `provenance`. Provenance check before changing a map; manual.
- **Enforcement:** partial

### GEN-ASK-HOW-NEW-CONTENT-IS-TESTED: Ask how new content gets tested

- **Rule:** Before building a mission with new or changed units, heroes, buildings or abilities, ask the user whether they will be tested in game by the user, or through a generated test map. Without a test, say "not tested in game".
- **Why:** New units shipped untested and failed in the first playtest.
- **Verify:** Design note records the answer; manual.
- **Enforcement:** manual

### GEN-HONEST-PROOF-LEVEL: Say which proof level was reached

- **Rule:** Static checks and simulations are not in-game proof. Report for every claim whether it was checked statically, in a simulation, on a test map the user ran, or not at all. Never report "green" for paper-only checks.
- **Why:** Maps reported as verified failed on the first load because they had never been opened in the game or editor.
- **Verify:** Checks: `check_review_claims`. Self-review "not tested in game" answer; review-claims check (BW).
- **Enforcement:** partial

### GEN-PORT-ONLY-EXISTING-MECHANICS: Rules stay in their game

- **Rule:** Feedback stays in the game it was given for. Never port Warcraft III rules to StarCraft or the other way round unless the user says a rule is general. When an idea moves to another game, first verify the mechanic exists there (Brood War has no items, hero XP or day/night); if it does not, mark it "no" instead of inventing a substitute. The absence of a mechanic is not a rule.
- **Why:** WC3-derived rules leaked into StarCraft guides and checks and had to be removed.
- **Verify:** Manual: each rule doc names its game.
- **Enforcement:** manual

### GEN-EXAMPLES-ARE-STRUCTURE: Examples show structure only

- **Rule:** Repository examples show the pipeline and file structure only. Never copy an example's mission design, layout, story, exception lines or numbers. Design lists and catalogues are prompts, not boundaries; invent your own.
- **Why:** Agents delivered thin variants of the example mission and copied its exception lines.
- **Verify:** Checks: `gate:example_copy`. The gate refuses unchanged examples and copied exception lines.
- **Enforcement:** partial

### GEN-ENGLISH-DELIVERABLES: Everything public and in game is English

- **Rule:** All in-game text, names, dialogue, documents, catalogues and file names that end up in a map or a public repository are English. Chat with the user stays in the user's language.
- **Why:** Design notes and quest text were delivered in German.
- **Verify:** Manual; the design note template is English.
- **Enforcement:** manual

### GEN-DESCRIPTIVE-FILE-NAMES: Deliveries have descriptive names

- **Rule:** Files sent to the user carry campaign, chapter and mission title (e.g. Campaign_Ch2_Mission_Title.w3x and _Minimap.png), never bare M1/M2. Send only the maps made or changed in the current session, as one ZIP.
- **Why:** The user received a folder of M1..M8 files and could not tell versions apart.
- **Verify:** Gate names the delivery ZIP; manual.
- **Enforcement:** manual

### GEN-TOP-DOWN-PREVIEW: Preview is a top-down image from the real map data

- **Rule:** Every finished map comes with a PNG preview rendered top-down (minimap style) from the real map data, no oblique reconstructions, and the minimap image is embedded in the map. "Make the map look better" means the map file, not the PNG.
- **Why:** Oblique reconstructed previews hid the real terrain problems.
- **Verify:** Checks: `opening_review`. Preview checks.
- **Enforcement:** partial

### GEN-IDEA-FEASIBILITY-BRIEFING: Brief the user on what the game can and cannot do before building a proposed idea

- **Rule:** Whenever the user proposes an idea or approach, in any area of this forge (for example a new mission mechanic, a changed unit setting, or any terrain, trigger, briefing, sound, UI, campaign or tooling idea), tell the user plainly, **before building**, what the target game and its editor can and cannot do for that idea: the hard limits, what works, what works only partly and with which trade-offs, and realistic alternatives. Then let the user choose how to proceed. If the idea works as proposed, say so briefly and continue. Do not turn ordinary implementation details into option menus (`GEN-DECIDE-AND-DEFEND`); this briefing is about engine and editor feasibility. Base the briefing on the known-limits pointers below and the linked docs; never invent limits or numbers, and say plainly when a limit is uncertain or untested.
- **Why:** An idea can be impossible or only partly possible in the game engine. Building first, without stating the limits and the workable alternatives, wastes a build round and can drift away from what the user wanted.
- **Verify:** Manual review before building: the reply to a proposed idea states the relevant hard limits, what works, partial options with trade-offs and realistic alternatives, and the user chose the direction when the idea was not fully supported.
- **Enforcement:** manual

#### Known limits in StarCraft: Brood War (pointers, not a complete list)

Check these before briefing an idea that touches them, and link the doc instead of quoting numbers from memory:

- **Terrain comes from the game's tilesets**: cliffs, ramps, shores and doodads follow the tileset files; ramps exist only in the sizes and shapes the tileset provides: `docs/bw-terrain-setup.md`, `BW-RAMPS-MATCH-THE-TILESET` (`docs/rules/bw-terrain-and-doodads.md`).
- **Add-ons cannot be attached by a trigger**: `Create Unit` cannot attach add-ons, so attached add-ons are pre-placed: `docs/bw-campaign-design.md`.
- **Briefing text and in-game text use different colour palettes**: the same colour code can mean different colours: `docs/bw-campaign-design.md` (briefing text).
- **EUD (Extended Unit Death) tricks** enable genres such as bullet hell, but are compatibility- and security-sensitive; default to standard triggers and use EUD only when the user asks and accepts the risk: `docs/funmap-patterns.md`.
- **Three-player rotational symmetry is not possible on the tile grid**; use a near-symmetric layout and say so: `docs/bw-ranked-maps.md`.
- **Maps must open in the editor** (ScmDraft 2) without errors: `docs/rules/bw-editor-and-delivery.md`.

### GEN-RESEARCH-BEFORE-BUILDING: Research before building an unfamiliar aspect

- **Rule:** Before working in an area the agent has not done before (examples: briefing portraits and voice wiring, a new file format, a funmap genre), the agent must: (1) Research how it is done correctly first: inspect the equivalent stock game files and data, read the editor and format docs and community references, and note the concrete values that matter (field names, defaults, sizes, aspect ratios). (2) Design its own way to compare against the reference and to learn the aspect properly, for example field-by-field diffs against stock files, renders at the real in-game size and aspect next to the stock asset, measurable thresholds, and selftests on real loaded files rather than mocks. (3) Write down the findings as rules and checks before or while building, not only after a fault is reported. (4) Only then build. Never assume engine behaviour that has not been verified, and state what is still untested.
- **Why:** An unfamiliar aspect built from assumption or unchecked guesses produces results that do not match how the game really does it, for example a camera setup or data wiring that differs from the stock files. Researching the stock files, docs and references first, and designing a measurable comparison against them, finds the correct approach before a build round is spent, and recording the findings as rules and checks keeps the lesson.
- **Verify:** Manual review before building: for an area the agent has not done before, the notes or design record show the research (stock files and data, editor and format docs, community references) with the concrete values, the chosen comparison method against the reference, and the rules or checks written from the findings; unverified engine behaviour is stated as untested.
- **Enforcement:** manual

### GEN-VERIFY-EXACT-BUILD: State build facts only from the exact saved file and resolve every warning

- **Rule:** Never state a fact about your own build from assumption. Before reporting a value, unit, trigger, setting or file size, open and inspect the exact saved .scx/.scm file that will be delivered, and inspect it again after every rebuild. Never ignore a checker WARN: fix it or record a concrete review for each one.
- **Why:** A report based on the build script or an earlier build can describe a different map, and an unread warning can hide a real fault.
- **Verify:** Checks: `check_build_quality`. The delivery gate compares BUILD_EVIDENCE with the final file and requires a resolution for every warning; the reported wording is manual. See docs/bw-build-quality.md.
- **Enforcement:** partial

### GEN-NO-KNOWN-FAULTY-VARIANTS: Test and preview maps contain no variants with known faults

- **Rule:** Never include a variant whose faults are already known in a test map, preview map or delivered alternative. Fix and verify it first, or leave it out.
- **Why:** A tester offered a known broken variant spends time on a fault that was already known.
- **Verify:** Checks: `check_build_quality`. Fails when a KNOWN_FAULT variant or file is included in the delivered map or an alternative; recording newly known faults is manual.
- **Enforcement:** partial

### GEN-ALTERNATIVES-KEEP-APPROVED: Keep the approved version alongside a requested alternative

- **Rule:** When the user asks for an alternative, deliver the new version and keep the previously approved version alongside it, unchanged and clearly distinguishable. Remove the approved version only when the user asks to replace it.
- **Why:** An alternative that replaced the approved version took away content the user had already accepted.
- **Verify:** Checks: `check_build_quality`. Fails when an ALTERNATIVE line loses either version; declaring every requested alternative is manual.
- **Enforcement:** partial

### GEN-FEEDBACK-STATES-GENERAL-RULE: Feedback states the general rule, the case is only an example

- **Rule:** Every feedback item and issue states the general rule first: the class of defect, the scope it applies to (units, buildings, triggers, objectives, dialogue, terrain, tech, and so on), and what correct behaviour looks like in general. The concrete observed case is only an example illustrating the rule, never the whole issue; title and body must not be limited to the example. Before filing, check neighbouring variants - other races or factions, other unit and building types, other mission types, and the same pattern in other systems - and name them in the issue so the fix and its check cover the class, not the instance. Checks and selftests derived from feedback assert the general property with known-bad and known-good cases across variants, not only the reported example. If an existing open issue is too specific, generalize it (comment or edit) instead of filing a second narrow issue for the next variant.
- **Why:** Feedback written too case-specifically (one unit, one building, one trigger, one mission situation) produced a fix for the single case and left the same defect possible everywhere else; a starting caster that cannot act is one instance of every starting unit having to be usable from minute one.
- **Verify:** Manual, screened by the feedback pipeline: reports carry `general_rule` and `neighbouring_variants` fields (`tools/feedback/report.py add --general-rule ... --neighbouring-variants ...`), `tools/feedback/triage_check.py` warns on a missing, case-repeating or too-short general rule and on missing variants (blocking under `--strict`), and the issue templates require both sections. Whether the stated rule is truly general is judgement.
- **Enforcement:** manual
