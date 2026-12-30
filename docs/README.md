# Knowledge base index

Everything an agent needs, in one place. `AGENTS.md` (repository root) is the mandatory entry point and wins on any difference.
The ten parts of an exportable agent and where they live in this repository:

| Part | Where |
|---|---|
| System prompt (role, identity, rules, goals) | `AGENTS.md`; pointers `CLAUDE.md`, `GEMINI.md`, `.cursor/rules/broodskillforge.mdc`, `.github/copilot-instructions.md` |
| Instructions | `AGENTS.md` (mandatory workflow), `docs/checklists/pre-build.md`, `docs/checklists/pre-delivery.md` |
| Forge info | `forge-info.md` (rough capability overview; shown when the user writes the forge info command, see `AGENTS.md`) |
| Skills | `skills/` (`skills/README.md` lists them) |
| Workflows | `docs/workflows.md`, `AGENTS.md` "Campaign mission" |
| Knowledge base | this page: the guides below, `data/`, `catalogues/`, `templates/` |
| Decision logic | `docs/decision-logic.md` |
| Tools | `tools/README.md`, `docs/tools-overview.md` (every script), `DEPENDENCIES.md` |
| Memory (experience and context) | `docs/rules/` (every rule with why, verify, enforcement), `docs/lessons.md` (working mistakes) |
| Examples (good and bad work) | `examples/good-vs-bad/`, `templates/` (worked design note), `tools/bw/examples/` and `docs/bw-example-missions.md` (pipeline examples, structure only) |
| Quality control | `docs/quality-system.md`, `docs/quality-bar.md`, `docs/rules/traceability.md`, `docs/review-prompt.md`, `tools/deliver.py` (gate), `tools/selftest_*.py` |

> **Examples are for learning, never for copying.** Never copy layout, terrain, story, names, numbers or triggers from an example.

## Guides (Brood War)
| File | Topic |
|---|---|
| `bw-campaign-design.md` | Campaign rules, rule levels, objectives, rewards, briefing and voice, tech |
| `bw-map-design.md` | General map design: terrain, resources, bases, doodads, paths |
| `bw-terrain-setup.md` | isomtool and tileset files |
| `bw-terrain-render.md` | Full-resolution terrain renders with bwmapimage for visual QA |
| `bw-mission-rules.md` | Mission rule index |
| `bw-example-missions.md` | The example missions (structure only) |
| `bw-ranked-maps.md` | Ranked and melee maps |
| `funmap-patterns.md` | Optional UMS / fun-map design patterns per type, with sources |
| `campaign-design-catalog.md` | Gameplay and story pattern catalogue (inspiration only) |
| `voice-delivery-markup.md` | Voice delivery markup |

## Setup
| File | Topic |
|---|---|
| `install-options.md` | Installation mode (complete or specific), question list, recorded choices in `feedback/forge-install.json` |

## Process and quality
| File | Topic |
|---|---|
| `lessons.md` | Working mistakes and how to avoid them |
| `quality-bar.md`, `quality-system.md`, `review-prompt.md` | What delivery quality means, the gate, independent review |
| `bw-build-quality.md` | Final-file evidence, variants, computer AI plans and sound muting |
| `provenance.md` | Provenance record |
| `decision-logic.md`, `workflows.md`, `tools-overview.md` | Decisions, step lists, every tool |
| `rules/` | One file per topic (`bw-terrain-and-doodads`, `bw-bases-and-resources`, `bw-enemies-ai-and-difficulty`, `bw-story-briefing-and-voice`, `bw-triggers-and-objectives`, `bw-editor-and-delivery`, `general`); `rules/traceability.md` is the generated rule-to-check table |
| `checklists/` | Pre-build and pre-delivery checklists |
| `feedback-loop.md`, `feedback-report.schema.json`, `fix-agent-prompt.md` | Sanitized, consent-gated error feedback loop, JSON schema, and ready-for-fix PR prompt |
