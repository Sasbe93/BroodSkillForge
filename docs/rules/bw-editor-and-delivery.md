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
- **Visual QA:** Before delivery, render and review the key-location crops required by BW-KEY-LOCATION-VISUAL-REVIEW (`docs/bw-terrain-render.md`). Keep the existing previews. Static renders are not in-game proof.

### Per-map design note selection in campaign folders
- In a campaign folder holding multiple chapters, every check and `tools/deliver.py` must judge each map strictly by its own Design Note (`Design_Note_<map>.md` / `<map>_Design_Note.md` or chapter prefix), never by concatenating sibling chapter notes. Delivery ZIPs pack only the target map's own Design Note, Self-Review, and Voice Script.

### BW-MUTED-SOUND-RESTORED: Sound muted by a trigger is restored

- **Rule:** When a trigger uses Mute Unit Speech, for example during dialogue, a later trigger restores normal sound with Unmute Unit Speech for that player. Mute Unit Speech also reduces combat sound effects to half volume.
- **Why:** Muting sound during dialogue without restoring it leaves combat sounds reduced for the rest of the mission.
- **Verify:** Checks: `check_build_quality`. Fails when Mute Unit Speech is never followed by Unmute Unit Speech for that player.
- **Enforcement:** automated
