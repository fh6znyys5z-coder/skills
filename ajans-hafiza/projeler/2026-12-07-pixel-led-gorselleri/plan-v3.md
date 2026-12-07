# Plan v3 — PiXeL LED görselleri · 2026-12-07 · Ajans Müdürü

Okunanlar: `markalar/pixel.md` (bugünkü teyitli yanıtlarla), `inceleme-3.md`, `brief.md`, `metinler.md`, `dersler.md`,
`kalite-standartlari.md`, `ajan-talimatlari/ajans-muduru.md`. Medyaya Read ile bakıldı: `foto/*.jpg` (5 dosya),
`kareler/pixel-tanitim/kare_01, kare_04`, `kareler/img-1435/kare_02, kare_04`, `kareler/video-1/kare_02`.
Kaynak videoların çözünürlüğü ffprobe ile ölçüldü (aşağıda).

---

## KARAR 1 — E-posta: yalnızca `info@pixelxnetwork.com`

**Karar:** Görsellerde tek e-posta kullanılır: info@. sales@ görsellere konmaz.

Gerekçe:
1. **Müşteri bu kanal için yalnızca info@ adresini verdi.** sales@ sadece ajans hizmetleri PDF'inde geçiyor. LED satış ve kiralama
   taleplerinin o kutuya düştüğü ve takip edildiği teyitli değil. Teyitsiz bir kanala yönlendirmek, kaybedilen talep demektir (ders 11'in mantığı).
2. **Asıl talep kanalı WhatsApp.** Müşterinin kendi ekran içeriği (`pixel-tanitim/kare_01`, `kare_04`) yalnızca Instagram ve
   WhatsApp gösteriyor, e-posta hiç yok. Satış odaklı CTA'yı e-posta değil WhatsApp taşır. E-posta, yazışmayı tercih eden kurumsal alıcı için ikincil kanal olarak kalır.
3. **İki adres kalabalık yapar.** 20–22 px'lik iletişim satırında iki adres okunurluğu düşürür ve "hangisine yazayım?" kararsızlığı yaratır.

Değişirse: müşteri "satış talepleri sales@'e gelsin" derse 03 ve 05'te info@ yerine sales@ yazılır. Tasarım değişmez, tek metin değişir.

## KARAR 2 — Telefon WhatsApp olarak işaretlenir (ikonla)

**Karar:** Evet. Numaranın önüne resmî WhatsApp ikonu konur, Instagram hesabının önüne de resmî Instagram ikonu.

Gerekçe:
1. **Kanıt müşterinin kendisinden geliyor.** `pixel-tanitim/kare_04_026.7s.png` karesinde müşterinin LED ekranında
   `[Instagram ikonu] @pixelxnetwork | [WhatsApp ikonu] 0532 696 72 99` yazıyor. Müşteri numarayı herkese açık şekilde WhatsApp hattı olarak sunuyor.
   Bu bir varsayım değil, müşterinin kendi iletişim dili.
2. **Satışa katkısı var.** WhatsApp, LED kiralama ve satışta en düşük eşikli teklif kanalı. CTA "WhatsApp'tan yazın" diyebilir.
3. **Kurallar:** ikonlar Meta'nın resmî glifleri olur, yeniden çizilmez, oranı ve şekli bozulmaz. Renk ya resmî yeşil (#25D366) ya da
   tek renk beyaz veya `#CFD6E6` olur. Kılavuzla uyum için **tek renk `#CFD6E6`** öneriyorum. Müşterinin kendi kullanımındaki yeşil de kabul edilir, ama 5 görselin hepsinde aynı seçim yapılır.
   İkon yüksekliği metin cap yüksekliğine eşit olur (yaklaşık 22 px). "WhatsApp" kelimesi iletişim satırına ayrıca yazılmaz, ikon yeterli. CTA metninde "WhatsApp" kelimesi geçebilir.

**İletişim satırı (5/5 görselde aynı):**
`[WA] 0532 696 72 99 · info@pixelxnetwork.com · www.pixelxnetwork.com · [IG] @pixelxnetwork`
Poppins Regular 22 px (v2'de 20 px'ti, ikon eklendiği için 2 px büyütüldü), renk `#9AA4BD`, değerler `#CFD6E6`. Satır kanvasa sığmazsa
web adresi çıkarılır. Telefon ve info@ hiçbir koşulda çıkarılmaz.

---

## v3 Planı

### Kreatif hedef (tek cümle)
PiXeL'in gerçek kurulumlarını kanıt olarak öne koyarak, ekranın **kiralanabildiğini, satın alınabildiğini ve üzerinde reklam verilebildiğini**
göstermek, ve bunu "PX-xx" kod sistemiyle hatırlanır bir seriye bağlayıp WhatsApp'tan teklif talebi toplamak.

### v2'den farkı
- Ana görseller CSS illüstrasyonu değil, **gerçek fotoğraf ve karelerden** oluşur. Bu, marka dosyasındaki öğrenilmiş tercihe dayanıyor.
- LED kalp (v2-02) ve "7/24" (v2-03) **tamamen kaldırılır**. Klişe sembolün yerini **PX kod sistemi** alır. Kodları metin yazarı paralelde üretiyor.
  Kodun yeri: her görselde üst etiket bölgesi. Biçim olarak belgedeki `01 / BÖLÜM ADI` dilinin yerine geçer.
  Ayrıca fotoğraf köşesinde küçük bir "ekran künyesi" chip'i bulunur. Kodlar seriyi numaralandırır, kaydırmayı teşvik eder ve Instagram açıklamasında da kullanılır.
- Brief'teki 5 konu, teyitli kapsama göre yeniden düzenlenir. "Düğün" ve "konser" ayrı görsel olmaktan çıkar, "tüm etkinlik ve organizasyonlar" başlığı altına girer.
  Bu konular için gerçek medya yok. Yeni bir hizmet olan "ekranlarda reklam verme" ise seriye eklenir.

### Teslimat listesi
Format: **1080×1350 px (4:5), PNG, sRGB**. Dosyalar `gorseller/v3/pixel-v3-01..05.png`, kaynak HTML'ler `gorseller/v3/kaynak/` klasöründe.
Ek olarak `gorseller/v3/karsilastirma.png` (müşteri belgesi ile yan yana) ve `gorseller/v3/medya-isleme.md` hazırlanır.
`medya-isleme.md`, her fotoğrafta yapılan kırpma, bulanıklaştırma ve içerik değişikliğini koordinatlarıyla listeler.

| # | Rol (tek satır) | Gerçek medya | Üçüncü taraf ve kişi işlemi |
|---|---|---|---|
| **01** | **Ağ tanıtımı:** "PiXeL ekranı: kirala, satın al, reklam ver". Seriyi açar, üç hizmeti tek görselde söyler | `video/pixel-tanitim.mov`, 1–4 sn ve 25–28 sn arasından **ham çekimden** yeni kare (müşterinin kendi "Bu Ekranı Kiralayabilir veya Reklam Verebilirsiniz!" ekranı) | Üçüncü taraf yok. **Dikkat:** mevcut kareler müşterinin kendi slayt çerçevesini içeriyor (logo, başlık, 07/07). Yalnızca iç çekim alanı kullanılır (720p karede yaklaşık x 100–620, y 148–1070). Kaynak 720×1280 olduğu için görsel tam taşma (full-bleed) değil, **≤ 620 px genişlikte çerçeveli foto kartı** olarak kullanılır. Büyütme oranı en fazla 1,2×. Ekrandaki PiXeL varyant logosu müşterinin kendi ekran içeriği, fotoğraf içinde kalabilir. Bizim logomuz yine PDF SVG'si olur |
| **02** | **Etkinlik ve organizasyon kiralama (sahne):** büyük sahne LED duvarı. "Tüm etkinlik ve organizasyonlar", "kurulum ve teknik destek dahil" | `foto/sahne-led-duvar.jpg` (2016×1512). Ekran ve oturma düzeni odakta, tavan kırpılır, kırpma 4:5'e yakın dikey | Ekrandaki **HZPC / Gözde Zirai** logoları ve "Ortaklık ve yeni şirket lansmanı" yazısı ile kürsüdeki HZPC logosu: **ekran içeriği koyu PiXeL zemini (`#06070C` + LED ızgara) ve ortada PiXeL logo SVG'si ile perspektife uygun olarak değiştirilir.** Kürsü logosu ≥ 20 px Gauss ile bulanıklaştırılır. Arka plandaki küçük kişi silüeti (x≈650) kırpılır ya da rötuşlanır |
| **03** | **Karşılama ve fuaye (portatif LED totem):** kapıda yönlendirme, hoş geldin, sponsor ekranı. Hem kiralama hem satış | `foto/totem-hosgeldiniz.jpg`: **sol yarı kırpılır** (yaklaşık x 300–1050), totem dikey kadrajın merkezinde. Yedek seçenek: `totem-kapi-kamera.jpg`, sağ yarı (x 1000–1500 totem + saksı) | Kişiler kadraj dışında kalır (sağdaki 3 kişi ve kameraman kırpılır, yüz görünmez). Totem ekranındaki **HZPC logosu ve "2 Aralık 2026 Nevşehir / Ortaklık ve Yeni Şirket Lansmanı"** satırları ≥ 20 px bulanıklaştırılır ya da ekran PiXeL içeriğiyle değiştirilir. "HOŞ GELDİNİZ" genel ifade olduğu için kalabilir. Tercih: 02 ile tutarlı olsun diye ekran içeriği PiXeL zeminiyle değiştirilir |
| **04** | **İşletmeye satış (iç mekân):** kafe ve salonda büyük ekran. "Tüm işletmeler, iç ve dış mekân, satış ve kiralama" | `video/img-1435.mov` (1920×1080, −90° dönüşlü, yani 1080×1920 dikey). Yeni kare tam çözünürlükte çıkarılır (`video_araclari.py kareler`, 4–9 sn) | **Maç yayını telif riski taşır** (S Sport logosu, skor tabelası, #ElClasico, saha kenarı reklamları). Logoyu bulanıklaştırmak yetmez, çünkü görüntünün kendisi lisanslı yayın. **Ekran içeriği tamamen değiştirilir:** PiXeL marka zemini ya da müşterinin kendi tanıtım içeriği kullanılır. Bu mümkün değilse oyuncular, skor ve logolar seçilemeyecek kadar ≥ 30 px bulanıklaştırılır. Sol alttaki kişinin başı kadrajdan çıkarılır |
| **05** | **Süreç ve teklif çağrısı:** "Randevu → Ücretsiz keşif → Kurulum → Teknik destek", 81 ilde randevulu, Kayseri merkezli. Seriyi kapatan CTA | `video/video-1.mp4` (1080×1920). Showroom ve ofis LED duvarı, 2–5 sn arasından yeni kare. Üst bantta ≤ 480 px yüksekliğinde foto, altında 4 adım kartı | Ekrandaki fabrika videosunda kırmızı ambalajlı **üçüncü taraf ürün** görünüyor. Ekran içeriği ≥ 20 px bulanıklaştırılır ya da PiXeL zeminiyle değiştirilir. Masadaki laptop ekranı ve şişe etiketi bulanıklaştırılır. Kişi yok |

**Ekran içeriği değiştirme kuralı:** Değiştirilen ekrana yalnızca PiXeL logo SVG'si, kılavuz renkleri ve LED ızgarası konur.
Fiyat, ölçü veya teknik özellik konmaz. Bu, gerçek kurulumun gerçek ekranıdır, ekran yeniden boyutlandırılmaz ya da büyütülmez.
Böylece "fotoğraftaki ekran gerçekte olduğundan büyük gösterildi" türünden yanıltıcı bir izlenim oluşmaz.

**İzin notu (müşteriye gidecek, yayın öncesi):** 02 ve 03, HZPC lansmanından çekilmiş fotoğraflar. Ekran içeriğini değiştirmiş ve kişileri
çıkarmış olsak da mekân ve etkinlik tanınabilir. Müşteriden şu teyit alınır: "Bu etkinlik fotoğraflarını kendi reklamınızda kullanma izniniz var mı?"
Müşteri HZPC'den **yazılı izin** alırsa fotoğraflar ekran içeriği değiştirilmeden "referans" olarak kullanılabilir. Bu daha güçlü bir kanıt olur,
ama yazılı izin gelmeden logolu sürüm yayınlanmaz. İzin gelmezse yedek plan: 02 için `pixel-tanitim` çekiminin balo salonu kareleri, 03 için totem detay kırpması (mekân görünmeyecek şekilde).

### Metin kuralları (metin-yazari)
- Yalnızca `pixel.md` bölümündeki teyitli ifadeler kullanılır: kiralama, satış, reklam verme, tüm etkinlik ve organizasyonlar,
  iç ve dış mekân, tüm işletmeler, **ücretsiz keşif**, Kayseri merkezli ve **81 ilde randevulu**, **kurulum ve teknik destek dahil**.
- **Yazılmaz:** ölçü, piksel aralığı, parlaklık, fiyat, teslim süresi, "canlı yayın", "saniyeler içinde güncelleme", "7/24", "etkinlik boyunca yanınızda",
  "modüler kurulum", düğün ve konser ile ilgili spesifik vaatler (fotoğrafla desteklenmiyor).
- 04'te "iç ve dış mekân" yazılabilir (teyitli), ama fotoğraf iç mekân. Başlık dış mekân vaadini öne çıkarmaz, alt metinde geçer.
- Karakter sınırları (Poppins Bold 96 px, 936 px metin genişliği): **başlık satır başına ≤ 17 karakter, en fazla 2 satır**. Üst etiket (kod dahil) ≤ 32 karakter.
  Alt metin ≤ 110 karakter, en fazla 3 satır (28 px). CTA hapı ≤ 26 karakter. 05'te adım kartları ≤ 22 karakter, tek satır.
- Kod sistemi (PX-xx) metin yazarından gelir. Müdür kontrolü: kodlar 5 görselde tutarlı ve sıralı olmalı, anlamsız jargon olmamalı,
  başka bir markanın ürün koduyla karışmamalı. Kod tek başına anlam taşımaz, mutlaka başlıkla birlikte okunur.
- CTA'lar: 01 ve 05 "WhatsApp'tan teklif alın" türünde. 05'te "Ücretsiz keşif için randevu alın" teyitli olduğu için **artık kullanılabilir**.
- Instagram açıklaması: ✨ yok, `#pixelled` yerine `#pixelxnetwork`, teyitli ifadeler ve PX kodları.

### inceleme-3'ten devreden geçerli notlar
| Not | Durum v3'te |
|---|---|
| 1 — teyitsiz vaatler | Müşteri yanıtıyla büyük ölçüde kapandı. Kalan yasaklar yukarıdaki "Yazılmaz" listesinde. **Hâlâ geçerli** |
| 2 — 03'te "7/24" tekrarı ve panel boşluğu | Konu düştü ("7/24" reddedildi). Panel ile CTA arası **48 ± 8 px** ölçüsü tüm seri için geçerli |
| 3 — 01'deki anlamsız LED duvarı | Ana görsel artık gerçek kurulum fotoğrafı. LED ızgarası yalnızca aksesuar (≤ %15 alan). Görsel ile CTA arası 48 ± 8 px |
| 4 — 05'te satış müşterisi süreçte yok | 4 adım hem satışa hem kiralamaya uyar: Randevu · Ücretsiz keşif · Kurulum · Teknik destek. Kart yükseklikleri eşit |
| 5a — `#0F1422` kılavuz dışı ton | Ölçülüp `pixel.md` tablosuna eklenir ya da `#131A2B` ile değiştirilir. **Hâlâ geçerli** |
| 5b — info@/sales@ ve WhatsApp | KARAR 1 ve 2 ile kapandı |
| 5c — açıklama emojisi ve hashtag | Hâlâ geçerli |

### Görsel kurallar (grafik-tasarimci)
- Kimlik `pixel.md` ile birebir uygulanır: logo SVG'si sol üstte, yanında `DIGITAL DISPLAY NETWORK`, ince ayraç, Poppins, kılavuz HEX'leri, altta gradyan şerit.
- Fotoğraf kartı: 16 px köşe, 1 px `#232A3B` kenar. Fotoğrafa renk filtresi uygulanmaz, sadece hafif pozlama ve beyaz dengesi düzeltmesi yapılır.
  Kafe ve showroom karelerinin sıcak tonu korunur, bu sahicilik kanıtın bir parçası.
- Fotoğraf üzerine metin konmaz. Metin koyu zemin alanında olur (ders 7'nin genişletilmiş hâli). Kod chip'i fotoğraf köşesinde kalabilir: `#151A27` zemin, ≥ 20 px.
- Kaynak kareler en fazla 1,2× büyütülür. Fazlası gerekiyorsa kart küçültülür. Hiçbir fotoğraf ölçeklemeden dolayı bulanık görünmez.
- Güvenli alan: yanlar 72 px, iletişim satırının alt kenarı y ≤ 1290. Render sonrası taşma kontrolü yapılır (ders 8, müdür talimatı).

### Sıra ve sorumlular (en az ajan)
1. **metin-yazari** (paralelde devam ediyor): PX kod sistemi + 5 görselin metni + açıklama → `metinler-v3.md`. Kabul ölçütü: yalnız teyitli ifadeler, karakter sınırları tutuyor.
2. **grafik-tasarimci** (1 ile paralel başlayabilir): medya işleme (kare çıkarma, kırpma, bulanıklaştırma, ekran içeriği değiştirme) → `medya-isleme.md`, ardından 5 görselin render'ı.
   Metin 1'den gelir. Kare çıkarmada `video_araclari.py` kullanılır, video-editoru gerekmez.
3. **ajans-muduru**: inceleme-4.
4. Müşteriye **"önizleme"** olarak gönderilir. İzin notu ile birlikte. Yayına geçiş izin teyidine bağlı.
Strateji, video ve finans ajanları bu turda gerekmez.

### Başarı ölçütleri (inceleme-4 bunlara göre puanlanır)
1. Marka kapısı: logo SVG, Poppins, yalnız kılavuz HEX'leri (`#0F1422` çözüldü), iletişim satırı KARAR 1–2'ye uygun ve 5/5 görselde birebir.
2. 5/5 görselde **gerçek PiXeL kurulumu** ana görsel. Hiçbir illüstrasyon ekran temsili kullanılmaz, kalp ve "7/24" yok.
3. Fotoğraflarda okunabilir **üçüncü taraf logosu, yayın görüntüsü veya tanınabilir yüz yok**. `medya-isleme.md` her müdahaleyi listeliyor.
4. Metinde teyitsiz ifade **sıfır** (müdür satır satır `pixel.md` ile karşılaştırır).
5. Her görsel 1–2 saniyede tek bir şey anlatıyor: 01 üç hizmet · 02 sahne · 03 karşılama · 04 işletme · 05 nasıl başlarım. Her birinde tek CTA var.
6. PX kodları 5 görselde tutarlı, yan yana tek seri gibi duruyor (`karsilastirma.png`).
7. Teknik: 1080×1350, taşma yok, güvenli alan uygun, fotoğraf ölçekleme ≤ 1,2×, Türkçe karakter hatasız.
8. Müşteri puanı hedefi **≥ 4/5** (ders 5). Müdür puanı ≥ 85 tek başına yeterli değil.

### Riskler
- **Etkinlik fotoğrafı izni** (02, 03): yayını durdurabilir. Yedek medya planı yukarıda.
- **Düşük çözünürlük** (01, 720p kaynak): kart küçük tutulur. Müşteriden ham çekim (telefon orijinali) istenebilir.
- **Ekran içeriği değiştirme fazla "mockup" görünebilir:** perspektif, parlaklık ve yansıma doğal görünmeli (04'te ekranın zemin yansıması da düzeltilir). Doğal görünmüyorsa bulanıklaştırma seçeneğine dönülür.
- **Brief sapması:** düğün ve konser ayrı görsel olmaktan çıktı. Gerekçe: gerçek medya yok, teyitli kapsam "tüm etkinlikler". Bu değişiklik müşteriye raporda açıkça söylenir.
  Müşteri düğün görseli isterse ve gerçek düğün fotoğrafı gönderirse 02 ya da 03 ile değiştirilir.

### Uygulanan dersler
5 (müşteri puanı esas), 6 (başlık karakter sınırı), 7 (ekran üstünde küçük yazı yok), 8 (kart taşma kontrolü),
9 (kimlik ve detay sorulmadan üretim yok: bu plan yalnız teyitli verilere dayanıyor), 10 (varsayımla kimliğe onay yok),
11 (teyitsiz vaat yayını durdurur, izin teyidi de aynı kapı).
