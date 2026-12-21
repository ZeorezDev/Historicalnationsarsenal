# German aviation · Forge 1.20.1 · Java 17

Install three JARs of the same version on every client and server: `historical_nations_arsenal`, `hna_aviation` and, for the ground vehicles, `hna_german_vehicles`. The aviation addon needs **Immersive Aircraft 1.4.1** (tested with 1.4.1). Immersive Aircraft is GPL-3.0 and is never bundled. The main mod keeps working without it; the kit then reports that the addon is missing.

## Operating the fleet

In Creative mode, open the inventory and use the page arrows to find **Arsenal: Aviation**. Select a kit or search by aircraft name, for example `Me 262`. The kit still requires the matching hangar and the historical calendar rules still apply.

See the [aircraft catalog](../CONTENT_CATALOG.md) for the 28 kit IDs, selected introduction years, sources, Create inputs, factory sectors and exact hangar sizes. The HNC calendar, national equipment profile, license and factory checks run at the powered deployer. Both recipe components are consumed. The kit itself is required to assemble the aircraft. The center iron block marks the assembly point. Build the full floor and roof with iron corner columns from floor to roof. Leave both ends and the interior clear. Check every plot along the wings before expanding an existing building. A 61 × 35 floor and a roof 13 blocks above it accommodate the Me 323. Other types use their own dimensions.

**Controls.** W and S push forward and back while parked at idle. Space adds power and Shift reduces it. At speed S raises the nose, including during the takeoff roll of jets and the Gigant. W lowers the nose. A and D bank and turn. F5 switches camera. Gear retracts automatically on climb where fitted. Watch the gear indicator before landing. Sneak and right-click on the ground to open the fuel and cargo inventory.

**Airfield service.** Place a barrel on a blast furnace for fuel, an anvil for repairs or a gold block for cargo loading. Put supplies inside. Start the center line of a level runway two blocks from the barrel in any cardinal direction, at the height of the block under it. The service check requires at least 7 × 36 full, sturdy floor blocks with four clear blocks above. Extend it for takeoff distance and leave room for the full wingspan. Park the aircraft near the barrel, stop the engine and right-click the barrel with a stick. The nearest aircraft within the service area receives one stack in an empty compatible slot or consumes one iron ingot to restore up to 20% health. Unload via the hold. All of the strip and both endpoints require assembly rights.

**Fictional combat.** Load HNA rifle ammunition in the hold. The pilot of an armed type holds V to fire ahead. The HUD shows ammunition and reload status. Damage requires military authority, a matching registered side, active enemies and an open war window in permitted territory. Practice fire consumes rounds. Operators can override `air_damage` and `air_reload` in the existing gameplay configuration. The forward gun is a gameplay abstraction shared by fighters and bombers.

## Fieseler Fi 156 Storch

Two-seat unarmed liaison aircraft at 1:1 scale: 14.25 m span, 9.93 m long, about 3.5 m high on its tail-dragger undercarriage. The model was built in Blockbench through Blockbench MCP (`art/blockbench/vehicles/de_fi156.bbmodel`) with a turning propeller, rolling main wheels and moving ailerons, elevator and rudder. Flight physics, fuel, inventory and upgrades come from Immersive Aircraft.

1. Manufacture the kit in an authorized HNC transport or general factory with a powered Create deployer: brass casing as the substrate, a Create propeller as the fitting. Production opens in 1937 under the existing profile, calendar and license rules.
2. Build a hangar: a solid 19 × 15 floor, a solid roof six blocks above it, five-block iron block posts at the four corners, an iron block in the centre of the floor and nothing else inside. You must be allowed to build on every floor block (OPaC claim and HNC assembly rights). The exit faces south.
3. Use the kit on the central iron block. The aircraft appears facing south and the kit is consumed. It is registered to you.

### Flying

| Key | Action |
|---|---|
| Space / Shift | Throttle up / down (Shift on the ground at rest: leave) |
| W / S | Nose down / nose up |
| A / D | Bank and turn left / right |
| Sneak + right-click on the ground | Open the hold (fuel, two upgrades, 12 storage slots) |

Open the throttle and let the aircraft roll at its tail-down attitude. At speed it lifts off by itself after a short roll; ease back on S to climb. Fuel goes in the boiler slot as in other Immersive Aircraft planes.

### Ownership

