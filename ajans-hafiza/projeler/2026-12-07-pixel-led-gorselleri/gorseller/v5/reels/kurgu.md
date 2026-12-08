# KURGU — PiXeL Reels "Pikselden sahneye" · v5 · 2026-12-08 · Video Editörü

> Kaynak: `plan-v5.md` (Reels tablosu), `referans-arastirma.md` (yön A, ilke 5/9/10), `markalar/pixel.md`,
> `karar.md` (başlıklar kilitli), `trendler.md`, `ajan-talimatlari/video-editoru.md` (güvenli alan, müzik lisansı).
> Yöntem: `plugins/sanal-reklam-ajansi/skills/hareket-tasarimi/` (ritim, kamera sözlüğü, kinetik tipografi, ses).
> **Bu dosya 3d-hareket-tasarimcisinin doğrudan keyframe'leyeceği zaman çizelgesidir.** Değerler animatikte
> görülerek ±%15 ayarlanabilir; **kare numaraları ve ses olayları kilitlidir** (ses izi bunlara göre üretildi).

## 0. Teknik çerçeve
| | |
|---|---|
| Süre | 12,000 sn = **360 kare**, Blender `frame_start=1`, `frame_end=360`, 30 fps |
| Zaman ↔ kare | `t = (f − 1) / 30`, `f = 30·t + 1` |
| Çıktı | 1080×1920 (9:16), kamera `sensor_fit=AUTO`, sensör 36 mm (uzun kenar = dikey) → **yatay görüş = mesafe × 20,25 / odak** |
| Vuruş ızgarası | 60 BPM = 30 kare (sakin, premium); mekanik olaylar yarım vuruşta (15 kare) |
| Plan | **Tek kesintisiz kamera** (one-take); tek eşleşen geçiş: ekrandaki logo → son kart logosu (f271–280) |
| Yazılar | 3D'ye **render edilmez**; video-editoru PNG katman olarak bindirir (§4). 3D'nin görevi yazı bölgelerini karanlık/sakin bırakmak |
| Güvenli alan | Reklam/boost kademesi (brief kullanım türünü belirtmiyor → (a)): üst 270 px, alt 670 px (yazı y ≤ 1250), yanlar 65 px. Kapak: 3:4 orta alan y 240–1680 |
| Sahne düzeni (öneri) | LED duvar düzlemi **y = 0**, ekran −Y'ye bakar; duvar 6,0 × 3,5 m (12 × 7 kabin, 0,5 m kabin), merkez **z = 2,6 m**; kamera −Y tarafında, rotasyon (90°, 0, 0) sabit (dikeyler düz; kadraj ayarı **lens shift** ile) |
| Kahraman piksel P0 | Duvar merkezi (0, 0, 2,6). Ekran içeriği tasarlanırken bitiş logosunun bir nokta-matris modülü P0'a denk gelir → film "logonun bir pikselinden" başlar, logoya döner (döngü kafiyesi) |
| Modelleme ölçüsü (ekranda hiç yazılmaz) | Piksel adımı 3,9 mm, yayıcı yuvarlatılmış kare (`pxlib.mat_led`, `dolu_oran≈0,62`, `kose≈0,25`); kabin 128 × 128 piksel |

