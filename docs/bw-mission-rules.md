# Brood War mission rules (index)

## Decisions before building
See [general rules](rules/general.md): GEN-CLARIFY-REFERENT-SCOPE (clarify ambiguous referents and scope) and GEN-SKETCH-OFFER (offer an optional sketch). [check: planning_choices]

These rules come from playtests and map reviews. `docs/bw-campaign-design.md` explains most of them in detail; this
file lists every rule in short form with how it is enforced, including the ones that were missing from the guides.

Tags:
- **[check: name]**: `tools/bw/predelivery_check.py` (number) or `tools/deliver.py` enforces it, statically or in the
  trigger simulation. A passing check is not proof of the player experience; read the map as a player too.
- Thresholds of the checks added in 0.12.0 (61-68 and the new parts of 51 and 58) are uncalibrated first guesses
  from one review ('Brine Errand'); they are named constants at the top of each check file.
- **[judgement]**: no check measures it. Decide it, write it into the design note, and answer it in the self-review
  (`templates/Self_Review_template.md`).

Rule levels (precedence from top): fixed rules > mission design (a per-mission deviation with a reason) > campaign
rules (optional per campaign) > classic standards (Blizzard defaults).

## Placement and production (issues 38 and 40)
- [bw-terrain-and-doodads.md](rules/bw-terrain-and-doodads.md): BW-CLASSIC-EDITOR-PLACEMENT. [check: 89 check_classic_placement]
- [bw-enemies-ai-and-difficulty.md](rules/bw-enemies-ai-and-difficulty.md): BW-PRODUCTION-SOURCE-MATCH. [check: 90 check_production_sources]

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
  Briefing objectives never repeat the game's "Objectives:" heading, stay short, state target counts and list no
  place or hero names (heroes collectively). [check: 36 briefing_objectives; voice delivery notes; gaps judgement]
- **Each chapter unlocks more tech than the previous one**, and every enabled unit has its prerequisites (a Lurker
  needs Burrow). [check: 31 tech progression, check_tech, 24 core abilities, 54 tech_restriction]
- **Important allied or enemy heroes get their own player slot and colour**, allied and scripted exactly like their
  faction. Exception `HERO_COLOR_SHARED: <hero> :: reason`. [check: 42 hero_own_color]

## Playtest rules (issues 17-21)
See the rule documents:
- [bw-triggers-and-objectives.md](rules/bw-triggers-and-objectives.md): BW-RESCUE-RELIABLE-JOIN, BW-HERO-COLOUR-BEFORE-AND-AFTER-RESCUE, BW-SIGNALS-DISTINCT-FIXED-EXPLAINED, BW-TRANSFERS-GIVE-ONLY-INTENDED-REWARDS, BW-CENTRAL-BUILDINGS-READABLE.
- [bw-terrain-and-doodads.md](rules/bw-terrain-and-doodads.md): BW-TERRAIN-VARIANT-USER-CHOICE, BW-KEY-LOCATION-VISUAL-REVIEW.
- [bw-story-briefing-and-voice.md](rules/bw-story-briefing-and-voice.md): BW-DIALOGUE-RESTRAINED-AND-IN-CHARACTER.
- [bw-enemies-ai-and-difficulty.md](rules/bw-enemies-ai-and-difficulty.md): BW-DEFENCE-START-ARMY-SIZED-FOR-HOLDING.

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
- **No defeat is true at mission start, and every defeat shows its reason**: initialise a countdown in the first
  trigger (before dialogue waits) or guard the defeat with a switch; show the reason and wait before Defeat.
  [check: 66 countdown_defeat_guard, defeat_reason_visible]
- **Start position, hook and defeat condition vary**: declare `START_POSITION`, `MISSION_HOOK` and
  `DEFEAT_CONDITION`; not always bottom-left, no repeated landmark motif (temple plus neutral pylon) and no
  formulaic main-building defeat in neighbouring chapters; obvious conditions are not written as objectives.
  [check: 47 campaign_variety]
- **Nothing after the victory**: no waves or story scheduled after the hard victory. [check: 60 post_victory]
- **Side objectives vary**; at most one destroy side objective per mission, no side-objective type repeated in
  consecutive chapters, rescue not in most chapters and never the default (RESCUE_WHY per rescue).
  [check: 50 side_objective_variety]
- **Every starting unit is usable from minute one** in its expected role; no dead weight locked behind research,
  a missing merge partner, building, energy or upgrade, and no not-yet-usable unit counted as combat strength.
  [check: 88 starting_units_usable]
