KARAR: ONAY (seri 86 · 01 ONAY 86 · 02 ONAY 85 · 04 ONAY 86 · 05 ONAY 86)

# İnceleme 13: v5 son seri kapısı (teslim) · 2026-12-08 · Ajans Müdürü

**Bakılanlar (Read ile):** `final/pixel-v5-01, 02, 04, 05.png` (1080), `final/telefon-390.png`, `final/qa.json`, `look-dev/notlar.md` "inceleme-12 revizyonu". Kendi kırpımlarım: 05 ekran (x 620–1080, y 480–800) ve başlık noktası ile çatı köşesi; 02 alt yarı (y 620–1180) ve sol truss. Pillow ölçümü: 02 alt yarı ortalama doygunluk **0,356**. Tasarımcının 0,36 değeri doğrulandı.
**Kalibrasyon:** 89 verdiğimiz işe müşteri 1 verdi. O iş fotoğraf üstüne yazıydı. Bu seri baştan 3D sahne, ama soru yine aynı: "Müşteri bunu kendi fotoğrafı ya da hazır bir üreticiyle yapabilir miydi?" Sınırda kalanı yukarı yuvarlamadım.

## Fark testi (§0)
| | Hazır araçla elde edilir mi? | Ana görsel ajansın mı? | Portföy | Sonuç |
|---|---|---|---|---|
| 01 | Hayır. Duvar modüllerinin ekrana dönüşmesi ve başlığın bunu söylemesi fikir | Evet | Evet | GEÇTİ |
| 02 | **Artık hayır.** inceleme-12'de "üreticinin en kolay sahnesi" demiştim. Goal-post truss, kesintisiz sahne kenarı, nötr salon ve sıcak votive'ler sahneyi kurulmuş bir gala sahnesine çevirdi. Ekrandaki piksel-logo içeriği markaya özgü. Serinin en sıradan sahnesi hâlâ bu | Evet | Evet (en zayıf halka) | GEÇTİ, sınırda |
| 04 | Hayır. Işık kurgusu ve ekrandaki marka içeriği | Evet | Evet | GEÇTİ |
| 05 | Hayır. Mimari maket ve bilgi grafiği dili | Evet | Evet | GEÇTİ |

Seri kararın kendisine de uygulandı: dört kare aynı ızgara, aynı ışık mantığı (tek kaynak ekran), aynı beyan ve kod sistemi. Hazır şablonla elde edilecek bir seri değil.

## Kare kararları
### 01 · "Ekran boşsa duvardır." · ONAY · 86
Görsel kilitli. Kod PX-01, qa TEMİZ.

### 02 · "Salon kararır, ekran başlar." · ONAY · 85
- inceleme-12 notları kapandı: renk artık yalnız ekrandan geliyor, pus nötr. Sahne kenarı ışığı platform genişliğinde ve kesintisiz, altında siyah etek seçiliyor. Truss iki kule ve kirişle ekranı taşıyor, 390 px önizlemede ekranın sahneye asıldığı okunuyor.
- 85'te kalmasının nedenleri: ortadaki masa sıraları gri kutu gibi duruyor, örtü dokusu yok. Ön plandaki büyük votive bokeh'leri (y ≈ 1050–1100) CTA'nın hemen üstünde parlak bir sıra oluşturuyor. Okunurluğu bozmuyor, telefonda kontrol ettim, ama göz bir an oraya kayıyor. v6 ya da Reels salonu için not: örtüye kumaş kıvrımı ver, en ön votive sırasını %30 kıs.
- Kod PX-02, qa TEMİZ (başlık 2. satır 6,01:1).

### 04 · "İlk selamı ekran verir." · ONAY · 86
Görsel kilitli. Yeni kod PX-03 basılmış, qa TEMİZ. Başlığın 2. satırı 3,75:1, bu boyuttaki kalın yazıda yeterli. Telefonda okunuyor.

### 05 · "Yer seçimi tasarımdır." · ONAY · 86
- Yarım kabin bloğu kalktı, ekran 12×7 bütün. Bakış çizgileri ekranın alt kenarında bitiyor, "Kurulum" ve "Teknik destek" yazılarına değmiyor (2× kırpımda baktım).
- Başlıktaki nokta ile çatı köşesi arasında 1080'de yaklaşık 20 px boşluk var. Dokunmuyor, onay buna bağlı değil.
- Vitrin camında figür yansımaları var, mekânın içi gibi okunuyor. Kusur sayılmaz.
- Yeni kod PX-04, qa TEMİZ.

## Seri puanı (4 kare)
| Kriter | Puan |
|---|---|
| Brief'e uyum | 17/20 (satış kalemi görseli yok, 03 çıktı; satışı açıklamalar ve Reels taşıyor) |
| Fikir / kreatif güç | 17/20 |
| Görsel zanaat | 17/20 (02 ve 05'teki hatalar kapandı; 02'nin masa dokusu zayıf) |
| Mesaj netliği ve CTA | 13/15 |
| Marka tutarlılığı | 13/15 |
| Teknik doğruluk | 9/10 (qa ve seri TEMİZ, kodlar doğru) |
| **Toplam** | **86** |

Uyum kontrolü: beyan dört karede de var ("Temsilî 3D görselleştirmedir."), iletişim bilgileri doğru, yazım hatası yok, yasak ifade yok. Kodlar PX-01, 02, 03, 04 metinler-v5.md ile birebir.

## Açık kalanlar (teslimi durdurmuyor)
- `metinler-v5.md` eşleme tablosundaki "(PX-0N basılarak yeniden üretilecek)" notları artık geçersiz. Koordinatör silsin.
- Reels PX-05: 02 onaylandığı için son render şartı açıldı. Sıra inceleme-12 B §6'daki gibi: animatik V2 → V1 tur 2 → ölçüm → V2 → son render. 02'nin salon değerleri Reels P3–P4'e aynen işlenir.
- Müşteri puanı istenecek ve metrikler.csv'ye işlenecek.
