KARAR: REVİZYON (70: 03 fark testinden kalıyor, seri tavanı 70. Ham seri ortalaması 77) · 01 ONAY 86 · 02 REVİZYON 72 · 03 REVİZYON 64 · 04 REVİZYON 79 · 05 REVİZYON 83

# İnceleme 9: v5 seri kapısı (müdür kapısı 2) · 2026-12-08 · Ajans Müdürü / Kreatif Direktör

**Bakılanlar (Read ile açıldı):** `final/pixel-v5-01..05.png` (1080×1350), `final/karsilastirma.png`, `final/telefon-390.png`. Kendi 2× kırpımlarımı `son/` plakalarından Pillow ile ürettim (geçici klasörde, projeye yazılmadı): 03 numune ve modül şeridi, 04 totem ve kapı, 02 ön sıralar, 05 cephe ve sağ kesit, 01 yanık küme. `son/03` ve `son/04` stil kilidi plakalarıyla birebir aynı (md5), yani 03 ve 04 için kapı 1'den sonra yeni render alınmamış.
**Okunanlar:** `final/notlar.md`, `final/qa.json`, inceleme-7, inceleme-8, `stil-kilidi/notlar.md`, `look-dev/notlar.md`, `kalite-standartlari.md`, `retrospektif-v4.md`, müdür talimatları.
**Çıta:** Müşterinin gözü. Müşteri iki kez 1/5 verdi ("amatör, yapay zekâ işi gibi, dümdüz"). Ben iki kez 89 verdim. Bu yüzden bu incelemede tasarımcının "TEMİZ" raporu ve kendi önceki kararlarım kanıt sayılmadı.

## Önce kendimden şüphe: müşteri bunu görünce yine 1 verir mi? Neden?

**Seri bu hâliyle giderse 1 vermez ama 2 verir.** Gerekçesi şu: "dümdüz fotoğrafın üstüne yazı" itirazı kapandı. Beş karenin beşi de ajansın kurduğu sahne, hiçbirinde müşteri fotoğrafı yok. Tipografi artık bir bant ya da gradyanın üstünde durmuyor, sahnedeki karanlık kütleye yerleşiyor. v4'ten gerçek bir sıçrama var. Ama müşterinin ikinci kelimesi **"yapay zekâ işi gibi"** idi ve bu seride iki kare (02, 03) tam o duyguyu veriyor:

1. **03 ve 02 "ucuz CG" görünüyor.** Bugün hazır bir görüntü üreticisi "karanlıkta malzeme numuneleri ve LED modül" ya da "karanlık balo salonu ve dev mavi ekran" komutuyla bu iki kareden daha inandırıcı bir sonuç verir. 03'te mermer tek damarlı bir çizim gibi, traverten huş kontrplak gibi, meşe çam gibi duruyor. Modül de dairesel nokta kümeleriyle bir hoparlör ızgarası gibi okunuyor. 02'de ön masalar karton kutu, salon tek renk mavi. Bu, müşterinin gözünde "filtre atılmış yapay zekâ görseli" demek. Bir kare bile bu hissi verirse, müşteri seriyi o kareyle yargılar.
2. **Beş kare aynı şablonla kurulmuş.** Üst ray, etiket, iki satır başlık, CTA, kod, iletişim satırı ve beyan hepsinde aynı yerde. Seri tutarlılığı için doğru bir karar ve bu turda değiştirmiyorum. Ama görüntü zayıf olunca karede yazı bloğu öne çıkıyor ve müşteri aynı cümleyi kurar: "görselin altına yine yazı dizilmiş." Bu sistem ancak görüntü kahraman olduğunda çalışır. 01, 04 ve 05'te görüntü kahraman. 02 ve 03'te değil.
3. **Ürün iki karede kahraman değil.** 03'te LED modülü küçük, numunelerin arkasında ve karenin üst %45'i ölü siyah. v4 retrospektifinde "ürün hiçbir karede kahraman değildi" diye yazdım. Aynı hata 03'te tekrar ediyor.

**Sonuç:** 03 düzelmeden ve 02 bir kademe yukarı çıkmadan seri gönderilmez. 01 bu hâliyle gönderilebilir. 04 ve 05'teki kusurlar küçük ama göze batıyor ve iki kısa render turuyla kapanıyor.

