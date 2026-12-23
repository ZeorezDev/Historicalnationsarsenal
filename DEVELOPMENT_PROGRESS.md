# Historical Nations Arsenal — 22 December 2026

<!-- gb-phase2:begin -->
## 0.13.0 — British Empire Phase II: ground vehicles · 23 December 2026

**Local development build**, nothing deployed or pushed. British Empire Phase II adds ground vehicles only. Phase III, tanks and armoured vehicles, has not been started. [Catalogue](CONTENT_CATALOG.md) · [Models](MODEL_INVENTORY.md) · [References](HISTORICAL_REFERENCES.md) · [Compatibility](COMPATIBILITY.md)

Pictures from the game: [cars](docs/british/vehicles/cars.jpg) · [light military](docs/british/vehicles/utility.jpg) · [lorries](docs/british/vehicles/trucks.jpg) · [Commonwealth](docs/british/vehicles/dominion.jpg) · [buses](docs/british/vehicles/buses.jpg) · [motorcycles](docs/british/vehicles/bikes.jpg) · [farm and industry](docs/british/vehicles/farm.jpg) · [emergency](docs/british/vehicles/emergency.jpg) · [trailers](docs/british/vehicles/trailers.jpg) · [tab in English](docs/british/vehicles/tab_en.png) · [tab in Turkish](docs/british/vehicles/tab_tr.png)

Films from the game, silent: [Bedford OY with water trailer](docs/british/vehicles/bedford_oy_water_trailer.mp4) · [AEC Regent III RT](docs/british/vehicles/aec_regent_rt.mp4) · [Morris Minor](docs/british/vehicles/morris_minor.mp4) · [Norton Big Four](docs/british/vehicles/norton_big4.mp4) · [Ferguson ploughing](docs/british/vehicles/ferguson_plough.mp4) · [Fowler VF crawler ploughing](docs/british/vehicles/fowler_vf.mp4) · [tipper](docs/british/vehicles/bedford_tipper.mp4) · [fire engine](docs/british/vehicles/dennis_fire.mp4)

### Local verification

| Area | Result and scope |
|---|---|
| Driving | A dedicated server drove every powered British vehicle through engine start, acceleration, steps, braking, reversing, steering both ways and an NPC-driven leg. Together with trailers, implements, recovery and services this makes 149 lanes. All 149 lanes finished without errors, at about 4 ms per server tick with 37 lanes running. Every NPC leg came within the 3.5 m that counts as arrival. The driver of the Triumph Speed Twin reported being blocked for a moment on the way. An earlier round found two Triumphs hanging on a ledge, which led to the new motorcycle block boxes. |
| German and Soviet | The same course for 117 older vehicles: 0 errors, all NPC legs finished. The Universal tractor (121 °C) and STZ-1 (103 °C) run hottest. Neither lost its engine. The M-72 and TIZ sidecar outfits pull about a metre to one side over 84 m. |
| Restart | After a server restart all 168 vehicles were back with their owner, cargo, liquids, parts and couplings. The only difference was fuel in a road roller left idling. |
| Two clients | One server, two clients and five trains: Bedford OY with trailer, Austin 10, Norton Big Four, Opel Blitz and ZIS-5. Clients follow the server within 0.02 to 0.12 m on average and 0.6 m in 95 of 100 samples. A passenger stayed aboard for the whole run. One of twelve checks stayed over its limit: in the hardest swerve the Norton pointed 15.3° away from the server for a moment (limit 15°). |
| NPC transport | A Workers citizen drove a civilian Bedford O, unloaded 13 real items at the second store and kept the same citizen ID. The Opel Blitz and GAZ-51 runs passed as well. The AEC Regal passed the paid bus trial: ticket offer, fare, treasury credit and refusal without funds. A civilian worker is refused in a military lorry, as intended. |
| Factory and ownership | All 127 pairs were tried on 1 January 1936: 15 allowed, 112 too early, imports refused without a licence. Private, municipal and state ownership passed against HNC. |
| Tabs and language | All 127 kits and vehicles appear in their nine tabs in both languages. English and Turkish have the same keys. |
| Appearance | All 127 vehicles were photographed in the game from three sides and from the driver's seat, and every picture was viewed. This led to new seats in the Austin A40, Morris Minor, Bedford OB and OWB, both Dodges and the open utility vehicles, which were then photographed again. Bus passengers were later moved up to 9 cm inwards, and the ten buses repeated the driving course on the final JAR. |
| Geometry | A final audit of all 127 vehicles found no gaps, stray parts or flickering coplanar faces above its limits. It had first caught four flush edges on the Bedford OWB and Morris Minor, which were moved. The fleet trials predate that change of a few millimetres, which left every driving definition the same. The Bedford buses and the Minor were photographed again. Each export was compared face by face with its Blockbench project. |
| Doors and steering | `door_check.py` turns the real vertices of all 343 doors in the three packs by their defined angle: every one moves outwards and stays on its hinge. The same check covers 55 forks and steered wheels, and that all 132 steering wheels face the driver and turn in their own plane. The six corrected ones were photographed in the game and drove the course again with 0 errors. Thirteen vehicles with open doors and ten motorcycles and armoured vehicles with turned steering were photographed in the game. Nine of the changed types repeated the driving course without errors. |
| Riders | All 117 German and Soviet vehicles were photographed with every seat taken, and the 63 whose seats were adjusted were photographed again until no rider showed through the body, roof or floor. The 117 lanes were then repeated with 0 errors. The two carriers, the ambulances, the Type 82 and the Sd.Kfz. 251 changed once more afterwards and passed another run of six lanes. |
| Phase I | The British Phase I trial was repeated and passed. It now looks up 270 pairs, 143 for equipment and 127 for vehicles. |

### Limits

- The engine, gear, horn and work sounds are original synthesised recordings. They load and play by definition, but nobody has listened to them in the game yet.
- The two-client test ran on one computer. Remote connections, many players at once and long sessions were not tested.
- Municipal bus lines and lorry routes were tested with one vehicle each. International trade settlement by lorry and routes across the 1:500 Earth map were not.
- Riders are fitted to the bodywork while facing forward, and were photographed as villagers without armour. In the BTR-40 and BTR-152 the driver's place looks empty from above. Buses also leave room for a passenger who looks round, after an elbow showed through the side of a Bedford OWB. In the smallest cars a turning rider, or one in armour, may still touch the bodywork for a moment.
- Dimensions and performance are rounded for play. Estimates are marked in the references.

### Reproduction

`tools/british_vehicles` holds the pipeline (`build.mjs`, `export.py`) and the trials: `fleet_trial.py NAME --shards 4`, the same with `--again` for the restart, `multi.py NAME`, `door_check.py`, `kit_trial.py NAME` and `gallery.py`. `python tools/crew_trial.py transport-gb NAME` and `public-gb NAME` need the test classes: run `gradlew -PhnaNavalTest classes` first and build the release jars again afterwards.

<!-- gb-phase2:end -->

## 0.13.0 — British Empire Phase I · 22 December 2026

**Local development build** for Hearts of Steel II, Forge 1.20.1 and Java 17. The British expansion stops at Phase I. [Catalogue](CONTENT_CATALOG.md) · [Models](MODEL_INVENTORY.md) · [References](HISTORICAL_REFERENCES.md) · [Compatibility](COMPATIBILITY.md)

Seven profiles reuse the existing HNC equipment selector, dates, licensing, trade, production and personnel records. The 146 item IDs cover 33 weapons including two grenades, 73 military wearables, 27 civilian pieces and 13 additional hand items. There are 33 personnel sets, including separate ground, air and sea crew clothing. The catalogue has 700 definitions, including 630 registered items, and 594 production pairs. The language packs each have 2,167 entries.

### Local verification

| Area | Result and scope |
|---|---|
| Gradle | Offline build, content validator, technology and licence checks and naval packaging passed. Eight German source verification warnings remain. Compared English and Turkish against the previous revision. All 1,761 previous entries per language remain unchanged. |
| Geometry | Inspected the Blockbench MCP previews and Forge renders. The final static audit covered 146 projects, 5,350 cubes, all faces, UV bounds, animation targets, contact and unrotated coplanar overlaps. Adjusted the first-person transforms, sight line, wrists and sleeve coverage after visual review. |
| Integrated Forge | Both English and Turkish clients resolved 146 items and five tab memberships. The trial rendered all 46 handhelds, ten armor pages, 33 equipped player sets and a live Worker and Recruit. It applied all 100 wearables to the server player in turn. |
| Interactions | 31 magazine weapons fired with accelerated reload, ammunition delta and cooldown checks. Both throwable stacks consumed one on use and respected cooldown. The SMLE also fired twice and completed a live timed reload. Checked all 13 hand items including tool type, storage access, supplies, radio cooldown, optical use and consumables. |
| HNC and NPCs | Temporary HNC records exercised the seven profiles, rejection of foreign sets, dated issue, identity and inventory conservation. All 27 civilian items were tried on a fisherman, with 25 exchanges and two date denials in 1936. A Recruit received real supplies. Three crew issue tests used a vessel adapter and two test doubles for road and air. These test issue logic separately from actual boarding. |
| Create | Checked all 143 new pairs against the 1936 permissions using registered ingredients. One service cap completed the full depot and deployer cycle. The fixture verified sector, unauthorized operator, ownership, suspension, input conservation and output counter. |
| Network | A local dedicated Forge server and two clients each reported the other player's SMLE with three supply units and Service Dress, then Sten Mk II with nine units and Austerity dress. The network run used the same gameplay code before the final sleeve, display and sound-level adjustments. HNC ran separately in the integrated trial. |
| Regression | The previous Soviet Phase I trial passed against the upgraded classes with 99 items, 36 hand views, 292 recipe lookups, three crew checks and NPC synchronization. The German vehicle pack loaded in the integrated trial. German and Soviet content definitions have no source changes. |

