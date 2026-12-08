# Teslimat türüne göre hazır iş akışları

Koordinatör, müdürün planı yoksa bu akışları başlangıç noktası olarak kullanır.
"∥" paralel çalıştırılabilir demektir. Her adımın sonunda müdür incelemesi vardır
(basit işlerde yalnızca son teslimat incelenir).

| İş | Akış | Teslim |
|---|---|---|
| Slogan / reklam metni | metin-yazari → müdür | `metinler.md` |
| Yeni marka/kampanya sesi, slogan sistemi, isim/kod, ton reddi sonrası | (strateji →) marka-sesi-direktoru → müdür → metin-yazari → müdür | `ses-kilavuzu.md`, `konsept.md`, `metinler.md` |
| Tek sosyal medya görseli | metin-yazari → 3d-hareket-tasarimcisi (ana görsel, yazısız) → grafik-tasarimci (tipografi/yerleşim) → müdür (önce fark testi) | PNG + metin |
| Carousel (5–10 kare) | strateji → metin (kare kare akış) → 3d-hareket-tasarimcisi (art direction → look-dev → müdür stil kilidi → seri render) → grafik (tipografi + seri sistemi) → müdür | PNG seti |
| Müşteri fotoğraf/video verdiğinde | Medya **referanstır**: 3d-hareket-tasarimcisi ölçer (`3d-referans.md`) ve sahneyi yeniden kurar; ham fotoğraf + gradyan + başlık ana görsel olamaz (kalite-standartlari §0) | — |
| **Düz istemle video** ("X için 15 sn Reels", ürün filmi, Shorts, YouTube reklamı) | `video-produksiyon` skill'i: brief + marka kapısı → marka-sesi ∥ video-yonetmeni (tretman) ∥ ai-video-uretmeni (kiyas) → video-yonetmeni (shot listesi; metin-yazari yazılar) → video-editoru (ses) → 3d / grafik (animatik) → **müdür V1** → look-dev + render planı → **müdür V2** → son render (parca_render) → video-editoru (post, paketler, teslim_denetle) → **müdür V3** | 9:16 + 1:1 + 16:9 + kapaklar + yazısız sürüm |
| Ürün/mekân 3D Reels | Yukarıdaki video hattının Y1 (CGI) yolu | MP4 9:16 (+ paket) |
| Kampanya paketi | strateji → marka-sesi-direktoru (yeni kampanya / kılavuz yoksa) → metin → (grafik ∥ video ∥ ai-video) → müdür | Görseller + video + metinler |
| Reels/Shorts (kullanıcı videosu ile) | metin (senaryo + altyazı) → video-editoru → müdür | MP4 9:16 |
| Reels/Shorts (görsellerden) | metin → grafik (kareler) → video-editoru (slayt) → müdür | MP4 9:16 |
| Yapay zeka reklam filmi | Video hattı, Y4 yolu: API varsa ai-video-uretmeni üretir (yönetmenin shot listesine bağlı), video-editoru post; API yoksa film Y1/Y2 ile yapılır, prompt paketi yalnız brief isterse | MP4 (+ prompt paketi) |
| Logo / kimlik taslağı | strateji (3 yön) → grafik (SVG, 3 yön × 2) → müdür → kullanıcı seçimi → grafik (rafine) | SVG + PNG + mini kılavuz |
| Afiş / baskı | metin → grafik (A4/A3 PDF, 300 dpi, 3 mm taşma payı) → müdür | PDF + PNG |

## Platform ölçüleri (hızlı başvuru — güncel hali `ajans-hafiza/trendler.md`'de)
- Instagram: gönderi 1080×1350 / 1080×1080, story & reels 1080×1920
- TikTok / YouTube Shorts: 1080×1920, 9:16
- YouTube: video 1920×1080, kapak 1280×720
- Facebook / LinkedIn bağlantı görseli: 1200×628
- X: 1600×900
- Google Display: 300×250, 336×280, 728×90, 300×600, 160×600, 320×50

## Proje klasörü düzeni
```
ajans-hafiza/projeler/2026-12-07-kahve-kampanyasi/
  brief.md  plan.md  strateji.md  ses-kilavuzu.md  konsept.md  metinler.md  senaryo.md
  gorseller/  videolar/  kareler/
  video/      (video prodüksiyonu: kiyas, tretman, shot-listesi, ses, animatik, lookdev, render, post, teslim —
               ayrıntı video-produksiyon/SKILL.md)
  inceleme-1.md  inceleme-2.md  <ajan>-notu.md
  retrospektif.md
```