## Fark testi (§0)
| | 1. Hazır yapay zekâ ya da şablonla elde edilir mi? | 2. Ana görsel ajansın mı? | 3. Portföy | Sonuç |
|---|---|---|---|---|
| 01 | **Hayır.** Duvarın karolara ayrılıp ekrana dönüşmesi, tek yanık marka kümesi ve "duvardır." kelimesinin duvarın üstüne yazılması bir fikir ve bir yerleşim kararı | Evet, Cycles | **Evet.** Telefonda bile "duvar eriyip ekrana dönüşüyor" diye okunuyor. Serinin imza karesi | GEÇTİ |
| 02 | **Kısmen evet.** Karanlık salon ve mavi ekran üreticinin en kolay verdiği sahne. Farkı yalnız ekrandaki kılavuza uygun açılış slaytı | Evet | **Hayır, sınırda.** Ön plan kutu kutu, tek renk mavi | Sınırda. Tavan uygulamıyorum ama ONAY yok |
| 03 | **Evet.** Malzeme ve modül, bir üreticinin vereceği sonuçtan daha zayıf | Evet | **Hayır** (yukarıda) | **KALDI → tavan 70** |
| 04 | **Kısmen.** Atmosfer üretilebilir. Üretilemeyen: ekrandaki marka içeriği ve "misafirden önce yanan ekran" ışık kurgusu | Evet | **Evet, sınırda.** Işık fikri güçlü. Kapı boşluğundaki artefakt bozuyor | GEÇTİ |
| 05 | **Hayır.** Bilgi grafiği gibi tasarlanmış maket: patlatılmış kabinler, bakış çizgileri, ekranda üç adım | Evet | **Evet.** En "ajans" kare | GEÇTİ |

## Rubrik (seri, ham puan)
| Kriter | Puan | Gerekçe |
|---|---|---|
| Brief'e uyum | 17/20 | Beş başlık, beş kod, iletişim ve beyan eksiksiz. 03'te ürün kahraman değil |
| Fikir / kreatif güç | 16/20 | 01 ve 05 güçlü. 04 iyi. 02 beklenen bir kare. 03'ün fikri görüntüye geçmiyor |
| Görsel zanaat | 12/20 | Tipografi ve yerleşim sağlam. Render kalitesi dengesiz: 01, 04 ve 05 "iyi". 02 ve 03 "amatör CG" |
| Mesaj netliği ve CTA | 13/15 | Başlıklar 390 px'te okunuyor, CTA tek ve net |
| Marka tutarlılığı | 12/15 | HEX, Poppins, logo ve ses doğru. 02 tek ton maviye kayıyor, seri siyah noktası tutuyor |
| Teknik doğruluk | 7/10 | Ölçü, kontrast ve güvenli alan temiz (qa.json). 04'teki kapı artefaktı ve 05'teki sağ kırpım görünür kusur |
| **Toplam** | **77 → 70 (03 tavanı)** | |

## Kare kararları ve notlar

### 01 · "Ekran boşsa duvardır." · **ONAY · 86**
Kilitlendi, yeniden render alınmayacak. Telefonda serinin en net karesi. Yazı ile görüntü birbirine cevap veriyor. İsteğe bağlı rötuş (zaman kalırsa, 3D): sağ alttaki kapının "1" gibi okunan tutamağı 1080'de çok küçük, yine de kapı kanadında daha koyu olsun. Onay buna bağlı değil.

### 02 · "Salon kararır, ekran başlar." · **REVİZYON · 72** (3D)
1. **Ön plan kutu gibi (koordinatörün tespiti doğrulandı).** 2× kırpımda ön iki sıra masa dikdörtgen prizma, örtü yüzeyinde ışık şeridi var, sandalyeler arkasında siyah bir duvar gibi. Kamera 3 m ileri ve 0,4 m aşağı (1,8 m) gidecek. f/2.0, odak ekranda. İlk görünen sıra tamamen bokeh olacak: yalnız sandalye sırtı konturu ve tealight bokeh diskleri (Ø 25–40 px) seçilecek. Kare alt %35'inde hiçbir masa kenarı keskin olmayacak.
2. **Tek renk mavi = filtre hissi.** Sıcak tealight'lar alt üçte birde bokeh olarak büyüsün ve sayıca artsın (karenin %3–5'i sıcak, %15 kuralı içinde). Ekran slaytında camgöbeği ve mor oranı artsın: dalga en az %40 `#22D3EE`/`#8B5CF6` olsun. Salondaki pus mavi değil nötr kalsın, renk ekrandan gelsin.
3. **Ekran boşlukta asılı.** inceleme-8 not 4 uygulanmamış görünüyor: 60–80 cm siyah etekli sahne platformu, yan siyah perdeler ve truss silueti 1080'de okunmuyor. Platformun ön kenarında ekranın ışığını alan ince bir mavi çizgi ve truss'ta 2–3 kontur ışığı olsun. Ölçüt: 390 px önizlemede ekranın bir sahneye oturduğu görülsün.

