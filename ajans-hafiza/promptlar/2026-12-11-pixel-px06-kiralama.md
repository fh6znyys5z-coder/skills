# PX-06 Kiralama: "Salon değişir, ekran gelir." Yapay zekâ aracı için kopyala-yapıştır prompt paketi (2026-12-11)

> **Prompt paketi, üretim yapılmadı.** Bu dosyadaki promptlarla henüz video ya da görsel üretilmedi.
> Kaynaklar: `markalar/pixel.md` (teyitli hizmetler, renkler), `projeler/2026-12-07-pixel-led-gorselleri/karar.md` (başlık sistemi: çift numaralı işte "ekran + fiil", PX-NN sayacı), `metinler-v5.md` (ses, açıklama kalıbı), `gorseller/v5/reels/kurgu-v2.md` §A (PX-05 "Pikselden sahneye". Bu iş onu tekrar etmiyor: makro yok, piksel yok, kabin birleşmesi yok), `promptlar/2026-12-10-pixel-px05-reels.md` (düzen), `dersler.md` (4, 15, 18), `araclar.md`.

## 1. Fikir

**Seçilen: "Aynı ekran, başka sahne."** Kamera her planda aynı yükseklikte ve aynı lensle, aynı LED ekrana doğru aynı yavaş hızla ilerler. Ekran, truss ve yanındaki iki siyah nakliye kasası (road case) karede hiç kıpırdamaz. Değişen tek şey çevredeki etkinlik: önce lansman salonu, sonra gala balosu, en son açık hava gecesi. İzleyici yazıya gerek kalmadan şunu okur: bu ekran bir yere ait değil, her etkinliğe gelip kuruluyor. Kiralama da tam olarak bu.
- Gerekçe: Kiralamanın özü "aynı ekran, her hafta başka sahne". Bu fikir bunu tek bir görsel kuralla (sabit ekran, değişen dünya) ve eşleşen kesmeyle anlatıyor, açıklayıcı bir cümleye gerek bırakmıyor. Nakliye kasaları "geldi, kuruldu, gidecek" bilgisini sessizce taşıyor. Mekân türü her planda siluet, masa ve gökyüzü işaretleriyle ilk bakışta okunuyor (ders 18).

**Elenen: "Gece sökümü / yol".** Etkinlik biter, ekran sökülüp kasalara girer ve tırla bir sonraki şehre gider. Çok plan gerektiriyor, tır ve yol görüntüsü klişe, yapay zekâda tutarlılığı zayıf, ayrıca ekran filmin çoğunda kapalı.

**Sonradan eklenecek tek satır (karar.md sistemi: çift numara = "ekran + fiil"):** `Salon değişir, / ekran gelir.`
- 1. satır `#FFFFFF`, 2. satır `#3D8EFF`. Satırlar 14 ve 12 karakter, 14 karakter sınırının içinde. "gelir" son karttaki "Gelecektir" ile kendiliğinden kafiye kuruyor. "Görünürlük" kelimesi kullanılmadı, yalnız sloganda kalıyor.
- Fiyat, adet, ölçü, teknik özellik ve "en/1 numara" türü iddia yok.

## 2. Video: Reels 9:16 (toplam 12 sn = 9,6 sn görüntü + 2,4 sn son kart)

### 2a. Ana prompt: tek plan, 10 sn
10 sn ya da daha uzun tek plan üretebilen araçlar içindir (Kling 10 sn, Seedance 2.5, Hailuo H3). Veo 3.1 en fazla 8 sn ürettiği için Veo'da 2b'yi kullanın.

