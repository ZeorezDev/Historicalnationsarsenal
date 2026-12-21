# Content catalog

## 0.11.0 · Services

The existing de_trawler kit now supports two working deck positions, a captain and two passengers. No duplicate vehicles, citizens or foods were registered. The 27-slot hold accepts the original cod, salmon, tropical fish and pufferfish. The additive municipal food tag includes raw cod, salmon, tropical fish and cooked cod and salmon. Pufferfish is excluded. See [dispatch](docs/CREW.md).

## 0.10.0 · Naval production

189 definitions, 174 registered goods, 159 industrial pairs. The table lists the 32 new Deployer pairs and additional shipyard supplies. All dimensions are gameplay blocks. The ID column omits the item suffix `_kit`. Sector is TRANSPORT for civilian vessels and MILITARY otherwise. GENERAL can handle either.

| Hull | Name | Year | Base | Create fitting | Iron blocks | Oak logs | Slip width × length |
|---|---|---:|---|---|---:|---:|---|
| de_harbour_tug | Steam harbour tug | 1936 | copper_block | precision_mechanism | 5 | 5 | 9 × 16 |
| de_trawler | Fishing trawler | 1936 | gold_block | brass_sheet | 7 | 6 | 9 × 19 |
| de_coaster | Postwar coaster | 1949 | iron_block | gearbox | 11 | 8 | 9 × 27 |
| de_ferry | Passenger ferry | 1936 | copper_block | propeller | 13 | 9 | 9 × 29 |
| de_transport | Transport lighter | 1941 | gold_block | gearbox | 19 | 11 | 11 × 35 |
| de_cargo_steamer | Cargo steamer | 1936 | iron_block | mechanical_arm | 30 | 16 | 11 × 51 |
| de_hansa_a | Hansa A freighter | 1943 | copper_block | fluid_tank | 33 | 17 | 11 × 53 |
| de_tanker | Oil tanker | 1936 | gold_block | precision_mechanism | 40 | 19 | 13 × 59 |
| de_europa | SS Europa | 1936 | iron_block | sturdy_sheet | 74 | 28 | 15 × 85 |
| de_bremen | SS Bremen | 1936 | iron_block | precision_mechanism | 76 | 28 | 15 × 86 |
| de_s100 | S-100 Schnellboot | 1943 | gold_block | propeller | 5 | 6 | 9 × 19 |
| de_vorpostenboot | Coastal patrol trawler | 1939 | lapis_block | mechanical_arm | 8 | 7 | 9 × 23 |
| de_m1935 | Type 1935 minesweeper | 1938 | copper_block | gearbox | 9 | 9 | 9 × 29 |
| de_t22_1939 | T22 fleet torpedo boat | 1942 | gold_block | fluid_tank | 10 | 10 | 9 × 32 |
| de_z1_1934 | Z1 Leberecht Maass | 1937 | lapis_block | brass_sheet | 14 | 13 | 9 × 41 |
| de_z17_1936 | Z17 Diether von Roeder | 1938 | lapis_block | gearbox | 15 | 13 | 9 × 42 |
| de_z23_1936a | Z23 Type 1936A | 1940 | lapis_block | sturdy_sheet | 16 | 14 | 9 × 43 |
| de_leipzig | Leipzig | 1936 | copper_block | mechanical_arm | 24 | 16 | 11 × 51 |
| de_nuernberg | Nürnberg | 1936 | copper_block | brass_sheet | 25 | 17 | 11 × 53 |
| de_admiral_graf_spee | Admiral Graf Spee | 1936 | iron_block | propeller | 30 | 18 | 15 × 55 |
| de_deutschland | Deutschland | 1936 | iron_block | brass_sheet | 30 | 18 | 15 × 55 |
| de_admiral_hipper | Admiral Hipper | 1939 | iron_block | steam_engine | 33 | 20 | 13 × 61 |
| de_prinz_eugen | Prinz Eugen | 1940 | copper_block | sturdy_sheet | 34 | 20 | 13 × 62 |
| de_gneisenau | Gneisenau | 1938 | copper_block | steam_engine | 66 | 25 | 17 × 78 |
| de_scharnhorst | Scharnhorst | 1939 | gold_block | steam_engine | 68 | 26 | 17 × 79 |
| de_bismarck | Bismarck | 1940 | iron_block | fluid_tank | 84 | 28 | 19 × 87 |
| de_tirpitz | Tirpitz | 1941 | gold_block | mechanical_arm | 84 | 28 | 19 × 87 |
| de_uboot_xxiii | Type XXIII U-boat | 1944 | lapis_block | precision_mechanism | 5 | 6 | 9 × 21 |
| de_uboot_iib | Type IIB U-boat | 1936 | gold_block | sturdy_sheet | 5 | 7 | 9 × 22 |
| de_uboot_viic | Type VIIC U-boat | 1940 | lapis_block | steam_engine | 9 | 10 | 9 × 31 |
| de_uboot_ixc | Type IXC U-boat | 1940 | lapis_block | propeller | 12 | 11 | 9 × 36 |
| de_uboot_xxi | Type XXI U-boat | 1944 | lapis_block | fluid_tank | 12 | 12 | 9 × 37 |


