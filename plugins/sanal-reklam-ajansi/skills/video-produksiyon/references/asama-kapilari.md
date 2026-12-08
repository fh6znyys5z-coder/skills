# Aşama kapıları

Her aşama: **girdi → çıktı → sorumlu → kabul ölçütleri**. Kapı (V0–V3) geçilmeden sonraki pahalı aşama başlamaz.
Kapı kararı `inceleme-V<N>.md`'ye yazılır; ilk satır `KARAR: ONAY` ya da `KARAR: REVİZYON` (V3'te puanla).
Revizyon notları en fazla 5, somut (kare numarası, px, sn, dB). Tur sınırı: V1 ≤ 2, V2 ≤ 2, V3 ≤ 3; aşılırsa
müdür yolu değiştirir (ör. Y1 → hibrit), aynı şeyi dördüncü kez denemez.

## Video fark testi (V1'de fikre, V3'te filme; `kalite-standartlari.md` §0 + video ek maddeleri)
`inceleme-V1.md` ve `inceleme-V3.md`'nin ilk bölümü:
1. **Düz istem kıyası:** `kiyas.md`'deki "hazır araç çıktısı" ile yan yana konunca ajans filminde, hazır aracın
   veremeyeceği **en az iki** şey adlandırılabiliyor mu? Sayılanlar: tek bir tasarlanmış hareket fikri; kare-hassas
   ses-görüntü senkronu; marka kimliğine birebir görüntü içeriği (logo SVG, HEX, font); doğru Türkçe yazı; ürünün
   referanstan ölçülmüş gerçek oranı/malzemesi; döngü kafiyesi; bilinçli ışık kurgusu. **Sayılmaz:** "daha yüksek
   çözünürlük", "daha temiz", "daha uzun".
2. **Ana görüntü ajansın mı?** Filmin süresinin ≥ %70'i ajansın ürettiği görüntü mü (Y1/Y2/kompozit)?
   Müşteri medyası yalnız kanıt karesi ya da kompozit parçası.
3. **Sessiz + yazısız test:** Ses kapalı ve yazı katmanı kapalıyken görüntü fikri anlatıyor mu?
4. **Portföy testi:** Ödüllü bir prodüksiyon evinin reel'inde utandırmaz mı?
Biri tutmazsa: V1'de REVİZYON (konsepte dön), V3'te puan tavanı 70.

---

## A0 · İstem → brief · koordinatör · **V0 marka kapısı**
- Girdi: kullanıcının düz istemi. Çıktı: `brief.md` (şablon `../reklam-ajansi/templates/brief-sablonu.md`) + video alanları:
  süre, oran(lar), kullanım türü (reklam/organik), ses politikası, teslim paketi, başarı ölçütü.
- Varsayılanlar SKILL.md A0'daki gibidir; varsayımlar brief'te "Varsayım" başlığıyla yazılır.
- **V0 (ikili):** `markalar/<marka>.md` müşteriden alınmış/ölçülmüş mü (logo dosyası, renk, font, iletişim,
  ürün/hizmet detayı)? Hayırsa yalnız bunlar sorulur, üretim başlamaz. Yaratıcı yön sorulmaz.
- Kabul: brief'te ölçülebilir başarı ölçütü var (ders 1); teyitsiz vaat (fiyat, kapsam, şehir) yok (ders 11).

## A1 · Konsept · marka-sesi-direktoru + video-yonetmeni (+ ai-video-uretmeni `kiyas.md`)
- Çıktı: `konsept.md` (fikir cümlesi, söz/slogan), `video/tretman.md` (görüntü fikri), `video/kiyas.md`.
- `kiyas.md` (ai-video-uretmeni): kullanıcının istemini **olduğu gibi** hazır bir araca yazılacak prompt'a çevir;
  `araclar.md`'deki güncel modellerin tipik çıktısını tarif et (stok görünüm, jenerik dolly/orbit, bozuk yazı/logo,
  yanlış ürün oranı, jenerik müzik, süre sınırı). API varsa düşük çözünürlüklü bir örnek üret ve `kiyas/` altına koy.
