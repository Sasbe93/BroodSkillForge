# Build verification, runtime tests, computer AI and attack sounds

These standards apply to new StarCraft: Brood War maps. Copy the records from templates/Design_Note_template.md into
the design note. tools/deliver.py runs tools/bw/check_build_quality.py for missions and ranked maps. With
BUILD_QUALITY: required, every required record must be present. Any record written without that marker is still checked.
Older design notes keep working, but every map is checked for sound muting that is never restored. Ranked maps need a
design note as well for these records; pass tools/deliver.py MAP --ranked --note PATH if the note is elsewhere.

Paths are relative to the delivered map's folder and must stay inside it. Lines inside fenced code examples are ignored.

## Evidence from the saved file

~~~
python3 tools/bw/check_build_quality.py --inspect output/Mission.scx
python3 tools/bw/check_build_quality.py output/Mission.scx --required
~~~

The inspect command prints the file name, size, SHA-256, unit counts by owner, trigger count and runtime test messages.
Read the values you report from this saved file, not from the build script or an earlier build.

- BUILD_EVIDENCE: Mission.scx :: <SHA-256> records the exact file that was inspected. Write it after the last rebuild.
- The delivery gate prints every warning with an id and stores it in GATE_REPORT.json. Fix each warning and rebuild,
  or add REVIEWED_WARN: <warning id> :: <concrete finding and reason to accept it>. A changed warning needs a new
  review. A FAIL can never be accepted this way.

## Variants and alternatives

- INCLUDED_VARIANT: <id or file> lists a variant that is offered. Use one line per variant.
- KNOWN_FAULT: <id or file> :: <unresolved fault> lists a known fault. The check fails if that variant is offered in
  the main map, the runtime test map or an alternative file. Remove the line only after the fault is fixed and verified.
  runtime_test.mark_variant(m, id) writes a variant marker into the map itself.
- ALTERNATIVE: <new id or file> :: <approved id or file> records a requested alternative. Both must be included or
  both map files must exist. Separate alternative map files are packed into the delivery ZIP.

## Runtime test maps

Every new build ships with a separate trigger-based test map that uses the same units, unit settings, technology and
trigger logic as the delivered map. Keep test messages out of the played mission.

1. Save the final main map first.
2. Build the test map and add tests with tools/bw/runtime_test.py.
3. Call runtime_test.bind_source(test, main_path) and save the test map.
4. Record the results and inspect the saved files. If the main map changes, rebuild the test map and inspect both again.

~~~python
import runtime_test

# test is a separate sclib.Map; player 0 is the human who reads the results
runtime_test.add_test(
    test, "reinforcements-arrive", "Reinforcements reach the outpost",
    [test.cond(3, loc=test.L("Outpost"), player=0, qty=2, unit=0, cmp=0)],
    deadline=60, player=0)
runtime_test.bind_source(test, "output/Mission.scx")
~~~

Each helper call adds a PASS trigger and a FAIL trigger. Both use one free switch (0-149), so only the first result is
shown. Add the test map's own switch logic first, and do not reuse the switches returned by add_test.

- CURRENT_DECISION: <id> :: <current decision> for every objective, mechanic and changed unit that the build must satisfy.
- SUPERSEDED_DECISION: <old id> :: <why it changed> when the design changes. Give the new decision a new id and remove
  or rewrite the old test.
- RUNTIME_TEST: <relative test map>. Several lines are allowed. The delivery ZIP includes these maps.
- RUNTIME_MANUAL: <id> :: <instructions and reason> only when standard triggers cannot measure that decision.
- RUNTIME_TEST: declined :: <reason> only when the user declined testing or disabled auto-test maps during setup.
  Report the map as untested in game.

Hand-written tests use Display Text or a Leaderboard label of the form PASS [id]: description and
FAIL [id]: description. The FAIL trigger needs an Elapsed Time or Countdown Timer condition.

### Comprehensive unit tests

- A unit test map is an isolated test arena, not a normal game with computer opponents or victory and defeat. It tests
  every custom unit, building and ability, one test at a time, and reports a measured PASS or FAIL for each.
- Never hardcode PASS. Report the expected value and the measured value for every test, using the current design as
  the expected value.
- Known bugs show as FAIL. Do not change a test to hide a bug; skipped and unexecuted tests are not passes.
- Keep a coverage list of all custom object ids before delivery. The build fails, or the delivery is blocked, while any
  untested id remains, unless that id has a specific recorded reason.
- Do not ship opaque observer autotest maps in which the user cannot see what is being tested. Check computer player
  behaviour through the normal logs or messages of the main map.

Engine limits:
- Standard Brood War maps have triggers only, with up to 16 conditions and 64 actions per trigger. Conditions within a
  trigger are combined with AND; use separate triggers for alternatives. There are 256 switches.
- Triggers normally run on a cycle of about two seconds, so allow time before a deadline.
- Standard triggers cannot write a result file or save a test log. The tester reads or captures the on-screen messages.
- Displayed text disappears from the screen; run tests in small groups. A leaderboard shows control, resource, kill or
  score counts per player and cannot be removed once shown (the builder requires m.allow_leaderboard = True).
