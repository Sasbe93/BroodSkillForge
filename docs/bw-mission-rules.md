# Brood War mission rules (index)

These rules come from playtests and map reviews. `docs/bw-campaign-design.md` explains most of them in detail; this
file lists every rule in short form with how it is enforced, including the ones that were missing from the guides.

Tags:
- **[check: name]**: `tools/bw/predelivery_check.py` (number) or `tools/deliver.py` enforces it, statically or in the
  trigger simulation. A passing check is not proof of the player experience; read the map as a player too.
- Thresholds of the checks added in 0.12.0 (61-68 and the new parts of 51 and 58) are uncalibrated first guesses
  from one review (t1040, 'Brine Errand'); they are named constants at the top of each check file.
- **[judgement]**: no check measures it. Decide it, write it into the design note, and answer it in the self-review
  (`templates/Self_Review_template.md`).

Rule levels (precedence from top): fixed rules > mission design (a per-mission deviation with a reason) > campaign
rules (optional per campaign) > classic standards (Blizzard defaults).

## Planning and story
- **A random mission starts with a chapter outline** of the whole campaign (premise, factions, heroes, every chapter
  with place, goal, new tech, story beat); build the chosen chapter to its position. [judgement]
- **Declare the campaign tone**: `TONE: <serious | grim | heroic | dark comedy | ...> :: comic characters allowed
  yes/no :: why`. A comic-relief character only when the tone allows it; vary the tone between campaigns. [judgement]
- **Tileset changes need a story reason the player hears**: plan `TILESET: M<n> <tileset> :: in-world place` per
  chapter, and explain a new place in the briefing or opening lines, not only in the design note. [judgement]
- **StarCraft terms only**: never Warcraft words in StarCraft text. [judgement]
- **Names must not sound like famous StarCraft or Warcraft characters** unless the story connects them. [judgement]
- **Characters that stay with the player**: an audible tic tied to the story (a count that changes at a turning
  point), humour that comments on the hero's choice, a personal stake the hero keeps, recurring relationships with
  friction. Options, not a checklist. [judgement]
- **Briefings**: short gaps between speakers (the next line within about a second), objectives shown at the start.
  [check: voice delivery notes; gaps judgement]
- **Each chapter unlocks more tech than the previous one**, and every enabled unit has its prerequisites (a Lurker
  needs Burrow). [check: 31 tech progression, check_tech, 24 core abilities, 54 tech_restriction]
- **Important allied or enemy heroes get their own player slot and colour**, allied and scripted exactly like their
  faction. Exception `HERO_COLOR_SHARED: <hero> :: reason`. [check: 42 hero_own_color]

## Objectives and pressure
- **Judge every objective by its paths and the planned duration** (`TARGET_DURATION`, `OBJECTIVE_PATHS`).
  [check: 51 objective_paths]
- **Check objectives against the player's own means**: lift-off, flyers, transports, Recall, Nydus, cloak.
  [check: 52 objective_shortcuts]
- **A defended liftable building is defended at a place**: a defeat on 'Command Center == 0 anywhere' with ground-only
  waves is won by lifting off and waiting, when that building is the only way to lose. [check: 52 lift off]
- **Pressure from two or more independent sources.** [check: 53 enemy_base_pressure]
- **Waves vary and grow, and come from somewhere**: 3+ compositions in several clusters of really different waves,
  escalation, no spawn out of nowhere beside the player. [check: 58 wave_variety (clusters, growth), spawn_source]
- **Every wave has a visible source named in the design note** (`WAVE_SOURCE: <location> :: <building|cave|edge|
  transport> :: <what the player sees>`): a nest or gate building, a cave or hole doodad, the map edge, a transport.
  No tech-consistency rule for wave units. [check: 58 spawn_visible]
- **A wave beside a nest stops when the nest dies**: gate it on 'Command at least 1 <building>' (`NEST_WAVES_OK`).
  [check: 58 nest_waves]
- **Pressure lasts until the mission can end**: after the last scripted wave something still attacks until the victory
  can fire (`PRESSURE_TAIL_OK`). [check: 62 pressure_tail]
- **Bypassable guards are no encounter**: a guard pack the player can walk around with a detour of at most 20 % does
  not count; on open ground use a pack that charges the route (`missionkit.route_guard`). [check: 51 objective_paths]
- **Rescue, reach and escort waves threaten the route**, not only the base: a wave counts when its spawn, its target or
  half of its walk lies near the route. [check: 51 route_threat]
- **A base mission can be lost by losing the base**: a defeat on 'Command at most 0 Buildings', armed once the first
  building stands, never at t=0; otherwise `NO_BASE_DEFEAT: <reason>`. [check: 66 base_defeat]
- **Nothing after the victory**: no waves or story scheduled after the hard victory. [check: 60 post_victory]
- **Side objectives vary**; at most one destroy side objective per mission and never in neighbouring missions.
  [check: 50 side_objective_variety]
