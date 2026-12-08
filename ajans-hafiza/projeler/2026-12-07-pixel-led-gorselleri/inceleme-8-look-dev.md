KARAR: REVİZYON (70: fark testi tavanı, rubrikten gelen ham puan 72) · 01 REVİZYON · 02 REVİZYON · 05 ONAY (koşullu, 4 notla doğrudan 1080'e)

# İnceleme 8: v5 look-dev 01 · 02 · 05 (540×675) · 2026-12-08 · Ajans Müdürü / Kreatif Direktör

**Bakılanlar (Read ile açıldı):** `look-dev.png`, `seri-onizleme.png`, `pixel-v5-0{1,2,5}-ld-secim.png`, `deneme/kirpim-01-donusum`, `kirpim-02-sira`, `kirpim-05-ekran`, `kirpim-05-icerik`. Ayrıca kendi 2× kırpımlarım (01 alt zemin, 01 sol üst beton, 02 ön sıralar), geçici klasörde üretildi, projeye yazılmadı.
**Okunanlar:** `look-dev/notlar.md`, `inceleme-7-stil-kilidi.md` (seri stil kuralları 1–8), `plan-v5.md`, `kalite-standartlari.md` §0, `dersler.md` 15–16, müdür talimatları.
**Çıta:** "İyi CG" yetmez. Ölçüt ödüllü bir 3D stüdyonun portföyü. Tasarımcının "GEÇTİ (koşullu)" öz değerlendirmesi kabul edilmedi. Fark testi aşağıda yeniden yapıldı.

## Fark testi (§0)
| Soru | 01 · "Ekran boşsa duvardır." | 02 · "Salon kararır, ekran başlar." | 05 · "Yer seçimi tasarımdır." |
|---|---|---|---|
| 1. Müşteri hazır bir yapay zekâ ya da şablonla bunu elde edebilir mi? | **Evet.** "Mavi saatte piksele dönüşen beton duvar" komutu bugün bu kareden daha inandırıcı bir sonuç verir. Ajansın farkı, beton kalıp ızgarasının kabin ızgarasıyla aynı ritimde olması. Bu fark 540'ta **görünmüyor**: kalıp delikleri seçilmiyor, beton dikey çizgili oluklu sac gibi okunuyor | **Kısmen.** Karanlık balo salonu ve parlak ekran kolayca üretilir. Üretilemeyen tek şey kılavuzla yapılmış açılış slaytı. Işık kurgusu doğru ama sıradan: bir konferans salonu ya da sinema stok karesi gibi | **Hayır.** Patlatılmış kabinler, kılavuz çizgileri, maketin içinde marka dilinde ekran içeriği ve "tek renk ekran" kuralı tasarlanmış bir bilgi grafiği. Bunu bir üretici tutarlı biçimde vermez |
| 2. Ana görsel ajansın mı? | Evet, Cycles | Evet, Cycles | Evet, Cycles |
| 3. Portföy testi | **Hayır.** Kare tek tonda lacivert, en parlak öğe 7 hücre. Telefonda "duvarda koyu bir fayans lekesi ve iki mavi kıvılcım" olarak okunuyor. Duvardaki 7 aplik konisi perakende cephe klişesi. Alt %19 boş siyah | **Hayır.** Alt %40 kaba siyah kutular. Masa örtüsü oluklu sac gibi, turuncu dikdörtgenler (masa kartı?) ne olduğu belli olmayan lekeler. Avize yağmur çizgisi gibi. Ekran boşlukta asılı duruyor, sahnesi ve mimarisi yok | **Sınırda, evet.** Serinin en temiz ve en "ajans" karesi. Ama maket küçük ve kadrajın üst %55'i ölü siyah. Patlatılmış kabinler ekrandan çok uzakta, mavi bayrakçıklar gibi okunuyor |

**Sonuç:** 01 ve 02 portföy testinden kalıyor. Look-dev turu **tavan 70, REVİZYON.** 05 testten geçiyor ve koşullu onay alıyor.

## Rubrik (look-dev kapsamı, ham puan; tipografi henüz yok)
| Kriter | Puan | Gerekçe |
|---|---|---|
| Brief'e uyum | 15/20 | Üç kare de plan-v5'e sadık. 01'de ıslak zemin yansıması karşılanmadı, 02'de "sandalye sırtlarından geçen ışın" yok |
| Fikir / kreatif güç | 15/20 | 05 güçlü. 02 doğru ama beklenen bir kare. 01'in fikri en zekice olanı, ama uygulama fikri göstermiyor (ızgara kafiyesi görünmüyor) |
| Görsel zanaat | 10/20 | Işık dili ve renk tutarlı. Malzeme ve set zayıf (02 mobilya, 01 beton). Değer yapısı 01'de çökmüş |
| Mesaj netliği | 11/15 | Yazı silinince 02 ve 05 okunuyor, 01 yarım okunuyor |
| Marka tutarlılığı | 13/15 | HEX, Poppins ve logo doğru. Teknik değer yok. 02'de logo tek |
| Teknik doğruluk | 8/10 | Rezervler temiz (ld_kk). 02 üst rayında `#3D8EFF` 3.1:1 |
| **Toplam** | **72 → 70 (tavan)** | |

## Prosedürel malzemeyle gerçekçi beklenti
Taranmış doku yokken bile ulaşılabilir olan şeyler: **geometrinin taşıdığı detay** (pah, derz, gerçek delik, köpük levha katmanı), **ışık** (sıyırma, kontur, pus), **kamera mesafesi ve DOF** (organik yüzeye 1 m'den yakın gidilmez, ön plan flu), **kompozisyon** (hikâyeyi taşıyan öğe büyük, zayıf öğe kadraj dışında). Ulaşılamayan şey makro ölçekte ahşap, taş ve kumaş. Bu yüzden 01 ve 02'de malzeme **uzakta ve ışığın arkasında**, 05'te zaten doğru (maket kartonu prosedürelle kusursuz yapılabilir). Asıl risk 03 (makro numune). O karar 03 revizyonunda verilecek, bu turu bağlamaz. Çıta düşmüyor. Değişen, zayıflığın nerede saklanacağı.

## 01 · REVİZYON (540'ta tek seçim karesi, varyant yok)
1. **Islak zemin kararı: plandaki "yanık hücre yansıması" şartı kaldırıldı.** Geometri gereği (hücreler ≥ 3,5 m, kamera 1,6 m) yansıma kadraja düşmüyor. Dönüşüm alanını zemine indirmek ise fikri bulandırıyor ve alt rayı kirletiyor. Bu yüzden ret. Zemin ıslak kalacak ama ayna gibi değil: pürüz 0.15–0.25, birikintiler yalnız sağ altta, kapı ve lamba yansıması kalabilir. Zemin bandı alt raya (y 1110–1314) denk geliyor, parlaklık ≤ %8 olacak. plan-v5 01 satırı bu kararla güncellenmiş sayılır.
2. **Işık:** 7 aplik konisi kalkacak. Yerine sol üstten tek bir sıyırma ışığı (duvara 8–12°, 4000–4500 K) gelecek. Duvarda soldan sağa düşen bir gradyan ve çıkıntılı karoların aşağı-sağa uzun gölgeleri oluşacak, 0–20 cm'lik öne çıkış ancak böyle okunur. Yanık küme 7'den **14–18 hücreye** çıkacak, logo modülünün yuvarlatılmış kare ritminde. Karenin en parlak noktası bu küme olacak ve ışığı komşu çıkıntılı karoların yan yüzlerine **ölçülebilir** mavi olarak düşecek (stil kuralı 2). ld_kk'de küme çevresindeki 120 px halkada mavi kanal ≥ 2× fon.
3. **Beton ızgara kafiyesini 540'ta görünür yap (fikrin kendisi bu):** Dikey çizgi deseni (oluklu sac görüntüsü) kalkacak. Kalıp delikleri shader değil **gerçek geometri** olacak: Ø 28–30 mm, 8–10 mm derin, 0,5 m ızgarada, AO'lu. 1,8×0,9 m'lik kalıp panelleri arasında ±%8 ton farkı ve 3 mm'lik panel derzi olacak. Kontrol: `deneme/` altında 540'ta küçültülmüş bir karede kalıp ızgarası ile kabin ızgarası aynı hizada seçilecek.
4. **Sönük ekran fayans gibi:** Hücreler arasındaki açık gri çizgiler ızgarayı "banyo fayansı ya da havalandırma ızgarası" gibi gösteriyor. Kabin yüzü kesintisiz kadife siyah olacak (pürüz 0.7). Kabin derzleri ≤ 2 mm ve yüzeyden **koyu** olacak. Hücre ızgarası yalnız 2× kırpımda, maske dokusu olarak seçilecek. %50 opaklık kararı kalabilir. Ekran ile beton arasındaki geçiş, kenar karolarında kademeli olacak: önce derz, sonra yüzeyde çizik, en son kabin.

## 02 · REVİZYON (540'ta tek seçim karesi)
1. **Kadraj ve DOF ile blokluğu sakla:** Ön iki masa sırası kadrajdan çıkacak (kamera 4–5 m ileri gidecek; 28 mm, 2,2 m ve düz dikeyler kalacak). f/2.8, odak ekranda. İlk görünen sıra yumuşak olacak, alt %35'teki siyah kutu duvarı kalkacak. Başlık rezervi (alt üçte bir) flu, karanlık sandalye denizinin üstüne düşecek, ki planın istediği de buydu.
2. **Mobilya siluetini düzelt (yakın plan detayına gerek yok):** Örtü silindirik etek olacak, yere değen yumuşak bir kıvrımı ve düşük frekanslı dikey dalgası olacak (displacement 1–2 cm, 6–8 dalga/masa). Plise ya da oluk olmayacak. Sandalye banket siluetinde olacak: kavisli sırt, sırtta tutamak boşluğu, ince bacak. Ekranın önünde konturla okunan tek şey sırt siluetidir. Masadaki **turuncu dikdörtgenler kalkacak**, yerine masa başına 1–3 tealight noktası gelecek (sıcak pratik ışık, ≤ %15 kuralı içinde).
3. **"Açılış anı" ışığı:** Pus 0.0035'e (üst sınır) çıkacak. Ekran yönünden, görünmez ve düşük açılı 2–3 alan ışığı sandalye sırtlarında mavi kontur ve sıralar arasında görünür ışık şaftları üretecek. Ekran ışığı ilk 4 sıranın örtülerine ölçülebilir biçimde düşecek. Avize sarkıt halkası (yağmur çizgisi) yerine 3 kristal küme gelecek (kısa, yoğun, ekranı yansıtan) ya da avize tamamen kalkacak. Tasarımcı seçer, ama çizgi görüntüsü kalmayacak.
4. **Ekran mimariye otursun:** Ekranın altına 60–80 cm yüksekliğinde, siyah kumaş etekli bir sahne platformu gelecek. Ekranın yanlarında siyah kadife masking (yan perde) ve üstte truss silueti olacak. Ekran yüzü düz mavi LCD gibi durmayacak: kabin derzleri 2× kırpımda çok hafif seçilecek, mavi zeminin parlaklığı %60'a inecek, böylece dalga ve logo öne çıkacak. Üst ray kontrastı: kove sıfırlanacak ve `#3D8EFF` ≥ 4.5:1 olacak. Ya da üst rayda mavi metin kullanılmayacak, bu grafik tasarımcıya yazılı bildirilecek.

## 05 · ONAY (koşullu). Notlar uygulanarak 540 turu atlanıp doğrudan 1080'e geçilebilir. Son plaka statüsü kapı 1'den sonra
1. **Maket oranı:** Maket kadraj genişliğinin %60'ından **≥ %78'ine** çıkacak. Kamera yaklaşacak (100 mm kalacak), üstten açı 35°'den 28–30°'ye inecek, böylece cephe ve ekran büyüyecek, çatı küçülecek. Taban sağ ve alt kenardan kadraj dışına taşabilir. Koşul: başlık rezervi (x 48–653, y 196–496) temiz kalacak, alt rayın sol 2/3'ü (x 48–700, y 1110–1314) sakin kalacak (p99 ≤ %15). Hedef: ekran 1080'de **≥ 340 px** genişlikte olsun, ki 390 px telefon önizlemesinde üç adım seçilebilsin.
2. **Patlatılmış kabinler:** Kabinler yuvalarının 1,5–4 cm (maket ölçeği) önünde, kademeli olarak, ekran düzleminde ve hafif dönük duracak. Şu an 20–30 cm uzakta ve bayrak gibi okunuyorlar. Kılavuz çizgileri kısalacak ve %40 incelecek. Patlatma 4 kabin olarak kalacak.
3. **Pus kararı: `sis=0` onaylandı. Stil kuralı 3'e yazılı istisna: still life stüdyo kareleri (05) pussuz.** Gerekçe: pus mat beyazı griye çekiyor, ve stüdyo masasında pus fiziksel bir gerekçeye dayanmıyor. Ölü siyahın yerine şunlar gelecek: maketin altında koyu, hafif pürüzlü bir masa yüzeyi, softbox'tan sol üstten sağ alta düşen yumuşak bir ışık havuzu (masa parlaklığı %3–6) ve görünür temas gölgesi. Fon `#06070C` olacak, saf siyah olmayacak (01 ile siyah noktası eşleşecek).
4. **Maket zanaatı (prosedürelle tamamen ulaşılabilir):** Kesit yüzlerinde köpük levha katmanı görünecek (iki ince kâğıt yüz ve köpük çekirdek, 5 mm). Bütün kenarlarda 0,3 mm pah olacak. Vitrin asetatında hafif yansıma olacak. Ağaç topları tel gövdeli olacak, figürler 1:25 ölçekte ve gri olacak. Maket rengi kırık beyaz kalacak (sıcak bej değil, ≤ 4500 K okuması). Ekran içerik metninde `Keşif` ve `Kurulum` kalın, `Teknik destek` camgöbeği. Bu doğru, değişmeyecek.

## Seri bütünlüğü (beş kare yan yana, `seri-onizleme.png`)
- **Siyah noktası dağınık.** 01 lacivert pus, 05 saf siyah, 03 teal, 04 nötr siyah. Kural 1 her karede uygulanacak: en koyu bölge `#06070C` ± 2. Gökyüzü yalnız 01'de açılabilir. Ölçü: her plakada alt %5 persentil aynı değerde olacak (ld_kk'ye eklenecek).
- **Işık olayının ağırlığı dengesiz.** 02 ve 04'te ekran karenin kahramanı, 01'de 7 hücre, 05'te küçük bir dikdörtgen. Profil ızgarasında 01 "boş render" gibi duracak. Not 01-2 ve 05-1 bunu kapatıyor. Hedef: her karede ekran ya da küme karenin en parlak noktası, alanı en az %1,5.
- **Piksel geometrisi tek olacak.** 01'de keskin kare, 02'de boşluklu kare, logo ve 04'te yuvarlatılmış kare. Seri imzası logodaki yuvarlatılmış kare. Her karede aynı köşe yarıçapı oranı (hücrenin ~%18'i) ve aynı hücre/boşluk oranı kullanılacak. 03 revizyonundaki SMD modülü de buna uyacak.
- **Kompozisyon ritmi iyi.** Geniş simetrik (01, 02), yakın (03), orta sağ ağırlıklı (04), still life sağ alt (05). Profilde tekrar yok, korunacak.
- **Sıcak aksan.** 01 lamba, 02 tealight, 04 güneş, 03 tepe ışığı var. 05'te sıcak yok ve bu doğru (tek renk ekran kuralı). Hiçbir karede sıcak ışık %15'i geçmeyecek.
- 03'ün teal fonu seriden kopuk. Bu, inceleme-7 not 4 ile zaten revizyonda.

## Sonraki adım
3D (bu tasarımcı): 01 ve 02 notları → 540 tek seçim karesi ve 2× kırpımlar (01: dönüşüm ve beton, 02: ilk sıra ve ekran kenarı), `deneme/` altında 390 px telefon önizlemesi → müdür bakışı. 05: notlar → 1080 test render (≈ 6 dk) ve 3 kırpım (`kirpim-05-{ekran,kesit,masa}`), son plaka statüsü kapı 1'den sonra. Grafik: 02 üst ray rengi. Plan: plan-v5 01 satırındaki yansıma şartı ve stil kuralı 3'teki 05 istisnası bu incelemeyle değişti.
