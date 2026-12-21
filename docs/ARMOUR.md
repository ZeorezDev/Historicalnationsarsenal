# German armour · Forge 1.20.1 · Java 17

Install the matching Arsenal mod and German vehicle content pack beside Immersive Vehicles 23.0.0. Use protocol 6 on every client and server. Remove older copies of the same mod IDs from the installation. The pack includes no MTS code.

## Crew guide

The Tiger has five stations. The driver is in front on the vehicle's left. The gunner sits immediately behind the driver, the loader is opposite the gunner and the commander sits behind the gunner. The front right seat is for the radio operator. The commander opens the roof hatch by occupying the seat. The Sd.Kfz. 251/8 carries two cab occupants. The four stretchers in its open rear compartment are decorative. Click the two rear doors to open them. The medical locker uses MTS storage.

1. Manufacture the kit in an authorized HNC military or general factory with a powered Create deployer. The left column is the substrate. The deployer holds the fitting.
2. Use the assembly kit on the MTS vehicle bench. Place the vehicle, fuel it and grant crew access with `/hna vehicle driver add <player>`. See `/hna vehicle help` for the driving controls.
3. From the rear, load the Tiger's integral rack with tank shells and rifle ammunition. The gunner uses first person for the sight and looks to turn the turret. The cannon follows at a limited speed. Press **V** for the main gun and hold **B** for the coaxial weapon. Both keys can be rebound in Controls.
4. Each shot uses one matching item, including in creative mode. Reload is automatic. An authorized loader reduces the default delay from 80 to 60 ticks. Leaving the gunner seat does not reset the running timer on a loaded tank.

| Substrate | Fitting | Product |
|---|---|---|
| Railway casing | Sturdy sheet | Tiger I assembly kit |
| Railway casing | Fluid tank | Sd.Kfz. 251/8 assembly kit |
| Iron ingot | Brass sheet | Tank shell |
| Copper ingot | Brass sheet | Rifle ammunition |

## German tank line 1939-1945

Every tank uses the same turret, ammunition, reload, recoil and HNC rules as the Tiger I. Values come from `src/main/resources/hna/armour/tanks.json` and are fictional gameplay numbers, not ballistic data. Armour is in fictional points; penetration falls to 70 % at long range.

| Tank | Seats | Kit (base + fitting) | Health | Main gun pen / damage | Front / side / rear armour | Traverse | Notes |
|---|---:|---|---:|---|---|---|---|
| Panzer I Ausf. B | 2 | Andesite casing + andesite alloy | 45 | twin MG, rifle rounds, 20 / 3 | 13 / 13 / 13 | fast | No shells; no secondary key |
| Panzer II Ausf. F | 4 | Andesite casing + shaft | 60 | 2 cm, 25 / 5 | 35 / 20 / 15 | fast | Very short reload, coaxial MG |
| Panzer 38(t) | 5 | Andesite casing + gearbox | 70 | 3.7 cm, 40 / 10 | 50 / 30 / 22 | fast | Riveted hull |
| Panzer III Ausf. M | 5 | Railway casing + gearbox | 90 | 5 cm, 65 / 15 | 70 / 30 / 50 | medium | Side skirts |
| StuG III Ausf. G | 4 | Railway casing + mechanical press | 95 | 7.5 cm, 100 / 22 | 80 / 30 / 30 | 10 degrees each side | Fixed casemate: turn the hull to aim |
| Panzer IV Ausf. H | 5 | Railway casing + large cogwheel | 100 | 7.5 cm, 100 / 22 | 80 / 38 / 20 | medium | Side skirts |
| Panther Ausf. G | 5 | Railway casing + mechanical arm | 120 | 7.5 cm L/70, 150 / 24 | 80 sloped 55 / 45 sloped 30 / 40 | slow | Sloped glacis ricochets shallow hits |
| Tiger I | 5 | Railway casing + sturdy sheet | 120 | 8.8 cm, 120 / 24 | 100 / 80 / 80 | slow | |
| Tiger II | 5 | Railway casing + steam engine | 140 | 8.8 cm L/71, 190 / 28 | 150 sloped 50 / 80 sloped 25 / 80 | slowest | Heaviest armour |

**Hits.** The round picks the plate it strikes (front, side, rear or roof) from its direction in the target's frame. Effective armour is the plate value divided by the cosine of the impact angle (plate slope included). Beyond 70 degrees from the plate normal the round ricochets. A penetration deals the gun's damage, x1.25 on the rear. A non-penetrating hit still deals 12 %. The gunner sees the result: Penetration, No penetration or Ricochet, with the plate.

## Alman tank serisi 1939-1945

