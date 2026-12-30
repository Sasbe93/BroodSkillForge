# external/ (not shipped)

Third-party or Blizzard files the tools can use. Nothing here is committed. Create the folders as needed.

| Path | What | Public source / how to get it |
|---|---|---|
| `tools/lib/bw/isomtool` (sources in `tools/lib/bw/isomtool_src/external/`) | `isomtool` terrain brush solver built from Chkdraft, RareCpp, StormLib, CascLib (all MIT) | Run `python3 tools/bw/build_isomtool.py`, which automatically clones the pinned commits from `https://github.com/TheNitesWhoSay/Chkdraft`, `https://github.com/TheNitesWhoSay/RareCpp`, `https://github.com/ladislav-zezula/StormLib`, and `https://github.com/ladislav-zezula/CascLib`, builds with CMake, and installs `tools/lib/bw/isomtool` (`isomtool.exe` on Windows). Pass `--casclib-dll` to also build CascLib for `extract_tilesets.py --casc`. Manual steps: `docs/bw-terrain-setup.md`. Required for all BW terrain work. |
| `external/bw/vcod_seeds.txt` | StarEdit VCOD seed table (needed by `tools/lib/bw/sclib.py` to write maps) | Run `python3 tools/bw/extract_vcod.py <any .scx/.scm map>` using any public Brood War `.scx`/`.scm` map (for example from a public ladder map pack), or set `BW_VCOD_SEEDS`. |
| `tools/lib/bw/tileset/` | BW tileset files (`badlands.cv5/.vx4ex/.vr4/.wpe`, `.vf4` optional, ...) | Blizzard game data (no standalone public mirror). Extract from a StarCraft / StarCraft Remastered installation via `python3 tools/bw/extract_tilesets.py --casc <StarCraft folder>` or `--from-folder <CascView export>` (see `docs/bw-terrain-setup.md`). Required for all BW terrain work. |
| `external/bwapi/` | Optional BWAPI source (unit/weapon tables) | `git clone https://github.com/bwapi/bwapi`; only needed to rebuild `data/bw/*.json` (already bundled). |
| `external/bwmapimage/` | Optional [bwmapimage](https://github.com/msikma/bwmapimage) renderer and its classic Brood War graphics | Install as described in `docs/bw-terrain-render.md`; set `BWMAPIMAGE` for another location. |
| `external/refmaps/bw/set/` | Optional reference ladder maps (`*.scx`/`*.scm`) | Download current ladder map packs (for example from the ASL / public ladder map pool); only needed to recalibrate thresholds (measurements are already bundled in `data/`). |

Environment overrides: `BW_VCOD_SEEDS`, `ISOMTOOL` (`isomtool` binary, default `tools/lib/bw/isomtool[.exe]`).