- **Destroy targets survive morphing**: conditions cover the whole morph chain. [check: 49 destroy_target_morph_chain]
- **Rewards make sense in the story** (`REWARD_WHY`). [check: 59 check_gaming income_ok_masks_quest; fit judgement]
- **Do not drive the player's army**: timed triggers never order the player's units outside a cutscene.
  [check: 59 player_army_hijack, 13 event cameras]

## Opening, AI and allies
- **The opening is fair**: no armed enemy beside the start at second 0, no rescuable under fire, no objective done
  by idling. [check: 55-57 opening review, run by deliver.py]
- **Computer bases run their AI from the first second**, at a location exactly on the town hall, from a trigger owned
  by that player; preplaced computer workers mine. Exception `AI_IDLE_OK`. [check: 48 computer_ai_started,
  ai_workers_mining]
- **Only real Brood War AI script ids.** [check: 48 ai_script_valid]
- **An alliance is more than the flag**: vision both ways, allied victory, starting exactly when the story's alliance
  starts (`ALLIANCE_STARTS`). [check: 35 ally_shared_vision]
- **Story moments are visible from their first line** (`SCENE_VIEW`). [check: 45 scene_location_visible]
- **Reveals end with their scene**: remove every Map Revealer with 'Remove Unit' (or 'Kill Unit'), never '... At
  Location' (revealers are never inside a location, so that action does nothing). A reveal that stays needs a design
  reason and a line the player hears (`REVEAL_PERMANENT: <location> :: <reason> :: "<line>"`). [check: 61
  reveal_removed, permanent_reveal]
- **An event camera shows the attack it announces**: the units appear while the revealer still stands.
  [check: 61 spawn_after_reveal]
- **Few pauses**: at most 4 scheduled pauses after the opening, never two within 120 s (`PAUSE_OK`). [check: 61
  pause_frequency]
- **The speaker fits the character**: portrait unit, its unit voice, the TTS voice and the character's `Gender:` and
  `Unit:` agree; no SCV or other worker for a named character. [check: 65 speaker_fit]
- **Start setups are a design decision** (`START_SETUP`), never a copied block. [check: 44 start_setup_variety]

## Map and editor
- **Terran add-ons are linked, not just placed.** [check: check_addon_attached]
- **Mineral lines follow Blizzard formations**, hall gaps as Blizzard's. [check: 43 mineral_line_shape, 21 hall gap]
- **The map opens in ScmDraft 2** (named doodad slots only). [check: 34 scmdraft_open]
- **Real full-size ramps on every elevation tileset, Ice included** (Blizzard evidence: `EXPTerran01`, `EXPZerg02`,
  `EXPZerg Bonus`, `EXPProtoss04`). Ice ramps/cliffs use ring-context matching (`rampctx`). [check: 26 seams, bw_ramp_size]
- **No three equal, straight, parallel lava or cliff bands with one gap each**; vary ground and doodads. [judgement]
- **Each area has its own doodad mix**: no area dressed like every other, no single doodad over half of an area.
  [check: 63 region_sameness, region_dominant; whether it looks good: judgement]
- **Wrecks and bones only with a story reason** (`WRECKAGE_WHY`): more than 15 % or 20 wreck doodads read as a
  battlefield. [check: 63 wreckage_reason]
- **Points of interest across the map**: caches, side objectives, guarded expansions, lore scenes; at most 40 % of the
  walkable 32x32 areas empty, no large plateau with nothing on it (`EMPTY_AREA_OK`). [check: 64 empty_regions,
  empty_plateaus; whether a find is worth the walk: judgement]
- **Enemy bases are built for the map**, never copied from an example or an earlier output (`BASE_COPY_OK`).
  [check: 67 base_copy]

## Testing and proof
- **Challenge "not testable" first** (place terrain, fitting targets, set energy); every remaining WATCH needs a
  written reason. [judgement]
- **Run the real tool once**: a check that claims "opens in X" must have been run against X with a known-bad and a
  known-good map. [judgement]

## Delivery
- **Never deliver an existing or foreign map**, never game a check, honest provenance. [check: deliver.py
  foreign_map, 59 check_gaming, provenance]
- **Self-review and independent review**: fill `Self_Review_<map>.md` (deliver.py refuses a missing or generic one)
  and let a fresh agent review the map with `docs/review-prompt.md`. Brood War answers Q1-Q13. [check: deliver.py
  self_review]
- **The self-review matches the data**: a claim the checks contradict ("pressure lasts to the end", "the guards must be
  fought", difficulties without a mechanism) FAILs. [check: 68 review_claims]
- **No content added to reach a metric**: a self-review that admits it is refused; remove the content or give it a
  reason the player feels. [check: deliver.py self_review admission; docs/quality-bar.md Anti-gaming]
