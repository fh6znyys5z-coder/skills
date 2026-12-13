# Parfüm "Love, Dont Be Shy": 10 sn sinematik reklam, Google Flow prompt paketi

Bu bir prompt paketidir, video üretilmedi. Tarih: 2026-12-13. Kaynak: kullanıcının yüklediği ürün fotoğrafı (masa üstü).
Marka adı, notalar ve fiyat bilinmiyor; prompt'ta koku ya da içerik iddiası yok.

## Fikir: "Örtü"
Şişe karanlıkta, ince bir ipek örtünün altında saklanıyor: çekingen. Sıcak bir hava akımı örtüyü kaldırıyor,
ışık camı buluyor, sıvı içeriden yanıyor. Son karede şişe tam karşıdan, ışığın ortasında duruyor ve üzerindeki
"Love, Dont Be Shy" baskısı net okunuyor. Mesajı yazı değil görüntü veriyor: örtüyü bırak, görün.

## Çekim listesi (10 sn, 2 klip)

| Sn | Klip | Çekim / kamera | Görüntü | Ses |
|---|---|---|---|---|
| 0–1 | 1 | Makro, karanlık, yavaş dolly-in başlar | Şişe şeffaf şampanya-pembe ipeğin altında; yalnız altın kapak kumaşın içinden parlıyor; örtü titriyor (kanca) | İpek hışırtısı, derin çello notası |
| 1–4 | 1 | Dolly-in sürer | Örtü yukarı kayıyor; pahlı cam kenarları ışığı yakalıyor; sıvı arkadan gelen ışıkla yanmaya başlıyor | Çello yükseliyor |
| 4–6 | 1 | Dolly-in biter (yakın plan) | Örtü kadrajın üstünden uçup gidiyor; şişe çıplak, sıvı amber parlıyor, siyah zeminde sıcak ışık kırılmaları | Tek bir kristal cam çınlaması |
| 6–9 | 2 | Kesme. Kahraman çekim, sabit kamera | Şişe tam karşıdan, ortada; baskı net; yumuşak bir ışık çizgisi camı soldan sağa bir kez tarıyor, altın kapakta küçük parlama; arkada örtü odak dışında yere iniyor | Çello sıcak bir akora çözülüyor, hafif cam sesi |
| 9–10 | 2 | Sabit | Görüntü duruyor, son kart için boş alan | Sessizliğe iniyor |

