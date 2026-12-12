# Blockbench MCP workflow

Every new original 3D model is made through the real Blockbench MCP
(github.com/sosadly/blockbench-mcp, MIT). Placeholder models are not acceptable.

## Setup (done 2026-12-11)
- Server: `C:\tools\blockbench-mcp` (v0.5.0, commit f0d67e9), `npm install --ignore-scripts`, `npm run build`.
- Plugin: `blockbench_mcp.js` v0.5.0 installed in Blockbench 5.2.4. It listens on 127.0.0.1:8787 while
  Blockbench is open.
- Registration: `.mcp.json` in this folder registers the `blockbench` server for Claude Code. Its tools appear
  natively in sessions started after that file was added.
- `tools/bbmcp.mjs` is a small command-line client for the same MCP server (same tools, same plugin), used when
  the native tools are not loaded in a session:
  `node tools/bbmcp.mjs <tool> '<json>'`, `node tools/bbmcp.mjs <tool> @args.json`,
  `--list [filter]`, `--schema <tool>`. Screenshots and textures are saved under `build/bbmcp/`.

## Workflow per clothing piece
1. Find visual references (museum catalogue, period photographs) and add them to `docs/REFERENCES_GERMANY.md`
   and to the item definition.
2. `new_project` (format `bedrock`), `plan_model` (kind `prop` for single pieces), then bones named after the
   vanilla parts they follow: `head`, `body`, `right_arm`, `left_arm`, `right_leg`, `left_leg`.
   In Blockbench's own coordinates the model faces −Z and its right side is +X; pivots are
   head/body (0,24,0), right_arm (5,22,0), left_arm (−5,22,0), right_leg (1.9,12,0), left_leg (−1.9,12,0).
3. `add_cubes`, then `screenshot_views` from front, side and three-quarter, and fix what looks wrong.
4. Thin detail cubes get a whole-unit depth (`execute_script` with `tools/thicken_details.js`) so box UV gives
   whole pixels in game.
5. `pack_uv` with `mode: box` (the in-game loader needs box UV), `create_texture`, then `detail_cubes` with the
   paint rules saved next to the project as `art/blockbench/clothing/<id>.paint.json` (literal colours, so a
   repaint does not need the session's palette).
6. `tools/bb_export.sh <id>` saves `art/blockbench/clothing/<id>.bbmodel`, exports
   `assets/.../geo/armor/<id>.geo.json` and copies the texture to `textures/models/armor/<id>.png`.
   `tools/bb_refinish.sh <id> <paint.json>` repacks, repaints and re-exports an open project.
7. Draw the 16×16 inventory icon as a text grid in `art/icons/<id>.txt` and build it with
   `python -I tools/pixelart.py <textures/item dir> art/icons/<id>.txt`.
8. Add the definition, item model, EN/TR names and ledger entry with `python -I tools/add_items.py <spec.json>`.
9. `gradlew build` (runs the content validator), then check in game:
   `python -I tools/render_test_setup.py <head> <chest> <legs> <feet>` and
   `gradlew runClient -PhnaRenderTest -PhnaRecruits`. The test world puts the set on an armor stand, three
   zombies and two Recruits soldiers. `tools/capture_game.ps1` saves a screenshot of the game window.

## Weapons and equipment (0.3.0)
- `python -I tools/bb_weapon.py <id>`: loads the WW2 Arsenal starting model, converts it to Bedrock, groups cubes into
  the animation bones named in `art/blockbench/specs/weapons.py`, box-UVs and paints it, adds `fire`/`reload`
  animations, then saves `art/blockbench/weapons/<id>.bbmodel` and exports geometry, animations, texture and the
  held-item model (display transforms kept from the source).
- New props (grenade, ammunition, equipment): `python -I tools/bb_build.py art/blockbench/specs/<id>.json all` with
  `"kind": "equipment"` or `"weapons"` and a `display` block. Equipment specs come from
  `art/blockbench/specs/gen_equipment.py`.
- In-game checks: `python tools/render_test_setup.py --weapons <held> <items...>` (camera tour of stands, frames and
  first person), run with `-PhnaAnimPreview=reload` to loop an animation, or `--firetest` with `-PhnaDevFire=40`
  to make tagged mobs fire through the server path.

## How the game loads these models
`client/armor/GeoArmorModels` reads the exported Bedrock geometry and builds a vanilla `HumanoidModel`
(bones attach to the matching vanilla part, so all vanilla, Recruits and Workers animations move the clothing).
Recruits' villager-look soldiers have a head that is 2 units taller; `ClientClothing` measures the wearer's
armor head box and builds a raised variant of the head part for them.

## Reusable material from WW2 Arsenal (C:\WW2 Fabric, read-only)
That project targets Fabric for Minecraft 26.2, so its code is not used. Its 50 `.bbmodel` sources can be
opened as references. They are never edited in place.
