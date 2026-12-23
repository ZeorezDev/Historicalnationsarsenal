# Changelog

<!-- gb-phase2:begin -->
## 0.13.0 — British Empire Phase II: ground vehicles · 23 December 2026

- Added the `hna_british_vehicles` pack with 127 British and Commonwealth vehicles and trailers: 22 cars, 10 light military vehicles, 25 lorries, 14 Commonwealth types, 10 buses, 11 motorcycles, 13 farm and industrial machines, 13 emergency and special vehicles and 9 trailers. Every model is an original Blockbench project with interior, dashboard and right-hand drive. The American Willys and Dodge keep left-hand drive.
- Added nine creative tabs, kits, Create pairs, periods, sources and descriptions in English and Turkish. The Willys MB and both Dodges are imports and need a foreign licence.
- Added working vehicles: tankers refuel, workshops repair with iron from their storage, ambulances treat with medical kits, fire engines put out fires with water from their tank, tippers unload onto the ground, the roller surfaces a path, the forklift moves a chest's contents, and tractors plough, drill and mow. Everything comes from real storage. Matching German and Soviet types do the same. `vehicles.workingVehicles` in the server config turns it off.
- Added recovery towing. The Scammell Pioneer, CMP wrecker and the low loader take vehicles of all three packs in tow.
- Fixed for all packs: when a Workers or Recruits driver started an engine, other players saw and heard it standing still with the engine off. Clients now start the engine too.
- Fixed for all packs: hard corners no longer throw up a thick white burnout cloud.
- Fixed for all packs: vehicles climb full blocks on their wheels and no longer stop in front of a slab, motorcycles and sidecars no longer hang on ledges, long full-throttle work no longer destroys engines, and a wall costs damage by speed instead of blowing up the vehicle.
- Fixed: the doors of the British vehicles swung into the cab. All 215 now open outwards.
- Fixed: the forks of the BMW R 75 and the Soviet motorcycles and the front wheels of six Soviet armoured cars and carriers turned against the steering. The BMW's front mudguard and headlight now turn with the fork, and so does the headlight glass of every motorcycle.
- Fixed: riders of the German and Soviet vehicles stuck out of the bodywork. Seats, rider size and direction now follow each body, and passengers on side benches face inwards. The crews of closed armour, the Sd.Kfz. 251 crew and the drivers of the BTR-40 and BTR-152 are not drawn, so the driver's view stays as it was. A commander who opens the hatch is visible.
- Fixed: the last seats of the BTR-40 and BTR-152 were behind the rear wall, outside the vehicle.
- Fixed: the steering wheels of the Lanz Bulldog, VW Type 11 and 82, Kommunar, STZ-1 and Universal were tilted away from the driver. Wheel, column and turning axis now match.
- Fixed: a towing loop with two trailers could lock the server tick.
- German and Soviet vehicles gained exhaust smoke by load, body roll and pitch, and dust, mud and water at the wheels.
- See [vehicles, dates and inputs](CONTENT_CATALOG.md), [models](MODEL_INVENTORY.md), [sources](HISTORICAL_REFERENCES.md) and [test results and limits](DEVELOPMENT_PROGRESS.md).

<!-- gb-phase2:end -->

## 0.13.0 — British Empire Phase I · 22 December 2026

- Added 146 equipment items, 33 personnel sets and seven national or regional profiles. All new names, descriptions, periods and five creative tabs have English and Turkish entries.
- Separated common British stock issue from the production rights of each profile. Added 143 fixed Create input pairs, import and experimental exceptions, dated service windows and technology checks. Existing German and Soviet IDs remain unchanged.
- Extended Worker clothing exchange and Recruit supply, including three crew uniforms. Added two bayonets using the existing tool tier and melee handling. Updated profile selection for small screens.
- Added 146 editable Blockbench projects, runtime armor and held-item geometry, weapon and equipment animation tracks, and ten original audio variations. The British expansion in this version covers personnel and equipment only.
- See [equipment, dates and inputs](CONTENT_CATALOG.md), [asset list](MODEL_INVENTORY.md), [historical sources](HISTORICAL_REFERENCES.md) and [test evidence](docs/british).

## 0.12.0 — Soviet Union Phase V: naval and maritime · 22 December 2026