- Standard triggers do not directly measure individual weapon hits or hear sounds. Observe indirect results such as
  unit counts, deaths, resources and positions, and mark the rest as manual.
- tools/bw/trigsim.py does not run the game's combat or computer AI. A passing static check or simulation is not an
  in-game test.

## Computer players

Start town AI with Run AI Script At Location on the town hall, using real ids from data/bw/aiscripts.json
(BW-COMPUTER-AI-RUNS, BW-REAL-AI-SCRIPT-IDS). Put trigger-scripted waves on a dedicated script player
(BW-SCRIPT-PLAYERS-ARE-SEPARATE).

For every new map with computer players, write four lines in the form AI_PLAN: <item> :: <concrete plan>, with item
repeated, finish, gather and gas. A deliberately inactive script player or outpost still needs lines explaining that design.

- **Repeated waves:** do not rely on one attack. Add later timed waves or preserved wave triggers that keep sending
  computer units through the mid and late game, and watch the chosen town AI in a test run to see whether it attacks.
  Stop or weaken waves only for a designed reason, such as destroying their source.
- **Finishing weakened enemies:** when the opponent has few units or buildings left, a Command, Bring or Deaths condition
  starts a follow-up attack on the remaining base or units. Use Order (Attack) for script players. For town AI players,
  consider the helper scripts StTg (Set Generic Command Target) or Suic (Send All Units on Strategic Suicide Missions),
  and verify their effect in game. A defence trigger must not keep recalling the army because of harmless units.
- **Gather points:** give every gathered group a launch condition, a time limit and an attack target. If fewer units
  arrive than expected, launch the remaining units after the time limit.
- **Gas:** let a small opening economy establish mineral income before the computer spends workers on gas, unless the
  mission deliberately starts with an established base. Keep most workers on minerals. Stock AI scripts decide their own
  gas timing; a map controls only the chosen script, pre-placed gas buildings, resources and availability of gas-using
  units. Observe the opening in game.
- **Detectors:** BW-DETECTION-AGAINST-CLOAK already requires mobile and static enemy detectors when the player can cloak
  or burrow. Send mobile detectors (Overlord, Observer, Science Vessel) with attack waves as well as placing static ones.

Two optional records make the checker inspect individual AI triggers:

- AI_GATHER: <location> requires a preserved trigger that orders computer units from that location (or Anywhere) to
  attack another location. Pace such a trigger and target combat unit types, not workers.
- AI_FINISH: P<n> :: <location> requires a trigger whose Command, Bring or Deaths condition detects player n being
  weakened and orders computer units to attack that location.

## Attack sounds

Standard map unit settings (UNIS/UNIx) change stats, costs, names and weapon damage and bonuses. They cannot assign
different weapons or change a unit's attack sounds. A renamed unit keeps the attack sounds of its base unit, so choose
a base unit whose attack fits the intended weapon.

External data mods can change attack sounds in scripts\iscript.bin (for example playsnd, playsndrand and
attackmelee), the sfxdata.dat sound table and the referred audio files. Keep an attack sound and, where the weapon has
one, a separate impact sound. Check every changed reference and listen in game.

- For each modified armed unit, write ATTACK_SOUND: <unit id> :: stock or
  ATTACK_SOUND: <unit id> :: custom :: <relative audio file>. Custom files are decoded and refused when missing or
  silent. The checker reads the declared local copy; it cannot inspect an external mod installed on another computer.
- Use stock only when the base unit's sound fits.
- Mute Unit Speech also reduces combat sound effects to half volume. Restore normal sound with Unmute Unit Speech.
  The checker fails if no enabled trigger restores it for that player.
- A trigger's Play WAV action plays only in response to that trigger. It cannot automatically follow every attack of a
  unit, so do not treat a single triggered sound as a replacement for a missing attack sound.

## Restoring stock size (BW-RESTORE-ALL-SIZE-FIELDS)

When a unit or building is restored to stock or "normal" size, restore every size-related field together and verify each effective value against the stock values: the building placement box in tiles, the unit or collision bounding box, and the sprite or graphic size. In a standard map these come from the unit type, so restore the appropriate stock unit type and any trigger-created blockers; in an external data mod, restore the corresponding units.dat fields. Restoring only the visual size can leave a custom larger placement box in place. Tests asserting a size change must check the footprint and the placement size as well, not only the visible size. Where standard Brood War triggers cannot measure these values, list them as manual in-game placement tests.

## Force attacks on friendly targets (BW-FORCE-ATTACK-FRIENDLY)

Custom or modified attacking units must be able to force-attack their own and allied units and structures like stock units do. Brood War engine behaviour: a right-click on a friendly unit moves towards or follows it, and units do not automatically attack their own or allied units; an explicit Attack command (A) directed at a friendly unit orders an attack in the stock game. Invulnerable targets cannot be damaged. Standard maps cannot set per-unit attack target filters; a unit type keeps the attack behaviour of its stock type, which an external data mod may change. Do not use triggers or data changes to prevent this explicit attack unless the design note documents the reason. The test map includes a force-attack-on-own-unit check, recorded as a manual in-game step where triggers cannot issue or observe that order. Compare with the stock unit in game.
