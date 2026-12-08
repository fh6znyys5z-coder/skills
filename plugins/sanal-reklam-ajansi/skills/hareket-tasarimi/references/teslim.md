# Teslim

## Özellikler
| Platform | Ölçü | fps | Video | Ses |
|---|---|---|---|---|
| Reels / Shorts / TikTok | 1080×1920 (9:16) | 30 | H.264 High, yuv420p, BT.709, CRF 18, GOP 30, +faststart | AAC-LC 48 kHz stereo 192 kb/s, −14 LUFS |
| YouTube yatay | 1920×1080 | 30 | aynı | aynı |
| Feed video | 1080×1350 / 1080×1080 | 30 | aynı | aynı |

- Render kare dizisi: 16 bit PNG ya da EXR (renk yönetimi: AgX/Filmic → sRGB). Ara dosyada
  JPEG yok (banding). Karanlık gradyanlarda banding varsa render'a hafif gren/dither eklenir.
- Dosya adı: `<marka>-<is>-v<N>-1080x1920.mp4`, kapak `<...>_kapak.png`.

## Komut
```
python3 scripts/kare_birlestir.py render/ -o videolar/pixel-reels-v1-1080x1920.mp4 \
  --ses ses/pixel-reels-ses.wav --kapak 0.633
```
- Hareket bulanıklığı tercihen render'da (Cycles Motion Blur, 0,5). Pahalıysa 60 fps render +
  `--kaynak-fps 60 --harmanla 2 --deklansor 1` (360°) ya da 90 fps + `--harmanla 3 --deklansor 0.5`.
- Yazı katmanları bindirilecekse önce yazısız MP4 üret, sonra overlay (kinetik-tipografi.md);
  son kodlamada yeniden `-crf 18`.

## Kapak karesi
- Kapak = kancanın tepe anı (Instagram'da ayrıca yüklenir; ızgara 3:4 ortadan kırpar).
- `--kapak` saniyesiyle `_kapak.png` üretilir; gerekirse yazılı kapak grafik tasarımcıda ayrıca.

## Doğrulama (hepsi zorunlu)
1. `python3 <reklam-ajansi>/scripts/video_araclari.py bilgi film.mp4` → ölçü, fps, süre, codec.
2. `ffmpeg -i film.mp4 -af ebur128=peak=true -f null -` → I ≈ −14 LUFS, tepe ≤ −1 dBTP.
3. `video_araclari.py kareler film.mp4 kareler/ --adet 8` + kapak → hepsini Read ile aç:
   siyah/boş kare, firefly, banding, kayık yazı, güvenli alan ihlali, filigran.
4. İlk ve son kareyi yan yana aç: döngü geçişi sert mi?
5. Telefonda (390 px genişlik önizleme) yazılar okunuyor mu?
