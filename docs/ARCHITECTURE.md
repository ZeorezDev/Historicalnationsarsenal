# Architecture (0.1.0)

```
dev.zeorez.historicalnationsarsenal
├── HistoricalNationsArsenal      mod entry: config, catalog load, registries, network, listeners
├── content/                      pure data layer (no Minecraft classes, usable offline)
│   ├── ContentCategory           12 categories, item-backed or engine-backed
│   ├── ContentDefinition         one immutable item definition
│   ├── Availability              documented dates with precision + country periods
│   ├── ModelReference            model / texture / animation / .bbmodel source
│   ├── GameplayValues            abstract, overridable gameplay numbers
│   ├── BehaviorIds               declared shared behaviours and the categories they serve
│   ├── ContentParser             parsing + validation rules
│   ├── StableIdLedger            shipped IDs can be retired, never removed
│   ├── ContentCatalog/Source     load profiles + definitions from a directory
│   ├── ContentRegistry           runtime holder + server gameplay overrides
│   └── ContentValidationMain     offline validator (gradlew validateContent)
├── registry/                     Forge side
│   ├── ItemBehaviors             behaviour id -> item factory (one class per behaviour, not per item)
│   ├── HnaItems                  DeferredRegister of every valid item-backed definition
│   ├── HnaCreativeTabs           one tab per group that has items
│   └── HistoricalItem            shared tooltip (historical name, origin, introduction)
├── country/                      equipment profiles
│   ├── CountryProfile            id + documented periods
│   ├── NationEquipmentProfiles   SavedData: HNC Nation UUID -> profile, audit log
│   ├── ProfileService            authority checks via HNC, selection, operator override
│   └── HistoricalDates           availability queries against the HNC calendar
├── compat/
│   ├── hnc/HncBridge(+Impl)      the only code touching HNC; fails closed
│   ├── aircraft/AircraftCompat   boundary for Immersive Aircraft (future addon)
│   ├── vehicles/VehicleCompat    boundary for Immersive Vehicles / MTS (future content pack)
│   └── recruits/RecruitsCompat   detection; equipment hooks arrive in 0.4.0
├── network/, client/             profile screen (server-authoritative)
├── command/HnaCommands           /hna …
└── config/HnaConfig              serverconfig/historical_nations_arsenal-server.toml
```

## Why content IDs come only from the JAR
Forge synchronizes item registries with connecting clients. A definition read only by the server would
create an item the client does not know, and every client would be refused. So definitions are bundled in
the JAR (`src/main/resources/hna`), loaded once at mod construction before registry events. Server operators
can still rebalance with `config/historical_nations_arsenal/overrides/*.json`:

```json
{ "overrides": { "de_example_id": { "protection": 2, "durability": 300 } } }
```
Unknown IDs in override files are ignored with a warning.

## Adding a country
1. `hna/countries/<id>.json` with contiguous documented periods.
2. Lang keys `hna.country.<id>`, `hna.country.<id>.desc`, `hna.period.<id>.<period>` in en_us and tr_tr.
3. Definitions in `hna/content/<id>/`. No Java changes.

## HNC boundary
| Need | HNC source |
|---|---|
| Player's nation | `HistoricalNationsApi.getPlayerNation` |
| Nation leader | `HistoricalNationsApi.isNationLeader` + citizenship |
| High command (head of state, PM, Defence Minister) | `military.MilitaryAuthority.isHighCommand` |
| Military commanders (0.4.0) | `military.MilitaryAuthority.canCommand` |
| Historical date | `WorldRegistry.chronicle.calendar().currentDate()` |

All calls run on the server thread at request time; nothing about authority is cached. If HNC is absent or
its API changes incompatibly, `HncBridge` logs once and every authority check returns false.

Profile data stores only `nation UUID -> profile id`. It is not a nation, faction or membership system.
Selecting a profile grants no items and does not touch government, ideology, borders or flags.
