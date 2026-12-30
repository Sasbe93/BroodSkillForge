# EXAMPLE: Cinder Run - Design Note

EXAMPLE mission (StarCraft: Brood War, .scx, Ashworld 128x96), built by `tools/bw/examples/ex_cinder_run.py`.
**Structure only:** copy how this note is organised (sections, design lines), never the mission design (objective, map
layout, start setup, enemy, story, rewards). Every mission invents its own; see docs/bw-example-missions.md.
Complexity: medium. Placeholder story.

## Campaign outline
Example campaign "Ash Brood" (placeholder, 4 chapters): 1) the brood lands on the ash world, 2) this mission: the Terrans
have caught Queen Ixa, the brood must free her and bring her home, 3) Ixa leads the brood against the compound's labs,
4) the brood learns what the Terrans were breeding.
TONE: dark :: comic characters allowed no :: a cold hive mind, a furious queen and a scientist who lies to himself

## Story
A Terran research compound caught Brood Queen Ixa and keeps her in a walled pocket below its shelf. The hive mind sends
the brood across the lava fields to free her. The compound's forward outpost was wrecked in an earlier raid.

## Objectives
- Required: Recover the captive Queen from the holding pens, then bring her back to the Home Nest.
- Defeat: Ixa dies, or the Home Nest (Hatchery, Lair or Hive) falls.
- Optional (pointed out by the hive mind about two minutes in, with the hint that a Queen can infest it): infest the
  wrecked outpost's Command Center.

## Side objectives
SIDE_OBJECTIVE: Infest the wrecked outpost's Command Center :: capture :: base

## Rewards
- The infested Command Center is the reward itself (no trigger hands anything out).
REWARD_WHY: Survey Camp :: +100 minerals :: the stores of a Terran survey camp in the west, guarded by two marines
REWARD_WHY: Gas Cache :: +100 gas :: sealed vespene canisters in the south-east, guarded by two firebats
REWARD_WHY: Ash Crag :: +150 minerals :: the ore cut by a Terran drill on the northern crag, guarded by two marines and a firebat

## Mission type
MISSION_TYPE: rescue :: none :: 1
START_POSITION: bottom-left :: the captive queen is held in the northern pens, so the rescue starts from the southern home nest
MISSION_HOOK: recover the captive queen and bring her home :: distinct objective shape and layout from the other examples
DEFEAT_CONDITION: hero-survival :: it matches the pressure and story of this example

## Target duration
TARGET_DURATION: 25 :: Easy 20 / Hard 30 :: Nest must not fall=25; captive Queen holding pens=6; Queen back to the Home Nest=6; infest wrecked outpost=3
POWER_BUDGET: Hatchery, Spawning Pool, Evolution Chamber, six Drones and six Zerglings :: a Terran compound with bunkers and barracks, a wrecked forward outpost, road guards and rising waves with vultures, goliaths and siege tanks :: the compound out-guns the young brood until the Queen is free
FIRST_CONTACT: 1:30 :: firebats and marines at the first bend of the lava road (38,68) meet the first zerglings sent east :: objective 6:00 (Queen freed from the pens at the earliest)
VARIETY: a rescue on the lava road with an escort back and an infest side goal :: differs from the hold and escort examples by a growing Zerg base and a pursuit after the rescue
SYSTEM_VALUE: Wrecked outpost Infestation side goal :: divert Drones/Queen time vs extract immediately :: adds a forward Terran-style foothold near the lava road :: retreat relies solely on the Home Nest
RESCUE_BUDGET: 1 :: captive Brood Queen Ixa (primary hero objective) :: single high-value rescue keeps focus on the extraction and pursuit
CHOICE_INTEGRITY: Infest outpost vs straight return :: bypassable? yes, infesting is optional :: intended; objectives mark it secondary so extraction can finish immediately
MAIN_BASE_RESERVE: 24000 :: 8 mineral patches (14000 minerals) and 1 vespene geyser (10000 gas) :: sustains zergling/hydralisk growth during both outbound push and return pursuit

