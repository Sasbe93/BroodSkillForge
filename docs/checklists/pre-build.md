# Pre-build checklist

Tick every line before you build a map. Each line points to the rule docs in `docs/rules/`.

- [ ] Classic/valid editor map: resources use mineral_plan, paint_back and res_base; other objects use Grid/Town placement; the tileset provides usable ramps (BW-CLASSIC-EDITOR-PLACEMENT, BW-RAMPS-MATCH-THE-TILESET).
- [ ] Every enemy base, outpost and sketched pressure source names producers and tech for its units, or an explained visible trigger source; check the sketch with python3 tools/bw/check_production_sources.py (BW-PRODUCTION-SOURCE-MATCH).
- [ ] Ambiguous intent, referent or scope was clarified with one focused question before acting, and the answer is recorded as CLARIFIED_SCOPE (GEN-CLARIFY-REFERENT-SCOPE).
- [ ] For a new map, the user was offered a sketch, a direct build or "your choice"; SKETCH_CHOICE records the result, and any chosen sketch was approved (GEN-SKETCH-OFFER).
- [ ] I read `AGENTS.md`, `docs/quality-bar.md`, `docs/rules/general.md` and the StarCraft: Brood War rule files.
- [ ] I build only what was asked; any extra idea goes into the report as a proposal (GEN-BUILD-ONLY-WHAT-WAS-ASKED).
- [ ] The design note exists from `templates/Design_Note_template.md` with TARGET_DURATION, POWER_BUDGET, FIRST_CONTACT and
      VARIETY filled with concrete values of this map.
- [ ] The enemy is clearly stronger than the player and owns more than one base or outpost (GEN-ENEMY-HAS-OUTPOSTS).
- [ ] The first fight comes before the main objective can be done (GEN-FIRST-CONTACT-BEFORE-COMPLETION).
- [ ] Characters have a bible (want, fear/flaw, relationship, speech fingerprint, change across chapters), each chapter a CHAPTER_STAKE, and speakers vary (GEN-MEMORABLE-CHARACTERS, BW-CHARACTERS-DISTINCT-WITH-STAKES); a recurring antagonist where the campaign has one.
- [ ] Every starting unit is usable from minute one in its expected role, prerequisites met or delayed usefulness documented and told to the player (BW-STARTING-UNITS-USABLE); side-objective type differs from the previous chapter and rescue is not the default (BW-SIDE-OBJECTIVES-VARY).
- [ ] Terrain plan: several height levels with ramps, varied organic edges, landmarks, no large empty areas, a tileset
      that differs from the previous mission.
- [ ] Every objective, timer, hazard and special building is introduced in the story before the player meets it.
- [ ] Voice lines are planned for every spoken line, with delivery notes; dialogue never overlaps.
- [ ] Difficulty levels are planned with concrete wave sizes per level; the hardest level is winnable.
- [ ] Things that exist in the world are pre-placed; only arrivals are spawned, from a visible source.
- [ ] The prompt is logged in the provenance record before the first build.
- [ ] Design Note includes concrete `SYSTEM_VALUE`, `RESCUE_BUDGET`, `CHOICE_INTEGRITY`, and `MAIN_BASE_RESERVE` lines (checked by `gate:design_brief`).
- [ ] Every enemy air or cloaked/burrowed unit class has a reachable player answer (anti-air, detection), and no resources or buildings share coordinates.
- [ ] Every idea or approach the user proposed got a feasibility briefing before building: hard limits, what works, partial options with trade-offs, realistic alternatives; the user chose when it was not fully supported (GEN-IDEA-FEASIBILITY-BRIEFING, "Known limits" pointers in `docs/rules/general.md`).
- [ ] Every area the agent has not done before (for example briefing portraits and voice wiring, a new file format, a funmap genre) was researched before building: stock files and data, editor and format docs and community references inspected and concrete values noted; an own comparison against the reference designed; findings written as rules and checks before or while building; only then built, with unverified engine behaviour stated as untested (GEN-RESEARCH-BEFORE-BUILDING).
- [ ] Current design decisions are listed and superseded decisions are marked; every requested alternative keeps the approved version. (GEN-ALTERNATIVES-KEEP-APPROVED).
- [ ] START_POSITION, MISSION_HOOK and DEFEAT_CONDITION are declared and differ from the previous chapter (sector, hook/motif, defeat type), or the repeat is justified (GEN-VARY-START-POSITION, GEN-VARY-QUEST-STRUCTURE, BW-DEFEAT-CONDITIONS-FIT-AND-VARY).
- [ ] Allied computer players share vision by default, or the exception is documented per pair (BW-ALLIES-SHARE-VISION); no lower-tier tech is locked while higher-tier tech is open without a justified, briefed TECH_LOCK_OK (BW-TECH-BY-MISSION).
- [ ] The computer AI plan covers repeated waves, finishing weakened enemies, and leaving gather points (BW-AI-SUSTAINED-ATTACK-AND-ECONOMY).

- [ ] Rescue groups are reachable and their fixed activation and transfer locations cover every member; heroes have distinct colours; every signal has a distinct look, a fixed position and a SIGNAL line (BW-RESCUE-RELIABLE-JOIN, BW-HERO-COLOUR-BEFORE-AND-AFTER-RESCUE, BW-SIGNALS-DISTINCT-FIXED-EXPLAINED).
- [ ] The user chose the terrain variant and the design note records TERRAIN_VARIANT (BW-TERRAIN-VARIANT-USER-CHOICE).
- [ ] Recurring characters are not reintroduced; each briefing advances the story, and character dialogue fits the race without unnecessary lines or exact numbers (BW-DIALOGUE-RESTRAINED-AND-IN-CHARACTER).
- [ ] Central buildings have a purpose, owner and defence expectation; every rescue or Give Units transfer lists its intended units and buildings as rewards (BW-CENTRAL-BUILDINGS-READABLE, BW-TRANSFERS-GIVE-ONLY-INTENDED-REWARDS).
- [ ] In hold, defence and survive missions, POWER_BUDGET shows that the starting army can hold but cannot destroy every enemy alone (BW-DEFENCE-START-ARMY-SIZED-FOR-HOLDING).
