# EXAMPLE: Relay Watch - Design Note

EXAMPLE mission (StarCraft: Brood War, .scx, Badlands 128x96), built by `tools/bw/examples/ex_relay_watch.py`.
**Structure only:** copy how this note is organised (sections, design lines), never the mission design (objective, map
layout, start setup, enemy, story, rewards). Every mission invents its own; see docs/bw-example-missions.md.
Complexity: medium. Placeholder story.

## Campaign outline
Example campaign "Signal Corps" (placeholder, 4 chapters): 1) the corps lands on a dead colony world, 2) this mission:
the corps must send a distress call through three old relay stations held by Protoss pickets, 3) the answer is not the
one they hoped for, 4) the corps leaves with whatever answered.
TONE: tense :: comic characters allowed yes (a chatty technician) :: a brisk major, a nervous technician and a cold templar

## Story
The Signal Corps needs a twenty-minute uplink, and the uplink needs all three relay stations at the moment it completes.
A Protoss host holds the relays with pickets and expands from its base in the east.

## Objectives
- Required: Capture all three relay stations.
- Required: Hold out at all three relays until the uplink completes (a visible 20-minute countdown from the start).
- Defeat: the Command Center falls, or a relay is not the player's (its turret gone) when the countdown ends.
- Optional (pointed out about 3 minutes in): find the stranded Goliath crew in the Western Canyon.

## Side objectives
SIDE_OBJECTIVE: Find the stranded Goliath crew :: rescue :: units
RESCUE_WHY: Find the stranded Goliath crew :: the stranded Goliath crew :: they hold the relay codes :: their codes restore the uplink

## Rewards
REWARD_WHY: Capture all three relay stations :: each relay's Missile Turret joins the player :: the turret standing at the centre of each relay, visible from the start
- The Goliath crew joins when reached (engine rescue): the reward is the crew itself.

## Mission type
MISSION_TYPE: hold :: time-limit :: 3
START_POSITION: middle-left :: the relays lie across the map, and the western approach reaches all three stations
MISSION_HOOK: capture and hold three relay stations against the clock :: distinct objective shape and layout from the other examples
DEFEAT_CONDITION: timer :: it matches the pressure and story of this example

## Target duration
TARGET_DURATION: 21 :: Easy 21 / Hard 21 (the countdown is fixed; difficulty changes wave size) :: Capture all three relay stations=10; Hold out at all three relays until the uplink completes=20; Command Center must stand=20; find stranded Goliath crew western canyon=3
POWER_BUDGET: Command Center, one Barracks, one Supply Depot, six SCVs and six marines :: a Templar Hall main with an expansion AI, a forward gateway, a cave field army and eleven waves on three relays :: the player must split between three relays while the base is still thin
FIRST_CONTACT: 1:30 :: the Protoss patrols on the north road meet the first marines sent to the North Relay at 58,14 :: objective 10:00 (all three relays captured at the earliest)
VARIETY: a capture-then-hold mission on three relays :: unlike Last Light the player first takes the stations and then holds them on separate fronts
SYSTEM_VALUE: Three relay station turrets :: capture and hold relays vs abandon a front :: each captured relay hands over its Missile Turret and advances the uplink :: losing any relay blocks uplink completion
RESCUE_BUDGET: 4 :: stranded Goliath crew in western canyon (about 400 minerals, 200 gas equivalent) :: mobile anti-air boost for defending three split fronts without trivializing them
CHOICE_INTEGRITY: Hold all three relays at uplink end :: bypassable? no, completion checks all three relays simultaneously :: intended; briefing and HUD state all three must be held
MAIN_BASE_RESERVE: 30000 :: 8 mineral patches (20000 minerals) and 1 vespene geyser (10000 gas) :: sustains three-front defence across the 20-minute countdown

## Start setup
START_SETUP: build-up :: a thin landing: Command Center, one Barracks, one Supply Depot, six SCVs and six marines; everything else is built while the clock runs

## Objective paths
OBJECTIVE_PATHS: Capture all three relay stations :: base (14,47) along the north road to the North Relay (58,14), about 60 tiles; across the centre to the mesa relay (64,48), about 55 tiles up one of two ramps; along the south road to the South Relay (56,82), about 60 tiles :: each relay: a photon cannon on a pylon, two zealots and a dragoon; Protoss waves to every relay from t=170 s :: three pickets to break in three directions while the clock runs and waves arrive
OBJECTIVE_PATHS: Hold out at all three relays until the uplink completes :: Protoss waves from the North Gate (93,22) in front of a forward gateway, the East Gate (92,46) and the South Gate (92,74), each to its own relay, about 35-40 tiles :: eleven waves at t=170, 270, 370 s and then every 100 s by turns, each with its own mix (zealots, dragoons, high templar, archons, a reaver), rising in size, while the Protoss main stands :: three relays far apart, attacked by turns from three directions; the player cannot sit in one choke
OBJECTIVE_PATHS: The Command Center must stand :: the expansion AI's own attacks along the centre :: town AI attacks on top of the scripted waves :: the base is thin at the start
OBJECTIVE_PATHS: Find the stranded Goliath crew in the Western Canyon :: base to the canyon (22,86), about 45 tiles past the south road :: two Protoss patrols (two zealots and a dragoon at 22,60, two dragoons at the canyon mouth 21,75) that charge the path when the player passes (open canyon floor: waiting there they could be walked around), the South Relay picket and the south waves nearby :: a detour while the south relay is contested

