# AGENTS.md - start here

**Asked to set up BroodSkillForge?** If the user asks you to set up or install this repository (or this is your first session with it), first follow every step in [`START_PROMPT.md`](START_PROMPT.md), section "Full setup instructions", in order, and report back when done. The setup asks for the installation mode (complete or specific) and records the choices in `feedback/forge-install.json` (`docs/install-options.md`); respect them.

You are an AI agent (Cursor, Claude Code, Codex, Copilot, Gemini, ...) using BroodSkillForge to build StarCraft: Brood
War content. For a short copy-paste setup prompt for a new agent (it points to the full setup steps in the same file), see [`START_PROMPT.md`](START_PROMPT.md). This file is the single entry point; `CLAUDE.md`, `GEMINI.md`,
`.cursor/rules/broodskillforge.mdc` and `.github/copilot-instructions.md` only point here. Open the **repository root**
as your workspace (agents read this file from the workspace root), and run every tool from the repository root.

## Changing this repository (mandatory for every agent, including those with push rights)
Every agent changing rules, checks, tools or docs must load and follow `skills/skillforge-updates/SKILL.md` before changing anything.

## Forge info command
When the user writes `#broodskillforgeinfo`, answer with the capability overview (✅ mature / 🟡 basics only / ⏳ planned) in [`docs/forge-info.md`](docs/forge-info.md). Show only the installed parts and options recorded in `feedback/forge-install.json` (all, if the file is missing).

## Mandatory for every map, mission or campaign
0. **Check for forge updates:** skip this step if `feedback/forge-install.json` has `"auto_updates": false`. Otherwise, at the start of every session and before each new map, mission or campaign task, run
   `git pull --ff-only` (or `git fetch` and fast-forward) in the repository root. If anything changed, read the new
   `CHANGELOG.md` entries and re-read any changed rules or docs before continuing; re-run setup/preflight if
   `DEPENDENCIES.md` changed. Never discard local user work — if uncommitted or local changes block the pull, stop and
   tell the user.
1. **Read before you build:** this file, `docs/lessons.md` (how agents got maps wrong before), `docs/bw-mission-rules.md`
   (rule index: which rules a check enforces and which are judgement), `docs/quality-bar.md`
   (what delivery quality means and what the tools cannot judge), `docs/rules/` (every rule with why and how to verify; table: `docs/rules/traceability.md`), `docs/checklists/pre-build.md` and, before delivery, `docs/checklists/pre-delivery.md`; `docs/quality-system.md` explains the gate, then the guides for your task below.
2. **Plan before you build:** campaign outline, then a design note from `templates/Design_Note_template.md` next to
   the map (`Design_Note_<map>.md`), with every line the template marks as required. The design note is part of
   the delivery.
3. **Build with the repository's builders** (`tools/lib/bw/sclib.py` + `missionkit.py`). The examples show the
   pipeline only; your mission needs its own terrain, scenes, enemies, story and code, as rich as the plan
   (`docs/quality-bar.md`).
4. **Gate** (needs the self-review of step 6): `python3 tools/deliver.py output/<map>.scx` runs every check, the design-note completeness test and the
   quality metrics (`tools/bw/quality_metrics.py`), and packs `output/delivery/<map>_delivery.zip` only when all pass.
   **Deliver only that ZIP.** If the gate refuses, fix the map and run it again. Never deliver around the gate, never
   call a FAIL "known" or "existing", never edit a check to make your map pass, never copy the examples'
   `QUALITY_BAND_OK:` line.
   For every new map, including ranked maps, complete the build verification records in `docs/bw-build-quality.md`:
   inspect the exact final file and review every warning. Evidence is the static checks on the final file
   and the trigger simulation (see `docs/bw-build-quality.md`).
5. **Play the opening:** `python3 tools/bw/opening_review.py output/<map>.scx --timeline` replays the first minutes
   in the trigger simulator with nobody moving and lists what fires when. Read it as the player: no enemies inside
   the start base at second 0, no rescuable beside hostile guards, no quest that is already done before it is
   announced, a sensible order of objectives, dialogue and waves. The gate runs it and packs `OPENING_REVIEW.txt`.
