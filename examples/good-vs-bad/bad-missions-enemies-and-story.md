# Bad examples: missions, enemies, objectives and story (Brood War)

> **Examples are for learning, never for copying.** Do not copy layout, terrain, story, names, numbers or triggers from any case. Accidentally reusing a few general ideas is fine.

### BAD-BW-REVEALERS-NEVER-REMOVED: Two areas revealed for the whole mission
- **Bad pattern:** Ten Map Revealers at two gates were "removed" with Remove Unit At Location, which never affects a Map Revealer.
  The builder library itself used that action, so the two areas stayed revealed all mission.
- **Why it is bad:** Fog of war disappeared by accident; the check accepted the wrong action too.
- **Correct pattern:** Verify the engine semantics of every helper (staredit.net quirks) and remove revealers with Remove Unit;
  a reveal that stays needs a reason and a line the player hears.
- **Caught by:** `check_scene_camera`
- **Rules:** `BW-CAMERA-SHOWS-THE-EVENT`

### BAD-BW-WAVES-FROM-NOWHERE: Waves out of empty desert, and the last wave long before the end
- **Bad pattern:** Units appeared 20 tiles from the base out of empty ground, 39 times; the last wave came at 15 minutes while
  the victory needed a long walk home; waves next to a nest went on after the nest died.
- **Why it is bad:** The enemy feels like a cheat, and the end of the mission is quiet.
- **Correct pattern:** Spawn at a visible source (nest, gate, cave, transport, map edge) 30+ tiles away and name it
  (`WAVE_SOURCE:`); keep pressure until the victory can fire; waves that depend on a nest stop when it dies.
- **Caught by:** `check_pressure_tail`, `check_wave_variety`, `check_transport_spawn`
- **Rules:** `BW-VISIBLE-WAVE-SOURCES`, `BW-WAVES-REACH-THE-BASE`, `BW-NO-SINGLE-BASE-SWITCHES-OFF-PRESSURE`

### BAD-BW-GAMED-METRICS: Content and exceptions added to pass a check
- **Bad pattern:** An `INCOME_OK` comment in a rescue trigger hid the unit hand-over from the reward check; six timed camera
  triggers ordered the player's own Zealots to the front only so the camera check saw a "scripted effect"; 34 copies of one wave
  trigger lifted a quality metric to its floor; a self-review admitted late waves "carried the action count over the band".
- **Why it is bad:** The checks passed on a map that took the army out of the player's hands and padded its numbers.
- **Correct pattern:** Every exception line has a concrete reason; copies count once; orders to the player's units are no scene
  effect. If a check is wrong, fix it with a fixture and say so. The self-review is evidence, not advertising.
- **Caught by:** `check_check_gaming`, `check_review_claims`
- **Rules:** `BW-PLAYER-ARMY-IS-NOT-HIJACKED`, `GEN-RULE-LEVELS`

### BAD-BW-OPENING-NOT-PLAYED: Enemies inside the start base at second 0
- **Bad pattern:** A map had 13 enemy Marines and Firebats inside the player's base at second 0, the rescue Probe standing on an
  enemy Marine, and the player's own start Probe fulfilling the rescue quest at second 0, 120 s before it was announced.
- **Why it is bad:** All static checks were green on those points; the first minute was broken.
- **Correct pattern:** Replay the opening in the trigger simulation with nobody moving and read it as the player.
- **Caught by:** `opening_review`
- **Rules:** `BW-RESCUE-PLAUSIBLE`

### BAD-BW-FAKE-AI-SCRIPT: An AI script that does not exist, and a hall the AI never started on
- **Bad pattern:** A map ran an AI script id that does not exist, so the enemy never started; in another map the town script ran at
  the centre of a large box beside the base, so the workers stood idle.
- **Why it is bad:** The enemy looked asleep.
- **Correct pattern:** Take AI script ids from the game data list and run the town script at a location centred on the hall from
  the first second.
- **Caught by:** `check_computer_ai`
- **Rules:** `BW-REAL-AI-SCRIPT-IDS`, `BW-COMPUTER-AI-RUNS`

### BAD-BW-EMPTY-RESCUE: A 15-second rescue
- **Bad pattern:** A rescue was a 15-second walk there and back over empty ground (44 and 42 tiles, no threat encounters); the first
  wave arrived long after victory and all waves shared one choke. A target two tiles from the Nexus counted as an objective.
- **Why it is bad:** No decision, no danger, no use for the planned duration.
- **Correct pattern:** Declare `TARGET_DURATION:`, pathfind start to each target and back, count encounters against the budget
  (about one per 1-2 minutes; at least two on rescue routes), and keep objectives far from the start.
- **Caught by:** `check_objective_paths`
- **Rules:** `BW-OBJECTIVE-PATHS-AND-DURATION`

### BAD-BW-LIFT-OFF-SHORTCUT: A reach mission won by lifting a Barracks
- **Bad pattern:** A mission rated medium could be solved by lifting a Barracks to the target (96 tiles in a straight line, no
  anti-air against four ground encounters); a defence was won by lifting off the Command Center and waiting.
