# Historical Nations Arsenal

Historical equipment, uniforms and weapons (1936–1950) for the **Hearts of Steel** server.
Forge 1.20.1 · Forge 47.4.28 · Java 17 · mod ID `historical_nations_arsenal`.

Historical Nations Core (HNC) remains the only geopolitical authority: nations, citizenship, manpower,
military recruitment, territory, economy and the historical calendar all stay in HNC. This mod adds
equipment content and reads HNC; it never creates factions, citizens, soldiers or a second calendar.

## Status
| Version | Scope | State |
|---|---|---|
| 0.1.0 | Core architecture & registry | **Built and verified** (JAR, validator, dedicated server with/without HNC) |
| 0.2.0 | German uniforms | **Built and verified**: 67 clothing items, 27 sets (docs/GERMANY_CLOTHING_SETS.md) |
| 0.3.0 | German weapons & equipment | **Built and verified**: 10 weapons, 3 ammunition types, 11 equipment items (docs/CATALOG_GERMANY_WEAPONS.md) |
| 0.4.0 | Recruits integration & loadouts | **Built and verified**: Recruits soldiers use HNA firearms and field equipment; 15 German loadouts (docs/RECRUITS_INTEGRATION.md) |

## Building
```
gradlew build            # compiles, reobfuscates, runs validateContent
```
Output: `build/libs/historical_nations_arsenal-<version>.jar`. The dependency jars listed in `libs/README.md` must be
placed in `libs/` first; they are not part of this repository. HNC is compiled against `libs/historical_nations-14.2.1.jar`
(compile-only, never bundled). Villager Recruits is compiled against `libs/recruits-1.15.2.jar`, the version HNC 14.2.1
targets (compile-only, never bundled).

## Commands
| Command | Who | Purpose |
|---|---|---|
| `/hna profile` | any player | Opens the equipment profile screen |
| `/hna profile select <profile>` | nation leader / HNC high command | Chooses the nation's equipment profile |
| `/hna profile info`, `/hna profile list` | any player | Show current/available profiles |
| `/hna profile admin_set <nationUUID> <profile>` | op level 3 | Operator override (configurable) |
| `/hna profile history` | op level 2 | Recent profile changes |
| `/hna catalog [category]`, `/hna item <id>` | any player | Historical catalog with dates and sources |
| `/hna date` | any player | HNC historical date and the matching country period |
| `/hna loadout list`, `/hna loadout info <id>` | any player | Military loadouts with dates and contents |
| `/hna loadout apply <id> [group]` | soldier's owner, or HNC military authority of its nation | Equips the Recruits soldier you look at (or its group) from your own inventory |
| `/hna compat` | any player | Integration status |
| `/hna validate` | op level 2 | Content validation summary |

## Documentation
- docs/ARCHITECTURE.md — modules, data flow, HNC boundary
- docs/GERMANY_CLOTHING_SETS.md — the 67 clothing items and 27 coordinated sets
- docs/RECRUITS_INTEGRATION.md — Recruits soldiers, loadouts and HNC authority (0.4.0)
- docs/BLOCKBENCH_WORKFLOW.md — the Blockbench MCP modeling pipeline
- docs/CONTENT_SCHEMA.md — content definition format and validation rules
- docs/HISTORICAL_CATALOG.md — Germany periods and the planned research inventory
- docs/COMPAT_AIRCRAFT.md, docs/COMPAT_VEHICLES.md — future vehicle architecture

## License
GPL-3.0 (see LICENSE). Third-party mods referenced here keep their own licenses and are never bundled.
