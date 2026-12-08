# Ritim ve kurgu

## Zaman birimi
- Teslim 30 fps. Blender'da kare 1'den başlar: **f = round(t × 30) + 1**, t = (f − 1) / 30.
- Kurguyu saniyeyle değil kareyle yaz; 3D ekibi doğrudan keyframe'ler.
- Bir **vuruş ızgarası** seç ve bölüm sınırlarını ona oturt: 60 BPM = 30 kare (sakin, premium),
  90 BPM = 20 kare, 120 BPM = 15 kare (enerjik). Yarım vuruş, mekanik olaylar (kilit, tık) için.

## İlk 1 saniye: kanca
- **İlk kare siyah olamaz.** Akışta otomatik oynatma 1. kareden başlar; siyah kare "yüklenmedi"
  gibi okunur. Karanlık sahnede bile ilk karede seçilebilir bir form (ör. %35 yanan piksel) olsun.
- 0,2–0,5 sn içinde bir **olay**: yanma, dönme, bir şeyin oturması. Sesi kapalı izleyene de çalışmalı.
- Kanca bir soru sorar ("bu ne?"); film 2–3 sn içinde cevabın ilk parçasını verir.
- Kapak karesi genellikle kancanın tepe anıdır (olay tamamlandıktan 0,1–0,3 sn sonra).

## 12–15 sn yapı (ürün/marka filmi)
| Bölüm | Pay | 12 sn'de | İş |
|---|---|---|---|
| Kanca | %15 | 0–2 sn | tek görsel olay, merak |
| Açılım | %25 | 2–5 sn | ürünün özelliği hareketle açığa çıkar (yapı, birleşme, malzeme) |
| Doruk | %35 | 5–9 sn | bağlam/fayda: ürün yerinde, en güçlü ışık/ses olayı |
| İmza | %25 | 9–12 sn | logo, slogan, CTA; en az 2 sn sabit okunur |

- Doruk filmin ortasından biraz sonra (≈ %55) gelir; önünde kısa bir **nefes** (karanlık, ses
  düşüşü, 0,3–0,6 sn) doruğu büyütür.
- Son kart en az 2 sn; Reels döngüye girer: son kare → ilk kare geçişi yumuşak olmalı (aynı ton,
  aynı renk, mümkünse aynı form = döngü kafiyesi).

## Geçiş türleri
| Tür | Ne zaman | Dikkat |
|---|---|---|
| **Tek plan (one-take)** | Ölçek yolculuğu, "her şey birbirine bağlı" fikri | Ölçek 100×'ü aşıyorsa kamera mesafesini **logaritmik** interpole et (bkz. kamera-hareketi.md); LOD geçişleri hareketin hızlı anına saklanır |
| **Kesme (cut)** | Ritim, karşılaştırma, bilgi | Kesmeyi hareketin ortasında yap (hareket kesmeyi taşır); vuruşa ya da vuruştan 1–2 kare önceye |
| **Eşleşen geçiş (match cut)** | Biçim/renk/konum kafiyesi (piksel → logo noktası) | İki karede eşleşen öğe aynı ekran konumu ve ölçeğinde; 3–6 kare çakışma |
| **Gizli kesme** | Tek plan hissi, iki ayrı sahne | Kamera karanlık/yakın bir yüzeyden geçer (whip, kararma, ön plan silme) |
| Çapraz geçiş (dissolve) | Zaman akışı | Ürün filminde az; 8–12 kare |
| Hazır "efekt" geçişleri (zoom blur, glitch şablonu) | **Kullanılmaz** | Şablon hissi verir |

## Kontrol soruları
- Ses kapalıyken film anlaşılıyor mu? (yazı + görüntü)
- Her bölümde bir, yalnız bir yeni bilgi var mı?
- Her hareketin bir varış noktası (settle) var mı, yoksa sonsuz kayma mı?