The Storch uses the same HNC register as the ground vehicles. Only the owner, named drivers, the town mayor or nation leadership and high command (after `/hna vehicle transfer town|nation`), state military commanders and, when `warSeizure` is enabled, enemies in an active war may fly it or open its hold. Anyone may take the passenger seat behind a pilot unless `openPassengerSeats` is off. A sneak-click by a stranger cannot eject the pilot. If the pilot leaves and an unauthorized passenger moves into the pilot seat, they are lifted out. Sit in the aircraft to use `/hna vehicle info | transfer | driver add/remove`. Operators bypass the checks when `operatorBypass` is on. Authorized hits use Immersive Aircraft damage and health.

## Türkçe

Yaratıcı modda envanteri açın. Üstteki oklarla sayfaları değiştirerek **Cephanelik: Havacılık** sekmesini bulun. Montaj kitini buradan alın veya aramada `Me 262` gibi bir uçak adı yazın. Uçağı kurmak için uygun boyutta hangar gerekir. Tarih kısıtlamaları geçerliliğini korur.

[Uçak kataloğunda](../CONTENT_CATALOG.md) 28 modelin üretim yılı, malzemeleri, fabrika türü ve hangar ölçüleri yer alıyor. Tablodaki son ölçü, çatının zeminden yüksekliğidir. HNC takvimi, ülke profili ve üretim lisansı fabrikada denetlenir. Create yerleştiricisi iki malzemeyi de tüketir. Her uçağın kiti kendi ölçülerindeki hangarın ortasında kullanılır.

**Uçuş.** Motor rölantideyken W ile ileri, S ile geri taksi yapın. Hızlanınca S ile burnu kaldırın. Bu hareket özellikle jetlerin ve Me 323’ün kalkışında gereklidir. F5 ile kamerayı değiştirin. Hareketli iniş takımları otomatik çalışır. İnişte göstergeyi kontrol edin.

**Yer hizmetleri.** Yakıt için yüksek fırının, bakım için örsün, kargo için altın bloğun üstüne varil koyun. Malzemeleri varile yerleştirin. Varilin altındaki blokla aynı seviyede ve iki blok ötede başlayan, en az 7 × 36 blokluk düz bir pist yapın. Pist üstünde dört blok boşluk bırakın. Kalkış için pisti uzatın ve kanat açıklığına göre çevresini boşaltın. Motoru kapatın, uçağı park edin ve elinizde çubukla varile sağ tıklayın. Uygun boş yuvaya bir yığın aktarılır. Bakım bir demir külçesi karşılığında en fazla %20 onarım sağlar. Kargoyu uçaktan elle boşaltın.

**Oyun içi çatışma.** Silahlı uçakların kargo bölümüne HNA tüfek mühimmatı yükleyin. Pilot V tuşuyla öne ateş eder. Göstergede kalan mühimmat ve yeniden doldurma durumu görünür. Hasar için HNC askeri yetkisi, uygun bölge, etkin savaş ve açık savaş saati gerekir. Eğitim atışında da mühimmat tüketilir.


Aynı sürümdeki `historical_nations_arsenal`, `hna_aviation` ve kara araçları için `hna_german_vehicles` dosyalarını tüm istemci ve sunuculara kurun. Havacılık eklentisi **Immersive Aircraft 1.4.1** gerektirir.

**Fieseler Fi 156 Storch** gerçek ölçekte, iki kişilik, silahsız bir irtibat uçağıdır. Montaj kitini yetkili HNC ulaştırma veya genel fabrikasında, Create mekanik koluyla pirinç kasaya Create pervanesi takarak üretin (1937'den itibaren).

Hangar: 19 × 15 sağlam zemin, altı blok yukarıda sağlam çatı, dört köşede beşer blok yüksekliğinde demir blok direk, zeminin ortasında bir demir blok ve içeride başka hiçbir şey olmamalı. Tüm zeminde yapı izniniz olmalıdır. Kiti ortadaki demir bloğa kullanın; uçak güneye bakar ve size kaydedilir.

Kumanda: Boşluk / Shift gaz artır / azalt, W / S burun aşağı / yukarı, A / D sola / sağa yatış ve dönüş. Yerde eğilip sağ tıklayarak yakıt ve yük bölmesini açın. Gazı açın, uçak kısa bir kalkış koşusundan sonra kendiliğinden havalanır; tırmanmak için S tuşuyla hafifçe çekin.

Sahiplik kara araçlarıyla aynıdır: yalnızca sahip, yetkili sürücüler, belediye başkanı veya devlet yönetimi ve savaşta (açıksa) düşman uçağı kullanabilir. Pilotun arkasındaki yolcu koltuğu herkese açıktır. Yabancı biri pilotu uçaktan atamaz. Komutlar için uçakta oturup `/hna vehicle info | transfer | driver` kullanın.
