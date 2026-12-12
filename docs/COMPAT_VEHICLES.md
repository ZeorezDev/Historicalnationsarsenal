# Future ground vehicle architecture: Immersive Vehicles / MTS

Scope: design only. Vehicle content belongs to a later version than 0.4.0.

## Verified from the MTS wiki (December 2026)
- Assets must live in `assets/<packid>/`. Default layout:
  - definitions `assets/<packid>/jsondefs/<type>/…/component.json`
  - models `assets/<packid>/objmodels/<type>/component.obj`
  - textures `assets/<packid>/textures/<type>/component.png`
  - item textures and item JSON in `textures/items/` and `models/item/`; sounds and `language/` alongside
- Definition types: vehicles, parts, bullets, panels, instruments, decors/blocks, roads, poles/signs,
  custom items, skins.
- Models must be **OBJ** with a **single PNG texture** each, no concave faces, objects rather than groups,
  power-of-two textures recommended. `#`-prefixed objects are hidden in bench display; `&`-prefixed objects
  are lights.
- Official pack repository: github.com/DonBruce64/MTSOfficialPack. The core repo has a `mcinterfaceforge1201` module.

## Still to verify before vehicle work starts
- Exact Forge 1.20.1 release, its dependencies and license (core mod and official pack).
- Whether a 1.20.1 pack needs its own `mods.toml`, or only a jar in `mods/`, and the `packdefinition` file.
  The wiki says packs no longer need compiling and links a "Porting Packs to 1.20.1" page.
- Field schemas for vehicle, part and animation JSON.

## Plan
- A separate **Historical Nations Arsenal — MTS vehicle content pack**, because MTS loads content packs and not
  Forge entities. Reliability wins over a single JAR.
- MTS provides driving, collision, passengers, fuel, damage and repair. This mod adds none of them.
- Models are built in Blockbench through Blockbench MCP and exported to OBJ, keeping UVs, one atlas per vehicle.
- Catalog entries (`ground_vehicle` / `armored_vehicle`, `behavior: mts_vehicle`) carry dates and references.
  A build step generates the MTS JSON definitions from them.
- `compat.vehicles.VehicleCompat` is the detection boundary in the main JAR.
