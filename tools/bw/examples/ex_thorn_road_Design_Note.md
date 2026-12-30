# EXAMPLE: Thorn Road - Design Note

EXAMPLE mission (StarCraft: Brood War, .scx, Jungle 128x96), built by `tools/bw/examples/ex_thorn_road.py`.
**Structure only:** copy how this note is organised (sections, design lines), never the mission design (objective, map
layout, start setup, enemy, story, rewards). Every mission invents its own; see docs/bw-example-missions.md.
Complexity: medium. Placeholder story.

## Campaign outline
Example campaign "The Codex" (placeholder, 4 chapters): 1) a templar outpost finds an old codex in the jungle,
2) this mission: the codex must leave through the warp conduit before the Dominion takes it, 3) the Dominion learns
what the codex holds and follows, 4) the templar decide whether to open it.
TONE: adventurous :: comic characters allowed yes (a fussy archivist) :: a calm exarch, a fussy old scholar and a smug captain

## Story
An archivist and two templar bearers carry an old Protoss codex to the warp conduit in the north-east. The only road runs past
a Dominion base and a listening post that reports every step. The exarch's small base must escort them.

## Objectives
- Required: Escort Archivist Telar to the Warp Conduit.
- Defeat: Archivist Telar dies.
- Optional (pointed out about 2.5 minutes in): destroy the Terran listening post north of the road.

## Side objectives
SIDE_OBJECTIVE: Destroy the Terran listening post :: destroy :: info

## Rewards
- The listening post is what calls the ridge ambush: while it stands, the ambush at the ridge foot comes; destroyed, the
  ridge stays quiet and the Dominion captain says so on the radio. No units or resources are handed out.

## Mission type
MISSION_TYPE: escort :: none :: 1
START_POSITION: bottom-left :: the escort forms at the southern road entrance and travels toward the warp conduit
MISSION_HOOK: escort the archivist along the ambushed road :: distinct objective shape and layout from the other examples
DEFEAT_CONDITION: escortee :: it matches the pressure and story of this example

## Target duration
TARGET_DURATION: 18 :: Easy 15 / Hard 23 :: Escort Archivist Telar to the Warp Conduit=8; Archivist Telar must not fall=18; listening post north of the road=4
POWER_BUDGET: Nexus, Gateway, Forge, Cybernetics Core, six Probes, four Zealots and two Dragoons :: three Dominion bunkers with ambush squads along the road, the ford guards and a listening post that calls the ridge ambush :: the escort crosses five legs with an ambush on three of them
FIRST_CONTACT: 2:30 :: the Ford Ambush squad runs out from behind its bunker when the caravan reaches the ford at 52,63 :: objective 8:00 (archivist at the Warp Conduit at the earliest)
VARIETY: a Protoss escort along a five-leg road :: the only example where the objective walks on its own and the player must clear ahead of it
SYSTEM_VALUE: Five-leg escort road vs listening post side goal :: clear ambushes ahead vs spend tempo knocking out the post :: removes flanking threat and yields optional intel :: escort still clears the road if ignored but takes more pressure
RESCUE_BUDGET: 0 :: none :: escort mission where Archivist Telar starts under allied control rather than waiting to be freed
CHOICE_INTEGRITY: Five-leg escort to Warp Conduit :: bypassable? no, Telar must walk every ambush leg :: intended; dialogue explains the codex convoy must use the road
MAIN_BASE_RESERVE: 26000 :: 8 mineral patches (16000 minerals) and 1 vespene geyser (10000 gas) :: funds steady Zealot and Dragoon reinforcements to screen Telar

## Start setup
START_SETUP: small-base :: the exarch's outpost: Nexus, Gateway, Forge, Cybernetics Core, two Pylons, six Probes, four Zealots and two Dragoons; two minutes to ready the escort before the caravan leaves

## Objective paths
OBJECTIVE_PATHS: Escort Archivist Telar to the Warp Conduit :: Caravan Camp (30,70) - Ford (52,63) - Temple Stair (70,50) - Ridge Foot (86,38) - Ridge Pass (100,26) - Warp Conduit (117,13), about 120 tiles in five legs, several minutes at the archivist's walking speed :: road guards at the ford (44,66) and 38,58, below the temple (66,56), north of the plateau (70,36), at the ridge (90,34) and at the pass (108,20); the siege-tank lookout on the temple plateau (78,45); triggered ambushes out of three roadside Dominion bunkers at the ford (58,72), at the temple stair (78,60) and, while the listening post stands, at the ridge foot (96,14); a destroyed bunker means no ambush there; the Dominion base's town AI attacks on its own :: the caravan walks on by itself once a leg starts; the player must clear ahead and stay with it when each ambush hits
OBJECTIVE_PATHS: Archivist Telar must not fall :: the escort route above :: every ambush and guard on the route targets the caravan :: losing the archivist ends the mission
OBJECTIVE_PATHS: Destroy the Terran listening post north of the road :: home base (12,78) to the post (62,30), about 75 tiles across the river ford :: the ford guards (44,66), a picket at 38,58 that charges the path when the player passes (open ground: waiting there it could be walked around), a patrol holding the north-bank narrows (61,44), the post's bunker, two missile turrets and three marines :: a detour away from the caravan while it is on the move, but it cancels the ridge ambush

## Escort route
ESCORT_ROUTE: Archivist Telar and his bearers :: about 120 tiles in five legs, roughly four to five minutes of walking :: guards at 44,66 / 66,56 / 90,34 / 108,20 (plus pickets at 38,58 and 70,36 and a patrol at 61,44), the plateau lookout at 78,45, ambushes from 58,72 / 78,60 / 96,14 :: clear the road ahead of each leg and protect the caravan when the ambushes hit; optionally destroy the listening post first to cancel the ridge ambush

