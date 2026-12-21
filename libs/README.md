# Compile-time dependencies (not committed)

`build.gradle` reads these jars from this folder. They belong to other projects and are not committed or bundled.
Put copies here before building:

| File | Source | Used for |
|---|---|---|
| `historical_nations-14.2.1.jar` | Historical Nations Core release (github.com/ZeorezDev/historicalnationscore) | compile-only; optional at runtime |
| `recruits-1.15.2.jar` | Villager Recruits 1.15.2 (github.com/talhanation/recruits) | compile-only; dev runtime with `-PhnaRecruits` |
| `mts-23.0.0.jar` | Immersive Vehicles 1.20.1-23.0.0 (Modrinth file `Immersive Vehicles-1.20.1-23.0.0.jar`, SHA-1 b13190d582a460a818a4020fe75af5f4abf2063d), renamed | compile-only; dev runtime with `-PhnaMts` (All rights reserved — never bundle) |
| `workers-1.7.9.1.jar` | Villager Workers 1.7.9.1 | dev runtime only, with `-PhnaWorkers` (All rights reserved — never bundle) |
| `workers-2.1.0.jar` | Villager Workers 2.1.0 (the version HNC 14.2.1 targets) | dev runtime only, with `-PhnaWorkers=2` (All rights reserved — never bundle) |