## 1. Shot listesi (tek plan, 4 bölüm)
| # | Kareler | Süre | Kamera hareketi · easing | Odak · diyafram | Ekran / sahne içeriği | Yazı (editör) | Ses olayları |
|---|---|---|---|---|---|---|---|
| **P1 Kanca** | 1–60 | 0,00–1,97 | Makro; çok yavaş geri kayma (2,0 → 2,8 cm) + 0,6 mm yana truck (paralaks: maske derinliği görünür). **f1'de kamera zaten hareketli** (ease-in yok) | 100 mm · f/8 · odak P0 | f1: P0 **%35 yanık** (ilk kare siyah değil) → f10–13 yanma %115 (ease-in, hızlı) → f18 %100 (settle). `#1F7BFF`. Komşular f31/39/47/55'te ikişer yanar (`#1F7BFF`/`#22D3EE` dönüşümlü, 3 karede 0→1) | — (kapak karesi f20; yazısız) | f1 uğultu girişi · **f10 tık** (kanca) · f31/39/47/55 küçük tıklar |
| **P2 Açılım** | 61–150 | 2,00–4,97 | **Ölçek koşusu**: log-mesafe geri çekilme 2,8 cm → 1,5 m (f105) → 4 m (f150); f60'tan hızlanır, f105'ten sonra yavaşlar (Bezier, auto-clamped, monoton). Odak uzaklığı 100 → 65 → 50 mm | f/8 → 5,6 → 4 · odak P0 düzlemi | f55–105 yanma dalgası P0'dan dışa (yarıçap 6 mm → 0,40 m, log-keyed) sonra **bekleme parlaklığı**: dalga bandı dışındaki pikseller `#131A2B`/%12. Kabin halkaları patlatılmış konumdan oturur: halka 1 **f106**, halka 2 **f121**, halka 3 **f136** (her halka içinde 0–4 kare kademeli). Oturan kabin 4 karede %0 → %60 bekleme ışığı alır. Halka ≥ 4 f150'de kadraj dışında oturmuş olur | **T1** "Işık da bir / **malzemedir.**" f91–157 (üst bölge) | f53–89 whoosh (tepe f79) · 60 BPM nabız 2,0–5,4 sn · **kilit f106 / f121 / f136** (+2 karede ikişer küçük kilit) |
| **P3 Doruk** | 151–270 | 5,00–8,97 | Geri çekilme sürer 4 m → 14 m (salonun arka-ortası), **ease-out varış f270** (son 20 kare yumuşak oturma). Pedestal 2,6 → 1,8 m. Lens shift +0 → −0,09 (ekran üst üçte bire). Odak 50 → 28 mm | f/4 → 2,8 · odak duvar düzlemi (14 m'de 28 mm f/2,8 derin alan; rack focus **yok**, görünmez olurdu) | Salon (02 dili): tavan şeritleri + avize %40 → **f166–190 %5'e kararır**; duvar bekleme %60 → f190 %6. **f196 ekran açılışı**: tarama çizgisi üstten alta f196–205 → nokta-matris dalga içeriği (`#1F7BFF`/`#22D3EE`/`#8B5CF6`), f205 %125 → f212 %100. Işık sis içinde sandalye sırtlarından geçer. Pozlama tepkisi f199 −0,3 EV → f212 0 | **T2** "Salon kararır," f166 → "**ekran başlar.**" f196; çıkış f256–263. **Beyan** f151–360 sabit | f166 düşen ton · f180–198 yükselen whoosh (tepe f193) · **f196 darbe + parlama** · nabız 6,5–8,5 sn · f253–271 alçalan whoosh |
| **P4 İmza** | 271–360 | 9,00–12,00 | f270'te iniş; f276–345 yavaş push-in 14 → 12 m (ease-in-out), f345–360 sabit | 28 mm · f/2,8 | f256–270 içerik → **nokta-matris PiXeL logosu** (SVG'den piksellenir; her piksel 0–14 kare rastgele gecikmeyle). **f271–280 eşleşen geçiş**: ekrandaki logo dikdörtgeni son kart logosuna ölçeklenir (editör); render f271–280 −1,5 EV kararır | **Son kart** f271–360 (§4) | f256–270 piksel serpintisi · **f271 son kart tık** + alçak darbe · uğultu 11,5 sn'den sona söner (döngü) |

