# Compile-time dependencies (not committed)

`build.gradle` reads these jars from this folder. They belong to other projects and are not committed or bundled.
Put copies here before building:

| File | Source | Used for |
|---|---|---|
| `historical_nations-14.2.1.jar` | Historical Nations Core release (github.com/ZeorezDev/historicalnationscore) | compile-only; optional at runtime |
| `recruits-1.15.2.jar` | Villager Recruits 1.15.2 (github.com/talhanation/recruits) | compile-only; dev runtime with `-PhnaRecruits` |
| `workers-1.7.9.1.jar` | Villager Workers 1.7.9.1 | dev runtime only, with `-PhnaWorkers` (All rights reserved — never bundle) |