## 0.9.0 · German aviation

The full catalog now has 157 definitions, 142 registered items and 127 factory recipes. This table lists all 28 aircraft. Each row consumes both listed Create items. General factories can also run these recipes. Hangar measurements give the full floor width, floor depth and roof elevation above the floor. See [the flight guide](docs/AVIATION.md).

The calendar uses year precision. Production can open on 1 January of the selected year. Earlier types are available at the start of the scenario. Sources vary between introduction, early deliveries and operational service. The table gives gameplay gates, with references for further review. Rows 2 through 19 have the fictional forward gun.

| Kit | Aircraft | Year | Seats | Sector | Create inputs | Hangar | References |
|---|---|---:|---:|---|---|---|---|
| `de_fi156` | Fieseler Fi 156 Storch | 1937 | 2 | Transport | brass_casing + propeller | 19 × 15 × 6 | [1](https://www.aeronautica.difesa.it/en/2023/10/10/fieseler_fi_156_/) · [2](https://www.nationalmuseum.af.mil/Visit/Museum-Exhibits/Fact-Sheets/Display/Article/196289/fieseler-fi-156c-2-storch/) |
| `de_bf109_e` | Messerschmitt Bf 109 E | 1939 | 1 | Military | industrial_iron_block + propeller | 19 × 15 × 6 | [1](https://www.luftfahrtmuseum-hannover.de/index.php/en/museum/modell-of-the-month/model-of-the-month-april-2018-messerschmitt-bf-109) · [2](https://www.flugmuseum-messerschmitt.com/AIRCRAFT-AND-CREW/Bf-Me-109-G2%20FACTS/index.php) |
| `de_bf109_f` | Messerschmitt Bf 109 F | 1940 | 1 | Military | industrial_iron_block + precision_mechanism | 19 × 15 × 6 | [1](https://www.warbirdsresourcegroup.org/LRG/bf109_variants_F.html) · [2](https://www.nationalmuseum.af.mil/Visit/Museum-Exhibits/Fact-Sheets/Display/Article/196264/messerschmitt-bf-109g-10/) |
| `de_bf109_g` | Messerschmitt Bf 109 G | 1942 | 1 | Military | industrial_iron_block + mechanical_arm | 19 × 15 × 6 | [1](https://en.wikipedia.org/wiki/Messerschmitt_Bf_109_variants) · [2](https://muzeumlotnictwa.pl/en/eksponaty/messerschmitt-bf-109g-6-2/) |
| `de_bf109_k` | Messerschmitt Bf 109 K | 1944 | 1 | Military | industrial_iron_block + steam_engine | 19 × 15 × 6 | [1](https://www.warbirdsresourcegroup.org/LRG/bf109_variants_K.html) · [2](https://www.historyofwar.org/articles/weapons_bf_109K.html) |
| `de_fw190_a` | Focke-Wulf Fw 190 A | 1941 | 1 | Military | industrial_iron_block + mechanical_press | 19 × 15 × 6 | [1](https://www.historyofwar.org/articles/weapons_focke-wulf_Fw_190A.html) · [2](https://collections.si.edu/search/detail/edanmdm%3Anasm_A19600318000?fq=-place%3A%22United+States+of+America%22&hlterm=set_name%3A%26quot%3BWorld%2BWar%2BII%2BGerman%2BAviation%26quot%3B&q=set_name%3A%22World+War+II+German+Aviation%22&record=12) |
| `de_fw190_d` | Focke-Wulf Fw 190 D | 1944 | 1 | Military | industrial_iron_block + fluid_tank | 19 × 17 × 6 | [1](https://www.historyofwar.org/articles/weapons_focke-wulf_Fw_190D.html) · [2](https://www.si.edu/object/focke-wulf-fw-190-d-9%3Anasm_A19600319000) |
| `de_ta152` | Focke-Wulf Ta 152 H | 1945 | 1 | Military | industrial_iron_block + electron_tube | 21 × 17 × 6 | [1](https://www.historyofwar.org/articles/weapons_focke-wulf_Ta_152.html) · [2](https://www.si.edu/object/nasm_A19600317000) |
| `de_bf110` | Messerschmitt Bf 110 C | 1939 | 2 | Military | industrial_iron_block + gearbox | 23 × 19 × 6 | [1](https://www.historyofwar.org/articles/weapons_bf_110_peter.html) |
| `de_me262` | Messerschmitt Me 262 | 1944 | 1 | Military | industrial_iron_block + sturdy_sheet | 19 × 17 × 6 | [1](https://www.history.navy.mil/content/history/museums/nnam/explore/collections/aircraft/m/me-262.html) · [2](https://airandspace.si.edu/collection-objects/messerschmitt-me-262-a-1a-schwalbe-swallow/nasm_A19600328000) |
| `de_he162` | Heinkel He 162 | 1945 | 1 | Military | brass_block + propeller | 19 × 15 × 6 | [1](https://www.si.edu/object/heinkel-he-162-sparrow%3Anasm_A19600321000) · [2](https://www.historyofwar.org/articles/weapons_heinkel_he_162.html) |
| `de_ju87` | Junkers Ju 87 B Stuka | 1938 | 2 | Military | brass_block + precision_mechanism | 19 × 17 × 7 | [1](https://www.cyberaerobreton.fr/societe/document/junkers.pdf#page=19) · [2](https://www.archives.norfolk.gov.uk/media/14791/Impact-Of-2nd-Air-Division-Ks2/pdf/8mimpact-of-2nd-air-division-ks2.pdf?m=1701429466017#page=165) |
| `de_ju88` | Junkers Ju 88 A-1 | 1939 | 4 | Military | brass_block + mechanical_arm | 25 × 21 × 7 | [1](https://www.historyofwar.org/articles/weapons_ju88A.html) · [2](https://www.historyofwar.org/articles/weapons_ju88_peter.html) |
| `de_he111` | Heinkel He 111 P | 1939 | 4 | Military | brass_block + steam_engine | 29 × 23 × 6 | [1](https://en.wikipedia.org/wiki/Heinkel_He_111) · [2](https://www.historyofwar.org/articles/weapons_he111_peter.html) |
| `de_do17` | Dornier Do 17 Z | 1939 | 3 | Military | brass_block + mechanical_press | 23 × 21 × 7 | [1](https://www.warbirdsresourcegroup.org/LRG/luftwaffe_dornier_do17_specifications.html) · [2](https://www.historyofwar.org/articles/weapons_do17_peter.html) |
| `de_do217` | Dornier Do 217 E | 1941 | 4 | Military | brass_block + fluid_tank | 25 × 25 × 8 | [1](https://www.ospreypublishing.com/uk/osprey-blog/2021/dornier-do-217-units-of-world-war-2/) · [2](https://www.historyofwar.org/articles/weapons_do217.html) |
| `de_hs129` | Henschel Hs 129 B | 1942 | 1 | Military | brass_block + electron_tube | 21 × 15 × 6 | [1](https://aams.museum/wp-content/uploads/revues/Prendre-lair-n-11.pdf#page=18) · [2](https://www.historyofwar.org/articles/weapons_henschel_hs_129.html) |
| `de_he177` | Heinkel He 177 Greif | 1943 | 6 | Military | brass_block + gearbox | 37 × 27 × 9 | [1](https://www.historyofwar.org/articles/weapons_he177.html) |
| `de_ar234` | Arado Ar 234 B Blitz | 1944 | 1 | Military | brass_block + sturdy_sheet | 21 × 19 × 7 | [1](https://www.si.edu/object/arado-ar-234-b-2-blitz-lightning%3Anasm_A19600312000) |
| `de_ju52` | Junkers Ju 52/3m | 1932 | 12 | Transport | zinc_block + propeller | 35 × 25 × 7 | [1](https://www.si.edu/object/junkers-ju52%3Anasm_A19880044000) · [2](https://www.nationalmuseum.af.mil/Visit/Museum-Exhibits/Fact-Sheets/Display/Article/195965/junkers-ju-52/) |
| `de_ju90` | Junkers Ju 90 | 1938 | 16 | Transport | zinc_block + precision_mechanism | 41 × 33 × 10 | [1](https://www.gruppofalchi.com/files/2009-Aircraft-of-the-Luftwaffe-1935-1945-An-Illustrated-Guide.pdf#page=349) · [2](https://www.historyofwar.org/articles/weapons_junkers_ju90.html) |
| `de_fw200` | Focke-Wulf Fw 200 Condor | 1938 | 14 | Transport | zinc_block + mechanical_arm | 39 × 29 × 9 | [1](https://www.fzt.haw-hamburg.de/pers/Scholz/dglr/hh/text_2008_03_13_Fw200_Restauration_Teil2.pdf#page=5) · [2](https://www.historyofwar.org/articles/weapons_fw_200.html) |
| `de_me323` | Messerschmitt Me 323 Gigant | 1942 | 20 | Transport | zinc_block + steam_engine | 61 × 35 × 13 | [1](https://www.gruppofalchi.com/files/2009-Aircraft-of-the-Luftwaffe-1935-1945-An-Illustrated-Guide.pdf#page=357) · [2](https://www.wehrmacht-history.com/luftwaffe/transports/messerschmitt-me-323-transport.html) |
| `de_si204` | Siebel Si 204 D | 1943 | 6 | Transport | zinc_block + mechanical_press | 27 × 17 × 7 | [1](https://en.wikipedia.org/wiki/Siebel_Si_204) · [2](https://warbirdsresourcegroup.org/LRG/luftwaffe_siebel_si204_design.html) |
| `de_fw189` | Focke-Wulf Fw 189 Uhu | 1940 | 3 | Military | zinc_block + fluid_tank | 25 × 19 × 6 | [1](https://www.historyofwar.org/articles/weapons_focke-wulf_Fw_189_Uhu.html) · [2](https://www.ibiblio.org/hyperwar/USN/ref/ONI/ONI-Misc/ArmyNavyAircraftRecogMan.pdf#page=148) |
| `de_hs126` | Henschel Hs 126 | 1938 | 2 | Military | zinc_block + electron_tube | 21 × 17 × 6 | [1](https://germanwarmachine.com/weapons-technology/aircraft/henschel-hs-126.html) · [2](https://www.historyofwar.org/articles/weapons_henschel_hs_126.html) |
| `de_ar96` | Arado Ar 96 | 1939 | 2 | Transport | zinc_block + gearbox | 19 × 15 × 6 | [1](https://www.jaermuseet.no/flyhistorisk/en/arado-ar-96b-1-2/) · [2](https://www.historyofwar.org/articles/weapons_arado_ar_96.html) |
| `de_bu131` | Bücker Bü 131 Jungmann | 1934 | 2 | Transport | zinc_block + sturdy_sheet | 19 × 15 × 6 | [1](https://www.gruppofalchi.com/files/2009-Aircraft-of-the-Luftwaffe-1935-1945-An-Illustrated-Guide.pdf#page=382) · [2](https://muzeumlotnictwa.pl/en/exhibits/bucker-bu-131-b-jungmann-2/) |

## 0.7.0

The main mod registers 103 items (91 equipment items plus 12 vehicle assembly kits). The vehicles themselves are MTS items in the separate pack `hna_de`.

| Kit / vehicle ID | Vehicle | Introduced | Periods | Sector | Seats | Size L × W × H (m) |
|---|---|---|---|---|---|---|
| de_vw_type82 | VW Type 82 Kübelwagen (Kfz. 1) | 1940 | wartime, occupation | military | 4 | 3.74 × 1.60 × 1.65 |
| de_horch_901 | Horch 901 (Kfz. 15), 4x4 | 1937 | prewar, wartime | military | 5 | 4.70 × 1.86 × 2.07 |
| de_bmw_r75 | BMW R 75 with sidecar | 1941 | wartime | military | 3 | 2.40 × 1.73 × 1.00 |
| de_opel_blitz | Opel Blitz 3.6-36 S cargo truck | 1937 | 1936–1950 | transport | 8 | 6.05 × 2.26 × 2.56 |
| de_opel_blitz_ambulance | Opel Blitz ambulance | 1937 | 1936–1950 | transport | 5 | 6.05 × 2.24 × 2.68 |
| de_opel_blitz_bus | Opel Blitz 3.6-47 bus | 1939 | wartime, occupation, two states | transport | 25 | 7.45 × 2.04 × 2.83 |
| de_mb_170v | Mercedes-Benz 170 V saloon (+ taxi, police variants) | 1936 | 1936–1950 | transport | 4 | 4.27 × 1.57 × 1.56 |
| de_opel_olympia | Opel Olympia OL 38 | 1937 | 1936–1950 | transport | 4 | 3.95 × 1.50 × 1.50 |
| de_mb_770 | Mercedes-Benz 770 open tourer | 1938 | prewar, wartime | transport | 5 | 6.00 × 2.07 × 1.75 |
| de_vw_type11 | Volkswagen Type 11 saloon | 1945 | occupation, two states | transport | 4 | 4.07 × 1.54 × 1.55 |
| de_lanz_bulldog | Lanz Bulldog D 9506 tractor | 1937 | 1936–1950 | transport | 1 | 3.445 × 1.78 × 2.185 |
| de_cargo_trailer | Tandem-axle cargo trailer (representative) | 1936 | 1936–1950 | transport | 0 | 4.00 × 1.86 × 2.00 |

The 770 is a state limousine of the period, presented neutrally as a government car; no markings or insignia are modelled. Police and taxi variants carry neutral liveries.

## 0.6.0-dev

The registered item count remains 91. The textile factory recognizes 67 clothing items and three bags. The machinery factory recognizes five further goods. General factories support all 75. Fourteen colored wool mixing recipes supply intermediate material. See [factory guide](docs/INDUSTRY.md).

The v0.5.0 development build reuses the German registry under `src/main/resources/hna/content/germany`. All 91 item definitions appear in the technology screen. The 15 loadouts remain group definitions and cannot be sold as individual rights. Industry contains 10 workwear entries. Other available items appear under Infantry & Gear. Ground and Air & Sea have no registered production items in this checkpoint.

See [historical catalog](docs/HISTORICAL_CATALOG.md), [clothing sets](docs/GERMANY_CLOTHING_SETS.md) and [loadouts](docs/RECRUITS_INTEGRATION.md).
