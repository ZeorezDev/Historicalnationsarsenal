# HNA 0.11.0 | Mürettebat ve taşımacılık

**21 Aralık 2026 · Yerel test sürümü · Hearts of Steel**

[79 saniyelik oyun kaydı](crew/HNA-0.11.0-gameplay.mp4) · [Türkçe panel](crew/naval_crew_panel.png) · [Trol ağı](crew/naval_crew_net.png) · [Kara ve hava taşımacılığı](crew/naval_transport_320.png) · [Seçili test satırları](crew/acceptance.txt)

## 0.12.0 · Sovyet gemileri ve yeni görevler

Sovyet balıkçı gemileri, vapurları ve savaş gemileri aynı K panelini kullanır. Panelde iki yeni koltuk görünür: **makinist** ve **yük görevlisi**. Bu görevler zorunlu değildir. Balıkçılık seferi için kaptan ve en az bir balıkçı yeter. Rıhtım, teknenin yanına bir bloktan yakın olmalıdır. Aksi halde rota "dock" uyarısıyla bekler.

**In English.** Soviet vessels use the same K panel. The engineer and cargo operator posts are optional. Keep the quay within one block of the hull, or the route pauses with a dock warning.

<!-- end of Soviet navy -->

## Kurulum

Minecraft 1.20.1, Java 17 ve Forge 47.4.28 kullanan ayrı bir test profilinde, paketteki üç JAR dosyasını hem istemci hem sunucu tarafındaki mods klasörüne koyun. Önceki HNA sürümlerinin kopyalarını aynı profilde tutmayın. Protokol 10 her iki tarafta eşleşmeli. Canlı dünyaya geçiş doğrulanmadı.

Test ortamında HNC 14.2.1, MTS 23.0.0, Immersive Aircraft 1.4.1, Workers 1.7.9.1 ve 2.1.0, Recruits 1.15.2, OPaC 0.33.0 ve Create 6.0.8 kullanıldı. Pakette üçüncü taraf bağımlılıkları yok. Mevcut HNC kurulumunuzu ve bağımlılıklarını koruyun.

## İlk sefer

1. Yönetme yetkiniz olan duran aracın yakınında **K** tuşuna basın. Aynı boyutta son seçilen araca **Shift+K** ile dönün. Bu işlem uzaktaki bölgeyi yüklemez.
2. Mürettebat sekmesinde önce koltuğu, sonra adayı seçin. Atama yapıp bindirme emri verin. Adaylar 20 blok içinden listelenir. Görev için yüklenmiş yetişkin bir HNC vatandaşı gerekir. Çalışanın iş kaydı ve işveren kimliği, askerin hizmet kaydı ile ulus ve komuta yetkisi sunucuda kontrol edilir.
3. Emirler sekmesinde durak türünü seçip bulunduğunuz noktayı işaretleyin. Yükleme, boşaltma ve liman için en fazla altı blok ötedeki depoya bakın. Önce tek bir varille deneyin. Kilitli kaplar, çift sandıklar ve HNC dükkân sandıkları kabul edilmez. Aracın hemen yanındayken depo durağı aracın konumuna bağlanır.
4. Rota başına en çok 32 durak ekleyin. Ara noktaları açık ve yüklü güzergâhlara yerleştirin. Uçak için düz, uzun ve engellerden arındırılmış bir pist kullanın. Başlatın ve varışta hem kaynak hem hedef envanterini kontrol edin. Tekrarı ve 5–60 saniyelik beklemeyi panelden ayarlayabilirsiniz.
5. Rota engellenirse uyarıyı kontrol edin. Depo doluysa yer açıp devam ettirin. İptal sonrası mürettebat ataması korunur. Görevi bırakmak için araç durduğunda koltuğu boşaltın.

### Binme