Bütün tanklar Tiger I ile aynı taret, mühimmat, dolum, geri tepme ve HNC kurallarını kullanır. Değerler `tanks.json` dosyasındaki hayali oyun değerleridir. Panzer I top mermisi değil tüfek mermisi atar. StuG III'ün topu her iki yana yalnızca 10 derece döner; nişan için gövdeyi çevirin. Mermi, yönüne göre ön, yan, arka veya tavan plakasına çarpar. Etkin zırh, plaka değerinin çarpma açısının kosinüsüne bölümüdür. Normale göre 70 dereceden dik açılı çarpmalarda mermi seker. Delen atış topun hasarını verir, arkadan 1,25 kat. Delmeyen atış yine yüzde 12 hasar verir. Nişancı sonucu görür: Delindi, Delinemedi veya Sekti.

The Tiger and its ammunition enter production in August 1942. The ambulance enters in 1943. The existing HNC profile, calendar, license and factory rules govern production. Possession alone grants no factory rights.

## Mürettebat kılavuzu

Tiger'ın sol ön koltuğu sürücüye, sağ ön koltuğu telsizciye aittir. Nişancı sürücünün arkasına, doldurucu nişancının karşısına oturur. Nişancının arkasında oturan komutanın kapağı otomatik açılır. Sd.Kfz. 251/8'in önünde iki koltuk, arkasında dört dekoratif sedye ve bir malzeme dolabı vardır. Arka kapıları açmak için üzerlerine sağ tıklayın.

Yetkili askerî veya genel fabrikada Create mekanik koluyla demiryolu kasasına sağlam levha takarak Tiger, sıvı tankı takarak ambulans montaj kiti üretin. Pirinç levhayı demir külçesine uygulayarak top mermisi, bakır külçesine uygulayarak tüfek mühimmatı üretin. MTS tezgâhında aracı monte edin ve yakıt doldurun. Mürettebatı `/hna vehicle driver add <oyuncu>` ile yetkilendirin.

Tiger'ın arka bölmesine mühimmat koyun. Nişancı koltuğunda birinci şahıs görünümünü kullanın. Bakış yönünüzle tareti çevirin. Top için **V** tuşuna basın, eş eksenli silah için **B** tuşunu basılı tutun. Her atışta bir mühimmat harcanır. Yetkili doldurucu otomatik yüklemeyi hızlandırır. HNC olmadan yalnızca hasarsız talim yapılabilir. HNC kuruluysa savaş dışında tank sahibi ve yetkili sürücüler talim atışı yapabilir: mühimmat harcanır, efektler görünür ama hiçbir araca, canlıya veya bloğa hasar verilmez. Gerçek atış için askerî yetki, aktif savaş, açık savaş saati ve sahipsiz arazi gerekir.

## Authority and performance

The trigger message contains only a secondary-fire bit. The server identifies the linked seat and owner, reads the rider's MTS orientation, rate-limits traverse and elevation, checks the path from the trunnion to the barrel tip and debits a real MTS inventory. A cancelled entity spawn rolls the debit back. The separate vehicle model uses the same ordered pivots. Visual variables do not authorize shots.

Without HNC, registered operators can practice with finite ammunition and visual impacts only. With HNC, the tank's owner and named drivers may also fire practice rounds whenever the war conditions below are not met: the action bar shows "Practice fire: no damage outside war", ammunition is still used, and the round never damages a vehicle, a living entity or a block. Live fire needs the vehicle and gunner to share a nation, military command permission, a live war and an open war window. Claims and protected flag zones are excluded. Damage rechecks permissions and enemy status. Collisions stop on neutral targets. Effects do not break blocks, start fires, create explosion damage or harm nearby civilians. Main-gun damage depends on the plate hit, see the tank table above. The coaxial gun cannot penetrate any tank except the Panzer I.

The server configuration section `[armour]` holds the initial blocks per tick, drag, gravity and reload ticks. Projectiles expire after 96 ticks for the cannon or 36 for the secondary. They stop at unloaded chunks or the world border. Turret snapshots are restricted to a 160-block radius. Clients derive recoil, loading, wheel motion and moving tread sections locally. Suspension movement is visual. MTS handles driving and traction.

## Rebuilding

Use Java 17 and the project's Gradle 8.8 cache. Build with `gradle --offline build`. Verify the two JARs with `python -I tools/check_armor.py <version>`. Do not ship the test build. The range fixture is compiled only under `-PhnaArmorTest` and changes the disposable test world.

The editable projects are under `art/blockbench/vehicles`. The Blockbench MCP scripts `tools/armor_blockbench.js` and `tools/halftrack_blockbench.js` run on empty free projects with the corresponding names. Export the OBJ and atlas through Blockbench MCP to `build/vehicles/<name>.raw.obj` and `build/vehicles/<name>.png`. Run `vehicles/armor.py` and `vehicles/halftrack.py` after any full regeneration of the older vehicle pack. Use `tools/tank_sound.py` after regenerating the original sound list. Ordinary builds consume the checked-in exports directly.

