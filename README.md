# Historical Nations Arsenal

Historical equipment, uniforms and weapons (1936–1950) for the **Hearts of Steel II** server.
Forge 1.20.1 · Forge 47.4.28 · Java 17 · mod ID `historical_nations_arsenal`.

Historical Nations Core (HNC) remains the only geopolitical authority: nations, citizenship, manpower,
military recruitment, territory, economy and the historical calendar all stay in HNC. This mod adds
equipment content and reads HNC; it never creates factions, citizens, soldiers or a second calendar.

## Status
The current local development build is **0.13.0**. British Empire Phase II adds 127 British and Commonwealth ground vehicles in the separate `hna_british_vehicles` pack ([pictures](docs/british/vehicles/cars.jpg), [catalogue](CONTENT_CATALOG.md)). British Empire Phase I adds seven equipment profiles, 146 items and 33 personnel sets. Use `/hna profile select united_kingdom` as a national official. [Player sets](docs/british/loadouts.jpg) · [Range recording](docs/british/range.mp4) · [Production and issue](CONTENT_CATALOG.md) · [Installation](COMPATIBILITY.md) · [Local tests](DEVELOPMENT_PROGRESS.md)

For the earlier Soviet expansion, select the Soviet Union in `/hna profile`. The Soviet expansion is complete in five phases. See the [naval guide](docs/NAVAL.md), [ship gallery](docs/soviet/naval/gallery.jpg), [Soviet equipment catalogue](CONTENT_CATALOG.md), [Minecraft preview](docs/soviet/collection.png) and [test results and remaining checks](DEVELOPMENT_PROGRESS.md). Open the [crew and commercial fishing guide](docs/CREW.md) or watch the [gameplay capture](docs/crew/HNA-0.11.0-gameplay.mp4). Press K beside the vehicle and Shift+K to edit the selected route. See the [naval guide and test record](docs/NAVAL.md) and [Z1 gameplay](docs/naval/HNA-0.10.0-Z1.mp4). See the [aviation guide](docs/AVIATION.md), the [armour guide in English and Turkish](docs/ARMOUR.md), [development progress](DEVELOPMENT_PROGRESS.md), [vehicles](docs/COMPAT_VEHICLES.md), [factory production](docs/INDUSTRY.md) and [technology and licenses](docs/TECHNOLOGY.md).

| Version | Scope | State |
|---|---|---|
| 0.1.0 | Core architecture & registry | **Built and verified** (JAR, validator, dedicated server with/without HNC) |
| 0.2.0 | German uniforms | **Built and verified**: 67 clothing items, 27 sets (docs/GERMANY_CLOTHING_SETS.md) |
| 0.3.0 | German weapons & equipment | **Built and verified**: 10 weapons, 3 ammunition types, 11 equipment items (docs/CATALOG_GERMANY_WEAPONS.md) |
| 0.4.0 | Recruits integration & loadouts | **Built and verified**: Recruits soldiers use HNA firearms and field equipment; 15 German loadouts (docs/RECRUITS_INTEGRATION.md) |
| 0.5.0 | Technology and licensing | Development checkpoint (docs/TECHNOLOGY.md) |
| 0.6.0 | Create industrial production | Development checkpoint (docs/INDUSTRY.md) |
| 0.7.0 | German ground vehicles | **Built**: 12 vehicles in a separate Immersive Vehicles content pack, HNC vehicle ownership, help screen (docs/COMPAT_VEHICLES.md) |
| 0.8.0 | German armour | **Built locally** with Tiger I, Sd.Kfz. 251/8, server-controlled ammunition and multiplayer range tests |
| 0.8.1 | German tank line 1939-1945 | **Development build**: Panzer I, II, 38(t), III, StuG III, IV, Panther, Tiger II with plate armour, slope and ricochet (docs/ARMOUR.md) |
| 0.9.0 | German aviation | 28 aircraft in `hna_aviation`, hangars, airfield service and HNC combat controls ([guide](docs/AVIATION.md)) |
| 0.9.1 | Aviation Creative tab | All 28 aircraft kits appear in the aviation tab and Creative inventory search |
| 0.10.0 | German naval engine, 32 vessels, industrial docks | Local acceptance build |
| 0.11.0 | NPC operators, commercial fishing and transport | Local candidate, wider multiplayer QA remains |
| 0.12.0 | Soviet Union, five phases: 98 personal items and 22 loadouts, 49 ground vehicles, 47 armoured vehicles, 54 aircraft, 61 ships | Local development build ([status](DEVELOPMENT_PROGRESS.md)) |
| 0.13.0 | British Empire Phases I and II: weapons, clothing and personal equipment, 127 ground vehicles and trailers | Local development build ([scope and test limits](DEVELOPMENT_PROGRESS.md)) |