[Collection](docs/british/collection.png) · [Wearables](docs/british/clothing.jpg) · [Held items](docs/british/held.jpg) · [Player sets](docs/british/loadouts.jpg) · [NPCs](docs/british/personnel.mp4) · [Range](docs/british/range.mp4) · [Multiplayer](docs/british/multiplayer.png) · [Test extracts](docs/british/checks.txt)

The range recording combines 405 Forge frames with the game's OpenAL Wave File Writer output. It starts with an aim and hold preview, followed by a server-controlled SMLE firing and reload sequence. Audio and frames were aligned by capture times. The silent personnel clip shows the two live NPCs in an in-game inspection view. All ten shot variants decoded successfully. The recorded sequence demonstrates the rifle and reload sounds.

### Reproduction and limits

The local fixtures in `tools/british` require the existing crew and naval launch descriptors, cached Forge dependencies, local server libraries and disposable level template. Run `trial.py` after building, with `HNA_TRIAL_WAVE=1` for an OpenAL wave recording where supported. Run `multiplayer.py` separately with the existing local server setup. The two-client test uses loopback only. The trial saves and QA classes remain under `build` and are excluded from the distributed JAR.

Tests used disposable flat saves. No Earth download, production deployment, repository push or British vehicle development took place. The test does not establish universal fit for every player skin and pose, exact historical accuracy for every detail or complete coverage of diplomatic protections, large-server loads, trade settlement or vehicle saves. A missing MTS entity provider appeared on the test client. See [compatibility](COMPATIBILITY.md).

## 0.12.0 — Soviet Union Phase V: naval and maritime · 22 December 2026

**Development build, tested locally. Not published as a release. This was the last phase of the Soviet expansion.** [Inventory](MODEL_INVENTORY.md) · [Catalogue](CONTENT_CATALOG.md) · [References](HISTORICAL_REFERENCES.md) · [Naval guide](docs/NAVAL.md) · [Crew guide](docs/CREW.md) · [Compatibility](COMPATIBILITY.md)

61 Soviet vessels use the 0.10.0 naval engine and the 0.11.0 crew, fishing and route systems. `tools/soviet_naval/roster.py` is the single source for names, dates, origins, recipes and translations. `tools/fleet/soviet_*.py` holds the hull descriptions.

### Tests run on 22 December 2026

Everything ran in disposable folders on D with loopback servers. No production world or `run-server` world was touched. [Selected results](docs/soviet/naval/test-results.txt)

| Area | Result |
|---|---|
| Every ship, Forge client | All 61 Soviet and 32 German ships: launch, waterline, helm, every gun mount manned and fired, steaming, rudder, standing on the moving deck, passenger, fuel, save and load. The full run gave 1,276 passes and 6 failures. The affected ships and all other submarines and icebreakers were run again after the fixes without a failure. The three Gangut battleships ran once more after three empty collision boxes were removed from each. |
| Submarines | Seven Soviet and five German boats dived, moved submerged, used oxygen, surfaced and stayed dry inside. |
| Icebreakers | All four opened a channel, stopped at protected ice without breaking a block, and a destroyer was held by ice without damage. |
| Engine phases 1–4 | 184 checks on carrying, walking, ladders, collision, sinking, restart, gunnery, docking and port accounts, including yard bills for all 93 hulls. Some first failed on test timing or a flying test player and passed when repeated. |
| Fishing fleet | Six Soviet vessels with 18 NPCs completed two trips each: 42 checks. Mean server tick 4.12 ms, worst 37.52 ms over 2,435 ticks in a single test client. |
| Crews | Soviet and German fishing routes (21 checks each), Recruits on MO-4 and Shchuka (9), Moskvitch ferry with paid tickets and town permissions (18 for each nation). |
| Two clients, dedicated server | Moskvitch and the German ferry: both stations, speed and order agreed, and a passenger's helm input was refused. |
| Release JARs, dedicated server | All 93 ships with cargo, fuel and dive depth survived a restart. Soviet and German fishing routes were restarted twice on copies of the trial worlds. When the port belonged to another mayor, the route stopped as the permission rules require. |
| Phase I regression | 99 personal items, three crew outfits and 292 Soviet recipes looked up in a running Create factory with HNC, including all 51 ship recipes. |
| Phase II and III regression | 47 armoured vehicles kept owner, roles and racks after a reload. All 45 armed ones fired and respected ownership. The 49 other vehicles were checked by the pack verifier only. |
| Phase IV regression | Ten aircraft flew again: seven Soviet and three German, 141 checks. All 82 passed the package check. |
| Creative tabs | 30 tabs, 485 items, 93 ship kits in the right nation's tab, no untranslated name and no Soviet item without a tab. |
| Content | 451 unique recipes, technology and licence checks for 484 items, 521 definitions, 1,761 keys in each language. The older German reference warnings remain. |

[Gallery](docs/soviet/naval/gallery.jpg) · [Interiors](docs/soviet/naval/interiors.jpg) · [At sea](docs/soviet/naval/sea.jpg) · [Marat](docs/soviet/naval/Marat.mp4) · [Shchuka](docs/soviet/naval/Shchuka.mp4) · [Icebreaker](docs/soviet/naval/Icebreaker.mp4). The clips are real frames captured by the test client, without sound.

### Found and fixed during testing

- The sea surface was visible inside surfaced submarines and in every hold below the waterline, on German ships too.
- An icebreaker that had been stopped by protected ice could creep up to three blocks into it. No protected block was broken.
- Crew posts of the Type XXIII were placed outside its pressure hull. That boat and the Type IIB have no room for an engineer post.
- Several failures came from the test setup, not the game: a creative-flying test player is deliberately not carried by a deck, a flat test world generated a village in the shipping lane, and a leftover camera command pulled the test player out of tank seats.

### Not tested or limited

- Sounds were checked as files and events. Nobody has listened to them in the game, because test clients run without an audio device.
- NPC routes ran over short distances in a test basin. Long voyages, narrow rivers and the real server map were not tried. Only the Moskvitch, MO-4, Shchuka and the three fishing vessels have been operated by NPCs.
- No ship was built from start to finish at a survival shipyard in this phase. Recipe lookup, yard material counts and the launch checks were tested separately.
- Performance was measured on one computer. The largest moving group was six ships. No test covered many players, high latency or a fleet battle.
- Geometry was checked for loose parts, open hull edges and reachable rooms by script, and by eye in game pictures from outside and in three rooms per ship. Undersides were not photographed one by one.
- Two-client synchronisation was checked with one Soviet ship.
- Torpedo tubes, depth charge racks and mine rails are visual.

### Reproduction

1. Models: `python -I tools/naval_build.py soviet`, then with Blockbench and its MCP server running `node tools/soviet_naval/build_models.mjs [ids]`, `python tools/naval_export.py ID`, `audit.py`, `walk.py` and `crew_posts.py` in `tools/soviet_naval`.
2. Ships: the header of `tools/soviet_naval/fleet_trial.py` explains the preparation. `tools/naval_phases.py RUN` runs the engine phases, `tools/crew_trial.py fleet|sea-su|recruit-su|public-su NAME` the crews and `tools/naval_multiplayer.py [su_moskvitch]` two clients.
3. Release: `gradlew --offline build` without test properties, then `python tools/naval_validate.py`.

<!-- end of Soviet navy -->

## 0.12.0 — Soviet Union Phase IV: aviation · 22 December 2026

**Development build, tested locally. Not published as a release. Phase V followed on the same day; see above.** [Inventory](MODEL_INVENTORY.md) · [Catalogue](CONTENT_CATALOG.md) · [References](HISTORICAL_REFERENCES.md) · [Flight guide](docs/AVIATION.md) · [Compatibility](COMPATIBILITY.md)

54 aircraft extend the existing `hna_aviation` addon. They use the same entity, hangars, combat checks, crew panel, ownership register and factory path as the German fleet. `tools/soviet_aviation/roster.py` is the single source for models, content, recipes, sounds and translations.

### Tests run on 22 December 2026

Everything ran in disposable folders on D with loopback servers. No production world or `run-server` world was touched. [Selected results](docs/soviet/aviation/test-results.txt)