## Shortcuts of the find sites
SHORTCUT_OK: Old Reliquary :: bonus :: a bonus find, not an objective; collecting it by air or drop is fine
SHORTCUT_OK: Watch Stone :: bonus :: a bonus find, not an objective; collecting it by air or drop is fine

## Rewards of the find sites
REWARD_WHY: Old Reliquary :: +150 minerals :: the reliquary's crystals, guarded by a Dominion camp (two marines, a firebat)
REWARD_WHY: Watch Stone :: +100 gas :: the charge left in the old watch stone's crystal, guarded by two vultures

## Wave sources
WAVE_SOURCE: Ford Ambush :: building :: a Dominion bunker beside the ford; the squad runs out from behind it when the caravan reaches the ford
WAVE_SOURCE: Temple Ambush :: building :: a Dominion bunker below the temple stair; the squad runs out from behind it
WAVE_SOURCE: Ridge Ambush :: building :: a Dominion bunker at the ridge; called by the listening post, so no ambush once the post is gone
SCRIPT_PLAYER: P5 :: no AI :: scripted road ambushes, Listening Post patrol, and road/ridge guards (P2 runs TMEx only)

## Base loss
NO_BASE_DEFEAT: the mission is lost when Archivist Telar falls; the outpost only trains the escort, and losing it already leaves the caravan unprotected

## Allies and heroes
ALLIANCE_STARTS: P3 :: start
ALLIANCE_STARTS: P4 :: start
HERO_SLOT: Archivist Telar :: P4 :: faction P3

## AI
- P2 runs its town AI (TMEx) on its Command Center from the first second.
- P3 (the bearers) and P4 (the archivist) have no AI: they walk only when a trigger orders the next leg.

## Scene views
SCENE_VIEW: opening orders :: Home Base :: own units present
SCENE_VIEW: the caravan leaves :: Caravan Camp :: alliance-vision
SCENE_VIEW: the ford ambush :: Ford Ambush :: alliance-vision
SCENE_VIEW: the listening post :: Listening Post :: revealer
SCENE_VIEW: the post goes silent :: Listening Post :: own units present
SCENE_VIEW: the conduit :: Warp Conduit :: alliance-vision

## Map
- South-west: the exarch's base (mineral column backed by water); the caravan camp east of it.
- Centre: a river with a single ford; the temple plateau with one stair and a Terran lookout on top.
- North: the listening post on open jungle ground.
- South-east: the Dominion base. North-east: the ridge, the pass and the warp conduit.
- Off the road: the Old Reliquary in the south-east jungle (two marines and a firebat camp on it; 150 minerals of crystals and a line from the archivist) and an old Watch Stone in the west (two vultures; 100 gas). Both are worth a detour before the caravan leaves or while it waits at a waypoint.

## Flow
PHASES: base, escort, combat
1. Briefing (exarch, archivist, the Dominion captain on the radio).
2. Two minutes to ready the escort; the caravan leaves at t=120 s.
3. About 2.5 minutes in: the listening post is pointed out (optional).
4. Five legs: ford ambush, temple ambush, ridge ambush (unless the post is gone), the pass guards.
5. The archivist reaches the conduit: victory.

## Briefing and voice
- Briefing: speaking portraits for the exarch, the archivist and the captain, every line voiced; in-mission lines are Transmissions with WAVs.
- Voices: edge-tts; the captain through a radio filter; VO markup v1 on every line.

## Characters
CHAPTER_STAKE: Archivist Telar :: he loses the archive if the road falls :: he burns a record to mislead the hunters
### Archivist Telar
- Trait: precise, fussy
- Goal: deliver every record intact
- Weakness: slow, anxious under fire
- Voice: light, quick, a little prim
- Fingerprint: catalogue terms and dates, never speculates aloud
- Relationship: serves Vael, pities Hale
- Change: burns a record to save the road
- Tone: fussy but brave
- Moments: counts the two minutes, "older than their whole species", "every record, intact"
- Gender: male
- Unit: Aldaris hero renamed Archivist Telar; he talks through that portrait

### Exarch Vael
- Trait: calm, dry
- Goal: bring the caravan through
- Weakness: trusts the road too much
- Voice: low, steady
- Fingerprint: verdicts and absolutes, never negotiates
- Relationship: commands Telar, hunts Hale
- Change: spares the listening post crew once
- Tone: protective
- Moments: "ready the escort", points out the listening post
- Gender: male
- Unit: Zealot: the exarch commands the escort from the front and talks through the Zealot portrait

### Captain Ruiz Hale
- Trait: smug, impatient
- Goal: take the codex for the Dominion
- Weakness: relies on his listening post
- Voice: fast, over a radio
- Fingerprint: field slang and short warnings, never begs
- Relationship: fears Vael, trusts his post crew
- Change: surrenders the post to save them
- Tone: smug, then annoyed
- Moments: "let them come", "we are blind on the ridge"
- Gender: male
- Unit: Marine: the Dominion captain is a marine officer on the radio

## Difficulty
Four guard posts and a plateau lookout on the road, two or three triggered ambushes, the town AI's own attacks.
Start resources 300/150.

## Tech level
TECH_LEVEL: mid :: stand-alone (middle chapter of a Protoss campaign) :: Gateway, Citadel, Robotics and Stargate tier (Zealots with Leg Enhancements, Dragoons, Reavers, Shuttles, Scouts, Corsairs); no Templar Archives tier yet
QUALITY_BAND_OK: repository example mission (structure only, built small on purpose to show the pipeline); a real mission reaches the band in docs/quality-bar.md and never copies this line

## Campaign rules
Tech: Citadel, Robotics and Stargate tier (TECH_LEVEL mid). No attack announcements.

## Mission design deviations
- The temple plateau has one stair only (it is a lookout, not a route).
