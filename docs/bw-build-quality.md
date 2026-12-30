# Build verification, computer AI and sound muting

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

The inspect command prints the file name, size, SHA-256, unit counts by owner and trigger count.
Read the values you report from this saved file, not from the build script or an earlier build.

- BUILD_EVIDENCE: Mission.scx :: <SHA-256> records the exact file that was inspected. Write it after the last rebuild.
- The delivery gate prints every warning with an id and stores it in GATE_REPORT.json. Fix each warning and rebuild,
  or add REVIEWED_WARN: <warning id> :: <concrete finding and reason to accept it>. A changed warning needs a new
  review. A FAIL can never be accepted this way.

## Variants and alternatives

- INCLUDED_VARIANT: <id or file> lists a variant that is offered. Use one line per variant.
- KNOWN_FAULT: <id or file> :: <unresolved fault> lists a known fault. The check fails if that variant is offered in
  the main map or an alternative file. Remove the line only after the fault is fixed and verified.
  runtime_test.mark_variant(m, id) writes a variant marker into the map itself.
- ALTERNATIVE: <new id or file> :: <approved id or file> records a requested alternative. Both must be included or
  both map files must exist. Separate alternative map files are packed into the delivery ZIP.

## Proof

Delivery evidence is the static checks on the final file and the trigger simulation
(`tools/bw/trigsim.py`, `tools/bw/opening_review.py`). Report honestly what was not tested in game.
A passing static check or simulation is not an in-game test. `tools/bw/trigsim.py` does not run the
game's combat or computer AI.

- CURRENT_DECISION: <id> :: <current decision> for every objective, mechanic and changed unit that the build must satisfy.
- SUPERSEDED_DECISION: <old id> :: <why it changed> when the design changes. Give the new decision a new id.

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