### 03 · "Işık da bir malzemedir." · **REVİZYON · 64** (fark testi kaldı; yeniden kompozisyon, 3D)
1. **Ürünü kahraman yap.** Modül kadraj genişliğinin **%45–50'sini** kaplasın, karenin sağ alt-orta ağırlığında dursun ve 45° yaslı kalsın. Kamera modüle 60–70 cm yaklaşsın (100 mm, f/4, odak modülün ön yüzünde). Numuneler modülün **önünde ve ışığının içinde**, yarım daire bir yelpazede dursun. Modülün ışığını yansıtan yüzeyleri kameraya dönsün. Başlık rezervi (sol üst, y 196–496) korunsun. Rezervin altındaki ölü siyah bant (y 500–620) kalksın. Sahne yukarı çıksın.
2. **LED yüzü gerçek bir LED gibi değil, delikli pano gibi duruyor.** Dairesel 5×5 nokta kümeleri (hoparlör ızgarası okuması) kalksın. Modül yüzü **kesintisiz parlak bir görüntü** göstersin: logodaki yuvarlatılmış kare hücreler ve marka dalgası (01 ve 02 ile aynı piksel geometrisi, inceleme-8 seri kuralı). Hücre ışığı tam doygunlukta olsun. RGB üçlüsü yalnız 2× kırpımda seçilsin. Kapalı alan kadife siyah kalsın. Modülün ışığı plinth'e ve numunelere en az 25 cm'lik ölçülebilir bir camgöbeği havuzu olarak düşsün.
3. **Malzeme zayıflığını sakla ya da gider.** Taranmış doku ağ politikası yüzünden alınamıyor (stil-kilidi/notlar.md). Koordinatör bu ortam için polyhaven/ambientcg izni istesin. İzin yoksa numune sayısı **4'ten 2'ye** insin: mermer ve bazalt. Bunlar prosedürelle inandırıcı yapılabilir (mermerde 3+ dallanan damar, ikincil gri bulut, cilalı yüzeyde modülün yansıması). Meşe ve traverten kalksın, çünkü bu ikisi 2× kırpımda kontrplak gibi duruyor. Mermerin cilalı yüzünde modülün piksel yansıması görünsün. Fikir zaten bu: "ışık da bir malzeme."

### 04 · "İlk selamı ekran verir." · **REVİZYON · 79** (3D)
1. **Totemin solundaki dikey parlak şerit (doğrulandı).** Bu, kapı açıklığından görünen patlamış gökyüzü. İçindeki koyu direk ve yuvarlak siluet, "HOŞ"un hemen solunda bir **"1"** rakamı gibi okunuyor. Kamera ya da totem ~60 px kaysın: totemin sol kenarı kapı kasasıyla örtüşsün ya da açıklık ≥ 120 px olsun, 40 px'lik şerit kalmasın. Dış mekân pozlaması 1,5 stop insin. Ekran karenin en parlak noktası olacak (seri kuralı 2), şu an gökyüzü ekranla yarışıyor. Kapı açıklığının üstündeki koyu "perde saçağı" lekeleri (odak dışı ağaçlar) kalksın ya da yatay bina silueti olsun.
2. **Ekran LCD posteri gibi.** Düz gradyan zemin yerine ekran yüzüne modül ekleri (4×12) 1080'de çok hafif seçilecek şekilde gelsin (≤ %3 ton farkı). 2× kırpımda piksel adımı maske dokusu olarak görünsün. Ekran altındaki açık mavi şerit (LCD alt çerçeve okuması) kalksın, yerine 9 mm koyu alüminyum çerçeve gelsin. Kasa kalınlığı sağ profilde 50 mm olarak okunsun, şu an 1080'de kâğıt gibi ince. Perspektifi kontrol ettim, kaçış noktası tutarlı. Sorun biçim değil, kalınlık.
3. **Sol yarı ölü.** Ceviz paneller 1080'de seçilmiyor, karenin %45'i siyah. Ekranın ışığı en yakın 2–3 panelin derzlerine ve kenarlarına sıyırma ışığı olarak düşsün (rezervin dışında, x ≥ 560). Rezerv sınırında (≤ %15) en sol panellerde yalnız derz konturu okunsun. Mekânın bir fuaye olduğu yazı olmadan anlaşılmalı.