## 2. Kamera keyframe tablosu (doğrudan girilecek değerler)
Kamera konumu doğrudan değil, **log-mesafe sürücüsüyle** anime edilir (2 cm → 14 m = 700×; doğrudan
keyframe hareketi başta donuk, sonda kaçak gösterir). Kurulum:
```
Kamera > Custom Properties: log_d (float)
location.y sürücüsü (Scripted Expression):  -exp(var)      # var = self["log_d"]
Interpolation: Bezier · Handle: Auto Clamped (aksi yazılmadıkça)
```
| Kare | t (sn) | log_d | mesafe | loc.x (m) | loc.z (m) | lens (mm) | f-stop | shift_y | Not / tutamaç |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 0,000 | −3,912 | 0,020 m | −0,0003 | 2,600 | 100 | 8,0 | 0,000 | **Vector** tutamaç (ilk karede hareket var) |
| 60 | 1,967 | −3,576 | 0,028 m | +0,0003 | 2,600 | 100 | 8,0 | 0,000 | Koşu başlangıcı; auto clamped (hızlanma buradan) |
| 105 | 3,467 | 0,405 | 1,50 m | 0,000 | 2,600 | 65 | 5,6 | 0,000 | Kabin ölçeği (yatay görüş ≈ 0,47 m = 1 kabin) |
| 150 | 4,967 | 1,386 | 4,00 m | 0,000 | 2,600 | 50 | 4,0 | 0,000 | Yatay görüş ≈ 1,62 m |
| 270 | 8,967 | 2,639 | 14,0 m | 0,000 | 1,800 | 28 | 2,8 | −0,090 | **Ease-out varış**: giriş tutamacı yatay, etki ~%60; yatay görüş ≈ 10,1 m, duvar ≈ 640 px |
| 276 | 9,167 | 2,639 | 14,0 m | 0,000 | 1,800 | 28 | 2,8 | −0,090 | Bekleme (push-in başlangıcı) |
| 345 | 11,467 | 2,485 | 12,0 m | 0,000 | 1,800 | 28 | 2,8 | −0,090 | Ease-in-out push-in |
| 360 | 12,000 | 2,485 | 12,0 m | 0,000 | 1,800 | 28 | 2,8 | −0,090 | Sabit |

- loc.x f1→f60 doğrusal; f60→105 ease-out ile 0'a.
- Graph Editor kontrolü: `log_d` f1–270 arasında **monoton artan** (geri tepme yok); hız tepe noktası ≈ f75–85.
- Hareket bulanıklığı: Cycles Motion Blur açık, deklanşör 0,5 (180°), özellikle f60–150. Pahalıysa §6'daki alt-kare yolu.
- **Moiré/LOD (kritik):** piksel adımı ekranda 3 px'in altına inince ızgara titrer. Ekrandaki adım ≈ 3,9 mm × 1080 / yatay görüş.
  `pxlib.mat_led` **`maske`** girişini keyframe'le: f1–130 = 1,0 · f150 = 0,6 · f175 = 0,15 · f200+ = 0,0 (ortalama ışık korunur).
  Geçişi koşunun hızlı anına sakla; f20 ve f105 karelerinde 2× kırpımla kontrol et.

## 3. Işık / içerik keyframe'leri
| Kanal | Kareler → değer (easing) |
|---|---|
| P0 emisyon (göreli) | f1 0,35 · f9 0,35 (Constant) · f13 1,15 (ease-in) · f18 1,00 (ease-out) |
| Komşu pikseller (8) | f31, f39, f47, f55'te ikişer: 0 → 1 / 3 kare (ease-out) |
| Yanma dalgası yarıçapı R (P0'dan, m) | f55 0,006 · f105 0,40 (log-keyed; GN/shader'da `dist(P0) < R`) · dalga bandı genişliği R × 0,15; band dışı bekleme `#131A2B` %12 |
| Kabin halka oturuşu | halka k: patlatılmış ofset (radyal +0,25 m, −Y yönünde 0,35 m, 6–10° dönme) → yerine **18 kare, ease-in** (hızlanarak çarpar) + 2 kare 2 mm settle; oturma kareleri **f106 / f121 / f136**, halka içi 0–4 kare kademe; oturunca 4 karede %0 → %60 |
| Tavan şeritleri + avize | f151 0,40 · f166 0,40 · f190 0,05 (ease-in-out) · sonra sabit |
| Duvar `sondurulmus` / parlaklık | f150 %60 · f166 %60 · f190 %6 (ease-in-out) · f196 tarama başlar |
| Açılış tarama çizgisi (z, üst→alt) | f196 duvar üstü → f205 duvar altı (Linear); geçtiği satır içerik açar |
| Açılış parlaklığı | f205 1,25 · f212 1,00 (ease-out) |
| Pozlama tepkisi (Film/CM Exposure) | f196 0 · f199 −0,30 · f212 0 |
| İçerik → logo | f256–270 piksel başına 0–14 kare rastgele gecikmeyle dalga → logo (Constant geçiş, piksel piksel) |
| Sis (hacim) | Sabit, düşük yoğunluk; yalnız ekran ışığında görünür. Animatikte kapalı |