| Area | Result |
|---|---|
| Fleet flight, Forge client | All 54 aircraft took off, flew a turn, fired where armed and landed. The run also checks crew stations, every seat, cargo, saved data, fuel, repair, gear and refusal of a stranger. |
| German fleet | All 28 earlier aircraft passed the same flight run after the shared code changed. |
| Water | The four flying boats taxied both ways, took off from and landed on a lake. Quay assembly, an obstructed quay, dock service and a blocked water runway were checked for each. |
| HNC war rules, dedicated server | Yak-9 against Li-2: 11 checks on live fire, friendly and claimed territory, closed window, paused war and practice fire. Ownership and ammunition survived a server restart. |
| Two clients, dedicated server | Pilot and observer agreed on position, climb, bank and gear of a Pe-2 from take-off to stop. |
| NPC pilots | Li-2 and Po-2 completed a cargo route between land strips and returned the pilot with the same citizen ID. |
| Paid passengers | An-2, Li-2 and the German Fi 156: a real player bought a ticket through the panel packet, sat behind the NPC pilot, and the fare reached the national treasury. |
| Creative tabs | Seven aviation tabs, 82 kits, each kit in one tab, search and Turkish titles. |
| Content | 400 unique recipes, technology and licence checks for 423 items, 460 definitions, 1,547 keys in each language. Eight older German reference warnings remain. |

[Gallery](docs/soviet/aviation/gallery.jpg) · [Pilot views](docs/soviet/aviation/cockpits.jpg) · [Banking](docs/soviet/aviation/banking.jpg) · [Water](docs/soviet/aviation/water.jpg) · [Il-2M clip](docs/soviet/aviation/Il-2M.mp4) · [MBR-2 clip](docs/soviet/aviation/MBR-2.mp4). The clips are real frames captured every second tick by the test client, without sound.

### Found and fixed during testing

- Paid air tickets had failed since 0.11.0. Vanilla seats a boarding player in front of any mob, so the passenger became the pilot and was removed again. This also let a stranger take the controls of an NPC-flown aircraft until the next permission check.
- Flying boats could not reach take-off speed because the server simulated drag for a hull the client was flying.
- The pilot's view was blocked in several types. Seat heights are now set by `view.py`, and the An-2 has a taller canopy.
- The water taxi check failed on two aircraft in one run. It read the position on a fixed server tick while the keys followed the client clock. It now measures from the furthest point and allows more time on water. The game code was not changed for this.

### Not tested or limited

- Sounds were checked as files and events. Nobody has listened to them in the game, because test clients run without an audio device.
- NPC pilots were not tried on water routes, over long distances or around obstacles. Only Li-2, Po-2 and the Fi 156 have flown NPC routes. The paid passenger check covers boarding and payment, not a flight with the passenger aboard.
- Two-client synchronisation was checked with one aircraft. No test ran with many players or high latency.
- The factory path was checked by the recipe, date and licence tests. No Soviet kit was made on a running Create line in this phase.
- One client stopped during the Forge login handshake and one attempt later worked. The cause is unknown.
- Bombs, torpedoes and turrets are visual. Fourteen types have a single working reference, listed in the references file.
- The flight, war and two-client runs used the same sources as the release JARs plus the test classes. The packaged JARs were checked by content and started on a dedicated server with HNC, Create, Recruits, Immersive Vehicles and Immersive Aircraft, but not flown again.

### Reproduction

1. Models: with Blockbench and its MCP server running, `node tools/soviet_aviation/build_models.mjs [ids]`, then `export.py`, `sounds.py`, `contact.py` and `audit_geometry.py` in `tools/soviet_aviation`.
2. Flight tests: the headers of `flight_trial.py` and `server_trial.py` in the same folder list the preparation and arguments. `tools/crew_trial.py transport|public NAME PLANE` runs the NPC trials.
3. Release: `gradlew --offline build` without test properties, then `python tools/verify_aviation.py --log` with every shard log.

<!-- end of Soviet aviation -->

## 0.12.0 — Soviet Union Phase III · 22 December 2026

**Development build.** [Inventory](MODEL_INVENTORY.md) · [Catalogue](CONTENT_CATALOG.md) · [References](HISTORICAL_REFERENCES.md) · [Compatibility and controls](COMPATIBILITY.md)

The Java 17 offline build passed with 349 unique industrial pairs, checks for 369 item definitions and the licence lifecycle, 406 definitions overall and 1,365 translation keys per locale. Eight existing German reference warnings remain. The pack verifier checked 47 models, 96 Soviet vehicle definitions in total, MTS groups and dependencies, seat positions, UV bounds, motion pivots and release assets.

### Evidence from the disposable Forge client

- [Gallery](docs/soviet/armor/gallery.jpg) · [T-34-85](docs/soviet/armor/T34-85.png) · [KV-2](docs/soviet/armor/KV-2.png) · [T-34-85 drive clip](docs/soviet/armor/T34-85.mp4). Screenshots show the first range build, before changes to lamp supports, casemate pivots and track clearances.
- The first run placed nothing because the test camera switched to spectator mode early. After correcting the sequence, the MTS item placement path returned SUCCESS for all 47 vehicles. The saved test world was copied and restarted without placing another fleet. All 47 unique vehicles, owners, role lists and racks were present. All 45 armed vehicles passed a gunner mount, foreign owner denial, one-round consumption and immediate cooldown check. This tests the standalone range, not live HNC warfare.
- The final reload repeated the role, ownership, consumption and cooldown checks after the geometry and pivot fixes. The client verified all six tabs with 47 kits and 47 finished items, including search visibility for the kits. Nine MTS builder NBT failures were still logged in this run. [Selected runtime logs](docs/soviet/armor/test-results.txt)
- A T-34-85 was driven using the MTS seat, ignition, steering, throttle and brake inputs. Eight contact rollers remained grounded at the sampled start and stop. The server recorded a complete turn input and a stop by tick 440, with 19.32 blocks of net displacement. A transient RPM surge was logged. Frame capture stopped at tick 360. The clip contains 91 actual frames without sound. The client was interrupted after the server finished logging tick 540.
- Remaining work includes diagnosing MTS NBT warnings and the drive capture stall. Full uneven terrain, reverse, audio, fuel and seat clipping checks on each model, Recruits boarding with persistent IDs, live HNC permissions and production, and two-client synchronisation have not been signed off. Visual review is incomplete on underside, cabin and moving-part seams. Suspension animation uses hull movement as an approximation of wheel travel.

### Final geometry pass

After the in-game checks, the straight track links, end joints, handrails, vision blocks and wheel arches received small clearance adjustments. Blockbench no longer reports coplanar overlaps on any of the 47 projects. Its cube-based check still flags potentially floating parts and inconsistent texel density. The separate per-element mesh and cube bounding-box pass found no isolated assemblies. Both measurements are recorded for review. The final clearance adjustments have only been checked offline.

### Reproduction

1. With Blockbench and its MCP server running, use `node tools/soviet_armor/build_models.mjs` from the project root. The optional arguments are individual vehicle IDs. Set PYTHON to a Python installation with Pillow, NumPy and soundfile.
2. Run `tools/soviet_armor/export.py`, `sounds.py` and `pack.py` from that directory using Python with the repository as working directory. If rebuilding Phase II, run Phase III packaging last. Run Gradle build and then `tools/soviet_armor/verify.py`. Run `contact.py` against the per-part OBJ exports.
3. For a disposable test, `range.py` copies the existing render-test fixture to `build/su_armor/gallery`. Use Gradle `-PhnaMts -PhnaSovietRange -x downloadAssets runClient`. The optional `su_t34_85` script argument selects the drive copy and needs `-PhnaVehicleDrive`. After a successful gallery run logged to `build/su_armor/gallery.log`, use `restart.py` and add `-PhnaSovietInspect` for the reload checks. Each test uses an isolated directory on D.

<!-- end of Soviet armour -->

## 0.12.0 — Soviet Union, Phase II: ground vehicles · 21 December 2026 · development build

The release build passed offline with Java 17 (`build/su_release_build.log`): 305 unique production pairs, technology checks for 321 definitions and 1,260 keys per locale. It produced `historical_nations_arsenal-0.12.0.jar` and `hna_soviet_vehicles-0.12.0.jar`. [Catalogue](CONTENT_CATALOG.md) · [Models](MODEL_INVENTORY.md) · [Sources](HISTORICAL_REFERENCES.md) · [Compatibility](COMPATIBILITY.md).

### How it is made

- Specs: `vehicles/specs_su/gen_su_{cars,trucks,buses,jeeps,tractors,motorcycles}.py`. Blockbench runner: `tools/soviet_vehicles/bb_runner.mjs`. Vehicle data and builder: `vehicles/defs_su/fleet_su.py`. Pack generator: `vehicles/gen_pack_su.py`. Sounds: `tools/soviet_vehicles/vehicle_sounds_su.py`.
- Seats, doors, wheels, lights, crates and hitches are read from the same spec the model was built from, so a part cannot sit where the model has none.

### Local verification