## Start setup
START_SETUP: small-base :: the brood's young hive: Hatchery, Spawning Pool, Evolution Chamber, six Drones, six Zerglings; everything else is grown in the mission

## Objective paths
OBJECTIVE_PATHS: Recover the captive Queen from the holding pens :: Home Nest (14,76) along the cooled lava road to the pens (118,42), about 125 tiles / 45 s at zergling speed, minutes for a growing brood :: firebats and marines at the first bend (38,68), the wrecked outpost with a bunker (64,56), marines and a siege tank at the magma ford (84,38), marines and a goliath at the pen ramp (103,31); the compound's bunkers (92,25) overlook the last stretch :: four guarded spots on the way, each costs units; the brood must be grown at home first while Terran waves arrive
OBJECTIVE_PATHS: Bring the Queen back to the Home Nest :: pens (118,42) back down the road to the Home Nest (14,76), about 125 tiles :: the moment she is free, vultures and marines leave the Compound Gate for the Road Ambush (64,62) while the compound stands, and as soon as she leaves the pens marines and firebats run out of the wrecked outpost (the Road Ambush) for the Hive Front while the outpost is still Terran; the remaining road guards :: a slow Queen escorted through two pursuit groups and whatever guards survived the way out
OBJECTIVE_PATHS: The Home Nest must not fall :: Terran waves from the Compound Gate (90,30) down the road to the Home Nest, about 110 tiles / 40 s :: marine/firebat groups (vultures from the fourth, goliaths from the eighth, a siege tank from the tenth) every 130-150 s from t=200 to t=1640 s (the slowest planned finish) while the compound's Command Center stands :: the home base must hold while the strike force is away
OBJECTIVE_PATHS: Infest the wrecked outpost's Command Center :: Home Nest to the outpost (60,53), about 55 tiles, with the Queen after her rescue :: the outpost bunker with three marines (64,56) and the road guards at the first bend (38,68) :: a detour with the slow Queen while pursuers are on the road

## Wave sources
WAVE_SOURCE: Compound Gate :: building :: the compound's bunkers and barracks; the waves and the vulture pursuit march out of its gate and stop when its Command Center falls
WAVE_SOURCE: Road Ambush :: building :: the wrecked forward outpost; its crew runs out to cut the road once Ixa leaves the pens, and nobody comes once the outpost is infested
SCRIPT_PLAYER: P4 :: no AI :: scripted Compound Gate waves, Road Ambush pursuit, and far road/pen guards (P3 runs TMEx only)

## Rescue setup
The captives (Queen and three Drones, Rescuable P8) stand in the walled pocket on the pen shelf, more than 8 tiles from
any Terran unit; the pen ramp guard sits below the shelf. The player cannot morph Queens (unit availability), so only
the freed Queen satisfies the return objective.

## AI
AI_IDLE_OK: P3 :: 58,52 :: the forward outpost was wrecked in an earlier raid; its crew fled to the compound, nobody runs it

## Scene views
SCENE_VIEW: opening orders :: Home Nest :: own units present
SCENE_VIEW: the hive mind points at the outpost :: Outpost :: revealer
SCENE_VIEW: Ixa takes the outpost :: Outpost :: own units present
SCENE_VIEW: Ixa is free :: Holding Pens :: own units present
SCENE_VIEW: Ixa is home :: Home Nest :: own units present

## Map
- South-west: the Home Nest (mineral column backed by magma).
- Centre: shale and broken-rock fields split by magma rivers; the cooled lava road runs north-east.
- Centre: the wrecked Terran outpost on the road (damaged Command Center, one bunker).
- North-east: the Terran compound (corner mineral line backed by magma); east of it the pen shelf with two ramps.
- Off the road: a Terran survey camp in the west (100 minerals), sealed gas canisters in the south-east (100 gas) and a drill on the northern ash crag (150 minerals), each with a small guard; the hive mind comments on each.

