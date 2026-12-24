# VibeBroodForge info: what this forge can do

A rough overview of the capabilities in this repository. Legend: ✅ mature · 🟡 basics only · ⏳ planned.

- ✅ **Campaign and ranked map design:** campaign missions and ranked/melee maps (`docs/bw-campaign-design.md`, `docs/bw-map-design.md`, `docs/bw-ranked-maps.md`).
- ✅ **Triggers:** mission builders and trigger simulation (`tools/lib/bw/missionkit.py`, `tools/bw/trigsim.py`), opening review of the first minutes (`tools/bw/opening_review.py`).
- ✅ **Story and briefings + voice:** story delivery, briefings and dialogue (`docs/rules/bw-story-briefing-and-voice.md`, `tools/bw/check_story_delivery.py`) with TTS voiced lines and briefings (`docs/voice-delivery-markup.md`).
- ✅ **Top-down renders:** map renders from the tileset data (`tools/lib/bw/sclib.py`, packed by `tools/deliver.py`).
- ✅ **Reference metrics and tech data:** reference map metrics (`data/reference_metrics/`) and Brood War tech data (`data/bw/tech/`).
- ✅ **Feedback loop:** design feedback goes into rules and checks; sanitized, consent-gated error and playtest reports (`docs/feedback-loop.md`).
- 🟡 **AI:** checks of the stock AI scripts and computer players only (`tools/bw/check_computer_ai.py`, `tools/bw/check_script_player_ai.py`, `data/bw/aiscripts.json`).

All checks are static or simulated unless a map was tested in game; static checks are not proof that a map works in game.
