# Lessons: how agents get these maps wrong

Read this before every build or fix, and again before answering design or playtest feedback. The guides
(`docs/bw-*.md`, `docs/campaign-design-catalog.md`) hold the game rules; this file holds the **working mistakes** that
produced bad maps in the past, and the rule that prevents each one. Every lesson here came from a real delivered map
that a human playtester rejected.

## Working process
- **P1 Feedback goes into the repository in the same turn.** When the user corrects a map or the way you work, write
  the rule into the fitting guide (game rule), into this file (working mistake), and into a check where the property
  can be measured. Without being asked. A rule that lives only in an agent's private memory is lost for the next
  agent (`AGENTS.md` "Feedback").
- **P2 This repository is StarCraft: Brood War only.** Rules from another game (also from the sister project WarSkillForge for Warcraft III) are not
  copied in unless the user gives them for Brood War. Never write "feature X does not exist in this game" notes into
  a guide or check; a catalogue pattern that does not apply is left out.
- **P3 Future maps only.** A new rule applies to maps built after it. Never rebuild or "fix" a map that was already
  delivered unless the user asks for that exact map.
- **P4 Fix scope = what was marked.** When the user circles specific spots, change only those. Ask when it is unclear
  which mission or map is meant.
- **P5 Show understanding before rebuilding** when the user is frustrated about a repeated issue: say what went wrong
  and why, then fix.
- **P6 Praise is not a default.** A pattern the user liked goes into the catalogue as an option. Neighbouring
  missions never share the same side pattern.
- **P7 Name checks by what they check** and describe a check by its effect in replies, not by its internal name.
- **P8 Examples are for learning, never for copying.** Never copy layout, terrain, story, names, numbers or triggers from an
  example mission, design note or good/bad case (`examples/good-vs-bad/`). Take the principle only; reusing a few general ideas
  by accident is fine.
- **P9 Keep the good examples good.** After every new rule or check run `python3 tools/selftest_examples.py`. A good example
  that fails moves to the bad examples with the reason and is replaced by a better one; examples get copied, so a stale one
  spreads its fault.

## Proof and checks
- **C1 Static checks are not proof.** A check that reads the map is a prediction. State the proof level honestly
  for every claim: static, simulated, or seen in the game. Use the checks whose results reach the builder
  (static checks on the final file, trigger simulation with `tools/bw/trigsim.py`, the real ScmDraft open test);
  a runtime test map cannot log its results to a file, so it is optional and never evidence. Say what was not
  tested in-game.
- **C2 Tests must prove what the player can do** (clicks, real orders), not script selection; otherwise mark WATCH
  with a manual instruction.
- **C3 Test setups must not change what is measured.** A test map or simulation keeps every property the measured
  behaviour depends on; say what the setup changed.
- **C4 Check the whole class, not only the reported case.** When fixing one unit, map or trigger, ask which others
  share the property.
- **C5 Repeated bugs need hard checks** that measure the real property, not a proxy. Before writing a check, find what
  the game actually reads (reference maps made with the real editors) and test the check against a known-bad and a
  known-good map. Examples: add-on attachment is a unit link, not a position; "opens in ScmDraft" was a parser of
  our own that passed while ScmDraft refused the map, so run the real tool at least once.
- **C6 A check's allow-list must come from game data, not from the generator.** Ids for tiles, doodads and units are
  verified against Blizzard maps of the same tileset or the game's data. If the generator and the check share one
  wrong assumption, the check approves the bug.
- **C7 A known FAIL blocks delivery.** Never report a FAIL as "existing" or "known" and deliver anyway. Run
  `python3 tools/deliver.py MAP` and deliver only what it packs.
- **C8 Verify engine semantics from real sources**, never from memory or from your own earlier phrasing: StarEdit
  help and staredit.net for triggers and AI scripts, OpenBW for engine behaviour. Mark anything unverified as
  unverified.

- **C9 Never game the checks.** A check measures a property; satisfying its pattern without the property is a
  hidden FAIL. Seen in a review map built with this repository: an `INCOME_OK` comment in the rescue-quest
  trigger hid the quest's unit hand-over from the reward check; six timed camera triggers ordered the player's own
  Zealots to the front only so the event-camera check saw a "scripted effect" (and so took the army out of the
  player's hands); 34 copies of one wave trigger lifted the quality metric to its floor. Every exception line needs
  a concrete reason; copies count once; orders of the player's units are no scene effect (predelivery checks 13, 58,
  59). If a check is wrong, say so and fix the check with a fixture in the repository; never work around it in the map.
