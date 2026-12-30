# EXAMPLE: Last Light - Design Note

EXAMPLE mission (StarCraft: Brood War, .scx, Desert 128x96), built by `tools/bw/examples/ex_last_light.py`.
**Structure only:** copy how this note is organised (sections, design lines), never the mission design (objective, map
layout, start setup, enemy, story, rewards). Every mission invents its own; see docs/bw-example-missions.md.
Complexity: simple. Placeholder story.

## Campaign outline
Example campaign "Cold Harbour" (placeholder, 3 chapters): 1) the brood wakes under the dune fields, 2) this mission: hold
Kessel Station until the evacuation fleet docks, 3) the evacuees reach the orbital yard and learn what woke the brood.
TONE: grim :: comic characters allowed no :: a last stand far from help; humour stays in single dry lines

## Story
Kessel Station has mined the dune shelf for months. A Zerg brood came out of the north valley and now tunnels under the
sand. The evacuation fleet is fifteen minutes out and can only dock at the station's Command Center.

## Objectives
- Required: Survive until the evacuation fleet arrives (15 minutes, visible countdown).
- Defeat: no Command Center stands in the station (destroyed or lifted away).
- No optional objective.

## Side objectives
none (this mission has no optional objective)

## Mission type
MISSION_TYPE: hold :: hold-timer :: 0
START_POSITION: centre :: the station sits in the middle of the map and the evacuation must be held from there
MISSION_HOOK: hold the station until the evacuation fleet arrives :: distinct objective shape and layout from the other examples
DEFEAT_CONDITION: specific-structure :: it matches the pressure and story of this example

## Target duration
TARGET_DURATION: 16 :: Easy 16 / Hard 16 (the timer is fixed; difficulty changes wave size) :: Survive until the evacuation fleet arrives=15; Command Center must stand=15
POWER_BUDGET: an established station with Command Center, two Barracks, Academy, Factory and Engineering Bay :: two hive clusters and the southern dunes send waves on three approaches for fifteen minutes :: the station holds only if all three bunker lines are kept
FIRST_CONTACT: 1:00 :: the first North Gate wave comes down the valley road to the bunkers at 61,46 :: objective 15:00 (the evacuation fleet arrives on the fixed timer)
VARIETY: a Terran hold against three approaches with a fixed timer :: the only example that starts with a finished base and has no route to walk
SYSTEM_VALUE: Established station production buildings :: invest in Barracks/Factory defence vs greedily expand :: converts mineral caches into turrets, tanks and repairs :: frontline bunkers fold under late three-front waves
RESCUE_BUDGET: 0 :: none :: hold-out defence mission with no rescuable units, only optional resource caches
CHOICE_INTEGRITY: Fixed 15-minute evacuation hold :: bypassable? no, victory waits for the evacuation fleet timer :: intended; dialogue states the fleet cannot arrive early
MAIN_BASE_RESERVE: 28000 :: 8 mineral patches (18000 minerals) and 2 vespene geysers (10000 gas) :: supports continuous bunker repairs and unit replacement through minute 15

## Start setup
START_SETUP: established :: a mining station held for months: Command Center, two Barracks, Academy, Factory and Engineering Bay already stand
START_DEFENSE_WHY: three bunkers and one missile turret :: the station has been fortified against the brood for weeks; one bunker per approach

## Objective paths
OBJECTIVE_PATHS: Survive until the evacuation fleet arrives :: waves from North Gate (56,27) at the mouth of the north hive, down the valley road, about 40 tiles / 17 s; from East Pass (96,48), about 40 tiles; from the South Dunes (34,93) at the southern map edge, about 45 tiles :: north waves every 180 s from t=100 s (5 waves), east every 210 s from t=190 s (4 waves), south every 200-230 s from t=330 s (3 waves); together a wave every 60-90 s from three directions, first pressure at about t=2 min; north and east stop when their hive cluster falls :: three approaches, one bunker each: the player cannot sit in one choke, and has to decide whether to strike a hive cluster to end one direction

OBJECTIVE_PATHS: The Command Center must stand :: the three wave paths above end at the station front (bunkers at 61,46 / 78,58 / 62,76) :: every wave that breaks a bunker line walks straight into the mineral line and the Command Center :: losing one approach is not the end, losing the Command Center is

## Scene views
SCENE_VIEW: opening orders :: Station :: own units present
SCENE_VIEW: halfway count :: Station :: own units present
SCENE_VIEW: the fleet docks :: Station :: own units present

## Map
- Centre: Kessel Station (a dune shelf with mud pads), mineral column backed by a tar pit to the west.
- North: the brood's main hive cluster at the head of the valley road.
- East: a second hive cluster behind a tar pit; the East Pass leads to the station.
- South: the deep dunes beyond the southern map edge (South Dunes), where the brood comes in.
- West: a mesa with two ramps (watch post, no base).
- Tar pits funnel the three approaches; dunes and rocky flats as ground variety.
- What the miners left behind, each with a small brood guard and a line from Kell or Oduya: the old drill on the western mesa, ore sacks in the south-east flats, vespene tanks below the north hive, fuel cells in the south-west relay mast and an abandoned prospector camp in the far south-east. Leaving the station for them is a risk the player chooses.

