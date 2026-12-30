# Full-resolution terrain renders with bwmapimage

[bwmapimage](https://github.com/msikma/bwmapimage) is the separately installed tool for the required visual QA before delivering a Brood War map. It draws the actual terrain from the map's tileset graphics at 32 pixels per tile, together with preplaced units, buildings, resources and doodads. A 640×480 crop therefore shows the terrain at the classic game's screen size and pixel scale. It is not a minimap or a schematic diagram.

Use it for campaign missions and ranked maps, in addition to the existing top-down preview and embedded minimap ([BW-DELIVER-FINISHED-MAPS-WITH-PREVIEW](rules/bw-editor-and-delivery.md), [GEN-TOP-DOWN-PREVIEW](rules/general.md)). It does not replace those previews or the delivery gate.

## Install

Requires Git, Node.js (18.17 or later within 18, 20.3 or later within 20, or 21 and later) and npm. Run from the BroodSkillForge repository root:

```bash
git clone https://github.com/msikma/bwmapimage external/bwmapimage
git -C external/bwmapimage checkout 9eff8ee
cd external/bwmapimage
npm install --include=dev
npm run build
cd ../..
```

The checkout pins the upstream version tested with this wrapper. To install elsewhere, set `BWMAPIMAGE` to that directory or pass `--bwmapimage DIR` to the wrapper. Keep `external/bwmapimage` out of commits; `external/` is git-ignored except for its README.

No separate StarCraft installation or GPU is needed for rendering. bwmapimage installs the classic free-to-play Brood War tileset and unit graphics automatically through its `@dada78641/bwmapgfx` dependency (all eight tilesets). These graphics remain the property of Blizzard Entertainment. The upstream code itself is MIT-licensed.

At the tested upstream revision, the built library entry is `dist/index.js`, while the package metadata points to `dist/lib/`, and the CLI declared in that metadata is not built. The wrapper below loads the built library directly. The older package published on npm as `@dada78641/bwmapimage` has a different release history; use the source installation above.

## Render

Render the exact final saved map:

```bash
python3 tools/bw/render_terrain.py output/MyMap.scx \
  --out-dir output/terrain_render/MyMap \
  --crop main:20,103 --crop choke:46,73 --crop expansion:28,69
```

Replace the example crop coordinates with locations on your map. Each `--crop NAME:X,Y` is centered on tile X,Y, counted from the top-left corner, and produces an unscaled 640×480 PNG. Crops near an edge are shifted inward to stay on the map.

Output:
- `MyMap_terrain.png`: the whole map at full resolution (128×128 tiles = 4096×4096 pixels);
- `MyMap_crop_main.png`, `MyMap_crop_choke.png`, etc.: one file per requested crop.

Existing output files are kept unless `--overwrite` is passed. Use a fresh output directory after rebuilding a map so that old crops are not mistaken for the current version. If a full-map image is too large to send, also save a downscaled overview, but take all detail crops from the full-resolution image.

If Node.js or bwmapimage is missing, the wrapper exits with code 3 and explains how to install it. It does not create a substitute image. Install the renderer and rerun the required review; until then, state that full-resolution terrain was not reviewed. Other rendering or input errors exit with code 1.

## Automatic key-location crops

Before delivering a campaign or ranked map, render the exact final saved map with:

```bash
python3 tools/bw/render_terrain.py output/MyMap.scx --key-locations --out-dir output/terrain_render/MyMap_keys
```

The wrapper reads the map data and selects:

- start locations and other preplaced resource depots (enemy or allied bases);
- clusters of mineral fields, geysers and prebuilt gas buildings, marking clusters away from bases as expansions;
- ramps, from ramp-sized doodad tiles that connect different elevations, and a selection of narrow passages between unwalkable terrain (up to six, nearest to bases and resources);
- named locations (MRGN) referenced by triggers, such as objectives, rescue points and spawn or attack targets.

Nearby centres are merged into one 640×480 crop, keeping every reason. Existing start, base and resource crops keep their framing so that their mineral lines remain visible.

The output directory contains the full map, the crops, `MyMap_key_locations.json` and `MyMap_key_locations.md`. Both indexes list each crop, its coordinates and why it was selected. Read the notes in the index: they report skipped or limited selections, for example when tileset data is missing. Add `--crop NAME:X,Y` for any other important scene. If the renderer is missing, this mode exits with code 3 and writes nothing.

Ramp and chokepoint detection is heuristic. Some narrow gaps along cliffs may be reported as chokepoints, and some important passages may be missed. Use the full map to find any places that need additional crops. Trigger locations are not outlined in the images; use the bounds in the JSON index. Zones larger than one crop need to be checked on the full map as well.

## Visual review

**BW-KEY-LOCATION-VISUAL-REVIEW:** Before delivery, render the key-location crops of the final map and visually review **every** crop for design quality:

- chokepoints and ramps are readable, connect the intended areas and are not blocked;
- bases have a sensible layout with space for workers, movement and construction;
- minerals and gas are placed sensibly and are accessible;
- doodads do not clutter bases, resources or passages, and do not repeat unnaturally;
- tileset and terrain transitions, including cliffs, are natural and have no hard seams;
- objective, rescue and spawn sites are visible and sensible.

Fix problems in the map, rebuild and render the final file again. Do not deliver the map as reviewed if this review could not be completed.

1. Look at the whole map for layout, terrain transitions, repeated patterns and empty areas.
2. Look at full-resolution crops of each main base, important chokepoints and ramps, expansions and other key scenes.
3. Check cliff seams, ramp connections, mineral and gas placement, overlapping units and doodads, and whether passages read clearly.
4. Fix problems in the map itself, rebuild and render again.

Static renders are not in-game proof. A rendered image is an offline visual aid. It is not an in-game test and replaces no static check or trigger simulation.

## Limits

- Classic pixel graphics only; StarCraft: Remastered HD graphics are not supported. Classic terrain can look dark.
- Creep that spreads during the game is not generated; Zerg buildings can therefore appear on bare ground.
- Player colors are fixed by the underlying renderer; map-specific player colors are not applied.
- Units and doodads are drawn as static sprite frames. Facing, unit states, animations, burrowing, cloaking and overlap order can differ from the game.
- No fog of war, game interface or changes caused by triggers. Start location markers may be drawn, unlike in the running game.
- The image does not show walkability, buildability or pathing reliably for every tile. Use the existing placement and reachability checks for those.
- Full-resolution images of large maps need substantial memory and disk space.

Do not commit bwmapimage, its graphics or rendered maps to this repository. When delivering images to the user, label them as offline renders.

## Selftest

```bash
python3 tools/bw/selftest_render_terrain.py
python3 tools/bw/selftest_terrain_keylocs.py
```
