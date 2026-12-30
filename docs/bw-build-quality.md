# Build verification, optional runtime tests, computer AI and sound muting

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

## Runtime test maps (optional)

A runtime test map is optional and is never required in a delivery ZIP, and never presented as runtime evidence.
A Brood War map cannot write its PASS/FAIL results to a log file for the builder to read; the results only appear
as on-screen text while the test map runs, so a human has to start it, watch every message and transcribe or
screenshot them back. That is only worth shipping when the user explicitly wants to run and report it. The
builder's evidence is what can actually be evaluated without manual transcription: the static checks on the
final file and the trigger simulation. Report honestly what was not tested in game instead.

If a test map is built at the user's request, it uses the same units, unit settings, technology and trigger
logic as the delivered map, and its results must be read manually in game. Keep test messages out of the played
mission.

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
- RUNTIME_TEST: <relative test map> (optional). Several lines are allowed; declared maps are validated and the
  delivery ZIP includes them. No line at all is the normal case and needs no justification.
- RUNTIME_MANUAL: <id> :: <instructions and reason> only when standard triggers cannot measure that decision.
- RUNTIME_TEST: declined :: <reason> is still accepted for older design notes; it is never required.

Hand-written tests use Display Text or a Leaderboard label of the form PASS [id]: description and
FAIL [id]: description. The FAIL trigger needs an Elapsed Time or Countdown Timer condition.

### What a trigger test map covers

- A trigger test map checks the objectives, mechanics and changed unit settings of the current design. It runs the
  tests one after another in a separate test map, so the tester can follow each result.
- Standard triggers observe only indirect results such as unit counts, deaths, resources, positions and ownership.
  Write each test against such a result.
- Every result is shown on screen to the human tester as PASS [id] or FAIL [id]. Where a value can be measured, the
  message names the expected value. Never hardcode PASS.
- Known bugs show as FAIL. Do not change a test to hide a bug; skipped and unexecuted tests are not passes.
- Anything standard triggers cannot measure or observe is recorded as RUNTIME_MANUAL with instructions for the tester.
- Do not ship observer test maps whose results the tester cannot see on screen. Standard triggers cannot write a log
  file, so the on-screen messages are the test result.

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

For every new map with computer players, write three lines in the form AI_PLAN: <item> :: <concrete plan>, with item
repeated, finish and gather. A deliberately inactive script player or outpost still needs lines explaining that design.

- **Repeated waves:** do not rely on one attack. Add later timed waves or preserved wave triggers that keep sending
  computer units through the mid and late game, and watch the chosen town AI in a test run to see whether it attacks.
  Stop or weaken waves only for a designed reason, such as destroying their source.
- **Finishing weakened enemies:** when the opponent has few units or buildings left, a Command, Bring or Deaths condition
  starts a follow-up attack on the remaining base or units. Use Order (Attack) for script players. For town AI players,
  consider the helper scripts StTg (Set Generic Command Target) or Suic (Send All Units on Strategic Suicide Missions),
  and verify their effect in game. A defence trigger must not keep recalling the army because of harmless units.
- **Gather points:** give every gathered group a launch condition, a time limit and an attack target. If fewer units
  arrive than expected, launch the remaining units after the time limit.

Two optional records make the checker inspect individual AI triggers:

- AI_GATHER: <location> requires a preserved trigger that orders computer units from that location (or Anywhere) to
  attack another location. Pace such a trigger and target combat unit types, not workers.
- AI_FINISH: P<n> :: <location> requires a trigger whose Command, Bring or Deaths condition detects player n being
  weakened and orders computer units to attack that location.

## Sound muting

Mute Unit Speech also reduces combat sound effects to half volume. Restore normal sound with Unmute Unit Speech.
The checker fails if no enabled trigger restores it for that player.