```
Vertical 9:16 cinematic shot, eye-level wide shot from behind the audience, centred on the screen, 35mm lens, deep focus. A wide LED video wall built from square black cabinets with fine visible seams, mounted on a black truss frame, fills the middle third of the frame and plays a slow abstract wave of electric blue, cyan and violet light; two black road cases on castors stand at the left base of the wall. The screen, the truss and the road cases never change while the venue around them transforms twice through soft seamless dissolves: first a product-launch conference hall with rows of seated audience seen from behind as soft dark silhouettes, a plain black lectern beside the screen and a low cool 5000K ceiling wash; at one third of the shot it becomes a gala ballroom with round banquet tables in white cloths, guests as out-of-focus silhouettes and 2700K candle centrepieces glowing on every table; at two thirds it becomes an open-air event at night with a standing crowd in silhouette, a few raised arms, haze drifting through the screen light and a deep navy night sky above the truss. In every venue the screen is the key light, spilling blue and cyan onto the audience, and the upper fifth of the frame stays dark. The camera makes one slow, constant dolly-in toward the screen for the whole shot, with no cuts and no other camera movement. Deep near-black shadows, soft bloom around the screen, subtle film grain, vertical lines straight. No text, no logos, no signage, no faces in focus.
```

### 2b. 3 parçalı sürüm: eşleşen kesme (araç 4–5 sn ile sınırlıysa; **önerilen üretim yolu**)
Her parça ayrı üretilir, kurguda sert kesmeyle uç uca eklenir. Süreklilik için şu cümleler üç parçada **harfi harfine aynıdır**: format/lens, ekran + kasalar, ışık, kamera hareketi, renk/film dili, yasaklar. Parçadan parçaya yalnız mekân cümlesi değişir. Kurguda her parçadan 3,2 sn kullanılır.

**Parça 1: Lansman salonu (0,0–3,2 sn)**
```
Vertical 9:16 cinematic shot, eye-level wide shot from behind the audience, centred on the screen, 35mm lens, deep focus. A wide LED video wall built from square black cabinets with fine visible seams, mounted on a black truss frame, fills the middle third of the frame and plays a slow abstract wave of electric blue, cyan and violet light; two black road cases on castors stand at the left base of the wall. The venue is a product-launch conference hall: rows of seated audience seen from behind as soft dark silhouettes, a plain black lectern beside the screen, a low cool 5000K ceiling wash. The screen is the key light, spilling blue and cyan onto the audience, and the upper fifth of the frame stays dark. The camera makes one slow, constant dolly-in toward the screen, with no other camera movement. Deep near-black shadows, soft bloom around the screen, subtle film grain, vertical lines straight. No text, no logos, no signage, no faces in focus.
```

**Parça 2: Gala balosu (3,2–6,4 sn)**
```
Vertical 9:16 cinematic shot, eye-level wide shot from behind the audience, centred on the screen, 35mm lens, deep focus. A wide LED video wall built from square black cabinets with fine visible seams, mounted on a black truss frame, fills the middle third of the frame and plays a slow abstract wave of electric blue, cyan and violet light; two black road cases on castors stand at the left base of the wall. The venue is a gala ballroom: round banquet tables in white cloths, guests seated as out-of-focus silhouettes, 2700K candle centrepieces glowing on every table, a dimmed crystal chandelier at the top edge of the frame. The screen is the key light, spilling blue and cyan onto the audience, and the upper fifth of the frame stays dark. The camera makes one slow, constant dolly-in toward the screen, with no other camera movement. Deep near-black shadows, soft bloom around the screen, subtle film grain, vertical lines straight. No text, no logos, no signage, no faces in focus.
```

**Parça 3: Açık hava gecesi (6,4–9,6 sn)**
```
Vertical 9:16 cinematic shot, eye-level wide shot from behind the audience, centred on the screen, 35mm lens, deep focus. A wide LED video wall built from square black cabinets with fine visible seams, mounted on a black truss frame, fills the middle third of the frame and plays a slow abstract wave of electric blue, cyan and violet light; two black road cases on castors stand at the left base of the wall. The venue is an open-air event at night: a standing crowd in silhouette with a few raised arms, haze drifting through the screen light, a deep navy night sky above the truss. The screen is the key light, spilling blue and cyan onto the audience, and the upper fifth of the frame stays dark. The camera makes one slow, constant dolly-in toward the screen, with no other camera movement. Deep near-black shadows, soft bloom around the screen, subtle film grain, vertical lines straight. No text, no logos, no signage, no faces in focus.
```

