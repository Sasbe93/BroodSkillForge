# <Mission name> - Design Note

StarCraft: Brood War mission (.scx, <tileset>, <size>). One-paragraph premise.
Worked example: templates/Design_Note_example_bw_mission.md (structure only: never copy its QUALITY_BAND_OK line).

## Build verification
Required for every new map; see docs/bw-build-quality.md. Keep BUILD_QUALITY: required. Delete only lines that do not apply.
BUILD_QUALITY: required
BUILD_EVIDENCE: <file name> :: <SHA-256 of the inspected final map>
CURRENT_DECISION: <id> :: <current design decision>
AI_PLAN: repeated :: <how the computer keeps sending attack waves>
AI_PLAN: finish :: <how the computer finishes a weakened opponent>
AI_PLAN: gather :: <when gathered groups leave their gather point>
TERRAIN_VARIANT: <classic|free> :: <reason or user choice>   (classic: ISOM cliffs, stock ramps, placecheck; free: other ramps)
Optional when applicable: SUPERSEDED_DECISION, REVIEWED_WARN, INCLUDED_VARIANT, KNOWN_FAULT, ALTERNATIVE, AI_GATHER, AI_FINISH
(formats in docs/bw-build-quality.md).

## Campaign outline
Chapter list of the campaign this mission belongs to (a stand-alone mission still gets a short outline first).
As a table with a Goal (or Pattern) column; neighbouring chapters use different patterns (objective type, pressure,
target count), e.g. not "destroy 3 targets before a countdown" twice in a row.

## Story
## Objectives
- Required: ...
- Required (defeat conditions, visible in the quest log): ...
- Optional (if any): ... Reward (if any): ...

## Side objectives
One line per optional objective (none is fine). Vary the type: rescue or free a unit that joins, capture or protect a
place, reach or hold a place, escort, gain an ally, a secret, a choice. At most one destroy side objective per mission and
never in two neighbouring missions. The reward follows from the objective (see Rewards below), none is fine.
Checked by side_objective_variety (exception: SIDE_OBJECTIVE_REPEAT_OK: <reason>):
SIDE_OBJECTIVE: <name> :: <rescue|capture|protect|reach|hold|escort|ally|secret|collect|choice|destroy|other> :: <units|tech|base|ally|info|none|resources>
RESCUE_WHY: <name> :: <who is stranded> :: <why they matter> :: <what changes because they were rescued>   (only for a rescue side objective)
(Do not repeat the same side-objective type in consecutive chapters and do not use rescue in most chapters;
SIDE_OBJECTIVE_REPEAT_OK: <concrete reason> only when the campaign design explicitly justifies it. Say how this
type differs from the previous chapters and why it follows from this place, faction and story beat.)

## Rewards
One line per reward. The reward is what the objective yields in the story, with a source the player sees (freed
prisoners join, a captured depot gives its stored resources, a saved scientist unlocks tech, a won ally sends troops):
REWARD_WHY: <objective> :: <reward> :: <in-world source the player sees>

## Mission type
What the player mainly does, the pressure, and how many targets. Neighbouring missions differ: never the same type and
pressure as one of the previous 2 missions, nor the same type and target count (exception only with a reason):
MISSION_TYPE: <destroy-targets|conquest|escort|hold|rescue|hero|reach|capture> :: <time-limit|waves|hold-timer|none> :: <target count>
MISSION_TYPE_REPEAT_OK: <reason>               (only when a repeat is deliberate)
START_POSITION: <top-left|top-centre|top-right|middle-left|centre|middle-right|bottom-left|bottom-centre|bottom-right|11 o'clock|1 o'clock|2 o'clock> :: <design reason: approach direction, enemy placement, story entry>
MISSION_HOOK: <what makes this mission distinct> :: <how it differs from the previous chapters>
DEFEAT_CONDITION: <base-loss|all-buildings|hero-survival|escortee|specific-structure|timer|none|other> :: <why it fits this mission>
(Start sector, hook/landmark motif and defeat type differ from the previous mission, or justify the repeat with
START_POSITION_REPEAT_OK / MOTIF_REPEAT_OK / DEFEAT_REPEAT_OK. Enemy bases and objectives sit relative to the
chosen start, not copied from a bottom-start template. Self-evident defeat conditions are not written as
objectives.)

