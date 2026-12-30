# StarCraft: Brood War: story, briefing, dialogue and voice

Rules learned from the owner's play-tests and reviews of earlier maps. Follow them unless the design note names an exception with a reason.

Each rule has a stable ID, the rule, **why** it exists (the concrete failure in an earlier map that caused it), how to
**verify** it, and its **enforcement**: `automated` (a check fails the map), `partial` (a check covers part, the rest is
your judgement) or `manual` (no tool can judge it; answer it in the design note and self-review). The rule-to-check
table is `docs/rules/traceability.md`; `python3 tools/check_rule_traceability.py` keeps both in sync.

### BW-BRIEFING-STANDARD: Briefings follow the Blizzard standard

- **Rule:** Objectives are shown at briefing start. Gaps between speakers are about 0.5-1 s, never 5-10 s. A speaking portrait talks for the whole line; speakers who join later appear only from then. Terminology is StarCraft, never Warcraft. Text uses high-contrast colour codes only. The "End of Briefing." line is centred. The briefing objective text never repeats an "Objectives:" heading (the game already labels the box, in the player's language), stays short with one compact line per objective naming the action and the target type, enumerates no place-name or hero-name lists (named characters are referred to collectively, for example "the heroes must survive", unless one specific character is the point), and still states how many targets there are: counts belong in the objective text, place-name lists do not. Exact details belong in the in-game objective display and pings.
- **Why:** Briefings had 10 s gaps, dark unreadable speaker names, a Warcraft term and a left-aligned end line; another briefing repeated the heading inside the objective box and listed every target place and surviving hero by name in one dense, overflowing block.
- **Verify:** Checks: `predelivery:8`, `check_story_delivery`. Dialogue-gap, text-contrast and briefing-objective checks (heading, line count/length, name enumerations, missing target counts); play the briefing.
- **Enforcement:** partial

### BW-DIALOGUE-RESTRAINED-AND-IN-CHARACTER: Dialogue is restrained, advances the story and fits the race

- **Rule:** Introduce a character once; later briefings carry story dialogue, conflict and plot progress instead of repeated introductions. Characters behave and speak as their race does. Less is more: reserve dialogue for turning points, real danger, decisions and story progress, and do not narrate trivial events or small attacks the player can see (also GEN-NO-ATTACK-WARNINGS). Never put exact timer durations, exact unit counts, inventories or mechanic explanations in character speech; objectives, hints, timers and UI carry numbers (also BW-DO-NOT-SPOIL-OPTIONAL-CONTENT). Routine pressure is shown by the game through the minimap, sounds and objective updates.
- **Why:** Recurring characters reintroduced themselves in every mission, briefings carried too little story, and characters narrated minor events and exact numbers in language that did not fit their race.
- **Verify:** Checks: `check_dialogue_restraint`. Check 83 reads speaker lines after removing colour and control codes and fails on exact durations or counts, written as digits or words; objective and other status lines are not speaker lines. Only the map's own design note can exempt a character whose trait is counting: DIALOGUE_EXACT_OK: <reason>. Introductions, race voice and dialogue density are reviewed by hand.
- **Enforcement:** partial

### BW-DIALOGUE-SEQUENTIAL-AND-LOUD: Voice lines play one after another, louder than units

- **Rule:** Dialogue and voice lines never overlap, play louder than unit sounds, and the game pauses during important dialogue and resumes after the audio.
- **Why:** Two transmissions talked over each other during a battle.
- **Verify:** Checks: `predelivery:8`, `check_voice_delivery`. Dialogue-gap and voice checks.
- **Enforcement:** partial

### BW-SPEAKER-UNIT-FITS: The portrait unit fits the speaker

- **Rule:** Each named character speaks through a unit whose portrait and voice fit (no SCV portrait for an officer, no male unit for a woman).
- **Why:** A named woman spoke through an SCV.
- **Verify:** Checks: `check_speaker_fit`. Speaker-fit check.
- **Enforcement:** automated

### BW-CAMERA-SHOWS-THE-EVENT: Camera moves show what they point at

- **Rule:** Reveal vision at a camera target before any pause or dialogue starts; ping the minimap; never jump into black unexplored area. Temporary reveals are removed afterwards with Remove Unit.
- **Why:** The camera showed an empty spot because units vanished when the game paused before vision existed.
- **Verify:** Checks: `check_scene_camera`, `check_scene_view`, `predelivery:28`, `predelivery:13`. Scene-camera, scene-view and reveal checks.
- **Enforcement:** automated

### BW-EVERY-LINE-IS-VOICED: Every story line is real speech

- **Rule:** Every story line is voiced with real speech (no silent, tone-only or reused files) and carries delivery notes; Display Text is only for status lines.
- **Why:** Voice files were silent stubs and the story played without sound.
- **Verify:** Checks: `check_voice_audio`, `check_voice_delivery`. Voice-audio and voice-delivery checks.
- **Enforcement:** automated

### BW-STORY-PLACES-VISIBLE-FROM-THE-FIRST-LINE: The place a dialogue talks about is visible from its first line

- **Rule:** Important story places (a desertion, a base, an event) are visible from the first line of their dialogue: by alliance vision that starts with the dialogue or a scripted revealer. Reveal before the pause starts.
- **Why:** The player heard about a defection in a place he could not see.
- **Verify:** Checks: `check_scene_view`. Scene-view check; watch the scene.
- **Enforcement:** partial

### BW-EVENT-ORDER-IN-SCENES: In scenes the event happens, then the reaction

- **Rule:** Unpause first, let the event happen visibly (a unit unburrows, a gate opens), then the verbal reaction. Never react during a pause to something that cannot happen while paused; pauses are rare, and none where "no pause" was asked.
- **Why:** Characters reacted to Zerglings that unburrowed only after the pause.
- **Verify:** Checks: `check_scene_camera`. Scene-camera check; watch the scene.
- **Enforcement:** partial

### BW-EFFECT-UNITS-NEVER-VISIBLE: Helper and effect units are never seen

- **Rule:** Units used for explosions or effects are spawned hidden or off screen and removed in the same trigger cycle, never after a paused dialogue.
- **Why:** A helper Valkyrie hung visible over a rescue scene.
- **Verify:** Manual: watch each scene; effect-player checks cover the standard technique.
- **Enforcement:** manual

### BW-NAME-ONLY-STORY-PLACES: Only story-relevant places carry names in player text

- **Rule:** Do not name every location in dialogue or objectives. Internal location names are fine; the player sees names only for special, story-relevant places. When the tileset changes within one world, the briefing explains the new place.
- **Why:** Every rectangle had a spoken name.
- **Verify:** Manual: read the player-facing text.
- **Enforcement:** manual

### BW-TONE-IS-DECLARED: A campaign declares its tone

- **Rule:** Every campaign declares its tone in the design note (`TONE:` line). Comic characters are allowed only when the declared tone allows them; a character has a goal, a flaw and a voice that fits.
- **Why:** A comic character appeared in a grim campaign.
- **Verify:** Manual.
- **Enforcement:** manual

### BW-CHARACTERS-DISTINCT-WITH-STAKES: Characters are distinguishable and something personal is at stake

- **Rule:** Every recurring character has a character bible in the campaign outline or design note: want (Goal), fear or flaw (Weakness), a relationship to at least one other character, a speech fingerprint (vocabulary, sentence shape, what they never say), and how they change across chapters. A character without these is a name, not a person. Vary who speaks: not the same two or three voices in every briefing and scene; secondary characters get the lines where they have something at stake, and main characters are sometimes silent, wrong, or in conflict instead of agreeing in rotation. Each chapter states what a named character personally stands to lose or gain beyond the military objective (`CHAPTER_STAKE:`), and at least one dialogue beat shows that stake changing (a decision, a loss, a disagreement), not only objective exposition. Earlier chapters visibly affect later dialogue (grudges, debts, changed trust), so the campaign reads as one story about people. The self-review records the blind-speaker test: cover the speaker names in a scene; if the lines could be swapped without anyone noticing, rewrite.
- **Why:** Playtest feedback: every dialogue felt the same, the same small set of speakers talked in every scene, characters were indistinguishable, and the story felt meaningless because nothing personal was at stake for anyone. Short, restrained, race-true lines still fail when all speakers sound interchangeable.
- **Verify:** Checks: `check_characters`. Check 32 fails a missing bible field, a missing or misattributed CHAPTER_STAKE, and the same two voices carrying every line of a 3+-character cast (SPEAKER_CAST_OK only for a deliberate two-voice chapter). Blind-speaker test, conflict and continuity are judgement, recorded in the self-review.
- **Enforcement:** partial

### BW-DO-NOT-SPOIL-OPTIONAL-CONTENT: Optional content and secrets are not explained

- **Rule:** Dialogue does not spoil optional content (a prison ship, rewards); spawned specials and secrets need no explanatory comment, the player discovers their use. Rewards are described vaguely, never with exact amounts.
- **Why:** A transmission described the optional prize in detail.
- **Verify:** Manual: read the briefing and transmissions.
- **Enforcement:** manual