### 2c. Görselden videoya akışı (tutarlılık için en güvenli yol)
Önce üç ilk kareyi görsel modelinde üretin, aralarından ekranı ve kasaları en çok birbirine benzeyen üçlüyü seçin. Sonra her kareyi video aracına "ilk kare" (image-to-video) olarak verip aşağıdaki hareket prompt'unu kullanın. Elinizde müşterinin kendi LED ekranının ya da nakliye kasasının fotoğrafı varsa ve kullanım izni alınmışsa, bu fotoğraf görsel modeline referans olarak eklenebilir.

İlk kare 1 (Midjourney)
```
Vertical cinematic still, eye-level wide shot from behind the audience, centred on the screen, 35mm lens, deep focus. A wide LED video wall built from square black cabinets with fine visible seams, mounted on a black truss frame, fills the middle third of the frame and shows a soft abstract wave of electric blue, cyan and violet light; two black road cases on castors stand at the left base of the wall. A product-launch conference hall: rows of seated audience seen from behind as soft dark silhouettes, a plain black lectern beside the screen, a low cool 5000K ceiling wash. The screen is the key light, spilling blue and cyan onto the audience; dark ceiling across the upper fifth. Deep near-black shadows, soft bloom around the screen, subtle film grain, vertical lines straight --ar 9:16 --raw --no text, letters, logo, watermark, signage
```

İlk kare 2 (Midjourney)
```
Vertical cinematic still, eye-level wide shot from behind the audience, centred on the screen, 35mm lens, deep focus. A wide LED video wall built from square black cabinets with fine visible seams, mounted on a black truss frame, fills the middle third of the frame and shows a soft abstract wave of electric blue, cyan and violet light; two black road cases on castors stand at the left base of the wall. A gala ballroom: round banquet tables in white cloths, guests seated as out-of-focus silhouettes, 2700K candle centrepieces glowing on every table, a dimmed crystal chandelier at the top edge. The screen is the key light, spilling blue and cyan onto the audience; dark ceiling across the upper fifth. Deep near-black shadows, soft bloom around the screen, subtle film grain, vertical lines straight --ar 9:16 --raw --no text, letters, logo, watermark, signage
```

İlk kare 3 (Midjourney)
```
Vertical cinematic still, eye-level wide shot from behind the audience, centred on the screen, 35mm lens, deep focus. A wide LED video wall built from square black cabinets with fine visible seams, mounted on a black truss frame, fills the middle third of the frame and shows a soft abstract wave of electric blue, cyan and violet light; two black road cases on castors stand at the left base of the wall. An open-air event at night: a standing crowd in silhouette with a few raised arms, haze drifting through the screen light, a deep navy night sky above the truss. The screen is the key light, spilling blue and cyan onto the crowd; dark sky across the upper fifth. Deep near-black shadows, soft bloom around the screen, subtle film grain, vertical lines straight --ar 9:16 --raw --no text, letters, logo, watermark, signage
```

Hareket prompt'u (üç ilk kare için de aynı; Kling / Veo image-to-video)
```
The camera makes one slow, constant dolly-in toward the LED screen. The abstract blue, cyan and violet light on the screen flows slowly; the screen, truss and road cases stay rigid and unchanged; the audience silhouettes shift slightly; haze drifts gently. No other camera movement, no cuts, no text, no logos, no faces in focus.
```

### 2d. Negatif prompt (Kling'de ayrı alan; Veo'da API `negativePrompt`, Flow arayüzünde alan yoksa kullanmayın)
```
text, letters, subtitles, captions, logo, watermark, signage, brand names, warped screen, bent LED wall, curved screen edges, melting geometry, morphing furniture, flickering seams, moire, extra limbs, distorted hands, faces in focus, close-up faces, cartoon, plastic CGI look, oversaturated neon, magenta lighting, amber neon, handheld shake, whip pan, zoom
```

