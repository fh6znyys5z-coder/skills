# Teslim özellikleri ve paketler

Codec, ses ve doğrulama ayrıntıları `hareket-tasarimi/references/teslim.md`'dedir (H.264 High, yuv420p, BT.709,
+faststart, AAC 48 kHz 192 kb/s, −14 LUFS, ≤ −1 dBTP). Burada **paket**, **oran türetme**, **ana kopya** ve
**teslim notu** var.

## 1. Standart paket (brief aksini söylemedikçe)
| # | Dosya | Ölçü | Not |
|---|---|---|---|
| 1 | `<marka>-<is>-v<N>-9x16.mp4` | 1080×1920 | Reels / Shorts / TikTok / Story — ana teslim |
| 2 | `<marka>-<is>-v<N>-1x1.mp4` | 1080×1080 | Akış; yazılar yeniden yerleşmiş |
| 3 | `<marka>-<is>-v<N>-16x9.mp4` | 1920×1080 | YouTube / web / ekran; tasarlanmış yerleşim (§2) |
| 4 | `<...>-9x16_kapak.png` | 1080×1920 | Başlık ve ürün 3:4 alanda (y 240–1680); kancanın tepe anı |
| 5 | `<...>-1x1_kapak.png`, `<...>-16x9_kapak.png` | 1080×1080, 1280×720 | 16:9 kapak YouTube küçük resmi ölçüsünde |
| 6 | `<...>-9x16-yazisiz.mp4` | 1080×1920 | Yazısız sürüm (textless): müşteri yeni dil/kampanya sürümü isterse render tekrarlanmaz |
| 7 | `altyazi.srt` | — | **Yalnız konuşma/VO varsa**; ayrıca gömülü. Konuşmasız filmde ekran yazıları yeterlidir, notta belirtilir |
| 8 | `teslim-notu.md`, `teslim-kk.md` | — | §5 ve `teslim_denetle.py` raporu |
Brief 4:5 (1080×1350) isterse 1:1 gibi türetilir. Ana kopya (`post/ana-9x16.mov`) ajans arşivinde kalır;
müşteri isterse verilir.

## 2. Oran türetme (shot listesi §6'da her plan için karar)
| Yöntem | Ne zaman | Nasıl |
|---|---|---|
| **Merkez/konumlu kırpım** | 1:1 ve 4:5; eylem dikey ortadaysa | `crop=1080:1080:0:Y`; plana göre değişen Y: `crop=1080:1080:0:'if(lt(t,5),420,300)'` (kırpımın x/y'si kare başı hesaplanır) |
| **Ayrı kamera render** (Y1) | 16:9'da ürünün yatay bağlamı anlatıyorsa | Aynı sahne, aynı keyframe'ler, kamera `sensor_fit` yatay + lens yeniden; maliyet render planında ayrı satır |
| **Yeniden yerleşim** (Y2) | Yazılar, son kart, 16:9'un çoğu | `html_kareler.py` ile 1920×1080 sayfa: 9:16 görüntü tasarlanmış bir panel olarak, yazı ızgarası yanda (grafik-tasarimci) |
| **Yasak** | — | Bulanık arka planlı pillarbox/letterbox, 9:16'yı 16:9'a germe, yazıları kırpılmış hâlde bırakma |
- Yazılar **kırpılmaz, yeniden konur**: her oran için yazı katmanı (`post/yazi-1x1/`, `post/yazi-16x9/`)
  ayrıca üretilir. Güvenli alan: 1:1 ve 16:9'da kenarlardan en az %5; 16:9'da alt %15 YouTube kontrollerine açık.
- Okuma süresi oranla değişmez; yazı boyutu kısa kenara göre ölçeklenir (1:1'de 9:16 punto × 0,85 başlangıç).

## 3. Ana kopya ve teslim kodlaması
```
# Ana kopya (render kareleri + saydam yazı katmanı + ses) → ProRes 422 HQ
ffmpeg -framerate 30 -i video/render/ana/%04d.png -framerate 30 -i video/post/yazi/%04d.png -i video/ses/ses.wav \
  -filter_complex "[0:v][1:v]overlay=0:0:format=auto,format=yuv422p10le[v]" -map "[v]" -map 2:a \
  -c:v prores_ks -profile:v 3 -c:a pcm_s24le video/post/ana-9x16.mov

# Teslim (9:16)
ffmpeg -i video/post/ana-9x16.mov -c:v libx264 -profile:v high -pix_fmt yuv420p -crf 18 -preset slow \
  -g 30 -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
  -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart teslim/<marka>-<is>-v1-9x16.mp4
```
- Yazısız kareler tek başına MP4 için: `hareket-tasarimi/scripts/kare_birlestir.py` (ses normalizasyonu dahil).
- Ses ana kopyadan önce −14 LUFS'e getirilmiş olmalı (`ses_tasarla.py --normalize`); teslim kodlamasında
  yeniden ölçülür.
- Banding karanlık gradyanlarda görünürse çözüm render'da gren/dither'dır; CRF'yi 14–16'ya indirmek ikinci adım.

## 4. Teknik denetim (A8 kabulü)
```
python3 <video-produksiyon>/scripts/teslim_denetle.py teslim/*.mp4 --ana video/post/ana-9x16.mov \
  --sure 14.5-15.5 --rapor teslim/teslim-kk.md
```
Tüm dosyalar GEÇTİ olmalı; UYARI'lar (renk etiketi, piksel başına bit, SSIM < 0,97) notta gerekçelenir.
Her `<ad>_temas.png` Read ile açılır: siyah/boş kare, banding, firefly, kayık/kesik yazı, filigran.
Sayısal denetim bakmanın yerine geçmez (ders 2).

## 5. teslim-notu.md şablonu
```
# Teslim notu — <marka> · <iş> · v<N> · <tarih>
Dosyalar: (tablo: dosya · ölçü · süre · kullanım yeri)
Yayın önerisi: platform, kapak seçimi (dosya adı), açıklama metni (metinler.md), paylaşım saati varsa
Ses: tamamen sentetik orijinal ses / lisans: ... (Instagram'da "orijinal ses" olarak görünür)
Beyanlar: "Görseller 3D görselleştirmedir." · Yapay zekâ ile üretilmiş gerçekçi sahne varsa: yüklemede AI beyanı işaretlenmeli
Kullanım türü: reklam/boost güvenli alanına göre hazırlandı (alt 670 px) / organik
Varsayımlar: (brief'teki varsayımlar; ör. seslendirme yok, sessiz izlemeye göre)
Sürümlendirme: yazısız sürüm ve ana kopya arşivde; yeni metinle sürüm render'sız üretilebilir
Bilinen sınırlar: (ör. %75 çözünürlükten büyütme kullanıldı — §4 render-planlama)
```
