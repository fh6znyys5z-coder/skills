# Reels animatik — 3D notu (2026-12-08)
Bu iş 3D görselleştirmedir. Sahne `sahne/sahne_reels.py` (tek betik; `mod=animatik|son`, `bas/son/adim`, `kare=N`). Blend: `sahne/sahne_reels.blend`.

**Çıktılar**
- `animatik/pixel-reels-animatik.mp4`: 540×960, güvenli alan kılavuzu ve kare numarasıyla, ses senkronlu.
- `animatik/pixel-reels-animatik-temiz.mp4`: kılavuzsuz sürüm. Kapak f20 (0,633 sn).
- `animatik/kareler/`: 360 kare.
- Animatik render süresi: 270×480, 8 örnek, 921 sn (2,56 sn/kare).

**Kurgudan sapmalar (ses kareleri korundu: f10, 31/39/47/55, 106/121/136, 166–190, 196, 256–270, 271)**
- **Duvar:** 6×3,5 m yerine 02 plakasının 9×5 m duvarı (18×10 kabin). P0, logodaki X harfinin orta noktası (piksel 1115,652). Bekleme ızgarası ve açılış içeriği 02 slaytından alındı.
- **Kamera mesafeleri:** varış 14 m yerine 17,3 m (02 kamerası, 28 mm, 2,2 m), push-in 1,5 m. Makro 2 cm yerine 5→7 cm; 2 cm'de kadraja tek piksel giriyordu, komşular görünmüyordu.
- **Kamera ara anahtarları:** f80 (hız tepesi whoosh f79'a denk) ve f196 (11,5 m) eklendi, kararma salon görünürken okunsun diye. Lens shift 02 formülüyle −0,143.
- **Animasyon tekniği:** halkalar f106/121/136'da ease-in ile çarpıyor, ardından 2 mm oturma. Pikseller, dalga, tarama ve logo geçişi shader kanallarında anahtarlı. Moiré için maske 1 → 0 (f130–200).

**Ölçümler**
- T1 bandı bekleme parlaklığı ≤ yaklaşık %13 (K_BEKLEME 8).
- T2 bandı (y 960–1170) f226–256'da ortalama %5, p95 %30 (masa üstleri).

**Son render tahmini (ölçüldü)**
- f150 tek kare, 1080×1920, 128 örnek, pus açık, hareket bulanıklığı açık: **1100 sn**. CPU diğer 3D tasarımcıyla paylaşılıyordu.
- 360 kare için bu yaklaşık **110 saat** demek, bütçeye sığmıyor. Öneriler:
  - 64 örnek ve OIDN accurate
  - f1–150 makro bölümünde pus kapalı
  - hareket bulanıklığı yerine 60 fps alt-kare harmanlaması yok, deklanşör 0,5 korunur
  - %75 çözünürlük ve üst ölçekleme

  Hedef yaklaşık 4 dk/kare, yani yaklaşık 24 saat. Müdür kararı gerekiyor.
- f150 karesinde moiré yok.

**Bilinen kusur**
- Animatikte f226 sonrası alt kenarda turuncu leke var: mum ışığının 8 örnek denoise lekesi. Son renderda yeniden kontrol edilecek.