- Kabul: fikir tek cümle; **tek hareket** (filmi taşıyan bir kamera/biçim hareketi); tretman yazısız da çalışıyor;
  ses kılavuzunun yasak listesine uyuyor; kıyas yazılı.

## A2 · Tretman + storyboard + shot listesi · video-yonetmeni
- Çıktı: `video/shot-listesi.md` (`shot-listesi-sablonu.md`), storyboard kareleri (Y1: kaba blokaj render'ı
  432×768/16 örnek; Y2: HTML karesi) `video/animatik/storyboard/`.
- Kabul ölçütleri:
  - Süre kareyle yazılmış (30 fps, `f = 30·t + 1`), toplam = brief süresi ±15 kare.
  - Yapı: kanca %10–15 · açılım · doruk (~%55'te, önünde 0,3–0,6 sn nefes) · imza ≥ 2 sn (`ritim-ve-kurgu.md`).
  - Her planın **tek** yeni bilgisi yazılı; aynı bilgiyi tekrarlayan plan yok.
  - İlk kare siyah değil, ≤ 0,5 sn içinde görsel olay; f1'de kamera hareket hâlinde.
  - Her yazı: kelime sayısı, okunur kalma süresi (≥ kelime × 0,3 sn, ≥ 1,5 sn), konumu güvenli alan içinde.
  - Her ses olayı bir görüntü olayının kare numarasına bağlı.
  - Her plan için üretim yolu (Y1–Y4) ve maliyet sınıfı (`render-planlama.md`); kaba toplam süre bütçenin altında.
  - 1:1 ve 16:9 türetme notu her plan için (merkez güvenli mi, ayrı kamera mı) — `teslim-ozellikleri.md`.

## A3 · Ses ön tasarımı · video-editoru
- Çıktı: `video/ses/olaylar.json`, `ses.wav` (−14 LUFS, ≤ −1,5 dBTP), dalga biçimi PNG, filtergraph.
- Kabul: shot listesindeki her ses olayı JSON'da aynı karede; doruk öncesi nefes var; telefon hoparlöründe
  duyulur (alçak sesler harmonikli). Lisans: tamamen sentetik ya da belgeli.

## A4 · Animatik · 3d-hareket-tasarimcisi / grafik-tasarimci + video-editoru · **V1**
- Çıktı: `animatik-kilavuzlu.mp4` (güvenli alan + 3:4 kapak alanı + kare no, `kare_birlestir.py --kilavuz`),
  `animatik.mp4` (temiz), yazı katmanları bindirilmiş hâli (yazılar gerçek font ve konumda), kapak adayı.
- Maliyet: Y1 animatik ≤ 30 dk render (270×480, 8 örnek, hacim/MB kapalı); aşarsa `frame_step=2`.
- **V1 kabul listesi (müdür kareleri Read ile açar; `teslim_denetle.py` temas baskısı + kılavuzlu sürüm):**
  1. Video fark testi (yukarıda) fikre uygulandı ve geçti.
  2. İlk kare siyah değil; kanca olayı ≤ 0,5 sn; kapak karesi 3:4 alanda okunuyor.
  3. Zamanlama: her yazı okuma süresini karşılıyor; yazı bantları yazı süresince sakin/karanlık.
  4. Ses olayları görüntüyle aynı karede (kılavuzdaki kare numarasıyla ±1 kare).
  5. Hareketin sebebi ve varışı (settle) var; baş döndüren/sonsuz kayan hareket yok; doruk filmin en güçlü anı.
  6. Son kart ≥ 2 sn, CTA ≤ 4 kelime; son kare → ilk kare döngüsü sert değil.
  7. Seçilen üretim yolu ve kaba bütçe makul (V2'de ölçülecek).
- V1 ONAY = zamanlama ve fikir **kilitli**. Sonradan kare kaydırmak ses ve yazıyı yeniden üretmeyi gerektirir;
  yönetmen `shot-listesi.md`'de sürüm notu düşer.

## A5 · Look-dev + render planı · 3d-hareket-tasarimcisi / grafik-tasarimci + video-yonetmeni · **V2**
- Çıktı: `video/lookdev/` (3–5 anahtar kare **son çözünürlük ve son ayarlarla**: kanca, doruk, son kart arka planı,
  en riskli kare — moiré, hacim, hızlı hareket), 2× kırpımlar, `lookdev-karsilastirma.png` (`montage`),
  `render-plani.md` (`render-planlama.md` şablonu, `parca_render.py tahmin` ölçümüyle).
- **V2 kabul listesi:**
  1. Kareler fark testinin 1. ve 4. maddesini görüntü olarak karşılıyor (yazı olmadan da).
  2. Zanaat: firefly/gürültü lekesi yok; siyahlar kırık değil; ekran/ışık patlamıyor; temas gölgesi var;
     ölçek referans tablosuyla tutarlı (`3d-kk.md`); en riskli karede moiré yok (2× kırpım).
  3. Yazı bölgeleri (shot listesindeki koordinatlar) yazı için temiz; beyaz yazı kontrastı ≥ 4.5:1 (p99 parlaklığa karşı).
  4. Ardışık iki karenin farkında titreme (denoise flicker, kayan doku) yok.
  5. **Render planı bütçe içinde** (`render-planlama.md` kırmızı çizgileri); değilse plan maliyet düşürme
     merdiveninden hangi basamağı seçtiğini ve görüntüye etkisini (2× kırpımla) gösteriyor.
  6. Disk alanı yeterli; CPU'yu başka render kullanmıyor.
- V2 ONAY = görüntü ve süre bütçesi kilitli; son render başlar.

## A6 · Son render · 3d-hareket-tasarimcisi (takip: video-yonetmeni)
- `parca_render.py calistir ... --nice 10` arka planda; tek render (kilit). Yarıda kalırsa aynı komut.
- Ara KK: her ~60 karede bitenlerden temas baskısı (`montage` ya da geçici MP4 + `teslim_denetle.py`) → Read.
  Hata bulunursa render durdurulur, düzeltilir, yalnız etkilenen kareler silinip yeniden çizilir.
- Kabul: tüm kareler IEND ile bitmiş; `render-gunlugu.csv` ölçülen süreyi gösteriyor; plana göre sapma > %25 ise
  yönetmen koordinatöre bildirir (yeni teslim saati).

## A7 · Post · video-editoru (kurgu kararları: video-yonetmeni)
- Çıktı: `post/ana-9x16.mov` (ana kopya), `post/yazi/` katmanları, `kurgu-kararlari.md`, `video-editoru-notu.md`
  (tüm ffmpeg komutları).
- Kabul: süre brief ±0,5 sn; yazılar okuma süresi ve güvenli alanda; ses −14 LUFS ±1, ≤ −1 dBTP, olaylar ±1 kare;
  renk düzeltmesi siyahı ezmiyor, markanın HEX'lerini kaydırmıyor (logo/son kart karesinde ölç);
  banding yok (gerekirse render'a gren/dither, post'ta değil); yönetmen iç onayı (`kurgu-kararlari.md` sonunda).

## A8 · Teslim paketleri · video-editoru + grafik-tasarimci
- Çıktı: `teslim/` (`teslim-ozellikleri.md` listesi), `teslim-notu.md`, `teslim-kk.md` (`teslim_denetle.py --rapor`).
- Kabul: `teslim_denetle.py` tüm dosyalarda GEÇTİ (UYARI'lar notta gerekçeli); her dosyanın temas baskısı Read ile
  açıldı; kapaklar 3:4 alanda okunuyor; 1:1 ve 16:9 sürümlerde yazı/CTA kesilmiyor ve yeniden yerleşmiş.

## A9 · Son inceleme · ajans-muduru · **V3**
- Müdür: video fark testi → rubrik (video ek maddeleriyle, `kalite-standartlari.md`) → `inceleme-V3.md`.
- Müdür ana kopyayı ve her teslim dosyasını izler: `video_araclari.py kareler <dosya> <klasör> --adet 8` + temas
  baskısı + kapak Read ile; telefon önizlemesi (390 px genişliğe küçültülmüş kare) ile okunurluk.
- ≥ 85 ve kesin ret yok → ONAY → Müdür Raporu + müşteri puanı isteği → retrospektif → `metrik_kaydet.py`.