## Building
```
gradlew build            # compiles, reobfuscates, runs validateContent
```
The build produces `build/libs/historical_nations_arsenal-<version>.jar`, the Immersive Aircraft addon
`build/libs/hna_aviation-<version>.jar` and the vehicle content packs `hna_german_vehicles` and `hna_soviet_vehicles`. The dependency jars listed in `libs/README.md` must be
placed in `libs/` first; they are not part of this repository. HNC is compiled against `libs/historical_nations-14.2.1.jar`
(compile-only, never bundled). Villager Recruits is compiled against `libs/recruits-1.15.2.jar`, the version HNC 14.2.1
targets (compile-only, never bundled).

## Commands

| Command | Who | Purpose |
|---|---|---|
| `/hna production` | Authorized factory report viewers | Show the local factory's textile recipes, material checks and output |
| `/hna profile` | any player | Opens the equipment profile screen |
| `/hna technology` | any player | Browse equipment and production access. HNC nation leaders can manage licenses. |
| `/hna profile select <profile>` | nation leader / HNC high command | Chooses the nation's equipment profile |
| `/hna profile info`, `/hna profile list` | any player | Show current/available profiles |
| `/hna profile admin_set <nationUUID> <profile>` | op level 3 | Operator override (configurable) |
| `/hna profile history` | op level 2 | Recent profile changes |
| `/hna catalog [category]`, `/hna item <id>` | any player | Historical catalog with dates and sources |
| `/hna date` | any player | HNC historical date and the matching country period |
| `/hna loadout list`, `/hna loadout info <id>` | any player | Military loadouts with dates and contents |
| `/hna loadout apply <id> [group]` | soldier's owner, or HNC military authority of its nation | Equips the Recruits soldier you look at (or its group) from your own inventory |
| `/hna vehicle help` | any player | Vehicle help screen (driving, fuel, storage, repairs, ownership) |
| `/hna vehicle info` | anyone seated in a vehicle | Owner, kind and drivers of the vehicle you sit in |
| `/hna vehicle driver add/remove <player>` | vehicle owner, town mayor, nation leader / high command | Names who may drive the vehicle you sit in |
| `/hna vehicle transfer player <p>` / `town` / `nation` | as above | Hands the vehicle to a player, your HNC town (mayor) or nation (leader / high command) |
| `/hna vehicle claim <player>` | op level 3 | Registers an unowned vehicle (placed before 0.7.0) to a player |
| `/hna compat` | any player | Integration status |
| `/hna validate` | op level 2 | Content validation summary |

## Documentation
- docs/ARCHITECTURE.md — modules, data flow, HNC boundary
- docs/GERMANY_CLOTHING_SETS.md — the 67 clothing items and 27 coordinated sets
- docs/RECRUITS_INTEGRATION.md — Recruits soldiers, loadouts and HNC authority (0.4.0)
- docs/BLOCKBENCH_WORKFLOW.md — the Blockbench MCP modeling pipeline
- docs/CONTENT_SCHEMA.md — content definition format and validation rules
- docs/HISTORICAL_CATALOG.md — Germany periods and the planned research inventory
- docs/COMPAT_VEHICLES.md — German vehicle pack, MTS integration and HNC vehicle ownership
- docs/NAVAL.md — ships, shipyards, submarines and icebreakers
- docs/CREW.md — NPC crews, fishing and transport
- docs/AVIATION.md — flying, hangars and airfields
- docs/COMPAT_AIRCRAFT.md — aircraft architecture

## License
GPL-3.0 (see LICENSE). Third-party mods referenced here keep their own licenses and are never bundled.
