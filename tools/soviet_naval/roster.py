"""Soviet fleet register (0.12.0 Phase V): names, origin, service window, descriptions, references. Single source for the
catalogue, the translations, the recipes and the documentation.   python -X utf8 tools/soviet_naval/roster.py  (writes everything)

origin: domestic | imported (bought or built abroad) | leased (loan, Lend-Lease) | transferred (war reparation) | converted | unfinished
"""
W = 'https://en.wikipedia.org/wiki/'
GENERAL = ('Fishing_vessel', 'Seine_fishing', 'Tugboat', 'Barge', 'Baltic_Shipyard', 'EPRON', 'Moscow_Canal')   # context for the type, not a page about the ship
R = {}


def ship(id, en, tr, name, origin, until, ref, about_en, about_tr, tab, country=None, more=None):
    refs = [dict(title=en + (' (general context)' if ref in GENERAL else ''), url=ref if ref.startswith('http') else W + ref)]
    if more: refs.append(dict(title=en, url=more if more.startswith('http') else W + more))
    R['su_' + id] = dict(en=en, tr=tr, name=name, origin=origin, until=until, refs=refs, about=(about_en, about_tr), tab=tab, country=country)


K, D, S, C, F, X = 'capital', 'destroyers', 'submarines', 'civilian', 'fishing', 'experimental'
# --- battleships
ship('marat', 'Battleship Marat', 'Marat muharebe gemisi', 'Марат (Петропавловск)', 'domestic', '1941', 'Russian_battleship_Petropavlovsk_(1911)', 'Gangut-class battleship modernised with a clipped, swept-back fore funnel. Sank in shallow water at Kronstadt in September 1941.', 'Gangut sınıfı; ön bacası geriye kıvrık olarak yenilendi. Eylül 1941\'de Kronştadt\'ta sığ suda battı.', K)
ship('oktyabrskaya_revolyutsiya', 'Battleship Oktyabrskaya Revolyutsiya', 'Oktyabrskaya Revolyutsiya muharebe gemisi', 'Октябрьская Революция (Гангут)', 'domestic', '1950', 'Russian_battleship_Gangut_(1911)', 'Baltic Fleet battleship, launched as Gangut. Served at Leningrad through the siege, here in wartime camouflage.', 'Gangut adıyla denize indirilen Baltık Filosu gemisi. Kuşatma boyunca Leningrad\'da kaldı; savaş kamuflajıyla.', K)
ship('parizhskaya_kommuna', 'Battleship Parizhskaya Kommuna (Sevastopol)', 'Parizhskaya Kommuna (Sevastopol) muharebe gemisi', 'Парижская Коммуна (Севастополь)', 'domestic', '1950', 'Russian_battleship_Sevastopol_(1911)', 'Black Sea Fleet battleship with anti-torpedo bulges. Took back the name Sevastopol in 1943.', 'Karadeniz Filosu\'nun torpido şişkinlikli muharebe gemisi. 1943\'te yeniden Sevastopol adını aldı.', K)
ship('arkhangelsk', 'Battleship Arkhangelsk', 'Arkhangelsk muharebe gemisi', 'Архангельск (HMS Royal Sovereign)', 'leased', '1949', 'HMS_Royal_Sovereign_(05)', 'British HMS Royal Sovereign, lent to the Northern Fleet in 1944 and returned in 1949.', 'İngiliz HMS Royal Sovereign; 1944\'te Kuzey Filosu\'na ödünç verildi, 1949\'da geri döndü.', K, 'united_kingdom')
ship('sovetsky_soyuz', 'Project 23 Sovetsky Soyuz (alternate history)', 'Proje 23 Sovetsky Soyuz (alternatif tarih)', 'Советский Союз, проект 23', 'unfinished', '1950', 'Sovetsky_Soyuz-class_battleship', 'Laid down in 1938, never launched and scrapped on the slip. This completed ship is alternate history.', '1938\'de kızağa kondu, hiç denize indirilmeden söküldü. Tamamlanmış bu gemi alternatif tarihtir.', X)
ship('kronshtadt', 'Project 69 Kronshtadt (alternate history)', 'Proje 69 Kronshtadt (alternatif tarih)', 'Кронштадт, проект 69', 'unfinished', '1950', 'Kronshtadt-class_battlecruiser', 'Battlecruiser laid down in 1939 and never completed. This completed ship is alternate history.', '1939\'da kızağa konan, hiç tamamlanmayan muharebe kruvazörü. Bu gemi alternatif tarihtir.', X)
# --- cruisers
kir = 'Kirov-class_cruiser'
ship('kirov', 'Cruiser Kirov (Project 26)', 'Kirov kruvazörü (Proje 26)', 'Киров, проект 26', 'domestic', '1950', kir, 'First large warship designed and built in the Soviet Union; tripod foremast and a catapult between the funnels.', 'Sovyetler Birliği\'nde tasarlanıp yapılan ilk büyük savaş gemisi; dört ayaklı ön direk, bacalar arasında mancınık.', K)
ship('voroshilov', 'Cruiser Voroshilov (Project 26)', 'Voroshilov kruvazörü (Proje 26)', 'Ворошилов, проект 26', 'domestic', '1950', kir, 'Kirov\'s Black Sea sister, completed at Nikolayev in 1940; shown in camouflage.', 'Kirov\'un Karadeniz\'deki kardeşi; 1940\'ta Nikolayev\'de tamamlandı, kamuflajlı.', K)
ship('maxim_gorky', 'Cruiser Maxim Gorky (Project 26bis)', 'Maxim Gorky kruvazörü (Proje 26bis)', 'Максим Горький, проект 26-бис', 'domestic', '1950', kir, 'Improved Kirov with a solid tower bridge. Lost her bow to a mine in 1941 and was repaired.', 'Masif kule köprülü geliştirilmiş Kirov. 1941\'de mayında pruvasını kaybetti, onarıldı.', K)
ship('molotov', 'Cruiser Molotov (Project 26bis)', 'Molotov kruvazörü (Proje 26bis)', 'Молотов, проект 26-бис', 'domestic', '1950', kir, 'Black Sea Fleet cruiser of 1941, the first Soviet ship with an air-search radar.', '1941 tarihli Karadeniz kruvazörü; hava arama radarı taşıyan ilk Sovyet gemisi.', K)
ship('kalinin', 'Cruiser Kalinin (Project 26bis2)', 'Kalinin kruvazörü (Proje 26bis2)', 'Калинин, проект 26-бис-2', 'domestic', '1950', kir, 'Pacific Fleet cruiser assembled at Komsomolsk-on-Amur, completed at the end of 1942.', 'Komsomolsk-na-Amure\'de monte edilen Pasifik Filosu kruvazörü; 1942 sonunda tamamlandı.', K)
ship('kaganovich', 'Cruiser Kaganovich (Project 26bis2)', 'Kaganovich kruvazörü (Proje 26bis2)', 'Каганович, проект 26-бис-2', 'domestic', '1950', kir, 'Second Pacific sister, in service from 1944, with a heavier light anti-aircraft fit.', 'İkinci Pasifik gemisi; 1944\'ten itibaren hizmette, daha güçlü hafif uçaksavar donanımıyla.', K)
ship('krasny_kavkaz', 'Cruiser Krasny Kavkaz', 'Krasny Kavkaz kruvazörü', 'Красный Кавказ', 'domestic', '1947', 'Soviet_cruiser_Krasny_Kavkaz', 'Imperial hull completed to a new design in 1932: four single turrets and two funnels.', 'Çarlık döneminden kalan tekne, 1932\'de yeni tasarımla tamamlandı: dört tekli taret, iki baca.', K)
ship('krasny_krym', 'Cruiser Krasny Krym', 'Krasny Krym kruvazörü', 'Красный Крым (Светлана)', 'domestic', '1950', 'Soviet_cruiser_Krasny_Krym', 'Svetlana-class cruiser with three upright funnels and shielded guns along the sides.', 'Svetlana sınıfı; üç dik baca ve bordalar boyunca kalkanlı toplar.', K)
ship('chervona_ukraina', 'Cruiser Chervona Ukraina', 'Chervona Ukraina kruvazörü', 'Червона Украина', 'domestic', '1941', 'Soviet_cruiser_Chervona_Ukraina', 'Black Sea flagship of the 1930s, lost at Sevastopol in November 1941.', '1930\'ların Karadeniz sancak gemisi; Kasım 1941\'de Sivastopol\'da battı.', K)
ship('admiral_makarov', 'Cruiser Admiral Makarov', 'Admiral Makarov kruvazörü', 'Адмирал Макаров (Nürnberg)', 'transferred', '1950', 'German_cruiser_N%C3%BCrnberg', 'German Nürnberg, handed over as war reparation in January 1946.', 'Alman Nürnberg; Ocak 1946\'da savaş tazminatı olarak devredildi.', K, 'germany')
# --- destroyers and leaders
ship('novik', 'Novik-class destroyer', 'Novik sınıfı muhrip', 'Эсминец типа «Новик»', 'domestic', '1950', 'Russian_destroyer_Novik_(1911)', 'Pre-revolutionary destroyers that still served in every fleet in 1941; four slim funnels.', 'Devrim öncesinden kalan, 1941\'de hâlâ bütün filolarda görev yapan muhripler; dört ince baca.', D)
ship('leningrad', 'Destroyer leader Leningrad (Project 1)', 'Leningrad muhrip lideri (Proje 1)', 'Ленинград, проект 1', 'domestic', '1950', 'Leningrad-class_destroyer', 'First Soviet flotilla leader, five single guns and two upright funnels.', 'İlk Sovyet filotilla lideri; beş tekli top ve iki dik baca.', D)
ship('minsk', 'Destroyer leader Minsk (Project 38)', 'Minsk muhrip lideri (Proje 38)', 'Минск, проект 38', 'domestic', '1950', 'Leningrad-class_destroyer', 'Second leader series; sunk at Kronstadt in 1941, raised and returned to service.', 'İkinci lider serisi; 1941\'de Kronştadt\'ta battı, çıkarılıp yeniden hizmete girdi.', D)
ship('tashkent', 'Destroyer leader Tashkent', 'Tashkent muhrip lideri', 'Ташкент', 'imported', '1942', 'Tashkent-class_destroyer', 'Built at Livorno in Italy, the "Blue Cruiser" of the Black Sea and the lifeline of Sevastopol in 1942.', 'İtalya\'da Livorno\'da yapıldı; Karadeniz\'in "Mavi Kruvazör"ü, 1942\'de Sivastopol\'un can damarı.', D, 'italy')
ship('gnevny', 'Gnevny-class destroyer (Project 7)', 'Gnevny sınıfı muhrip (Proje 7)', 'Гневный, проект 7', 'domestic', '1950', 'Gnevny-class_destroyer', 'Standard pre-war fleet destroyer with a single wide funnel.', 'Tek geniş bacalı, savaş öncesinin standart filo muhribi.', D)
ship('storozhevoy', 'Storozhevoy-class destroyer (Project 7U)', 'Storozhevoy sınıfı muhrip (Proje 7U)', 'Сторожевой, проект 7-У', 'domestic', '1950', 'Storozhevoy-class_destroyer', 'Project 7 rebuilt with separated machinery spaces, hence two funnels.', 'Makine daireleri ayrılarak yeniden tasarlanan Proje 7; bu yüzden iki bacalı.', D)
ship('ognevoy', 'Ognevoy-class destroyer (Project 30)', 'Ognevoy sınıfı muhrip (Proje 30)', 'Огневой, проект 30', 'domestic', '1950', 'Ognevoy-class_destroyer', 'Twin closed mounts; only the lead ship was finished during the war, in 1945.', 'İkiz kapalı taretler; savaş sırasında yalnızca ilk gemi, 1945\'te tamamlandı.', D)
ship('skoryy', 'Skoryy-class destroyer (Project 30bis)', 'Skoryy sınıfı muhrip (Proje 30bis)', 'Скорый, проект 30-бис', 'domestic', '1950', 'Skoryy-class_destroyer', 'Large post-war series with a welded hull; first ships in service at the end of 1949.', 'Kaynaklı tekneli büyük savaş sonrası seri; ilk gemiler 1949 sonunda hizmete girdi.', D)
# --- small combatants, river forces, auxiliaries
ship('uragan', 'Uragan-class patrol ship', 'Uragan sınıfı karakol gemisi', 'Ураган, проект 2', 'domestic', '1950', 'Uragan-class_guard_ship', 'First warships built after the revolution, known as the "Bad Weather Flotilla".', 'Devrimden sonra yapılan ilk savaş gemileri; "Kötü Hava Filotillası" diye anılırdı.', D)
ship('g5', 'G-5 torpedo cutter', 'G-5 hücumbotu', 'Г-5', 'domestic', '1950', 'G-5-class_motor_torpedo_boat', 'Tupolev\'s duralumin stepped-hull boat that carried its torpedoes in open stern troughs.', 'Tupolev\'in duralümin, kademeli tekneli botu; torpidoları kıçtaki açık oluklarda taşırdı.', D)
ship('d3', 'D-3 torpedo cutter', 'D-3 hücumbotu', 'Д-3', 'domestic', '1950', 'http://www.wio.ru/fleet/ww2torpb.htm', 'Wooden seagoing boat with side-launched torpedoes, better suited to the Northern Fleet than the G-5.', 'Yandan torpido bırakan ahşap açık deniz botu; Kuzey Filosu\'na G-5\'ten daha uygundu.', D)
ship('mo4', 'MO-4 submarine chaser', 'MO-4 denizaltı avcı botu', 'МО-4', 'domestic', '1950', 'MO-class_small_guard_ship', 'Wooden "sea hunter" of the border guard and the fleets: escort, rescue and landings.', 'Sınır muhafızlarının ve filoların ahşap "deniz avcısı": refakat, kurtarma ve çıkarma.', D)
ship('fugas', 'Fugas-class minesweeper', 'Fugas sınıfı mayın tarama gemisi', 'Фугас, проект 3/53', 'domestic', '1950', 'Fugas-class_minesweeper', 'Standard fleet minesweeper with sweep winches and paravanes on the quarterdeck.', 'Kıç güvertesinde tarama vinçleri ve paravanlar taşıyan standart filo mayın tarayıcısı.', D)
ship('pr122', 'Project 122 large submarine chaser', 'Proje 122 büyük denizaltı avcısı', 'Артиллерист, проект 122', 'domestic', '1950', 'http://russianships.info/eng/warships/project_122a.htm', 'Steel submarine chaser; the lead boat Artillerist joined the fleet in November 1941.', 'Çelik denizaltı avcısı; ilk gemi Artillerist Kasım 1941\'de filoya katıldı.', D)
ship('bka1124', 'Project 1124 armoured river boat', 'Proje 1124 zırhlı nehir botu', 'БКА пр. 1124', 'domestic', '1950', 'http://wio.ru/fleet/ww2armorb.htm', 'Large river patrol boat with two tank turrets, used on the Volga, Danube and Amur.', 'İki tank taretli büyük nehir karakol botu; Volga, Tuna ve Amur\'da kullanıldı.', D)
ship('bka1125', 'Project 1125 armoured river boat', 'Proje 1125 zırhlı nehir botu', 'БКА пр. 1125', 'domestic', '1950', 'http://wio.ru/fleet/ww2armorb.htm', 'Smaller single-turret river boat for shallow water.', 'Sığ sular için tek taretli küçük nehir botu.', D)
ship('zheleznyakov', 'River monitor Zheleznyakov', 'Zheleznyakov nehir monitörü', 'Железняков, проект СБ-37', 'domestic', '1950', 'Soviet_monitor_Zhelezniakov', 'Dnieper and Danube monitor commissioned in October 1936; preserved in Kyiv.', 'Ekim 1936\'da hizmete giren Dinyeper ve Tuna monitörü; Kiev\'de korunuyor.', D)
ship('marti', 'Minelayer Marti', 'Marti mayın gemisi', 'Марти (Штандарт)', 'converted', '1950', 'Russian_yacht_Standart', 'The Danish-built imperial yacht Shtandart, converted into a minelayer at Leningrad in 1936.', 'Danimarka yapımı çar yatı Ştandart; 1936\'da Leningrad\'da mayın gemisine dönüştürüldü.', D)
ship('kommuna', 'Salvage ship Kommuna', 'Kommuna kurtarma gemisi', 'Коммуна (Волхов)', 'domestic', '1950', 'Russian_rescue_ship_Kommuna', 'Submarine-salvage catamaran of 1915 with four lifting arches; naval auxiliary and rescue vessel.', '1915 yapımı, dört kaldırma kemerli denizaltı kurtarma katamaranı; yardımcı donanma gemisi.', C)
# --- submarines
ship('dekabrist', 'D-class submarine Dekabrist', 'D sınıfı denizaltı Dekabrist', 'Декабрист, серия I', 'domestic', '1950', 'Dekabrist-class_submarine', 'First Soviet submarine class, riveted and roomy, with a gun on each side of the tower.', 'İlk Sovyet denizaltı sınıfı; perçinli, geniş, kulenin önünde ve arkasında birer top.', S)
ship('leninets', 'L-class submarine Leninets', 'L sınıfı denizaltı Leninets', 'Ленинец, серия II', 'domestic', '1950', 'Leninets-class_submarine', 'Minelaying submarines that also carried torpedoes; broad saddle tanks.', 'Torpido da taşıyan mayın döşeme denizaltıları; geniş eyer tankları.', S)
ship('shchuka', 'Shch-class submarine Shchuka', 'Shch sınıfı denizaltı Shchuka', 'Щука, серия X', 'domestic', '1950', 'Shchuka-class_submarine', 'Medium coastal boat built in greater numbers than any other pre-war class.', 'Savaş öncesinin en çok yapılan orta boy kıyı denizaltısı.', S)
ship('srednyaya', 'S-class submarine Srednyaya', 'S sınıfı denizaltı Srednyaya', 'Средняя, серия IX', 'domestic', '1950', 'Soviet_S-class_submarine', 'Fast medium boat developed with a German design office; the most successful Soviet class.', 'Bir Alman tasarım bürosuyla geliştirilen hızlı orta boy denizaltı; en başarılı Sovyet sınıfı.', S)
ship('malyutka', 'M-class submarine Malyutka', 'M sınıfı denizaltı Malyutka', 'Малютка, серия XII', 'domestic', '1950', 'Soviet_M-class_submarine', 'Small boat that could be moved between fleets by railway.', 'Filolar arasında demiryoluyla taşınabilen küçük denizaltı.', S)
ship('kreyser', 'K-class submarine Kreyserskaya', 'K sınıfı denizaltı Kreyserskaya', 'Крейсерская, серия XIV', 'domestic', '1950', 'Soviet_K-class_submarine', 'Large ocean-going cruiser submarine, the fastest Soviet boat on the surface.', 'Büyük okyanus kruvazör denizaltısı; su üstünde en hızlı Sovyet denizaltısı.', S)
ship('pravda', 'P-class submarine Pravda', 'P sınıfı denizaltı Pravda', 'Правда, серия IV', 'domestic', '1950', 'Pravda-class_submarine', 'Three large fleet submarines meant to work with surface ships; mostly used for training and transport.', 'Yüzey gemileriyle çalışması düşünülen üç büyük denizaltı; daha çok eğitim ve taşımada kullanıldı.', S)
# --- fishing
ship('motobot', 'Fishing motor boat', 'Motorlu balıkçı teknesi', 'Рыболовный мотобот', 'domestic', '1950', 'Fishing_vessel', 'Small wooden collective-farm boat for inshore fishing. A representative type, not one named vessel.', 'Kıyı balıkçılığı için küçük ahşap kolhoz teknesi. Tek bir gemi değil, dönemin temsilî tipi.', F)
ship('seiner', 'Black Sea seiner', 'Karadeniz gırgır teknesi', 'Черноморский сейнер', 'domestic', '1950', 'Seine_fishing', 'Wooden seiner of the Black Sea and Azov fisheries. A representative type, not one named vessel.', 'Karadeniz ve Azak balıkçılığının ahşap gırgır teknesi. Temsilî tip, belirli bir gemi değil.', F)
ship('trawler_rt', 'RT steam trawler', 'RT buharlı trol gemisi', 'Рыболовный траулер РТ', 'domestic', '1950', 'Soviet_patrol_boat_Tuman', 'Barents Sea trawler from Murmansk; many, such as Tuman, became patrol ships in 1941.', 'Murmansk\'ın Barents Denizi trol gemisi; Tuman gibi birçoğu 1941\'de karakol gemisi oldu.', F)
# --- harbour, river, rescue
ship('harbour_tug', 'Steam harbour tug', 'Buharlı liman römorkörü', 'Портовый буксир', 'domestic', '1950', 'Tugboat', 'Single-screw port tug with a tall funnel. A representative type, not one named vessel.', 'Uzun bacalı, tek pervaneli liman römorkörü. Temsilî tip, belirli bir gemi değil.', C)
ship('epron_rescue', 'EPRON rescue tug', 'EPRON kurtarma römorkörü', 'Спасательный буксир ЭПРОН', 'domestic', '1950', 'EPRON', 'Seagoing rescue tug of EPRON, the state underwater-salvage service, with a boom and fire monitor.', 'Devlet su altı kurtarma teşkilatı EPRON\'un açık deniz römorkörü; bumbalı ve yangın topu var.', C)
ship('moskvitch', 'River ferry Moskvitch', 'Moskvitch nehir vapuru', 'Москвич, проект 544', 'domestic', '1950', 'Moskvitch-class_motorship', 'Post-war river tram of Moscow and many other cities.', 'Moskova\'nın ve pek çok kentin savaş sonrası nehir tramvayı.', C)
ship('moscow_canal', 'Moscow Canal motor ship', 'Moskova Kanalı yolcu gemisi', 'Иосиф Сталин, теплоход канала Москва–Волга', 'domestic', '1950', 'Moscow_Canal', 'White two-deck passenger motor ship built at Krasnoye Sormovo for the canal opening of 1937.', '1937\'de kanalın açılışı için Krasnoye Sormovo\'da yapılan iki katlı beyaz yolcu gemisi.', C)
ship('river_barge', 'Self-propelled river barge', 'Kendi yürür nehir mavnası', 'Самоходная баржа', 'domestic', '1950', 'Barge', 'Shallow-draught cargo barge for the Volga system. A representative type, not one named vessel.', 'Volga havzası için az su çeken yük mavnası. Temsilî tip, belirli bir gemi değil.', C)
# --- seagoing merchant ships
ship('lesovoz', 'Timber carrier Tovarishch Krasin', 'Tovarishch Krasin kereste gemisi', 'Лесовоз «Товарищ Красин»', 'domestic', '1950', 'Baltic_Shipyard', 'One of the first merchant ships built after the revolution, carrying timber on deck from the north.', 'Devrimden sonra yapılan ilk ticaret gemilerinden; kuzeyden güvertede kereste taşırdı.', C)
ship('liberty', 'Liberty ship (Lend-Lease)', 'Liberty gemisi (Ödünç Verme-Kiralama)', 'Пароход типа «Либерти»', 'leased', '1950', 'Liberty_ship', 'American-built war freighter, leased to the Soviet Union from 1943 for the Pacific route.', 'ABD yapımı savaş yük gemisi; 1943\'ten itibaren Pasifik hattı için kiralandı.', C, 'united_states', 'https://www.themoscowtimes.com/archive/odessa-last-breath-of-soviet-liberty')
ship('sovetskaya_neft', 'Tanker Sovetskaya Neft', 'Sovetskaya Neft tankeri', 'Советская нефть', 'imported', '1950', 'https://www.cia.gov/readingroom/node/1537913', 'French-built tanker of 1929 on the Black Sea run, torpedoed twice and repaired.', '1929 Fransız yapımı Karadeniz tankeri; iki kez torpillendi ve onarıldı.', C, 'france')
ship('kooperatsiya', 'Passenger ship Kooperatsiya', 'Kooperatsiya yolcu gemisi', 'Кооперация', 'domestic', '1950', 'Baltic_Shipyard', 'Leningrad-built cargo and passenger ship on the London line from 1929.', 'Leningrad yapımı yük ve yolcu gemisi; 1929\'dan itibaren Londra hattında.', C)
ship('krim', 'Cargo liner Krim', 'Krim yük ve yolcu gemisi', 'Крым', 'imported', '1950', 'Krim-class_cargo_liner', 'Lead ship of the Black Sea express line, built at Kiel in Germany in 1928; the only survivor of six.', 'Karadeniz ekspres hattının ilk gemisi; 1928\'de Almanya\'da Kiel\'de yapıldı, altı gemiden tek kurtulan.', C, 'germany')
ship('abkhaziya', 'Cargo liner Abkhaziya', 'Abkhaziya yük ve yolcu gemisi', 'Абхазия', 'domestic', '1942', 'Krim-class_cargo_liner', 'Leningrad-built sister of Krim, used as a hospital and transport ship and lost at Sevastopol in 1942.', 'Krim\'in Leningrad yapımı kardeşi; hastane ve nakliye gemisi oldu, 1942\'de Sivastopol\'da battı.', C)
ship('iosif_stalin', 'Passenger ship Iosif Stalin', 'Iosif Stalin yolcu gemisi', 'Иосиф Сталин, турбоэлектроход', 'imported', '1941', 'Iosif_Stalin-class_passenger_ship', 'Turbo-electric liner built in Amsterdam and delivered in 1940; lost evacuating Hanko in December 1941.', 'Amsterdam\'da yapılıp 1940\'ta teslim edilen turbo-elektrikli yolcu gemisi; Aralık 1941\'de Hanko tahliyesinde kaybedildi.', C, 'netherlands')
# --- icebreakers
sib = 'Sibir_(1937_icebreaker)'
ship('ib_stalin', 'Icebreaker Iosif Stalin (Project 51)', 'Iosif Stalin buzkıranı (Proje 51)', 'И. Сталин, проект 51', 'domestic', '1950', sib, 'First large Soviet-built icebreaker, Leningrad 1938, with a KOR-1 scout seaplane aft. Opens thick ice.', 'Sovyet yapımı ilk büyük buzkıran, Leningrad 1938; kıçta KOR-1 keşif uçağı. Kalın buzu kırar.', C)
ship('ib_kaganovich', 'Icebreaker Lazar Kaganovich (Project 51)', 'Lazar Kaganovich buzkıranı (Proje 51)', 'Л. Каганович, проект 51', 'domestic', '1950', sib, 'Nikolayev-built sister of 1939, used on the eastern sector of the Northern Sea Route. Opens thick ice.', '1939 Nikolayev yapımı kardeş gemi; Kuzey Deniz Yolu\'nun doğusunda çalıştı. Kalın buzu kırar.', C)
ship('ib_mikoyan', 'Icebreaker Anastas Mikoyan (Project 51)', 'Anastas Mikoyan buzkıranı (Proje 51)', 'А. Микоян, проект 51', 'domestic', '1950', sib, 'Completed in 1941 and sent round the world from the Black Sea to the Arctic. Opens thick ice.', '1941\'de tamamlandı ve Karadeniz\'den Arktik\'e dünyanın çevresini dolaştı. Kalın buzu kırar.', C)
ship('ib_lenin', 'Icebreaker Lenin (1917)', 'Lenin buzkıranı (1917)', 'Ленин (Св. Александр Невский)', 'imported', '1950', 'Lenin_(1916_icebreaker)', 'Built by Armstrong Whitworth in Britain; veteran of the Kara Sea convoys. Opens thinner ice than Project 51.', 'İngiltere\'de Armstrong Whitworth yapımı; Kara Denizi konvoylarının emektarı. Proje 51\'den ince buz kırar.', C, 'united_kingdom')

