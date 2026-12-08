# Kinetik tipografi kuralları

Yazı görüntüye render edilmez; kurguda (ffmpeg/overlay PNG) eklenir. Böylece metin değişince
render tekrarlanmaz (ders 4: yapay zekâ videosuna yazı ürettirilmez — 3D'de de aynı ilke).

## Güvenli alan (1080×1920)
| Kullanım | Üst | Alt | Yanlar | Yazı/CTA sınırı |
|---|---|---|---|---|
| Reklam / boost (varsayılan) | 270 px | 670 px | 65 px | y ≤ 1250 px |
| Yalnız organik | 250 px | 340 px | 60 px | mümkünse y ≤ 1250 px |
- Kapak/ilk kare: başlık ve ürün dikey ortadaki 3:4 alanda (y = 240–1680 px).
- `kare_birlestir.py --kilavuz` bu alanları animatikte çizer.

## Okuma süresi
- **Ekranda tam okunur kalma süresi ≥ kelime sayısı × 0,3 sn, en az 1,5 sn.** Giriş/çıkış
  animasyonu bu süreye dahil değildir.
- Aynı anda ekrandaki tüm kelimeler sayılır (son kartta slogan + CTA + iletişim birlikte).
- Satır en fazla ~14–17 karakter (Poppins Bold 80–96 px, 936 px sütun); en fazla 2 satır.
- Kare cinsinden: 4 kelime → 1,2 sn → 1,5 sn tabanı → **45 kare** tam görünür.

## Hareket
- Giriş: 8–10 kare, opaklık 0→1 + 16–24 px yukarı kayma, ease-out. Satırlar arası 4–6 kare gecikme.
- Çıkış: 6–8 kare, opaklık 1→0 (kayma yok ya da 8 px), ease-in.
- Yazı kameranın hareketiyle yarışmaz: kamera hızlıyken yazı sabit durur; yazı girerken kamera
  ivmesi düşük olmalı.
- Vurgu satırı (marka kuralı: 2. satır `#3D8EFF`) ayrı girer; anlamın döndüğü an sesle eşleşir.
- Harf harf daktilo, zıplama, döndürme, glitch şablonları kullanılmaz (premium marka).
- Okunabilirlik: yazının arkası render'da **planlı negatif alan** olmalı; gradyan bandı/kutu
  "kurtarma" olarak kullanılmaz (art-direction skill). Gerekirse yalnız %20–30 yumuşak gölge.

## Ölçü
- Başlık 80–96 px, alt bilgi 30–36 px, beyan/küçük not ≥ 26 px (telefonda okunur alt sınır).
- Minimum kontrast: açık yazı / koyu render; ekran ışığının parladığı bölge yazının arkasına düşmez.

## ffmpeg ile bindirme (PNG katman, alfa)
```
ffmpeg -i film.mp4 -loop 1 -i yazi1.png -filter_complex \
 "[1]format=rgba,fade=t=in:st=2.5:d=0.3:alpha=1,fade=t=out:st=4.73:d=0.25:alpha=1[y1];\
  [0][y1]overlay=0:0:enable='between(t,2.5,5.0)':shortest=1" -c:a copy cikti.mp4
```
Kayma için `overlay=0:'max(0,24-24*(t-2.5)/0.3)'` gibi zaman ifadesi kullanılır.
