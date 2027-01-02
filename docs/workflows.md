# Workflows

Step-by-step workflows for BroodSkillForge. `AGENTS.md` is the mandatory entry point and wins on any difference; decisions inside a
step are in `docs/decision-logic.md`; the tools are listed in `docs/tools-overview.md`.

> **Examples are for learning, never for copying.** No workflow step permits copying layout, terrain, story, names, numbers
> or triggers from an example mission, design note or good/bad case.

## Before every workflow (mandatory)
**Before any action, clarify an ambiguous request (GEN-CLARIFY-REFERENT-SCOPE):** if it is unclear which variant, map, mission, sketch, build, file or scope the user means, ask one focused question naming the plausible options, plus "your choice" where delegation is appropriate, and wait; record the answer as CLARIFIED_SCOPE. Decide ordinary design details yourself. **Before building a new map or mission, offer a sketch (GEN-SKETCH-OFFER):** sketch first for approval, build directly, or "your choice". Record SKETCH_CHOICE; proceed without a sketch when the user declines or chooses direct build, and decide from layout risk without asking again when the user delegates.

## 1. New campaign or mission (outline -> random chapter -> design note -> build -> gate -> deliver)
1. **Read first:** `AGENTS.md`, `docs/lessons.md`, `docs/bw-mission-rules.md`, `docs/quality-bar.md`, `docs/rules/`, `docs/checklists/pre-build.md`.
2. **Log the prompt** in the provenance record (`python3 tools/provenance.py add-prompt ...`, `docs/provenance.md`).
3. **Campaign outline for the WHOLE campaign:** story arc, tone, characters, chapter list, what changes between chapters
   (race, tileset, start setup, mission type). Use the catalogue (`docs/campaign-design-catalog.md`) as inspiration only.
4. **Choose the chapter:** a random chapter of the outline when a random mission was requested (roll a die), otherwise the
   chapter the user named.
5. **Design note** from `templates/Design_Note_template.md` next to the map: every line the template marks as required
   (`TARGET_DURATION:`, `OBJECTIVE_PATHS:`, `POWER_BUDGET:`, `FIRST_CONTACT:`, `VARIETY:`, `TECH_LEVEL:`, `REWARD_WHY:`,
   `## Characters`, ...). Decide design details yourself; do not hand the user a menu.
6. **Trace before you build:** paths against the planned duration, shortcuts the player's own means allow, pressure from two
   sources, tech per chapter (`docs/decision-logic.md` section 4).
7. **Build.** Build with `tools/lib/bw/sclib.py` and `tools/lib/bw/missionkit.py` (isomtool and tileset files: `docs/bw-terrain-setup.md`). Copy only the STRUCTURE of an example (`docs/bw-example-missions.md`), never its design.
8. **Voice every story line** (`docs/voice-delivery-markup.md`) and keep dialogue sequential.
9. **Checks:** `python3 tools/bw/predelivery_check.py output/<map>.scx`, `python3 tools/bw/placecheck.py`, `python3 tools/bw/trigsim.py`, then `python3 tools/bw/quality_metrics.py output/<map>.scx`.
10. **Play the opening:** `python3 tools/bw/opening_review.py output/<map>.scx --timeline`; read it as the player.
11. **Self-review:** `templates/Self_Review_template.md` as `Self_Review_<map>.md`, concrete to this map.
    Before the gate, complete `docs/bw-build-quality.md`: inspect the final file and resolve warnings.
12. **Gate:** `python3 tools/deliver.py output/<map>.scx`; deliver only its ZIP, with the map, the design note and a
    top-down preview rendered from the real map data. Before delivery, render and review every key-location crop
    with bwmapimage (BW-KEY-LOCATION-VISUAL-REVIEW; `docs/bw-terrain-render.md`). Deliver each finished and checked map as soon as it is done.
13. **Report honestly:** what was checked statically, in simulation, and what was not tested in the game.
14. **Progress:** during longer campaign work, report progress regularly (done, in progress, next).