### 2e. Araç ayarları
| Araç | Ne için | Ayar |
|---|---|---|
| **Kling 3.0 / 4.0** (önerilen) | Fiyat/performansta en iyisi, negatif prompt alanı ve image-to-video var | 9:16 · tek plan 10 sn (2a) ya da parça başı 5 sn (2b/2c) · 1080p ücretli plan (ücretsiz katman filigranlı, teslime uygun değil) |
| **Veo 3.1** (Flow / Gemini API) | Işık ve doku kalitesi yüksek | 9:16 · parça başı 4 ya da 6 sn (en fazla 8 sn, 2a'ya uygun değil) · ses kapalı ya da kurguda değiştirilir · API'de üç parçaya aynı `seed` verilir. Not: Veo 3.1 Preview API modelleri kapanıyor, Omni Flash'a yönlendiriliyor |
| **Seedance 2.5 / Hailuo H3** | 2a'yı tek plan denemek için (H3 15 sn, Seedance 30 sn'ye kadar) | 9:16 · 10 sn |
| **Midjourney** | 2c ilk kareleri | `--ar 9:16 --raw`. Model sürümü belirtilmedi, varsayılan model kullanılır. Eski bir sürümde `--raw` hata verirse `--style raw` yazın |

- Kurgu: üç parçayı sert kesmeyle birleştirin, geçiş efekti eklemeyin. Kesmenin gücü ekranın karede aynı yerde durmasından gelir. Parçalar arasında ekran konumu kayarsa kurguda ölçek ve konumla hizalayın.
- Ses (kurguda; telifsiz kaynak, ör. Meta Sound Collection): her kesmede ortam sesi değişsin: salon uğultusu, ardından kadeh ve çatal tınısı, en son açık hava kalabalığı. Altta aynı düşük elektrik uğultusu sürer (ekranın sesi).

### 2f. Sonradan eklenecekler (Poppins Bold; Reels güvenli alanı: üstten 270 px, alttan 670 px boş)
| Zaman | Öğe |
|---|---|
| 0,8–6,2 sn | `Salon değişir,` (beyaz). Ekranın üstündeki karanlık bantta, ilk kesmenin üstünden geçer |
| 6,6–9,3 sn | `ekran gelir.` (`#3D8EFF`). Aynı konumda, 1. satırın altında. 1. satır 6,2 sn'de söner, 2. satır tek başına okunur |
| 9,6–12,0 sn | **Son kart** (`#06070C` zemin): PiXeL logosu (`logo-pixel-acik.svg`, yeniden çizilmez) · `Görünürlük Gelecektir.` · `Etkinliğinizi anlatın →` · resmî WhatsApp ikonu + `0532 696 72 99` · `Referans kodu: PX-06` · alt gradyan şerit `#1F7BFF → #22D3EE → #8B5CF6` |
| 9,6–12,0 sn | Son kartta en altta, küçük, `#9AA4BD`: `Temsilî görselleştirmedir.` |

**Instagram açıklaması (öneri; metin yazarı ve müdür onayından sonra yayımlanır, metinler-v5 kalıbı):**
```
Teklif için WhatsApp'tan PX-06 yazmanız yeterli.
PX-06 · Etkinlik kiralama

Lansman, gala ya da açık hava: LED ekran etkinliğinize gelir, kurulur, etkinlik bitince sökülür. İç ve dış mekân için kiralayabilirsiniz; kurulum ve teknik destek dahil. Satış ve kiralamada 81 ilde randevuyla çalışıyoruz.

WhatsApp 0532 696 72 99 · info@pixelxnetwork.com
Görünürlük Gelecektir.
Temsilî görselleştirmedir.

#pixelxnetwork #ledekran #ledekrankiralama #sahneekrani #etkinlik #lansman #organizasyon
```

