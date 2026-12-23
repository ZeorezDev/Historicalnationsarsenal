"""Historical data for every vehicle of the hna_gb pack. Dimensions, seats and cargo come from the model itself.

id | English name | Turkish name | designation | introduced-end of production or service | engine | kg | fuel l | km/h | tab | role | sources
 > English description
 > Turkish description
 > note on dates, origin or uncertainty
Tabs: cars, utility, trucks, dominion (Commonwealth), buses, bikes, farm (agricultural and industrial), emergency, trailers.
Flags after the role: awd, mil, open, tall (low cabin), @country (default united_kingdom), import=<origin>.
"""
W = "wiki:"
DATA = """
gb_austin_seven | Austin Seven Ruby saloon | Austin Seven Ruby sedan | Austin 7 Ruby | 1934-1939 | austin_7 | 640 | 23 | 80 | cars | car | wiki:Austin 7
 > The "Baby Austin" that put British families on wheels, here as the late steel-bodied Ruby saloon with a cowled radiator.
 > İngiliz ailelerini otomobille tanıştıran "Bebek Austin"; kaplamalı radyatörlü, çelik gövdeli son dönem Ruby sedan.
 > The Seven dates from 1922; the Ruby body was built from 1934 to 1939.
gb_austin_8 | Austin 8 saloon | Austin 8 sedan | Austin 8 AR | 1939-1948 | austin_8 | 760 | 27 | 95 | cars | car | wiki:Austin 8
 > Small four-door saloon with an alligator bonnet, launched just before the war and resumed in 1945.
 > Savaştan hemen önce tanıtılan ve 1945'te yeniden üretilen, yukarı açılan kaputlu küçük dört kapılı sedan.
 > Introduced in February 1939.
gb_austin_10 | Austin 10 Cambridge saloon | Austin 10 Cambridge sedan | Austin 10 | 1937-1947 | austin_10 | 910 | 32 | 95 | cars | car | wiki:Austin 10
 > Austin's best-selling car of the 1930s, a roomy ten-horsepower family saloon.
 > Austin'in 1930'larda en çok satan otomobili; ferah, on beygirlik aile sedanı.
 > The Ten line ran from 1932; the modelled Cambridge body belongs to the later series.
gb_austin_12 | Austin 12 saloon | Austin 12 sedan | Austin 12 HS1 | 1939-1947 | austin_12 | 1220 | 41 | 105 | cars | car | wiki:Austin 12 (1939)
 > Large four-door saloon. During the war it went almost only to the services and government departments.
 > Büyük dört kapılı sedan. Savaş boyunca neredeyse yalnızca orduya ve devlet dairelerine verildi.
 > Launched in August 1939.
gb_austin_a40 | Austin A40 Devon saloon | Austin A40 Devon sedan | Austin A40 Devon GS2 | 1947-1950 | austin_a40 | 970 | 40 | 112 | cars | car | wiki:Austin A40 Devon
 > Austin's first new post-war saloon, with an overhead-valve engine and a flowing one-piece front, sold all over the world.
 > Austin'in savaş sonrası ilk yeni sedanı; üstten supaplı motoru ve akıcı ön yüzüyle bütün dünyaya satıldı.
 > Previewed in October 1947; production continued to 1952.
gb_morris_8 | Morris Eight Series E saloon | Morris Eight Series E sedan | Morris Eight Series E | 1938-1948 | morris_8 | 760 | 27 | 93 | cars | car | wiki:Morris Eight
 > Popular small saloon with headlamps faired into the wings and a rounded waterfall grille.
 > Farları çamurluklara gömülü, yuvarlak şelale ızgaralı sevilen küçük sedan.
 > The Eight began in 1935; the Series E body was announced in 1938.
gb_morris_10 | Morris Ten Series M saloon | Morris Ten Series M sedan | Morris Ten Series M | 1938-1948 | morris_10 | 890 | 32 | 100 | cars | car | wiki:Morris Ten
 > The first Morris without a separate chassis, powered by a lively overhead-valve engine.
 > Ayrı şasisi olmayan ilk Morris; canlı, üstten supaplı bir motora sahiptir.
 > The Series M body followed earlier Ten models from 1933 on.
gb_morris_minor | Morris Minor MM saloon | Morris Minor MM sedan | Morris Minor Series MM | 1948-1950 | morris_8 | 760 | 23 | 100 | cars | car | wiki:Morris Minor
 > Alec Issigonis's small car, admired for its roadholding, with low headlamps beside the grille.
 > Alec Issigonis'in yol tutuşuyla beğenilen, farları ızgaranın yanında alçakta duran küçük otomobili.
 > Shown at Earls Court in October 1948; the MM series ran to 1953.
gb_ford_y | Ford Model Y saloon | Ford Model Y sedan | Ford Model Y | 1932-1937 | ford_8 | 700 | 27 | 90 | cars | car | wiki:Ford Model Y
 > Dagenham's first small car. In 1935 the plain two-door version was sold for one hundred pounds.
 > Dagenham'ın ilk küçük otomobili. 1935'te sade iki kapılı modeli yüz sterline satıldı.
 > In production from 1932 to 1937, so it is a late pre-war survivor in this period.
gb_ford_prefect | Ford Prefect saloon | Ford Prefect sedan | Ford Prefect E93A | 1938-1949 | ford_10 | 810 | 32 | 97 | cars | car | wiki:Ford Prefect (car)
 > The ten-horsepower Dagenham Ford, upright and simple, with transverse leaf springs.
 > Dik duruşlu, sade, enine yaprak yaylı on beygirlik Dagenham Ford'u.
 > Introduced in 1938 and built again after the war.
gb_ford_anglia | Ford Anglia saloon | Ford Anglia sedan | Ford Anglia E04A | 1939-1948 | ford_8 | 740 | 32 | 92 | cars | car | wiki:Ford Anglia
 > Cheapest of the family Fords, a two-door saloon with a three-speed gearbox.
 > Ford ailesinin en ucuz üyesi; üç vitesli, iki kapılı sedan.
 > The E04A was launched in late 1939.
gb_hillman_minx | Hillman Minx saloon | Hillman Minx sedan | Hillman Minx Phase I | 1939-1947 | minx | 890 | 33 | 100 | cars | car | wiki:Hillman Minx
 > Rootes family saloon that also served in khaki as the base of the Hillman utility.
 > Rootes'un aile sedanı; haki boyayla Hillman hafif hizmet aracının da temeli oldu.
 > The Minx name dates from 1931; this is the 1939 body.
gb_standard_8 | Standard Eight tourer | Standard Eight açık otomobil | Standard 8 hp | 1938-1948 | standard_8 | 710 | 27 | 95 | cars | car,open | wiki:Standard Eight
 > Light car with independent front suspension, unusual on so small a British car.
 > Bu kadar küçük bir İngiliz otomobilinde nadir görülen bağımsız ön süspansiyona sahip hafif otomobil.
 > Sold as the Flying Eight before the war and as the 8 hp from 1945.
gb_standard_vanguard | Standard Vanguard saloon | Standard Vanguard sedan | Standard Vanguard Phase I | 1948-1950 | vanguard | 1220 | 68 | 125 | cars | car | wiki:Standard Vanguard
 > Beetle-backed export saloon with a wet-liner engine closely related to that of the Ferguson tractor.
 > Motoru Ferguson traktörünkiyle yakın akraba olan, yuvarlak arkalı ihracat sedanı.
 > Announced in July 1947, delivered from 1948.
gb_rover_10 | Rover 10 saloon | Rover 10 sedan | Rover 10 P2 | 1938-1947 | rover_10 | 1220 | 41 | 105 | cars | car | wiki:Rover 10
 > Quiet, carefully finished saloon for doctors, bank managers and country solicitors.
 > Doktorların, banka müdürlerinin ve taşra avukatlarının sessiz, özenle işlenmiş sedanı.
 > The Ten was built from 1927 to 1947; the model shows the late P2 body.
gb_rover_p3 | Rover 75 P3 saloon | Rover 75 P3 sedan | Rover Seventy-Five P3 | 1948-1949 | rover_75 | 1450 | 52 | 120 | cars | car | wiki:Rover P3
 > Last of the traditional Rovers. Its new engine family also powered the first Land Rover.
 > Geleneksel Rover'ların sonuncusu. Yeni motor ailesi ilk Land Rover'a da güç verdi.
 > Announced in February 1948 and built until the summer of 1949.
gb_vauxhall_10 | Vauxhall Ten saloon | Vauxhall Ten sedan | Vauxhall 10-4 H-type | 1937-1947 | vauxhall_10 | 860 | 32 | 97 | cars | car | wiki:Vauxhall 10-4
 > The first British car with a unitary steel body, marked by the fluted Vauxhall bonnet.
 > Kendinden taşıyıcılı çelik gövdeye sahip ilk İngiliz otomobili; oluklu Vauxhall kaputuyla tanınır.
 > Launched at the October 1937 London Motor Show.
gb_rolls_phantom_iii | Rolls-Royce Phantom III limousine | Rolls-Royce Phantom III limuzin | Rolls-Royce Phantom III | 1936-1939 | phantom_v12 | 2640 | 150 | 145 | cars | state | wiki:Rolls-Royce Phantom III
 > Twelve-cylinder state limousine with a division, occasional seats and Hooper-style coachwork.
 > Bölmeli, açılır koltuklu ve Hooper tarzı gövdeli on iki silindirli devlet limuzini.
 > Every body was made to order by a coachbuilder, so the model shows one representative limousine.
gb_bentley_mk6 | Bentley Mark VI saloon | Bentley Mark VI sedan | Bentley Mark VI Standard Steel | 1946-1950 | bentley_six | 1850 | 82 | 150 | cars | car | wiki:Bentley Mark VI
 > First post-war luxury car from Crewe and the first with a factory-built steel body.
 > Crewe'nun savaş sonrası ilk lüks otomobili ve fabrikada yapılan ilk çelik gövdelisi.
 > Announced in May 1946; production continued to 1952.
gb_austin_fx3 | Austin FX3 London taxi | Austin FX3 Londra taksisi | Austin FX3 | 1948-1950 | austin_fx3 | 1450 | 45 | 95 | cars | taxi | wiki:Austin FX3
 > The black cab of post-war London: open luggage platform beside the driver, tip-up seats and a tiny turning circle.
 > Savaş sonrası Londra'nın siyah taksisi: sürücü yanında açık bagaj sahanlığı, katlanır koltuklar ve çok küçük dönüş çapı.
 > Built by Carbodies on an Austin chassis from 1948 to 1958.
gb_land_rover_s1 | Land Rover Series I 80-inch | Land Rover Series I 80 inç | Land Rover Series I (1.6) | 1948-1950 | land_rover | 1190 | 45 | 88 | cars | farm,awd,open | wiki:Land Rover series
 > Rover's aluminium-bodied farm runabout with four-wheel drive, at home in a field, a forest or a colony.
 > Rover'ın dört çekerli, alüminyum gövdeli çiftlik aracı; tarlada, ormanda ve sömürgelerde aynı ölçüde rahattır.
 > Launched in April 1948.
gb_land_rover_s1_tilt | Land Rover Series I with canvas tilt | Branda tenteli Land Rover Series I | Land Rover Series I (1.6, full tilt) | 1948-1950 | land_rover | 1220 | 45 | 88 | cars | farm,awd,open | wiki:Land Rover series
 > The 80-inch Land Rover with its hood up, headlamps behind the grille mesh.
 > Tentesi kurulu, farları ızgara telinin ardında duran 80 inç Land Rover.
 > Same vehicle as the open Series I, supplied with a full-length canvas tilt.
gb_morris_z_van | Morris Z GPO mail van | Morris Z posta kamyoneti | Morris Z-type 5-cwt van (GPO) | 1940-1950 | morris_8 | 840 | 25 | 80 | emergency | post | https://www.postalmuseum.org/ The Postal Museum
 > Post Office red mail van on the Morris Eight chassis, with rubber wings to shrug off kerb-side knocks.
 > Morris Eight şasili kırmızı posta kamyoneti; kaldırım darbelerine dayanan lastik çamurluklu.
 > Supplied to the General Post Office from 1940 to 1953; the museum link is the institution, not a page on this van.
gb_wolseley_1885_police | Wolseley 18/85 police car | Wolseley 18/85 polis otomobili | Wolseley 18/85 | 1938-1948 | wolseley_18 | 1420 | 55 | 125 | emergency | police | wiki:Wolseley 18/85
 > Fast black saloon with a chromed bell, the classic area car of British police forces.
 > Krom çanlı hızlı siyah sedan; İngiliz polisinin klasik devriye otomobili.
 > Built from 1938 to 1948; police use before and after the war.
gb_austin_10_ambulance | Austin 12 civil ambulance | Austin 12 sivil ambulans | Austin light civil ambulance | 1939-1948 | austin_12 | 1480 | 41 | 85 | emergency | ambulance,tall | wiki:Austin 12 (1939)
 > Cream county ambulance on a light Austin chassis, carrying two stretchers and an attendant.
 > Hafif Austin şasisi üzerinde krem renkli kontluk ambulansı; iki sedye ve bir görevli taşır.
 > A representative coachbuilt body. Local authorities ordered many different ones.
gb_austin_8_military | Austin 8 WD tourer | Austin 8 WD askerî açık otomobil | Austin 8 AP (military tourer) | 1939-1945 | austin_8 | 740 | 27 | 90 | utility | staff,mil,open | wiki:Austin 8
 > Open liaison car of the early war with cut-down doors and a canvas hood.
 > Savaşın ilk yıllarının alçak kapılı, branda tavanlı açık irtibat otomobili.
 > Ordered for the services from 1939.
gb_tilly_austin | Austin 10 Light Utility "Tilly" | Austin 10 hafif hizmet aracı "Tilly" | Car, Light Utility 4x2, Austin G/YG | 1940-1945 | austin_10 | 990 | 32 | 92 | utility | supply,mil | wiki:Tilly (vehicle)
 > Saloon front and pick-up back under canvas. The general errand-runner of every British headquarters.
 > Önü sedan, arkası brandalı kamyonet. Bütün İngiliz karargâhlarının genel ayak işi aracı.
 > One of four makes built to the same wartime light utility requirement.
gb_tilly_hillman | Hillman 10 Light Utility "Tilly" | Hillman 10 hafif hizmet aracı "Tilly" | Car, Light Utility 4x2, Hillman | 1940-1945 | minx | 990 | 33 | 95 | utility | supply,mil | wiki:Tilly (vehicle)
 > Light utility on the Minx chassis, used by all three services at home and overseas.
 > Minx şasili hafif hizmet aracı; üç kuvvet tarafından yurt içinde ve dışında kullanıldı.
 > One of four makes built to the same wartime light utility requirement.
gb_tilly_morris | Morris 10 Light Utility "Tilly" | Morris 10 hafif hizmet aracı "Tilly" | Car, Light Utility 4x2, Morris M | 1940-1945 | morris_10 | 1000 | 32 | 95 | utility | supply,mil | wiki:Tilly (vehicle)
 > Light utility with the overhead-valve Morris engine and a folding tailboard.
 > Üstten supaplı Morris motorlu, katlanır arka kapaklı hafif hizmet aracı.
 > One of four makes built to the same wartime light utility requirement.
gb_tilly_standard | Standard 12 Light Utility "Tilly" | Standard 12 hafif hizmet aracı "Tilly" | Car, Light Utility 4x2, Standard UV | 1940-1945 | standard_12 | 1100 | 34 | 98 | utility | supply,mil | wiki:Tilly (vehicle)
 > Largest of the four Tillies, common with the Royal Air Force. The model is painted RAF blue-grey.
 > Dört Tilly'nin en büyüğü; Kraliyet Hava Kuvvetleri'nde yaygındı. Model RAF mavi-grisidir.
 > One of four makes built to the same wartime light utility requirement.
gb_humber_fwd | Humber Heavy Utility "Box" | Humber ağır hizmet aracı "Box" | Car, 4x4, Heavy Utility, Humber FWD | 1941-1945 | humber_six | 2410 | 73 | 80 | utility | staff,mil,awd | wiki:Humber FWD
 > Four-wheel-drive staff car and the backbone of army command transport from 1941.
 > Dört çekerli kurmay aracı; 1941'den sonra ordu komuta ulaşımının bel kemiği.
 > Built from 1941 to 1945.
gb_humber_snipe_staff | Humber Super Snipe staff car | Humber Super Snipe makam otomobili | Humber Super Snipe (WD saloon) | 1939-1945 | humber_six | 1720 | 64 | 120 | utility | staff,mil | wiki:Humber Super Snipe
 > Fast senior officers' saloon. An open version carried Montgomery through North Africa and Italy.
 > Üst rütbeli subayların hızlı sedanı. Açık gövdeli bir örneği Montgomery'yi Kuzey Afrika ve İtalya boyunca taşıdı.
 > The Super Snipe appeared in 1938; the modelled car is in wartime finish.
gb_ford_woa2 | Ford WOA2 Heavy Utility | Ford WOA2 ağır hizmet aracı | Car, 4x2, Heavy Utility, Ford WOA2 | 1941-1945 | ford_v8 | 1650 | 57 | 110 | utility | staff,mil | wiki:Ford Pilot
 > V8 estate-bodied personnel car from Dagenham, seating five with their kit.
 > Dagenham yapımı V8 motorlu, beş kişi ve teçhizatını taşıyan istasyon gövdeli personel aracı.
 > The linked article covers the Ford V8 Pilot of the same family; the date is approximate.
gb_willys_mb | Willys MB Jeep (British service) | Willys MB Jeep (İngiliz hizmetinde) | Car, 5-cwt, 4x4, Willys MB | 1942-1950 | willys | 1110 | 57 | 105 | utility | recon,mil,awd,open,import=united_states | wiki:Willys MB
 > American jeep supplied under Lend-Lease, marked for the British Army. It keeps its left-hand drive.
 > Ödünç Verme ve Kiralama ile gelen, İngiliz ordusu işaretli Amerikan cipi. Direksiyonu soldadır.
 > Built in the United States. British factories need a licence to make it.
gb_dodge_wc51 | Dodge WC-51 weapons carrier (British service) | Dodge WC-51 silah taşıyıcı (İngiliz hizmetinde) | Truck, 15-cwt, 4x4, Dodge WC-51 | 1942-1950 | dodge | 2560 | 114 | 87 | utility | supply,mil,awd,open,tall,import=united_states | wiki:Dodge WC series
 > Lend-Lease three-quarter-ton truck, used as a fifteen-hundredweight by British and Commonwealth units.
 > Ödünç Verme ve Kiralama ile gelen üç çeyrek tonluk araç; İngiliz birlikleri 15-cwt sınıfında kullandı.
 > Built in the United States. British factories need a licence to make it.
gb_dodge_wc54 | Dodge WC-54 ambulance (British service) | Dodge WC-54 ambulans (İngiliz hizmetinde) | Ambulance, 4x4, Dodge WC-54 | 1942-1950 | dodge | 2690 | 114 | 87 | emergency | ambulance,mil,awd,import=united_states | wiki:Dodge WC54
 > Lend-Lease field ambulance with a heated Wayne steel body for four stretchers.
 > Dört sedyelik, ısıtmalı Wayne çelik gövdeli, Ödünç Verme ve Kiralama ile gelen sahra ambulansı.
 > Built in the United States from 1942 to 1945.
gb_bedford_mw | Bedford MW 15-cwt GS truck | Bedford MW 15-cwt genel hizmet kamyonu | Truck, 15-cwt, 4x2, GS, Bedford MWD | 1939-1945 | bedford | 2130 | 91 | 80 | trucks | supply,mil,open | wiki:Bedford MW
 > Flat-nosed platoon truck with a canvas cab, one of the most common sights in the wartime army.
 > Düz burunlu, branda kabinli takım kamyonu; savaş ordusunun en sık görülen araçlarından.
 > In service from the outbreak of war.
gb_bedford_oy | Bedford OYD 3-ton GS lorry | Bedford OYD 3 tonluk genel hizmet kamyonu | Lorry, 3-ton, 4x2, GS, Bedford OYD | 1939-1950 | bedford | 2850 | 109 | 72 | trucks | cargo,mil,tall | wiki:Bedford OY
 > The army's standard three-tonner, a commercial Bedford with a squared bonnet and single rear tyres.
 > Ordunun standart üç tonluğu; köşeli kaputlu, arkası tek lastikli ticari Bedford.
 > Introduced in 1939.
gb_bedford_ox | Bedford OXD 30-cwt GS truck | Bedford OXD 30-cwt genel hizmet kamyonu | Truck, 30-cwt, 4x2, GS, Bedford OXD | 1939-1945 | bedford | 2460 | 91 | 75 | trucks | cargo,mil,tall | wiki:Bedford OY
 > Short-wheelbase thirty-hundredweight brother of the OY.
 > OY'nin kısa dingil mesafeli, 30-cwt sınıfı kardeşi.
 > Built alongside the OY from 1939.
gb_bedford_ql | Bedford QLD 3-ton 4x4 lorry | Bedford QLD 3 tonluk 4x4 kamyon | Lorry, 3-ton, 4x4, GS, Bedford QLD | 1941-1945 | bedford | 3330 | 127 | 62 | trucks | cargo,mil,awd | wiki:Bedford QL
 > Forward-control four-wheel-drive lorry, liked by drivers and seen on every British front.
 > Sürücülerin sevdiği, bütün İngiliz cephelerinde görülen ileri kabinli dört çeker kamyon.
 > In production from 1941.
gb_bedford_ql_ambulance | Bedford QL 4x4 ambulance | Bedford QL 4x4 ambulans | Ambulance body on Bedford QL | 1942-1945 | bedford | 3650 | 127 | 62 | emergency | ambulance,mil,awd | wiki:Bedford QL
 > House-type ambulance body on the four-wheel-drive QL chassis for rough forward areas.
 > Engebeli ön bölgeler için dört çeker QL şasisi üzerinde kapalı ambulans gövdesi.
 > A representative body. The date is an estimate based on QL production.
gb_austin_k2 | Austin K2 NAAFI canteen | Austin K2 NAAFI kantin aracı | Austin K30/K2 mobile canteen | 1939-1950 | austin_k | 2950 | 109 | 72 | trucks | canteen,tall | wiki:Austin K2/Y
 > Tea, buns and cigarettes for the troops, served from a drop-side hatch on the K2 chassis.
 > Birliklere çay, çörek ve sigara; K2 şasisi üzerinde açılır tezgâhtan servis edilir.
 > The body represents the many canteens run by NAAFI and voluntary services.
gb_austin_k2y | Austin K2/Y ambulance "Katy" | Austin K2/Y ambulans "Katy" | Ambulance, heavy, 4x2, Austin K2/Y | 1940-1945 | austin_k | 3124 | 109 | 80 | emergency | ambulance,mil,open | wiki:Austin K2/Y
 > The best-known British field ambulance: open cab, padded body and room for four stretchers.
 > En tanınmış İngiliz sahra ambulansı: açık kabin, dolgulu gövde ve dört sedye.
 > Used by all the Commonwealth services.
gb_austin_k3 | Austin K3 3-ton GS lorry | Austin K3 3 tonluk genel hizmet kamyonu | Lorry, 3-ton, 4x2, GS, Austin K3 | 1939-1945 | austin_k | 3200 | 136 | 72 | trucks | cargo,mil,tall | https://www.armyvehicles.dk/austink3.htm Danish Army Vehicles
 > "Birmingham Bedford" with twin rear wheels, built in thousands for army and air force.
 > Kara ve hava kuvvetleri için binlercesi yapılan, arkası çift tekerlekli "Birmingham Bedford'u".
 > About seventeen thousand were built between 1939 and 1945.
gb_austin_k5 | Austin K5 3-ton 4x4 "Screamer" | Austin K5 3 tonluk 4x4 "Screamer" | Lorry, 3-ton, 4x4, GS, Austin K5 | 1941-1945 | austin_k5 | 3960 | 145 | 60 | trucks | cargo,mil,awd | wiki:Austin K5
 > Forward-control four-wheel-drive lorry named after the howl of its transmission.
 > Adını aktarma organlarının ulumasından alan, ileri kabinli dört çeker kamyon.
 > Also used as a six-pounder portee.
gb_morris_cs8 | Morris-Commercial CS8 15-cwt truck | Morris-Commercial CS8 15-cwt kamyon | Truck, 15-cwt, 4x2, GS, Morris CS8 | 1936-1942 | morris_cs8 | 1960 | 73 | 80 | trucks | supply,mil,open | wiki:Morris CS8
 > Six-cylinder fifteen-hundredweight that went to France with the BEF in 1939.
 > 1939'da İngiliz Seferi Kuvveti ile Fransa'ya giden altı silindirli 15-cwt kamyon.
 > The type appeared in 1934 and was replaced by the C4.
gb_morris_c4 | Morris-Commercial C4 15-cwt truck | Morris-Commercial C4 15-cwt kamyon | Truck, 15-cwt, 4x2, GS, Morris C4 | 1942-1945 | morris_c4 | 2100 | 73 | 77 | trucks | supply,mil,open | https://www.armyvehicles.dk/morriscomc4.htm Danish Army Vehicles
 > Four-cylinder successor to the CS8 with a longer wheelbase and a plainer cab.
 > CS8'in daha uzun dingil mesafeli ve daha sade kabinli, dört silindirli ardılı.
 > Took over from the CS8 in 1942.
gb_morris_c8 | Morris-Commercial C8 FAT "Quad" | Morris-Commercial C8 FAT "Quad" topçu çekicisi | Tractor, 4x4, Field Artillery, Morris C8 | 1939-1945 | morris_c4 | 3400 | 136 | 80 | trucks | towing,mil,awd | wiki:Morris C8
 > Beetle-backed tractor of the twenty-five-pounder, with a winch and four driven wheels.
 > Yirmi beş librelik topun kambur gövdeli çekicisi; vinçli ve dört çekerlidir.
 > In service from 1939. The sloped body was not armoured.
gb_fordson_wot2 | Fordson WOT2 15-cwt truck | Fordson WOT2 15-cwt kamyon | Truck, 15-cwt, 4x2, GS, Fordson WOT2 | 1939-1945 | ford_v8 | 2030 | 104 | 90 | trucks | supply,mil,open | wiki:Fordson WOT
 > V8 platoon truck from Dagenham. Almost half of all wartime Fordson lorries were of this type.
 > Dagenham'ın V8 takım kamyonu. Savaş dönemi Fordson kamyonlarının neredeyse yarısı bu tiptendi.
 > Built from 1939 to 1945.
gb_fordson_wot6 | Fordson WOT6 3-ton 4x4 lorry | Fordson WOT6 3 tonluk 4x4 kamyon | Lorry, 3-ton, 4x4, GS, Fordson WOT6 | 1942-1945 | ford_v8 | 4060 | 182 | 75 | trucks | cargo,mil,awd | wiki:Fordson WOT
 > Cab-over four-wheel-drive three-tonner with the V8 between the seats.
 > V8 motoru koltukların arasında duran, ileri kabinli dört çeker üç tonluk.
 > Produced from 1942.
gb_fordson_wot8 | Fordson WOT8 30-cwt 4x4 truck | Fordson WOT8 30-cwt 4x4 kamyon | Truck, 30-cwt, 4x4, GS, Fordson WOT8 | 1941-1943 | ford_v8 | 3150 | 150 | 78 | trucks | cargo,mil,awd | wiki:Fordson WOT
 > Shorter thirty-hundredweight companion of the WOT6. Many were shipped to the Soviet Union.
 > WOT6'nın daha kısa, 30-cwt sınıfı eşi. Birçoğu Sovyetler Birliği'ne gönderildi.
 > Production years are approximate.
gb_leyland_retriever | Leyland Retriever 3-ton 6x4 lorry | Leyland Retriever 3 tonluk 6x4 kamyon | Lorry, 3-ton, 6x4, GS, Leyland Retriever | 1939-1945 | leyland_petrol | 5080 | 141 | 55 | trucks | cargo,mil | wiki:Leyland Retriever
 > Six-wheeled cross-country lorry with a slow, tireless overhead-camshaft four.
 > Ağır dönen, yorulmak bilmez üstten eksantrikli motora sahip altı tekerlekli arazi kamyonu.
 > Built for the army from 1939 to 1945. Montgomery's caravan used this chassis.
gb_retriever_workshop | Leyland Retriever mobile workshop | Leyland Retriever seyyar atölye | Lorry, 3-ton, 6x4, Machinery, Leyland Retriever | 1939-1945 | leyland_petrol | 5700 | 141 | 52 | emergency | workshop,mil | wiki:Leyland Retriever
 > House-bodied machinery lorry with a lathe, bench and tool lockers for field repairs.
 > Sahra onarımları için torna, tezgâh ve takım dolapları taşıyan kapalı gövdeli atölye kamyonu.
 > Iron sheets and ingots in its locker are used up to repair damaged vehicles parked beside it.
gb_leyland_hippo | Leyland Hippo Mk II 10-ton lorry | Leyland Hippo Mk II 10 tonluk kamyon | Lorry, 10-ton, 6x4, GS, Leyland Hippo Mk II | 1944-1950 | leyland_diesel | 8900 | 327 | 55 | trucks | cargo,mil | wiki:Leyland Hippo
 > Ten-ton diesel six-wheeler that kept the armies supplied on the long road into Germany.
 > Almanya'ya uzanan yolda orduları besleyen, on tonluk altı tekerlekli dizel kamyon.
 > The Hippo name goes back to 1929; the wartime Mk II arrived late in the war.
gb_aec_matador | AEC Matador medium artillery tractor | AEC Matador orta topçu çekicisi | Tractor, 4x4, Medium Artillery, AEC Matador 0853 | 1939-1945 | aec_77 | 7190 | 182 | 58 | trucks | towing,mil,awd | wiki:AEC Matador
 > Diesel gun tractor for the 5.5-inch gun, with a winch and seats for the whole detachment.
 > 5,5 inçlik topun dizel çekicisi; vinçli ve bütün top mürettebatına oturacak yer sunar.
 > Built for British and Commonwealth forces during the war.
gb_aec_marshal | AEC Marshal 3-ton 6x4 lorry | AEC Marshal 3 tonluk 6x4 kamyon | Lorry, 3-ton, 6x4, GS, AEC Marshal 644 | 1936-1941 | aec_petrol | 5100 | 136 | 55 | trucks | cargo,mil,open | https://www.trucksplanet.com/catalog/model.php?id=472 Trucksplanet
 > Open-cabbed rigid six-wheeler of the pre-war army, also used as a pontoon lorry.
 > Savaş öncesi ordunun açık kabinli altı tekerleklisi; duba kamyonu olarak da kullanıldı.
 > Dates of service are approximate.
gb_scammell_r100 | Scammell Pioneer R100 artillery tractor | Scammell Pioneer R100 topçu çekicisi | Tractor, 6x4, Heavy Artillery, Scammell R100 | 1936-1945 | gardner_6 | 8530 | 246 | 38 | trucks | towing,mil | wiki:Scammell Pioneer
 > Slow and immensely strong tractor for the 7.2-inch howitzer. Its walking-beam axles climb over almost anything.
 > 7,2 inçlik obüsün yavaş ama son derece güçlü çekicisi. Salınımlı dingilleri neredeyse her engeli aşar.
 > Introduced around 1935-1936.
gb_scammell_pioneer | Scammell Pioneer SV/2S recovery tractor | Scammell Pioneer SV/2S kurtarma çekicisi | Tractor, 6x4, Heavy Breakdown, Scammell SV/2S | 1939-1945 | gardner_6 | 9750 | 246 | 38 | emergency | recovery,mil | wiki:Scammell Pioneer
 > Heavy breakdown tractor with an extending jib and winch. It tows away vehicles that cannot move.
 > Uzayabilen vinç kollu ağır kurtarma çekicisi. Yürüyemeyen araçları çekip götürür.
 > The definitive British recovery vehicle of the war.
gb_albion_by5 | Albion BY5 3-ton 6x4 lorry | Albion BY5 3 tonluk 6x4 kamyon | Lorry, 3-ton, 6x4, GS, Albion BY5 | 1941-1945 | albion | 5200 | 136 | 58 | trucks | cargo,mil | https://www.armyvehicles.dk/albionby5.htm Danish Army Vehicles
 > Scottish forward-control six-wheeler, used for stores, workshops and folding boats.
 > İkmal, atölye ve katlanır bot taşıyan, İskoç yapımı ileri kabinli altı tekerlekli.
 > The BY series began in 1937; the BY5 dates from May 1941.
gb_crossley_q | Crossley Q-type 4x4 RAF lorry | Crossley Q tipi 4x4 RAF kamyonu | Lorry, 3-ton, 4x4, Crossley Q (RAF) | 1940-1945 | crossley | 4300 | 180 | 58 | trucks | cargo,mil,awd | https://www.armyvehicles.dk/crossleyfwd.htm Danish Army Vehicles
 > Royal Air Force general lorry in blue-grey. The tractor version hauled the Queen Mary aircraft trailer.
 > Mavi-gri renkli Kraliyet Hava Kuvvetleri kamyonu. Çekici sürümü Queen Mary uçak treylerini taşıdı.
 > Built for the RAF during the war.
gb_foden_dg | Foden DG 7½-ton lorry | Foden DG 7,5 tonluk kamyon | Foden DG 4/7½ | 1936-1948 | gardner_5 | 5000 | 182 | 55 | trucks | cargo | wiki:Foden Trucks
 > Gardner-engined flat lorry from Cheshire, a mainstay of British long-distance haulage.
 > Gardner motorlu, Cheshire yapımı kasalı kamyon; İngiliz uzun yol nakliyesinin temel direği.
 > The DG range ran from 1936 until the FG cab of 1948.
gb_foden_dg6 | Foden DG6 12-ton six-wheeler | Foden DG6 12 tonluk altı tekerlekli | Foden DG 6/12 | 1937-1948 | gardner_6 | 6600 | 218 | 50 | trucks | cargo | wiki:Foden Trucks
 > Rigid six-wheeled Foden for steel, timber and brick traffic.
 > Çelik, kereste ve tuğla taşımacılığı için altı tekerlekli Foden.
 > Dates follow the DG range as a whole.
gb_bedford_o | Bedford O dropside lorry | Bedford O kapaklı kasalı kamyon | Bedford OLB 5-ton | 1939-1950 | bedford | 2700 | 91 | 80 | trucks | cargo,tall | wiki:Bedford Vehicles
 > The market-town lorry: vegetables one day, coal the next.
 > Kasaba kamyonu: bir gün sebze, ertesi gün kömür.
 > The O-series was announced in 1939 and returned after the war.
gb_bedford_o_tipper | Bedford O tipper | Bedford O damperli kamyon | Bedford OSB tipper | 1939-1950 | bedford | 2900 | 91 | 75 | trucks | tipper,tall | wiki:Bedford Vehicles
 > Short-wheelbase tipper with a working hydraulic body. Raise the body and the load slides out behind.
 > Çalışan hidrolik damperli, kısa dingil mesafeli kamyon. Kasa kalkınca yük arkadan dökülür.
 > A standard body on the O-series short chassis.
gb_bedford_o_van | Bedford O box van | Bedford O kapalı kasa kamyon | Bedford OLB Luton van | 1939-1950 | bedford | 3100 | 91 | 78 | trucks | cargo,tall | wiki:Bedford Vehicles
 > Furniture and parcels van with a Luton head over the cab.
 > Kabin üstüne uzanan Luton çıkıntılı mobilya ve koli kamyonu.
 > A representative coachbuilt body.
gb_bedford_o_fridge | Bedford O insulated meat van | Bedford O yalıtımlı et kamyonu | Bedford OLB insulated body | 1946-1950 | bedford | 3400 | 91 | 75 | emergency | cold,tall | wiki:Bedford Vehicles
 > White insulated van cooled by dry ice, carrying meat and fish from docks to shops.
 > Kuru buzla soğutulan beyaz yalıtımlı kamyon; rıhtımdan dükkâna et ve balık taşır.
 > A representative body. The introduction date is an estimate.
gb_bedford_oy_tanker | Bedford OYC petrol tanker | Bedford OYC akaryakıt tankeri | Lorry, 3-ton, 4x2, Petrol, Bedford OYC | 1940-1945 | bedford | 3300 | 109 | 68 | emergency | fuel,mil,tall | wiki:Bedford OY
 > Tanker version of the OY. It carries petrol or diesel in bulk and fills vehicles parked beside it.
 > OY'nin tanker sürümü. Dökme benzin veya motorin taşır, yanına park eden araçları doldurur.
 > The OYC was the tank-bodied variant.
gb_aec_refueller | AEC 6x6 Matador aircraft refueller | AEC 6x6 Matador uçak yakıt ikmal aracı | Refueller, 2500 gallon, 6x6, AEC 0854 | 1940-1945 | aec_77 | 9800 | 182 | 50 | emergency | fuel,mil,awd | wiki:AEC Matador
 > Bomber Command's thirsty companion: 2,500 gallons of aviation spirit on six driven wheels.
 > Bombardıman Komutanlığı'nın yoldaşı: altı çeker tekerlek üzerinde 2.500 galon uçak yakıtı.
 > Six-wheeled development of the Matador for the RAF.
gb_austin_k4_fire | Austin K4 heavy pump unit (NFS) | Austin K4 ağır itfaiye pompası (NFS) | Austin K4 Heavy Unit | 1941-1950 | austin_k5 | 4300 | 109 | 75 | emergency | fire,tall | wiki:Auxiliary Fire Service
 > Grey wartime pump of the National Fire Service, built to draw water from any river or bomb crater.
 > Ulusal İtfaiye Teşkilatı'nın gri savaş pompası; her dereden veya bomba çukurundan su çeker.
 > The National Fire Service replaced the AFS and local brigades in August 1941.
gb_dennis_light4 | Dennis Light Four fire engine | Dennis Light Four itfaiye aracı | Dennis Light Four pump escape | 1936-1945 | dennis | 4100 | 91 | 80 | emergency | fire,open | wiki:Dennis Specialist Vehicles
 > Red Braidwood-bodied engine with brass bell and wooden escape, turned out by town brigades.
 > Pirinç çanlı, ahşap merdivenli kırmızı itfaiye aracı; kasaba itfaiyelerinin gözdesi.
 > Dates are approximate for the Light Four range.
gb_cmp_chevrolet_c8 | CMP Chevrolet C8 8-cwt truck | CMP Chevrolet C8 8-cwt kamyonet | Truck, 8-cwt, 4x2, Chevrolet C8 | 1940-1943 | chevrolet | 1950 | 91 | 85 | dominion | supply,mil,@canada | wiki:Canadian Military Pattern truck
 > Smallest Canadian Military Pattern truck, built by General Motors at Oshawa.
 > General Motors'un Oshawa'da yaptığı en küçük Kanada askerî tip kamyonu.
 > Canadian-built, right-hand drive to British requirements.
gb_cmp_chevrolet_c15 | CMP Chevrolet C15 15-cwt truck | CMP Chevrolet C15 15-cwt kamyon | Truck, 15-cwt, 4x2, Chevrolet C15 | 1940-1945 | chevrolet | 2300 | 91 | 82 | dominion | supply,mil,@canada | wiki:Canadian Military Pattern truck
 > Fifteen-hundredweight CMP with the reverse-slope number 13 cab.
 > Ters eğimli 13 numaralı kabine sahip 15-cwt CMP kamyonu.
 > Canadian-built from 1940.
gb_cmp_chevrolet_c30 | CMP Chevrolet C30 30-cwt 4x4 truck | CMP Chevrolet C30 30-cwt 4x4 kamyon | Truck, 30-cwt, 4x4, Chevrolet C30 | 1940-1943 | chevrolet | 3000 | 114 | 75 | dominion | supply,mil,awd,@canada | wiki:Canadian Military Pattern truck
 > Four-wheel-drive thirty-hundredweight. Its two-wheel-drive cousin became famous with the Long Range Desert Group.
 > Dört çeker 30-cwt kamyon. İki çeker akrabası Uzun Menzilli Çöl Grubu ile ün kazandı.
 > Canadian-built.
gb_cmp_chevrolet_c60 | CMP Chevrolet C60L 3-ton 4x4 lorry | CMP Chevrolet C60L 3 tonluk 4x4 kamyon | Lorry, 3-ton, 4x4, Chevrolet C60L | 1940-1945 | chevrolet | 3900 | 114 | 72 | dominion | cargo,mil,awd,@canada | wiki:Canadian Military Pattern truck
 > The workhorse of the Commonwealth armies: a long-wheelbase GS body and four-wheel drive.
 > Milletler Topluluğu ordularının iş beygiri: uzun dingil mesafeli kasa ve dört çeker.
 > Canadian-built.
gb_cmp_ford_f15 | CMP Ford F15 15-cwt truck (desert) | CMP Ford F15 15-cwt kamyon (çöl) | Truck, 15-cwt, 4x2, Ford F15 | 1940-1945 | ford_v8_ca | 2250 | 91 | 85 | dominion | supply,mil,@canada | wiki:Canadian Military Pattern truck
 > V8 CMP from Windsor, Ontario, in the sand finish of the Western Desert.
 > Windsor, Ontario yapımı V8 CMP; Batı Çölü'nün kum rengi boyasıyla.
 > Canadian-built by Ford.
gb_cmp_ford_f30 | CMP Ford F30 30-cwt 4x4 truck | CMP Ford F30 30-cwt 4x4 kamyon | Truck, 30-cwt, 4x4, Ford F30 | 1940-1943 | ford_v8_ca | 3000 | 114 | 78 | dominion | supply,mil,awd,@canada | wiki:Canadian Military Pattern truck
 > Desert truck of the Long Range Desert Group's later patrols, light and quick on sand.
 > Uzun Menzilli Çöl Grubu'nun sonraki devriyelerinin kamyonu; kumda hafif ve çevik.
 > Canadian-built by Ford.
gb_cmp_ford_f60 | CMP Ford F60L 3-ton 4x4 lorry | CMP Ford F60L 3 tonluk 4x4 kamyon | Lorry, 3-ton, 4x4, Ford F60L | 1940-1945 | ford_v8_ca | 3900 | 114 | 75 | dominion | cargo,mil,awd,@canada | wiki:Canadian Military Pattern truck
 > Long-wheelbase V8 three-tonner, supplied to every Commonwealth theatre.
 > Bütün Milletler Topluluğu cephelerine gönderilen uzun dingilli V8 üç tonluk.
 > Canadian-built by Ford.
gb_cmp_ambulance | CMP 4x4 ambulance (Canadian) | CMP 4x4 ambulans (Kanada) | Ambulance body on CMP 3-ton 4x4 | 1941-1945 | chevrolet | 3950 | 114 | 72 | dominion | ambulance,mil,awd,@canada | wiki:Canadian Military Pattern truck
 > House ambulance on a CMP four-wheel-drive chassis, for Canadian medical units.
 > Kanada sıhhiye birlikleri için dört çeker CMP şasisinde kapalı ambulans.
 > A representative body.
gb_cmp_hup | CMP Heavy Utility Personnel (HUP) | CMP ağır personel aracı (HUP) | Truck, 8-cwt, Heavy Utility, Personnel, Chevrolet C8A | 1942-1945 | chevrolet | 2680 | 91 | 80 | dominion | staff,mil,awd,@canada | wiki:Canadian Military Pattern truck
 > Steel-bodied personnel carrier on the short CMP chassis, the Canadian answer to the Humber Box.
 > Kısa CMP şasisinde çelik gövdeli personel aracı; Humber Box'ın Kanada'daki karşılığı.
 > Built at Oshawa.
gb_cmp_petrol_tanker | CMP 3-ton petrol tanker | CMP 3 tonluk akaryakıt tankeri | Lorry, 3-ton, 4x4, Petrol, CMP | 1941-1945 | ford_v8_ca | 4200 | 114 | 70 | dominion | fuel,mil,awd,@canada | wiki:Canadian Military Pattern truck
 > CMP chassis with an 800-gallon-class petrol tank for armoured regiments and airfields.
 > Zırhlı alaylar ve hava alanları için 800 galon sınıfı tank taşıyan CMP şasisi.
 > A representative tank body.
gb_cmp_wrecker | CMP 3-ton recovery lorry | CMP 3 tonluk kurtarma aracı | Lorry, 3-ton, 4x4, Breakdown, CMP | 1941-1945 | chevrolet | 4900 | 114 | 65 | dominion | recovery,mil,awd,@canada | wiki:Canadian Military Pattern truck
 > Breakdown lorry with a hand-operated crane, tow bar and tool lockers.
 > El kumandalı vinci, çeki kolu ve takım dolapları olan arıza kurtarma kamyonu.
 > A representative breakdown body.
gb_cmp_australian_blitz | Chevrolet "Blitz" (RAAF, Australian cab) | Chevrolet "Blitz" (RAAF, Avustralya kabini) | CMP Chevrolet C60L, Australian body | 1941-1950 | chevrolet | 3700 | 114 | 72 | dominion | cargo,awd,@australia | https://www.awm.gov.au/ Australian War Memorial
 > Australians called every CMP a "Blitz". This one has a locally built cab and tray for the RAAF.
 > Avustralyalılar her CMP'ye "Blitz" derdi. Bu örnekte RAAF için yerel yapım kabin ve kasa vardır.
 > Canadian chassis, Australian assembly and coachwork. The link is the institution's home page.
gb_cmp_australian_ambulance | CMP ambulance (Australian body) | CMP ambulans (Avustralya gövdesi) | CMP 4x4 ambulance, Australian body | 1942-1945 | ford_v8_ca | 3800 | 114 | 70 | dominion | ambulance,mil,awd,@australia | https://www.awm.gov.au/ Australian War Memorial
 > Field ambulance with an Australian-built body on a Canadian chassis, used in New Guinea and at home.
 > Kanada şasisi üzerinde Avustralya yapımı gövdeli sahra ambulansı; Yeni Gine'de ve yurtta kullanıldı.
 > A representative body. The link is the institution's home page.
gb_cmp_indian_f60 | CMP Ford F60 GS lorry (Indian Army) | CMP Ford F60 kamyon (Hint Ordusu) | Lorry, 3-ton, 4x4, Ford F60, Indian body | 1941-1950 | ford_v8_ca | 3850 | 114 | 72 | dominion | cargo,mil,awd,@india | wiki:Canadian Military Pattern truck
 > F60 with an Indian-built wooden body, carrying supplies from the railhead to the Burma front.
 > Hindistan yapımı ahşap kasalı F60; demiryolu ucundan Burma cephesine ikmal taşır.
 > Canadian chassis with bodywork fitted in India.
gb_aec_regent | AEC Regent London double-decker (STL) | AEC Regent Londra çift katlı otobüsü (STL) | AEC Regent I (London STL type) | 1936-1950 | aec_77 | 6300 | 160 | 55 | buses | bus | wiki:AEC Regent
 > Red London bus of the thirties and the Blitz, with an open rear platform for the conductor.
 > Otuzların ve Blitz günlerinin kırmızı Londra otobüsü; biletçi için açık arka sahanlıklı.
 > The STL class was built through the 1930s.
gb_aec_regent_rt | AEC Regent III RT London bus | AEC Regent III RT Londra otobüsü | AEC Regent III RT | 1939-1950 | aec_96 | 7500 | 160 | 60 | buses | bus | wiki:AEC Regent III RT
 > The post-war London double-decker, smooth and quiet with a fluid flywheel and air-operated gears.
 > Savaş sonrası Londra'nın çift katlısı; hidrolik volanı ve havalı vitesiyle yumuşak ve sessiz.
 > The first RT ran in 1939; mass production followed in 1947.
gb_leyland_titan | Leyland Titan PD2 double-decker | Leyland Titan PD2 çift katlı otobüs | Leyland Titan TD/PD | 1937-1950 | leyland_diesel | 7300 | 160 | 60 | buses | bus | wiki:Leyland Titan (front-engined double-decker)
 > Lancashire double-decker that served corporations from Glasgow to Sydney.
 > Glasgow'dan Sidney'e belediyelere hizmet eden Lancashire yapımı çift katlı otobüs.
 > Titans were built from 1927 to 1942 and again from 1945.
gb_bristol_k | Bristol K double-decker | Bristol K çift katlı otobüs | Bristol K5G | 1937-1950 | gardner_5 | 6700 | 145 | 52 | buses | bus | wiki:Bristol Commercial Vehicles
 > Green provincial double-decker with a Gardner engine, the country cousin of the London bus.
 > Gardner motorlu yeşil taşra otobüsü; Londra otobüsünün köylü kuzeni.
 > The introduction year is an estimate, not confirmed by the linked article.
gb_daimler_cwa6 | Daimler CWA6 utility bus | Daimler CWA6 sade savaş otobüsü | Daimler CWA6 | 1943-1946 | aec_77 | 6900 | 160 | 55 | buses | bus | wiki:The Daimler Company
 > Austerity double-decker with square panels and slatted seats, built when nothing else was allowed.
 > Başka hiçbir şeye izin verilmeyen yıllarda yapılan, köşeli panelli ve tahta oturaklı sade otobüs.
 > Wartime CW series, from about 1943.
gb_aec_regal | AEC Regal single-decker coach | AEC Regal tek katlı otobüs | AEC Regal I | 1936-1950 | aec_77 | 5600 | 160 | 65 | buses | bus | wiki:Associated Equipment Company
 > Half-cab single-decker for country routes and seaside excursions.
 > Taşra hatları ve deniz gezileri için yarım kabinli tek katlı otobüs.
 > The Regal was the single-deck counterpart of the Regent.
gb_leyland_tiger | Leyland Tiger PS1 single-decker | Leyland Tiger PS1 tek katlı otobüs | Leyland Tiger PS1 | 1946-1950 | leyland_diesel | 5900 | 160 | 65 | buses | bus | wiki:Leyland Tiger (front-engined)
 > Post-war half-cab single-decker with the seven-litre Leyland diesel.
 > Yedi litrelik Leyland dizelli, savaş sonrası yarım kabinli tek katlı otobüs.
 > Production resumed in 1946.
gb_bedford_ob | Bedford OB Duple Vista coach | Bedford OB Duple Vista yolcu otobüsü | Bedford OB | 1939-1950 | bedford | 3700 | 91 | 75 | buses | bus,tall | wiki:Bedford OB
 > Round-tailed village coach with a sun roof, the best-loved small coach in Britain.
 > Yuvarlak kuyruklu, güneş tavanlı köy otobüsü; İngiltere'nin en sevilen küçük otobüsü.
 > The chassis dates from 1939; most coaches were built after the war.
gb_bedford_owb | Bedford OWB utility bus | Bedford OWB sade savaş otobüsü | Bedford OWB | 1942-1945 | bedford | 3600 | 91 | 72 | buses | bus,tall | wiki:Bedford OB
 > Wartime version of the OB with a plain angular body and wooden seats for factory workers.
 > OB'nin savaş sürümü; fabrika işçileri için sade, köşeli gövde ve ahşap oturaklar.
 > Built to Ministry of Supply specification.
gb_aec_regal_sydney | AEC Regal III (Sydney) | AEC Regal III (Sidney) | AEC Regal III, Australian body | 1947-1950 | aec_96 | 6400 | 160 | 65 | buses | bus,@australia | https://www.sydneybusmuseum.info/ Sydney Bus Museum
 > Green and cream government bus with an Australian-built body on an imported AEC chassis.
 > İthal AEC şasisi üzerinde Avustralya yapımı gövdeli, yeşil-krem renkli devlet otobüsü.
 > British chassis, Australian coachwork. The link is the institution's home page.
gb_bsa_m20 | BSA M20 | BSA M20 | BSA W-M20 | 1937-1950 | bsa_m20 | 168 | 13 | 95 | bikes | dispatch,mil,open | wiki:BSA M20
 > Side-valve five-hundred, the most numerous British military motorcycle of the war.
 > Yandan supaplı beş yüzlük; savaşın en çok üretilen İngiliz askerî motosikleti.
 > In production from 1937. About 126,000 were in active service.
gb_norton_16h | Norton WD 16H | Norton WD 16H | Norton WD16H | 1936-1945 | norton_16h | 176 | 14 | 100 | bikes | dispatch,mil,open | wiki:Norton 16H
 > Norton's main contribution to the war, issued to dispatch riders of army and RAF.
 > Norton'un savaşa asıl katkısı; ordu ve RAF kuryelerine verildi.
 > The 16H line ran from 1911 to 1954.
gb_norton_big4 | Norton Big 4 with sidecar | Sepetli Norton Big 4 | Norton No. 1 WD Big 4, sidecar | 1938-1942 | norton_big4 | 310 | 14 | 80 | bikes | recon,mil,open | wiki:Norton Big 4
 > Reconnaissance outfit with a driven sidecar wheel, replaced in service by the jeep.
 > Tahrikli sepet tekerine sahip keşif motosikleti; yerini cipe bıraktı.
 > In this pack only the motorcycle's rear wheel drives.
gb_matchless_g3 | Matchless WD G3 | Matchless WD G3 | Matchless G3 (WD) | 1939-1942 | matchless | 150 | 13 | 110 | bikes | dispatch,mil,open | wiki:Matchless G3/L
 > Overhead-valve three-fifty with girder forks.
 > Paralelkenar çatallı, üstten supaplı üç yüz ellilik.
 > Forerunner of the G3/L.
gb_matchless_g3l | Matchless G3/L | Matchless G3/L | Matchless G3/L | 1941-1945 | matchless | 149 | 13 | 112 | bikes | dispatch,mil,open | wiki:Matchless G3/L
 > The dispatch rider's favourite, first with "Teledraulic" telescopic front forks.
 > Kuryelerin gözdesi; "Teledraulic" teleskopik ön çatalı ilk kullanan model.
 > Together about 80,000 G3 and G3/L were built.
gb_triumph_3hw | Triumph 3HW | Triumph 3HW | Triumph 3HW | 1942-1945 | triumph_3hw | 147 | 13 | 110 | bikes | dispatch,mil,open | https://www.iwm.org.uk/ Imperial War Museums
 > Lively overhead-valve three-fifty built at Meriden after the Coventry works was bombed.
 > Coventry fabrikası bombalandıktan sonra Meriden'de yapılan canlı, üstten supaplı üç yüz ellilik.
 > The link is the institution's home page.
gb_re_wdco | Royal Enfield WD/CO | Royal Enfield WD/CO | Royal Enfield WD/CO | 1942-1945 | enfield_co | 159 | 13 | 105 | bikes | dispatch,mil,open | https://www.iwm.org.uk/ Imperial War Museums
 > Overhead-valve army machine from Redditch, sturdy and easy to start.
 > Redditch yapımı, üstten supaplı ordu motosikleti; sağlam ve kolay çalışır.
 > About thirty thousand built. The link is the institution's home page.
gb_re_wdre | Royal Enfield WD/RE "Flying Flea" | Royal Enfield WD/RE "Flying Flea" | Royal Enfield WD/RE | 1942-1945 | enfield_re | 59 | 7 | 60 | bikes | airborne,mil,open | wiki:Royal Enfield WD/RE
 > Tiny two-stroke dropped by parachute with airborne troops.
 > Hava indirme birlikleriyle paraşütle atılan minik iki zamanlı.
 > Developed from a pre-war German-designed lightweight.
gb_triumph_speed_twin | Triumph 5T Speed Twin | Triumph 5T Speed Twin | Triumph 5T Speed Twin | 1937-1950 | speed_twin | 166 | 15 | 145 | bikes | civil,open | wiki:Triumph Speed Twin
 > Amaranth red parallel twin that every rival spent ten years copying.
 > Rakiplerinin on yıl boyunca kopyaladığı amarant kırmızısı paralel ikiz.
 > Launched at the 1937 Motorcycle Show.
gb_bsa_a7 | BSA A7 | BSA A7 | BSA A7 | 1946-1950 | bsa_a7 | 170 | 15 | 137 | bikes | civil,open | wiki:BSA A7
 > BSA's first post-war twin, with telescopic forks and room for a passenger.
 > BSA'nın savaş sonrası ilk ikiz silindirlisi; teleskopik çatallı ve yolcu selelidir.
 > Launched in 1946.
gb_bsa_m21_aa | BSA M21 AA road patrol outfit | BSA M21 AA yol yardım motosikleti | BSA M21 with AA patrol sidecar | 1946-1950 | bsa_m21 | 300 | 14 | 80 | bikes | patrol,open | wiki:BSA M21
 > Yellow Automobile Association outfit with a tool-box sidecar, ready to help stranded motorists.
 > Yolda kalan sürücülere yardım eden, takım dolabı sepetli sarı Otomobil Birliği motosikleti.
 > The M21 was made before and after the war; the livery represents the post-war patrols.
gb_fordson_n | Fordson Model N (steel wheels) | Fordson Model N (çelik tekerlekli) | Fordson Model N | 1936-1945 | fordson | 1600 | 77 | 9 | farm | tractor,open | wiki:Fordson
 > The tractor that ploughed up wartime Britain, on spudded steel wheels.
 > Savaş Britanyası'nın topraklarını süren, çelik tırnaklı traktör.
 > Built at Dagenham from 1933. Orange was replaced by green during the war.
gb_fordson_n_war | Fordson Model N (wartime green, pneumatics) | Fordson Model N (savaş yeşili, lastik tekerlekli) | Fordson Model N | 1940-1945 | fordson | 1650 | 77 | 12 | farm | tractor,open | wiki:Fordson
 > War Agricultural Committee tractor in green, on rubber tyres.
 > Savaş Tarım Komitesi'nin lastik tekerlekli yeşil traktörü.
 > Green paint was adopted early in the war.
gb_fordson_e27n | Fordson E27N Major | Fordson E27N Major | Fordson E27N Major | 1945-1950 | fordson | 1970 | 77 | 12 | farm | tractor,open | wiki:Fordson
 > Tall blue and orange post-war Fordson with a proper differential and spiral-bevel axle.
 > Mavi-turuncu, yüksek yapılı savaş sonrası Fordson; gerçek diferansiyelli arka dingile sahiptir.
 > Built from 1945 to 1952.
gb_ferguson_te20 | Ferguson TE20 | Ferguson TE20 | Ferguson TE20 | 1946-1950 | te20 | 1120 | 36 | 20 | farm | tractor,open | wiki:Ferguson TE20
 > The "Little Grey Fergie", light and nimble, with hydraulic three-point linkage.
 > "Küçük Gri Fergie"; hafif, çevik ve hidrolik üç noktalı askı sistemli.
 > Built at Coventry from 1946 to 1956.
gb_david_brown_vak1 | David Brown VAK1 | David Brown VAK1 | David Brown VAK 1 | 1939-1945 | david_brown | 1474 | 45 | 22 | farm | tractor,open | wiki:David Brown Ltd.
 > Hunting-pink tractor with a wind-shield, the first of the maker's own design.
 > Rüzgâr siperli, av kırmızısı traktör; firmanın kendi tasarımının ilki.
 > Announced in 1939.
gb_david_brown_cropmaster | David Brown Cropmaster | David Brown Cropmaster | David Brown Cropmaster | 1947-1950 | david_brown | 1340 | 45 | 24 | farm | tractor,open | wiki:David Brown Ltd.
 > Well-equipped post-war tractor with a two-person seat and six forward speeds.
 > İki kişilik oturaklı ve altı ileri vitesli, donanımlı savaş sonrası traktör.
 > Built from 1947 to 1953. The game gearbox has four ratios.
gb_david_brown_vig1 | David Brown VIG aircraft tug | David Brown VIG uçak çekicisi | Tractor, industrial, David Brown VIG 1 | 1941-1945 | david_brown | 2700 | 45 | 24 | farm | tug,mil,open | wiki:David Brown Ltd.
 > Royal Air Force tug with a winch and heavy ballast, used to move bombers and bomb trains.
 > Bombardıman uçaklarını ve bomba katarlarını çeken, vinçli ve ağırlıklı RAF çekicisi.
 > The introduction year is an estimate.
gb_field_marshall_1 | Field Marshall Series I | Field Marshall Series I | Field Marshall Mk I | 1945-1947 | marshall | 2950 | 45 | 10 | farm | tractor,open | wiki:Field Marshall
 > Single-cylinder diesel started with a cartridge. Its slow thump carries for miles.
 > Fişekle çalıştırılan tek silindirli dizel. Ağır vuruşu kilometrelerce öteden duyulur.
 > Production of Field Marshalls ran from 1945 to 1957.
gb_field_marshall_2 | Field Marshall Series II | Field Marshall Series II | Field Marshall Mk II | 1947-1949 | marshall | 3000 | 45 | 14 | farm | tractor,open | wiki:Field Marshall
 > Improved Marshall with wider tyres, better brakes and an independent winch option.
 > Daha geniş lastikli, daha iyi frenli ve isteğe bağlı vinçli geliştirilmiş Marshall.
 > Shares its chassis with the Series I. The dates are approximate.
gb_fowler_vf | Fowler VF crawler tractor | Fowler VF paletli traktör | Fowler VF | 1947-1950 | fowler_vf | 4900 | 64 | 8 | farm | crawler,open | wiki:John Fowler & Co.
 > Tracked partner of the Field Marshall with the same single-cylinder diesel, for heavy clay and clearance work.
 > Aynı tek silindirli dizeli kullanan, ağır kil ve arazi açma işleri için paletli Marshall kardeşi.
 > The dates are approximate.
gb_aveling_roller | Aveling-Barford diesel road roller | Aveling-Barford dizel yol silindiri | Aveling-Barford three-roll diesel roller | 1937-1950 | roller | 8100 | 60 | 6 | farm | roller,open | wiki:Aveling-Barford
 > Three-roll road roller with canopy and water tank. It rolls coarse dirt and gravel into a firm path.
 > Tenteli ve su depolu üç silindirli yol silindiri. Kaba toprağı ve çakılı sıkı bir yola dönüştürür.
 > A representative machine of the later 1930s. The date is an estimate.
gb_muirhill_dumper | Muir-Hill dumper | Muir-Hill damperli araç | Muir-Hill 2-yard dumper | 1936-1950 | fordson | 2300 | 77 | 14 | farm | dumper,open | wiki:Muir-Hill
 > Fordson-powered site dumper with a front skip. Tip the skip and the spoil drops out.
 > Fordson motorlu, önden kasalı şantiye damperi. Kasa eğilince hafriyat dökülür.
 > Muir-Hill developed its dumpers in the 1930s from Fordson tractor units.
gb_climax_forklift | Coventry Climax ET199 fork lift truck | Coventry Climax ET199 forklift | Coventry Climax ET199 | 1946-1950 | ford_10 | 2700 | 27 | 12 | farm | forklift,open | wiki:Coventry Climax
 > Britain's first production fork lift truck. The mast raises a loaded pallet to warehouse height.
 > Britanya'nın ilk seri üretim forklifti. Direği, yüklü paleti depo rafı yüksekliğine kaldırır.
 > Announced in 1946 with a 4,000 lb lift. The engine shown is a representative ten-horsepower unit.
gb_trailer_farm | Farm tipping trailer | Tarım damperli römorku | Two-wheel farm trailer | 1938-1950 | - | 760 | 0 | 30 | trailers | farm | wiki:Agricultural machinery
 > Two-wheeled wooden trailer for hay, roots and harvested grain.
 > Ot, kök bitki ve hasat edilmiş tahıl için iki tekerlekli ahşap römork.
 > A generic British type, not a single maker's product. Date estimated.
gb_trailer_harvest | Four-wheel harvest trailer | Dört tekerlekli hasat römorku | Four-wheel harvest trailer | 1940-1950 | - | 1150 | 0 | 30 | trailers | farm | wiki:Agricultural machinery
 > Long harvest wagon with hay ladders and a turning front axle.
 > Ot merdivenli ve dönen ön dingilli uzun hasat arabası.
 > A generic British type. Date estimated.
gb_trailer_10cwt | 10-cwt GS trailer | 10-cwt genel hizmet römorku | Trailer, 10-cwt, 2-wheeled, GS | 1941-1950 | - | 460 | 0 | 60 | trailers | cargo,mil | https://www.iwm.org.uk/ Imperial War Museums
 > Small army stores trailer for towing behind jeeps, Tillies and fifteen-hundredweights.
 > Cip, Tilly ve 15-cwt kamyonların çektiği küçük ordu malzeme römorku.
 > Date estimated. The link is the institution's home page.
gb_trailer_water | 180-gallon water trailer | 180 galonluk su römorku | Trailer, 2-wheeled, Water, 180 gallon | 1940-1950 | - | 560 | 0 | 60 | trailers | water,mil | https://www.iwm.org.uk/ Imperial War Museums
 > Water bowser with pump and taps for camps, farms and fire parties.
 > Kamplar, çiftlikler ve yangın ekipleri için pompalı, musluklu su römorku.
 > Date estimated. The link is the institution's home page.
gb_trailer_drawbar | Dropside drawbar trailer | Kapaklı kasalı çekili römork | Four-wheel drawbar trailer | 1936-1950 | - | 2400 | 0 | 60 | trailers | cargo | wiki:Trailer (vehicle)
 > Four-wheeled haulage trailer for Foden and Bedford lorries, with a steered front bogie.
 > Foden ve Bedford kamyonları için ön dingili dönen dört tekerlekli yük römorku.
 > A generic British type. Date estimated.
gb_trailer_box | Removals box trailer | Kapalı kasa nakliye römorku | Four-wheel van trailer | 1936-1950 | - | 2900 | 0 | 60 | trailers | cargo | wiki:Trailer (vehicle)
 > Enclosed drawbar trailer for furniture, parcels and shop goods.
 > Mobilya, koli ve mağaza malları için kapalı çekili römork.
 > A generic British type. Date estimated.
gb_trailer_tank | Fuel tank drawbar trailer | Akaryakıt tankı çekili römork | Four-wheel tank trailer | 1937-1950 | - | 2800 | 0 | 55 | trailers | fuel | wiki:Trailer (vehicle)
 > Bulk fuel trailer. It refuels vehicles parked alongside from its own tank.
 > Dökme yakıt römorku. Yanına park eden araçlara kendi tankından yakıt verir.
 > A generic British type. Date estimated.
gb_trailer_low_loader | Low-loader plant trailer | Alçak yataklı iş makinesi römorku | Drawbar low-loading trailer | 1938-1950 | - | 4200 | 0 | 40 | trailers | plant | wiki:Lowboy (trailer)
 > Heavy low-bed trailer with ramps for tractors, rollers and crated machinery.
 > Traktör, silindir ve sandıklı makineler için rampalı ağır alçak yataklı römork.
 > A generic British type. Date estimated.
gb_trailer_fire_pump | Trailer pump (AFS) | Çekili yangın pompası (AFS) | Trailer fire pump, medium | 1938-1950 | - | 700 | 0 | 60 | trailers | fire | wiki:Auxiliary Fire Service
 > Grey pump towed behind taxis and vans in the Blitz. Switch it on and it puts out nearby fires with its own water.
 > Blitz sırasında taksilerin ve kamyonetlerin çektiği gri pompa. Çalıştırınca kendi suyuyla yakındaki yangınları söndürür.
 > The Auxiliary Fire Service was formed in 1938.
""".strip().splitlines()


def load():
    out, cur = {}, None
    for line in DATA:
        if line.startswith(" > "):
            out[cur]["text"].append(line[3:].strip())
            continue
        f = [c.strip() for c in line.split("|")]
        if len(f) != 12:
            raise SystemExit(f"bad row: {line}")
        id_, en, tr, hist, years, eng, kg, fuel, kmh, tab, role, src = f
        a, b = years.split("-")
        flags = role.split(",")
        cur = id_
        out[id_] = dict(name=(en, tr), hist=hist, years=(int(a), int(b)), engine=eng, kg=int(kg), fuel=int(fuel), kmh=int(kmh),
                        tab=tab, role=flags[0], flags=set(flags[1:]), src=src, text=[],
                        country=next((x[1:] for x in flags if x.startswith("@")), "united_kingdom"),
                        origin=next((x[7:] for x in flags if x.startswith("import=")), None))
    for k, v in out.items():
        if len(v["text"]) != 3:
            raise SystemExit(f"{k}: needs English, Turkish and a note")
    return out
