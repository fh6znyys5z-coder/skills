# Video Editörü notu: Reels PX-05, ses V2 ve yazı katmanı V2 · 2026-12-08

> Girdi: `inceleme-10-reels-animatik.md` (not 5 ses, not 6 yazı), **`kurgu-v2.md` (§2d, §3, §4; bu dosya kurgu.md'nin yerine geçer)**, inceleme-7 (beyan, T2 bandı, CTA), karar.md, markalar/pixel.md, v5 final tipografi (`gorseller/v5/final/kaynak/html`).
> Durum: ses ve yazı katmanları hazır. **Animatik V2 bindirmesi 3D animatik V2 kareleri gelince yapılacak** (koordinatör kararı). Komut aşağıda.

## 1. Ses (not 5): `ses/`
| Dosya | İçerik |
|---|---|
| `pixel-reels-ses-v2.wav` | yeni iz, 48 kHz / 24 bit, 12,000 sn |
| `pixel-reels-olaylar-v2.json` | olay listesi, kurgu-v2 §4'e göre (`_kare` alanı her olayın karesi) |
| `pixel-reels-ses-v2-olcum.md` / `.json` | ölçüm raporu (telefon simülasyonu, olay tablosu, tonal çınlama, döngü dikişi) |
| `pixel-reels-ses-v1-olcum.md` | eski izin aynı ölçümle karşılaştırması |
| `pixel-reels-ses-spektrum-v1-v2.png` | spektrogram, üstte v1, altta v2 |
| `pixel-reels-ses-v2-dalga.png`, `.tarif.json` | dalga görseli ve tekrar üretim tarifi |

**Lisanslı SFX:** bu ortamda erişilebilir, lisansı belgeli bir kütüphane yok. inceleme-10'daki yedek yol uygulandı, yani tamamen sentetik orijinal ses. Örnek, loop ya da kütüphane sesi yok. Instagram'da "orijinal ses" olarak yayınlanır.

**Yöntem:** `hareket-tasarimi/scripts/ses_tasarla.py` içine yeni bir **katmanlı motor** eklendi (`"motor": "katmanli"`). Olay reçeteleri şöyle:
- tık: 2–4 ms bant geçiren gürültü patlaması, kenar "snap"i, T60 6–12 ms modal doku ve gövde
- kilit: gövde transienti, 30 ms sonra mandal (metal modlar T60 ≤ 14 ms)
- doruk `acilis`: çatlama, perde düşüşlü sub, doyurulmuş 120–400 Hz katmanı, elektrik çıtırtısı, tarama zip'i, yükselen hava, pad. Pad detune edilmiş harmoniklerden ve gürültü nefesinden oluşur, tremolo yok
- son kart `vurgu`: önden şişen hava, yumuşak tap, gövde ve doyurulmuş sub. kurgu-v2'deki "kart tık + alçak darbe" bu olayla karşılandı
- salon havası `hava`: kurgu-v2'de f121–186 arasına eklenen olay
- uğultu: `dongu: true` ile periyodik bileşenler ve dairesel gürültüden kurulur, böylece döngü dikişsiz olur

| Ölçüt (inceleme-10 not 5 + kurgu-v2 §4) | v1 | **v2** |
|---|---|---|
| Entegre / gerçek tepe | −14,1 LUFS / −2,0 dBTP | **−14,2 LUFS / −1,6 dBTP** ✓ (≤ −1,5) |
| Telefon simülasyonunda en yüksek an (HP 200 ve 300 Hz) | 0,33 sn (kanca) | **6,64–6,78 sn = f200–204, doruk** ✓ |
| Doruk − kanca, HP 200 Hz (tepe / 50 ms / 400 ms) | −9,4 / −7,8 / −2,1 dB | **+9,3 / +15,2 / +18,9 dB** ✓ (≥ 6) |
| Doruk − kanca, HP 300 Hz | −11,6 / −12,9 / −5,0 dB | **+9,8 / +15,2 / +20,7 dB** ✓ |
| Enerjinin 150 Hz altındaki payı (toplam / doruk penceresi) | %89 / %97 | **%50 / %36** |
| Tonal çınlama (transient olaylarda, > 20 ms) | v1 tık sinüsü ≈ 45 ms (aynı ölçümle) | **hiçbirinde yok** ✓ |
| Her olayın telefonda maskeleme marjı | — | **+3,3 … +23 dB** (en düşük: kararma, salon havasının tepesinde) |
| Senkron (ana transientler) | +2 ms (sınırlayıcı gecikmesi) | **0–1,5 ms** ✓ (gecikme giderildi) |
| Döngü: son 50 ms − ilk 50 ms | −6,6 dB | **+0,5 dB** ✓ (≤ 1), dalga biçimi dikişte sürekli (sıçrama −31 dB) |

Kazançlar kurgu-v2 §4'teki göreli değerlerin birebir karşılığı değil. Hepsi telefon simülasyonunda ölçülerek ayarlandı. Sıralama korundu: doruk > kilitler ≈ kararma > kanca > küçük olaylar. Kanca tıkı bilerek tepe değeri düşük, gövdesi tok tasarlandı: doruktan ≥ 6 dB aşağıda kalması gerekiyor, buna rağmen telefonda zeminden +16 dB sıyrılıyor. Kurgu-v2'nin istediği dağılım uygulandı: X tıkları f31/33 ve f39/41'de çift, f47–50 ve f55–58'de 1'er kare arayla dörtlü.
Yeniden üretim: `python3 <hareket-tasarimi>/scripts/ses_tasarla.py ses/pixel-reels-olaylar-v2.json -o ses/pixel-reels-ses-v2.wav --rapor ses/pixel-reels-ses-v2-olcum.md --dalga ses/pixel-reels-ses-v2-dalga.png`. Sonuç deterministiktir (tohum 6), bit düzeyinde aynı çıkar.

## 2. Yazı katmanı (not 6): `yazi/`
| Klasör / dosya | İçerik |
|---|---|
| `kaynak/pixel-reels-yazi.html` | T1, T2, beyan, son kart, logo eşleşen geçişi, X döngüsü. Kare tabanlı `kareCiz`, deterministik |
| `kaynak/pixel-reels-imza-yazisiz.html` | yazısız sürüm: yalnız logo geçişi ve X döngüsü (kurgu-v2 §3 son madde) |
| `kaynak/pixel-reels-perde.html` | post perdesi `#06070C`: f271→280 −1,5 EV, f346→352 tam siyah |
| `kaynak/bindir.py` | bindirme betiği: taban + perde + katman + f354–360 arasında f1 karesine çapraz geçiş + ses |
| `katman/`, `katman-yazisiz/`, `perde/` | 1080×1920 şeffaf PNG, 0001–0360 |

**Metinler** kilitli kaynaklardan alındı, yeni metin yazılmadı:
- T1 "Işık da bir / **malzemedir.**" ve T2 "Son sırayı / **ekran öne alır.**" (müşteri revizyonu 2026-12-08; eskisi "Salon kararır, / ekran başlar.")
- beyan `Temsilî 3D görselleştirmedir.` (inceleme-7)
- kart: logo SVG `logo-pixel-acik.svg`, "Görünürlük **Gelecektir.**", "WhatsApp'tan PX-05 yazın." ve CTA'nın yanında camgöbeği ok (v5 CTA dili), resmî WhatsApp glifi `#CFD6E6` + 0532 696 72 99

**Tipografi:** v5 final diliyle aynı. Poppins Bold, satır aralığı 1.0, harf aralığı −0.025em; 1. satır beyaz, 2. satır `#3D8EFF`. Gölge %25, 24 px bulanıklık; kutu ya da bant yok.
- T1 ve T2: 88 px, x 96. T1 y 300–476, T2 y 960–1136 (bant 960–1170 ✓)
- beyan: 26 px, `#9AA4BD`, %80 opaklık, y 1205–1235
- slogan 68 px y 820; CTA 36 px y 1010; iletişim 32 px y 1110. Hepsi y ≤ 1250 ve yanlardan ≥ 65 px içeride

**Zaman (kurgu-v2 §3):**
- T1: 1. satır f100–104, 2. satır f103–106 (+3 kare; vurgu satırı f106 kilidiyle oturur). Tam okunur f106–151 = 1,53 sn. Çıkış f151–157
- T2: 1. satır f166–175, 2. satır f196–205. Tam okunur f205–256 = 1,70 sn. Çıkış f256–263
- beyan: giriş f151–157, çıkış f346–350
- kart: logo f271'de ekrandaki logo dikdörtgenine birebir oturur, f271–280 arasında 520 px'e ve merkez y 610'a ölçeklenir (ease-in-out). Slogan f273–278, CTA f275–280, numara f277–282 aralığında girer. Kart tam okunur f282–345 = 2,13 sn (6 kelime için gereken 1,8 sn). Metinler f346–350 arasında çıkar
- döngü: logo, X'in orta noktası etrafında f346–358 arasında ×16 log-ölçekle büyür; nokta 16 → 260 px, merkez 540/960 olur. Perde f352'de tam siyah. f354–360 arasında f1 karesine çapraz geçiş yapılır (bindir.py)
- giriş hareketleri: opaklık + 24 px yukarı, ease-out. Çıkışlar: opaklık + 8 px, ease-in

**Açık kalan, 3D'ye bağlı iki değer:**
1. `LOGO_BAS`: şu an animatik V1'in f270 ölçümü (harf kutusu 332 px, merkez 540/594). kurgu-v2'ye göre ≈ 360 px olmalı ve 3D bunu f270'te ölçüp verecek. Değer gelince yazi.html'de **yalnız bu satır** değişir, ardından katman yeniden üretilir (~4 dk).
2. Perde: kurgu-v2'de −1,5 EV bir post işlemi, bu yüzden perde katmanında tutuldu. 3D bunu render içinde yaparsa `--perdesiz` kullanılır, ama o durumda f346–352 kararması da düşer. Bu yüzden perdenin yalnız f271–280 kısmı çıkarılmalı.

**Kontrol:** f106, 205, 271, 280, 300, 346, 352, 358 ve 360 karelerini V1 tabanı üzerinde Read ile açtım. f271'de kart logosu ekrandaki logonun üstüne tam oturuyor. f280 ve sonrasında V1 tabanında ekrandaki logo kart logosunun arkasında hayalet gibi görünüyor. Bunu V2'nin logosuz taşmalı karesi (kurgu-v2 §2c) giderecek; V1'de bu bir test kalıntısı. f358 ve f360'ta X'in orta noktası merkezde ≈ 260 px. T1 ve T2 bantlarda, beyanla çakışma yok.

## 3. Animatik V2 bindirmesi (3D kareleri gelince)
```
Y=.../gorseller/v5/reels/yazi/kaynak; R=.../gorseller/v5/reels
python3 <hareket-tasarimi>/scripts/kare_birlestir.py $R/animatik-v2/kareler -o /tmp/taban.mp4 --boyut 540x960 --ses-ham $R/ses/pixel-reels-ses-v2.wav
python3 $Y/bindir.py /tmp/taban.mp4 $R/animatik/pixel-reels-animatik-v2.mp4 --boyut 540x960 --ses $R/ses/pixel-reels-ses-v2.wav --kilavuz
python3 $Y/bindir.py /tmp/taban.mp4 $R/animatik/pixel-reels-animatik-v2-temiz.mp4 --boyut 540x960 --ses $R/ses/pixel-reels-ses-v2.wav
python3 $Y/bindir.py /tmp/taban.mp4 $R/animatik/pixel-reels-animatik-v2-yazisiz.mp4 --boyut 540x960 --ses $R/ses/pixel-reels-ses-v2.wav --yazisiz
```
Bindirmeden sonra yapılacaklar:
- `bilgi` ve ebur128 ile ölçüm
- f1, 10, 13, 20, 106, 121, 136, 196, 205, 270, 271, 275, 280, 300, 346, 352, 358 ve 360 karelerini Read ile açmak; f270/f271/f280 ve f360↔f1 karelerini yan yana koymak
- 390 px telefon önizlemesi üretmek

## 4. Kalıcı yetenek (hareket-tasarimi skill'i)
- `ses_tasarla.py`: katmanlı motor (v2) eklendi. Yeni türler: `acilis`, `vurgu`, `hava`; uğultuda `dongu`; üst düzeyde `giris_ms` / `cikis_ms`.
- Yeni ölçüm: `--rapor` ve `--olc`. Telefon simülasyonu 200/300 Hz, doruk−kanca farkı, maskeleme marjı, tonal çınlama, döngü dikişi.
- Yumuşak kırpıcı eklendi. Sınırlayıcıya `latency=1` verildi: 2 ms'lik ses gecikmesi giderildi. Bu düzeltme `kare_birlestir.py --ses` yolunu da etkiler.
- Geri uyum: `motor` alanı olmayan eski JSON'lar aynı ffmpeg motoruyla çalışır. Tek fark, gecikme düzeltmesinin sınırlayıcı çıktısını da değiştirmesi; eski iz bu yüzden bit düzeyinde aynı çıkmaz. Düzeltme eklenmeden önce yapılan testte iz birebir aynıydı.
- `references/ses-tasarimi.md`: motor karşılaştırması, reçete tablosu, ölçüm ve kabul ölçütleri, kanca↔doruk dengesi dersleri. `SKILL.md`'ye bir satır eklendi.

## 5. Revizyon: T2 metni, CTA PX-05, LOGO_BAS · 2026-12-08
- Kaynak değişiklikleri (yazi/kaynak/*.html): T2 "Son sırayı / **ekran öne alır.**", CTA "WhatsApp'tan PX-05 yazın.", `LOGO_BAS {cx:540, cy:508, w:398}` (3D, sahne_reels_v2 [F] f270).
- Katmanlar yeniden üretildi (8 dk, `--is 2`; perde f246'da Chrome 180 sn zaman aşımı → aynı komutla `--is 1` devam):
  `python3 <video-produksiyon>/scripts/html_kareler.py kaynak/pixel-reels-yazi.html katman --sure 12 --fps 30 --boyut 1080x1920 --seffaf --is 2` (aynısı imza-yazisiz → katman-yazisiz, perde → perde)
- **T2 ölçümü** (alfa > 8, gölge dahil, f166–263 birleşik kutu): x 88–715, y 961–1140. Sağ kenar payı 365 px (≥ 65 ✓), T2 bandı 960–1170 içinde ✓, alt UI (y > 1580) ile 440 px aralık ✓. Punto/izleme değişmedi (88 px, −0.025em, stil kilidiyle aynı). CTA f300: x 260–815 ✓.
- Taban: 3D'nin `taban/` dizisi (f1–270 = animatik-v2/kareler bit düzeyinde aynı; f271–360 tasma_f270 push-in, %7 smoothstep f276–345) → `kare_birlestir.py taban -o taban2.mp4 --boyut 540x960 --ses ses/pixel-reels-ses-v2.wav --ses-ham`.
- Bindirme: §3'teki üç `bindir.py` komutu (`--kilavuz`, temiz, `--yazisiz`). Üçü de 540×960, 360 kare, 12,000 sn, H.264 + AAC; ebur128 I −13,6 LUFS, tepe −2,0 dBFS (AAC sonrası).
- `animatik-v2/temas-v2-bindirme.png`: temiz sürümden f106, 230, 270, 271, 275, 280, 300, 358, 360 (`select … tile=9x1`). f270→f271 logo oturuşu Read ile kontrol edildi, kayma görünmüyor.
- `ses/*.json`: yalnız `_not` etiketi PX-06 → PX-05 (olaylar-v2, ses-v2.tarif). Ses yeniden sentezlenmedi.

## 6. Son post ve teslim (1080×1920) · 2026-12-11
- **Taban** (`yazi/kaynak/taban_son.py`, büyük ara dosyalar scratchpad'de): f1–270 `render/ana`, f271–360 `tasma_f270.png` merkez kırpım (81,144; f270 ile hizalama 0/0 px) + push-in 1,00→1,07 (f276–345 smoothstep, Lanczos alt piksel kutusu). Post: `cgi-render/scripts/post.py` algoritması, bloom 0,3 (eşik 0,55), vinyet 0,20, gren 0,012 (tohum = kare no, her karede yeni). −1,5 EV ve f346–352 kararması `yazi/perde`'de kaldı. 360 kare, 3 işçi, 3 dk.
  `python3 yazi/kaynak/taban_son.py render/ana $S/taban-son --is 3` → `ffmpeg -framerate 30 -i $S/taban-son/%04d.png -c:v libx264 -crf 4 -pix_fmt yuv444p -vf scale=out_color_matrix=bt709 (+bt709 etiketleri) $S/taban-son.mp4`
- **Bindirme**: `python3 yazi/kaynak/bindir.py $S/taban-son.mp4 teslim/pixel-px05-reels-9x16.mp4 --ses ses/pixel-reels-ses-v2.wav --ilk $S/taban-son/0001.png` (+ `--yazisiz` → `-yazisiz.mp4`).
- **bindir.py düzeltmeleri (iki hata, animatik V2 sürümlerinde de vardı):**
  1. Renk matrisi: örtük dönüşümler BT.601 ile kodlayıp BT.709 etiketliyordu. Doygun bölgede R −6, B +4 kayma ölçüldü. Artık giriş `in_color_matrix=bt709` → gbrp, overlay `format=gbrp`, çıkış `out_color_matrix=bt709`. Sonuç: PNG'ye göre −1…−2 (normal 4:2:0 kaybı).
  2. Döngü dikişi: `trim/loop` yolu bu grafikte tabanın **2.** karesini veriyordu (f360 = f2, f1 ile fark 3,4/255). Yeni seçenek `--ilk PNG` eklendi. Bununla f360↔f1 ortalama farkı 0,56 (p99 4), yani yalnız gren/kodlama farkı kalıyor.
- Ölçüm: iki dosya da 1080×1920, 30 fps, 360 kare, 12,00 sn, H.264 High yuv420p BT.709, AAC 48 kHz; **−13,6 LUFS, −2,0 dBTP**. Boyutlar 7,6 MB ve 7,4 MB.
- `teslim_denetle.py ... --sure 11.9-12.1 --rapor teslim/teslim-kk.md` → **Genel: GEÇTİ** (iki dosya). Ana kopya (--ana) yok, SSIM ölçülmedi.
- Kapak: `teslim/pixel-px05-kapak-9x16.png` (f20 taban PNG'si, kayıpsız; f20'de katman yok) ve `-3x4.png` (y 240–1680, 1080×1440).
- Temas: `teslim/temas-son.png` (`yazi/kaynak/temas.py`).
- **Read kontrolünde görülen kusurlar (yönetmene, kare numarasıyla):**
  - f271: kart logosunun konumu f270 ile örtüşüyor (kayma yok). Ancak f270'teki ekran logosunun koyu zemini taşmalı karede yok. Dalga hücreleri f271–275'te "P" ve "i" harflerinin arkasında aniden beliriyor; logo kalabalıklaşıyor ve sıçrama görünüyor.
  - Nefes f186–196: ort. luma 6,6–7,6 (ölçüt ≥ 8), p99 21 (ölçüt ≥ 60). Ham render f187/191/195 değerleri 7,8 / 7,5 / 7,1, yani açık render kaynaklı; vinyet ~0,2 düşürüyor.
  - f186–196: sahneye yakın parlak telefon ekranları T2 1. satırı "Son sırayı" ve beyanla çakışıyor (f190, f193–196).
  - Doruk f205/208/212: ort. 23,3 / 21,3 / 19,8 (ölçüt ≥ 40), p99,5 196 / 191 / 188 (ölçüt ≥ 230). Ham render 25,0 / 22,9 / 21,4. Filmin en parlak karesi f57; ölçüt f196–215 aralığını istiyor.
  - Son kart metni katmandan geldiği gibi: "Etkinliğinizi anlatın →" ve "Referans kodu: PX-05". Not §2'deki "WhatsApp'tan PX-05 yazın." değil. Katmanlar talimat gereği yeniden üretilmedi.

## 7. V3 revizyonu post (inceleme-14 madde 2/3/4/6) · 2026-12-11
- Girdi: `render/ana/0179–0203` yeniden render (yakın telefonlar sönük). Taban yeniden kuruldu (`$S/taban-v3`, 360 kare, 3 işçi, 2 dk 44 sn).
- **Pozlama eğrisi** (`yazi/kaynak/taban_son.py` → `ev(f)`, `pozla()`): post'tan önce, doğrusal ışıkta, #06070C'nin altı dokunulmaz (siyah noktası korunur), EV > 0'da omuz (doğrusal 0,55 → 0,955). Eğri: f34→40→60→66 **−0,2** · f80→88 giriş, **+0,6** plato, **çıkış f138→150** (brief f150→160'tı; +0,6 ile f150 = 31,6, doruk f204 = 28,3'ü geçiyordu; madde 3 hedefi öncelikli tutuldu) · f179→187 giriş, **+0,5** f187–196 · f196→230 0,5·(1−t²).
- **Perde** (`yazi/kaynak/pixel-reels-perde.html`): `#plaka` x 296–784, y 426–598, köşe 28, blur 14 px, #06070C %70 (f271) → 0 (f280, eio). Yalnız f271–279 yeniden üretildi: `html_kareler.py kaynak/pixel-reels-perde.html perde --sure 12 --fps 30 --boyut 1080x1920 --seffaf --kareler 271-280 --is 1`. f280 eskisiyle bit düzeyinde aynı.
- Komutlar: `taban_son.py render/ana $S/taban-v3 --is 3` → ffmpeg (§6 ile aynı, crf 4 yuv444p bt709) → `bindir.py $S/taban-v3.mp4 teslim/pixel-px05-reels-9x16.mp4 --ses ses/pixel-reels-ses-v2.wav --ilk $S/taban-v3/0001.png` (+ `--yazisiz`). Kapaklar f20'den yenilendi (f20'ye EV yok; eskisiyle aynı). `temas.py … 270 20 60 106 150 190 193 205 250 270 271 300 360`.
- Ölçüm (ort. luma, sRGB Rec.709; taban / teslim temiz, yazı dahil): f60 24,8/24,1 · f106 4,3/6,9 · f121 9,7/12,1 · f190 6,5/7,6 · f193 6,2/7,4 · f205 26,6/28,5 · f210 22,8/24,9 · f271 12,6/12,0 · f275 12,6/12,9. **En parlak kare f204** (28,3 / 30,3); f57 artık 25,4. Taban p99,5 en yüksek 234 (≤ 250). Döngü dikişi f360↔f1 0,56.
- Ölçütler: doruk ≥ 40 **tutmadı** (f205–212 taban 26,6–22,0). Nefes ≥ 8 **tutmadı** (taban 6,1–6,6; pikselin yarısı tam siyah, #06070C altı korunduğu için +0,5 EV ~+0,7 kazandırır; taban 8 için ~+1,3 EV gerekir).
- teslim_denetle: iki dosya **GEÇTİ** (12,00 sn, −13,6 LUFS, −2,0 dBTP).
- **Rötuş (müdür 2. bakış):** T2 bandı ±60 px yakınındaki 3 küçük telefon ekranı (f190'da x 369–387/204–225/103–122) `taban_son.py` → `retusla()` ile post'tan önce kapatıldı. Konum `yazi/kaynak/retus-t2.json`'da (render/ana'dan eşikle izlendi, kare→merkez 2. derece uyum, artık ≤ 7 px). Kutu +9 px pay, kenar sigma 4, dolgu çevre halkasının karanlık medyanı. Ağırlık f181→184 açılır, f199→202 kapanır. Yalnız f181–202 yeniden üretildi (`--aralik 181-202`, `$S/taban-v3r`) → yeniden bindir (temiz + yazısız) → temas-son → teslim_denetle **GEÇTİ**. Teslimde nefes f190/193: 7,4/7,3.