## 2. Fixing a bug the user asked you to fix
1. Confirm which map is meant (ask if ambiguous). Fix scope = exactly what was marked.
2. Maps edited in ScmDraft: import with `scximport.load_scx`, run `python3 tools/provenance.py check MAP --record` first; a rebuild replaces the user's editor changes (a backup is kept next to the map).
3. Log the prompt; reproduce with the test map or simulation; find the root cause.
4. Fix, rebuild under the repository builders, rerun checks, the opening review and the gate.
5. Check the whole class of the bug (other maps, units, triggers); add a check with a known-bad and a known-good fixture if
   the property is measurable; `docs/lessons.md` if it was a working mistake.
6. Deliver the ZIP and say which parts were not tested in the game.

## 3. Learning mode (the user only tells you about a problem)
Triggered by "learning mode", "I only tell you", or any report without a request to change that map.
1. Say what went wrong and why (short). Do NOT rebuild or redeliver that map; the rule applies to future maps.
2. Find the root cause in the generator, helper, check or guide.
3. Fix the library: guide + rule in `docs/rules/` (rule, why, verify, enforcement), a check with fixtures, a lesson if it was a
   working mistake. Check the whole class.
4. **Re-check the good examples:** run `python3 tools/selftest_examples.py`. A good example that no longer passes the new
   rule or check is moved to the bad examples with the reason and replaced by a better good example
   (`examples/good-vs-bad/README.md`).
5. `python3 tools/selftest_agent_setup.py`, the other selftests, `python3 tools/check_rule_traceability.py --write`; commit in English.

## 4. Feedback on any delivered map (default path)
Same as learning mode unless the user asks for that map to be fixed (then section 2). Classification:
game rule -> guide + `docs/rules/`; working mistake -> `docs/lessons.md`; measurable property -> a check. Always finish with
the good-examples re-check (step 4 of section 3).

## 5. Ranked / melee map
1. Read `docs/bw-ranked-maps.md`, then measure the current reference pool; do not guess.
2. Choose the diversity dice (`tools/ranked/bw/dice.py`) so the map differs from earlier ones; build one map at a time with `tools/ranked/bw/` generators.
3. `python3 tools/bw/check_ranked_bw.py MAP.scx`, then look at the top-down preview (symmetry within tolerance, mains and naturals buildable, mineral access, ramps, no large empty areas, opens in ScmDraft 2). Review every key-location crop (BW-KEY-LOCATION-VISUAL-REVIEW) (`docs/bw-terrain-render.md`).
4. `python3 tools/deliver.py MAP --ranked`; deliver only the ZIP.

## 6. Test-map loop with the user's replays, logs and screenshots
1. Run the simulations the repository has: trigger simulation (`tools/bw/trigsim.py`), placement check (`tools/bw/placecheck.py`), opening review, and the real ScmDraft open test where installed (`tools/bw/scmdraft_harness/`).
2. Give the user the map and say exactly what was checked statically or in simulation and what only the game can show.
3. The user plays it locally. The agent never touches the user's PC or game.
4. The user sends back what he saw: replay, screenshots, notes, or the map after editing it in ScmDraft.
5. A map handed back after editing is imported with `scximport.load_scx` (repairs black tiles, reports the coordinates), checked with `python3 tools/bw/check_black_tiles.py MAP`, and his layout, tech and locations stay exactly as he set them.
6. Read the findings against the design note and the trigger simulation. State the proof level. Fix root causes in the library, builder or check (learning mode) or in the map (only if the user asked for that map); save new builds under a NEW file name; repeat.

## 7. New or changed content
New or changed units, heroes, buildings or abilities: ask first how the content gets tested (README "Ask the user how new
content gets tested"), review each ability, build, test, then use the content in a mission (`docs/rules/`, guides in `docs/`).

## 8. Keeping the repository current
- A rule given once is written down in the same turn (`AGENTS.md` "Feedback").
- Good examples are kept current: every new rule or check is run over them. When one turns out to be bad (user feedback or a
  new check fails on it) it moves to the bad examples with the reason and a better good example replaces it.
- `python3 tools/gen_tools_overview.py --write` after adding or removing a tool script.