- **Characters are distinguishable with personal stakes**: character bible (want, fear/flaw, relationship, speech
  fingerprint, change), CHAPTER_STAKE per chapter, varied speakers, blind-speaker test in the self-review.
  [check: 32 characters]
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
  starts (`ALLIANCE_STARTS`). Allied computer players of one faction share vision by default too; an exception is
  documented per pair (`ALLY_NO_VISION_OK: P<a>-P<b> :: <reason>`). [check: 35 ally_shared_vision]
- **Tech locks follow the tier order**: no locked middle-tier unit while top-tier tech is open (Carriers yes,
  Shuttles no) without `TECH_LOCK_OK` plus a briefing mention. [check: 54 tech_restriction]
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
  `EXPZerg Bonus`, `EXPProtoss04`). Ice ramps/cliffs use ring-context matching (`rampctx`). Doodad id 0 is a valid doodad, including the Ice 8x5 ramp (BW-ZERO-IDS-ARE-VALID). [check: 26 seams, bw_ramp_size]
- **No three equal, straight, parallel lava or cliff bands with one gap each**; vary ground and doodads. [judgement]
- **Each area has its own doodad mix**: no area dressed like every other, no single doodad over half of an area,
  and no large dense doodad cluster scattered on empty ground as density filler (DOODAD_CLUSTER_WHY declares
  intentional dense dressing); review the editor-style whole-map view before delivery.
  [check: 63 region_sameness, region_dominant, cluster_filler; whether it looks good: judgement]
- **Wrecks and bones only with a story reason** (`WRECKAGE_WHY`): more than 15 % or 20 wreck doodads read as a
  battlefield. [check: 63 wreckage_reason]
- **Points of interest across the map**: caches, side objectives, guarded expansions, lore scenes; at most 40 % of the
  walkable 32x32 areas empty, no large plateau with nothing on it (`EMPTY_AREA_OK`). [check: 64 empty_regions,
  empty_plateaus; whether a find is worth the walk: judgement]
- **Enemy bases are built for the map**, never copied from an example or an earlier output (`BASE_COPY_OK`).
  [check: 67 base_copy]

## Testing and proof
- **Evidence is static checks and trigger simulation** on the final file. [check: check_build_quality]
- **Challenge "not testable" first** (place terrain, fitting targets, set energy); every remaining WATCH needs a
  written reason. [judgement]
- **Run the real tool once**: a check that claims "opens in X" must have been run against X with a known-bad and a
  known-good map. [judgement]

## Delivery
- **Never deliver an existing or foreign map**, never game a check, honest provenance. [check: deliver.py
  foreign_map, 59 check_gaming, provenance]
- **Self-review and independent review**: fill `Self_Review_<map>.md` (deliver.py refuses a missing or generic one)
  and let a fresh agent review the map with `docs/review-prompt.md`. Brood War answers Q1-Q14. [check: deliver.py
  self_review]
