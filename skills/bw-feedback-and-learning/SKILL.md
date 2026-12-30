---
name: bw-feedback-and-learning
description: Use when the user reports a problem or gives playtest feedback on a Brood War map built with BroodSkillForge, or says "learning mode" - classify feedback, fix the root cause in the repository, do not rebuild delivered maps unless asked, re-check good examples.
---
# Feedback and learning mode

Files: `AGENTS.md` ("Feedback"), `docs/lessons.md`, `docs/decision-logic.md` (section 6), `docs/workflows.md`, `examples/good-vs-bad/README.md`.

> **Examples are for learning, never for copying.** Do not copy layout, terrain, story, names, numbers or triggers from any example mission, note or case (good or bad). Take only the principle. Accidentally reusing a few general ideas is fine.

## Do this
1. Classify the feedback: game rule (guide + rule in `docs/rules/`), working mistake (`docs/lessons.md`), measurable property (a check with a known-bad and a known-good fixture in `predelivery_check.py`).
2. Learning mode or "I only tell you": do not rebuild or redeliver that map. Find the root cause, fix the library, builder or check, and say so.
3. State the general rule first (defect class, scope, correct behaviour); the observed case is only an example. Check the whole class and neighbouring variants: which other races, units, buildings, triggers, objectives or mission types share the property? Name them in the issue, and assert the general property in checks/selftests across variants. Generalize a too-specific open issue instead of filing a second narrow one.
4. Re-check the good examples against the new rule or check (`python3 tools/selftest_examples.py`). A good example that now fails moves to the bad examples with the reason and is replaced by a better one.
5. Rerun `python3 tools/selftest_agent_setup.py`, the selftests and `python3 tools/check_rule_traceability.py`; commit in English.
6. When filing a forge issue (forge-lesson or quality-feedback) about a problem from unit or mission tests: If you already solved the problem, state the root cause and the exact solution in the issue. Mark it with `--solved yes` in `tools/feedback/report.py add` (or `tools/feedback/submit.py --solved yes`); the tools refuse a solved report whose root cause or fix is empty.
