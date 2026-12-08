# 3D iş paketi — Reels PX-06 animatik V2 · 2026-12-08 · Video Yönetmeni → 3d-hareket-tasarimcisi

Zaman çizelgesi: `kurgu-v2.md` (tek kaynak). Notlar: inceleme-10 1–4 (3D), 6'nın 3D kısmı. Dosya: `sahne/sahne_reels.py`.
**Render kuralı:** seri renderların (02/03/04/05) bitmesini bekle; aynı makinede tek Cycles. Betik değişiklikleri (A–G)
CPU gerektirmez, şimdi yapılabilir. Animatik V2 CPU boşalınca. Son render V1 + V2 kapısından sonra (`render-plani.md`).
Teslimde her paket için "yapıldı / ölçülen değer / sapma" satırı (`3d-notu-v2.md`).

## A. Kamera (f1–270) — not 2, not 1'in ön koşulu
- `LOG` listesini `kurgu-v2.md` §2a'ya göre değiştir: f1 0,05 · f60 0,13 · f80 0,60 · f106 3,75 · f121 5,70 · f136 7,60 · f150 9,00 · f166 10,0 · f196 11,5 · f270 D_VARIS. f1 Vector, f60 FREE tutamaç (mevcut yöntem) korunur.
- Lens: f1 100 · f60 100 · f80 70 · f106 40 · f121 37 · f136 35 · f150 35 · f166 34 · f196 34 · f270 28. f-stop: 8 · 8 · 8 · 5,6 · 4,5 · 4 · 4 · 3,5 · 2,8 · 2,8.
- x: P0X ±1,2 mm (f1→f60, mevcut) · P0X f150'ye kadar · 0 f270. z: P0Z f150'ye kadar · 2,45 f196 · 2,2 f270. shift_y: 0 f150'ye kadar · 0,75·K02 f196 · K02 f270 (mevcut).
- Kontrol çıktısı (betik basar): her 5 karede d, lens, H; monotonluk uyarısı açık; f80 civarı hız tepesi.

## B. Makro ve X (f1–150) — not 3
- **SMD yüzeyi (ders: "klavye tuşu" bitecek):** mat, hafif dokulu siyah maske (mikro pürüz, toz yok); piksel satırları arasında gölgelik (louvre) sırtları; her pikselde epoksi kubbe (ince yansıma çizgisi, makro dolgu ışığından); kubbe altında ayrı **R / G / B die'lar** ve bağ telleri 100 mm makroda seçilir. Yuvarlatılmış kare biçim kubbenin ışık yayılımı olarak kalır (seri kuralı).
- `p0`: f1 **0,05** (die'lar ve maske seçilir, kare siyah değil) · f9 0,05 · f13 1,15 · f18 1,00.
- **Renk:** yanık pikselde çekirdek dışı `#1F7BFF`'e ΔE ≤ 10 (f18'de ölç); yalnız çekirdek beyaza yaklaşır. AgX omzuna girmemek için emisyonu düşür ya da renk ön telafisi uygula; `#A0C4FF` patlaması kalkar.
- **X:** `n1–n4` kanallarını logodaki X'in 13 noktasına eşle (SVG X: satır 0–6, sütun 10–14; P0 = satır 3 sütun 12): n1 f31 (−1,+1)(+1,−1) · n2 f39 (+1,+1)(−1,−1) · n3 f47 (±2,±2) · n4 f55 (±2,±3); her biri 3 karede 0→1. X `#1F7BFF`. f121–150 bekleme seviyesine söner.
- **Dalga:** f55–105 ince bant (R×0,15), bant dışı %12 bekleme. **f60 ortalama luma ≤ 45/255.**
- **Maske (moiré):** f1–95 1,0 · f106 0,6 · f121 0,15 · f136 0.
- Kabul: f1, f13, f20 2× kırpımda "gerçek LED makro"; f1 ↔ f13 farkı telefonda tek bakışta; f58'de X'in 13 noktası kadrajda ve okunuyor.