- Added 61 Soviet vessels to the existing HNA naval engine: 4 battleships, 10 cruisers, 8 destroyer and leader classes, 10 patrol, torpedo, minesweeping, river and auxiliary types, 7 submarine classes, 17 civilian ships, 3 fishing vessels and 2 unfinished projects. Every model is an original Blockbench project with its own interior.
- Added six English and Turkish creative tabs and 51 Create production pairs. Foreign-built, leased and transferred ships need an import licence or have no recipe. Project 23 and Project 69 are creative-only and labelled alternate history.
- Added icebreaking for the four icebreakers. Ice is opened block by block and never in another town, a claim, a parcel, a war-flag zone or spawn protection. **Behaviour change:** surface ice now stops every other ship. Set `naval.ice.iceStopsShips = false` for the old behaviour.
- Added engineer and cargo operator crew posts to Soviet and German ships. An engineer saves a tenth of the fuel and patches a stopped ship with iron ingots from the hold.
- Commercial fishing now works on every hull marked `fishing`: the RT trawler, seiner and motor boat as well as the German trawler.
- Added steam, diesel and electric engine beds, propeller, hull water, interior, ice, winch and heavy-gun sounds. Battleships and cruisers use a deeper gun report.
- Fixed for all ships: the sea surface was drawn inside compartments below the waterline. Such rooms now mask it.
- Fixed for all ships: wakes had hard square edges. Trails, propeller wash and bow foam now fade out.
- Fixed: vent bubbles of a diving submarine appeared inside the pressure hull.
- The server log now names the reason when a crew route is held.
- The crew button on the HNC world map now sits in the map toolbar next to Routes, in the map's own style. It used to cover the coordinates in the bottom bar.
- Fixed: guns can no longer train through the superstructure on the Soviet ships that define blind arcs.

<!-- end of Soviet navy -->

## 0.12.0 — Soviet Union Phase IV: aviation · 22 December 2026

- Added 54 Soviet and Lend-Lease aircraft to the existing `hna_aviation` addon: 17 fighters, 12 bombers and attack aircraft, 5 transports, 7 trainers and liaison types, 4 maritime aircraft and 9 jets. Every model is an original Blockbench project at 1:1 scale with a cockpit, turning propellers, moving control surfaces and, where the real type had it, retracting gear.
- Added six English and Turkish creative tabs and 51 Create production pairs. The P-39, C-47 and PBY need an import licence. The Il-14, Be-6 and Su-9 are creative-only prototypes.
- Added water handling. The MBR-2, Be-4, PBY-5A and Be-6 take off from and land on water, can be assembled at a quay and use the ground services from a dock. The PBY also has wheels.
- Added synthesized engine, gun, gear, wind, touchdown and splash sounds, exhaust smoke at the engine outlets, muzzle effects and a cockpit HUD line for boat hulls.
- Civil transports expose pilot, copilot, navigator, engineer, cargo and passenger roles to the existing crew panel. NPC pilots fly the existing cargo routes with them.
- Fixed: a player boarding an aircraft flown by an NPC was seated as its pilot, because vanilla puts players in front of mobs. Paid air tickets were therefore always refused. Ticket holders, and anyone not allowed to fly the aircraft, now sit behind the crew. This also affected the German aircraft.
- Fixed: tickets for nation-owned vehicles use a member town's currency when the nation has no official one.
- Fixed: the server no longer simulates hull drag for a flying boat that a player is flying, which used to hold it below take-off speed.

<!-- end of Soviet aviation -->

## 0.12.0 — Soviet Union Phase III · 22 December 2026

- Added 11 light, 9 medium and 9 heavy tanks, 8 self-propelled vehicles, 6 wheeled vehicles and 4 experimental machines. Two early T-54 variants use separate dates.
- Added six English and Turkish creative tabs, 43 production kits, Soviet cannon supplies and prototype restrictions in the existing technology and licensing path.
- Extended the MTS combat bridge to Soviet vehicles with off-centre pivots, limited casemate movement, matching ammunition and crew roles. Added procedural engine, track, suspension, traverse and hatch audio, exhaust and terrain effects, plus camera and particle preferences.
- Retained the German combat and naval systems, Soviet Phase I and II items, and existing saved IDs. See [development status](DEVELOPMENT_PROGRESS.md) for the test limits.

<!-- end of Soviet armour -->

## 0.12.0 — Soviet Union, Phase II: ground vehicles · 21 December 2026