- **The self-review matches the data**: a claim the checks contradict ("pressure lasts to the end", "the guards must be
  fought", difficulties without a mechanism) FAILs. [check: 68 review_claims]
- **No content added to reach a metric**: a self-review that admits it is refused; remove the content or give it a
  reason the player feels. [check: deliver.py self_review admission; docs/quality-bar.md Anti-gaming]

## Cold Reactor rules
- **Optional and secret rewards clearly outweigh the effort (`REWARD_WEIGHT`):** every optional objective and secret
  must offer a concrete reward that justifies the detour, risk and losses, with `REWARD_WHY` (or `REWARD_SMALL_OK:
  <reason>`). Equally valid options (no ranking) include: a larger unit group (e.g. a substantial squad of Goliaths),
  customised hero variants (e.g. Hero Alan Schezar unit 17, weapons 9/10, renamed/re-statted via `m.rename` / unit
  settings — note each needs its own player-unit setup and only one unit type per hero id can be renamed, so two
  distinct named heroes need two hero ids or share one name), tech/upgrades, or a real resource source.
  [judgement; Self-review Q14 / check: 68 review_claims]
- **Handed-over bases have real substance:** a base or multi-building group (`>= 3` buildings or a town hall) handed
  over to the player via `Give Units` needs mineral fields within 12 tiles (ideally a Vespene Geyser too) or another
  substantial asset; never just an empty tactical foothold. Exemption `TAKEOVER_BARE_OK: <location> :: <reason>`.
  [check: 71 takeover_base]
- **Transport drop spawns bind to the transport:** a `WAVE_SOURCE` of type `transport` (e.g. Overlord 42 / Hero
  Yggdrasill 57 in its own colour, Dropship 11, Shuttle 69) moves its spawn location onto the transport unit (`Move
  Location` on unit, action 38, via `sclib.moveloc`) in the same or a preceding trigger before `Create Unit`, and
  plays the unload sound via `Play WAV` (e.g. `sound\Misc\ZOvTra01.wav`, SoundID 43 / `0x02B`; helper
  `missionkit.overlord_drop`). Exemption `TRANSPORT_SPAWN_OK: <loc> :: <reason>`. [check: 69 transport_spawn]
- **Separate computer player without AI for scripted units and guards:** standing road/route guards and
  trigger-scripted attack waves belong on a dedicated computer player (`OWNR 5`) that runs NO Town/Attack AI
  (`SCRIPT_PLAYER: P<n> :: no AI :: <what it owns>`), separate from Town/Attack AI players (`TMEx`/`ZMEx`/`PMEx`).
  Exemption `SCRIPT_PLAYER_OK: P<n> :: <reason>`. [check: 70 script_player_ai]
- **Load bunkers with `EnBk`:** when units should start inside or man a bunker, load them with AI script `Enter
  Closest Bunker` (`EnBk`, action 16 at the bunker location; helper `missionkit.load_bunker`; for transports `EnTr`),
  not by only standing infantry beside it. Exemption `BUNKER_OK: <x,y|all> :: <reason>`. [check: 72 bunker_occupancy]
- **No stranded ground units on unramped terrain:** computer ground units must not sit on isolated cliffs or plateaus
  unreachable on foot from the human player's area unless they serve a stated purpose (air units, drop/transport
  targets, scripted scene, or ranged high-ground defenders threatening a reachable path below). Exemption
  `ISOLATED_UNIT_OK: <x,y|group> :: <purpose>`. [check: 73 isolated_units]

## Cold Reactor v4 rules
- **No black tiles:** a null terrain tile (MTXM value without a cv5 group or with megatile 0) is drawn black in the
  game. ScmDraft leaves them after terrain edits. Intake (`scximport.load_scx`) repairs them automatically with the
  best-fitting tile of the tileset for the four neighbouring edges and syncs TILE; by hand: `tools/bw/fix_black_tiles.py
  MAP --out FIXED [--png before_after.png] [--json report.json]` (writes only MTXM/TILE). [check: 74 black_tiles;
  `tools/deliver.py` refuses black tiles in mission and ranked mode]
- **Mixed mineral types:** mineral fields use all three types (Type 1/2/3 = units 176/177/178) mixed within each
  cluster, amounts unchanged. `Map.save` mixes them (`sclib.mix_mineral_types`, clusters within 6 tiles; switch off with
  `m.mix_minerals = False`). FAIL: 7+ fields of one type only, or a type under 15 % on 12+ fields; WARN: a mono-type line
  of 4+ fields. Exemption `MINERAL_TYPES_OK: <reason>`. [check: 75 mineral_types]
- **Every used player slot is open:** in a Use Map Settings game a player P1-P8 exists only when it has a start
  location and OWNR 5 (computer) or 6 (human). Without one its pre-placed units are never created and its triggers
  never run (Cold Reactor v3: two of three Ursadons, the feral brood and Rurik did not exist in game). P9-P12 units
  always exist, but Create Unit cannot target P9-P12. A slot-only start location stands 16+ tiles (Chebyshev) from any
  resource so it does not look like a base. `trigsim` models this (`Sim.active`, `Sim.inactive_units`). [check: 76
  player_slots]
- **Waits block the owner's other triggers:** BW runs a player's triggers in order and a Wait stops the rest of that
  player's list. Keep mechanics that must react at once (location followers, ambush orders, pickups, nest/pupa logic)
  on a player whose triggers have no Wait; wave spawns are staged with 5 s Waits on the spawning player; timers with a
  Wait get their own player. A preserved spawner keeps its staged Create Unit trigger preserved (`sclib`).
  [judgement; selftest `tools/bw/selftest_t1051_checks.py`]
- **User-map exemptions are files, not edits:** layout faults the user placed himself stay as placed and are
  documented next to the map: `<map>.doodad_ok.json` (`{"doodads":[{"at":[x,y],"reason":...}]}`, doodad seams and tile
  peaks), `<map>.mineral_layout_ok.json` (`{"resources":[{"at":[x,y],"reason":...}]}`, within 1 tile, reason of 4+
  words), plus the existing resback/highground/hallgap/ramp_ok files. [checks: predelivery doodad seams/peaks,
  check_bw_rules mineral_layout]