- **Placement and rendering.** All 49 vehicles were placed through their own MTS item in a Forge 47.4.28 client with MTS 23.0.0, in three runs (12 cars, 16 trucks, 21 others). Every placement logged SUCCESS. Contact sheets: [cars](docs/soviet/vehicles_cars.png), [trucks](docs/soviet/vehicles_trucks.png), [buses, 4x4s, tractors and motorcycles](docs/soviet/vehicles_other.png).
- **Placement limit.** In the third run the two M-72 variants were placed about 200 m out, in chunks that were not loaded, and were not visible there. Both were then placed and driven separately ([drive frames](docs/soviet/vehicles_drive.png)).
- **First test fixes.** The first run found two pack faults, both fixed and re-tested: MTS reads ground material names in lower case (all wheel parts failed to load), and sound volume animations need a variable.
- **Driving.** The existing drive script was used: seat the player, auto-start, throttle, steer for 3 s, brake. It drove the GAZ-M1, GAZ-67, ZIS-5, YaG-10, ZIS-154, S-65, STZ-1, M-72 and M-72 with sidecar. Top in-game speeds after MTS's 0.35 `carSpeedFactor`: GAZ-M1 9.0 m/s, M-72 about 8.6, GAZ-67 7.2, ZIS-154 7.0, ZIS-5 6.3, YaG-10 5.0, STZ-1 2.0 m/s. Every vehicle turned and came to a stop.
- **Crawler gearing.** With the first final drive the S-65 overran its 2,200 rpm limit on the track contact rollers. Crawler ratios were lowered: S-65 2.9 m/s at 2,190 rpm in top gear with ratio 12, now 18.
- **NPC driver trial.** `python tools/crew_trial.py sutransport su2` passed in `build/trial-su2/test.log` with Workers 2.1.0, Recruits 1.15.2 and HNC 14.2.1. A Workers fisherman was assigned through the panel to a civilian GAZ-51. It boarded, the GAZ-51 drove the loading and drop stops under engine power, and 13 apples moved from barrel to barrel through the truck's cargo crate. No teleporting, no duplicate items.
- **Military refusal.** An earlier attempt with the military ZIS-5 was correctly refused: civilian worker, military vehicle. It also showed that Soviet cargo crates were not recognised, which was fixed.
- **Models.** `tools/soviet_vehicles/issues_su.py` reports 0 floating parts and 0 coplanar overlaps for all 49 vehicle bodies.

### Remaining checks

- **Not re-driven after the last change.** The final crawler ratios (18 for S-60, S-65 and Kommunar, 13 for STZ-3 and DT-54) were not driven again, and the low gears of tractors still over-rev briefly while the automatic gearbox shifts up.
- **Not driven at all.** Buses other than the ZIS-154, the special bodies (fuel, fire, ambulance, workshop) and the 6x6 trucks were placed and rendered but not driven.
- **Body functions.** The fuel, medical and repair functions use the existing MTS crate and barrel parts. There is no automatic refuelling, healing or repair service yet.
- **Not checked by eye.** Doors, lights and the siren were not operated by hand. Audio ran to a null device, so the sounds are unheard in game. The stop sound may play once when a vehicle loads.
- **Panel and tabs.** The NPC trial frames show the crew panel, not the truck. The creative tabs were not opened in this client.
- **Existing warnings.** The existing MTS warning "Failed to load entity on builder from saved NBT" still appears in the test world. The Lend-Lease Studebaker can only be given by an operator.
- **Scope.** No Git commit or push, no deployment, and the live server and Earth map were not touched.

## 0.12.0 — Soviet Union, Phase I · 21 December 2026 · development build

The main JAR now includes the Soviet profile and all 98 items. The three 0.12.0 JARs build offline with Java 17. [Catalogue](CONTENT_CATALOG.md) · [Editable models](MODEL_INVENTORY.md) · [Dating and limitations](HISTORICAL_REFERENCES.md) · [Minecraft render sheet](docs/soviet/collection.png).

### Usage

- Select `soviet_union` in `/hna profile` as an authorized nation leader. Equipment choice is independent of government. The German profile and its original recipe pairs remain available.
- Use `/hna loadout list`, then `/hna loadout info su_line35`. Look at a registered soldier and use `/hna loadout apply su_line35`. Soviet loadouts always require inventory and date checks, including creative mode. An HNC game also requires live affiliation and calendar data.
- A military crew panel assignment checks for a matching complete spare uniform in the assigning player's main inventory. The air, sea and ground adapters use `su_air_crew`, `su_sea_crew` and `su_tank_crew`. Already dressed personnel keep their clothing. Missing supplies do not cancel boarding.
- Sneak and interact with an employed Worker while holding a Soviet civilian piece in the main hand. The owner must belong to the same Soviet-profile nation. The old piece returns to inventory or drops by the player when full. No citizen or employment record is replaced.
- Türkçe kullanım — Yetkili lider `/hna profile` ekranında Sovyetler Birliği’ni seçer. Malzemeler envanterdeyken askere bakıp `/hna loadout apply su_line35` yazın. Çalışana kıyafet vermek için ana elde sivil giysi tutup eğilerek sağ tıklayın. Eski giysi geri verilir. Silahlarda R ile doldurun ve eğilerek nişan alın.

### Local verification

- `build/su-verified.log` passed Gradle build, 257 unique production pairs, date and license checks for 272 items, 309 definitions, 1,159 keys per locale and the existing naval JAR checks. Eight earlier German reference warnings remain. No smoke classes in the release JAR.
- `tools/soviet/audit.py` checked 98 projects and all 3,192 cubes. Blockbench previews were inspected in batches. The final run used Forge 47.4.28, HNC 14.2.1, Create 6.0.8, Workers 2.1.0, Recruits 1.15.2, MTS, OPaC and Immersive Aircraft in a disposable flat level.
- `build/su-test-1797865081/logs/latest.log` records all 98 tab entries, both armor head offsets, handheld animation loading, a first-person capture of each of the 36 handheld items, all 24 reloads with shortened test timers, ammo conservation, shots and cooldowns, a Worker clothing exchange and a Recruit uniform and rifle kit. The test directly called the transfer services and checked both NPCs on the client. See the [Worker and Recruit render](docs/soviet/personnel.png). Foreign profile, empty inventory and premature kit checks passed.
- The crew issue service refused empty inventories, used one full uniform for each of three roles and left a second set untouched when the Recruit was already dressed. This test used the existing Sea adapter on a German hull and test doubles for air and ground roles. It bypassed vehicle boarding and the panel itself.
- On the same save the fixture registered a real HNC factory, tested all 98 Soviet Deployer pairs against the 1936 date and completed one Pilotka cycle. Suspension retained the inputs. One cap consumed a green carpet and one iron sheet. Factory statistics advanced once.
- The [QA runner](tools/soviet/trial.py) reuses the existing crew launch descriptor, the v0.6 factory fixture, local D-drive cache and the flat level metadata. Test assets in build are disposable. The Earth map and live server were untouched.
- The dedicated JAR passed the [two-client test](tools/soviet/multiplayer.py) on localhost without HNC (`build/su-sync-1797864900`). After a Forge login retry, both players observed the other change from a Mosin with 3 rounds and M1935 tunic to a PPSh with 9 rounds and M1943 tunic. The console supplied both test states. This checks replication of equipment and ammunition only. See the [client view](docs/soviet/multiplayer.png).

### Remaining checks

The MTS client reported an entity restore error (missing provider for saved NBT) in the flat test world. Investigate this separately before vehicle acceptance. Inspect the moving first-person aim, reload and hand fit across all models and player skins. Confirm actual crew panel assignments on the three military vehicle adapters and visually check Worker and Recruit renderers in every pose. Audio was routed to a null device during automated QA. Review sound balance by ear and verify full international contract settlement on a populated server. Check the occupational and branch variants against further period photographs before claiming archival accuracy. No Soviet vehicle work, deployment or Git push.

## 0.11.0 · 21 December 2026 · local QA candidate

The main mod, aviation addon and German road pack build offline. Two registered test Workers ran a physical trawler trip. Separate Workers drove a truck and flew a Fi 156. The full-depot test retained all fish until the storage was cleared. See [the acceptance record and next test](docs/CREW.md). A registered Recruits soldier piloted the S-100, kept the same citizen identity and lost control on discharge. The crew validation rejected missing military class data. A dedicated mid-fishing restart reached two trips and six fish. Remain on 0.11.0 for public-service, multi-nation and crash-recovery QA. No Soviet content or production deployment.

Player report (21 December): assigning a Workers 2.1.0 employee to the trawler failed with "check permissions and employment". Cause: `Personnel` required Workers 1.x's TamableAnimal base, while Workers 2.x workers are Recruits PathfinderMobs. The owner is now read via `getOwnerUUID` on either base. Re-tested with Workers 2.1.0 (`-PhnaWorkers=2`, `python tools/crew_trial.py sea workerstwo2`): 15/15 checks passed. The trial now assigns crew through `Console.process` (the panel's Assign path) instead of writing the fleet record directly, which is why the earlier trial missed this bug. The food-depot check now compares HNC nutrition points instead of item counts. Not covered: clicking the panel by hand, HNC noble hiring, and the real player world.

Player report (21 December): NPCs could not find their way to the ship after Board. Causes: `Vehicle.board` targeted the hull centre (open water for ships), re-issued `moveTo` only every 20 ticks while Recruits/Workers goals overrode it, measured mount range from the centre, and the dispatcher gave up after 400 ticks. New `crew/Boarding`: a priority -1 MOVE/JUMP/LOOK goal attached on demand. It plans up to 8 standable approach points around `Vehicle.footprint()`, splits walks over 36 blocks into legs, rotates to another approach after 70 ticks without progress, steers and jumps near the hull, opens and closes wooden doors and gates only where `Personnel.permits` allows the controller, and mounts within 1.6 blocks of the footprint. Config `boardingAssistSeconds` (45) and `boardingAssistRange` (32) allow a logged last-resort direct boarding. The dispatcher timeout is now `Boarding.timeout()`. Trials with Workers 2.1.0: sea 16/16 (two workers walked about 20 blocks through a closed oak door in 105 ticks with assist disabled, and the door was closed again), recruit 9/9, transport 8/8. Not tested: large warships, multi-storey harbours, steep terrain, and an HNC-paused worker (`HncWorkPause` sets NoAI, so only the assist can seat it). Exact next step: repeat the boarding test from a town street to a Bismarck-class hull and on the player's world.

