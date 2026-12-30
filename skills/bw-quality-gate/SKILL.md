---
name: bw-quality-gate
description: Use before delivering any Brood War map built with BroodSkillForge - self-review, opening review, delivery gate, rule traceability, provenance record and the honest report.
---
# Quality gate and delivery

Files: `docs/quality-system.md`, `docs/quality-bar.md`, `docs/checklists/pre-build.md`, `docs/checklists/pre-delivery.md`, `docs/review-prompt.md`, `docs/provenance.md`.

> **Examples are for learning, never for copying.** Do not copy layout, terrain, story, names, numbers or triggers from any example mission, note or case (good or bad). Take only the principle. Accidentally reusing a few general ideas is fine.

## Do this
1. Log every prompt that changes a map (`tools/provenance.py add-prompt`); write "unknown" for what you do not know.
2. `python3 tools/bw/predelivery_check.py MAP` and `python3 tools/bw/opening_review.py MAP --timeline`; read the opening as the player.
3. Fill `templates/Self_Review_template.md` with concrete names, places and times of this map; no shortcut admissions, no padding.
4. `python3 tools/deliver.py output/<map>.scx`. Deliver only the ZIP. A FAIL blocks delivery; never edit a check to pass, never call a FAIL "known".
5. User-edited maps: import with `scximport.load_scx` (repairs black tiles), keep his edits, warn before a rebuild.
6. Optional: independent review with `docs/review-prompt.md`.
7. Report honestly: static, simulated or seen in game.

Before delivery, follow `docs/bw-build-quality.md` to verify the final file, warnings, variants, optional runtime tests, computer AI plans and sound muting.