### 05 · "Yer seçimi tasarımdır." · **REVİZYON · 83** (3D. Tipografi değişmez)
1. **Maket %76 → ≥ %82, sağ kesit kırpık (doğrulandı).** Sağdaki iç mekân kesiti kadraj kenarında yarım kalıyor ve "render bitmemiş" gibi okunuyor. İki çözümden biri seçilsin: (a) kesit tamamen kadraj dışına itilsin ve cephe kadrajı doldursun, ya da (b) kamera 8–10° sola dönsün ve kesit tamamen girsin. Yarım kesit kalmasın. Çatıdaki mavi boşluk (kesitin iç duvarına düşen ekran ışığı) sahnede açıklanamayan mavi bir dikdörtgen gibi duruyor, nötr gri olsun.
2. **Low-poly ağaç topları ucuz CG okuması veriyor.** Fasetli ikosfer yerine mimari maket ağacı olsun: sünger ya da tel küre, pürüzlü, yumuşak gölgeli, tel gövdeli. Yaprak yoğunluğu mat ve beyaz kalsın.
3. **Ekran sahnenin en parlak ve en büyük olayı olsun.** Ekran 1080'de ≥ 380 px genişlikte olsun, şu an ~350 px. Patlatılmış kabinler maviye bulanmış kutular gibi duruyor. Yuva içleri siyah, kabin önleri 2× kırpımda modül dokulu olsun. Kılavuz çizgileri ve bakış çizgileri korunur.

## Grafik tasarımcının iki sapması
| Sapma | Karar | Gerekçe |
|---|---|---|
| Kod satırı CTA'nın altına alındı (beş kare) | **ONAY** | Kod CTA'nın talimatıdır, ona bağlı okunmalı: "Reklam alanı için yazın → WhatsApp referans kodu: PX-01" tek düşünce. Eski yerde 05'te kontrast 1.0:1 idi. Sabit bilgiler tek eksende (x=72), sağ alt sahneye kaldı. Kod ile iletişim satırı arasındaki 40 px boşluk korunsun |
| Alt kıl çizgi kaldırıldı (beş kare) | **ONAY** | Kutu diyetiyle tutarlı. 05'te maket kenarına teğet düşüyordu. Boşlukla ayrım yeterli. Üst raydaki kıl çizgi kalır, çerçeve tek taraflı olur, bu da doğru |

Tipografi bu turda kilitli. 02, 03, 04 ve 05 yeni plakalarla aynı `uret.py` hattından geçecek, qa.json yeniden TEMİZ alınacak. 03'te sahne yükselirse başlık rezervinin (y 196–496) altındaki parlaklık yeniden ölçülecek.

## Seri kararı ve sabah planı
- **Seri: REVİZYON.** Kilitli: **01**. Kısa tur (yalnız 3D, kamera/ışık): **04, 05**, kare başına ~11 dk render. Orta tur: **02**. Yeniden kurulum: **03**.
- Sıra: 05 → 04 → 02 → 03. Her plaka için 3 adet 2× kırpım ve 390 px telefon önizlemesi müdüre gelir. Ölçütüm her karede aynı soru: "Bir görüntü üreticisi bunu daha iyi verir mi?" Evet ise kare gitmez.
- **Sabah kuralı:** Yalnız ≥ 85 alan kareler gider. 03 sabaha kadar ≥ 85 olmazsa seri 03 olmadan **dört kare** gider. Kod sistemi yayın sırasına göre yeniden verilir (karar.md §5: PX sayacı yayın sırasıdır). Reels kodu da buna göre kayar. Zayıf bir kareyi seriyi tamamlamak için göndermek, v1 ve v4 hatasının aynısıdır.
- Rubrik notu (retrospektif için): "Görsel zanaat" maddesi render inandırıcılığını tipografi temizliğiyle aynı kefeye koyuyor. 02 ve 03 tipografide kusursuz olduğu için puan şişiyor. Seri sonunda "ana görsel inandırıcılığı" alt ölçütü önerilecek.