## Wave sources
WAVE_SOURCE: North Gate :: building :: a forward gateway and pylon north of the centre; the north waves warp in there and stop when the gateway or the Templar Hall falls
WAVE_SOURCE: East Gate :: building :: the Templar Hall's gateways and cannons; the centre waves walk out of the main and stop when its Nexus falls
WAVE_SOURCE: South Gate :: cave :: a cave mouth in the south-eastern cliffs; the templar's field army marches out of it
SCRIPT_PLAYER: P3 :: no AI :: scripted North/East/South waves, relay pickets, and Canyon Patrol (P2 runs PMEx only)

## AI
- P2 runs the expansion town AI (PMEx) on its Nexus from the first second; two free expansion sites (north-east, south-east) give it room to expand.

## Scene views
SCENE_VIEW: opening orders :: Home Base :: own units present
SCENE_VIEW: relay captured :: North Relay :: own units present
SCENE_VIEW: relay captured :: Centre Relay :: own units present
SCENE_VIEW: relay captured :: South Relay :: own units present
SCENE_VIEW: distress beacon :: Western Canyon :: revealer
SCENE_VIEW: crew joins :: Western Canyon :: own units present

## Map
- West: the landing (mineral column backed by water).
- Centre: the mesa relay (two ramps); north and south relays behind creeks, each with two approaches.
- East: the Protoss main; free expansion sites in the north-east and south-east corners.

## Flow
PHASES: base, expand, combat, hold
1. Briefing; the 20-minute countdown starts with the mission.
2. Build up; first wave at t=170 s.
3. Capture the relays (any order); the stranded crew is pointed out at t=180 s.
4. Hold all three until zero: victory; any relay without the player's turret at zero: defeat.

## Briefing and voice
- Speaking portraits for the major, the technician and the templar; every line voiced; in-mission lines are Transmissions with WAVs.
- Voices: edge-tts; radio filter for the Terrans, echo for the templar; VO markup v1 on every line.

## Characters
CHAPTER_STAKE: Major Ines Calder :: she loses the stranded crew if she keeps the schedule :: she waits past the deadline for Varga
### Major Ines Calder
- Trait: brisk, practical
- Goal: get the call out
- Weakness: overcommits
- Voice: clipped, mid
- Fingerprint: clipped orders and deadlines, never explains twice
- Relationship: relies on Varga, distrusts Ashai
- Change: waits for the crew instead of the schedule
- Tone: firm
- Moments: "clear the pickets", "now we hold them"
- Gender: female
- Unit: Dropship pilot portrait: the signal corps major coordinates the relays from her dropship

### Technician Obi Varga
- Trait: chatty, nervous
- Goal: keep his uplink alive
- Weakness: panics about equipment
- Voice: fast, light
- Fingerprint: machine metaphors and asides, never calls a fault minor
- Relationship: teases Calder, respects Ashai
- Change: risks the relay to save the crew
- Tone: anxious, then elated
- Moments: starts the clock, cheers every relay, "everyone heard us"
- Gender: male
- Unit: SCV: the uplink engineer repairs the relays from his own SCV

### Templar Ashai
- Trait: cold, formal
- Goal: silence the Terrans
- Weakness: contempt
- Voice: deep, slow
- Fingerprint: measured vows, never raises his voice
- Relationship: watches Calder, owes Varga a debt
- Change: breaks his silence to warn them
- Tone: contemptuous
- Moments: "you will not speak across this world", taunts at ten minutes
- Gender: male
- Unit: Zealot: the Protoss commander talks through the Zealot portrait

## Difficulty
Three pickets, eleven rising waves from three directions (north and centre fed by the Templar Hall, the south column independent of it), an expanding town AI. Start resources 500/200.

## Shortcuts
The player has Barracks and Factory tech (no Starport this chapter), so the only vector is lift-off: a Barracks,
Factory or the Command Center flies to a relay or the canyon, lands and trains there.
OBJECTIVE_SHORTCUTS: North Relay :: lift-off :: the relay's dragoon and photon cannon cover the air approach (one anti-air encounter, as many as the road), and the capture trigger also needs every picket at the relay dead and three own troops there, so the fight at the relay stays
OBJECTIVE_SHORTCUTS: Centre Relay :: lift-off :: the capture trigger needs the four guards on the mesa dead and three own troops there; a landed Barracks cannot take the relay on its own
OBJECTIVE_SHORTCUTS: South Relay :: lift-off :: the capture trigger needs the four guards at the relay dead and three own troops there; a landed Barracks cannot take the relay on its own
OBJECTIVE_SHORTCUTS: Find the stranded Goliath crew in the Western Canyon :: lift-off (a Factory lands and trains a Goliath) :: the trigger counts Goliaths; two dragoon patrols cover the air line as well as the road (two anti-air encounters)

## Pressure sources
North and centre waves run only while the Templar Hall stands (it visibly feeds them), and so does the town AI. The
south column is the templar's field army marching out of a cave mouth in the south-eastern cliffs: it keeps coming when the hall
falls, so breaking the hall early never ends the pressure on the relays.

## Tech level
TECH_LEVEL: mid :: stand-alone (middle chapter of a Terran campaign) :: Barracks and Factory tier with the Armory (Marine, Firebat, Medic, Vulture, Siege Tank, Goliath); no Starport, no Science Facility tier yet
QUALITY_BAND_OK: repository example mission (structure only, built small on purpose to show the pipeline); a real mission reaches the band in docs/quality-bar.md and never copies this line

## Campaign rules
Tech: Barracks and Factory tier (TECH_LEVEL mid). No attack announcements.

## Mission design deviations
- None.