## Start setup
What the player owns at mission start follows the story and differs from the previous missions. Default: a small
core to build up from (a hall, 2-6 workers, at most one tech building, a small squad). Towers, ready new tech buildings
and more than 3 of a newly unlocked unit only with a reason:
START_SETUP: <no-base|build-up|small-base|established> :: <story reason>
START_DEFENSE_WHY: <what> :: <reason>          (only if more than 2 towers at start)
START_GIFT_WHY: <unit or building> :: <reason>  (only for a ready new building or more than 3 of a new unit)
Every starting unit is usable from minute one in its expected role (check 88): no dead weight locked behind
research, a missing merge partner, building, energy or upgrade. Delayed usefulness only as documented design,
told to the player, and never counted as combat strength in POWER_BUDGET:
STARTING_UNIT_OK: <unit> :: <reason and how the player is told>   (only for deliberate delayed usefulness)

## Rescue groups and signals
For each rescuable group, state how and where it joins and list every unit and building the transfer hands over; name intended
building captures under Rewards. For every prominent central building, state its purpose, ownership and whether it must be defended.
One line per beacon and per portal, pylon or landmark used as a signal:
SIGNAL: <location> :: <purpose> :: <when it activates and how the player learns it>
Delete these lines when the mission has no rescue group or signal.

## Scene views
One line per in-mission dialogue scene that centres the camera on (or speaks at) a location; the player must see that
location from the first line (no black screen):
SCENE_VIEW: <scene> :: <location name> :: <alliance-vision | revealer | own units present>
(alliance-vision: the alliance and its shared vision start before the first line; revealer: `m.scene_reveal(loc, player)`
before the first line, removed after the scene unless the vision should stay; own units present: the player's units
stand there at that moment.)
Every Map Revealer is removed again with 'Remove Unit' (never '... At Location': revealers are never inside a location).
A reveal that stays needs a reason the player hears (check 61):
REVEAL_PERMANENT: <location> :: <reason> :: "<line the player hears, quoted exactly from the map text>"
An event camera that shows an attack creates the units while the revealer still stands (SPAWN_AFTER_REVEAL_OK: <reason>).
Scheduled pauses after the opening: at most 4, never two within 120 s (PAUSE_OK: <reason> for a scene-driven story mission).

## Planned duration (every mission)
Declare how long the mission should take on Normal, and give each main and side objective a share of that time.
Walking is only a small part of the budget; the rest is fighting, choices and pressure. Path encounters scale with
that budget: about one real encounter or decision point per 1-2 minutes of the objective's time, and a rescue, reach
or escort route still has at least two threat sources (the two-encounter baseline). A survive or hold objective
gets scripted waves about every 60-120 seconds, rising, from more than one direction. The first real pressure arrives
in the first 2-4 minutes. A walk+fight estimate below about a third of the budget, or a main objective that can be
finished before the first wave or path encounter, means a redesign (or a shorter declared duration).
TARGET_DURATION: <Normal minutes> :: <Easy / Hard> :: <objective>=<minutes>; <objective>=<minutes>
POWER_BUDGET: <player start force, economy and income> :: <enemy forces, bases, outposts, waves and income> :: <why the enemy is a real challenge for the planned duration>
FIRST_CONTACT: <m:ss of the first fight> :: <what the first fight is and where> :: objective <m:ss, the earliest time the first main objective can be done>
VARIETY: <what is new compared with the previous mission> :: <mission type, start position, tileset, mechanic or enemy that differs>
SYSTEM_VALUE: <system or key building> :: <decision it creates> :: <concrete benefit> :: <what happens if ignored>
RESCUE_BUDGET: <total rescuable unit count> :: <total value> :: <why that many (or 0 :: none :: reason)>
CHOICE_INTEGRITY: <claimed choice or twist> :: <bypassable? yes/no and how> :: <intended? dialogue and objectives agree?>
MAIN_BASE_RESERVE: <total minerals+gas number> :: <breakdown per field/geyser and why that number>
(Design brief, checked by tools/lib/design_brief.py in the gate: the first contact must come before the earliest objective
completion, otherwise the objective is done without a fight; FIRST_CONTACT_LATE_OK: <reason> only when a quiet start is
the design. Estimate times from path lengths and wave timers, and say in the self-review which were not measured in game.)
OBJECTIVE_PATHS_EASY_OK waives the difficulty rules, not a missing TARGET_DURATION line.

