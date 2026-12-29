# StarCraft: Brood War: editor compatibility, ids, slots and delivery

Rules learned from the owner's play-tests and reviews of earlier maps. Follow them unless the design note names an exception with a reason.

Each rule has a stable ID, the rule, **why** it exists (the concrete failure in an earlier map that caused it), how to
**verify** it, and its **enforcement**: `automated` (a check fails the map), `partial` (a check covers part, the rest is
your judgement) or `manual` (no tool can judge it; answer it in the design note and self-review). The rule-to-check
table is `docs/rules/traceability.md`; `python3 tools/check_rule_traceability.py` keeps both in sync.

### BW-STANDARD-MAP-SIZES: Map width and height are standard sizes

- **Rule:** Width and height are each one of 64, 96, 128, 192 or 256 tiles. The UNIS section is 4048 bytes (130 weapons).
- **Why:** A 144x112 map showed minimap unit dots in the wrong places; a 4000-byte UNIS section broke unit settings.
- **Verify:** Checks: `check_scmdraft_open`, `check_bw_rules`. Structural checks; open the map in ScmDraft.
- **Enforcement:** partial

### BW-OPENS-IN-SCMDRAFT: The map opens in ScmDraft 2

- **Rule:** Every delivered map opens in ScmDraft 2 without errors: every DD2 doodad is a named tileset doodad, all sections are valid.
- **Why:** An unnamed doodad slot made ScmDraft abort while the game still loaded the map.
- **Verify:** Checks: `check_scmdraft_open`, `predelivery:34`. ScmDraft-open check (a real ScmDraft run when the harness is installed).
- **Enforcement:** automated

### BW-REAL-UNIT-IDS: Every unit ID is a real Brood War unit

- **Rule:** Verify every placed and trigger-created unit ID against the official unit list before use.
- **Why:** ID 52 (a Defiler hero) was placed where 54 (an Ultralisk hero) was meant.
- **Verify:** Checks: `predelivery:6`. Unit-ID check.
- **Enforcement:** automated

### BW-PLAYER-SLOTS-VALID: Player slots match their use

- **Rule:** Every player slot that owns units is set up (human, computer, rescuable, neutral) and matches its triggers.
- **Why:** Units belonged to an undefined player.
- **Verify:** Checks: `check_player_slots`. Player-slot check.
- **Enforcement:** automated

### BW-NO-BLACK-TILES: No null (black) terrain tiles

- **Rule:** Terrain has no null tiles. When you receive a user-edited map, remove black spots first and change only those tiles, touching no neighbour, unit or doodad, and report the coordinates.
- **Why:** ScmDraft edits left black squares in the terrain.
- **Verify:** Checks: `check_black_tiles`. Black-tile check; repair with the fixer.
- **Enforcement:** automated

### BW-REAL-AI-SCRIPT-IDS: AI scripts and unit ids come from game data

- **Rule:** AI script ids come from the game data list, never from memory; a script that does not exist leaves the enemy idle.
- **Why:** A non-existent script id meant the enemy never started.
- **Verify:** Checks: `check_computer_ai`. Computer-AI check.
- **Enforcement:** automated

### BW-USER-EDITED-MAPS-STAY-AS-EDITED: User-edited maps keep the user's edits

- **Rule:** When building from a map the user edited, keep his locations, tech tree, resource amounts and layout exactly; record layout faults as documented exemptions instead of moving his content, and warn before a rebuild replaces editor changes.
- **Why:** A rebuild recentred a user-placed location.
- **Verify:** Provenance check (`tools/provenance.py check MAP --record`).
- **Enforcement:** manual

### BW-DELIVER-FINISHED-MAPS-WITH-PREVIEW: Finished maps are delivered at once with a real top-down preview

- **Rule:** Deliver each finished and checked campaign map as soon as it is done, with the map file and a top-down preview rendered directly from the real map data (no oblique reconstruction). Say what was only checked statically.
- **Why:** Previews were reconstructed obliquely and did not match the map.
- **Verify:** Manual.
- **Enforcement:** manual

### Per-map design note selection in campaign folders
- In a campaign folder holding multiple chapters, every check and `tools/deliver.py` must judge each map strictly by its own Design Note (`Design_Note_<map>.md` / `<map>_Design_Note.md` or chapter prefix), never by concatenating sibling chapter notes. Delivery ZIPs pack only the target map's own Design Note, Self-Review, and Voice Script.

### BW-ATTACK-SOUNDS-FIT: Attacks of modified units keep fitting sounds

- **Rule:** Every modified unit and weapon keeps fitting, audible attack sounds: an attack sound and a separate impact sound where the weapon has one. In a standard map, unit settings cannot change weapons or their sounds; choose a base unit whose attack fits. In an external data mod, keep valid references in iscript.bin, sfxdata.dat and the audio files. Always restore sound after Mute Unit Speech.
- **Why:** Muting sound during dialogue without restoring it leaves combat sounds reduced, and a renamed unit can carry an attack sound that does not fit its role.
- **Verify:** Checks: `check_build_quality`. Requires an ATTACK_SOUND record for each modified armed unit, rejects missing or silent custom audio and unrestored muting; whether a sound fits is judged by listening.
- **Enforcement:** partial

### BW-RESTORE-ALL-SIZE-FIELDS: Restore every size field together

- **Rule:** When a unit or building is restored to stock or "normal" size, restore every size-related field together and verify each effective value against the stock values: the building placement box in tiles, the unit or collision bounding box, and the sprite or graphic size. In a standard map these come from the unit type, so restore the appropriate stock unit type and any trigger-created blockers; in an external data mod, restore the corresponding units.dat fields. Restoring only the visual size can leave a custom larger placement box in place. Tests asserting a size change must check the footprint and the placement size as well, not only the visible size. Where standard Brood War triggers cannot measure these values, list them as manual in-game placement tests.
- **Why:** A building whose visual size was restored kept its custom larger footprint.
- **Verify:** Manual review: compare the placement box and other size data of each restored unit or building with the stock data, and record the placement tests.
- **Enforcement:** manual

### BW-FORCE-ATTACK-FRIENDLY: Units keep the stock ability to force-attack friendly units

- **Rule:** Custom or modified attacking units must be able to force-attack their own and allied units and structures like stock units do. Brood War engine behaviour: a right-click on a friendly unit moves towards or follows it, and units do not automatically attack their own or allied units; an explicit Attack command (A) directed at a friendly unit orders an attack in the stock game. Invulnerable targets cannot be damaged. Standard maps cannot set per-unit attack target filters; a unit type keeps the attack behaviour of its stock type, which an external data mod may change. Do not use triggers or data changes to prevent this explicit attack unless the design note documents the reason. The test map includes a force-attack-on-own-unit check, recorded as a manual in-game step where triggers cannot issue or observe that order. Compare with the stock unit in game.
- **Why:** Triggers or modified data can take away a force attack that stock units allow.
- **Verify:** Manual review: review triggers and unit data and run the force-attack test in game.
- **Enforcement:** manual