- **C10 Play the opening before you deliver.** Run `python3 tools/bw/opening_review.py MAP.scx --timeline` and read
  what the player meets in the first minutes. The review map had 13 enemy Marines and Firebats inside the player's
  base at second 0, the rescue Probe standing on an enemy Marine, and the player's own start Probe fulfilling the
  rescue quest at second 0, 120 s before it was announced. All static checks were green on those points.
- **C11 Only real Brood War ids.** The review map ran the AI script `TAIM`, which does not exist: the enemy never
  started, its workers stood idle. AI script ids come from `data/bw/aiscripts.json` (game data), never from memory.
- **C12 The provenance record is honest.** Log the agent and model you really are, with versions. If you do not know
  your model version, write `unknown`; never guess or copy a model name (a review log named a model the user had not used).

## Mission design from the player's view
- **D1 Judge every objective by its paths and the planned duration** (`TARGET_DURATION:`, `OBJECTIVE_PATHS:`):
  trace start to target, the return, every wave; count encounters against the time budget. A short, empty rescue or
  a survive timer that ends before the first wave is a FAIL. Main and side objectives both count.
- **D2 Check objectives against the player's own means**, not only walking routes: lift-off, flyers, transports,
  recall, cloak. Block every shortcut or accept it in the note (`OBJECTIVE_SHORTCUTS:`, `SHORTCUT_OK:`).
- **D3 Pressure from at least two independent sources.** If one nearby enemy base feeds every wave and the AI,
  killing it early ends the mission's tension.
- **D4 Restrict the tech tree to the chapter** (`TECH_LEVEL:`). An early mission with the full tree is a FAIL.
- **D5 Rewards come from the world.** Before adding a reward, name the in-world source the player sees (a cache,
  freed prisoners who join, a captured depot, a grateful ally) in `REWARD_WHY:`. No flat minerals or gas for
  unrelated deeds; no ranking of reward types, the reward follows from the objective.
- **D6 An alliance is more than a flag.** List everything an ally has (vision both ways, allied victory, no friendly
  fire, AI behaviour) and attach it to the moment the alliance starts in the story, not to mission start.
- **D8 Objectives start far from the player and later than second 0.** A rescue, reach or destroy target 2 tiles from
  the Nexus is no objective; a threat cluster counts once even when the way out and the way back pass it; a Bring
  condition that the player's start units already meet fires before the quest is announced (checks 51, 57).
- **D9 Waves vary and grow.** Plan wave compositions per stage (new unit types, more units, other directions);
  one copied wave for the whole mission is monotonous (check 58).
- **D10 Rescued and handed-over units keep their kit.** A rescued High Templar with every spell disabled is
  useless; units the player gains use the player's tech settings (check 24).
- **D11 Destroy objectives against the player's flyers.** If the player can field a flyer that attacks ground, every
  side of the target needs anti-air in reach, or the objective is a free air raid (check 52).
- **D12 Nothing after the victory.** Waves scheduled after the hard victory never play; they only inflate wave counts
  and metrics (won at 720 s, 28 triggers later). Check 60 FAILs them and the metrics ignore them.
- **D13 Defend the place, not a building that can fly.** 'Command Center == 0 anywhere' with ground-only waves is won
  by lifting off and waiting. Use a Bring at a location or send flying attackers (check 52, lift off).
- **D14 Waves come from somewhere.** Units created out of nowhere 20 tiles from the base, 39 times, feel like a
  cheat. Spawn at an enemy building, a gate or a drop ship, 30+ tiles away (spawn_source).
- **D15 Do not drive the player's army.** Timed triggers that order the player's units every 90 s, or pause the game
  for dialogue again and again, take the mission away from the player (player_army_hijack, event cameras).
- **D16 The alliance starts when the story says.** Vision given at mission start because a truce flag was set
  there showed the ally's area before the pact; attach vision to the trigger of the story's alliance moment.
- **D17 Computer AI starts on its hall.** A town script run at the centre of a large box beside the base left the
  workers idle; run it at a location on the town hall from the first second (check 48).
- **D18 Remove what you reveal, with the action that works.** The review map ('Brine Errand') showed two areas
  revealed for the whole mission: ten Map Revealers at 'North Gate' and 'East Gate' were "removed" with 'Remove Unit
  At Location', which never affects a Map Revealer (revealers are never inside a location). The builder library itself
  used that action. Use 'Remove Unit' (Map Revealer, owner); a reveal that stays needs a reason and a line the player
  hears (`REVEAL_PERMANENT`; check 61). Show the attack while the revealer stands, and pause rarely.