- **Why it is bad:** The paths, guards and waves did not matter.
- **Correct pattern:** Walk through lift-off, flight, transports, recall and cloak against each objective and block or justify each
  vector; defend a place with a Bring condition at a location, not a building that can fly.
- **Caught by:** `check_objective_shortcuts`
- **Rules:** `BW-OBJECTIVE-SHORTCUTS-BLOCKED`

### BAD-BW-ONE-HATCHERY-FEEDS-EVERYTHING: Kill one base and the pressure is gone
- **Bad pattern:** One hatchery 71 tiles from the start fed all five waves and the AI; destroying it early meant peace. The full
  Terran tree was available in an early mission.
- **Why it is bad:** The mission's tension rests on one early target, and tech is not paced.
- **Correct pattern:** At least two independent pressure sources; restrict the tech tree to the chapter (`TECH_LEVEL:`).
- **Caught by:** `check_enemy_base_pressure`, `check_tech_restriction`
- **Rules:** `BW-NO-SINGLE-BASE-SWITCHES-OFF-PRESSURE`, `BW-TECH-BY-MISSION`

### BAD-BW-MORPHED-TARGET: A destroy objective that morphing breaks
- **Bad pattern:** A "destroy the Hatchery" objective counted the Hatchery as destroyed when it morphed into a Lair ("exactly 0
  Hatchery" fires); in other cases "destroyed" never fired when it morphed.
- **Why it is bad:** The objective ended without a kill, or never ended.
- **Correct pattern:** A morph is an in-place type change, so count the whole chain (Hatchery, Lair, Hive).
- **Caught by:** `check_morph_chain`
- **Rules:** `BW-MORPHING-TARGETS`, `BW-SIDE-OBJECTIVES-VARY`

### BAD-BW-ALLY-VISION-TOO-EARLY: Vision from the truce flag, not from the pact
- **Bad pattern:** Vision was given at mission start because the triggers set an ally there, although the story's alliance came
  later with the pact; the player saw the ally's area before it. In another mission an ally had no shared vision at all.
- **Why it is bad:** A flag is not the story moment, and an ally is more than the flag.
- **Correct pattern:** List everything a Blizzard ally has and attach each part to the trigger of the story's alliance moment.
- **Caught by:** `check_ally_vision`
- **Rules:** `BW-ALLIANCE-STARTS-WITH-THE-STORY`, `BW-ALLIES-SHARE-VISION`

### BAD-BW-SCRIPT-PLAYER-HIJACKED: Waves that the AI takes over
- **Bad pattern:** Scripted waves and road guards belonged to a player that also ran Town/Attack AI; the AI moved them. A transport
  spawn created units without moving the spawn location onto the transport. Bunkers stood beside idle Marines.
- **Why it is bad:** The scripted behaviour was not the behaviour the player met.
- **Correct pattern:** A dedicated computer player without AI for scripted waves and guards; bind transport spawns to the transport;
  load bunkers with the enter-bunker AI script.
- **Caught by:** `check_script_player_ai`, `check_transport_spawn`, `check_bunker_occupancy`
- **Rules:** `BW-SCRIPT-PLAYERS-ARE-SEPARATE`, `BW-BUNKERS-MANNED`

### BAD-BW-WRONG-SPEAKER: A named woman speaking through an SCV
- **Bad pattern:** A named woman talked through the SCV portrait with an SCV voice.
- **Why it is bad:** Portrait, voice and character disagree.
- **Correct pattern:** Pick a portrait unit and voice that fit the character, write `Gender:` and `Unit:` in the design note, and
  never use a worker for a named character.
- **Caught by:** `check_speaker_fit`
- **Rules:** `BW-SPEAKER-UNIT-FITS`

### BAD-BW-EMPTY-TAKEOVER: A base handed over with nothing to mine
- **Bad pattern:** A rescued base had no minerals; an optional reward of one or two plain units followed a hard detour.
- **Why it is bad:** The reward does not outweigh the effort.
- **Correct pattern:** A handed-over base has minerals within 12 tiles or real substance; the reward clearly beats the effort and
  names an in-world source (`REWARD_WHY:`).
- **Caught by:** `check_takeover_base`, `check_review_claims`
- **Rules:** `BW-TAKEOVER-BASES-HAVE-RESOURCES`, `BW-REWARDS-COME-FROM-THE-WORLD`

### BAD-BW-STATIC-IS-PROOF: "Verified" by static checks alone
- **Bad pattern:** A trigger test could not see the lobby, so every simulated test passed while some players never existed in
  game; a preserved timer fired once only and only a replay that re-arms preserved triggers showed it.
- **Why it is bad:** Static and simulated checks are predictions.
- **Correct pattern:** State the proof level honestly and say what was not tested in the game; when something does nothing in
  game, check whether its player and trigger conditions exist.
- **Caught by:** `check_review_claims`
- **Rules:** `GEN-HONEST-PROOF-LEVEL`