**Bindir** emrinden sonra NPC'ler kendi yapay zekalarının önüne geçen bir binme görevine geçer. Aracın gövdesinin çevresinde basılabilir noktalar seçerler. Uzun yolu parçalara bölerler. Meşe kapıları ve çit kapılarını açıp arkalarından kapatırlar; bunu yalnızca emri veren oyuncunun etkileşim izni olan yerlerde yaparlar. Gövdenin yanında küçük engellerin üzerinden zıplarlar, gerekirse yüzerler ve bir taraf tıkalıysa başka taraftan denerler. Demir kapıları açamazlar. Araç hareket ederken binme beklenir. 45 saniye boyunca yürüyerek binemeyen ve araca en fazla 32 blok uzaktaki NPC son çare olarak doğrudan biner. Bu süre `boardingAssistSeconds`, mesafe `boardingAssistRange` ayarıyla değiştirilir; süre 0 yapılırsa doğrudan binme kapanır. HNC iş gücü panelinden duraklatılmış işçiler hareket edemez.

### Haritadan durak

Emirler sekmesindeki **Rotalar** düğmesi HNC haritasını açar. Rota kartının sağındaki tür düğmesiyle durak türünü seçin; trol teknesinde varsayılan tür Av sahasıdır. Ardından haritaya sağ tıklayın. Kart, sonucu yeşil (eklendi) ya da kırmızı (sebep) yazıyla gösterir. Bir rotada yalnızca bir av sahası olabilir ve bu durak rotanın son durağıdır. Yerini değiştirmek için Geri al ile kaldırıp yeniden ekleyin. Bir önceki durağın 4 blok yakınına yeni ara nokta, av sahası veya havalimanı eklenemez. Gemiler için yüklü olmayan uzak noktalar da kabul edilir. Derinlik ve arazi izni, gemi oraya vardığında kontrol edilir. Gemi yalnızca yüklü bölgelerde ilerler; bölge yüklü değilse rota bekler.

## Ticari balıkçılık

**de_trawler** için ilk nokta depoya bağlı bir liman, son nokta limandan yatayda en az 24 blok uzakta bir av sahası olmalı. Rıhtımı teknenin yanaşma sensörünün algılayabileceği konuma kurun. Araya dönüşte de kullanılabilen seyir noktaları ekleyin.

Otomatik seferde kaptan ve en az bir balıkçıyı bindirin. Elle kullanımda kaptan koltuğunu kendinize bırakın, rotayı kendiniz izleyin ve sahada demirleyin. Ağ, yeterli derinlikte ve hareketsizken çalışır. Yakıt rezervi, süre veya ambar sınırı dönüşü tetikler. Av, rıhtımda 27 yuvalı ambardan depoya aktarılır.

Sunucu ayarları dünya içindeki `serverconfig/historical_nations_arsenal-crew-server.toml` dosyasındadır. Varsayılanlar 64 aktif rota, 16 balıkçılık seferi, 5 blok su kontrol yarıçapı ve 5 blok derinliktir. Ağ çevrimi 200 tik, temel şans %75, sefer süresi 2400 tik, sınır 384 balıktır. 64 × 64 blokluk alanlarda av baskısı zamanla azalır. Tam yenilenme süresi en fazla 24.000 tiktir.

Vanilla balık tablosundan çıkan eşyalar biyoma göre elenir. Tropikal balık sıcak ve ılık okyanuslarda kalır, somon bu alanlarda elenir. Soğuk sularda balon balığı elenir. Belediye gıda etiketi çiğ morina, somon, tropikal balık ve pişmiş morina ile somonu kapsar. Balon balığını gıda deposundan ayrı tutun. Etiket, belediyenin balığı fiziksel olarak tükettiğini tek başına kanıtlamaz.

## Test sonuçları