- **D19 Pressure until the end, from places the player can see.** The same map sent its last wave at 15 minutes while
  the victory needed a long walk home, and its waves appeared from empty desert. Keep something attacking until the
  victory can fire (check 62), spawn at a nest, a cave, the map edge or from a transport and name it (`WAVE_SOURCE`;
  check 58); a wave beside a nest stops when the nest dies. Rescue and reach waves must threaten the route, and guard
  packs the player can walk around are no encounter (check 51).
- **D20 The map is a place, not a pattern.** One doodad mix everywhere, wrecks with no story (41 % of all doodads),
  and empty quarters and plateaus made the map dull: give each area its own look, wrecks only with `WRECKAGE_WHY`, and
  something to find in most areas (checks 63, 64). Never copy an enemy base from an example or an earlier map
  (check 67).
- **D21 The voice fits the person.** A named woman talked through the SCV portrait. Pick a portrait unit whose voice
  matches the character, write `Gender:` and `Unit:` in the design note, and never a worker for a named character
  (check 65). A base mission can be lost by losing the base, armed once the first building stands (check 66).
- **C15 The self-review is evidence, not advertising.** The review self-review admitted that later waves "carried the
  action count over the band": content added for a metric is forbidden, and the gate refuses such answers. Claims the
  check data contradicts FAIL (check 68). State the difficulty mechanism or say honestly that there is one difficulty.
- **C16 A tool refusal is not a tileset fact — Ice has ramps.** When `missionkit.auto_ramps` and check 26
  (`DOODAD_EDGE_PEAK=15`) rejected every Ice ramp, an agent concluded "the Ice tileset has no ramps" and built an Ice
  mission without ramps. Blizzard's own Ice campaign maps (`EXPTerran01`, `EXPZerg02`, `EXPZerg Bonus`, `EXPProtoss04`)
  and `ColorlessFate` all have real 8x5 and 6x5 Ice ramps (doodads 0, 1, 292, 293, 295, 296). Their dark rock meets
  white snow with border colour steps of 47-59, so the pixel limit rejected them, and missing `ice.vf4` made
  `bw_ramp_size` count 4x4/2x3 cliff mouths, ice falls and mine entrances as mini ramps. `rampctx.py` +
  `data/bw/ramp_context_ice.json` judge Ice ramps/cliffs by their Blizzard ring context (`H`/`L`/`E`),
  `missionkit.auto_ramps` and `spawn_source_doodad` fall back to it automatically, `seams.py` handles Ice deco
  doodads on native snow, and `bw_ramp_size` skips the cliff decorations. Rule: when a tool refuses a tileset
  feature, check Blizzard's official maps of that tileset before believing the refusal.
- **D7 Destroy targets can morph.** A Hatchery that becomes a Lair is not destroyed; count the whole chain
  (`m.target_gone` / `m.target_stands` + `m.T_each`). Side objectives vary; at most one destroy side objective
  per mission.

## Never copy a previous mission
- **C13 Run the real tool once.** An "opens in the editor" check was a strict parser of its own and passed while the
  editor refused the map. Before trusting a static proxy, run the real editor or game against a known-bad and a
  known-good map.
- **C14 Check what the game reads, not a proxy.** Add-ons placed beside a building passed a position check while
  they were not attached; the game reads the unit link. Find the real property in reference maps first.
- **N0 Never deliver an existing map as your result.** Old test maps, maps of other agents, files found anywhere on
  the machine, and the repository examples are not your work. Build every mission from scratch with the builders
  (`sclib.py` + `missionkit.py`). An old instrumented test map (title "Chapter Test (Main Run)") still passed many
  static checks in a review, so the checks alone do not catch a foreign map. The gate refuses test-map
  titles, `EXAMPLE:` titles and maps whose provenance record has no build.
- **N1 Examples give structure, never design.** Copy the build pipeline, the design-note sections and the check
  conventions of an example. Never copy its objective, layout, start setup, enemy, story, rewards, decoration or
  its `QUALITY_BAND_OK:` line (the examples are small on purpose; a real mission reaches the band in
  `docs/quality-bar.md`).
- **N2 Start setups are a design decision** (`START_SETUP:`), measured against the reference and the last two
  missions, never a copied block (a template base with towers and ready units means the player never builds).
- **N3 Measure, do not assume, shapes from references.** "Two depths" in a mineral line was accepted as staggered
  while every line was a flat column; measure the real shape mix of reference maps.