## Objective paths (every mission)
For every main and side objective, trace the real path on the map (player start to each target, a rescue there and back,
scripted waves to the player base with travel and arrival times, approach directions and chokes) and judge whether the
mission is a challenge for its planned duration. Draw the paths on the routes PNG. A path whose encounters do not
match the budget, a survive timer that lets waves arrive less often than about every 120 s, or every wave through one
choke, means a redesign.
OBJECTIVE_PATHS: <objective> :: <path(s) with length in tiles and travel time> :: <threats on the way / waves and directions> :: <why it is a challenge>
OBJECTIVE_PATHS_EASY_OK: <reason>            (only when a short, safe or single-choke path is deliberate)

## Shortcuts
For each reach, rescue, capture or escort objective: which of the player's units, buildings and abilities could skip
the guarded path (lift-off, flyers, drops, Recall, Nydus Canal, cloak, burrow,
building next to the target), and how the mission blocks each one, or why skipping is fine.
OBJECTIVE_SHORTCUTS: <objective|location> :: <vectors the player has> :: <how each one is blocked>
SHORTCUT_OK: <objective|location> :: <vector> :: <why it is fine>      (only for an accepted shortcut; a liftable
             defended building uses the vector 'lift off'; a bonus find with no objective uses the vector 'bonus')
Guards the player can walk around with a detour of at most 20 % do not count as path encounters (check 51); on open
ground use missionkit.route_guard (a pack that charges the route when the player passes).

## Pressure sources
Which bases or off-map sources feed the waves and the AI. At least two independent sources; one early-reachable base
that is not the objective must not switch off all attacks.
PRESSURE_SINGLE_OK: <reason>      (only when one source is the design)
Every wave spawn location has a source the player can see: an enemy building or nest within 8 tiles, a cave/hole doodad
within 6 tiles, the map edge within 4 tiles, or a transport created with the wave. A wave next to a nest stops or weakens
when the nest dies (gate it on 'Command at least 1 <building>'). One line per spawn location and producer (checks 58 and 90):
WAVE_SOURCE: <location> :: <building|cave|edge|transport> :: <what the player sees> :: P<n> :: <producer> -> <unit, unit> :: tech <building, building|none>
> Use P3/P2 when P3 owns the scripted wave and P2 owns its buildings. Alternative trigger source, replacing the last two fields:
> :: P<n> :: trigger -> <unit, unit> :: visible <what the player sees and why the units come from there>
> Without enemy pressure: WAVE_SOURCE: none :: <reason>
NEST_WAVES_OK: <location> :: <reason>      (only when waves next to a nest keep coming after it dies, e.g. a warp gate elsewhere)
Pressure lasts until the mission can end: after the last scripted wave something still attacks until the victory
(repeating waves, a wave tied to the objective, a timed victory soon after the last wave; check 62):
PRESSURE_TAIL_OK: <reason>      (only when a quiet ending is the design)

## Tech level
TECH_LEVEL: <early|mid|late|full> :: <chapter, e.g. M2 of 8, or stand-alone> :: <what the player gets and why>
TECH_LOCK_OK: <unit or building> :: <reason>   (only for a lower-tier lock while higher-tier tech is open; the
lock must also be told to the player in the briefing)