## 3. Görsel: Instagram ana görseli 4:5
Fikir tek karede: tek bir LED ekran, ortadan dikey bir çizgiyle ikiye bölünmüş bir salonun iki yarısında da kesintisiz devam ediyor. Sol yarı gala balosu, sağ yarı lansman salonu. Aynı ekranın iki etkinliğe birden ait olduğu ilk bakışta okunur.

**Midjourney**
```
Vertical editorial photograph, eye-level wide shot from behind the audience, 28mm lens, deep focus. One continuous wide LED video wall built from square black cabinets with fine visible seams, mounted on a black truss frame, centred in the frame and showing a soft abstract wave of electric blue, cyan and violet light; two black road cases on castors stand at its left base. The room is split exactly down the vertical centre line into two different events that share the same screen: the left half is a gala ballroom with round banquet tables in white cloths, 2700K candle centrepieces and guests as out-of-focus silhouettes; the right half is a product-launch conference hall with rows of seated audience seen from behind as dark silhouettes under a low cool 5000K ceiling wash. The split is a clean straight vertical line through floor, walls and ceiling, and the screen crosses it unbroken. The screen is the key light, spilling blue and cyan across both audiences; dark ceiling across the top fifth, dark carpet across the bottom quarter. Deep near-black shadows, soft bloom around the screen, subtle film grain, vertical lines straight --ar 4:5 --raw --no text, letters, logo, watermark, signage
```

**GPT Image / Flux notu:** Midjourney bölünmüş kompozisyonda iki mekânı çoğu zaman birbirine karıştırır. Keskin dikey ayrım tutmazsa aynı metni `--ar` ve `--no` kısmını silerek GPT Image'a (4:5 / 1024×1280) ya da Flux'a verin. Bu modeller yönergeye daha sıkı uyar. Flux'ta negatif alan varsa 2d'deki listeyi kullanın. Hiçbiri tutmazsa ajans tarafında güvenli yol şudur: 2c'deki iki ilk kareyi aynı ekran hizasında ortadan birleştirmek (kompozit).

**4:5 için sonradan eklenecekler (tasarım ekibi seri ızgarasına yerleştirir):** üst bantta logo + `DIGITAL DISPLAY NETWORK` · alt karanlık bantta başlık `Salon değişir, / ekran gelir.` (2. satır `#3D8EFF`) · `Etkinliğinizi anlatın →` CTA hapı · `Referans kodu: PX-06` · iletişim satırı (WA ikonu + 0532 696 72 99 · info@pixelxnetwork.com · IG ikonu + @pixelxnetwork) · `Görünürlük Gelecektir.` · `Temsilî görselleştirmedir.` · alt gradyan şerit.

## 4. Beklenti notu
- **Tutarlılık:** Ekranın kabin sayısı, oranı ve kasaların yeri parçadan parçaya birebir aynı çıkmaz. Fikir bu eşleşmeye dayandığı için 2c (ilk kare) + kurguda hizalama zorunlu sayılmalı. 2a'daki tek plan dönüşümünde ise geçiş anlarında masa ve kalabalığın erimesi, ekran kenarlarının eğilmesi sık görülür. Teslim yolu 2b/2c'dir.
- **Doku ve insan:** LED dikiş çizgileri dolly hareketinde moiré ya da titreme yapabilir. Kalabalıkta kol ve el bozulmalarına karşı insanlar bilerek siluet ve odak dışı tarif edildi. Yakın yüz istenmemeli.
- **Ajans üretiminden farkı:** Bu çıktı temsilîdir ve gerçek bir PiXeL kurulumu değildir. "Referans işimiz" diye sunulmaz. PX-05'teki gibi ölçülmüş ışık ve milimetrik ekran eşleşmesi beklenmemeli. Yazı, logo ve kod yalnız kurguda eklenir (ders 4).

**Yapay zekâ etiketi:** Instagram/Facebook'ta gerçekçi yapay zekâ görüntüsü içeren gönderide "Yapay zekâ bilgisi" (AI info) etiketi işaretlenir. Görseldeki "Temsilî görselleştirmedir." satırı bu etiketin yerini tutmaz.