## 4. Ekran yazıları (editör bindirir; Poppins Bold, `pixel.md`)
| Kod | Metin (karar.md / plan-v5) | Kareler | Tam okunur | Kural (≥ kelime×0,3 sn, ≥ 1,5 sn) | Konum (1080×1920) |
|---|---|---|---|---|---|
| T1 | "Işık da bir" `#FFFFFF` / "**malzemedir.**" `#3D8EFF` | giriş f91–100 (opaklık + 24 px yukarı, ease-out; 2. satır +5 kare) · çıkış f150–157 | f105–150 = 1,5 sn | 4 kel. → 1,2 sn → **1,5 sn** ✓ | Sol hizalı x = 96, y = 300–500, 88 px; 3D bu bantta ≤ %15 parlaklık bırakır |
| T2 | "Salon kararır," / "**ekran başlar.**" | 1. satır f166–175 · 2. satır f196–205 (ekran açılışıyla aynı kare) · çıkış f256–263 | f205–256 = 1,7 sn | 4 kel. → **1,5 sn** ✓ | x = 96, y = 1010–1220 (koyu sandalye denizi üstü; ≤ 1250) |
| Beyan | "Görseller 3D görselleştirmedir." (marka-sesi son ifadeyi verir) | f151–360 sabit | 7 sn | 4 kel. ✓ (son kartta yeniden sayılmaz) | x = 96, y ≈ 1205–1235, 26–28 px, `#9AA4BD` %80 |
| Kart | PiXeL logo (SVG) · "Görünürlük **Gelecektir.**" · CTA (marka-sesi; öneri "WhatsApp'tan PX-06 yazın.") · WhatsApp ikonu + 0532 696 72 99 | giriş f271–280 (logo eşleşen geçişle, metin +4 kare) · sabit f280–360 | 2,67 sn | slogan 2 + CTA 3 + numara 1 = 6 → **1,8 sn** ✓ (CTA ≤ 4 kelime kalmalı) | Logo y 520–700 (genişlik ≈ 520 px, ortalı) · slogan y 820–900 (72 px) · CTA y 1010–1060 (36 px) · iletişim y 1110–1160 · hepsi ≤ 1250 |

- Teknik değer (adım, parlaklık, ölçü) hiçbir yazıda yok. Gradyan bandı/kutu yok; gerekirse %20–30 yumuşak gölge.
- Kapak karesi: **f20 (0,633 sn)**, yazısız, P0 tam yanık; ızgara kırpması için P0 dikey ortada (3:4 alan içinde).