6. **Self-review:** fill `templates/Self_Review_template.md` as `Self_Review_<map>.md` next to the map: what the player
   sees at second 0, the cheapest path to every objective with every ability the player has, what happens after
   victory and defeat, every difficulty, each scripted mechanic per instance, softlocks, exceptions, what was not
   tested in game. Concrete names, places and times of this map; `tools/deliver.py` refuses a missing, unanswered,
   placeholder, generic or copied self-review.
7. **Independent review (recommended):** let a fresh agent that has not seen your work review the map with
   `docs/review-prompt.md` (checks, simulation and a manual player-view analysis; ranked faults, gaming signs, tool
   gaps). Fix what it finds before delivery.
8. **Report honestly:** say what was tested only statically or in simulation and what was not tested in-game.
9. **Feedback goes into the repository** (see "Feedback" below), not only into your own memory.
10. **Provenance record (`docs/provenance.md`):** before you build, log every user prompt that changes a map or
   campaign: `python3 tools/provenance.py add-prompt --map <map> --agent "<Cursor|Grok Bot|Claude Code|Codex|Dots|other:NAME>"
   --agent-version <v> --model <model> --model-version <v> --text-file <prompt.txt>` (`--campaign <folder>` for a
   prompt about a whole campaign folder, `--redact` when a prompt holds personal data). Before changing a map the user
   may have edited in an editor, run `python3 tools/provenance.py check <map> --record` and tell the user that a
   rebuild replaces their editor changes (a backup is kept next to the map). Maps not written by `sclib.Map.save` get
   `python3 tools/provenance.py stamp <map>`. Never switch the record off (`VIBEFORGE_PROVENANCE=0`) for a delivered map.
   Log the agent and model you really are; if you do not know a version, write `unknown`, never a guess.

11. **User-edited maps (ScmDraft) - intake:** import them with `scximport.load_scx` (repairs black/null terrain tiles
   automatically and syncs TILE; the repaired coordinates are in `m.black_fix`; report them). Check or repair a map by
   hand with `python3 tools/bw/check_black_tiles.py MAP` and `python3 tools/bw/fix_black_tiles.py MAP --out FIXED --png
   before_after.png` (changes only the null tiles, never neighbours, units or doodads). Black tiles FAIL the predelivery
   check (74) and `tools/deliver.py` refuses them in both mission and ranked mode. Keep the user's own layout faults as
   documented exemptions (`<map>.doodad_ok.json`, `<map>.mineral_layout_ok.json`), never by moving their content.
12. **Every used player slot P1-P8 needs a start location and OWNR human/computer** (check 76): otherwise BW never
   creates that player's units and never runs its triggers in a Use Map Settings game. Create Unit cannot create units
   for P9-P12. Mineral fields mix Type 1/2/3 (176/177/178) with the same amounts (`Map.save` mixes them; check 75).

## Before acting on any request (mandatory)
**Before any action, clarify an ambiguous request (GEN-CLARIFY-REFERENT-SCOPE):** if it is unclear which variant, map, mission, sketch, build, file or scope the user means, ask one focused question naming the plausible options, plus "your choice" where delegation is appropriate, and wait; record the answer as CLARIFIED_SCOPE. Decide ordinary design details yourself. **Before building a new map or mission, offer a sketch (GEN-SKETCH-OFFER):** sketch first for approval, build directly, or "your choice". Record SKETCH_CHOICE; proceed without a sketch when the user declines or chooses direct build, and decide from layout risk without asking again when the user delegates. See docs/decision-logic.md, section 2.

## Idea feasibility briefing (every area)
Whenever the user proposes an idea or approach (for example a new mission mechanic, a changed unit setting, or any terrain, trigger, briefing, sound, UI, campaign or tooling idea), **before building** tell the user plainly what the target game and its editor can and cannot do for it: hard limits, what works, what works only partly and with which trade-offs, and realistic alternatives. Then let the user choose. Rule and known-limits pointers: `GEN-IDEA-FEASIBILITY-BRIEFING` in `docs/rules/general.md`.

