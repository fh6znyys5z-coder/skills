# Işık ve kamera tarifleri (pxlib)

Değerler Cycles + AgX "Medium High Contrast", pozlama 0 için ölçülmüştür (PiXeL v5 stil kilidi,
2026-12-08). Watt değerleri Blender ışık birimidir; emisyon gücü yüzey birimidir — ikisi birbirine
çevrilemez, sahnede Read ile bakarak ayarlanır.

## 1. Malzeme panosu / makro ürün (03 "Işık da bir malzemedir.")
- **Fikir:** ekran ışığı, taş ve ahşapla aynı sırada bir malzeme numunesi.
- Kamera 85 mm, f/5.6 (f/2.8'de numune dokuları okunmaz), hedefe 1,7 m, ~25° yukarıdan; odak ön numunede.
- Anahtar = LED modülü (emisyon 1.6) + `takviye` 40 W. Modül **45° geriye yaslı**: yatay numunelerin
  üst yüzlerine ışık ancak böyle düşer (dik modül ışığı yataya sıyırarak verir, görünmez).
- Tepe softbox 0.9 W, 4300 K, numunelerin arkasında-üstünde (malzemenin kendi rengini korur;
  sıcak/soğuk ikiliği fikri taşır). Kontur 3 W arka-sağ, 4800 K (kenarlar).
- Fon ışığı 0.45 W, 6500 K, duvara (siyah boşluk yerine ton).
- Pus 0.0035 yoğunluk: ışık havada görünür hale gelir ("malzemeleşir"). 0.012 üstü sahneyi yıkar.
- Çıkarım: tamamen siyah zemin + tek modül → "sticker" gibi; tonlu fon + pus → ürün fotoğrafı.

## 2. Mavi saat fuaye, kapıya karşı totem (04 "İlk selamı ekran verir.")
- Kamera 50 mm, 0,85 m (alçak), yatay (dikeyler düz), f/4, odak totemde. Totem sağ üçte birde,
  ekran normali kameraya ~40° (ince profil görünür, yazı okunur).
- Kapı totemin arkasında: totem parlak kapıya karşı siluet + ekran ışığı = iki katman.
- Dış mekân: emisyon düzlemi, aşağıda sıcak ufuk (#F0A860) → yukarıda mavi (#6F93C8), güç 10;
  uzak tepe siluet düzlemi; korkuluk silueti. Düz beyaz dikdörtgen kapı CG gibi durur.
- Güneş 2.5, 2600 K, yükseklik ~26°: totemin altına düşen sıcak leke + kameraya doğru uzanan gölge.
- Kapı portalı (kapı açıklığında alan ışığı) 35 W, 9000 K: mekânın soğuk dolgusu.
- Zemin: cilalı değil **honed** taş (pürüz 0.55). 0.4'te kapı ve ekran yansıması alt tipografi rayını
  patlatır (p99 0.32 → 0.09).
- Sis 0.009: ışık huzmesi sezilir, siyahlar korunur.
- Elenen varyantlar: sabah güneşi (A) sıcak-bej, marka paletinden uzak; güneşsiz mavi saat (B) sakin
  ama sıcak kontrast yok. C ikisinin sentezi.

## 3. Karanlık salon / sahne LED duvarı (02 için başlangıç)
- 24 mm, 1,8 m, arka-orta; ekran tek anahtar. `led_duvar(maske=0.3)` + `takviye` her kabin için değil,
  tüm duvar boyunda tek alan ışığı. Sis 0.01–0.02 (sandalye sırtlarından ışın).
- Tavan şeritleri 2700 K, çok sönük (kontrast için).

## 4. Ürün portresi (stüdyo)
- 85 mm, alçak (ürün yüksekliğinin 1/3'ü), 3/4 açı. Büyük üst softbox + iki dar kontur (arka sol/sağ),
  ön dolgu yok. Zemin koyu, hafif parlak (pürüz 0.3) — temas yansıması.

## 5. Kontur ışığı
- Dar alan ışığı (0.15 × 0.8 m), nesnenin arkasında, kameraya 120–160° açıyla. Siyah kasada
  pah (bevel) yoksa kontur görünmez: `kutu(pah=0.002–0.004)`.

## Plastik görünüm kontrol listesi (her kaba denemede)
1. Keskin kenar var mı? Her nesnede pah 1–4 mm.
2. Düz yüzeyde pürüz değişimi var mı? (toz boya, taş, ahşapta gürültüye bağlı pürüz)
3. Temas gölgesi var mı? Yüzen nesne yok.
4. Ekran çevresini aydınlatıyor mu? Yoksa `takviye`.
5. Siyah kadife mi, gri mi? Ekran maskesi #040406, pürüz 0.38; AgX'te gri görünüyorsa dolguyu kıs.
6. Doku ölçeği doğru mu? Kartelada (`malzeme_test.py`) ve 2× kırpımda bak.
7. Fotoğrafik bitiş: `post.py` (bloom 0.3, vinyet 0.18–0.26, gren 0.012) — gren siyahı kaldırmaz.

## Malzeme sırası + ışık numunesi (03 revizyon 2, 2026-12-08)
- 100 mm, ~21° yukarıdan, f/5.6, odak modülün ön kenarında; numuneler tek sıra, hafif kademeli.
- Işık oranı (camgöbeği/sıcak ≈ 60/40) **mesafeyle** kurulur: modül sıranın sağ arkasında, 45° geriye
  yaslı; görünmez takviye (`takviye_renk` marka camgöbeği, `hacim=False`) yakın numuneleri boyar,
  1/r² düşüşü sola doğru sıcak sıyırma ışığına (3100 K, plinth seviyesinin 11 cm üstü) devreder.
- Sıcak sıyırma ışığına `isik_haric(..., [plinth])`: plinth üstünü yalnız modül aydınlatır (düşüş
  gradyanı okunur). Modül yüzünü bütün set ışıklarından çıkar: kadife siyah kahverengiye dönmez.
- Plinth ön yüzü: üst düzlemin ALTINA konan alçak şerit ışık (üst yüzü göremez) + `post --siyah`.

## Fuaye ekran havuzu (04 revizyon 2)
- Ekran boyunda takviye uzak zemini de boyar. Havuz için ayrı, kameraya ve yansımaya görünmez alan
  ışığı: ekranın alt yarısından öne-aşağı (60×50 cm, 25 W, içerik ortalaması mavi-mor, yayılma 130°).
  Totem önünde ~1–1,5 m'de söner, güneş lekesine karışır.
- Panelli duvar: kapı kasasının iç yüzünden duvarı yalayan ince, soğuk şerit (5 W, 7500 K); rezervde
  p99 ≤ %15 ve mavi satır ≥ 4.5:1'i ölç (03/04 ölçüm betiği notlar.md'de).