Player report (21 December): right-clicking a fishing ground on the HNC map added nothing. Causes: `mapmark` refused unloaded chunks (most points on the 1:500 Earth map), errors went to the hidden action bar, and the default toggle was Waypoint. `Console.mapMark` now returns a lang suffix shown on the map card. Ships accept far points at `seaLevel-1`, while aircraft and road vehicles still need loaded terrain because aircraft use the stop height. `Console.deep` checks open water `minimumDepth` deep for loaded grounds, also from the panel while flying or in a boat. `RouteMapLayer.clickPolicies` filters types by `selectedKind`. Tests (Workers 2.1.0): sea 20/20 including four map-mark cases. In the public trial, map planning, the far sea point without chunk loading, the manual trawler net and the map screenshot pass. The paid state aircraft ticket check fails identically with Workers 1.7.9.1, so it predates this change and is still open. PublicServiceTrial's worker seeding was also fixed for Workers 2.x. Player report: the map allowed several fishing grounds on one spot. `Console.stopConflict` and early checks in `mapMark` and the panel `mark` now refuse a second ground (`ground_exists`), any stop after a ground (`ground_last`) and position-only stops within 4 blocks of the previous stop (`stop_duplicate`). Sea trial 22/22. The public trial passes everything except the older aircraft ticket check.

## 0.10.0 · German naval expansion · local verification

The previous handoff described planned work that now exists. Keep the tested tug, Type 1934 and the 30 subsequent models. See [naval operations and QA](docs/NAVAL.md) and [model inventory](MODEL_INVENTORY.md).

- The previous prototype runs covered 40 tug checks and six restart checks. The earlier Z1 run passed 22 checks. This cycle exercised the new 32-hull catalog, VIIC ballast, air and recovery, crane recognition, cargo transfer and slip clearance in 48 checks. The updated Z1 run passed 24 including steering and mooring.
- Dry compartments use the server and client collision frame. The moving deck index now uses 32-block cells. Naval stations share the vehicle register and the kit IDs share HNC technology and factory production. The new project provides 32 naval deployer combinations. Each is an intermediate kit.
- A first release build missed the Mixin refmap despite a working development client. Explicit processor selection, full compile and a packaging check cover this failure. Rebuilt dedicated server started twice with the full mod stack.
- Use the existing D-drive map tiles. No production-world test, NPC crew, commit or push. Full HNC survival acceptance still needs a licensed yard, a live deployer and two nations with real permissions.

## 0.9.1 | Aviation Creative tab

The dedicated aviation group lists all active aircraft kits in Creative mode. Other vehicle groups and assembly restrictions are unchanged. The Forge client test with Turkish localization found the Ju 52 icon on page 2 and verified all 28 kits in the tab and search. Reproduce in the disposable creative world with Gradle flags `-PhnaFlightTest -PhnaTabTest runClient`. The release build validated 592 matching translation keys and the dedicated test server loaded the three 0.9.1 JARs and spawned a Bf 109 E. See `build/tab-client.log` and `build/tab-release/console1.log`.

## 0.9.0 | German Aviation & Aircraft | Local build

The three files in `build/libs` are `historical_nations_arsenal-0.9.0.jar`, `hna_aviation-0.9.0.jar` and `hna_german_vehicles-0.9.0.jar`. The vehicle pack now takes its internal Forge version from Gradle too. Install the matching versions on each client and server. Keep only one copy of each mod. See [aviation operations in English and Turkish](docs/AVIATION.md), [catalog and introduction years](CONTENT_CATALOG.md) and [model measurements](MODEL_INVENTORY.md).

### Implementation

- Kept the Storch entity ID and Immersive Aircraft airplane simulation. The 27 additional aircraft use data-driven handling, original engine loops, cockpit and passenger layouts, controls, gear where applicable and a localized pilot display. The seat API exposes pilot, crew and passenger roles for later integration. NPC pilots are outside this release.
- The Create recipes consume two inputs apiece. Production goes through the existing HNC profiles, calendar, factory and licensing checks. Players build the hangar, runway and service points. Refueling, maintenance and cargo transfer require supplies, access and a parked aircraft. HNC retains authority over territory and war.
- Eighteen armed aircraft use the shared vehicle projectile system with a fictional forward gun, finite ammunition and reload. Practice shots consume ammunition without damaging targets. Bombs and independently operated gunner stations are outside this build.
- The editable projects are in `art/blockbench/vehicles`. The Blockbench MCP workflow uses `tools/airframe_blockbench.js` and `tools/airframes.json`, then `tools/airframe_export.py` converts the saved projects and raw OBJ exports. Run `python tools/verify_aviation.py` after building to check the packaged assets and seat layouts. Keep raw OBJ exports before clearing the build directory.

### Verification on Windows, Java 17, Minecraft 1.20.1 and Forge 47.4.28

| Test | Result and evidence under build/ |
|---|---|
| Gradle and resource checks | 157 definitions, 142 registered items, 127 industrial recipes, technology and license tests, 591 English and Turkish keys per language. The historical validator still flags some older clothing and equipment sources. |
| Release JAR audit | 28 editable projects, 28 distinct meshes, textures, sound files and handling profiles. Span and length within 0.2 blocks of the catalog targets. All 115 seat entries checked for duplicates and ordering. |
| Minecraft client | See [flight results](docs/FLIGHT_TESTS.md) for per-aircraft taxi, climb, bank and landing data. |
| Assembly and service | The Storch fixture rejected missing roof blocks, obstructions and overlapping aircraft, consumed the kit in survival, verified driver and passenger rights, and transferred fuel and cargo and consumed iron for repairs. |
| Cockpit and scale | `cabin2-client.log` and `taxi-test/screenshots` contain the final player-scale and pilot views. Extract `HNA-0.9.0-scale.zip` and open `index.html`. The forebody on larger aircraft was adjusted after the first visual check. |
| War and persistence | `air-war2/console1.log` and `console2.log` cover simulated players in a dedicated HNC war fixture. Live fire, friendly and territory protection, ceasefire, window, hit, practice and dismount checks passed. Ownership and stored ammunition survived the restart. |
| Multiplayer | Two separate Forge clients rode one Bf 110 on an isolated loopback dedicated server with Immersive Aircraft. Both observed flight, banking, automatic retraction and extension, and touchdown. The final positions differed by about 0.13 blocks. See `peer-test/HnaPilot.log` and `peer-test/HnaObserver.log`. |
| Mod compatibility | Dedicated launch with HNC 14.2.1, Create 6.0.8, Immersive Aircraft 1.4.1, MTS 23.0.0, Recruits 1.15.2, Workers 1.7.9.1 and Open Parties and Claims 0.33.0. The Bf 109 E kept its UUID across restarts. The Tiger I and Sd.Kfz. 251/8 asset checks passed with `python tools/check_armor.py 0.9.0`. |

### Scope and open checks

- Calendar gates use January 1 of selected introduction or delivery years. The catalog links the historical sources. Exact dates and every variant detail still need independent historical review. Heights, cockpit furnishings and service liveries are approximations. Some Blockbench checks flagged overlapping or separate parts on layered geometry. The screenshot review cannot exclude every clipping issue.
- Passenger positions use mounted seats and inventories. Large transports have simplified cabins and cargo holds. Passengers cannot walk freely around an aircraft in flight.
- Passenger bank is inferred from heading changes. The observer measured about 16 degrees at peak versus 25 on the pilot client. Multiplayer testing covered one aircraft on loopback. High latency, many simultaneous aircraft and every possible passenger arrangement remain unbenchmarked.
- The client tests used an isolated flat world and scripted inputs. The full mod set was tested on a dedicated server. Offline authentication and update checks logged warnings. No Earth data was downloaded, and no world or server configuration is included in the distribution.




## 0.8.1-dev | German tank line 1939-1945 | 19 December 2026 | BUILT AND TESTED LOCALLY (not committed)

User request: "all important German tanks 1939-1945" before aviation continues. 0.9.0 aviation work below is kept as is. Gradle still names the JARs 0.9.0-dev. Guide: [docs/ARMOUR.md](docs/ARMOUR.md).

### Combat framework (shared by every tank)
- `src/main/resources/hna/armour/tanks.json` + `vehicle/TankSpecs.java`: one table for turret, traverse limit, gun line, reload, seats (loader and commander optional), armour, tracks and optics. `TankMount`, `TankVisuals` and the range tests read it; nothing is Tiger-specific any more.
- Damage model: front/side/rear/roof plate from the round's direction in the target frame, slope from the table, effective armour = armour / cos(angle), ricochet above 70 degrees, penetration falls with range (x0.7 floor), rear penetration x1.25, non-penetration 12 %. Shooter sees "Penetration / No penetration / Ricochet · plate" (EN/TR).
- StuG III: traverse limited to 10 degrees each side. Panzer I: machine-gun main armament fires rifle rounds (`"round":"mg"`), no secondary key.
- `src/armorTest` RangeTest now loads the main ammunition the spec asks for and checks "no secondary weapon" for tanks without a coaxial gun; WarRange expects the spec's damage x1.25.