## Research before building an unfamiliar aspect
Before working in an area the agent has not done before (for example briefing portraits and voice wiring, a new file format, a funmap genre), first research how it is done correctly (stock game files and data, editor and format docs, community references, concrete values), design an own measurable comparison against the reference, and write the findings down as rules and checks before or while building; only then build, and state what is still untested. Rule: `GEN-RESEARCH-BEFORE-BUILDING` in `docs/rules/general.md`.

## Skills, decisions, workflows, examples
- **Skills** (`skills/`, index `skills/README.md`): bw-campaign-maps, bw-map-design, bw-ranked-maps, bw-quality-gate, bw-feedback-and-learning, skillforge-updates. Each `SKILL.md` says when to use it and points to the guides, rules and checks. They orient you; this file stays authoritative.
- **Decision logic** (`docs/decision-logic.md`): which rule wins, ask or proceed, chapter choice, difficulty and power budget, layout choices, rebuild vs fix the library, when a FAIL blocks, what counts as proof.
- **Workflows** (`docs/workflows.md`): new campaign or mission, fixing a bug, learning mode, ranked map, the test-map loop with the user's replays and logs.
- **Tools** (`docs/tools-overview.md`, generated; `tools/README.md`) and the **knowledge base index** (`docs/README.md`).
- **Examples** (`examples/good-vs-bad/`): real failure cases with the correct pattern and the check that catches each, plus the good examples.
  **Examples are for learning, never for copying.** Never copy layout, terrain, story, names, numbers or triggers from any example
  or case, good or bad; take the principle only. Accidentally reusing a few general ideas is fine. Good examples must stay good:
  when one is found to be bad (user feedback or a new check fails on it), move it to the bad examples with the reason and replace
  it with a better one. After every new rule or check run `python3 tools/selftest_examples.py`; it re-checks every good example
  against the current checks.

## Never
- Never deliver an existing map as your result: old test maps, other agents' files, maps found anywhere on the
  machine, or a repository example. Build from scratch with the builders. The gate refuses test-map titles
  ('Chapter Test', 'Trigger Test', 'Test Map', the old 'ModSkillForge' name), `EXAMPLE:` titles and maps whose
  provenance record has no build.