| Deneme | Gözlenen sonuç |
| --- | --- |
| Forge istemcisi, balıkçılık | 8 kontrol geçti. İki Workers çalışanı bindi. Tekne yaklaşık 31 blok ilerledi, ağı açtı, dönüşte yakıt 12.000'den 11.441,6'ya indi. |
| Dolu liman | Varilin 27 yuvası da doluyken üç balık ambarda kaldı. Yer açılıp görev sürdürüldüğünde bir morina ve iki somon varile geçti. Ambarda balık kalmadı. |
| Forge istemcisi, Workers 2.1.0 | 15 kontrol geçti. İki Workers 2.1.0 balıkçısı panelin sunucu tarafındaki görevlendirme işleyicisiyle kaptan ve balıkçı koltuklarına atandı, bindi, ağı açtı, av depoya aktarıldı. [Görüntü](crew/workers2_trawler_net.png) |
| Engelli binme, Workers 2.1.0 | İki işçi gemiden yaklaşık 20 blok uzakta, duvarın arkasından başladı. Kapalı meşe kapıyı açıp geçtiler, kapıyı arkalarından kapattılar ve 105 tikte (yaklaşık 5 saniye) koltuklarına oturdular. Doğrudan binme yardımı testte kapalıydı. Recruits deniz testi (9/9) ile kara ve hava testi (8/8) de geçti. |
| Harita ile av sahası | Yüklü olmayan uzak bir deniz noktası chunk yüklenmeden av sahası olarak eklendi. Kara, limana 24 bloktan yakın nokta ve sığ su açık bir mesajla reddedildi. Harita kartı sonucu yeşil veya kırmızı yazıyla gösteriyor. [Görüntü](crew/map_fishing_ground.png) |
| Forge istemcisi, taşıma | 6 kontrol geçti. Opel Blitz ve Fi 156 ayrı depolardan 13’er elma taşıdı. Kamyon durdu. Uçak Y=60'tan 67,84'e çıktı, Y=60'a indi. Pilotun vatandaş kimliği değişmedi. |
| [Recruits ve S-100](crew/HNA-0.11.0-Recruits.mp4) | 5 kontrol geçti. Yetkisiz atama reddedildi. Komutanın atadığı asker dümene geçti ve Z=0,5’ten Z=29,09’a ilerledi. Aynı vatandaş ve asker kaydı korundu. Terhis durumu girildiğinde yeni emir duraklatıldı. |
| İki eşzamanlı istemci | Ayrı yerel sunucuda dümen ve yolcu istasyonları iki tarafta eşleşti. Yolcunun kumanda girdisi reddedildi. İki örnekte 20 TPS, 3,628 ve 3,043 ms/tik ölçüldü. Bu deneme oyuncu koltuklarını kapsadı. |
| Tamamlanmış sefer | Üç dağıtım JAR’ıyla ayrı Forge sunucusunda iki açılış ve kayıt sonrası açılmış hna_fleet.dat içeriği değişmedi. İki kimlik ve üç balık korundu. |
| Devam eden sefer | Kopyadaki tamamlanmış görev test için yeniden başlatıldı. İlk kapatmada FISH ve bir sefer kayıtlıydı. Yeniden açılınca IDLE ve iki sefer görüldü. Depoda üç morina ve üç somon, ambarda sıfır balık vardı. |
| Derleme | Java 17 ile çevrimdışı Gradle derlemesi ve dağıtım kontrolleri geçti. İngilizce ve Türkçe sözlüklerde 889’ar anahtar var. Türkçe panel oyun içinde görüntülendi. |

Bu testler için farklı dünyalar kullanıldı. İstemci testleri gerçek Workers varlıklarıyla çalıştı. Test kodu HNC iş ve vatandaşlık kayıtlarını, emirleri ve depoları önceden hazırladı. Asker testinde HNC kasaba, ulus, komutan ve asker kayıtları hazırlandı. İlk denemede test verisinde MilitaryClass eksikti. HNC askeri karantinaya aldı ve atamayı reddetti. Kayıt düzeltildikten sonra kontroller geçti. [S-100 görüntüsünde](crew/recruit_s100.png) askerin üst gövdesi köprü çatısının üzerinde kalıyor. Koltuk hizası ayrıca düzeltilmeli. İşe alım ve GUI üzerinden bütün işlemler denenmedi. Balıkçılıkta deneme süresini kısaltmak için çevrim 100 tik, süre 500 tik, temel şans %100 ve sınır 3 olarak ayarlandı. Etkin yeniden başlatma denemesinde yalnızca test alanındaki 12 chunk yüklü tutuldu. Mod normal kullanımda rotayı sürekli yüklemez.

