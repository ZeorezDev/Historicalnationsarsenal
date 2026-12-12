# Changelog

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