- Never game a check: no exception line (`*_OK:`, `INCOME_OK`) without a concrete reason, no copied triggers or
  waves to lift a metric, no dummy actions (e.g. ordering the player's own units) to satisfy a pattern. If a check
  is wrong, fix the check with a fixture and say so (`docs/lessons.md` C9).
- Never touch the user's PC or game without explicit permission. Before building content with new or changed units,
  heroes, buildings or abilities, ask how it gets tested (README "Ask the user how new content gets tested").
- Never deliver with a FAIL, and never hide one: say what failed, what was not tested in-game, and why.
- Never silently downgrade: if a required tool or data set is missing (isomtool, tileset files, edge-tts, ffmpeg),
  install it yourself (`DEPENDENCIES.md`, `external/README.md`, `docs/bw-terrain-setup.md`), and ask the user only if something is truly impossible without them (for example Blizzard tileset files that have no public standalone download, or a login). A
  fresh clone has none of them, and `tools/deliver.py` stops first. No rectangle-plateau terrain, no text-only
  missions as a fallback.
- Never commit Blizzard game files (tileset files, extracted assets) or generated maps (`output/` is git-ignored).

## Campaign mission (fixed workflow, in this order)
A request for "a mission", "a random mission" or "a map with a story" is a campaign mission.
1. **Campaign outline first.** Even a single mission gets a short chapter outline (where it sits, what came before and
   after). Pick patterns from `docs/campaign-design-catalog.md`.
2. **Design note** from `templates/Design_Note_template.md` (worked example: `templates/Design_Note_example_bw_mission.md`):
   story, objectives, `TARGET_DURATION:` (Normal length, Easy/Hard, and a time budget per objective), `REWARD_WHY:` per
   reward, map, flow, briefing and voice, `## Characters`. For every main and side objective write `OBJECTIVE_PATHS:`
   with the real path length, travel time, threats or waves, and why it is a challenge (and `ESCORT_ROUTE:` as well when
   there is an escort).
3. **Trace every path before building, against the planned duration.** Pathfind start to each target, a rescue there
   and back, and every attack wave to the player base (`tools/bw/path_tool.py`). Encounters scale with each objective's
   budget (about one per 1-2 minutes, and at least two on a rescue, reach or escort route). Survive/hold waves arrive
   about every 60-120 s from more than one direction. If the walk+fight estimate is below about a third of the budget,
   or the main objective can be finished before the first wave or path encounter, redesign the map or cut the declared
   duration. Draw the paths on the routes PNG. The checkers fail a missing TARGET_DURATION, a budget the path cannot
   fill, and a weak survive setup (`docs/bw-campaign-design.md`, predelivery check 51).
3a. **Shortcuts, pressure, tech per chapter.** Think through what the player's own units, buildings and abilities can
   do against each objective (lift a Barracks to the target, fly, drop, recall, cloak) and block or accept each vector
   (`OBJECTIVE_SHORTCUTS:` / `SHORTCUT_OK:`). Give attacks at least two independent sources, so killing one nearby base
   that is not the objective never ends all pressure (`PRESSURE_SINGLE_OK:` only by design). Restrict the tech tree to
   the chapter (`missionkit.tech_level`, `TECH_LEVEL:` line). Predelivery checks 52-54.
3b. **Map content, waves and scenes (`docs/bw-mission-rules.md`).** Keep pressure until the mission can
   end (check 62); give every wave a visible source and name it (`WAVE_SOURCE:`; waves beside a nest stop when it
   dies; check 58); guards the player can walk around are no encounter (`missionkit.route_guard` on open ground,
   check 51); remove every Map Revealer with 'Remove Unit', never '... At Location' (check 61); few pauses; a portrait
   that fits each speaker (`Gender:` / `Unit:`, check 65); each area its own doodad mix, wrecks only with a reason, and
   something to find in most areas (`missionkit.find_site`; checks 63-64); a base-loss defeat armed after the first
   building (check 66); bases built for this map (check 67). Keep transport spawns bound to their transport (`Move Location` + `Play WAV`, `missionkit.overlord_drop`, check 69);
   separate Town AI players from no-AI script/guard players (`SCRIPT_PLAYER:`, check 70); give handed-over bases
   minerals within 12 tiles (`TAKEOVER_BARE_OK`, check 71); load manned bunkers with `EnBk` (`missionkit.load_bunker`,
   check 72); never strand computer ground units on unramped plateaus (`ISOLATED_UNIT_OK`, check 73). The self-review
   answers Q1-Q14 (reward weight vs effort in Q14) and must match the check data (check 68); never add content to reach a metric.
4. **Build on an example (structure only):** pick one of the BW example missions (`docs/bw-example-missions.md`:
   `tools/bw/example_mission.py` and `tools/bw/examples/`, every complexity level and mission type) and copy its
   STRUCTURE only: the build pipeline, the design-note sections and the trigger, voice and check conventions. Never copy
   its mission design (objective, map layout, start setup, enemy, story, rewards): every mission invents its own, uses a
   different example than the previous mission, and neighbouring missions follow the mission-type variety rule. They use
   `tools/lib/bw/sclib.py` and `tools/lib/bw/missionkit.py`. Read `docs/bw-campaign-design.md` and
   `docs/bw-map-design.md` first (terrain needs isomtool + tileset files: `docs/bw-terrain-setup.md`).
5. **Briefing** with speaking portraits, objectives and voiced lines (`Cast.brief` / `m.B`, `b_portrait`, `b_trans`).
6. **Every story line voiced:** edge-tts WAVs embedded in the map, in-mission lines as Transmissions, VO markup on every
   line (`docs/voice-delivery-markup.md`); Display Text only for status lines.
7. **Rewards make sense in the story:** the reward is what the objective yields in the story (freed prisoners join, a
   captured depot gives its resources, a saved scientist unlocks tech), with an in-world source the player sees
   (`REWARD_WHY:`). Side objectives vary (rescue, capture, protect, reach or hold, escort, ally, secret, or none); at
   most one destroy side objective per mission, never destroy side objectives in two neighbouring missions
   (`SIDE_OBJECTIVE:` lines). Destroy targets that can morph (Hatchery -> Lair -> Hive, Creep Colony, Spire) count the
   whole chain: `m.target_gone` / `m.target_stands` + `m.T_each` (`docs/bw-campaign-design.md`).
8. **Checks:** `python3 tools/bw/predelivery_check.py output/<map>.scx` (includes the story/briefing/voice checks,
   `check_map_design_bw.py`, cliff shape and rewards, the opening review, wave variety and the anti-gaming
   check), plus the placement check and trigger simulation (`tools/bw/placecheck.py`, `tools/bw/trigsim.py`; the
   example script runs all of them).
8b. **Opening review:** `python3 tools/bw/opening_review.py output/<map>.scx --timeline` (mandatory step 5 above).
8a. **Quality band:** `python3 tools/bw/quality_metrics.py output/<map>.scx` compares terrain, doodads, ramps,
   triggers, transmissions, briefing voice, spawns and orders with the reference band (`docs/quality-bar.md`). Four or
   more rows below the band refuse the map unless the design note explains why (`QUALITY_BAND_OK:`).
9. **Gate and deliver:** `python3 tools/deliver.py output/<map>.scx` (runs the predelivery check, the quality
   metrics and the design-note test, packs the map, design note, voice script, minimap and routes PNG). Deliver only its ZIP; say what was not
   tested in-game.

## Ranked / melee maps
`docs/bw-ranked-maps.md`, examples in `tools/ranked/bw/`, check `python3 tools/bw/check_ranked_bw.py MAP.scx`.
Gate: `python3 tools/deliver.py MAP --ranked`.

## Feedback (keep the quality in the repository)
The rules in this repository exist because a human playtester rejected earlier maps. Quality only carries over to the
next agent if it is written down here. When the user gives design or playtest feedback, in the same turn and
without being asked:
1. Game rule -> the fitting guide (`docs/bw-*.md`, catalogue).
2. Working mistake (how the agent worked) -> `docs/lessons.md`.
3. Measurable property -> a check (with a known-bad and a known-good fixture) wired into `predelivery_check.py`, and a design-note
   line in `templates/Design_Note_template.md` if the check reads one.
4. If an example mission breaks the new rule, fix the example too: examples get copied.
5. Re-check the good examples (`python3 tools/selftest_examples.py`): a good example that the new rule or check fails moves to the bad examples with the reason and is replaced.
6. Run `python3 tools/selftest_agent_setup.py` and the selftests; commit in English.
Keep `AGENTS.md` the only full instruction file; pointer files stay pointers.

## Error feedback loop (mandatory when an error occurred)
Whenever any check failed or the player reported an error (for example, an editor compile error or a map that fails to start), handle the feedback step **right after the error is fixed** (while the benefit is concrete). See `docs/feedback-loop.md` and `docs/feedback-report.schema.json`.
1. Write one structured JSON report per finding into `feedback/inbox/` (git-ignored):
   `python3 tools/feedback/report.py add --check-id <id-or-player-report> --severity <map-does-not-start|blocker|error|warn> --message "<msg>" --root-cause "<cause>" --fix "<fix>" --pattern "<generic sentence>"`
   (Check runners also support opt-in emission: `python3 tools/bw/predelivery_check.py output/<map>.scx --emit-reports`.)
2. Sanitize and review the exact text that would leave the workspace with `tools/feedback/sanitize.py` / `python3 tools/feedback/report.py show <report.json>`.
3. Read `feedback/consent.json` (`python3 tools/feedback/report.py consent`).
   - If `no`: keep reports local only and do not submit.
   - If `ask` or `unset`: show the user the exact sanitized report text and ask with this fixed template (no dark patterns, honest wording):
     ```text
     An error occurred in this session (<short error label>). It cost roughly <time/effort> to diagnose and fix.
     With your report, the next user of BroodSkillForge can get an automatic check or warning before hitting it.

     Exact report that would be sent (sanitized — no maps, paths, usernames, emails, or game data):
     ---
     <exact output of report.py show>
     ---

     May I submit this sanitized report as a GitHub issue to Sasbe93/BroodSkillForge?
     - Yes (recommended) — submit this report now
     - No — keep it local only
     - Always allow — submit sanitized reports automatically in future sessions (saved in feedback/consent.json; you can change it any time)

     Optional: share a GitHub username if you want credit in CHANGELOG.md when this becomes a fix.
     ```
   - If `always`, or the user answered Yes / Always allow: check open issues first so nothing is filed twice — `python3 tools/feedback/submit.py <report.json>` does this automatically (exact signature match posts a sanitized occurrence comment on the existing open issue instead of creating a duplicate; similar open issues pause and require `--comment-on <N>` or `--distinct "<one-line reason>"`; add `--approved-once` for a single Yes; if `gh` is unavailable it prints a prefilled URL or comment text). If the user chose Always allow, save it with `python3 tools/feedback/report.py consent --set always`.
4. **Never submit without consent.** Never bypass sanitization.
5. **A session report is not complete** until this step is done (or it explicitly notes that no errors occurred).

### Feedback quality & anti-poisoning rules (required before submitting)
Only submit **genuinely considered** error or playtest feedback:
- **General rule first**: every feedback item states the general rule (defect class, scope, correct behaviour) with the observed case only as an example; title and body are not limited to the example. Check neighbouring variants (other races/factions, unit/building types, mission types, same pattern in other systems) and name them (`--general-rule`, `--neighbouring-variants`); generalize a too-specific open issue instead of filing a second narrow one.
- **Concrete evidence & rationale**: include `--evidence` (what was observed, where, reproducible symptom or check output), `--rationale` (why this is a real defect/lesson rather than personal taste or a one-map quirk), and `--scope` (which mission types/contexts it applies to).
- **Preserve mission variety (no "Schema F")**: missions must stay varied (escort, defense, timed, stealth/installation, base building, commando/no-base, survival, and assault). Never propose one-template-fits-all rules or ban legitimate mission styles; deliberate design exceptions justified in a Design Note are legitimate.
- **No check weakening or harmful gameplay changes**: never submit feedback asking to remove/weaken checks, lower thresholds, downgrade `FAIL` to `WARN`, or trivialize difficulty. `tools/feedback/triage_check.py` screens reports locally before `submit.py` runs.

## Playtest quality feedback (only after the user played a map)
**Never ask if the user did not say they played or tested a map.** Only after a playthrough reported by the user, capture generic design lessons (fun, too hard/easy, confusing, broken, pacing, balance — e.g. "first wave arrived before the player could build defenses"), never map names, story, or personal data.
1. Write a sanitized report: `python3 tools/feedback/report.py add --report-type playtest-feedback --category <fun|difficulty|pacing|balance|clarity|broken|other> --severity <map-does-not-start|blocker|error|warn> --message "<summary>" --pattern "<generic design lesson>"` (review exact text with `report.py show`).
2. Check `playtest_consent` in `feedback/consent.json` (kept separate from error-report `consent`). If `no`, keep local only. If `ask` or `unset`, show the exact sanitized report and ask with this fixed template:
   ```text
   Thanks for playtesting. With your sanitized feedback, the next map built with BroodSkillForge can avoid this issue or keep what worked.
   Exact report that would be sent (sanitized — no map names, story, personal data, paths, or game files):
   ---
   <exact output of report.py show>
   ---
   May I submit this as a `quality-feedback` GitHub issue to Sasbe93/BroodSkillForge?
   - Yes (recommended) — submit this report now
   - No — keep it local only
   - Always allow — save `playtest_consent: "always"` in feedback/consent.json (reversible any time)
   Optional: share a GitHub username for CHANGELOG.md credit.
   ```
3. If `always`, or user answered Yes / Always allow, run `python3 tools/feedback/submit.py <report.json>` (`--approved-once` for a single Yes; save Always allow via `report.py consent --scope playtest --set always`). It checks open `quality-feedback` issues first and comments on an existing match (`--comment-on <N>`) instead of filing duplicates (or requires `--distinct "<reason>"` if similar candidates exist). **Never submit without consent.**