## 5. Ses olayları (üretildi: `ses/pixel-reels-ses.wav`)
Tamamen sentetik (ffmpeg `aevalsrc`/`anoisesrc`); müzik/kütüphane sesi yok → Instagram'da "orijinal ses".
Olay dosyası: `ses/pixel-reels-olaylar.json` · filtergraph: `ses/pixel-reels-ses.filtergraph.txt` · ölçüm: −14,1 LUFS, −2,0 dBTP, 48 kHz/24 bit.
| Kare | t (sn) | Olay | Görüntü karşılığı |
|---|---|---|---|
| 1–360 | 0–12 | 55 Hz uğultu + oda havası (zarf: giriş 0,25 sn; f163–187 düşüş; f196 sıçrama; 11,5 sn'den sönüş) | Ekran enerjisi |
| 10 | 0,300 | **Tık** (kanca, en yüksek kısa olay) | P0 yanar |
| 31 · 39 · 47 · 55 | 1,000–1,800 | Küçük tıklar | Komşular yanar |
| 53–89 | 1,75–2,95 | Yükselen whoosh (tepe f79) | Ölçek koşusu |
| 61–162 | 2,0–5,4 | 60 BPM nabız (vuruşlar f61, 91, 121, 151) | Ritim |
| 106 · 121 · 136 | 3,5 · 4,0 · 4,5 | **Kilit** (+2 ve +4 karede küçük kilitler) | Kabin halkaları oturur |
| 166–187 | 5,5–6,2 | Düşen ton 220 → 55 Hz | Salon kararır |
| 180–198 | 5,97–6,57 | Yükselen whoosh (tepe f193) | Açılış öncesi gerilim |
| **196** | 6,500 | **Darbe + parlama akoru** (doruk) | Ekran açılır |
| 196–256 | 6,5–8,5 | Nabız | — |
| 253–271 | 8,4–9,0 | Alçalan whoosh | Kamera iner |
| 256–270 | 8,5–8,95 | Piksel serpintisi (10 küçük tık) | İçerik → logo |
| **271** | 9,000 | Son kart tık + alçak darbe | Eşleşen geçiş / son kart |

Kare kayarsa ses yeniden üretilir: JSON'daki `t`'yi değiştir → `python3 <hareket-tasarimi>/scripts/ses_tasarla.py ses/pixel-reels-olaylar.json -o ses/pixel-reels-ses.wav --dalga ses/pixel-reels-ses-dalga.png`.

## 6. Animatik planı (düşük maliyet, müdür kapısı 2'den önce)
| Ayar | Animatik | Son render |
|---|---|---|
| Çözünürlük | 1080×1920 **%25 = 270×480** | %100 |
| Örnek | **8**, adaptif kapalı, OIDN denoise (prefilter: fast) | 128–256 + OIDN (accurate) |
| Işık yolları | toplam 2 (diffuse 1, glossy 1, transmission 2, volume 0); caustics kapalı | varsayılan/plan |
| Hacim (sis) | **kapalı** | açık |
| Motion blur | kapalı | açık, 0,5 |
| Simplify | doku limiti 512, alt bölme 1 | kapalı |
| Kareler | 1–360 (zaman kontrolü için hepsi). Acil: `frame_step=2` → 180 kare, birleştirmede `--kaynak-fps 15` | 1–360 |
| Diğer | Persistent Data açık; çıktı 8 bit PNG `reels/animatik/####.png` | 16 bit PNG `reels/render/####.png`, devam edebilir betik (`Overwrite` kapalı, `Placeholders` açık) |

Hedef: ≤ 3 sn/kare → ≤ 18 dk (plan bütçesi ≈ 15 dk).

Birleştirme (kılavuz + ses + kare numarası):
```
H=/home/user/skills/plugins/sanal-reklam-ajansi/skills/hareket-tasarimi/scripts
R=/home/user/skills/ajans-hafiza/projeler/2026-12-07-pixel-led-gorselleri/gorseller/v5/reels
python3 $H/kare_birlestir.py $R/animatik -o $R/animatik/pixel-reels-animatik.mp4 \
  --boyut 540x960 --kilavuz --ses $R/ses/pixel-reels-ses.wav --kapak 0.633
```
Son render:
```
python3 $H/kare_birlestir.py $R/render -o <proje>/videolar/pixel-reels-v5-1080x1920-yazisiz.mp4 \
  --ses $R/ses/pixel-reels-ses.wav --kapak 0.633
```
(Yazılar ve son kart bu yazısız sürümün üstüne bindirilir; `hareket-tasarimi/references/kinetik-tipografi.md`.)

**Animatik kabul listesi (müdür kapısı 2):**
1. f1 siyah değil; f10'da yanma sesle aynı karede (kılavuzdaki kare numarasıyla).
2. Koşu (f60–150) baş döndürmüyor; f105 ve f150'de kabin ölçeği okunuyor; kilitler f106/121/136'da görüntüyle eşleşiyor.
3. T1 bandı (y 300–500) ve T2 bandı (y 1010–1220) yazı süresince karanlık/sakin.
4. f166–190 kararma okunuyor; f196 açılışı filmin en parlak anı.
5. f270'te ekran üst üçte birde, duvar ≈ 640 px; logo f270'te okunuyor.
6. Son kare → ilk kare döngüsü sert değil.
7. Moiré: f130–200 arası kareler 2× büyütülerek kontrol edildi (animatik çözünürlüğünde değil, son render testinde f150/f175 tek kare 1080×1920).
