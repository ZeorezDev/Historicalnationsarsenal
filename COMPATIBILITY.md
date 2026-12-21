# Arsenal compatibility

## 0.12.0 · Soviet vehicle pack

Install `hna_soviet_vehicles-0.12.0.jar` beside `historical_nations_arsenal-0.12.0.jar` on both client and server, with Immersive Vehicles (MTS) 23.0.0. It is a code-free MTS content pack (modId `hna_su`, one empty entry point) and can sit next to the German pack. Without it the Soviet assembly kits still exist, but no Soviet MTS vehicle can be built. Forge 47.4.28, Java 17, Create 6.0.8 (the recipes use Create 6 items such as seats, chain conveyor and mechanical plough), HNC 14.2.1, Workers 2.1.0 and Recruits 1.15.2 are unchanged from 0.11.0. NPC crews can drive `hna_su` vehicles through the existing road adapter. Remove any `-dev` vehicle pack from an instance before adding the release jars: two jars with the same modId stop Forge.

## 0.11.0 · Protocol 10

Use matching builds on both sides. Forge 47.4.28, Java 17.0.12, HNC 14.2.1, OPaC 0.33.0, Workers 1.7.9.1, Recruits 1.15.2, MTS 23.0.0 and Immersive Aircraft 1.4.1. No dependency is bundled. HNC must supply actual registered citizen records. Workers retain their native owner and active job. Soldier checks read PopulationMilitary, MilitaryData and command authority. Install the HNA aviation companion for the pilot adapter and the German vehicle pack for road vehicles.

The MTS adapter accesses the builder entity and wrapped stack through the installed version's protected fields. A conditional MTS mixin lowers adult villager-shaped riders in built-in seats. Mapped MTS logged an entity factory warning during truck placement. The truck still drove and delivered cargo. HNC logged its existing optional Workers mixin target warnings. Recheck both on any dependency change. See [QA and scope](docs/CREW.md).

## 0.10.0 · Forge 47.4.28 / Minecraft 1.20.1 / Java 17

The naval runtime and Creative fleet live in the main JAR. The naval-only development client ran without MTS and Immersive Aircraft. Survival dock registration needs HNC 14.2.1, its claims integration and Create 6.0.8. The dedicated test also loaded Recruits 1.15.2, Workers 1.7.9.1, Immersive Aircraft 1.4.1, MTS 23.0.0 and both companion JARs. This was a startup and persistence check for that combination. It did not drive or fly every vehicle. Keep client and server versions matched. Replace obsolete HNA JARs in a test instance first. Never install multiple versions together.


## 0.7.0

- **Immersive Vehicles (MTS) 23.0.0** for Forge 1.20.1 (mod id `mts`). Optional for the main mod; required by the content pack `hna_german_vehicles-0.7.0.jar` (mod id `hna_de`, which also requires Arsenal 0.7.0). MTS is All rights reserved and is never bundled. Install MTS, the pack and Arsenal on both server and clients.
- Arsenal network protocol 5: clients must run the same Arsenal version as the server.
- Two mixins into MTS classes (`PacketEntityInteract.handle`, `EntityVehicleF_Physics.<init>`), `remap = false`, applied only when MTS is installed (`HnaMixinPlugin`). A different MTS version may change these classes; the mixins are `defaultRequire 1`, so an incompatible MTS fails at start-up rather than silently dropping protection.
- Vehicle ownership data: `data/hna_vehicles.dat` in the overworld save. Vehicles placed before 0.7.0 are unregistered (unprotected) until an operator runs `/hna vehicle claim <player>` while seated in them.
- MTS behaviours found while building the pack and handled by the generator:
  - only wheels listed in the engine slot's `linkedParts` are driven (rear, front or all four);
  - a default part whose value lies outside its slot's min/max is dropped without an error (engine fuel consumption, crate size);
  - vehicles are placed at the player's yaw + 90°;
  - `carSpeedFactor` defaults to 0.35, so displayed speeds are 35% of the definition's figures; the server setting is left to operators;
  - trailers use `connectionGroups` with `isHitch` on the towing vehicle and `isHookup` on the trailer, connection type `tow`;
  - variants (taxi, police) are extra `definitions[]` entries with their own `subName` and texture.
- MTS writes a `diesel` fuel entry into `config/mtsconfig.json` on first start with the pack (Lanz Bulldog). Operators decide which fluids count as diesel there.

## 0.6.0-dev

Arsenal protocol 4 requires matching builds. The factory integration uses Create 6.0.8 (compile API 6.0.8-289 slim), HNC 14.2.1 and OPaC 0.33.0 on Forge 47.4.28. The Create API dependencies are compile-only. The final-goods listener is installed only when both HNC and the supported Create version are present. HNC still owns all factory and machine data. No mod is bundled.

The optional HNC header button uses the 14.2.1 screen's private snapshot to read the selected UUID. The server independently checks report permission. If the screen changes, the local command remains available. The live depot inspector excludes belt cargo and unloaded chunks.

## 0.5.0-dev

| Component | Tested configuration |
|---|---|
| Minecraft | 1.20.1, Java 17.0.12, Forge 47.4.28 |
| Historical Nations Core | 14.2.1, optional. Owns identities, calendar, diplomacy and payment. |
| Open Parties and Claims | 0.33.0 Forge, dev classifier for mapped client |
| Recruits | 1.15.2 |
| Workers | 1.7.9.1 |
| Create | 6.0.8, server coexistence only |
| Arsenal protocol | 3 on both sides |

Dedicated server checks use fresh isolated worlds on loopback. A standalone instance can browse the catalog without HNC. Missing authority disables production and contracts. The integrated HNC preview uses a copy of the render test save. The regular OPaC JAR failed its ItemEntity mixin in the mapped development client. The OPaC dev classifier used by HNC resolved the issue. Use ordinary release dependencies on the production-mapped dedicated server.

The server tests do not establish every optional-mod feature. HNC logged missing Workers mixin targets, including AbstractChestGoal, with the available 1.7.9.1 build. Offline Minecraft authentication and update checks logged connectivity errors. No online account login or remote multiplayer session was verified.

The payment receipt check reads the HNC 14.2.1 saved ledger schema only. Recheck both account-history formats before changing HNC versions. Missing evidence suspends uncertain payments. See [technology](docs/TECHNOLOGY.md).

## Local launcher compatibility

The Hearts Of Steel I mod directory contains recruits-1.20.1-1.14.2.3.jar. Combining that version with HNC 14.2.1 in an isolated Forge server failed during HNC's WorkerEmployment mixin injection into AbstractRecruitEntity. The hnHire callback signature differs. The failure occurs before the server accepts connections. Do not use this combination. The launcher and HNC project were left unchanged.

Both local Workers 1.7.9.1 artifacts lack the AbstractChestGoal class targeted by HNC's optional WorkerStorage mixin. Successful startup does not establish that HNC's worker storage permission hook is active. Test storage permissions separately before deployment.

Control test passed. Keeping the launcher's Workers and Create JARs and changing only Recruits to 1.15.2 restored dedicated server startup, validation and clean shutdown. See build/smoke05/matched/smoke.log.
