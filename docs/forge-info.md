# BroodSkillForge info: what this forge can do

A rough overview of the capabilities in this repository. Legend: ✅ mature · 🟡 basics only · ⏳ planned.

**AI-assisted:** you make the creative decisions and the agent helps with checks, technical work, reviews and fixes. **Creative:** the agent itself becomes creative and designs or writes the content. Capabilities that work both ways are listed in both parts.

The overview shows the parts chosen at installation (`feedback/forge-install.json`, `docs/install-options.md`); without that file it shows all parts.

## 1. AI-assisted

- ✅ **Campaign and ranked map design:** the agent checks and reviews campaign missions and ranked/melee maps that you design (`docs/bw-campaign-design.md`, `docs/bw-map-design.md`, `docs/bw-ranked-maps.md`).
- ✅ **Triggers:** the agent builds triggers from your instructions (mission builders in `tools/lib/bw/missionkit.py`), simulates them (`tools/bw/trigsim.py`), reviews the opening minutes (`tools/bw/opening_review.py`) and fixes bugs.
- ✅ **Story and briefings + voice:** the agent checks and polishes your story, briefings and dialogue (`docs/rules/bw-story-briefing-and-voice.md`, `tools/bw/check_story_delivery.py`) and turns lines you wrote into TTS voiced lines and briefings (`docs/voice-delivery-markup.md`).
- ✅ **Top-down renders:** map renders from the tileset data (`tools/lib/bw/sclib.py`, packed by `tools/deliver.py`).
- ✅ **Reference metrics and tech data:** reference map metrics (`data/reference_metrics/`) and Brood War tech data and tech-tree charts (`data/bw/tech/`).
- ✅ **Feedback loop:** design feedback on your maps is reviewed and goes into rules and checks; sanitized, consent-gated error and playtest reports (`docs/feedback-loop.md`).
- 🟡 **AI:** checks of the stock AI scripts and computer players only (`tools/bw/check_computer_ai.py`, `tools/bw/check_script_player_ai.py`, `data/bw/aiscripts.json`).

## 2. Creative

- ✅ **Campaign and ranked map design:** the agent designs campaign missions and ranked/melee maps itself (`docs/bw-campaign-design.md`, `docs/bw-map-design.md`, `docs/bw-ranked-maps.md`).
- ✅ **Triggers:** the agent writes the triggers and mission flow of its missions (`tools/lib/bw/missionkit.py`).
- ✅ **Story and briefings + voice:** the agent writes the story, briefings and dialogue and voices them with TTS (`docs/rules/bw-story-briefing-and-voice.md`, `docs/voice-delivery-markup.md`, `docs/campaign-design-catalog.md`).
- ⏳ **Tech-Tree-Maker:** optional companion app for drawing tech trees (editor, PDF, PNG and SVG export). Not bundled with this repository; installed only if chosen at installation.

All checks are static or simulated unless a map was tested in game; static checks are not proof that a map works in game.