### Tanks (Blockbench MCP: `tools/tank_blockbench.js` run in Blockbench via execute_script; packaged by `vehicles/tanks.py`; kits in `industry/ProductionPlan.java`, EXPECTED 100)
| Tank | Elements | OBJ W x H x L (m, H with antenna) | Range test | HNC war test |
|---|---:|---|---|---|
| Panzer I Ausf. B | 928 | 2.16 x 3.00 x 4.95 | 16/16 `build/range-de_pz_i_b.log` | 21/21, rear pen 3.75 |
| Panzer II Ausf. F | 976 | 2.24 x 3.17 x 5.35 | 16/16 | 21/21, 6.25 |
| Panzer 38(t) | 951 | 2.15 x 3.30 x 5.14 | 16/16 | 21/21, 12.5 |
| Panzer III Ausf. M | 1034 | 3.19 x 3.39 x 6.73 | 16/16 | 21/21, 18.75 |
| StuG III Ausf. G | 1026 | 3.19 x 3.13 x 7.08 | 16/16 (yaw clamped to 10) | 21/21, 27.5 |
| Panzer IV Ausf. H | 1191 | 3.23 x 3.56 x 7.36 | 16/16 | 21/21, 27.5 |
| Panther Ausf. G | 1103 | 3.47 x 3.91 x 8.67 | 16/16 | 21/21, 30 |
| Tiger II | 1213 | 3.77 x 4.08 x 10.52 | 16/16 | 21/21, 35 |

`tools/tank_range.sh <id>` runs both tests in throwaway copies (`build/armor-test`, `build/armor-core`); logs `build/range-<id>.log`, `build/war-<id>.log`. Regression after the last test change: `build/tanks-regression.log`. The range script prints 15 unique PASS lines; "client round" and "client recoil" are counted once, which gives the 16 checks.
- Offline `gradle build`: 130 definitions, language parity 497/497, 100 production recipes.
- `build/tanks-release/console.log`: copy of the 0.9.0 dedicated setup (Forge 47.4.28, HNC 14.2.1, OPaC, Create 6.0.8, Recruits, Workers, MTS 23.0.0, Immersive Aircraft 1.4.1) with the current three JARs reached Done, ran `/hna compat`, saved all dimensions and stopped. 24 "did not get ID" warnings are the new items in an older world copy. Only ERROR line is MTS's start banner.

- Practice fire (user request): with HNC loaded, a gunner who is the tank's owner or named driver but lacks war conditions now fires a practice round with no nation, so `ArmourRound` never applies hit damage (vehicles, living entities; blocks are never broken). Action bar "Talim atışı: savaş dışında hasar yok". `TankMount.liveFire`/`operator`. War test now 22 checks: "closed window: practice only" and "practice round hit and did no damage" (`build/war-de_tiger_i.log`, `build/war-de_pz_i_b.log` 22/22). Range tests 16/16 for both. Build: lang 498/498.

### Not tested / open
- Practice fire was checked against a hostile MTS tank only; the no-damage path for players and mobs is the same code (`onHit` only runs with a nation) but was not hit in a test. Only Tiger I and Panzer I were re-run after this change.
- No person has driven the new tanks or looked at them from outside in game. Only the Panzer IV was rendered in game (`run/screenshots`); the others were checked in Blockbench screenshots and as item icons.
- Driving performance (engine power, mass, gear ratios) is set per tank but was not measured. Two-client sync was only tested on the Tiger I.
- Remaining check_model "floating" notes are cubes on mesh wheels, rings and barrels, and the Panzer I girder; two Panzer II leaf springs sit under 1 cm off their bogie.
- Later variants (Panzer IV earlier versions, Jagdpanther, Jagdpanzer IV, Hetzer, Elefant, Marder, Wespe, Puma) are not modelled; the current list is the main gun tanks and the StuG.

### Exact next step
Ask the user whether to commit the 0.8.1 tank line, then resume 0.9.0: an armed German aircraft (Bf 109 E or Ju 87 B) using the shared `tanks.json`-style gun table and ArmourRound.

## 0.9.0 | German aviation | 19 December 2026 | DEVELOPMENT BUILD, TESTED LOCALLY

Scope of this checkpoint: Fieseler Fi 156 Storch in the separate Immersive Aircraft addon `hna_aviation`, hangar assembly, factory kit and HNC ownership. Guide: [docs/AVIATION.md](docs/AVIATION.md). No push.

- `build/libs/historical_nations_arsenal-0.9.0-dev.jar` SHA-256 A8D3479F4DE9B8F59B16E1560ACE2D7259E3A8A0172208AF9C43D00EA9868678
- `build/libs/hna_aviation-0.9.0-dev.jar` SHA-256 2F00346DA71D5B9853BF3D37EE4D6CDC0BCD17150CE6778D96282D932C691A08 (no test classes)
- `build/libs/hna_german_vehicles-0.9.0-dev.jar` SHA-256 2043C50D251E0B7A1B6CC43B851EBFB36014F7DC271E1FB5ACE6FD088F6830BC (unchanged pack content, same hash as 0.8.0)
- Java 17, Gradle 8.8 offline `build` passed: 122 definitions, 92 recipes, language parity 474/474.

### Work done in the resumed session
- The first scripted flight (`build/flight-run1.log`) had failed "airborne": the test held W, which in Immersive Aircraft pushes the nose down. Input fixed to throttle plus S (pull). Aircraft data unchanged.
- Blockbench MCP: group names `left/right` and `aileronL/aileronR` were on the opposite sides (check_model wrong_side), so the ailerons deflected the wrong way. Renamed in the live project, pedals closed onto the floor, saved and re-exported (`tools/flight_export.py`, 14.25 x 3.48 x 9.93 blocks).
- Renderer: the elevator followed the throttle input and the rudder deflected the wrong way. Both now follow IA's pitch and yaw inputs with the correct sign.
- HNC ownership for the aircraft (reuses `VehicleOwnership`): registered on assembly, unauthorized players cannot take the pilot seat, open the hold or eject the pilot (IA sneak-click), a tick guard removes an unauthorized player who ends up in the pilot seat, passengers stay open, entry removed when the aircraft is destroyed. `/hna vehicle` commands work while seated (`VehicleCommands.aircraftRiding` hook).

### Tests actually run
- `build/flight-0.9.0.log` (client run `-PhnaFlightTest`, disposable world `build/flight-test`): 16/16 PASS. Hangar: incomplete roof and obstruction rejected, one kit consumed, two seats, overlap rejected. Ownership with a Forge FakePlayer: registered to the assembler, stranger refused the pilot seat, tick guard lifted a forced stranger out, named driver admitted, stranger admitted as passenger, stranger cannot eject the pilot. Flight with client key inputs: powered rollout, lift-off after about 13 blocks, climb to about 20 blocks, left bank turns left. Screenshots in `build/flight-test/screenshots/2026-12-19_18.58.*`.
- `build/aviation-release/console.log`: dedicated Forge 47.4.28 server with HNC 14.2.1, OPaC 0.33.0, Create 6.0.8, Recruits 1.15.2, Workers 1.7.9.1, MTS 23.0.0, Immersive Aircraft 1.4.1 and the three 0.9.0-dev JARs reached Done, `/hna compat` listed Immersive Aircraft, saved all dimensions and stopped. Only ERROR line is MTS's start banner.

### Not tested / open
- No real second client: ownership was tested with a server-side FakePlayer. Municipal/state transfer and war seizure with real HNC towns and nations not run for aircraft.
- Landing, fuel consumption over a full tank, crash damage and repairs, the hold GUI and upgrades are IA behaviour and were not exercised by a person.
- check_model still lists 72 cube-on-mesh "floating" parts (measured as touching meshes) and a texel-density note. See MODEL_INVENTORY.md.
- Scope gaps before calling 0.9.0 complete: only one aircraft (unarmed). No combat aircraft, no airfield infrastructure beyond the hangar check (runway, fuel depot), no reuse yet of the 0.8.0 combat framework for aircraft weapons.

### Exact next step
Add a second, armed German aircraft (Bf 109 E or Ju 87 B) to `hna_aviation` through Blockbench MCP, wiring its gun to the 0.8.0 round and ammunition framework (`registry/entity/ArmourRound`, `network/TriggerPacket`) rather than IA's built-in weapons, then extend `src/flightTest` with a firing check. After that, decide with the user whether airfield multiblocks belong in 0.9.0 or a later version, and only then promote 0.9.0-dev to 0.9.0.

## 0.8.0 | German armour | 19 December 2026 | BUILT AND TESTED LOCALLY

Scope selected for this checkpoint is the Tiger I and Sd.Kfz. 251/8 ambulance. Read [ARMOUR.md](docs/ARMOUR.md) and [MODEL_INVENTORY.md](MODEL_INVENTORY.md). Source and assets are in the working tree. No push. Do not regenerate the previous vehicles.

