# Changelog

All notable changes to BroodSkillForge. Versions follow `VERSION`; older history is in `git log`.

## Unreleased

- Tech reasons stay on their declaration line (GEN-TECH-GROWS). Problem: an empty TECH_LEVEL reason could take the next line of the design note as its reason, allowing an unexplained full tech tree. Fix: check_tech_restriction reads each TECH_LEVEL declaration only to the end of its own line; regression tests cover empty, present and Windows-style declarations.

- Classic editor placement and ramp failures (BW-CLASSIC-EDITOR-PLACEMENT, BW-RAMPS-MATCH-THE-TILESET, issue #40). Problem: classic maps could contain forced resource placements on invalid terrain, and auto_ramps silently returned no ramps on tilesets without full-size ramp doodads. Fix: predelivery check 89 rejects invalid classic placements; auto_ramps now raises a tileset-specific error or warns about missing ramps.

- Enemy production audit (BW-PRODUCTION-SOURCE-MATCH, issue #38). Problem: designs could claim pressure units that the listed enemy buildings could not produce or support. Fix: WAVE_SOURCE records the producer, units and tech or a visible trigger source, and predelivery check 90 verifies sketches and saved maps for all three races.

- Clarify ambiguous requests (GEN-CLARIFY-REFERENT-SCOPE, issue #39). Problem: an ambiguous referent or scope could be guessed, applying work to the wrong map, variant or set of items. Fix: workflow and decision documents require one focused question before acting, and delivery checks recorded CLARIFIED_SCOPE entries.

- Optional sketch offer (GEN-SKETCH-OFFER, issue #37). Problem: users were not consistently offered a layout sketch before building. Fix: every new map starts with an offer of a sketch, a direct build or delegation; the choice and any chosen sketch are recorded and checked, while a missing sketch itself never blocks delivery.

- Agent capability limits stated to the user (issue #36). Problem: an agent without reference, generation, viewing or research capability could silently ship a lower-quality substitute, making a forge feature look worse than the forge requires. Fix: `docs/quality-bar.md` requires naming the missing capability, the quality limit and the alternative used, stating it is an agent/environment limitation and not a forge defect, for every feature.

### Removed
- Removed runtime test maps for Brood War: results cannot be collected (maintainer decision). Problem: a runtime test map, whether mandatory or optional, cannot write PASS/FAIL results to a file, so its results cannot be collected by the builder. Fix: the runtime test map rule, the RUNTIME_TEST and RUNTIME_MANUAL design-note fields, their handling in `check_build_quality`, packing of declared test maps, and the related selftests are removed. Static checks and trigger simulation stay the delivery evidence.

- Rules that cannot apply to standard Brood War maps, removed at the maintainer's request. Problem: lessons from other games had been copied in although standard Brood War maps cannot have these problems. Fix: removed "restoring stock size" (BW-RESTORE-ALL-SIZE-FIELDS; standard maps cannot change unit or building size or footprint), "force attacks on friendly targets" (BW-FORCE-ATTACK-FRIENDLY; standard maps cannot change a unit's attack behaviour) and the attack sound records and audio checks (BW-ATTACK-SOUNDS-FIT; attack sounds are fixed per unit type). The check that Mute Unit Speech is followed by Unmute Unit Speech stays as BW-MUTED-SOUND-RESTORED. The runtime test section now describes what standard triggers can observe and show on screen, instead of testing every custom unit and ability or reading logs. The computer AI plan no longer requires a gas timing line, because stock AI scripts decide their own gas timing. Examples that named StarCraft II portrait work were replaced with Brood War examples.

- Runtime test maps are no longer mandatory (BW-RUNTIME-TEST-MAPS-OPTIONAL, replacing BW-RUNTIME-TESTS-CURRENT-DESIGN). Problem: every delivery ZIP had to ship a trigger-based test map, but a Brood War map cannot write its PASS/FAIL results to a log file, so the results could only be read manually in game and produced no collectable evidence. Fix: `check_build_quality` no longer requires a RUNTIME_TEST record and the docs, template, checklists and gate wording present it as optional, only worth shipping when the user explicitly wants to run and report it; a declared test map is still validated and packed, and static checks plus trigger simulation are the builder's evidence.

### Added
- Doodad clusters by design, distinct characters with stakes, usable starting units, varied side objectives and general-rule feedback (BW-DOODAD-MIX-PER-AREA, BW-CHARACTERS-DISTINCT-WITH-STAKES, GEN-MEMORABLE-CHARACTERS, BW-STARTING-UNITS-USABLE, BW-SIDE-OBJECTIVES-VARY, GEN-RESCUE-NOT-DEFAULT, GEN-FEEDBACK-STATES-GENERAL-RULE; issues #31-#35). Problem: dense doodad clusters were scattered as density filler and never judged in an editor view; dialogues all felt the same with indistinct characters and nothing personal at stake; a starting unit could be dead weight locked behind research or a missing merge partner; rescue repeated as the default side objective every chapter; and feedback was written too case-specifically, so fixes covered one instance instead of the defect class. Fix: check 63 gains cluster_filler (large dense cluster on empty ground fails without DOODAD_CLUSTER_WHY in the map's own design note) and the self-review records the editor-view doodad judgement (Q19); check 32 requires character-bible fields (want, fear/flaw, relationship, speech fingerprint, change), a CHAPTER_STAKE line and varied speakers, with the blind-speaker test in self-review Q20; new check 88 (check_starting_units) fails starting dead weight of any kind and warns on a locked core role (STARTING_UNIT_OK for documented delayed usefulness, never counted as combat strength); check 50 fails any side-objective type repeated in consecutive chapters, rescue in most chapters, and a rescue without RESCUE_WHY; feedback reports, issue templates and triage carry general_rule and neighbouring_variants, warning on a missing or case-repeating general rule. Known-bad/known-good fixtures per case in tools/bw/selftest_design_variety.py (runs in CI with the other Brood War selftests); templates, example design notes, checklists and the rule index updated.
- Automatic key-location terrain crops (BW-KEY-LOCATION-VISUAL-REVIEW). Problem: reviewing a map at game screen size required choosing every crop manually, and important bases, ramps or trigger sites could be missed. Fix: `tools/bw/render_terrain.py MAP --key-locations` selects starts, bases, resource clusters, ramps, chokepoints and referenced named trigger locations and writes indexed crops; every crop must be visually reviewed before delivery.
- Optional full-resolution terrain rendering with bwmapimage for visual QA before delivery (BW-DELIVER-FINISHED-MAPS-WITH-PREVIEW, GEN-TOP-DOWN-PREVIEW). Problem: minimap-style previews do not show the actual terrain graphics at game screen size. Fix: `docs/bw-terrain-render.md` documents the external renderer, and `tools/bw/render_terrain.py` writes a full-resolution terrain image and 640×480 crops when it is installed.
- Contributor skill `skills/skillforge-updates/SKILL.md`, required for every agent that changes rules, checks, tools or docs. Problem: the contribution workflow was not available inside the repository. Fix: added the skill and linked it from the agent entry points and the skills index.
- Campaign variety declarations (GEN-VARY-START-POSITION, GEN-VARY-QUEST-STRUCTURE, BW-EACH-MISSION-LOOKS-NEW, BW-DEFEAT-CONDITIONS-FIT-AND-VARY). Problem: missions felt monotonous, with the player almost always starting bottom-left, the same temple-with-neutral-pylon motif, and the same main-building defeat written out as an objective. Fix: design notes declare START_POSITION (sector or clock position with a design reason), MISSION_HOOK and DEFEAT_CONDITION; check 47 (`check_mission_type_variety`, campaign_variety) measures the start sector from the final map, compares sector, motif, hook and defeat type with the previous mission, and fails self-evident main-building objective lines, with reasoned *_REPEAT_OK exemptions. Template, example design notes, checklists and self-review updated.
- CI runs every Brood War selftest in tools/bw after building the example missions.
- Reliable rescues, distinct heroes and clear signals (BW-RESCUE-RELIABLE-JOIN, BW-HERO-COLOUR-BEFORE-AND-AFTER-RESCUE, BW-SIGNALS-DISTINCT-FIXED-EXPLAINED; issue #17). Problem: a visible group could fail to join, heroes could look like normal units, and identical or moving signals confused the player. Fix: `tools/bw/check_rescue_signals.py` (check 84) blocks delivery when a scripted rescue misses part of a group or starts in the wrong place, a hero loses or shares its colour, or a signal is duplicated, unexplained or moved.
- Terrain variant choice (BW-TERRAIN-VARIANT-USER-CHOICE; issue #18). Problem: terrain was generated without offering the user a choice. Fix: the user chooses classic editor placement or free design, and check 85 requires the choice as TERRAIN_VARIANT.
- Restrained dialogue (BW-DIALOGUE-RESTRAINED-AND-IN-CHARACTER; issue #19). Problem: recurring characters reintroduced themselves, and figures narrated trivial events and exact numbers. Fix: check 83, `tools/bw/check_dialogue_restraint.py`, blocks exact durations and counts in character speech.
- Readable buildings and intended transfers (BW-CENTRAL-BUILDINGS-READABLE, BW-TRANSFERS-GIVE-ONLY-INTENDED-REWARDS; issue #20). Problem: a rescue handed over a central building whose purpose was unclear. Fix: check 86 lists transfers and blocks delivery when a transferred building is not named in the design note.
- Defence starting army (BW-DEFENCE-START-ARMY-SIZED-FOR-HOLDING; issue #21). Problem: the starting army of a defence mission could destroy every enemy. Fix: check 87 compares the starting army with the enemy forces and blocks an overwhelming starting army unless the design note justifies it. Checks 85-87 are in `tools/bw/check_playtest_audit.py`.
- Build verification standards (`docs/bw-build-quality.md`): report facts only from the exact saved map and review every warning; exclude variants with known faults; keep approved versions alongside alternatives; ship trigger-based PASS/FAIL test maps for the current design; plan repeated computer attacks, finishing attacks, launches from gather points; restore sound after Mute Unit Speech. `tools/bw/check_build_quality.py` runs in the delivery gate for mission and ranked maps, and `tools/bw/runtime_test.py` creates the test triggers. New maps copied from the design note template enable the full check with `BUILD_QUALITY: required`. Good and bad fixtures in `tools/selftest_build_quality.py`.

### Changed
- Contributor skill: review commits against the requested issue fixes. Problem: a review could accept a push because the related issues were closed and commented, without checking the content of the change. Fix: `skills/skillforge-updates/SKILL.md` now requires comparing every change against the requested fix and acceptance criteria of each issue it closes; changes explicitly requested by the issue are not treated as unauthorized weakening.

- Contributor skill: cross-forge lessons limited to installed forges with write access. Problem: the rule for carrying lessons into other forges did not say that it depends on the other forge being installed in the agent's environment and on the agent having write access there. Fix: the rule applies only to other forges that meet both conditions; in all other forges the agent does nothing, and the engine-fit condition still applies.
- Solved problems must be reported with their solution: both issue templates (`.github/ISSUE_TEMPLATE/forge-lesson.yml`, `quality-feedback.yml`) get a required "Already solved?" dropdown (yes/no); `quality-feedback.yml` also gets "Root cause" and "Solution applied" fields, and the Root cause/Fix applied descriptions say they are required when solved. `tools/feedback/report.py add --solved yes|no` and `tools/feedback/submit.py --solved yes|no` refuse a report marked solved whose root cause or fix is empty; the issue body and occurrence comments show the "Already solved?" line (quality feedback also shows root cause and solution). `docs/feedback-report.schema.json` adds optional `solved` with an `if`/`then` rule requiring non-empty `root_cause` and `fix_applied` when `solved` is true; `triage_check.py` refuses such reports. Rule added to the feedback-and-learning skill and `docs/feedback-loop.md`; known-bad and known-good selftest cases in `tools/feedback/selftest_feedback.py`.

### Fixed
- Side-objective regression fixtures. Problem: valid rescue fixtures still omitted the newly required RESCUE_WHY line, so unrelated cases failed. Fix: the fixtures now include that line, and a separate case confirms that a rescue without it fails; the delivery check is unchanged.
- Doodad id 0 is recognised (BW-ZERO-IDS-ARE-VALID; issue #22). Problem: a truthiness test excluded CV5 doodads with id 0, so an Ice map whose only ramp was doodad 0 failed `bw_ramp_size`, and ranked analysis, terrain previews and doodad metrics also ignored that doodad. Fix: every CV5 group of type 1 is read as a doodad regardless of its id; existing size limits and cliff-decoration exclusions remain. Regression fixtures: `tools/bw/selftest_zero_doodad_ids.py`.
- Briefing objectives (issue #26). Problem: the named-target check ignored case across the whole pattern, so ordinary lowercase text and generic unit or building types could be reported as named targets, and singular names such as Nexus required a count. Fix: only the action verbs are case-insensitive; generic unit types, building types and race names are excluded from the named-target match, while named places still fail. Singular words ending in "ss" or "us" no longer require a count.
- Early defeat conditions (issue #27). Problem: defeat triggers owned by a force containing a human player were not checked, and any switch condition counted as protection. Fix: the check includes every force that contains a human player and ignores forces without one; a countdown guard switch must be set after the countdown or chained from such a switch, and a unit-absence guard must be armed by creating or giving a unit or by a later trigger.
- Inverted tech locks (issue #28). Problem: only middle-tier units locked while top-tier tech was open were reported, and any briefing mention of the locked unit counted as communicating the lock. Fix: early-tier units locked while middle or top tier of the same production chain is open are also reported; the briefing must name the unit together with a word that communicates the lock, in the same sentence.
- Campaign variety (issues #24, #25, #30; vision note: #29). Problem: a previous mission given only as a Markdown design note was skipped, and shared sidecar files such as build_info.json could supply this mission's declarations. Fix: Markdown predecessors are compared by their declared start, mission hook and defeat condition; declarations are read only from Markdown design notes. Example design notes now give concrete start reasons, and the vision rule clarifies that a single-player ALLY_NO_VISION_OK applies to an ally of a human player.

- Dialogue restraint on real maps (check 83). Problem: the check missed speaker lines that start with colour codes, numbers written as words and hyphenated speaker names, flagged Objective lines, and accepted an exemption from another map's design note. Fix: it strips control codes, recognises spelled-out numbers and hyphenated names, ignores status lines, and reads exemptions only from the map's own design note.
- Briefing objectives, defeat guards, allied computer vision and inverted tech locks (BW-BRIEFING-STANDARD, GEN-TIMER-EXPIRY-ACTS, BW-ALLIES-SHARE-VISION, BW-TECH-BY-MISSION). Problem: a briefing repeated the game-provided objectives heading and listed every place and hero by name without target counts; an unguarded countdown-zero defeat fired during the opening because the countdown was set only after the dialogue, with no reason shown; allied enemy players did not share vision; and a late-tech mission locked Shuttles while Carriers were buildable. Fix: check 36 fails repeated headings, overlong/enumerating briefing objectives and plural targets without a count (and `sclib` b_obj strips the heading); check 66 fails countdown/absence defeats that are true before initialisation and defeats without a visible reason and reading wait; check 35 covers allied computer pairs with a documented pair exemption; check 54 fails middle-tier locks while top-tier tech is open unless TECH_LOCK_OK is justified and briefed. Known-bad/known-good fixtures in `tools/bw/selftest_campaign_variety.py` (runs in CI with the other Brood War selftests).
- `check_hero_own_color` (predelivery check 42) now also fails a hero on a rescuable hero-colour player (OWNR=3) whose slot colour equals the human player's colour, and a hero type created by trigger (Create Unit / Create Unit with Properties) for a human player. Both cases previously passed, so a mission whose heroes showed the player colour could be delivered. The exception `HERO_COLOR_SHARED: <hero> :: <reason>` still applies and must be justified in the design note. Regression fixtures in `tools/bw/selftest_feedback_issues.py`; rule text in `docs/rules/bw-triggers-and-objectives.md` (issue #16).

### Added
- Research before building an unfamiliar aspect (`GEN-RESEARCH-BEFORE-BUILDING` in `docs/rules/general.md`, `docs/rules/traceability.md`, `docs/checklists/pre-build.md`, `AGENTS.md`, `skills/README.md`): before working in an area the agent has not done before (examples: briefing portraits and voice wiring, a new file format, a funmap genre), the agent first researches how it is done correctly (equivalent stock game files and data, editor and format docs, community references, concrete values such as field names, defaults, sizes and aspect ratios), designs its own way to compare against the reference and to learn the aspect properly (field-by-field diffs against stock files, renders at the real in-game size and aspect next to the stock asset, measurable thresholds, selftests on real loaded files rather than mocks), writes the findings down as rules and checks before or while building, and only then builds, without assuming unverified engine behaviour and stating what is still untested. Manual review; no check added or changed.
- Idea feasibility briefing (`GEN-IDEA-FEASIBILITY-BRIEFING` in `docs/rules/general.md`, `docs/rules/traceability.md`, `docs/checklists/pre-build.md`, `AGENTS.md`, `skills/README.md`): whenever the user proposes an idea or approach, in any area of the forge, the agent tells the user before building what the target game and its editor can and cannot do for that idea (hard limits, what works, what works only partly and with which trade-offs, realistic alternatives) and lets the user choose. A short per-game "Known limits" pointer list links the existing docs. Manual review; no check added or changed.
- Tech tree layout skill with QA checklist: new `skills/bw-tech-tree-layout/SKILL.md` (tiers by real requirement depth, half tiers, row discipline, research and upgrade placement, badges and Terran add-ons, visible requirements, OR alternatives, edge bundling, Zerg larva production, self-review checklist); listed in `skills/README.md`.
- Installation mode choice (`START_PROMPT.md`, new `docs/install-options.md`, `AGENTS.md`): at setup the agent asks for a complete or a specific installation. A specific installation asks which parts (AI-assisted and/or Creative), whether to install the Tech-Tree-Maker, TTS voice generation, auto-test maps, feedback opt-in, focus and automatic updates; a complete installation uses the defaults and asks only for download consent. The answers are recorded in the local `feedback/forge-install.json` and respected, including the update check. Forge info (`docs/forge-info.md`): the second part is renamed from "Vibecode" to "Creative"; the Tech-Tree-Maker is mentioned. Listed in `docs/README.md`.
- UMS / fun-map guidance: new `docs/funmap-patterns.md` with optional design patterns per UMS type and technical notes (triggers, death counters, hyper triggers, no custom units, EUD out of scope), drawn from public guides and a community genre list, not play sessions; options, not templates; sources listed. Pointed to from `docs/README.md`, `docs/bw-map-design.md` and `skills/bw-map-design/SKILL.md`.

### Changed
- Former umbrella repository renamed from VibeModForge to ModSkillForge; docs and messages use the new name. Maps and provenance records that carry the old umbrella name are still recognised.
- Repository renamed from VibeBroodForge to BroodSkillForge: repository name, links, the info command (`#broodskillforgeinfo`) and the Cursor rule file (`.cursor/rules/broodskillforge.mdc`). Maps and provenance records built under the old name are still read.

### Added
- Forge info restructured (`docs/forge-info.md`): two clearly separated parts, AI-assisted (you make the creative decisions, the agent helps) first, then Vibecode (the agent itself becomes creative); capabilities that work both ways are listed in both parts, worded to fit each part. Maturity marks unchanged.
- Forge info command (`docs/forge-info.md`, `AGENTS.md`, `START_PROMPT.md`, `README.md`): `#broodskillforgeinfo` shows a rough capability overview of BroodSkillForge (✅ mature / 🟡 basics only / ⏳ planned); first setup tells the user about this command and shows the forge's skill list at the end of the setup report.

### Fixed
- Twilight ramp and cliff seam false positives (issue #14): added `data/bw/ramp_context_twilight.json` (ring-context table derived from Blizzard Twilight campaign maps for 8x7 temple ramps `154`/`155`/`161`/`162`, 6x4 dirt ramps `0`/`1`, and 4x4 temple cliffs `156`/`157`/`163`/`164`), updated `rampctx.is_ramp` so 6x4 ramps stay classified as ramps, added `1220` (`154`/`155`) to `missionkit.RAMP_SN[7]`, and expanded `tools/bw/selftest_rampctx.py` with positive and negative Twilight fixtures (valid placements pass; flat-ground, wrong-orientation, and wrong-ground non-context seams still FAIL).

### Added
- Update checks & GitHub discoverability (`README.md`, `AGENTS.md`, `START_PROMPT.md`): added a mandatory session/task update check rule (`git pull --ff-only`, read new `CHANGELOG.md` entries and changed rules/docs, re-run setup/preflight if `DEPENDENCIES.md` changed, never discard local user work) and updated the README introduction to position the repository clearly as an agentic AI toolkit / AI framework for modding.
- Feedback quality & anti-poisoning guard (`tools/feedback/triage_check.py`, `docs/feedback-loop.md`, `docs/fix-agent-prompt.md`, `.github/workflows/forge-lesson-triage.yml`, issue/PR templates, `AGENTS.md`): requires considered, context-scoped feedback (`--evidence`, `--rationale`, `--scope`) that preserves mission variety (no "Schema F"), screens locally and in GitHub triage for check-weakening/homogenizing/injection/spam poisoning (`needs-verification`, `suspicious`, withholding `ready-for-fix`), and requires fix agents to treat issue text as untrusted data and reject false or harmful reports.
- Error & playtest quality feedback loop (`docs/feedback-loop.md`, `docs/feedback-report.schema.json`, `tools/feedback/`): structured failure reports in `feedback/inbox/`, sanitizer, consent-gated GitHub issue submission (`submit.py`), diff-based PR guard (`guard_no_weakening.py`), GitHub issue/PR templates and triage/gate workflows, setup-time consent in `START_PROMPT.md`, and mandatory end-of-session consent template in `AGENTS.md`.
- Opt-in `--emit-reports` / `--report-inbox` flags in `tools/bw/predelivery_check.py` without changing pass/fail behavior.
- Check 81 (`tools/bw/check_start_placement.py`): starting supply headroom (`supply_headroom`, updated traceability), pre-placed ground unit clearance (`start_placement`), production building exit clearance (`production_exits`), static ground trigger spawn clearance (`spawn_placement`), opening-dialogue `Pause Game` check (`opening_pause`), and speaking hero survival (`speaker_survival`).
- Check 82 (`tools/bw/check_mission_clarity.py`, WARN): scripted arrival own-side origin (`arrival_origin_side`), concise objectives boxes (`objectives_concise`), adjacent identical DD2 doodad clustering (`adjacent_identical_doodads`), start shared vision revealing distant objectives (`start_vision_reveal`), idle visible hostiles beside start-vision allies (`idle_hostiles_beside_allies`), destructible neutral building HP/death/standing handling (`neutral_building_hp`), unused researchable upgrades/techs (`unused_research`), and escort residual threat floor (`escort_residual_floor`).
- Human-owned pre-placed hero check in `tools/bw/check_hero_own_color.py` (player heroes belong to rescuable `OWNR=3` or declare `HERO_COLOR_SHARED`).
- Per-map design note selection in multi-chapter campaign folders (`tools/bw/design_brief.py`), early-chapter/outline tech progression enforcement (`tools/bw/check_tech_restriction.py`), composite ramp support and tileset generation reporting, and end-to-end setup voice rendering check.
- Regression suite `tools/bw/selftest_feedback_issues.py` covering all feedback issues (#1-#13).

## 0.13.0 - 2026-11-25

Cold Reactor v4 on the user's second ScmDraft edit and the black-tile steering. Rules are listed in
`docs/bw-mission-rules.md` ("Cold Reactor v4 rules").

### Fixed
- **Closed player slots:** maps gave units and triggers to players P1-P8 without a start location, so BW never created
  them (Cold Reactor v3: Ursadons B/C, the feral brood and Rurik). `trigsim` now models open slots (`Sim.active`) and
  Create Unit for P9-P12 creates nothing.
- **Staged spawns of preserved triggers spawned only once:** `sclib` moves enemy Create Unit actions into a staged
  trigger of the spawning player; that trigger now carries Preserve when its source trigger does (timers, e.g. larvae).
- `check_story_delivery` (41 reward reasons): three-letter unit names ('SCV') are matched.
- `check_ranked_bw` check 73: `near_walk` crashed with a TypeError (`r=` argument).
- `predelivery_check` rescue scene: giving a building no longer marks the giver as a captive player.

### Added
- 74 `check_black_tiles.py` (FAIL on null tiles in MTXM/TILE), `fix_black_tiles.py` (repair tool: MTXM/TILE only,
  before/after PNG, JSON report), `tools/lib/bw/blacktiles.py`; `scximport.load_scx` repairs black tiles on intake
  (`m.black_fix`); `tools/deliver.py` refuses black tiles in mission and ranked mode.
- 75 `check_mineral_types.py`; `sclib.mix_mineral_types` (run by `Map.save`, `m.mix_minerals = False` to switch off);
  `sclib.MINERALS = (176, 177, 178)` used by placecheck and missionkit.
- 76 `check_player_slots.py`.
- Exemption files for the user's own placements: `<map>.doodad_ok.json` (doodad seams/peaks),
  `<map>.mineral_layout_ok.json` (check_bw_rules mineral layout).
- `tools/bw/selftest_t1051_checks.py` (fixtures for 74-76 and the staging preserve fix).
- `sclib` edge-tts errors name voice, pitch, rate and text.

## 0.12.0 - 2026-11-25

Playtest and map review of 'Brine Errand' and its self-review. Every rule is listed in
`docs/bw-mission-rules.md` with how it is enforced. Thresholds of the new checks are uncalibrated first guesses.

### Fixed
- **Map Revealers were never removed.** `sclib` removed scene revealers with 'Remove Unit At Location', which never
  affects a Map Revealer (revealers are never inside a location). Scenes now use 'Remove Unit'; predelivery check 28
  accepts only Remove Unit / Kill Unit and names revealers that are removed only 'At Location'.
- `path_tool`: optional objectives ('Optional:' lines) were treated as required; a triggered attack is placed at the
  path point nearest its location, so two attacks no longer merge into one encounter.
- `quality_metrics`: Map Revealers and Scanner Sweeps are no spawns, Wait-0 hyper triggers no actions, and orders that
  cannot move anything no orders.

### Added (checks, run by `tools/bw/predelivery_check.py`)
- 61 `check_scene_camera.py`: reveal_removed, permanent_reveal (`REVEAL_PERMANENT: <location> :: <reason> :: "<line>"`),
  reveal_conflict, spawn_after_reveal (the event camera shows the attack while the revealer stands), pause_frequency
  (at most 4 scheduled pauses, 120 s apart; `PAUSE_OK`).
- 62 `check_pressure_tail.py`: pressure lasts until the victory can fire (`PRESSURE_TAIL_OK`).
- 63 `check_doodad_variety.py`: region_sameness, region_dominant, wreckage_reason (`WRECKAGE_WHY`); data
  `data/bw/doodad_categories.json`.
- 64 `check_points_of_interest.py`: empty_regions, empty_plateaus (`EMPTY_AREA_OK`).
- 65 `check_speaker_fit.py`: portrait unit, unit voice, TTS voice and the character's `Gender:` / `Unit:` agree; no
  worker portrait for a named character; data `data/bw/portrait_voices.json`. Voice scripts list each speaker's voice
  gender.
- 66 `check_base_defeat.py`: a base mission has a base-loss defeat (armed after the first building, never at t=0) or
  `NO_BASE_DEFEAT: <reason>`.
- 67 `check_base_copy.py`: enemy bases are not copied from the examples or earlier outputs (`BASE_COPY_OK`).
- 68 `check_review_claims.py`: self-review claims about pressure, difficulty and guards must match the check data.
- 58 `check_wave_variety.py`: wave clusters (waves differing by one or two units are one group) and growth;
  spawn_visible (every wave spawn has a building, cave/hole doodad, map edge or transport, named in `WAVE_SOURCE:`);
  nest_waves (waves beside an enemy hall stop when it falls; `NEST_WAVES_OK`).
- 51 `check_objective_paths.py`: guard clusters the player can walk around with a detour of at most 20 % are no
  encounter; rescue/reach/escort waves count when they threaten the route (spawn, target or half the walk near it).
- 52 `check_objective_shortcuts.py`: bonus finds without an objective accept `SHORTCUT_OK: <loc> :: bonus :: <reason>`.
- Self-review: Brood War maps answer Q1-Q13 (new Q9 speaker, Q10 permanent reveals, Q11 wave sources, Q12 after the
  last wave, Q13 points of interest; Q2 asks for guard bypass and detour length, Q4 for the difficulty mechanism or an
  honest "one difficulty"). An answer that admits content was added to reach a metric is refused.
- `missionkit`: `route_guard` / `charge_pack` (guards that hold the route on open ground), `path_point`, `find_site` /
  `site_trigger` (points of interest with a payout), `blocking_spot`, `spawn_source_doodad`, and
  `dress(..., dominant_max=0.45)`.
- Tests: `tools/bw/selftest_t1040_checks.py` (synthetic Brine-like fixtures for every new check; optional review-map
  run with `T1039_SCX=<map>`), new fixtures in `tools/selftest_self_review.py`.

### Fixed (Ice ramps & base_copy scope, follow-up from Cold Reactor)
- **Ice ramps rejected by pixel seam limit.** `DOODAD_EDGE_PEAK=15` rejected every Ice ramp (Blizzard's own Ice
  campaign ramps in `EXPTerran01`, `EXPZerg02`, `EXPZerg Bonus`, `EXPProtoss04` measure 47-59), and missing `ice.vf4`
  counted 4x4/2x3 cave/mine entrance cliffs as mini ramps in `bw_ramp_size.py`. Merged `tools/lib/bw/rampctx.py`,
  `data/bw/ramp_context_ice.json`, `seams.py`, `bw_ramp_size.py` and `tools/bw/selftest_rampctx.py`.
- `missionkit.auto_ramps` and `missionkit.spawn_source_doodad` now fall back to `rampctx` automatically; `data/bw/doodad_categories.json` adds Ice mine entrance doodad 8 as a wave source.
- `seams.py`: on Ice, deco doodads whose bright snow border matches cleanly on >= 1/3 (>= 2) edges are not flagged when
  dark rock/rubble artwork crosses another edge (wrong-ground pastes still FAIL).
- `check_base_copy.py`: fixed `candidates()` so it checks `output/`, `examples/`, previous missions of the same series,
  and `--against`, never arbitrary neighbour folders on disk.

### Added & Fixed (Cold Reactor playtest feedback)
- **Checks 69-73 (wired into `tools/bw/predelivery_check.py`):**
  - 69 `check_transport_spawn.py`: transport drop spawns (`WAVE_SOURCE: ... :: transport` or transport+unit triggers)
    must bind the spawn location via `Move Location` (action 38) onto the transport unit (`11`/`42`/`57`/`69`) and play
    an unload WAV (`Play WAV` action 8; `TRANSPORT_SPAWN_OK`).
  - 70 `check_script_player_ai.py`: Town/Attack AI computer players (`TMEx`/`ZMEx`/`PMEx`) must not own scripted
    wave triggers or far (`> 16` tiles) standing guards (`SCRIPT_PLAYER` / `SCRIPT_PLAYER_OK`).
  - 71 `check_takeover_base.py`: handed-over bases (`Give Units` of a town hall or `>= 3` buildings) must have mineral
    fields within 12 tiles (`TAKEOVER_BARE_OK`).
  - 72 `check_bunker_occupancy.py`: manned bunkers must run AI script `EnBk` (`Enter Closest Bunker`; WARN on nearby
    preplaced infantry without `EnBk`, FAIL on garrison claims or tight `Order` onto a bunker; `BUNKER_OK`).
  - 73 `check_isolated_units.py`: flood-fills ground walkability (reusing `walkgrid` + `rampctx` cliff-doodad filtering)
    from the human start; FAILs computer ground units stranded on unramped plateaus (`ISOLATED_UNIT_OK`) and WARNs when
    ranged cliff units threaten a reachable path below.
- **Self-review Q14 (`Reward weight vs effort`):** added Q14 to `tools/lib/self_review.py`, `templates/Self_Review_template.md`,
  `tools/selftest_self_review.py`, and reward-claim cross-checks in `tools/bw/check_review_claims.py` (68). Rewards must
  clearly outweigh effort (`REWARD_SMALL_OK`); equally valid options with no ranking include a larger unit group,
  customised hero variants (e.g. Hero Alan Schezar unit 17, weapons 9/10), tech/upgrades, or a real resource source.
- **Builders:** `sclib.Map.moveloc`, `sclib.Map.wav_ref`, `sclib.Map.sfx`, `sclib.Map.OVERLORD_UNLOAD_WAV`
  (`sound\Misc\ZOvTra01.wav`, SoundID 43), built-in `sound\` exemption in `sclib.validate()`, stagger preservation for
  transport-bound triggers in `sclib.Map.T()`, and `missionkit.overlord_drop()` + `missionkit.load_bunker()`.
- **Examples:** updated 7 example missions (`example_mission.py`, `ex_cinder_run.py`, `ex_ember_pact.py`,
  `ex_hask_hunt.py`, `ex_last_light.py`, `ex_relay_watch.py`, `ex_thorn_road.py`) and their design notes to move
  scripted waves and road guards onto dedicated no-AI `SCRIPT_PLAYER` slots; rebuilt and verified 0 FAIL across all 8.
- **Docs & tests:** updated `docs/bw-mission-rules.md`, `templates/Design_Note_template.md`, `AGENTS.md`,
  `docs/quality-bar.md`, `docs/review-prompt.md`, `docs/lessons.md`, and added `tools/bw/selftest_t1043_checks.py`.

### Changed
- All eight example missions rebuilt to the new rules (route guards, visible wave sources, pressure until the end,
  points of interest, fitting portraits, Gender/Unit fields, varied doodads); all pass the predelivery check.
- Docs: `docs/bw-mission-rules.md` (new rules with their checks), `docs/quality-bar.md` (anti-gaming: content added
  to reach a metric is forbidden), `docs/lessons.md` (D18-D21, C15), `docs/review-prompt.md`, `AGENTS.md`,
  `tools/README.md`, `templates/Design_Note_template.md`, `templates/Self_Review_template.md`.
- `selftest_t1034_checks.py`: the review map 'Soot' now fails wave_variety for its two composition groups (it still
  counts only live waves).