## Escort route (only for escort missions)
ESCORT_ROUTE: <escortee> :: <length in tiles and minutes> :: <threats with locations> :: <what the player must do>
(Trace the route before building and draw it in the routes PNG: at least a third of the map width or several minutes of
travel, through dangerous ground, an escortee that cannot survive alone, every threat reachable by the player without
breaking an enemy base.)

## Briefing and voice
- Briefing: who speaks (portraits), what the objectives screen shows. Briefing objectives: no repeated
  "Objectives:" heading, one short line per objective, target counts stated, no place-name or hero-name lists
  (heroes collectively).
- Voiced lines: every story line voiced (edge-tts with delivery notes, docs/bw-campaign-design.md "Briefing and voiced
  dialogue", docs/voice-delivery-markup.md); status lines only as text. Exemptions need a reason: NO_BRIEFING_OK: / NO_VOICE_OK:
- Voice per character: engine voice, pitch/rate, filter, delivery profile.

## Map
- One line per area: what is there and why the player goes there (base, mine, camp, scene, quest, easter egg).
- Map edge: which edge sectors (forest, rocks, sea) and where the band retreats.
- Pathing blockers: none (campaign maps never use them).
- Points of interest: something to find in most areas (caches, side objectives, guarded expansions, lore scenes), also on
  plateaus; at most 40 % of the walkable 32x32 areas empty (check 64): EMPTY_AREA_OK: <area> :: <reason>
- Doodads: each area has its own mix (no single doodad over half of an area; check 63), placed by place design
  (landmark, habitat, route dressing, ruin/battlefield storytelling), never scattered for a density quota.
  Intentional dense dressing is declared: DOODAD_CLUSTER_WHY: <x,y> :: <forest|ruin|wreck site|habitat|landmark|route dressing> :: <reason>
  Wrecks and bones only with a story reason: WRECKAGE_WHY: <what battle or crash left them, and where the player sees that in the story>
- Enemy bases are built for this map, never copied from an example or an earlier output (check 67):
  BASE_COPY_OK: <map> :: <reason>

## Flow
PHASES: base, explore, combat, defense, boss
1. ...

## Intended Playstyle
## Characters
Character bible per recurring character (check 32); a character without these is a name, not a person.
CHAPTER_STAKE: <character> :: <what they personally stand to lose or gain beyond the military objective> :: <beat where that stake changes: decision, loss or disagreement>
### <Name>
- Gender: <female|male|none>
- Unit: <portrait unit and why it fits: no SCV/worker for a named officer, a woman through a female-voiced unit (check 65)>
- Trait:
- Goal: <what they want>
- Weakness: <fear or flaw>
- Voice:
- Fingerprint: <vocabulary, sentence shape, what they never say>
- Relationship: <to at least one other character, and its friction>
- Change: <how they change across chapters; earlier events visibly affect later dialogue>
- Tone:
- Moments:
- First appearance (mission; later missions do not reintroduce this character):
(Vary who speaks: not the same two voices in every scene of a larger cast; SPEAKER_CAST_OK: <reason> only for
a deliberately two-voice chapter. The self-review records the blind-speaker test.)

## New content
### <id> <Name> (unit/hero/building, role)

## Mechanics Reasoning
## Model & Voice
## Difficulty
## Campaign rules
## Mission design deviations
Optional exceptions, only with a concrete reason and only in this map's own design note; add the line when it applies.
Rescue reliability: `RESCUE_RELIABILITY_OK: <P<n> or location> :: <concrete reason>` (also explain it to the player).
Signals: `SIGNAL_OK: <location> :: <concrete reason>`.
Hero colour: `HERO_COLOR_SHARED: <hero or P<n>> :: <concrete reason>`.
Exact numbers in speech, only for a character whose trait is counting: `DIALOGUE_EXACT_OK: <reason>`.
Transferred buildings not named as rewards: `GIVE_CAPTURE_OK: <location> :: <concrete reason>`.
Deliberately overwhelming defence starting army: `DEFENCE_START_ARMY_OK: <concrete reason>`.
- none (or: rule, deviation, reason)

## Delivery gate
`python3 tools/deliver.py <map>` refuses this note if a required line or section is missing (TARGET_DURATION,
OBJECTIVE_PATHS, TECH_LEVEL, ## Characters, MISSION_TYPE, START_SETUP, SYSTEM_VALUE, RESCUE_BUDGET, CHOICE_INTEGRITY, MAIN_BASE_RESERVE), if it is not English, or if any check FAILs.
It also runs `tools/bw/quality_metrics.py` and refuses a mission 4 or more rows below the band in docs/quality-bar.md:
NO_BASE_DEFEAT: <reason>     (only for a base mission without a base-loss defeat; the defeat is armed once the first
                              building stands, never at t=0; check 66)
ENEMY_NEAR_START_OK: <reason>     (only when an opening fight in the start base is scripted and winnable)
RESCUE_FIGHT_OK: <unit or place> :: <reason>     (only when captives are meant to fight their guards and can win)
QUEST_IDLE_OK: <location or trigger> :: <reason>     (only when an objective is meant to complete without moving)
WAVE_VARIETY_OK: <reason>     (only when identical waves are the story)
SCRIPTED_PLAYER_ORDER_OK: <reason>     (only when timed triggers must move the player's units, e.g. inside a cutscene)
SPAWN_SOURCE_OK: <reason>     (only when waves may appear beside the player with no visible source, e.g. a warp-in)
SCRIPT_PLAYER: P<n> :: no AI :: <what this dedicated no-AI computer player owns (scripted waves, road guards)>
TAKEOVER_BARE_OK: <location> :: <reason a handed-over base has no minerals within 12 tiles>   (check 71)
TRANSPORT_SPAWN_OK: <location> :: <reason a transport wave spawn does not bind via Move Location + Play WAV>   (check 69)
SCRIPT_PLAYER_OK: P<n> :: <reason a Town AI player also owns scripted orders or far standing guards>   (check 70)
BUNKER_OK: <x,y|all> :: <reason infantry beside a bunker do not run EnBk>   (check 72)
ISOLATED_UNIT_OK: <x,y|group> :: <purpose for computer ground units on terrain unreachable on foot>   (check 73)
REWARD_SMALL_OK: <reason an optional/secret reward is intentionally modest>   (Self-review Q14 / check 68)
COLOCATED_OK: <x,y> :: <reason two units or structures intentionally share coordinates>   (check 77)
- `MAIN_BASE_RESOURCES: <reason>` (when the player's main base intentionally has 2+ vespene geysers; WARN, never FAIL)
ENEMY_ANSWER_OK: <anti-air|detection> :: <reason the player intentionally lacks that answer>   (check 78)
GATE_SIGNAL_OK: <trigger or unit> :: <reason an invulnerable unit needs no separate explanation>   (check 79)
DEAD_PAUSE_OK: <trigger> :: <reason a >20 s wait after objective completion is intentional>   (check 79)
Every *_OK line needs a concrete reason of its own (4+ words); placeholders FAIL (check 59). Delete unused lines.
QUALITY_BAND_OK: <reason>     (only when the map is deliberately below the band, e.g. a short no-base hero mission on a small map)

## Decisions before building
SKETCH_CHOICE: <direct|sketch|delegated-direct|delegated-sketch|existing> :: <user decision, or layout risk for a delegated decision; for a sketch also how the user approved it>
> Only for an ambiguous request, record each clarification:
> CLARIFIED_SCOPE: <ambiguous request> :: <chosen referent and scope> :: <user answer or your choice>
> Only when a sketch was chosen, add the following lines. Use the actual legend entries of the drawn sketch.
> SKETCH_LEGEND: walls = <symbol>; elevation = <symbols>; impassable water = <symbol>; shallow walkable water = <symbol>; gorges = <symbol>; ramps = <symbol>
> SKETCH_LAYOUT: main route = <places>; choices and shortcuts = <alternatives or none>; chambers = <places>; objectives and gates = <positions>
> SKETCH_EXTRAS: <mission-design extras, or none>
> SKETCH_ROUTE: <route name> :: <terrain> > <terrain> > <terrain>