- `build/libs/historical_nations_arsenal-0.8.0.jar` SHA-256 1EB753F5C476DA29CCE76A926A2E460E385A12F8324F2E6B8D3A965764A1C429
- `build/libs/hna_german_vehicles-0.8.0.jar` SHA-256 2043C50D251E0B7A1B6CC43B851EBFB36014F7DC271E1FB5ACE6FD088F6830BC
- Java 17, Gradle 8.8 offline build passed with 91 distinct recipes, 121 content definitions, 8 inherited reference warnings. `tools/check_armor.py 0.8.0` passed export, muzzle, seat, crate, packaging and language parity (469 main keys, 78 pack keys). Fixture jars moved to build/armor-fixtures.
- `build/armor-release/console.log` dedicated production pair reached Done, /hna compat, saved all dimensions and stopped. Forge 47.4.28, MTS 23.0.0, HNC 14.2.1, OPaC 0.33.0, Create 6.0.8, Recruits 1.15.2, Workers 1.7.9.1. The additional /hna help probe is not a registered command. Offline update and session services unavailable.
- Forge development tests in isolated copies, not the production server. `build/armor-aim.log` 16 passes including real ammo, trigger, reload, empty rack, secondary, swept wall, 30 degree yaw and -9 degree pitch with animated muzzle error below 1e-12 blocks. `build/armor-war.log` 20 passes including synthetic war, claims, closed window, paused war and a 24-point hit on another MTS Tiger. `build/dual2/` 12 server checks plus round and recoil seen by two separate Forge clients on localhost. Test code in src/armorTest. Only enable -PhnaArmorTest with disposable saves.
- `build/armor-drive.log` Tiger turned, accelerated and braked to zero at t=540. Test client hung on exit and was stopped. `build/armor-reach.log` 11/11 interactions across both models. The last engine tune and ambulance came after the two-client test. MTS occasionally logs a saved NBT builder factory error also visible in 0.7 tests. Long-term persistence, large battle load, remote latency and every geometry warning remain unverified.

### Recovery evidence

Recovered uncommitted work above dfb1fbc (0.4.0). Both 0.7 release hashes and 0.5-dev match. 0.6-dev on disk is EE61AE093FE11CFA1BE166CB501BDBB27BEE8500CC26866BB32696C096E9C883, different from the archived hash. Kept untouched. License payment/recovery, 75 recipe search, factory/basin, ownership, 107/107 reach and dedicated startup are supported by local logs. Prior open manual tests below remain open.

## Archived checkpoint: 0.7.0 — German ground vehicles (MTS content pack) — COMPLETE (local build)

Started and finished on 12 December 2026 after the user confirmed 0.5.0 and 0.6.0 as finished checkpoints. Next is 0.8.0; not started.

**Artifacts:** `build/libs/historical_nations_arsenal-0.7.0.jar` (main mod) and `build/libs/hna_german_vehicles-0.7.0.jar` (MTS content pack, mod id `hna_de`). SHA-256 4d04d508bc80b81f6bfee6975e1a5b5f3f0d4702eacee5cc96ce6982a5455a73 and 9f0c35b6c0d7f4313116fac1758aa937f72b3deeefa17b3f9174d447d57d9fdc. Not pushed to GitHub.

**Dependencies:** Forge 47.4.28, Java 17, Immersive Vehicles (MTS) 23.0.0 (compile-only; `-PhnaMts` adds it to dev runs; never bundled, All rights reserved), HNC 14.2.1, Recruits 1.15.2, Create 6.0.8, Blockbench 5.2.4 + blockbench-mcp 0.5.0.

### Vehicles (12 kits, 14 MTS vehicle definitions including two variants)
All at 1:1 scale from the dimensions in [HISTORICAL_REFERENCES.md](HISTORICAL_REFERENCES.md), built through Blockbench MCP (`tools/bb_vehicle.py`), 0 geometry issues in Blockbench MCP's `check_model`, editable `.bbmodel` in `art/blockbench/vehicles/`, OBJ and PNG in the pack. See [MODEL_INVENTORY.md](MODEL_INVENTORY.md).
- VW Type 82 Kübelwagen, Horch 901 (4x4), BMW R 75 sidecar outfit (driven sidecar wheel), Opel Blitz cargo truck, Blitz ambulance, Blitz bus, Mercedes-Benz 170 V (+ taxi and police variants), Opel Olympia OL 38, Mercedes-Benz 770 tourer, VW Type 11 (1945 onwards), Lanz Bulldog tractor, tandem-axle cargo trailer (hooks onto the Blitz, Horch and Lanz).
- 8 wheel types, 8 engines, built-in seats and storage crates.

### Playtest fixes (19 December 2026)
- Click layout generated by `vehicles/defs/common.py` `finalize()`: door click strips on the lower 60 % of each door panel, following the door (`applyAfter`) and pushed out past seats that stick through the door; body boxes over seats, crates or doors lose the click type; bus passenger seats use the smaller `de_seat_compact`.
- Body gaps closed and models rebuilt through Blockbench MCP (Olympia, 170 V ×3, 770, Horch 901, Blitz ×3, Type 11, Type 82). `check_model`: 0 geometry issues on all vehicle models except the Type 82's 16 deliberately unpaired side details.
- Checks: `tools/vehicle_gap_audit.py` (x-ray of the body sides) and `tools/vehicle_click_audit.py` pass on all vehicles. In game (`-PhnaReachTest`, `DevVehicleReachTest`): 107 of 107 seats, doors and crates reached through MTS's own click selection and interaction packet. Real-player testing on the server was not repeated.

### HNC ownership and help (main mod)
- `vehicle/VehicleOwnership`: server-side register keyed by MTS's persistent vehicle UUID. A placed vehicle is registered to the placing player (mixin on the MTS vehicle constructor). Kinds: private (player), municipal (HNC town; managed by the mayor), state (HNC nation; managed by leader and high command, driveable by military commanders). Up to 32 named drivers.
- `mixin/mts/PacketEntityInteractMixin`: every right-click on an MTS vehicle or part (seats, storage, doors, part fitting, tools) is checked on the server; unauthorised clicks are dropped. Passenger seats stay open unless the vehicle is MTS-locked (configurable). A tick guard lifts unauthorised players out of a driver's seat reached by changing seats. Attacks are left to MTS's own damage rules.
- Config `[vehicles]`: protectRegistered, openPassengerSeats, warSeizure (off: protection holds in HNC wars), operatorBypass.
- `/hna vehicle info | help | transfer player <p> | transfer town | transfer nation | driver add/remove <p> | claim <p>` (claim: operators, for vehicles placed before 0.7.0). Help screen with enter, start/stop, drive, seats, refuel, storage, repair and ownership, English and Turkish. Network protocol 5.

### Tests actually run
- `gradlew build` (compile, content validation, lang parity 453/453) passed.
- Scale scenes with player, uniformed armor stand and a 3 m-storey building, viewed: run/screenshots/2026-12-12_18.54.31–18.56.07 (Blitz family, Kübelwagen), 19.09.45–19.10.57 (170 V, taxi, police), 19.15.54–19.17.06 (Olympia, 770, Horch), 19.35.24–19.37.00 (Type 11, Lanz, R 75, trailer).
- Scripted drive tests with driver inputs only (seat, start, throttle, shifting, steering, brake): Kübelwagen, Blitz, bus, Horch 901 (about 72 m, 1→5), BMW R 75 (about 51 m, 1→4), Lanz Bulldog (about 19 m, cruising about 18 km/h after re-gearing). Logs build/vehicledrive_*.log. This is not keyboard driving by a person.
- Ownership test through MTS's real click packet (`-PhnaOwnerTest`, logs build/vehicleowner_run.log and _run3.log): registration on placement, stranger refused at the driver's seat, passenger seat open, tick guard removal, named driver admitted — 7/7 PASS on the bus and on the 170 V.
- Help screen viewed in game: run/screenshots/2026-12-12_22.43.34.png.
- Dedicated server (run-server) with HNC 14.2.1, OPaC 0.33.0, Recruits 1.15.2, MTS 23.0.0 and the pack: started, 0 errors, `/hna compat` lists MTS (build/server_070.log, rechecked with the final JARs in build/server_070b.log). The test server's 0.4.0 JAR was moved to run-server/mods-disabled.

