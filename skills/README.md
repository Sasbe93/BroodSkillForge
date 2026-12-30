# Skills

Self-contained skill files (`SKILL.md` with YAML frontmatter: `name` and a `description` that says when to use it) for
agents that load skills (Cursor, Claude Code and others). Each skill is short and points to the guides, rules, tools
and checks of this repository. `AGENTS.md` stays the single mandatory entry point; the skills split its content by task.

| Skill | Use it when |
|---|---|
| [`bw-campaign-maps`](bw-campaign-maps/SKILL.md) | planning, building, fixing or delivering a Brood War campaign mission or campaign (`.scx`) |
| [`bw-map-design`](bw-map-design/SKILL.md) | designing terrain, bases, resources, doodads, ramps and paths of any Brood War map |
| [`bw-ranked-maps`](bw-ranked-maps/SKILL.md) | building and checking ranked/melee maps |
| [`bw-quality-gate`](bw-quality-gate/SKILL.md) | self-review, the delivery gate, provenance and honest reporting |
| [`bw-tech-tree-layout`](bw-tech-tree-layout/SKILL.md) | drawing, laying out, reviewing or fixing a Brood War tech tree chart (tiers, placement, researches, badges, requirement edges, self-review checklist) |
| [`bw-feedback-and-learning`](bw-feedback-and-learning/SKILL.md) | handling playtest feedback, learning mode, keeping examples current |
| [`skillforge-updates`](skillforge-updates/SKILL.md) | changing, fixing or reviewing the rules, checks, tools or docs of this repository (mandatory before any such change) |

**Rule for every skill: examples are for learning, never for copying.** Do not copy layout, terrain, story, names,
numbers or triggers from any example mission, design note or good/bad case. Take only the principle. Accidentally
reusing a few general ideas is fine. See `examples/good-vs-bad/README.md`.

The decision rules behind the skills are in `docs/decision-logic.md`, the step lists in `docs/workflows.md`.

**Idea feasibility briefing (every skill):** when the user proposes an idea or approach, first tell them what the game and its editor can and cannot do for it (hard limits, what works, partial options with trade-offs, realistic alternatives) and let them choose before building (`GEN-IDEA-FEASIBILITY-BRIEFING`, `docs/rules/general.md`).

**Research before building an unfamiliar aspect (every skill):** before working in an area not done before, research how it is done correctly (stock files and data, editor and format docs, community references), design an own comparison against the reference, and record the findings as rules and checks before or while building (`GEN-RESEARCH-BEFORE-BUILDING`, `docs/rules/general.md`).