İstemci ve entegre sunucu aynı süreçteyken balıkçılık sonunda ölçülen Java heap kullanımı 1.394 MiB idi. İki oyunculu test ve bu tek bellek örneği yüzlerce NPC için kapasite ölçümü sağlamaz. MTS yerleştirme sırasında istemci tarafında bir varlık fabrikası hatası, HNC ise bazı isteğe bağlı Workers mixin hedeflerinde uyarı kaydetti. Kamyon sürüş ve teslimat kontrollerini tamamladı.

## Kapsam ve kalan işler

- Mürettebat ve rota durumu dünya verisindeki `data/hna_fleet.dat` dosyasında saklanır. Gemi ambarı, MTS depolama bölümü ve uçağın eşya yuvaları ayrı gerçek envanterlerdir. Yük ve ücretler için son 12 işlem kimliği saklanır. Farklı modların verileri arasında ani süreç çökmesine dayanıklı, tek adımlı kayıt garantisi yoktur.
- Gemi yolcusu için HNC üzerinden 0–50 tutarında bilet tanımlanabilir. Özel işletmede ödeme araç sahibine gider. Belediye ve devlet kasası işlemleri ilgili kasabanın veya ulusun üyeleriyle sınırlıdır. Ücretli otobüs ve uçak hatları, yabancı yolcu ödemesi ve otomatik aktarma tamamlanmadı.
- Rota ekranı bir durak şeması sunar. Tam HNC harita düzenleyicisi, engel etrafından yeniden rota hesaplama, uzun mesafeli uçuş ve bütün model sınıfları için güvenilir otonom sürüş doğrulanmadı. Otomatik muharebe davranışı yok.
- Elle balıkçılık, sıcak ve soğuk biyomların dağılımı, av sahasının zamanla yenilenmesi, belediye tüketimi ve ticaret zinciri, yetkili ve yetkisiz iki ulusla canlı parsel erişimi, ani çökme, araç imhası ve yüksek eşzamanlılık için test gerekiyor.
- **Sonraki uygulama adımı** iki farklı HNC kasabasından oyuncuyla çalışan bir feribot senaryosu kurmak. İlk oyuncu bilet alırken ikinci oyuncunun rota değiştirme ve depoya erişme isteğini sınayın. Aynı anda boş koltuğu, yolcu bakiyesini, kasa bakiyesini ve işlem kimliğini kaydedin. Ardından ücretli karayolu ve havayolu için aynı kontrolleri ilgili motorun koltuk giriş noktasına bağlayın.

## Reproducing the local QA runs

Use the existing D-drive cache, the disposable flat-world metadata, MTS test config and the project’s local mod dependencies. The scripts expect Windows, Java 17 and Python. Supply the local 0.8.5 Mixin processor path through the PowerShell variable `$proc`. Build release files without QA properties. Each client run requires an unused alphanumeric folder suffix. Restart tests copy only the disposable sea world and use loopback port 25853.

```powershell
.\gradlew.bat --offline "-PhnaMixinProcessor=$proc" build
.\gradlew.bat --offline "-PhnaMixinProcessor=$proc" -PhnaCorePreview -PhnaWorkers -PhnaRecruits -PhnaNavalTest -PhnaNavalPhase=11 -PhnaCrewTransport -I tools/crew-launch.gradle -x downloadAssets runClient
python tools/crew_trial.py sea seacheck1
python tools/crew_trial.py transport roadcheck1
python tools/crew_trial.py recruit navycheck1
python tools/crew_restart.py seacheck1
python tools/crew_restart.py seacheck1 active
```

The launch descriptor contains local paths. Keep it out of distribution. Rebuild without test flags before distributing. Dedicated restart checks used the packaged JARs. The earlier two-player station test used the development harness. No production world, automatic Earth map download, remote deployment or Soviet expansion was involved.

For the station test, use the phase 6 descriptor from tools/naval-mp.gradle. Run `python tools/naval_multiplayer.py --crew stage` after the test compile and `python tools/naval_multiplayer.py --crew` after a normal build. This selects the v0.11.0 test directories and port 25851.

