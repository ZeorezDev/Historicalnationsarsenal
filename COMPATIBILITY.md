# Arsenal compatibility

<!-- gb-phase2:begin -->
## 0.13.0 — British Empire Phase II: ground vehicles · 23 December 2026

Install `hna_british_vehicles-0.13.0.jar` next to the main JAR on the server and every client. It needs Immersive Vehicles (MTS) 23.0.0. Replace all Arsenal JARs together: the German and Soviet packs changed as well, under the same file names.

- Existing vehicles keep their IDs, owners, cargo and parts. The older packs gain smoke, body movement and towing eyes, and stop differently at walls and steps.
- Military vehicles of the British pack follow their factory sector. Workers citizens may drive civilian types only, Recruits soldiers may drive both.
- `workingVehicles = false` in the `vehicles` section of the server config switches refuelling, repair, treatment, firefighting, tipping, rolling, lifting and field work off.
- Tankers and workshops work with the handbrake on. Every working vehicle uses only its own tank or storage, and changes blocks only where its driver, or the player who sent its NPC crew, may build.
- The crews of closed armoured vehicles are hidden on the client only. They stay in their seats and can be hit as before.
- Driving effects follow the existing client setting for effect quality and stop beyond 44 blocks.
- With the current HNC and MTS versions the log still shows `Failed to load entity on builder` once or twice on entering a world. It also occurs without the British pack, and no vehicle was lost in the restart trial.

<!-- gb-phase2:end -->

## 0.13.0 — British Empire Phase I · 22 December 2026

### Installation and existing saves

Use Java 17, Minecraft 1.20.1 and Forge 47.4.28 for the tested setup. Install one copy of `historical_nations_arsenal-0.13.0.jar` on the client and server. The British items ship in the main JAR. If the existing setup uses the companion packs, matching builds are `hna_aviation-0.13.0.jar`, `hna_german_vehicles-0.13.0.jar` and `hna_soviet_vehicles-0.13.0.jar`. Keep the respective dependencies. Avoid loading two versions of the same mod. Test on a copy before deployment.

- HNC remains authoritative for nation membership, calendar, industry permissions and military roles. The equipment selector stores only a profile. It never rewrites sovereignty, ideology or diplomacy. This release adds no separate calendar or currency.
- The seven identifiers are `united_kingdom`, `canada`, `australia`, `new_zealand`, `india`, `south_africa` and `british_west_africa`. A shared set can consume UK stocks across these profiles. Shared production is restricted to explicitly marked supplies and clothing. An imported British Hi-Power requires Canadian production rights or a valid licence. US stock has no Create route in this release. The Patchett is an experimental preview.
- Create factories consume an actual substrate and fitting. Existing HNC/OPaC owner and sector checks apply. The player inventory supplies Recruit kits, with transfers to the existing soldier inventory. Equipped items retain their stack data. Worker exchanges use the employment record and return the old piece. The three crew paths skip a custom outfit and never use the assigning player's worn armor for automatic issue.
- Armor slots are exclusive. Eye protection, respirators, parachute equipment and life vests use regular clothing behavior. They confer no extra protection from gas, falls or drowning. The radio reuses the national field communication channel. The two bayonets are separate melee items.
- Firearms use existing HNA attack events, NPC target checks and effects. No separate damage or block-destruction path was introduced. The trial does not cover every possible claim, war state or diplomatic combination.
- See [development notes](DEVELOPMENT_PROGRESS.md) for actual coverage. The isolated integrated flat save logged a missing MTS builder entity provider on load. A comparable warning occurs in earlier trials. This test did not establish the cause or verify existing MTS vehicle saves. No production save was touched.

## 0.12.0 — Soviet Union Phase V: naval and maritime · 22 December 2026

Replace all four Arsenal JARs together on the server and every client. Older 0.12.0 builds have the same file names but different content, so a mixed set will not work. The naval part needs no other mod. Forge 47.4.28, Java 17, Create 6.0.8 and HNC 14.2.1 are unchanged.

- German ships keep their IDs, kits, ownership and cargo. They gain the two crew posts, the improved wakes and the dry-compartment fix.
- Ordinary ships now stop at surface ice. A route through a frozen sea needs an icebreaker, or `iceStopsShips = false` in the `ice` section of the naval server config. `iceBreaking` and `maxThickness` are in the same section.
- Icebreaking fires the normal block-break event, so protection mods can refuse each block.
- `effectsQuality`, `effectDistance`, `screenShake`, `shakeIntensity` and `navalVolume` stay in the naval client config.
- On a loopback server a client sometimes stalls at "Connecting" and is dropped after 30 seconds. Logs and thread dumps from one case show the server waiting and the client never handling the first Forge login packet, with no Arsenal code running on either side. A new attempt connects. The root cause below the mod layer was not proven, and it was not checked on a remote server.

<!-- end of Soviet navy -->

## 0.12.0 — Soviet Union Phase IV: aviation · 22 December 2026

Replace the main and aviation JARs together on the server and every client. Both contain Phase IV content, and older 0.12.0 builds have the same file names. Immersive Aircraft 1.4.1 is still required for `hna_aviation` and is not bundled. Forge 47.4.28, Java 17, Create 6.0.8 and HNC 14.2.1 are unchanged. No new dependency.

- The 28 German aircraft keep their IDs, tab and saved ownership. Soviet kits use new IDs starting with `su_`.
- Keep an unobstructed water runway free of ships. A flying boat needs at least two blocks of water under it.
- The addon changes the passenger order inside vanilla `Entity` through Forge's reflection helper when a player boards an aircraft that an NPC is flying. Another mod that rewrites passenger order may conflict.
- In one local run a client stopped answering during the Forge login handshake, before entering the world, and was dropped after 30 seconds. The same files connected on the next attempt. The cause is unknown.

<!-- end of Soviet aviation -->

## 0.12.0 — Soviet Union Phase III · 22 December 2026

Run Java 17 and Forge 1.20.1 with Immersive Vehicles 23.0.0. Replace both the Arsenal and Soviet MTS jars together, even if the installed filenames already say 0.12.0. Keep the existing German and aviation packs. The Soviet pack now includes all 49 earlier vehicles and 47 armoured vehicles. Never install two versions of the same pack. All clients and the server need matching versions.

- Driver controls are those of MTS. In the gunner seat use V and, when available, B. The two BTR carriers have passenger seats only behind the driver. Use the original vehicle register, Recruits personnel, calendar, licences and Create factory.
- `historical_nations_arsenal-armour-client.toml` has `shakeIntensity` from 0 to 1.5 and `effectQuality` from 0 to 3. Zero disables camera shake or additional local particles respectively. Existing server particles still apply.
- Test clients logged intermittent MTS builder NBT restore errors, including one on the integrated server during reload. All 47 requested vehicles and ownership records were located on the reload check. The source of the messages is unresolved. Test on a staging copy before deploying to Hearts of Steel II.
- No new dependencies, world download, autonomous targeting or manpower creation. The amphibious scouts represent land operation only. There is no dedicated water propulsion simulation.

<!-- end of Soviet armour -->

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
