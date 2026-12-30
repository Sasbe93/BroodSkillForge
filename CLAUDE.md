@AGENTS.md

## Claude Code
The import above loads `AGENTS.md`, the single entry point for this repository. Follow its mandatory workflow:
design note first, `docs/lessons.md` and `docs/quality-bar.md`, and deliver only what `python3 tools/deliver.py MAP`
packs (0 FAIL). Do not add rules here; add them to `AGENTS.md` or the guides so every agent gets them.

Every agent changing rules, checks, tools or docs must load and follow `skills/skillforge-updates/SKILL.md` before changing anything.