## C. Kabinler (f88–155) — not 1
- Patlatılmış konum: yuva merkezi L ile **C(F)** (kameranın o halkanın kilit karesi F'deki konumu) arasındaki doğru üzerinde, duvardan Δ önde: halka 1 Δ 0,8 m · halka 2–3 Δ 1,0 m · halka ≥ 4 Δ 0,6 m; + radyal dışa 0,05 m; + 6–10° tek eksen dönme. `ofs = (0.25·v, −0.35, 0.25·v)` satırı kalkar.
- Hareket: F−18 → F ease-in, F'de dönme 0, F+2 2 mm oturma (mevcut). Kilit kareleri OTUR {1:106, 2:121, 3:136, 4:140 … 9:150} **değişmez** (ses kilitli).
- Kasa: 9 mm alüminyum kenar (bevel 1 mm, ince parlama), arka yüzde kablo + kilit mandalı; komşu yanık piksel / X ışığı kenarlarda sıyırma ışığı.
- Ekran içeriği: f88–150 düz bekleme (içerik ızgarası yok); `reels-bekleme.png` ızgarası f150–166'da %0→%100.
- **İzdüşüm tablosu (betik basar):** f100, f106, f118, f121, f133, f136 için "hareketli ve kadraj içinde (izdüşüm merkezi %5 kenar payıyla)" kabin sayısı. Kabul: her biri ≥ 3. Ayrıca f96–112 her karede kadrajın siyah (luma < 3) alan oranı; tek karede > %10 düşüş = hata.

## D. Salon: aydınlık → kararma → nefes → açılış (f121–270) — not 2
- Salon ışıkları (kove, aplik, avize — 02'deki hâliyle; `avize` 02 plakasında açıksa burada da açık) f1–166 02 değerlerinin %40'ı, **f166 → f186** %5 (ease-in-out). `genel` f166 1,0 → f186 0,07. Ekran takviye ve aplik anahtarlarındaki f190 → f186.
- **Mumlar kararmaz** (tealight sabit): nefes karelerinin ışığı. Bekleme ızgarası f187–195 %3–5.
- Portre kadrajda f150–166 okunacak öğeler: sıra üst kenarları, beyaz örtüler, mumlar, sahne platformu eteği + ön kenar çizgisi, truss silueti, kadrajın üst kenarında tavanın sıcak yıkaması. (Kove şeritleri x ±4,95 m'de; portrede H ≥ 9,9 m olmadan kadraja giremez, ≈ f230 → yönetmen notu sapma 1; zorlamayın.)
- Açılış (f196–212) mevcut anahtarlar; dalga içeriğinde camgöbeği + mor ≥ %40 (02 notu 2 ile aynı).
- Ölçüt (540×960 / 32 örnek ölçüm karelerinde, tabloyla teslim): f60 ort. luma ≤ 45 · f150 ve f160'ta 2× kırpımda masa/örtü/mum/etek seçiliyor · f187–195 her karede ort. ≥ 8, p99 ≥ 60 · **f205–212 ort. ≥ 40, p99,5 ≥ 230** · en yüksek ortalama luma f196–215'te.

## E. Salon kaynağı — not 4
- Salonu `look-dev/sahne/sahne_02_salon.py`'den **içe aktar** (fonksiyon/modül; kopyalama yok, kamera hariç). Reels için ayrı salon düzeltmesi yapılmaz. 02 ONAY'ından önce animatik V2 02'nin o anki revize modülüyle alınır; son render 02 ONAY'ını bekler.
- Mum lekesi: son ayarda (64 örnek) f250 tek karesi; leke kalırsa mum ışık yarıçapı büyür ya da dolaylı katkı kapanır.
- Kabul: Reels f270 ile 02 plakası yan yana aynı salon.

## F. Yazı bantları ve eşleşen geçiş — not 6 (3D kısmı)
- T1 bandı (x 96–700, y 300–500) f100–157 ort. ≤ %15, p95 ≤ %35 — gelen kabinler bu bantta koyu siluet kalır, yanık X/dalga bandın dışında.
- T2 bandı (x 96–760, y 960–1170) f175–263 ort. ≤ %15; f166–175 ≤ %20.
- f270'te ekrandaki logo dikdörtgeninin piksel koordinatlarını (x, y, w, h; 1080×1920) ver: Y2 eşleşen geçiş buna oturur.

## G. Betik argümanları (render planı bunlara dayanıyor)
| Arg | Davranış |
|---|---|
| `salon=0/1` (vars. 1) | 0: salon koleksiyonları ve ışıkları render'da gizli (R1 f1–60). Duvar, makro dolgu ve P0 çevresi kalır |
| `esik` | `adaptive_threshold` (son: 0,03) |
| `hacim_adim` | `volume_step_rate` (son: 2) |
| `hacim_sekme` | `volume_bounces` (son: 0) |
| `logo=0/1` | 0: logo kanalı zorla 0 (taşmalı kare; dalga f270 durumunda) |
| `tasma` | ör. 1.15: çözünürlük ×tasma, lens /tasma, shift_y /tasma (merkez kırpım = normal kadraj; f270 ile ≤ 1 px fark kontrolü) |
| son mod çıktı | **16 bit PNG**, tohum animasyonsuz, ışık yolları (6,3,3,4,0) |
`bas/son/klasor` mevcut (parca_render sözleşmesi). Varsayılan `ornek=160`, `sis=0.0035` son render komutlarında açıkça ezilir.

## Teslim (animatik V2)
`animatik-v2/kareler/####.png` (270×480, f1–270) · `animatik-v2/tasma_f270.png` (540×960) · ölçüm kareleri `animatik-v2/olcum/` (f60, f150, f160, f187–195, f205–212; 540×960, 32 örnek) · `3d-notu-v2.md` (A–G durum, izdüşüm tablosu, luma tablosu, f270 logo dikdörtgeni, render süreleri). Birleştirme ve yazı/son kart: video-editörü (`kurgu-v2.md` §2d, §3).