## Wave sources
WAVE_SOURCE: North Gate :: building :: the mouth of the north hive beside its sunken colonies; the waves stop when its hatchery falls
WAVE_SOURCE: East Pass :: building :: the east hive cluster behind the tar pit; the waves stop when its hatchery falls
WAVE_SOURCE: South Dunes :: edge :: the deep dunes beyond the southern map edge; the brood comes in from off the map and stops when the east cluster falls
SCRIPT_PLAYER: P3 :: no AI :: scripted North/East/South waves and find-site guards (P2 runs ZMEx/ZARx only)

## Rewards
REWARD_WHY: Old Drill :: +150 minerals :: a full ore bin at the station's old drill on the western mesa, guarded by two hydralisks
REWARD_WHY: Ore Cache :: +100 minerals :: ore sacks from the east shaft in the south-east flats, guarded by zerglings
REWARD_WHY: Gas Tanks :: +100 gas :: vespene tanks below the north hive, guarded by hydralisks and zerglings
REWARD_WHY: Relay Mast :: +75 gas :: fuel cells in the old relay mast in the south-west, guarded by zerglings
REWARD_WHY: Prospector Camp :: +100 minerals :: the ore of an abandoned prospector camp in the far south-east, guarded by zerglings

## Flow
PHASES: defend, combat
1. Briefing (Kell, Oduya): the fleet is fifteen minutes out.
2. Countdown starts; waves from the north from about t=100 s, the east from t=190 s, the south from t=330 s.
3. Halfway line at t=450 s.
4. Countdown 0: the fleet docks, victory. The Command Center falls: defeat.

## Briefing and voice
- Briefing: speaking portraits for Kell and Oduya, every line voiced; in-mission lines are Transmissions with WAVs.
- Voices: edge-tts with radio filters; VO markup v1 on every line.

## Characters
CHAPTER_STAKE: Overseer Bram Kell :: he loses the station crew if the relays stay dark :: he hands the last decision to Oduya
### Overseer Bram Kell
- Trait: stubborn, thrifty
- Goal: get every miner off the shelf
- Weakness: cannot leave anything behind
- Voice: gruff, slow baritone
- Fingerprint: counts costs aloud, never jokes about losses
- Relationship: commands Oduya and hides his doubt from her
- Change: hands her the last relay decision
- Tone: grim
- Moments: "nobody gets left in this sand", counts the minutes
- Gender: male
- Unit: SCV: the overseer is a working miner who still drives his own SCV on the station floor

### Lieutenant Mara Oduya
- Trait: confident, quick
- Goal: keep her garrison alive
- Weakness: hides fear behind speed
- Voice: clipped, fast
- Fingerprint: asks what things mean, never uses ranks when angry
- Relationship: challenges Kell, trusts the relay crews
- Change: gives the order Kell could not
- Tone: dry
- Moments: names the three approaches, calls the fleet in
- Gender: female
- Unit: Medic: the garrison lieutenant came up through the field medics and talks through the Medic portrait

## Difficulty
Twelve scripted waves in fifteen minutes (zerglings and hydralisks, ultralisks from the fourth north/east wave). The town AI
of both hive clusters attacks on its own as well. Start resources 600/200.

## Shortcuts
SHORTCUT_OK: Gas Tanks :: bonus :: a bonus find, not an objective; collecting it by air or drop is fine
SHORTCUT_OK: Old Drill :: bonus :: a bonus find, not an objective; collecting it by air or drop is fine
SHORTCUT_OK: Ore Cache :: bonus :: a bonus find, not an objective; collecting it by air or drop is fine
SHORTCUT_OK: Prospector Camp :: bonus :: a bonus find, not an objective; collecting it by air or drop is fine
SHORTCUT_OK: Relay Mast :: bonus :: a bonus find, not an objective; collecting it by air or drop is fine
A survive objective: there is no place to reach. The defeat counts the Command Center inside the station (a Bring at
'Station'), so lifting it off and floating away counts as losing it; the waves are ground-only, which is fine for that
reason (check objective_shortcuts, lift off).

## Tech level
TECH_LEVEL: mid :: stand-alone (middle chapter of a Terran campaign) :: Barracks, Factory and Starport tier (Siege Tanks, Goliaths, Wraiths, Dropships); no Science Facility tier, so no Vessels, Battlecruisers or nukes for the hold
QUALITY_BAND_OK: repository example mission (structure only, built small on purpose to show the pipeline); a real mission reaches the band in docs/quality-bar.md and never copies this line

## Campaign rules
Tech: Factory and Starport tier (TECH_LEVEL mid). No attack announcements.

## Mission design deviations
- Established start and four towers (see START_SETUP and START_DEFENSE_WHY): the station is a fortress under siege.
