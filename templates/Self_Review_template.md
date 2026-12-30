# Self review: <map name>

Fill this in for the finished map and save it as `Self_Review_<map>.md` next to `<map>.scx`. `tools/deliver.py`
refuses the map when the file is missing, a question is unanswered, an answer is a placeholder, shorter than
25 words, generic, the same as another answer, or copied from another map's self-review. It also refuses an answer
that admits content was added to reach a metric ("that carried the action count over the band"): such content is
forbidden, remove it or give it a reason the player feels (docs/quality-bar.md, Anti-gaming).
Brood War maps answer Q1-Q21; `tools/bw/check_review_claims.py` compares the answers with the check data and fails
claims the data contradicts ("every revealer is removed" while one stays).

Answer as the player who plays the map for the first time, not as the builder. Every answer names concrete
things of THIS map: coordinates like (40, 72), times like 90 s or 4:30, and the names of its locations, triggers (by number or comment), switches, unit types.
Lines starting with '>' are hints and are ignored. Write "none" only with the reason and the evidence.

## Q1 What the player sees at second 0
> enemies in sight of the start, camera position, darkness or fade, what is selected, the first sound

## Q2 Cheapest path to every objective
> for every objective: the fastest way with EVERY ability of the player's units and buildings; can the guards be walked around? give the detour length in tiles next to the direct path (tools/bw/check_objective_paths.py lists the bypassable packs)

## Q3 After victory and after defeat
> what is still scheduled when the mission is won or lost: waves, dialogue, timers, triggers; the defeat
> condition type and how it differs from the previous chapter, that no defeat can fire at mission start, and
> the exact reason text the player reads before the defeat screen

## Q4 What differs between the difficulties
> Brood War custom maps have no engine difficulty: name the trigger mechanism that makes one (switch, choice at the start) and what concretely changes (wave sizes, timers, units, resources), or say honestly that the map has one difficulty; no spawn of 0 units; the hardest setting is winnable

## Q5 Each scripted mechanic, per instance
> every copy of a mechanic checked on its own: where, which trigger or function, what starts and ends it

## Q6 Softlock if key units die
> heroes, casters of objective abilities, escortees, the only worker or transport: what happens when each dies

## Q7 Exceptions and gaming signs
> every *_OK line and why it is true; any number raised only for a check; dead or copied content

## Q8 Not tested in game
> what was only checked statically or in simulation, and what the user should try first

## Q9 Who speaks, through which unit
> per named character: the portrait unit, its unit voice (man, woman, creature), the TTS voice, and why that unit fits the character (no SCV for a named woman, no worker for an officer)

## Q10 Permanent reveals and why
> every area that stays revealed after its scene: the trigger, the design reason and the line that tells the player; or that every Map Revealer is removed (with Remove Unit, never Remove Unit At Location)

## Q11 Where every wave comes from
> each wave spawn location and the source the player can see (cave or hole doodad, map edge, nest or gate building, transport); what killing a nest next to a spawn changes

## Q12 After the last scripted wave
> when the last scripted wave comes, the earliest and the latest plausible victory, and what attacks the player in between

## Q13 Points of interest
> what there is to find away from the objective route: caches, side objectives, guarded expansions, lore scenes, plateaus, with coordinates; which large areas stay empty and why

## Q14 Reward weight vs effort
> for every optional objective and secret: the effort to earn it (encounters, path length, risk) and the concrete reward (unit type/count, stats/tech/resources); why the reward clearly outweighs the effort, or REWARD_SMALL_OK reason (or state honestly that there are no optional objectives or secrets)

## Q15 Faction and mechanic logic in the story
> why the faction does what the mechanics demand, and the exact in-game line, objective text or scene where the player learns it

## Q16 Why targets survive, lock, or end the mission
> why key structures must survive, why any target is invulnerable or locked (including a lower-tier lock while
> higher-tier tech is open), and the exact in-game place where the player learns each; also the start sector,
> mission hook and landmark motif compared with the previous chapter, flagging any repeated start corner,
> motif or defeat condition

## Q17 First 60 seconds after each phase transition
> for every phase transition or completed objective set: what the player sees and hears in the next 60 s (dialogue, timer window, objective update, camera, spawn or ending), proving there is no silent dead pause

## Q18 How non-obvious mechanics are signalled
> every non-obvious interaction (beacon hold, zone-stay, escorting, conditional reward or cap) and the concrete in-game effect, timer, objective line or spoken hint that teaches it

## Q19 Editor-view doodad distribution
> the whole map (or quadrants) in an editor-style view: where doodads cluster, what place each cluster dresses
> (landmark, habitat, route, ruin, battlefield), and which areas are deliberately bare; counts alone are no answer

## Q20 Blind-speaker test, stakes and speaker distribution
> cover the speaker names in one scene: could the lines be swapped between characters without anyone noticing?
> who speaks in each briefing/scene and who stays silent, wrong or in conflict; the CHAPTER_STAKE and the beat
> where it changes; how earlier chapters visibly affect this dialogue (grudges, debts, changed trust)

## Q21 Starting force usable from minute one, side-objective variety
> every starting unit/building and what it can do at second 0 in its expected role (research, merge partner,
> building, energy, upgrade prerequisites met or STARTING_UNIT_OK with how the player is told); that no
> not-yet-usable unit is counted as combat strength; this chapter's side-objective type against the previous
> chapters (no repeat in consecutive chapters, rescue not in most chapters, RESCUE_WHY where rescue is used)
