# HNA 0.10.0 · Alman deniz filosu

[Oyun kaydı](naval/HNA-0.10.0-Z1.mp4) · [32 gemi ve görselleri](../MODEL_INVENTORY.md) · [Üretim tablosu](../CONTENT_CATALOG.md) · [Tarihsel kapsam](../HISTORICAL_REFERENCES.md)

## 0.12.0 · Sovyet donanması ve ticaret filosu

Yaratıcı envanterde altı yeni sekme var: Zırhlılar ve Kruvazörler, Muhripler ve Karakol Gemileri, Denizaltılar, Sivil Gemiler, Balıkçı Gemileri, Deneysel Projeler. Takımı seçin, derin suya bakıp sağ tıklayın. Kumandalar, rıhtım ve tersane adımları Alman gemileriyle aynıdır. [Galeri](soviet/naval/gallery.jpg) · [İç mekânlar](soviet/naval/interiors.jpg) · [Tam liste](../CONTENT_CATALOG.md)

- **Buzkıranlar:** İosif Stalin, Kaganoviç, Mikoyan ve Lenin düz seyirde doğal buzu kırarak kanal açar. Başka bir kasabanın toprağında, korunan alanda, parselde ve doğuş korumasında buz kırılmaz, gemi durur. **Diğer gemiler artık yüzey buzunda durur.** Eski davranış için sunucudaki deniz ayarlarında `ice.iceStopsShips = false` yazın. `iceBreaking` ve `maxThickness` aynı bölümdedir.
- **Balıkçılık:** RT trolü, gırgır teknesi ve motorbot [mürettebat kılavuzundaki](CREW.md) ağ, av sahası ve liman düzenini kullanır.
- **Makinist:** Makine postasındaki makinist yakıtın onda birini korur. Gemi dururken ambardaki demir külçeleriyle gövdeyi onarır.
- **Köken:** Yurt dışında yapılan, kiralanan veya devredilen gemiler yerli üretim lisansı vermez. Proje 23 ve Proje 69 hiç tamamlanmadı. Yalnızca yaratıcı modda bulunur ve alternatif tarih olarak etiketlidir.

**In English.** Six new tabs hold 61 Soviet kits. Controls, quays and shipyards are the same as for the German ships. Icebreakers open natural ice where the territory allows it, and all other ships now stop at surface ice unless `iceStopsShips` is off. Foreign-built, leased and transferred ships never grant a domestic licence. The two unfinished projects are creative-only alternate history.

<!-- end of Soviet navy -->

## Kurulum

Forge 1.20.1, sürüm 47.4.28 ve Java 17 kullanın. Deniz motoru ana modun içinde. İstemci ve sunucuda aynı sürümü kullanın. Önceki HNA sürümlerini aynı mods klasöründe açık bırakmayın.

| Dosya | Görev |
|---|---|
| historical_nations_arsenal-0.10.0.jar | Ana mod, gemiler ve vinç |
| hna_aviation-0.10.0.jar | Uçak eklentisi, Immersive Aircraft 1.4.1 ister |
| hna_german_vehicles-0.10.0.jar | Kara paketi, MTS 23.0.0 ister |

## İlk seyir

Yaratıcı envanterde **Cephanelik: Deniz** sekmesini açın. Önce römorkör veya Tip 1934 muhribini seçin. Açık ve derin suya bakıp sağ tıklayın. Gemi baktığınız yönde ileri doğru yerleşir. Pruvaya kadar bütün alanın yüklü olması gerekir. Büyük gövdelerde kıyının önünde en az bir gemi boyu boşluk bırakın.

| İşlem | Kontrol |
|---|---|
| Binme ve istasyon kullanımı | Etkileşim yazısı görünürken merdivene, çarka veya istasyona sağ tık |
| Makine telgrafı | W ve S ile birer kademe artırın veya azaltın. Durma emrinden sonra gemi hızını kademeli kaybeder. |
| Dümen | A ve D |
| Demir ve düdük | X ve H |
| Top mevkii | Sağ tık ile oturun. Bakışla yöneltin, sol tıkla ateş edin. |
| Dalış ve yükselme | Dümende Page Down ve Page Up. Hava ve derinlik göstergesini izleyin. |
| Ayrılma | Eğilme tuşu |
| Durum | Bilgi istasyonu veya /hna naval info |
| Sahiplik | Otururken /hna vehicle info, /hna vehicle transfer town, /hna vehicle transfer nation, /hna vehicle transfer player ve /hna vehicle driver add seçenekleri |

İstemci ayarlarında efekt kalitesi LOW, MEDIUM, HIGH veya ULTRA olabilir. Kamera sarsıntısını screenShake ile kapatabilir, shakeIntensity ile azaltabilirsiniz.

## Liman ve tersane