- Added 49 Soviet and Lend-Lease ground vehicles in a new Immersive Vehicles pack, `hna_soviet_vehicles-0.12.0.jar`. It has 12 cars and staff cars, 16 trucks and special bodies (ambulance, workshop, fuel tanker, fire engine), 5 buses, 3 light 4x4s, 7 tractors and crawlers, and 3 motorcycles, each solo and with a sidecar. No tanks.
- Every model was built in Blockbench through Blockbench MCP at 1:1 scale. Each has an interior, see-through glass, opening doors, a turning steering wheel or fork, and headlights, tail lights and brake lights. Crawlers have turning road wheels, sprockets and moving track links (the existing track animation now also drives `hna_su` crawlers), plus steering clutch levers. The model check reports no floating parts and no overlapping faces in any vehicle body.
- Added original synthesized sounds: petrol, diesel and motorcycle start, run and stop loops, car, truck and motorcycle horns, and a siren for the fire engine and ambulance.
- Vehicles handle according to their real mass, engine, gearing and drive layout (rear-wheel, four- and six-wheel drive, skid-steered crawlers). Trucks carry cargo crates, the tanker carries fuel barrels, the ambulance carries a medical cabinet, the workshop carries a tool locker and tractors have a tow hitch.
- NPC crews can now drive `hna_su` vehicles through the existing road adapter, and cargo delivery recognises Soviet cargo crates. Civilian workers are refused as drivers of military vehicles, as for the German ones.
- Added 48 Create deployer recipes (casing plus a fitting that matches the vehicle's job) with calendar dates and the existing licence rules. The Lend-Lease Studebaker US6 is never domestic, even for the Soviet Union, so it has no recipe.
- Added three English and Turkish creative tabs: Soviet Civilian Vehicles, Soviet Military Transport and Soviet Industrial & Agricultural Vehicles. Each lists the kit and, when the pack is installed, the finished vehicle.

## 0.12.0 — Soviet Union, Phase I · 21 December 2026

- Added an ideology-independent Soviet equipment profile, 24 firearms, 41 military wearables, 21 civilian pieces, 12 field and supply items and 22 military loadouts.
- Added four English and Turkish tabs, ten synthesized effects and 98 Create production pairs. The existing licensing, calendar and factory services handle progression.
- Military crew assignments can issue complete clothing kits to unequipped personnel from the assigning player's supplies. Owners can exchange an employed Soviet Worker’s clothing with a crouch interaction.
- Added [local tests and model tools](tools/soviet). Soviet vehicles are outside Phase I. The German vehicle and aviation JARs carry the new version for compatibility.

## 0.11.0 · Crew, transport and commercial fishing · 21 December 2026

- Added persistent citizen and entity assignments, operator checks against HNC service and employment, physical boarding and three vehicle adapters. No NPC weapon controller was introduced.
- Added K and Shift+K dispatch panels, stop capture, repeated routes, physical transfers, free transport and opt-in HNC ferry fares.
- Added a trawl rig, anchored fishing cycles, pressure recovery, hold checks and port returns. Added edible vanilla fish to HNC's municipal tag.
- Fixed: crew assignment rejected every Workers 2.x employee ("check permissions and employment"), because the owner check expected Workers 1.x's TamableAnimal base class. The owner is now read through the worker's own getOwnerUUID. Verified in the Forge client with Workers 2.1.0: both trawler seats were assigned through the panel's server handler and the full fishing trip passed.
- Rewrote NPC boarding. Crew previously walked toward the vehicle's centre (on the water for ships), were re-ordered only every 20 ticks while Recruits/Workers AI overrode them, could only mount near the centre, and gave up after 20 s. A boarding goal now takes priority over their own AI. It walks to standable points around the real hull, splits long walks into reachable legs, opens and re-closes wooden doors and gates where the controller may interact, steers and jumps over small obstacles beside the hull, swims when needed and tries another side when an approach stalls. Last resort: after `boardingAssistSeconds` (45 s) an NPC within `boardingAssistRange` (32 blocks) may climb aboard directly; 0 disables it. Verified with Workers 2.1.0 through a closed door (assist disabled), plus Recruits naval and MTS/aircraft trials.
- Fixed map route planning that appeared to do nothing. Right-clicks on unloaded areas were refused, and the refusal went to the action bar hidden behind the map. Ships can now take far map points at sea level without loading chunks; depth and protection are checked once the vessel reaches loaded terrain. The map card shows success or the exact reason in colour. The type toggle only offers types the selected vehicle can use, and a trawler starts on Fishing ground. New messages explain a missing port, a ground under 24 blocks from the port, shallow water and the wrong vessel; the crew panel uses them too.
- A route now holds at most one fishing ground, and it must be the last stop, since expeditions fish at the final stop. Waypoints, fishing grounds and airports can no longer be stacked within 4 blocks of the previous stop. The map card and the crew panel explain each refusal.
- Fixed riders dropping onto the deck from about 10 blocks up when leaving a ship seat or helm. Vanilla removes the seat before asking for the dismount spot, so the hull fell back to the top of its bounding box. Riders now step onto the floor under their station, and unseated riders onto the main deck amidships.
- See [crew controls, recordings and qualification limits](docs/CREW.md). This is a local acceptance candidate.

## 0.10.0 · German naval expansion · 20 December 2026

- Added a standalone vessel engine, 17 surface combatants, five submarines, ten civilian ships and an editable portal crane. Added a dedicated naval tab, English and Turkish names, controls and dock messages.
- Added walkable moving decks, stations, physical inventories, submerged compartment checks, engine and water loops, animated turrets, recoil, muzzle smoke, tracers, impact effects and optional camera shake.
- Connected the 32 hull kits to Create deployers and the HNC production, ownership, calendar and licence systems. Added surveyed quays, timed assembly, supply deductions and loading services.
- Added client and dedicated test fixtures and a packaging guard for naval Mixin mappings. [Evidence and limits](docs/NAVAL.md).


## 0.9.1 · Aviation Creative tab · 20 December 2026

- Added **Arsenal: Aviation** / **Cephanelik: Havacılık** to the Creative inventory and exposed all 28 aircraft kits in search. Existing hangar, ownership, calendar and production rules are unchanged.

## 0.9.0 · German Aviation & Aircraft · 20 December 2026

- Added 27 original Blockbench aircraft, individual engine loops, flight profiles, crew layouts, cockpit glazing and animated control surfaces. Corrected the existing Storch passenger layout.
- Added calendar and license entries, Create factory recipes, scale-dependent hangars, runway service barrels and localized English and Turkish instructions.
- Connected aircraft to the vehicle register and the existing projectile, ammunition and war protection systems. Eighteen types carry a fictional fixed forward gun. Practice fire uses ammunition.
- Added flight, scale, airfield, ground and HNC integration tests. See [development status](DEVELOPMENT_PROGRESS.md) and [the aviation guide](docs/AVIATION.md).

## 0.8.1-dev - German tank line 1939-1945 (19 December 2026)

- Eight more tanks in the MTS pack, each a full-size Blockbench MCP model with turning turret, elevating and recoiling gun, cupola or roof hatch, animated wheels and tracks: Panzer I Ausf. B, Panzer II Ausf. F, Panzer 38(t), Panzer III Ausf. M, StuG III Ausf. G, Panzer IV Ausf. H, Panther Ausf. G and Tiger II.
- One shared tank table (`hna/armour/tanks.json`) drives turret speed, traverse limit, gun line, reload, seats, armour and track motion for every tank; the Tiger I now uses it too.
- Armour model: front, side, rear and roof plates with slope, ricochet above 70 degrees, penetration falling with range, rear hits x1.25 and 12 % damage on non-penetration. The gunner sees the result.
- Practice fire with HNC: outside war conditions the tank's owner and named drivers can fire harmless practice rounds (ammunition used, no damage to anything); live fire still needs war, window and military authority.
- The StuG III aims with limited traverse; the Panzer I's twin machine guns fire rifle rounds. Eight new assembly kits made in Create factories. English and Turkish text and guide ([docs/ARMOUR.md](docs/ARMOUR.md)).

## 0.9.0-dev - German aviation (19 December 2026)

- New addon `hna_aviation` for Immersive Aircraft 1.4.x with the Fieseler Fi 156 Storch: a two-seat liaison aircraft at 1:1 scale (14.25 m span) built in Blockbench through Blockbench MCP, with animated propeller, wheels, ailerons, elevator and rudder.
- The assembly kit is made in Create factories (brass casing + propeller, from 1937) and assembled in a 19 x 15 hangar with roof, iron corner posts and a central iron block. Claims and HNC assembly rights are checked on every floor block.
- The aircraft joins the HNC vehicle register: only authorized pilots may fly it or open its hold, strangers may ride as passengers and cannot eject the pilot, and `/hna vehicle` commands work while seated. English and Turkish guide in [docs/AVIATION.md](docs/AVIATION.md).

## 0.8.0 - German armour (19 December 2026)

- Added a five-seat Tiger I and a two-seat Sd.Kfz. 251/8 ambulance to the MTS pack. Both have full-size Blockbench models, animated running gear and accessible storage.
- Added server-side turret control, physical ammunition, assisted reloads, a coaxial weapon, a gunner sight, recoil and sound effects. The custom 3D round uses swept collisions, configurable drag and gravity, and direct hits with HNC permission checks.
- Added two assembly kits and recipes for shells and rifle ammunition. Existing license, calendar and factory rules apply. Added English and Turkish text and restored the compact seat icon.
- Protocol 6 requires matching client and server versions. See [crew guide](docs/ARMOUR.md) for controls and restrictions.

## 0.7.0 — German ground vehicles (Immersive Vehicles content pack)

- New separate content pack `hna_german_vehicles-0.7.0.jar` (mod id `hna_de`) for Immersive Vehicles (MTS) 23.0.0: 12 German vehicles at 1:1 scale, 1936–1950: VW Type 82 Kübelwagen, Horch 901, BMW R 75 sidecar outfit, Opel Blitz truck, ambulance and bus, Mercedes-Benz 170 V with taxi and police variants, Opel Olympia OL 38, Mercedes-Benz 770, VW Type 11, Lanz Bulldog tractor and a cargo trailer. 8 wheels, 8 engines, seats and storage crates. MTS is not bundled.
- Every vehicle was built in Blockbench through Blockbench MCP with doors, steering, lights and seats as separate groups; editable sources in `art/blockbench/vehicles/`.
- Each vehicle is made from an assembly kit produced in Create factories (0.6.0 production lines).
- HNC vehicle ownership: placed vehicles belong to the placing player and can be transferred to the player's HNC town (mayor) or nation (leader / high command). Only owners and named drivers may drive, open storage, use doors or change parts; passenger seats stay open unless locked. Checked on the server inside MTS's interaction packet.
- `/hna vehicle info | help | transfer | driver | claim` and an English/Turkish vehicle help screen.
- New `[vehicles]` server config section. Network protocol 5: clients must match the server version.
- Fixes after playtesting:
  - Boarding: every seat can be entered with a normal right-click. Body click boxes no longer cover seats; bus seats are smaller so the rear rows can be reached, and inner bus and truck seats are reached by moving from a neighbouring seat.
  - Doors: each door's click area now lies on the lower part of the door itself and follows it when it swings, so every door opens and closes. Checked in game on all 12 vehicles (107 seats, doors and crates).
  - Body gaps closed on the Olympia, 170 V (all variants), 770, Horch 901, Opel Blitz (all variants), VW Type 11 and Kübelwagen: rear quarters behind the doors, wheel arches, sloped rear sides, quarter windows, cab back and bus side panels. Kübelwagen pedals, rifle racks, fuel cap and wiper now touch the body. All models were rebuilt in Blockbench.

## 0.6.0-dev — Industrial production

- Added 67 conditional Create deployer recipes and 14 basin mixing recipes using existing items.
- Reused HNC factory registration, OPaC parcel checks, machine ownership, nation technology and production statistics.
- Added a bilingual production report accessible through the HNC factory header and /hna production.
- Arsenal network protocol 4 requires matching client and server versions.
- Development checkpoint requested while 0.5.0 remained in testing.

## 0.5.0-dev — Historical technology and equipment licensing

- Added the bilingual technology browser, linked from the profile screen.
- Added server-side calendar, profile, diplomacy and production-right checks. Existing items stay in place.
- Added bilateral offers, HNC national treasury settlement, term and revocation controls and saved transaction IDs.
- Network protocol 3 requires matching Arsenal client and server versions.
- Development build only. See DEVELOPMENT_PROGRESS.md for test coverage and remaining checks.

## 0.4.0 — Recruits Integration & Military Loadouts
Built against **Villager Recruits 1.15.2** (the version HNC 14.2.1 targets) and HNC 14.2.1. No new items: 0.4.0 adds
behaviour to existing Recruits soldiers and **15 German military loadouts** (106 content definitions, 91 items).

- **Soldiers use HNA firearms.** Recruits has no extension point for third-party guns (its own musket support is
  hard-coded to one mod), so HNA adds three goals to every existing Recruits soldier when it enters the world. No
  entity is replaced and no AI goal of Recruits is removed:
  - *firearm goal* — when the soldier's native ranged toggle is on and it is not passive, eating or mounting, it aims
    at the target Recruits' own targeting chose and fires through the same server path as players. It reloads from
    its own backpack (cartridges are used up), switches an HNA firearm into its hand from the backpack when needed,
    fires automatic weapons in bursts and never fires a launcher point-blank. It re-checks `canAttack` before every
    shot, which is where HNC's diplomacy decides, and its shots pass through anyone the soldier may not attack
    (comrades, allies, the owner, protected players).
  - *stand goal* — a soldier that can already shoot its target stops running at it. It yields to every native
    movement command (follow, move-to, mount, hold position) and to Recruits' melee goal inside 5 blocks.
  - *field-care goal* — soldiers use HNA equipment from their backpack with the same item values as players:
    medical pouch when badly hurt, a canteen sip when hungry (a small top-up of Recruits' hunger, not food), the
    cleaning kit on a worn weapon. A soldier with a medical pouch treats badly wounded comrades of the same owner.
  - Workers (Villager Workers' units) are never given these goals.
- **Military loadouts** (`category: military_loadout`, `behavior: loadout`): pure data, validated against the catalog.
  Every item must exist, belong to the loadout's country and fit its slot; a loadout may not be dated before any of
  its items or list a period an item does not have. 15 German loadouts, 1936–1945 only (Germany had no armed forces
  1945–1950): rifleman 1936, MG 34 gunner, officer 1937, medic, armoured crew, air-force ground personnel, sailor
  (shore duty), squad leader 1940, mountain rifleman, tropical rifleman 1941, MG 42 gunner, winter rifleman 1942,
  rifleman with Gewehr 43, anti-tank infantryman 1943 (launcher first, rifle from the pack), assault rifleman 1944.
- **`/hna loadout apply <id> [group]`** equips the Recruits soldier you look at, or every soldier of its Recruits
  group nearby.
  - *Who:* the soldier's owner, or a citizen of the soldier's own HNC nation whom HNC's MilitaryAuthority allows to
    command that nation's military (leader, Prime Minister, Defence Minister, appointed commanders). Soldiers of
    another nation can never be equipped. Without HNC, only the owner. Operators (level 3) may always.
  - *Profile:* with HNC the loadout must belong to the nation's selected equipment profile.
  - *Never free:* every piece comes out of the applier's own inventory, with its own durability; pieces the soldier
    already wears are not taken twice and supplies are only topped up. Creative players are exempt (configurable).
    Replaced equipment goes into the soldier's own backpack — nothing changes owner.
  - Nothing is spawned or converted; entity and HNC citizen UUIDs, ownership, groups and Recruits factions (still
    disabled by HNC) are untouched. Every application is logged.
- **Config** (`[recruits]`): `recruitFirearms`, `recruitSpreadMultiplier` (1.5), `recruitReloadMultiplier` (1.25),
  `recruitFieldCare`, `loadoutCreativeFree`, `loadoutEnforceDates` (refuse loadouts not yet introduced by HNC's
  calendar; off by default), `loadoutGroupRadius`.
- **Validator:** loadout rules and five self-test fixtures (wrong slot, too-early date, unknown item, bad count).
- **Tested:** in a dev client with Recruits, a survival player paid for a loadout (inventory emptied), a missing-item
  refusal listed exactly what was missing, a group loadout reached 2 of 2 soldiers, an unowned soldier was refused,
  soldiers with Kar98k, StG 44 and MG 42 fought husks (ammunition taken from their backpacks, weapons wore down,
  uniforms visible throughout), and a medic healed a wounded comrade. Dedicated server with HNC 14.2.1, OPaC and
  Recruits 1.15.2: clean start, 106 definitions, 0 errors.

## 0.3.0 — German Historical Weapons & Equipment
**24 new items: 10 weapons, 3 fictional ammunition types, 11 pieces of equipment** (91 items in total). The
inventory catalog with dates and museum records was written first: `docs/CATALOG_GERMANY_WEAPONS.md`. Every item has
an editable Blockbench project, an exported Bedrock model, an original texture, English and Turkish text, a stable
ledger ID, a documented introduction year and period, and cited museum references.

- **Weapons (10):** Karabiner 98k (1935), Gewehr 43 (1943), Pistole 08 (1908), Walther P 38 (1940), MP 40 (1940),
  MG 34 (1936), MG 42 (1942), StG 44 (1944), Panzerfaust 30 (1943, single use), Stielhandgranate 24 (1924).
  Nothing introduced after 1936 is listed for the prewar period.
- **Ammunition (3):** rifle, pistol and short-rifle cartridges. One item is one shot for any weapon of its group.
- **Equipment (11):** Dienstglas 6×30 binoculars (zoom), Feldfernsprecher 33 (sends your position to members of your
  HNC nation in range), Tornister 34 (27 slots), bread bag, cartridge pouches and pistol holster (9 slots each),
  canteen (8 sips, refill at water), entrenching spade (shovel), medical pouch (heals), miner's double pick
  (pickaxe), weapon cleaning kit (repairs the weapon in your other hand).
- **Models:** the nine firearm models start from the WW2 Arsenal Java models (copied to
  `art/blockbench/ww2_sources/`; `C:\WW2 Fabric` untouched). They were converted to Bedrock in Blockbench, rigged into
  animation bones (bolt, magazine, toggle, slide, feed cover, trigger), given new box-UV textures and painted with
  Blockbench MCP (`tools/bb_weapon.py`). The grenade, ammunition and all equipment were built new through
  Blockbench MCP (`tools/bb_build.py`, specs in `art/blockbench/specs/`).
- **Animations** (Blockbench, exported as Bedrock `.animation.json`): `fire` (recoil and trigger) and `reload`
  (bolt cycling, magazine change, toggle/slide, feed cover) for every firearm. Played by a shared item renderer in
  first person, third person, on mobs and Recruits soldiers; they never touch player or NPC movement.
- **Shared gameplay framework** (no per-item classes): `firearm` and `equipment` behaviours read abstract values
  (damage, range, interval, magazine, reload time, spread, recoil, durability) from the content files.
  Right click fires, holding fires automatic weapons, R reloads, crouching aims. All shots are resolved on the
  server from the shooter's position. Damage uses the new `historical_nations_arsenal:firearm` damage type with the
  shooter as attacker, so HNC parcels and arenas, OPaC claims, PvP settings, teams and Recruits ownership apply.
  Explosions never break blocks.
- **Server config** (`weapons` section): enable firearms or explosives, damage, range and explosive power
  multipliers, creative infinite ammo, telephone range.
- **Validation:** firearm and equipment gameplay values are range-checked, sounds must be known, and every weapon's
  ammunition must be an ammunition definition. Bad values fail the build.
- **Sounds:** 17 original sound events, synthesised by `tools/make_sounds.py` (no recordings or third-party samples),
  with English and Turkish subtitles.
- Network protocol bumped to 2 (reload packet). Clients must update with the server.

Tested: `gradlew build`; in game, all 24 items on armor stands, in item frames, held by a husk and a Recruits
soldier, and in first person; reload animations looped in game; a firing test where husks and Recruits soldiers
fired six weapons through the server path (ammunition, durability, damage and hits all logged correctly, no block
damage from the Panzerfaust); dedicated server with HNC 14.2.1 and OPaC (91 items, 0 errors). Not tested: a real
player firing, reloading, throwing grenades, opening storage or using the telephone with an HNC nation.

## 0.2.0 — German Military, Civilian & Industrial Uniforms
**67 clothing items in 27 coordinated sets** (see `docs/GERMANY_CLOTHING_SETS.md`). Every item has an editable
Blockbench project (`art/blockbench/clothing/*.bbmodel`) built through Blockbench MCP, an exported Bedrock model,
an original texture, an inventory icon, English and Turkish text, a stable ledger ID, a documented
introduction year and period, and cited museum references.

- **Military (25 garments, 5 helmets, 12 caps):** M1936, M1943 and M1944 field tunics; M1935, M1940 and M1942 steel
  helmets; side cap, M1943 field cap, mountain cap; officer's field tunic, breeches, riding boots and peaked cap;
  general's greatcoat; Panzer wrap jacket and trousers; Luftwaffe service tunic, trousers, flight jacket, flight
  helmet and flying boots; sailor's jumper, bell-bottoms and cap; naval officer's jacket and cap; winter suit jacket,
  trousers and hood; Afrikakorps tunic, trousers and cap; medical orderly's tunic; marching, ankle and mountain boots.
- **Civilian and government (16):** suit jacket and trousers, leather shoes, overcoat, felt hat, flat cap, straw hat,
  formal frock coat; police tunic and shako; Reichspost tunic and cap; Reichsbahn tunic and cap; Red Cross nurse's
  dress and cap.
- **Industrial (14):** corduroy work jacket and trousers, bib overalls, workshop coat, miner's jacket, trousers and
  leather helmet, farm smock, rubber safety boots, work shoes, early plastic protective helmet, carpenter's bell
  trousers and hat, track worker's cap.
- Postwar items (work suit, miner's clothing, rubber boots, protective helmet, track worker's cap) are dated
  1945–1950 and listed only for the occupation / two-states periods; no wartime military item is marked postwar.
- Clothing behaviour: definition-driven `ArmorItem` (slot, protection, durability, equip sound, repair item from
  the content file; no per-item classes). Civilian clothing gives 0–1 protection; helmets up to vanilla iron.
- Client loader for Blockbench (Bedrock geometry) armor models on the vanilla humanoid parts, so clothing follows
  player, mob, Recruits and Workers animations; raised head variant for villager-headed NPCs (Recruits'
  villager-look soldiers, Workers NPCs), detected from the wearer's model.
- Verified in game: armor stands (standing, walking, crouching poses), zombies, a zombie riding a horse,
  Recruits recruit and bowman (static and wandering), Workers miner, farmer, lumberjack and fisherman.
- Five items still carry PENDING references (validator warnings): naval officer's cap and jacket, sailor's
  bell-bottoms, Luftwaffe trousers and flying boots, bib overalls (undated record).
- Tooling: `tools/bbmcp.mjs`, `bb_build.py` + `garments.py` (spec-driven Blockbench MCP pipeline), `bb_export.sh`,
  `bb_refinish.sh`, `thicken_details.js`, `add_items.py`, `icon_templates.py`, `pixelart.py`,
  `render_test_setup.py`; dev-only in-engine screenshots with `-Dhna.autoshot` (render-test runs only).
- Dev runtime flags `-PhnaRecruits` and `-PhnaWorkers` load Recruits 1.14.2.1 / Workers 1.7.9.1 for render tests;
  neither is bundled.

## 0.1.0 — Core Architecture & Historical Equipment Registry
- Standalone Forge 1.20.1 (47.4.28, Java 17) mod `historical_nations_arsenal`, separate from Historical Nations Core.
- Data-driven content catalog (`hna/content/**.json`) with validated metadata: stable ID, country profile,
  category, shared behaviour, historical name, documented introduction/retirement dates, country periods,
  model/texture/animation/.bbmodel references, abstract gameplay values, integrations, cited references.
- Stable-ID ledger (`hna/id_ledger.json`): shipped IDs can only be retired, never removed.
- Shared item behaviours (one factory per behaviour, no per-item classes) and Forge registration.
- Country equipment profiles; first profile `germany` with four documented periods
  (prewar 1936–39, wartime 1939–45, Allied occupation 1945–49, two German states 1949–50).
- Nation profile selection (`/hna profile` screen, `/hna profile select`), authority re-checked against HNC
  (nation leader, or HNC high command if enabled); operator override; audit log. Grants no items and
  changes nothing about the nation.
- HNC bridge (optional dependency, fails closed): nations, citizenship, MilitaryAuthority, historical calendar.
- Availability metadata queries against the HNC calendar (`/hna date`, `/hna catalog`); no second calendar.
- Server config, gameplay overrides that can rebalance but never add IDs.
- Creative tabs per content group (registered once a group has items).
- English and Turkish localization; offline validator (`gradlew validateContent`, part of `check`) with
  localization parity, asset/.bbmodel presence and parser self-tests.
- Compatibility boundaries and designs for Immersive Aircraft, Immersive Vehicles (MTS), Recruits, Workers.
- Verified: build, validator, dedicated server startup with and without HNC 14.2.1.