## Flow'da kullanım
1. labs.google/flow adresinde yeni proje açın, oranı 9:16 seçin (Reels/TikTok/Shorts için; 16:9 isterseniz prompt'lardaki "Vertical 9:16" ifadesini "Horizontal 16:9" yapın).
2. Ürün fotoğrafını görsel referans (Ingredients) olarak yükleyin.
3. Model: listede Omni (1.2 Flash) varsa onu seçin, süre serbest girilebiliyor: Klip 1 = 6 sn, Klip 2 = 4 sn. Veo 3.1 kullanacaksanız Ingredients to Video Fast/Lite'ta çalışır, Quality'de çalışmaz ve klipler 8 sn olur; Scene builder'da Klip 1'i 6 sn'ye, Klip 2'yi 4 sn'ye kırpın.
4. Her prompt için 2 varyasyon üretin, şişe ve baskı en doğru kalanı seçin.
5. Scene builder'da Klip 1 + Klip 2'yi sıraya koyup dışa aktarın (ya da indirip Edits/CapCut'ta birleştirin).
6. Baskı Klip 2'de bozulursa "daha temiz yol"u kullanın: önce aşağıdaki kahraman görsel prompt'uyla Flow'da temiz ürün görseli üretin, sonra bunu Frames to Video'da ilk kare yapıp Klip 2 prompt'unu 4 sn çalıştırın.

## Klip 1: Örtü (6 sn)
```
Vertical 9:16 cinematic perfume commercial shot, 6 seconds. Close-up on a 100mm macro lens at bottle height, shallow depth of field. The product is the exact perfume bottle from the reference image: a tall rectangular clear glass flacon with a thick clear glass base, pale golden liquid, a thin transparent dip tube inside, a polished gold collar and a square polished gold cap with beveled corners, and the existing black diagonal print "Love, Dont Be Shy" running upward from lower left to upper right on the front glass. Keep the bottle exactly as in the reference image: shape, proportions, gold cap and printed text unchanged; do not rewrite, translate, add or remove any lettering. At the start the bottle stands alone in near darkness, fully draped in a sheer champagne-blush silk chiffon veil; only the gold cap glints through the fabric. Within the first second a warm current of air catches the veil; it trembles, then slides upward off the bottle in one slow fluid motion and floats out of the top of the frame, revealing the bare glass. Setting: a seamless black studio void with a black mirror-gloss acrylic floor. Lighting: a single hard 3200K tungsten spotlight from behind and slightly above backlights the glass so the pale golden liquid glows amber from inside, thin rim lights trace the beveled glass edges, warm caustics pool on the black floor, high contrast with deep blacks. Camera: one slow continuous dolly-in from medium close-up to close-up, no other camera movement. Color and texture: black, champagne gold, warm amber and a hint of blush rose, fine 35mm film grain, soft halation on highlights, smooth round bokeh. Atmosphere: light haze in the beam and a few slow floating dust motes, intimate and hushed turning bold. Audio: no dialogue, no voice; the soft hush of silk sliding, a low warm cello note swelling under a slow pulse, and a single crystalline glass chime at the moment the veil leaves the bottle. No added text, no captions, no logos, no watermark, no hands, no people.
```

## Klip 2: Kahraman çekim (4 sn)
```
Vertical 9:16 cinematic perfume hero shot, 4 seconds. Front-on medium close-up, 85mm lens at the height of the bottle's center, focus deep enough that the whole bottle and its front print are sharp. The product is the exact perfume bottle from the reference image: a tall rectangular clear glass flacon with a thick clear glass base, pale golden liquid, a thin transparent dip tube inside, a polished gold collar and a square polished gold cap with beveled corners, and the existing black diagonal print "Love, Dont Be Shy" running upward from lower left to upper right on the front glass. Keep the bottle exactly as in the reference image: shape, proportions, gold cap and printed text unchanged; do not rewrite, translate, add or remove any lettering. The bottle stands upright and centered, squarely facing the camera, with a clean reflection beneath it; behind it a sheer champagne-blush silk veil drifts slowly down to the floor, soft and out of focus. Setting: a seamless black studio void with a black mirror-gloss acrylic floor. Lighting: a single hard 3200K tungsten spotlight from behind and slightly above backlights the glass so the pale golden liquid glows amber from inside, thin rim lights trace the beveled glass edges, warm caustics pool on the black floor, high contrast with deep blacks; a soft warm light streak sweeps once slowly from left to right across the front glass and flares gently on the gold cap, and the print stays fully readable throughout. Camera: locked-off static camera, no camera movement. Color and texture: black, champagne gold, warm amber and a hint of blush rose, fine 35mm film grain, soft halation on highlights, smooth round bokeh. Atmosphere: light haze in the beam, calm, confident and final; the last second holds completely still. Audio: no dialogue, no voice; the cello resolves into a warm sustained chord, a faint clear glass ting as the light passes the cap, then quiet. No added text, no captions, no logos, no watermark, no hands, no people.
```

## Daha temiz yol: kahraman ilk kare görseli (Flow görsel üretimi, fotoğraf referans olarak ekli)
```
Vertical 9:16 studio product photograph. Front-on shot at the height of the bottle's center, 85mm lens, whole bottle sharp. Use the perfume bottle from the attached reference image exactly as it is: same shape and proportions, thick clear glass base, pale golden liquid, thin transparent dip tube, polished gold collar, square polished gold cap with beveled corners, and the black diagonal print "Love, Dont Be Shy" unchanged. Remove the desk and every background object. The bottle stands centered on a black mirror-gloss acrylic floor with a clean reflection in a seamless black studio void. Lighting: a single hard 3200K tungsten spotlight from behind and slightly above backlights the glass so the liquid glows amber, thin rim lights trace the beveled glass edges, warm caustics pool on the floor, deep blacks. A sheer champagne-blush silk veil lies softly out of focus behind the bottle. Fine 35mm film grain, soft halation on highlights. No added text, no logos, no watermark, no hands.
```

## Negatif prompt
Flow arayüzünde ayrı negatif prompt alanı yok; yasaklar her prompt'un son cümlesinde.

## Daha iyi referans fotoğrafı (sonucu ciddi iyileştirir)
- Şişeyi düz, tek renk bir zemine (siyah ya da beyaz karton) koyun, arkada hiçbir nesne olmasın; telefonu şişenin orta yüksekliğinde tutup tam karşıdan çekin, baskı eğilmeden okunsun.
- Pencereden gelen yumuşak gün ışığı ya da tek bir lamba kullanın, flaş kullanmayın; camda ekran/klavye yansıması olmasın. Mümkünse bir de hafif yandan (3/4) kare çekip ikinci referans olarak ekleyin.

## Sonradan eklenecekler
- 9.0–10.0 sn: marka adı/logo (müşteri verirse), alt bölümde küçük ve ince; marka adı bilinmediği için şimdilik yer tutucu. Ek slogan önermiyoruz: mesajı şişenin üstündeki baskı zaten veriyor.
- Müzik: iki klibin sesi ayrı üretildiği için kesmede kopabilir; ya Klip 1'in sesini 10 sn'ye uzatın ya da tek bir telifsiz müzik koyun (Meta Sound Collection).
- Paylaşırken platformun yapay zekâ etiketini açın (Instagram "AI info", TikTok "AI-generated").

## Beklenti notu
- Baskı: model yazıyı yeniden çizebilir (harf kayması, "Don't" yazması, açının değişmesi). Bunu en çok sabit kamera ve temiz ilk kare önler; bozuk çıkan varyasyonu kullanmayın.
- Cam ve sıvı: örtü kalkarken camın kalınlığı, sifon borusu ve sıvı seviyesi kare kare değişebilir; şişe hafifçe "akabilir". 2 varyasyon üretip en sağlamını seçin.
- Ajans farkı: bu paket bir yapay zekâ çekimidir, şişenin gerçek ölçülerine sadık 3D/CGI üretim değildir; ürün ayrıntısı birebir garanti edilmez.

Kaynaklar (araç bilgisi, 2026-12-13): Google Flow yardım sayfası (support.google.com/flow/answer/16352836, arama özeti), Android Authority ve Digital Trends Omni 1.2 Flash haberleri (arama özeti; sayfalar ağ kısıtı nedeniyle açılamadı).