### Not tested / open
- Two real players (a stranger clicking another player's vehicle in multiplayer), municipal and state transfers with real HNC towns and nations, war seizure.
- Trailer coupling while driving, the ambulance and the cars other than the 170 V driven, storage crate refusal (same code path as seats, not run separately), fuel pumps and repairs.
- Sources still pending: Blitz ambulance body, 170 V police livery, cargo trailer (representative, not one documented type). Wikipedia rows are secondary sources. Engine icons for five engines reuse the Opel engine icon.
- Production servers need diesel for the Lanz: MTS adds a `diesel` fuel entry to mtsconfig.json at start (accepts diesel, biodiesel, creosote, oil, lava by default).

## Previous checkpoint • 0.6.0-dev

**0.6.0-dev** started on 12 December 2026 at the user's request. This is a development checkpoint. The 0.5.0 development JAR is preserved with its open verification items below. No 0.7.0 work has started.

### Industrial production

- Added 75 server-gated Create deployer recipes across textile, machinery and general factories plus 14 Create basin material recipes. Existing assets are reused. No new model was created. See [factory guide](docs/INDUSTRY.md).
- Reused HNC industry registration and statistics, verified OPaC plots, stamped machine identity, HNC production rights and ownership. Added report permissions, search, material availability, current machine status and completed factory output in English and Turkish.
- Changed build.gradle, gradle.properties, HistoricalNationsArsenal, HnaConfig, ContentValidationMain, HnaCommands, HnaNetwork, HnaClientForgeEvents, DevAutoScreenshot, both language files and documentation. Added industry/FactoryLine, industry/ProductionPlan, network/ProductionRequest, network/ProductionSnapshot, client/ProductionScreen, recipes/textiles and src/industryTest.
- Java 17 and Gradle 8.8 offline build passed. Forge 47.4.28, HNC 14.2.1, OPaC 0.33.0, Recruits 1.15.2, Workers 1.7.9.1 and Create 6.0.8. Artifact build/libs/historical_nations_arsenal-0.6.0-dev.jar. SHA-256 5234C59A2F9A425DFFC9FEC195383E9D4B6CF24B7DAEF7B34C9F880CC93AE5B7. No test fixture classes in the dev JAR.
- Dedicated fixture build/test06/test4.log passed a real OPaC claim and HNC municipal factory with injected shaft speed. Native deployer and depot ticks produced one smock, consumed one wool and one sheet and recorded one product. Suspension during processing preserved inputs. Unlicensed, wrong-sector, unauthorized owner and future-year checks passed. Native basin mixing consumed four strings, one dye and 250 mB water for one wool. A dry basin and simulated lookups added no output. All 75 ingredient pairs were checked against Create and the active 1936 technology state. Only the smock and wool received physical completion tests.
- Actual Turkish client screenshot at build/factory-preview/screenshots/2026-12-12_16.13.56.png captured before the machinery and bag additions. The saved factory had no live shaft power after restart and the panel reported that accurately.
- Two separate client sessions did not complete. The auditor connection timed out at 127.0.0.1:25786 despite server startup. Visitor did not reach login. The isolated server shut down cleanly. The fixture's simulated role tests passed. No two-client success is claimed.

- The packaged development JAR passed dedicated startup, registry validation and clean shutdown both standalone and with all five integration dependencies. Logs are build/recheck06/bare/result.log and build/recheck06/all/result.log.

### Next checkpoint

Repeat multiplayer checks on a reachable test server. Exercise full kinetic networks, belt transport, factory transfers, private and state permissions, partially installed dependencies and licensed foreign production. Complete other industrial lines and physical vehicle assembly adapters before considering release. No actual vehicle content is registered yet. All earlier historical source and Workers warnings remain open.

## Previous checkpoint • 0.5.0-dev

## Implemented

- Production decisions use the HNC calendar, the existing primary profile, introduction and retirement metadata and currently active production agreements. Possession is independent.
- Nation leaders can offer, accept, decline, withdraw and conditionally revoke licenses. Prices use the issuer's HNC currency. Server-side checks include nation identity, embargoes, active war, ownership of domestic rights and available funds.
- A searchable registry view, item previews, historical dates, access indicators, country labels and term controls are available in English and Turkish. Use /hna technology or the profile button.
- No new models were required. The preview uses existing registered items.

## Changes and evidence

Changed build.gradle, gradle.properties, HnaConfig, HistoricalDates, HncBridge and HncBridgeImpl, HnaCommands, HnaNetwork, ClientPacketHandler, ProfileSelectionScreen, DevAutoScreenshot, ContentValidationMain and both language files. Added technology classes, TechnologyScreen, TechRequest, TechSnapshot and the isolated LicenseSmoke fixture. Documentation includes README, CHANGELOG, CONTENT_CATALOG, HISTORICAL_REFERENCES, COMPATIBILITY, MODEL_INVENTORY and docs/TECHNOLOGY.

- Offline Gradle 8.8 build and validation passed. The default wrapper lock was read-only. Used local Gradle 8.8 with a writable project cache and JDK 17. Output is build/libs/historical_nations_arsenal-0.5.0-dev.jar. SHA-256 84A0D5DCAE786DC0D2D98CD2EE4F47CEFC89C0CD5ADB14B634A4FBED84FD786B. The development JAR excludes the smoke fixture.
- Validated all 106 definitions, including 91 item date boundaries, translation parity, replay prevention, permanent and limited terms, revocation and save/load. Eight source warnings remain.
- Two synthetic ServerPlayer instances in a dedicated Forge world exercised HNC towns, nation leadership, insufficiency of funds, self-acceptance denial, a 35 TRY payment from 100 TRY, duplicate rejection and unchanged inventories. A normal restart verified access and balances, followed by revocation.
- A separate restart restored a deliberately pending contract from the two matching HNC ledger entries without a second debit. This simulated the persisted interruption state, not an abrupt process kill. Logs are under build/smoke05/deals and build/smoke05/verify.
- Captured English standalone and Turkish HNC screens in run/screenshots/2026-12-12_14.58.21.png and build/core-preview/screenshots/2026-12-12_15.01.37.png respectively during development. These preview revisions predate the final no-nation label adjustment. See COMPATIBILITY.md for exact versions and limitations.

## Remaining before release

Run live end-to-end negotiation from two separately connected clients, including invalidated offers, embargoes, dates and changed permissions. Verify both clients' refreshed views, paid and free terms, inventory indicators and small GUI scales. Investigate the inherited Workers mixin warnings. Check the eight provisional historical source records listed in HISTORICAL_REFERENCES.md. Do not promote this development artifact or advance versions before the required checks pass.

Next step is a two-client test in an isolated HNC world with two authorized nation leaders. Preserve the original test evidence and repeat acceptance, payment and revocation from the actual GUI.

## Dedicated server follow-up

The final dev JAR passed standalone startup, HNC 14.2.1 startup with Create 6.0.8, Recruits 1.15.2, Workers 1.7.9.1 and OPaC 0.33.0, catalog validation, date query and clean shutdown. Both JAR hashes matched the development artifact.

**Deployment blocker** — Recruits 1.14.2.3 from the local Hearts Of Steel I launcher fails to start with HNC 14.2.1. See COMPATIBILITY.md and build/smoke05/installed/smoke.log. Use matched 1.15.2 test clients for the next multiplayer test. No production or launcher installation was changed.

The matched control run passed with only Recruits changed to 1.15.2 in the isolated copy.

## Archived prototype notes · superseded by the 0.10.0 report above

**Done and tested in-game** (scripted client test: `gradle --offline runClient -PhnaNavalTest`, then `-PhnaNavalPhase=2`; logs in build/naval-run*.log):
- Phase 1–2: original HNA naval engine and prototype `de_harbour_tug` (Blockbench MCP model). Phase 1: **40/40 checks passed** (run14). Phase 2 restart persistence: **6/6 passed** (run15).
- Deck collision was rewritten (`DeckPhysics`): exact collision in each vessel's frame (yaw rotation + pitch/roll shear, `VesselPose.toFrame`), vanilla step-up, depenetration. Mixin is now `@Inject` at RETURN of `Entity.collide`. Carry also runs in the frame.
- Fixes in this session:
  - client vessel froze after teleports (`lerpTo` snaps jumps > 8 blocks);
  - stale cached pose after a teleport;
  - hull outline now samples the stem and stern posts;
  - wrecks rest on the seabed instead of falling out of the world;
  - cargo from a sunk hull floats up at the last water surface;
  - `setHeadingForAdmin`;
  - kit item icon + model (`naval_export.py` → `obj_icon.py`).
- Test env: the copied world's `hna_render_test` datapack ran `kill @e` on every load. It was moved to build/naval-test/disabled-datapacks.
- Phase 6 wake polish: denser foam, new `foam_churn.png` propeller-wash core, world-scaled UVs, wider Kelvin arms, two-crest bow wave. **Not yet re-screenshotted.**


### 2026-12-20: navy in HNC `/n info`
- HNC: new read-only hook `api/NationInfoRegistry`, used by the nation panel (`PoliticalPanel`, NATION view) and by the chat fallback (`NationCommands.nationInfo`). The HNC JAR stays at 14.2.1; it was rebuilt, copied to `libs/`, and the old JAR was backed up to `D:\hnc-work\jar-backup\`.
- HNA: `naval/NavalFleet` counts the vessels a nation owns as state property (VehicleOwnership `STATE`, `naval:*`), grouped by ship type. Registered through `HncBridge.registerNationInfo`; an older HNC is skipped. Lang keys `hn.panel.navy*` are in EN and TR.
- Test: `runClient -PhnaNavalTest -PhnaCorePreview -PhnaNavalPhase=7` → 8/8 passed. Screenshot: docs/screenshots/navy_in_nation_info_tr.png. The chat fallback (clients without the HNC panel) compiles but was not run.

Player report: leaving the trawler dropped the player from high up. `LivingEntity.stopRiding` calls `removePassenger` before `getDismountLocationForPassenger`, so `NavalVessel` lost the seat and used the bounding-box top (10 blocks on the trawler). The seat is now kept for that call, and `standingHeight` places the rider on the hull solid under the station. Public trial: the helm exit lands 3.30 blocks above the hull origin, on the wheelhouse floor (3.26). The sea trial passes; the older aircraft ticket check still fails.
