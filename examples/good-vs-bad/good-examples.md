# Good examples

Learn the principle; **do not copy** layout, terrain, story, names, numbers or triggers (`examples/good-vs-bad/README.md`).
The registry is `good_examples.json`; `python3 tools/selftest_examples.py` re-checks every entry against the current checks.

| ID | File | What it teaches |
|---|---|---|
| GOOD-BW-DESIGN-NOTE | `templates/Design_Note_example_bw_mission.md` | A complete design note with concrete lines for its own mission |
| GOOD-BW-NOTE-GLASS-REEF | `tools/bw/examples/ex_glass_reef_Design_Note.md` | No-base hero squad mission note |
| GOOD-BW-NOTE-LAST-LIGHT | `tools/bw/examples/ex_last_light_Design_Note.md` | Survive mission note with waves from several sources |
| GOOD-BW-NOTE-CINDER-RUN | `tools/bw/examples/ex_cinder_run_Design_Note.md` | Rescue-and-return note |
| GOOD-BW-NOTE-THORN-ROAD | `tools/bw/examples/ex_thorn_road_Design_Note.md` | Escort note |
| GOOD-BW-NOTE-RELAY-WATCH | `tools/bw/examples/ex_relay_watch_Design_Note.md` | Capture-and-hold note |
| GOOD-BW-NOTE-HASK-HUNT | `tools/bw/examples/ex_hask_hunt_Design_Note.md` | Boss-hunt note |
| GOOD-BW-NOTE-EMBER-PACT | `tools/bw/examples/ex_ember_pact_Design_Note.md` | Multi-phase note |

How they are checked now: the gate's required lines, the design brief, the exception reasons and English text (static, on every
run), plus a full build and predelivery run with `--full` (needs the external tools; see `docs/bw-example-missions.md`).
The examples sit below the quality band on purpose (`QUALITY_BAND_OK:`); a real mission does not copy that line.

## Examples that were moved to bad
None yet. When one is moved, it is listed in `good_examples.json` (`moved_to_bad`) with the reason and the replacement.
