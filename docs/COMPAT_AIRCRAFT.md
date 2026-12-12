# Future aircraft architecture: Immersive Aircraft

Scope: design only. Aircraft content belongs to a later version than 0.4.0.

## Verified (December 2026)
- Latest Forge 1.20.1 release on Modrinth: **1.5.0+1.20.1** (`immersive_aircraft-1.5.0+1.20.1-forge.jar`), with
  one optional dependency and no required ones.
- License **GPL-3.0-only**. The engine is never copied or bundled here.
- The 1.20.1 branch README describes addon helpers: `InventoryVehicleEntity` (abstract vehicle with inventory
  and datapack configuration), `VehicleStat`, `VehicleInventoryDescription`, `SlotRenderer`, `JsonConfig`,
  `NetworkHandler`, `Registration`. Addons may use IA's own `Registration`/`NetworkHandler` instead of Architectury.
- Aircraft became partly data driven in 0.7.0 (model, inventory, weapon mounts); datapack upgrades since 0.6.0.
- Reference addons: Man of Many Planes, Immersive Machinery (Luke100000).

## Still to verify before aircraft work starts
- The JSON paths for aircraft data, the model format the renderer loads, and the renderer/model-loading
  classes in the exact installed JAR.
- Which of the helpers above are public API in 1.5.0+1.20.1 and how stable they are.

## Plan
- A separate addon JAR, **Historical Nations Arsenal — Aircraft**, that hard-depends on Immersive Aircraft and
  on this mod. The main JAR stays loadable without IA.
- Each aircraft subclasses IA's vehicle base and reuses IA flight simulation, inventory, upgrades and networking.
  No parallel physics.
- Aircraft definitions use the shared catalog (`category: aircraft`, `behavior: ia_aircraft`) for metadata,
  dates and references. The addon reads them through `ContentRegistry`.
- Models are built in Blockbench through Blockbench MCP and converted to the format IA expects. The `.bbmodel`
  stays the editable source.
- `compat.aircraft.AircraftCompat` is the detection boundary in the main JAR.