1. Create 6.0.8 ile HNC 14.2.1 kurulu dünyada belediyenin endüstriyel parselinde kayıtlı, faal bir fabrika kullanın. Makine işletme izni gerekir. Askerî üretim ayrıca ulusal komuta izni ister. [Üretim tablosundan](../CONTENT_CATALOG.md) gövde çiftini seçin. Yetkili, aşağı bakan çalışan bir Create Deployer ile takımı üretin. Tarih ve lisans, fabrikanın bağlı olduğu ülke için kontrol edilir.
2. Su yüzeyindeki son su bloğu ile aynı yükseklikte düz bir rıhtım döşeyin. Üzerine merkeze bir varil koyun. Denize doğru bakarken varilin tam üç blok gerisine 5 × 5 sağlam temel üzerine portal vinci yerleştirin. Vinç yerleştirirken de denize bakın. Üstünü 11 blok boş bırakın. Vinç tarifi üstte üç demir bloğu, ortada zincir, piston, zincir ve altta iki uçta demir bloğu kullanır.
3. Alternatif oyuncu yapımı vinç için varilin bir blok arkasından başlayarak sağlam bloklardan bir direk yükseltin. Varilin 5–14 blok yukarısında yana uzanan 4–10 blokluk bir kol ve ucunda iki zincir kullanın. Rıhtım boyunca en az dokuz blok sağlam zemin gerekir.
4. Varile denize bakarak eğilip pusulayla sağ tıklayın. Kayıt fabrika kimliğine ve yöne bağlıdır. İnşa için tabloda yazan genişliği sağlayın. İki dış kenarı belirtilen uzunlukta denize doğru uzatın. Aradaki alanı suyla dolu ve engelsiz bırakın. Örneğin Bismarck için genişlik 19, uzunluk 87 bloktur. Kıyıdaki varilden ileri bakın.
5. Tablodaki demir bloklarını ve meşe kütüklerini varile koyun. Takımla eğilerek varile sağ tıklayın. İnşa süresi gemi boyunun üç katı kadar saniyedir. İlerlemeyi görmek ve sonunda indirmek için aynı oyuncuyla aynı varilde tekrar kullanın. Süre sunucu oyun tikleriyle ilerler. Güç, izin ve stok başlangıç ve teslim etkileşimlerinde kontrol edilir. Süre boyunca sürekli güç ölçülmez. Kaynaklar başarılı yerleştirmede düşer.
6. İskele yanında durun. Kayıtlı varile eğilerek kâğıtla tıklayınca gemiye yüklenir, kitapla tıklayınca karaya boşaltılır. Her işlem ilk uygun yığını aktarır. Kömürle yakıt, demir külçesiyle onarım için varilden bir birim tüketilir. Çan boş yolcu koltuğu arar. Hem fabrika yetkisi hem de yük işlemlerinde gemi yetkisi gerekir. Uygun bir iskeleye yanaşma ile tersanedeki geniş indirme kızağı farklı boşluk gerektirir.

## Operations in English

Open **Arsenal: Naval** in Creative, point at deep water and use a kit. Right-click the ladder and then the wheel. W and S step the telegraph, A and D steer, X toggles the anchor and H sounds the horn. Use Page Down and Page Up for depth orders. Enter a mount, look to aim and left-click to fire. Sneak to leave. Use the info station for the owner, manifest, passengers and crew. The standard vehicle commands apply while seated.

In survival, use an HNC industrial factory with an authorised powered downward Create Deployer. Use the [table](../CONTENT_CATALOG.md) for inputs and pier dimensions. Face out to sea. Put the barrel on the waterline pier and the crane three blocks inland on a solid 5 × 5 foundation. Leave eleven blocks of headroom. Sneak-use a compass on the barrel to register. Extend both outside edges of the listed width out to sea for the listed length. Stock the barrel with the specified iron blocks and oak logs. Sneak-use the deployment kit at the same barrel to begin and finish the timed job. At a registered dock use paper to load, a book to unload, coal to refuel, an iron ingot to repair or a bell to board. Cargo and supplies are physical stacks. Ownership, licences, payments and calendar remain with HNC.

## Scale and evidence

The local 1:500 calibration uses 204.8 blocks per degree. Read-only sampling of zoom-zero tiles used blue-dominant pixels as a water proxy. At (2035, −10964) in Hamburg the north–south run was eight pixels. At (−1126, −7364) near Gibraltar it was 33. At (5935, −8396) on the Bosporus the east–west run was 20. These are line samples, not surveyed routes. The production WorldMap directory had no usable world save. Depth, bridges, turns and complete transits remain unverified. Use smaller craft inland and open-water bases for the capital ships.

The full fleet is built from 32 separate projects with 126 movable gun mounts. The common model library shares fittings. Some interiors and silhouettes are simplified. Blockbench checks still flagged possible floating components, hidden cubes and some coplanar overlaps. Mesh contacts need human review before declaring a gap-free art release. Each vessel was captured in Minecraft and inspected in a gallery. The [VIIC control room](naval/naval_dive_215.png), [surface action](naval/naval_z1_gun_broadside_smoke.png) and [quay](naval/naval_dock_94.png) are game screenshots.

The development client used 1280 × 720, render distance 10 and an RTX 3060. The 32 individual gallery samples ranged from 65 to 118 FPS, median 114. Reported Java heap in use ranged from 826 to 1545 MiB. This is one observation per model, not a sustained battle benchmark. The 22.95 second clip cuts between three segments of an actual scripted Minecraft run. Its stereo track comes from the game OpenAL Wave File Writer. The final docking shot places the ships alongside a pier to test detection. It does not demonstrate an uninterrupted manual docking manoeuvre.
