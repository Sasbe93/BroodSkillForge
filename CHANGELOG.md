# Changelog

All notable changes to VibeBroodForge. Versions follow `VERSION`; older history is in `git log`.

## 0.12.0 - 2026-11-25

Playtest and map review of 'Brine Errand' (review t1040) and its self-review (t1041). Every rule is listed in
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

### Fixed (Ice ramps & base_copy scope, follow-up from Cold Reactor t1042)
- **Ice ramps rejected by pixel seam limit.** `DOODAD_EDGE_PEAK=15` rejected every Ice ramp (Blizzard's own Ice
  campaign ramps in `EXPTerran01`, `EXPZerg02`, `EXPZerg Bonus`, `EXPProtoss04` measure 47-59), and missing `ice.vf4`
  counted 4x4/2x3 cave/mine entrance cliffs as mini ramps in `bw_ramp_size.py`. Merged `tools/lib/bw/rampctx.py`,
  `data/bw/ramp_context_ice.json`, `seams.py`, `bw_ramp_size.py` and `tools/bw/selftest_rampctx.py`.
- `missionkit.auto_ramps` and `missionkit.spawn_source_doodad` now fall back to `rampctx` automatically; `data/bw/doodad_categories.json` adds Ice mine entrance doodad 8 as a wave source.
- `seams.py`: on Ice, deco doodads whose bright snow border matches cleanly on >= 1/3 (>= 2) edges are not flagged when
  dark rock/rubble artwork crosses another edge (wrong-ground pastes still FAIL).
- `check_base_copy.py`: fixed `candidates()` so it checks `output/`, `examples/`, previous missions of the same series,
  and `--against`, never arbitrary neighbour folders on disk.

### Changed
- All eight example missions rebuilt to the new rules (route guards, visible wave sources, pressure until the end,
  points of interest, fitting portraits, Gender/Unit fields, varied doodads); all pass the predelivery check.
- Docs: `docs/bw-mission-rules.md` (new rules with their checks), `docs/quality-bar.md` (anti-gaming: content added
  to reach a metric is forbidden), `docs/lessons.md` (D18-D21, C15), `docs/review-prompt.md`, `AGENTS.md`,
  `tools/README.md`, `templates/Design_Note_template.md`, `templates/Self_Review_template.md`.
- `selftest_t1034_checks.py`: the review map 'Soot' now fails wave_variety for its two composition groups (it still
  counts only live waves).