## Flow
PHASES: base, explore, combat, return
1. Briefing (hive mind, Corvo on the radio).
2. Build up while Terran waves come down the road (first at t=200 s).
3. About two minutes in: the hive mind points at the wrecked outpost (optional).
4. Fight up the road; free Ixa at the pens: pursuit groups start.
5. Bring Ixa home: victory.

## Briefing and voice
- Briefing: speaking portraits for the hive mind and Corvo, every line voiced; in-mission lines are Transmissions with WAVs.
- Voices: edge-tts, the hive mind deep with echo, Corvo through a radio filter; VO markup v1 on every line.

## Characters
CHAPTER_STAKE: Brood Queen Ixa :: she loses her brood if the road stays closed :: she takes the outpost instead of chasing revenge
### Overmind Voice Sessh
- Trait: cold, patient
- Goal: keep the brood whole
- Weakness: sees units as numbers
- Voice: deep, slow, layered
- Fingerprint: speaks in brood metaphors and verdicts, never asks questions
- Relationship: commands Ixa and tolerates her fury as a tool
- Change: learns the brood can refuse an order
- Tone: cold
- Moments: "a small brood dies on that road", points at the broken outpost
- Gender: none
- Unit: Hatchery: the hive mind has no body; it speaks through the Home Nest hatchery

### Brood Queen Ixa
- Trait: proud, furious
- Goal: revenge on the compound
- Weakness: hates needing help
- Voice: hoarse, sharp
- Fingerprint: short snarled claims, names what she will eat, never pleads
- Relationship: serves Sessh but resents being spent
- Change: chooses the outpost over revenge once
- Tone: savage
- Moments: "out, finally", takes the outpost, "remember this road"
- Gender: female
- Unit: Queen: the captive queen herself

### Doctor Lenn Corvo
- Trait: nervous, self-justifying
- Goal: keep his specimen
- Weakness: panics
- Voice: fast, thin, over a radio
- Fingerprint: fast justifications and specimen terms, never admits fault plainly
- Relationship: begs Sessh and fears Ixa
- Change: trades his specimen for his life
- Tone: anxious
- Moments: doubles the guard, "the specimen is loose"
- Gender: male
- Unit: Civilian: the compound scientist talks through the Civilian portrait

## Difficulty
Eleven Terran waves while the compound stands (until the slowest planned finish), four guarded spots on the way out, two pursuit groups on the way back.
Start resources 400/100.

## Shortcuts
SHORTCUT_OK: Ash Crag :: bonus :: a bonus find, not an objective; collecting it by air or drop is fine
SHORTCUT_OK: Gas Cache :: bonus :: a bonus find, not an objective; collecting it by air or drop is fine
SHORTCUT_OK: Survey Camp :: bonus :: a bonus find, not an objective; collecting it by air or drop is fine
Zerg at the Lair tier: Overlords, Mutalisks and Scourge fly, but the objective counts only the Queen Ixa (no Queens
can be morphed), and the Queen flies by herself on the way home.
OBJECTIVE_SHORTCUTS: Recover the captive Queen from the holding pens :: flyer (Ixa flies home by herself) :: two anti-air posts cover her straight flight home (the bunker with its marines around 64,56-60 and the marine squad around 38,68), and pursuit groups follow her; Mutalisks do not count for the Bring

## Tech level
TECH_LEVEL: mid :: stand-alone (middle chapter of a Zerg campaign) :: Lair tier (Zergling, Hydralisk, Lurker, Mutalisk, Scourge), no Hive tier; no Queens, so only the rescued Ixa counts
QUALITY_BAND_OK: repository example mission (structure only, built small on purpose to show the pipeline); a real mission reaches the band in docs/quality-bar.md and never copies this line

## Campaign rules
Tech: Lair tier without Queens (TECH_LEVEL mid; only Ixa counts). No attack announcements.

## Mission design deviations
- AI_IDLE_OK for the wrecked outpost (see AI).
