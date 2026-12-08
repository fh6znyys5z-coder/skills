# KURGU v2 — PiXeL Reels "Pikselden sahneye" (PX-06) · tretman + shot listesi · 2026-12-08 · Video Yönetmeni

> Yerine geçtiği dosya: `kurgu.md` (v1, video-editörü; tarih kaydı olarak kalır). Bu dosya 3D'nin doğrudan
> keyframe'leyeceği, editörün doğrudan bindireceği tek zaman çizelgesidir.
> Kaynak: `inceleme-10-reels-animatik.md` (6 not), `inceleme-9-seri.md` (02 salon notları), `inceleme-7` (beyan, T2 bandı,
> CTA), `plan-v5.md`, `referans-arastirma.md` (ilke 1/5/7/9), `markalar/pixel.md`, `dersler.md` 15–17, `kiyas.md`.
> Kilitli kalan ses kareleri (v1'den): f10 · f31/39/47/55 · f79 · f106/121/136 · f193 · f196 · f256–270 · f271.
> Değişen ses kareleri: kararma f166–186 (v1 f166–190), yeni: salon havası f121–186, nefes f187–195, döngü f346–360.

---

## A. Tretman
**Fikir (marka sesiyle aynı cümle):** "Pikselden sahneye." PiXeL'in en küçük birimi, logosunun X'i, bir salonun ışığına dönüşür ve yine X'e döner.
**Tek hareket:** logodaki mavi X'in orta pikselinden salonun arka-ortasına kadar **tek kesintisiz log-mesafe geri çekilme** (0,05 m → 17,3 m, 346×).
**Neden bu hareket:** ürünün modüler doğasını kendiliğinden anlatır. Piksel → X → kabin → duvar → sahne. Her ölçek sıçramasında bir fiziksel olay olur (yanma, kilitlenme, kararma, açılma) ve izleyici yazı okumadan "bu ekran parçalardan kurulur ve bir salonu yönetir" anlar.
**Ajansı ayıran üç fikir (ekranda okunur olmalı, V1'in kaldığı yer):**
1. **Kabinler kadraj içinde birleşip duvarı kurar.** Kabinler kamera ile duvar arasındaki hacimden, kendi yuvalarına giden görüş ışını üzerinde gelir. Bu yüzden yuvası ekranda hiçbir karede siyah boşluk kalmaz (v1'deki f110 tek kare dolma hatası yapısal olarak biter).
2. **Aydınlık salon görülür, sonra kararır.** f136–166 masalar, örtüler, mumlar ve sahne eteği %40 salon ışığında okunur. f166–186 ışık iner, f187–195 yalnız mumlar ve bekleme ızgarası kalır, f196 ekran salonu yeniden aydınlatır.
3. **X'ten başlayan döngü.** f31–58 arasında X'in 13 noktası tık tık yanar (logodaki X ile aynı 5×7 desen). f256–270 logo oluşur, X yine mavidir. f346–360 son kart X'in orta noktasına iner, f360 görüntüsü f1'in kendisidir.
**Görüntü dili:** 100 mm makro → 40 → 35 → 28 mm. Dikeyler düz (yalnız lens shift). Işık: f1–166 sıcak salon ışığı (2700 K kove/aplik) ve soğuk piksel; f196 sonrası tek anahtar ışık ekran. Renk: `#06070C` siyah noktası, ekran `#1F7BFF / #22D3EE / #8B5CF6` (dalgada camgöbeği+mor ≥ %40), sıcak yalnız mum ve kove. Post reçetesi (inceleme-7 kural 6): bloom 0,3, vinyet 0,18–0,22, gren 0,012 her karede yeni.
**Ses dili:** sentetik orijinal ses (inceleme-10 not 5 reçetesiyle, gürültü temelli mekanik olaylar). 55 Hz uğultu + nabız; olaylar yalnız görüntü olayına bağlı. Müzik yok. Döngü için uğultu f360'ta f1 seviyesinde.
**Yazı dili:** Poppins Bold, beyaz + vurgu `#3D8EFF`. 2 ara yazı (T1, T2), beyan, son kart. Hepsi Y2 saydam katman, görüntüye gömülmez (ders 4).
**Üretim yolu: hibrit.** Y1 CGI f1–270 (270 kare, kahraman hareket) + Y1 tek taşmalı kare (f271–345 arka plan, post'ta 2.5D push-in) + Y2 HTML (T1, T2, beyan, son kart, eşleşen geçiş, X döngüsü f346–360). Gerekçe: fikri taşıyan saniyeler CGI, durağan imza bölümü CGI'de 75 kare × ~250 sn = ~5 sa harcıyordu (`render-plani.md`).
**Kıyas:** `kiyas.md` F1–F3 (fiziksel birleşme, markaya birebir X döngüsü, ölçülmüş ışık kurgusu).
**Riskler:** salon 02 ONAY'ına bağlı (not 4); moiré f95–140 (ölçek koşusu daha erken uzaklaşıyor); T1 bandında gelen kabinler; render süresi (ölçülmedi, `render-plani.md`); V1 tur 2/2 (asama-kapilari: bu tur da kalırsa müdür yolu değiştirir).

---

## 0. Teknik çerçeve
| | |
|---|---|
| Süre | 12,000 sn = **360 kare**, `frame_start=1`, 30 fps; `t = (f−1)/30` |
| Ana oran | 1080×1920; türetilen: 1:1 (kırpım + Y2 yeniden yerleşim), 16:9 **yok** (§6) |
| Vuruş ızgarası | 60 BPM = 30 kare; mekanik olaylar 15 karelik yarım vuruşta |
| Güvenli alan | reklam kademesi: üst 270, alt 670 (yazı y ≤ 1250), yan 65 px · kapak 3:4: y 240–1680 |
| Plan yapısı | tek plan f1–270 (Y1) · eşleşen geçiş f271–280 (ekran logosu → kart logosu, Y2) · imza f271–345 (Y1 taşmalı tek kare + Y2) · döngü f346–360 (Y2 → f1 karesi) |
| Kapak karesi | **f20** (0,633 sn), yazısız, P0 tam yanık (kancanın tepesi f13 + 7 kare) |
| Sahne | `sahne/sahne_reels.py` (02 duvarı: 18×10 kabin, 9×5 m, kabin 0,5 m; P0 = X'in orta noktası, kabin (CI,CJ)) |
| Ölçek kuralı | Yatay görüş H = d × 20,25 / lens (sensör 36 mm dikey). Ölçüler yalnız modelleme içindir, hiçbir yazıya girmez |

## 1. Plan tablosu
| # | Kareler | Süre | Amaç (tek yeni bilgi) | Kadraj · lens · f-stop | Kamera · easing | Işık / içerik olayları (kare) | Yazı | Ses (kare) | Yol | Sınıf | Risk |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **P1 Kanca** | 1–60 | 0,00–1,97 | "Bu gerçek bir LED pikseli ve yanıyor" | makro, P0 merkezde · 100 mm · f/8 · odak P0 | log-mesafe 0,05 → 0,13 m, f1'de hareketli (Vector) + ±1,2 mm yana kayma (paralaks) | f1 P0 %5 (die'lar ve maske seçilir) · **f10–13 yanma %115** · f18 %100 · X kolları: f31 iç çapraz 2, f39 iç çapraz 2, f47 dış 4, f55 en dış 4 (her biri 3 karede 0→1) → **f58 X tam** · f55'ten dalga, bant dışı %12 bekleme | — | f1 uğultu (tam seviye) · **f10 tık** · f31/39/47/55 X tıkları | Y1 | B | plastik görünüm (not 3), marka mavisinin patlaması |
| **P2 Birleşme** | 61–150 | 2,00–4,97 | "Piksel bir kabinin, kabin bir duvarın parçası; duvar elle kurulur" | P0 merkezde · 100 → 40 → 35 mm · f/8 → 4 · odak duvar düzlemi | ölçek koşusu: 0,13 m → **f106 3,75 m → f121 5,7 m → f136 7,6 m → f150 9,0 m**; hız tepesi f80 (whoosh f79), f106'dan sonra belirgin yavaşlama (kilitler yavaşlarken okunur) | dalga f55–105 (R 6 mm → 0,40 m, ince bant) · **kabin halkaları kadraj içinde: halka 1 f106, halka 2 f121, halka 3 f136** (görüş ışını yolu, 18 kare ease-in + 2 kare 2 mm oturma) · halka ≥ 4 f138–150 (dikeyde kadrajda) · oturan kabin 4 karede %0 → %60 bekleme · X f121–150 bekleme seviyesine söner · duvar içeriği f150'ye kadar düz bekleme (içerik ızgarası yok) · maske 1 → 0 (f95–136, moiré) | **T1** | whoosh f53–89 (tepe f79) · nabız f61/91/121 · **kilit f106 / f121 / f136** (+2, +4 küçük) | Y1 | C | moiré, T1 bandında hareket, kabinin kadraj dışında kalması |
| **P3 Salon** | 151–195 | 5,00–6,47 | "Bu bir salon; ışıklar iniyor" | duvar + alt yarıda masalar · 35 → 34 mm · f/4 → 3,5 | 9,0 → 10,0 m (f166) → 11,2 m (f195), yavaş sürüklenme; f150'den sonra x P0 → 0, z P0Z → 2,45, shift 0 → 0,75·K02 | **f136–166 salon %40 (sıcak)**: sıra üst kenarları, örtüler, mumlar, sahne eteği, tavanın üst kenardaki sıcak yıkaması seçilir · içerik bekleme ızgarası f150–166 belirir · **f166–186 kararma** (salon %40 → %5, duvar %60 → %4) · **f187–195 nefes**: mumlar sabit + bekleme ızgarası %3–5, tam karanlık ≤ 9 kare | **T2** satır 1 | salon havası f121–166 yükselir, f166–186 kesilir · **düşüş f166–186** · whoosh f180–195 (tepe f193) | Y1 | C | kove/pilastr portre kadrajda görünmez (yönetmen notu, sapma 1) |
| **P4 Doruk** | 196–270 | 6,50–8,97 | "Ekran salonu yönetir" (filmin en parlak anı) | 34 → 28 mm · f/2,8 · ekran üst üçte bire | 11,5 m (f196) → **17,3 m (f270) ease-out varış** (02 kamerası) | **f196 açılış**: tarama çizgisi üst → alt f196–205, f205 %125 → f212 %100, pozlama f199 −0,3 EV → f212 0 · dalga içeriği (camgöbeği + mor ≥ %40) · ışık pus içinde sandalye sırtlarından geçer · **f256–270 içerik → nokta-matris logo** (X `#1F7BFF`) | **T2** satır 2, beyan | **f196 darbe + parlama** · nabız f196–256 · whoosh f253–271 (alçalan) · serpinti f256–270 | Y1 | C–D | pus maliyeti, mum lekesi (not 4) |
| **P5 İmza** | 271–345 | 9,00–11,47 | Kim, ne söz, ne yapmalı | f270 kadrajı · 28 mm | **Y1 tek taşmalı kare** (%115) + post push-in 1,00 → 1,07 (f276–345, ease-in-out; 17,3 → ~16,2 m eşdeğeri) | arka plan: f270 içeriği, **logo kanalı 0** (logo ekrandan "kalkar") · post pozlama f271 0 → f280 −1,5 EV · **f271–280 eşleşen geçiş**: ekrandaki logo dikdörtgeni → kart logosu (Y2) | **Kart**, beyan | **f271 kart tık + alçak darbe** · nabız yok, uğultu sabit | Y1 (1 kare) + Y2 | A | eşleşen geçişte logo çiftlenmesi (bkz. §2) |
| **P6 Döngü** | 346–360 | 11,50–11,97 | "X'e dönüş" | kart logosu → X orta noktası | Y2: kart logosu X'in orta noktası etrafında log-ölçekle büyür (×16, f346–358); arka plan f346–352 `#06070C`'ye iner | X orta noktası f360'ta f1'deki P0 ile aynı yer ve boyda (≈ 260 px genişlik, merkez) · f354–360 Y2 → **f1 render karesi** çapraz geçiş, nokta %100 → f1'in %5'i | metinler f346–350 çıkar | yükselen "içeri çekiş" whoosh f346–360 (tepe f358) · uğultu f360 = f1 seviyesi | Y2 | A | döngü dikişi (f360 ↔ f1 yan yana kontrol) |

Yapı: kanca f1–60 (kanca olayı f10 = 0,30 sn ≤ 0,5 ✓) · birleşme · salon · **doruk f196 = %54** · nefes f187–195 (0,3 sn) ✓ · imza f271–345 = 2,5 sn ≥ 2 ✓.

## 2. Keyframe tablosu
### 2a. Kamera (`log_d` Bezier auto clamped; konum.y ve odak her kare pişirilir — mevcut betik yöntemi)
| Kare | t | mesafe d | ln d | lens | H (yatay görüş) | f-stop | x | z | shift_y | Not |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0,000 | 0,050 m | −3,00 | 100 | 1,0 cm | 8 | P0X − 1,2 mm | P0Z | 0 | **Vector** (ilk karede hareket) |
| 60 | 1,967 | 0,130 m | −2,04 | 100 | 2,6 cm (X 5×7 nokta kadrajda) | 8 | P0X + 1,2 mm | P0Z | 0 | eğim korunarak hızlanma (FREE tutamaç, mevcut) |
| 80 | 2,633 | 0,60 m | −0,51 | 70 | 17 cm | 8 | P0X | P0Z | 0 | hız tepesi (whoosh f79) |
| 106 | 3,500 | 3,75 m | 1,32 | 40 | 1,90 m (halka 1 = 1,5 m kadrajda) | 5,6 | P0X | P0Z | 0 | halka 1 kilidi |
| 121 | 4,000 | 5,70 m | 1,74 | 37 | 3,12 m (halka 2 = 2,5 m) | 4,5 | P0X | P0Z | 0 | halka 2 kilidi |
| 136 | 4,500 | 7,60 m | 2,03 | 35 | 4,40 m (halka 3 = 3,5 m) | 4 | P0X | P0Z | 0 | halka 3 kilidi |
| 150 | 4,967 | 9,00 m | 2,20 | 35 | 5,21 m | 4 | P0X | P0Z | 0 | not 2: ≥ 6 m ✓ |
| 166 | 5,500 | 10,0 m | 2,30 | 34 | 5,96 m | 3,5 | → | → | → | not 2: ≥ 9 m ✓; kararma başlar |
| 196 | 6,500 | 11,5 m | 2,44 | 34 | 6,85 m | 2,8 | (mevcut) | 2,45 | 0,75·K02 | açılış (mevcut değer korunur) |
| 270 | 8,967 | 17,3 m (D_VARIS) | 2,85 | 28 | 12,5 m | 2,8 | 0 | 2,2 | K02 (−0,143) | **ease-out varış** (mevcut) |
- Hız (Δln d / kare): f1–60 0,016 · f60–80 0,077 · f80–106 0,070 · f106–121 0,028 · f121–136 0,019 · f136–150 0,012 · f150–166 0,007 · f166–196 0,005 · f196–270 0,0055 → ease-out. **Monoton artan, geri tepme yok**, betikteki monotonluk uyarısı açık kalır.
- f270 sonrası CGI anahtarı render edilmez (P5 tek kare, P6 Y2). Taşmalı kare: lens 28/1,15 = **24,35 mm**, 1242×2208, shift_y = K02/1,15; merkez 1080×1920 kırpımı f270 kadrajına eşit olmalı (f270 ile fark ≤ 1 px, 3D kontrol eder).

### 2b. Kabinler (not 1)
| Kanal | Değer |
|---|---|
| Patlatılmış konum | Yuvanın merkezi L ile kameranın **kilit karesindeki** konumu C(F) arasındaki doğru üzerinde, duvardan Δ uzakta: halka 1 Δ = 0,8 m · halka 2–3 Δ = 1,0 m · halka ≥ 4 Δ = 0,6 m. Üstüne radyal dışa 0,05 m ve 6–10° dönme (tek eksen). Eski "radyal +0,25 m" kalkar |
| Hareket | F−18 → F ease-in (hızlanarak çarpar), F'de dönme 0, F → F+2 2 mm oturma (mevcut). Halka içi kademe 0/2/4 kare (halka 1–3) |
| Görünürlük | Kabin kendi yuvasının görüş ışınında geldiği için ekrandaki izdüşümü yuvasını hep örter: **tek karede dolan siyah boşluk olamaz**. Kamera f88'de ~1,2 m'de iken halka 1 kabinleri kameranın 0,4 m önünde: kadraj kenarından giren koyu, bokehli siluet (not 1'in istediği) |
| Kasa | 9 mm alüminyum kenar (bevel, ince parlama), arka yüz kablo + kilit mandalı (dönerken görünür), yüz bekleme %0 → %60 (F+1 → F+6). Komşu yanık piksel ve X ışığı kenarlarda sıyırma ışığı yapar |
| Ekran içeriği | f88–150 düz bekleme (pikseller `#131A2B` %12, içerik ızgarası **yok**: 0,25 m'lik içerik hücreleri kabin ölçeğinde "dev piksel" okunup ölçeği bozuyordu). Bekleme ızgarası (`icerik/reels-bekleme.png`) f150–166 %0 → %100 belirir |
| Kabul | f100, f106, f118, f121, f133, f136'nın her birinde ≥ 3 hareketli kabin kadraj içinde (betik izdüşüm tablosu basar); kilit karesinde hareket biter; 2× kırpımda kabin derzleri fiziksel derz (kenar, gölge) okunur, görüntü ızgarası değil |

### 2c. Işık ve içerik (shader kanalları; mevcut adlar)
| Kanal | Kare → değer (easing) |
|---|---|
| `p0` | f1 0,05 · f9 0,05 (C) · f13 1,15 (ease-in) · f18 1,00 (ease-out) · f121 1,00 · f150 bekleme |
| X kolları (n1–n4 → 13 nokta) | n1 f31, n2 f39 (iç çaprazlar, ikişer: (−1,+1)(+1,−1) ve (+1,+1)(−1,−1)); n3 f47 (±2,±2 dört nokta); n4 f55 (±2,±3 dört nokta); her biri 3 karede 0 → 1 (ease-out); f121 → f150 bekleme. Desen = logodaki X (SVG satır 0–6, sütun 10–14) |
| Dalga `lnR`, `bant` | f55 ln 0,006 · f105 ln 0,40 (SO) · f118 söner; bant genişliği R×0,15; bant dışı %12 bekleme. **f60 ortalama luma ≤ 45/255** |
| Maske (moiré) | f1–95 1,0 · f106 0,6 · f121 0,15 · f136 0 (ekrandaki adım 3 px'in altına f~104'te iniyor; eski f130–200 aralığı geç kalıyor) |
| Salon ışıkları (kove, aplik, avize) | f1–166 %40 (02 değerleri × 0,4) · f186 %5 (ease-in-out) · sonra sabit |
| Duvar genel (`genel`) | f1–166 1,0 · f186 0,07 (ease-in-out) · f196 tarama |
| Mumlar | **sabit** (kararmaz; nefes karelerini siyahtan kurtaran ışık) · son ayar 64 örnekte leke testi f250 |
| Tarama, açılış, şaftlar, ekran takviyesi | mevcut anahtarlar (f196–212) korunur. Ekran takviye f106–166 anahtarları kararma sonuna (f186) kaydırılır |
| Pozlama | f196 0 · f199 −0,3 · f212 0 (render) · f271 0 → f280 −1,5 EV (**post**, taşmalı kare üzerinde) |
| Logo | f256–270 piksel başına 0–14 kare gecikme (mevcut) · taşmalı karede logo = 0, dalga f270 durumunda |
| Işık ölçütleri | f187–195 her kare ort. luma ≥ 8/255, p99 ≥ 60 · **f205–212 ort. luma ≥ 40, p99,5 ≥ 230** · filmin en yüksek ortalama lumalı karesi f196–215 aralığında |

### 2d. Eşleşen geçiş ve döngü (Y2, grafik-tasarımcı + editör)
- f271: kart logosu (SVG, `logo-pixel-acik.svg`) ekrandaki logonun f270 dikdörtgenine (ölçülen: w 332 · h 83,5 · merkez (540; 585,3), bkz. §8 d) birebir oturur; arka plan aynı karede logosuz taşmalı kareye geçer → logo ekrandan "kalkar". f271–280 aynı merkez hattında 520 px'e ölçeklenir ve y 520–700'e yerleşir (ease-in-out). Kontrol: f270, f271, f275, f280 yan yana.
- f346–358: logo, X'in orta noktası (SVG x 258, y 64,5 + 9) etrafında ×16 log-ölçek (her kare eşit oran) büyür; diğer metinler f346–350 çıkar; arka plan f346–352 `#06070C`'ye iner.
- f354–360: X orta noktası (≈ 260 px, merkez) → `animatik|render/0001.png` karesine çapraz geçiş; nokta parlaklığı %100 → %5. f360 ile f1 yan yana açıldığında fark yalnız gren.

## 3. Yazı tablosu (metinler kilitli kaynaktan; yönetmen yalnız zaman ve konum verir)
| Kod | Metin (kaynak) | Kelime | Giriş · tam okunur · çıkış (kare) | Okuma kuralı | Konum (1080×1920) | Font · renk |
|---|---|---|---|---|---|---|
| T1 | "Işık da bir / **malzemedir.**" (karar.md, plan-v5) | 4 | giriş f100–106 (opaklık + 24 px yukarı, 2. satır +3) · **f106–151** · çıkış f151–157 | 46 kare = 1,53 sn ≥ 1,5 ✓ | x 96, y 300–500, 88 px | Poppins Bold `#FFFFFF` / `#3D8EFF` |
| T2 | "Salon kararır," / "**ekran başlar.**" (karar.md) | 4 | satır 1 giriş f166–175 · satır 2 giriş f196–205 (açılışla aynı kare) · **f205–256** · çıkış f256–263 | 51 kare = 1,70 sn ✓ (satır 1 yalnız f175–196 da okunur) | x 96, **y 960–1170** (inceleme-7) | aynı |
| Beyan | `Temsilî 3D görselleştirmedir.` (inceleme-7 kilidi) | 3 | f151–157 giriş · sabit · f346–350 çıkış | 6,3 sn ✓ | x 96, y 1205–1235, 26–28 px | Poppins Regular `#9AA4BD` %80 |
| Kart | PiXeL logo (SVG) · "Görünürlük **Gelecektir.**" · "WhatsApp'tan PX-06 yazın." · [WA] 0532 696 72 99 (pixel.md, inceleme-7) | 2 + 3 + 1 = 6 (CTA ≤ 4 ✓) | logo f271–280 (eşleşen geçiş) · slogan f273–278 · CTA f275–280 · numara f277–282 · **f282–345** · çıkış f346–350 | 64 kare = 2,13 sn ≥ 6 × 0,3 = 1,8 sn ✓ (kart toplam f271–345 = 2,5 sn ≥ 2 ✓) | logo y 520–700 (520 px, ortalı) · slogan y 820–900 (72 px) · CTA y 1010–1060 (36 px) · iletişim y 1110–1160 | slogan beyaz / `#3D8EFF`; CTA `#FFFFFF`; ikon resmî WA, tek renk `#CFD6E6` |
- Bant ölçütleri (3D sağlar, yönetmen ölçer): T1 bandı (x 96–700, y 300–500) f100–157 ort. ≤ %15, p95 ≤ %35. T2 bandı (x 96–760, y 960–1170) f175–263 ort. ≤ %15; f166–175 (satır 1 girişi, salon hâlâ %40'a yakın) ort. ≤ %20, aşarsa satır 1 girişi f172'ye kayar.
- Gölge: %25 yumuşak gölge (bulanıklık 24 px, ofset 0). Kutu, gradyan bandı yok. Teknik değer hiçbir yazıda yok.
- Yazısız sürüm: T1, T2, beyan ve kart metinleri yok; **logo eşleşen geçişi ve X döngüsü kalır** (logo yazı değil, imza görüntüsüdür).

## 4. Ses olayları (video-editörü `ses_tasarla.py` JSON'una çevirir; reçete inceleme-10 not 5)
| Kare | t (sn) | Olay | Tür | Kazanç (göreli) | Görüntü karşılığı |
|---|---|---|---|---|---|
| 1–360 | 0–12 | uğultu 55 Hz + 110/165 Hz harmonik + oda havası | `ugultu` | taban; **f1'de giriş yok** (≤ 5 ms), **f360'ta f1 seviyesi** (döngü); f187–195 −6 dB; f196 +4 dB sıçrama | ekran enerjisi |
| 10 | 0,300 | tık (2–4 ms bant geçiren gürültü + mekanik gövde, tonal ≤ 15 ms) | `tik` | doruktan ≥ 6 dB düşük (telefon sim.) | P0 yanar |
| 31 · 39 | 1,000 · 1,267 | küçük tık (çift, 2 kare arayla) | `tik` | −8 dB | X iç kolları |
| 47 · 55 | 1,533 · 1,800 | küçük tık (dörtlü kısa serpinti, 1'er kare) | `tik`/`serpinti` | −8 dB | X dış kolları |
| 53–89 | 1,73–2,93 | yükselen whoosh, tepe **f79** | `whoosh yon=yukari` | −4 dB | ölçek koşusu |
| 61 · 91 · 121 | 2,0 · 3,0 · 4,0 | nabız | `nabiz` | −10 dB | ritim |
| 106 · 121 · 136 | 3,5 · 4,0 · 4,5 | **kilit** (gövde transienti + 30 ms sonra mandal), +2 ve +4 karede küçük kilitler | `kilit` | −3 dB | halka 1/2/3 oturur |
| 121–166 | 4,0–5,5 | salon havası (geniş oda tonu, pembe gürültü + uzun yansıma), yükselir | `ugultu` (gürültü) | −18 → −12 dB | salon kadraja girer |
| 166–186 | 5,5–6,17 | **düşen ton** 220 → 55 Hz + salon havası sönümü | `dusus` | −6 dB | salon kararır |
| 180–195 | 5,97–6,47 | yükselen whoosh, tepe **f193** | `whoosh yon=yukari` | −5 dB | açılış öncesi gerilim |
| 187–195 | 6,2–6,47 | nefes (yalnız uğultu −6 dB) | — | — | karanlık |
| **196** | 6,500 | **darbe** (120–400 Hz doyurulmuş harmonik katman) **+ parlama** (detune harmonik + gürültü nefesi, tremolo yok) | `darbe`, `parlama` | **0 dB (filmin tepesi; telefon sim.'de en yüksek an)** | ekran açılır |
| 196–256 | 6,5–8,5 | nabız | `nabiz` | −10 dB | — |
| 253–271 | 8,4–9,0 | alçalan whoosh | `whoosh yon=asagi` | −8 dB | kamera iner |
| 256–270 | 8,5–8,97 | piksel serpintisi (10 küçük tık) | `serpinti` | −12 dB | içerik → logo |
| **271** | 9,000 | kart tık + alçak darbe | `tik`, `darbe` | −4 dB | logo ekrandan kalkar |
| 346–360 | 11,5–11,97 | "içeri çekiş": ters (yükselen) hava whoosh, tepe f358, f360'ta kesilmez, uğultuya karışır | `whoosh yon=yukari` | −8 dB | X'e iniş → f1 |
Ölçüt (not 5): telefon simülasyonunda (200 Hz yüksek geçiren) en yüksek an f196, f10 tıkından ≥ 6 dB yüksek; hiçbir olayda > 20 ms tonal çınlama yok; −14 LUFS ±1, ≤ −1,5 dBTP; senkron ±1 kare. Döngü: wav son 50 ms ile ilk 50 ms arasında seviye farkı ≤ 1 dB (dikişsiz).

## 5. Animatik V2 ve look-dev ayarları
| | Animatik V2 (V1 tur 2) | Look-dev / son |
|---|---|---|
| Çözünürlük | 270×480 (Y1), Y2 katmanları 1080'de üretilip 540×960 birleşimde ölçeklenir | 1080×1920 (%100) |
| Örnek / ışık yolları / hacim / MB | 8 / 2 / kapalı / kapalı. Ölçüm kareleri (luma, bantlar) için f60, f187–195, f205–212 ayrıca **540×960, 32 örnek** tek kare | `render-plani.md` bölge ayarları |
| Kareler | Y1 f1–270 (270 kare ≈ 12 dk) + taşmalı tek kare (540×960) + Y2 f271–360 | look-dev: f1, f13, f20, f60, f121, f160, f191, f205, f250, taşmalı kare |
| Çıktı | `animatik-v2/kareler/`, `pixel-reels-animatik-v2.mp4` (kılavuzlu + kare no), `-temiz.mp4`, `-yazisiz.mp4`, 390 px telefon önizlemesi | `lookdev/` + `lookdev-karsilastirma.png` |

**Yönetmen ön kontrolü (müdüre gitmeden, Read ile; biri kalırsa geri döner):**
1. `kiyas.md` §4 kareleri: F1, F2, F3 yazısız/sessiz temiz sürümde görünüyor.
2. f1 siyah değil, die'lar ve maske seçiliyor; f10 yanma tıkla aynı karede; f13/f20 2× kırpımda "gerçek LED makro".
3. Kabin kabulü (§2b) ve izdüşüm tablosu; f100–110'da tek karede dolan boşluk yok.
4. Işık ölçütleri (§2c son satır) sayısal tablo hâlinde.
5. T1/T2 bant ölçütleri; yazılar okuma süresinde; beyan–T2 çakışması yok.
6. f270/f271/f280 eşleşen geçiş; f360 ↔ f1 yan yana; döngüde ses dikişi.
7. Ses: telefon sim.'de tepe f196; olaylar kılavuz kare numarasıyla ±1.

## 6. Oran türetme
| Plan | 1:1 (1080×1080) | 4:5 akış önizlemesi (y 285–1635) | 16:9 |
|---|---|---|---|
| P1 | merkez kırpım y 420–1500 (P0 merkezde) | otomatik, P0 merkezde ✓ | **üretilmez**: brief'te 16:9 yok; dikey kaynaktan türetilemez (1,78× büyütme), ayrı kamera render'ı ≈ +15 sa (24 sa sınırını aşar). Müşteri isterse ayrı iş/teklif |
| P2 | merkez kırpım | ✓ | — |
| P3–P4 | kırpım penceresi ekranı izler: f150 y 420 → f270 y 150 (ease-in-out, editör anahtarlar) | ekran üst üçte bir y 285 içinde kalmalı (f270'te ölçülür) | — |
| P5–P6 | Y2 yeniden yerleşim (logo 440 px, metinler 1:1 düzeninde) | kart öğeleri y 520–1235 ✓ | — |
| Yazılar | T1/T2/beyan 1:1'de y bantları yeniden (Y2), aynı zamanlama | — | — |
Kapak: f20 9:16 ve 3:4 (y 240–1680) alanda P0 merkezde, yazısız.

## 7. Sürüm notları
- v1 (`kurgu.md`, 2026-12-08, editör): animatik V1 → inceleme-10 REVİZYON 68.
- **v2 (bu dosya)**: kamera f80–166 yeniden anahtarlandı (f106 3,75 m / f150 9 m / f166 10 m); kabin yolu görüş ışınına alındı; X 13 noktası (f31–58); içerik ızgarası f150'ye ertelendi; maske f95–136'ya çekildi; kararma f166–186, nefes f187–195; P5 tek taşmalı kare + post push-in; P6 X döngüsü (yeni); T1 f100–157; kart zamanlaması sıkılaştırıldı; ses: salon havası, döngü whoosh, uğultu dikişsiz. Kilitli ses kareleri değişmedi.

## 8. v2.1 kararları (2026-12-08 · Video Yönetmeni · kaynak: `sahne/notlar-v2.md`, `sahne/kk-v2-135x240.png`)
Bu bölüm §1–§6 ile çelişirse bu bölüm geçerlidir. Betik: `sahne/sahne_reels_v2.py`.

**(a) Nefes f187–195: ölçüt kalır, ışık artar. Işığı mumlar değil ekran taşır.**
- Ölçüt değişmez: her kare ort. luma ≥ 8, p99 ≥ 60. Gerekçe: telefonda 5,6 ortalama siyah kare gibi okunur. Nefes "tam karanlık" değil, "salon karardı, ekran bekliyor" anıdır. f196 açılışının kontrastını taşıyan şey 9 karelik karanlık değil, kararmanın kendisidir (f166–186).
- Işık kaynağı **bekleme ızgarası**: `nefes=0.2 → 0.3`. Mum gücü 1 W'ta kalır, çünkü artarsa mum lekesi ve sıcak ton büyür ve doruktaki tek sıcak noktalar bozulur. Sahne şeridi eklenmez, yeni bir ışık kaynağı fikri bulandırır.
- p99'a 135 px'te dokunulmaz, çünkü küçük parlak noktalar bu çözünürlükte ortalanıp kayboluyor. Karar 540×960 / 32 örnek ölçümüyle verilir (f187, f191, f195). Ortalama < 8 kalırsa `nefes=0.4` yapılır, üst sınır budur: f186'dan f187'ye ızgara sıçraması görünmemeli (f186/f187 RMSE). p99 < 60 kalırsa tek adım `mum_guc` 1 → 1,5 W yapılır, f250 leke testi zorunlu olur.

**(b) Doruk f205–212: pus, T2 bandında yükseklikle kısılır.** Zamanlama ve ölçüt değişmez.
- T2 kaydırılmaz. Satır 2 girişi f196–205 açılışla aynı vuruşta. f212'ye kayarsa tam okuma süresi f212–256 = 44 kare = 1,47 sn olur ve 1,5 sn kuralı kalır.
- Ölçüt gevşetilmez, çünkü bant ≤ %15 kuralı beyaz yazının okunurluğu içindir.
- Uygulama: pus yoğunluğuna **yükseklik gradyanı** verilir (3D kararı: `pus_alt` argümanı, ör. z < 1,2 m'de yoğunluk ×0,3, 1,2–2,0 m arası yumuşak geçiş). T2 bandı (y 960–1170) f205'te sıra ve masa seviyesine düşüyor. Şaftlar ekran yüksekliğinde pusu korur, doruk ortalamasının asıl kaynağı oradadır. Ekran uzayında maske ya da post'ta yerel karartma **yok**, çünkü pus fiziksel kalmalı.
- Kabul (540×960, pus açık): f205/f208/f212 için ort. ≥ 40, T2 bandı ≤ %15, p99,5 ≥ 230. p99,5 < 230 kalırsa yalnız ekran yayımı yükselir (`doruk=2.0 → 2.3`), pus artmaz. Bant hâlâ %15 ile %20 arasında kalırsa gradyan alt sınırı 1,5 m'ye çıkar. Bu tek tur sonra da kalırsa yönetmene döner.

**(c) Varış kamerası: `varis=kurgu` (17,3 m · z 2,2 · K02). Kapalı karar.**
- 02 hâlâ revizyonda, hareketli bir hedefe bağlanılmaz. Reels 02 ile salonu (geometri, malzeme, ışık) paylaşır, kadrajı paylaşmaz. 17,3 m tüm sıraları ve mumları kadraja alır, bu da "ekran salonu yönetir" bilgisini taşır (kk f270: ekran üst üçte birde, sıralar okunuyor). Logo ölçümü (d) bu kamerayla yapıldı. `cam_y=-17.5` argümanı kalır. 02 ONAY'ı yalnız salon modülünün sürümünü kilitler, varış kamerası yeniden açılmaz.

**(d) f270 logo = 332 px (ölçüldü). Video editörüne eşleşme notu:**
- `yazi/kaynak/pixel-reels-yazi.html` ve `pixel-reels-imza-yazisiz.html`: `LOGO_BAS = {cx:540, cy:585, w:332}` olur. Genişlik zaten 332; **yalnız cy 594 → 585** (ölçülen merkez 585,3). `LOGO_SON` değişmez (520 px, cy 610).
- Kontrol: SVG en/boy oranı ile ölçülen 331,8 × 83,5 (3,97) karşılaştırılır. Fark > %2 ise yükseklik değil genişlik eşlenir, cy merkezde kalır. Animatik V2 f270 karesi üstüne f271 kart logosu %50 bindirilir: kenar kayması ≤ 2 px (1080 ölçeği), çift logo görünmemeli. f270 / f271 / f275 / f280 yan yana bir temas baskısında.
- Değer `varis=kurgu`'ya bağlıdır. Kamera değişirse betik `[F]` satırı yeniden okunur.

**(e) −1,5 EV kararma: ONAY, post perdesinde.** Render pozlama anahtarları yalnız f196 0 → f199 −0,3 → f212 0. f271 0 → f280 −1,5 EV, taşmalı tek kare (R5) üzerinde `yazi/perde` katmanıyla yapılır. R5 tam pozlamada render edilir (push-in ve kararma post'ta, geri alınabilir).

**Ek (02 tasarımcısına, koordinatör iletir):** 02 betiğindeki kove şeridi `_bak()` yönelim hatası (28 m kenar düşeye dönüyor; `notlar-v2.md` D satırı). Reels'te yalnız yönelim düzeltildi.

### Animatik V2 iş listesi (sıralı; CPU: makinede aynı anda tek render, ders 17)
CPU koşulu: ölçüm ve animatik renderları yalnız `cat /proc/loadavg` 1 dk < 3 **ve** `pgrep -f venv-blender` boşken başlar, yani 02/03/05 renderları bittikten sonra. Yük 08:xx'te 8,0 olduğu için şu an render yok. Yoklama ya da uyku yok: seri renderı biten ajan koordinatöre bildirir. Her render `nice 10` ile, arka planda, bir öncekinin bitişinden sonra başlar.

| # | Kim | İş | CPU | Çıktı / kabul |
|---|---|---|---|---|
| 1 | 3D | Betik ayarları: `nefes=0.3` varsayılan, `pus_alt` yükseklik gradyanı, `varis=kurgu` kilit (02 seçeneği kalabilir, varsayılan değişmez) | yok | `notlar-v2.md`'ye satır |
| 2 | Editör | `LOGO_BAS.cy 594 → 585` (iki HTML), SVG oran kontrolü | yok | not satırı |
| 3 | 3D | **Ölçüm kareleri** 540×960 / 32 örnek: f18 (ΔE), f60, f150, f160, f186+f187 (RMSE), f187, f191, f195, f205, f208, f212. Pus açık ve kapalı. Luma, p99, p99,5, T1/T2 bant tablosu | **tek render** | `sahne/olcum-v2/` + sayısal tablo. (a)/(b) kabulü burada kapanır. Kalırsa (a)/(b)'deki tek adım uygulanır, yalnız o kareler yeniden alınır |
| 4 | 3D | `tasma=1.15 logo=0` tek kare (540×960) + `[G]` kontrolü (merkez kırpım ile f270 farkı ≤ 1 px) | tek render, 3'ten sonra | `animatik-v2/tasma_f270.png` |
| 5 | 3D | **Animatik V2** `mod=animatik bas=1 son=270` (270×480, 8 örnek, pus yok) | tek render, 4'ten sonra (~12 dk) | `animatik-v2/kareler/0001–0270.png`, `[A]`/`[C]` izdüşüm tablosu |
| 6 | Editör | Y2 katmanları (`html_kareler.py --seffaf`, f100–360) | Chrome. 5 **bittikten sonra** (aynı anda render yok) | `yazi/katman`, `katman-yazisiz` |
| 7 | Editör | Birleşim: Y1 + taşmalı kare (push-in, perde −1,5 EV) + Y2 + ses v2 → kılavuzlu (kare no) / temiz / yazısız mp4 + 390 px telefon önizlemesi. f270/271/275/280 ve f360↔f1 temas baskıları. T1/T2 bant ölçümü 270×480 üzerinde yalnız yön gösterir; kabul 3. adımın tablosundan alınır | ffmpeg, 6'dan sonra | `animatik-v2/pixel-reels-animatik-v2*.mp4` |
| 8 | 3D | f250 / 64 örnek mum lekesi testi (540×960) | tek render. 7'den sonra ya da editör ffmpeg'i bitmişken | `sahne/olcum-v2/f250-leke.png` |
| 9 | Yönetmen | §5 ön kontrol (7 madde, Read ile) → kalırsa geri döner; geçerse müdüre V1 tur 2 | yok | `yonetmen-notu.md` |

Animatik V2 bu kararlarla alınır. Look-dev ve render-plani ölçümü (§3 orada) V1 tur 2 ONAY'ından ve 02 ONAY'ından sonra yapılır. R4 komutuna `pus_alt` ve `nefes` argümanları eklenecek.
