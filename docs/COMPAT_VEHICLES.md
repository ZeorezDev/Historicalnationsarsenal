# Ground vehicles: Immersive Vehicles (MTS) content pack and HNC ownership

State in 0.7.0: implemented. Twelve German vehicles ship as a separate MTS content pack; the main mod adds the
assembly kits, HNC ownership and the help screen. See [CONTENT_CATALOG.md](../CONTENT_CATALOG.md) for the list and
[HISTORICAL_REFERENCES.md](../HISTORICAL_REFERENCES.md) for dimensions and sources.

## Distribution
- `historical_nations_arsenal-0.7.0.jar` — main mod. MTS is optional for it.
- `hna_german_vehicles-0.7.0.jar` — MTS content pack (mod id `hna_de`, requires MTS 23.0.0+ and Arsenal 0.7.0+). It
  holds JSON definitions, OBJ models, textures, icons and language files, plus one empty `@Mod` class because Forge
  exposes a JAR's files to MTS only for constructed mods. Built by `gradlew buildVehiclePack` (part of `build`).
- Immersive Vehicles itself is never bundled (All rights reserved).

## Pipeline
1. `vehicles/specs/gen_<vehicle>.py` writes a Blockbench MCP build spec at 1:1 scale (`vehicles/specs/vb.py` helpers).
2. `tools/bb_vehicle.py <spec> all` drives Blockbench through Blockbench MCP: plan, build in passes, `check_model` until
   0 issues, UV, texture, paint, save `.bbmodel` to `art/blockbench/vehicles/`, export OBJ and PNG into the pack.
3. `vehicles/defs/<vehicle>.py` holds the MTS definition (seats, wheels, engine, doors, lights, collision, connections,
   variants) with dates and references; `vehicles/gen_pack.py <version>` writes the pack and the kit items.
4. Each vehicle is crafted in MTS from its assembly kit, which is produced in Create factories (`ProductionPlan`).

## Ownership (main mod)
- MTS has keys and locks but no owner. HNA keeps `data/hna_vehicles.dat`, keyed by the MTS vehicle UUID.
- Placing a vehicle registers it to the placing player. Kinds: private (player), municipal (HNC town; mayor manages),
  state (HNC nation; leader and high command manage, military commanders may drive). Up to 32 named drivers.
- Every right-click on a vehicle or part reaches the server as one MTS packet (`PacketEntityInteract`); the mixin
  checks it before MTS acts. Refused: driver's seat, storage, doors and panels, part fitting, wrench and other tools.
  Passenger seats stay open unless the vehicle is MTS-locked (`openPassengerSeats`). A tick guard removes an
  unauthorised player from a driver's seat reached by changing seats. Attacks are left to MTS's damage rules.
- HNC is read on every check (towns, mayors, nations, offices, wars). `warSeizure` (off by default) lets the enemy side
  of an ongoing HNC war use the vehicle.
- Operators (level 3) bypass the checks when `operatorBypass` is on and can register old vehicles with `/hna vehicle claim`.

## Controls
`/hna vehicle help` opens a help screen in English or Turkish: getting in and out, engine, driving keys (MTS defaults:
W/S/A/D, R/F gears, N parking brake, U panel), changing seats, refuelling, storage, repairs and ownership.

## Limits
- MTS `carSpeedFactor` (0.35 by default) scales all speeds; definitions use plausible game values, not specifications.
- The trailer couples through MTS tow connections; coupling while driving was not tested in 0.7.0.
- Aircraft are not part of this pack (see COMPAT_AIRCRAFT.md).