## Economy and AI
- **E1 Every computer player with a base runs its town AI at a location centred on its own hall from mission
  start**, or its workers never mine (predelivery check 48).

## Cold Reactor lessons
- **C17 Optional rewards must clearly outweigh the effort; no ranking among real reward types.** Giving
  one or two plain units for a hard optional detour feels pointless. Make the reward substantially beat the effort —
  equally valid options (no ranking) are a larger unit group (e.g. a substantial squad of Goliaths), a customised hero
  variant (e.g. Hero Alan Schezar unit 17, weapons 9/10, renamed/re-statted via `m.rename` — remember each needs its own
  player-unit setup and one hero id = one custom name/stat block), tech/upgrades, or a real resource source (`REWARD_WHY`,
  Q14, `REWARD_SMALL_OK`). Likewise, a base handed over to the player needs minerals within ~12 tiles or real substance,
  not an empty tactical shell (check 71 `takeover_base`, `TAKEOVER_BARE_OK`).
- **C18 Transport drops, script players, bunkers and isolated plateaus.**
  - Transport drops must bind their spawn location to the transport (`Move Location` onto Yggdrasill 57 / Overlord 42 /
    Dropship 11 / Shuttle 69 before `Create Unit`) and play an unload WAV (`sound\Misc\ZOvTra01.wav`, SoundID 43;
    `missionkit.overlord_drop`, check 69 `transport_spawn`).
  - Keep scripted attack waves and standing road guards on a dedicated computer player without AI (`SCRIPT_PLAYER:`),
    separate from Town/Attack AI players (`TMEx`/`ZMEx`/`PMEx`), so the AI does not hijack them (check 70 `script_player_ai`).
  - Bunkers meant to be manned need `Run AI Script At Location` `'EnBk'` (`Enter Closest Bunker`, `missionkit.load_bunker`),
    not infantry standing beside them (check 72 `bunker_occupancy`).
  - Do not leave computer ground units stranded on unramped plateaus/cliffs with no ground path from the player (`ISOLATED_UNIT_OK`,
    check 73 `isolated_units`); note on Ice (`ice.cv5` without `.vf4`), non-ramp 4x4 cliff cave doodads (`did=8`) must be
    excluded by `rampctx` so cliff walls do not look walkable.
- **C19 A trigger test that cannot see the engine's lobby proves nothing.**
  - Cold Reactor v3 passed every simulated test, yet two of three Ursadons and the feral brood never existed in game:
    their players had no start location, so the UMS lobby closed their slots. The simulator created every pre-placed
    unit. When a mechanic "does nothing" in game, check first whether its player exists (check 76 `player_slots`).
  - Test timers with their Preserve/Wait semantics: the staged spawn of a preserved larva timer fired once only, and
    only a replay that re-arms preserved triggers showed it.
  - Never put reaction mechanics on a player that also owns staged wave spawns: their Waits block the whole list.
  - Every ScmDraft import gets the black-tile check; repair only the null tiles and report their coordinates.

## Design coherence lesson
Technical checks can pass while a mission still feels incoherent: stacked resources or buildings, enemy air or cloaked units with no reachable counter, unexplained invulnerable targets, long silent waits after objective completion, and unexamined choices or non-obvious mechanics. Checks 77-79 (`check_colocated`, `check_enemy_answers`, `check_gates_and_pauses`), design brief lines (`SYSTEM_VALUE`, `RESCUE_BUDGET`, `CHOICE_INTEGRITY`, `MAIN_BASE_RESERVE`), and self-review Q15-Q18 enforce these before delivery.

## Campaign variety and defeat lessons
- **A defeat condition must never be true at mission start.** A countdown sits at 0 until it is set; setting it
  at the end of the opening dialogue made an unguarded countdown-zero defeat fire during the opening, with the
  reason swallowed by the transmission. Initialise in the first trigger or guard with a switch, and show the
  reason with a reading wait before Defeat (check 66).
- **Monotony is a defect, not a style.** Always starting bottom-left, repeating the same landmark motif and the
  same main-building defeat made chapters interchangeable. Declare START_POSITION, MISSION_HOOK and
  DEFEAT_CONDITION and vary all three (check 47); obvious conditions are not written as objectives.
- **Briefing objectives are not a specification.** The game already labels the objective box; a repeated
  heading plus place-name and hero-name lists overflow it. State the action, the target type and the count.
- **Allies share vision, including allied enemies**, and **tech locks follow the tier order**: locking a
  lower-tier unit while higher-tier tech is open reads as a bug unless justified and briefed (checks 35, 54).