NOTE = {'domestic': 'Scenario production window. Designs older than 1936 begin at scenario start.', 'imported': 'Built abroad and bought; no automatic domestic production right.',
        'leased': 'On loan from an ally; no automatic domestic production right.', 'transferred': 'War reparation; no automatic domestic production right.',
        'converted': 'Foreign hull rebuilt in a Soviet yard; the kit represents the Soviet conversion.', 'unfinished': 'Never completed historically. Alternate-history, creative-only content.'}
BASES = ['polished_andesite', 'polished_diorite', 'polished_granite', 'deepslate_tiles']
FIT = ['propeller', 'steam_engine', 'fluid_tank', 'precision_mechanism', 'mechanical_arm', 'gearbox', 'brass_sheet', 'sturdy_sheet', 'iron_sheet', 'copper_sheet', 'cogwheel', 'shaft', 'electron_tube']


def recipes():
    ids = [i for i, r in R.items() if r['origin'] in ('domestic', 'converted')]
    return {i: (BASES[k // len(FIT)], FIT[k % len(FIT)]) for k, i in enumerate(ids)}


def main():
    import json
    from pathlib import Path
    root = Path(__file__).resolve().parents[2]; res = root / 'src/main/resources'
    hulls = {h['id']: h for h in json.loads((res / 'hna/naval/hulls.json').read_text(encoding='utf8'))['hulls']}
    soviet = [i for i in hulls if i.startswith('su_')]
    assert set(soviet) == set(R), set(soviet) ^ set(R)
    items, rec = [], recipes()
    for i, r in R.items():
        h, y, end = hulls[i], hulls[i]['year'], int(r['until'])
        periods = [p for p, a, b in (('prewar', 1936, 1941), ('wartime', 1941, 1945), ('postwar', 1945, 1950)) if y <= b and end >= a]
        if y == 1941: periods = [p for p in periods if p != 'prewar' or i == 'su_molotov']
        if y == 1945: periods = ['wartime', 'postwar']
        intro = {'su_molotov': '1941-06', 'su_pr122': '1941-11', 'su_ib_mikoyan': '1941-08'}.get(i, str(y))
        g = dict(sector='TRANSPORT' if h['category'] == 'civilian' else 'MILITARY', subtab=r['tab'], origin=r['origin'],
                 production_status='prototype' if r['origin'] == 'unfinished' else 'postwar' if y > 1945 else 'production')
        if r['country']: g.update(imported=True, origin_country=r['country'])
        kit = i + '_kit'
        items.append(dict(id=kit, country='soviet_union', category='naval_vehicle', behavior='naval', historical_name=r['name'],
                          availability=dict(introduced=intro, periods=periods, note=NOTE[r['origin']]) | ({} if r['until'] == '1950' else dict(retired=r['until'])),
                          gameplay=g, integrations=['hnc_calendar'], references=r['refs'],
                          model=dict(model=f'models/item/{kit}.json', texture=f'textures/item/{kit}.png', blockbench=f'art/blockbench/naval/{i}.bbmodel')))
    dump = lambda p, d: p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + '\n', encoding='utf8', newline='\n')
    dump(res / 'hna/content/soviet_union/naval.json', dict(items=items))
    led = json.loads((res / 'hna/id_ledger.json').read_text(encoding='utf8'))
    led['ids'] += [x['id'] for x in items if x['id'] not in led['ids']]; dump(res / 'hna/id_ledger.json', led)
    plan = root / 'src/main/java/dev/zeorez/historicalnationsarsenal/industry/ProductionPlan.java'
    s = plan.read_text(encoding='utf8'); a, z = '        // --- Soviet fleet (tools/soviet_naval/roster.py)\n', '        // --- end of Soviet fleet\n'
    block = a + ''.join(f'        register("minecraft:{b}", "create:{f}", "{i}_kit", "{"TRANSPORT" if hulls[i]["category"] == "civilian" else "MILITARY"}");\n' for i, (b, f) in rec.items()) + z
    s = s[:s.index(a)] + block + s[s.index(z) + len(z):] if a in s else s.replace('        ALL = List.copyOf(BY_PAIR.values());', block + '        ALL = List.copyOf(BY_PAIR.values());')
    import re
    s = re.sub(r'EXPECTED = \d+;', f'EXPECTED = {400 + len(rec)};', s); plan.write_text(s, encoding='utf8', newline='\n')
    text = {k: tuple(v) for k, v in json.loads(Path(__file__).with_name('lang.json').read_text(encoding='utf8')).items()}
    for i, r in R.items(): text['vessel.historical_nations_arsenal.' + i] = text[f'item.historical_nations_arsenal.{i}_kit'] = (r['en'], r['tr']); text[f'item.historical_nations_arsenal.{i}_kit.desc'] = r['about']
    for n, l in enumerate(('en_us', 'tr_tr')):
        p = res / f'assets/historical_nations_arsenal/lang/{l}.json'; d = json.loads(p.read_text(encoding='utf8'))
        d.update({k: v[n] for k, v in text.items()}); dump(p, d)
    print(len(items), 'kits,', len(rec), 'recipes')


if __name__ == '__main__': main()
