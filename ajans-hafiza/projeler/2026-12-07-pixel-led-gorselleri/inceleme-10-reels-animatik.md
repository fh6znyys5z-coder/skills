KARAR: REVİZYON (68 · fark testinden kalıyor, tavan 70) · Animatik V1 son render'a GİDEMEZ · 6 not (3D: 1–4, video-editörü: 5–6)

# İnceleme 10: Reels "Pikselden sahneye" (PX-06) · animatik kapısı · 2026-12-08 · Ajans Müdürü / Kreatif Direktör

**Bakılanlar:** `animatik/pixel-reels-animatik.mp4` ve `-temiz.mp4` (540×960, 30 fps, 12,000 sn, H.264 + AAC 48 kHz). İki dosyadan da her 0,5 sn'de bir kare aldım (24 + 24) ve kılavuzlu/temiz çiftler hâlinde Read ile açtım. Kritik aralıkların hepsini `animatik/kareler/` içinden tek tek açtım: f1–25 (kanca), f96–166 (kabin halkaları), f171–212 (kararma ve açılış), f250–360 (logo ve iniş). Ölçümler: her kare için ortalama luma ve yazı bantlarının parlaklığı. Ses için ebur128, spektrum, 200 Hz yüksek geçiren "telefon" simülasyonu ve wav ile mp4 arasında çapraz korelasyon yaptım.
**Okunanlar:** `kurgu.md`, `3d-notu.md`, `sahne/sahne_reels.py` (kabin, kamera ve ışık anahtarları), `ses/pixel-reels-olaylar.json`, `hareket-tasarimi` skill'i ve `ses_tasarla.py`, inceleme-7 (Reels kararları), inceleme-9 (seri), plan-v5, kalite standartları, dersler, müdür talimatları.
**Çıta:** Müşteri fotoğrafta "yapay zekâ işi gibi" dedi ve videoda da aynı titizliği istiyor. Animatiği render kalitesine göre değil, anlatı, zamanlama ve ses üzerinden puanladım. Fark testini ise fikrin ekranda **görünen** hâline uyguladım. Kâğıttaki kurgu güçlü olabilir ama izleyici kurgu.md'yi okumaz, ekranda ne varsa onu görür.

## Fark testi (§0): "Hazır bir yapay zekâ video aracı bundan farklı ne verirdi?"
| Soru | Yanıt |
|---|---|
| 1. Hazır bir AI video aracı ya da şablon bunu verir mi? | **Bugünkü hâliyle büyük ölçüde evet.** "Tek LED pikselinin makrosu, kamera geri çekilip karanlık balo salonundaki LED duvarı gösteriyor" komutu bu iskeleti verir, büyük olasılıkla salonu da daha gerçekçi gösterir. Ajansın farkı kâğıtta var: kare kare senkron ses, logonun X'inden başlayan döngü kafiyesi, modüllerin birleşip duvarı kurması, "salon kararır, ekran başlar" ışık kurgusu. **Ama bunların üçü ekranda okunmuyor**: kabinler kadraj dışında oturuyor, salon aydınlık hâliyle hiç görünmüyor, X kafiyesi fark edilmiyor. Ekranda kalan şey, bir ızgaranın içinden geri zoom ve ardından mavi bir salon |
| 2. Ana görüntü ajansın mı? | **Evet.** Cycles, tek kesintisiz log-mesafe kamerası, marka SVG'sinden üretilmiş ekran içeriği. Müşteri medyası yok |
| 3. Portföy testi | **Hayır.** Makro kısım silikon tuş takımı gibi duruyor. Salon, 02'nin REVİZYON alan sahnesinin (kutu masalar, tek renk mavi, boşlukta asılı ekran) aynısı. Son 3 sn neredeyse durağan |
| **Sonuç** | **KALDI → tavan 70.** Fikir doğru, uygulama fikri görünür kılmıyor. Notlar 1–3 bu farkı ekrana taşımak için yazıldı |

## Rubrik (animatik, ham puan)
| Kriter | Puan | Gerekçe |
|---|---|---|
| Brief'e uyum | 14/20 | Beş vuruşun ikisi okunmuyor. "Modül → duvar" anında kabinler kadraj dışında kilitleniyor. "Salon" vuruşunda da salon kararmış hâliyle kadraja giriyor. Yazı katmanları ve son kart animatikte yok (not 6) |
| Fikir / kreatif güç | 14/20 | Pikselden sahneye tek plan güçlü ve markanın adına oturuyor. Ama görünen hâliyle jenerik bir "zoom out" |
| Görsel / işitsel zanaat | 10/20 | Filmin en parlak karesi doruk değil, f60 (makro dalga). Kararma sırasında ~0,5 sn simsiyah ekran var. Son 3 sn durağan. Ses tamamen tonal ve telefonda doruk duyulmuyor (not 5) |
| Mesaj netliği ve CTA | 10/15 | İlk 1 sn: tek mavi kare, ses ile hafif parlama var ama "yanma" olarak okunmuyor. Hikâye sessiz izlemede yarım kalıyor. CTA değerlendirilemedi, çünkü son kart yok |
| Marka tutarlılığı | 12/15 | Logo SVG nokta-matris ve HEX'ler doğru. Makroda piksel `#A0C4FF`'e patlayıp marka mavisini kaybediyor. Salon tek renk mavi (02'deki hatanın aynısı) |
| Teknik doğruluk | 8/10 | 540×960, 30 fps ve 12,000 sn doğru. −13,5 LUFS (±1 içinde), −1,5 dBTP. A/V kayması 2 ms, kusursuz. T1 bandı f91–105'te %18–27 (sınır ≤ %15). Alt kenarda mum denoise lekesi |
| **Toplam** | **68 → 68 (tavan 70)** | |

## Ne iyi (korunacak)
- **Senkron disiplini örnek seviyede.** Ses ile görüntü arasındaki fark 2 ms. f10 tıkı, f31/39/47/55 komşu tıkları, f196 tarama çizgisinin başlangıcı ve f271 hepsi doğru karede. Kare numaralı kilit sistemi doğru kurulmuş.
- **Kamera fiziği sağlam.** `log_d` f1–270 arasında monoton, geri tepme yok. Ölçek koşusunda hız algısı doğru, f270 varışı yumuşak. Dikeyler düz (shift). 28 mm'de bozulma yok. Kamera 2,45 m'de sıraların üstünden geri çekiliyor, bu kablolu kamera olarak inandırıcı.
- **Açılış anı (f196–212) filmin tek gerçek "ajans" anı.** Karanlıkta üstten alta inen tarama çizgisi, sandalye sırtlarına düşen ışık ve logo dalgası işliyor.
- Ekran içeriği marka SVG'sinden üretilmiş. Üçüncü taraf logosu, yüz ve teknik değer yok. Moiré yok (maske 1 → 0 doğru zamanlanmış).

## Revizyon notları (en fazla 6)

### 1. (3D) "Modül → duvar" görünür olsun. Kabinler kadrajın İÇİNDE otursun
**Sorun:** f106'da yatay görüş ≈ 0,5 m, yani tam bir kabin. Halka 1 kadraj dışından giriyor. f96–106 arasında karenin alt yarısı siyah, f110'da bu boşluk tek karede doluyor. Halka 2 (f121) ve halka 3 (f136) neredeyse tamamen kadraj dışında kilitleniyor. Sonuç: kilit sesi duyuluyor ama kilitlenen bir şey görünmüyor. Ses ile görüntü senkron, olay ise yok.
**Yapılacak:** Ses kareleri (106/121/136) kilitli kalsın, değişen kabinlerin yolu olsun. Patlatılmış ofset radyal +0,25 m değil, **kameraya doğru −Y 0,6–1,0 m** (+ 6–10° dönme) olsun. Böylece kabinler kamera ile duvar arasındaki hacimde, **kadrajın içinde** dursun ve oturmadan önceki 18 karede duvara doğru itilsin. Halka 1 kabinleri f88'den itibaren kadrajda, bokehli ve koyu siluetli görünsün. Kabin kasası 9 mm alüminyum kenar, arkası kablo ve kilit mandalı olarak okunsun. Komşu yanık piksellerin ışığı bu kenarlarda sıyırma ışığı yapsın.
**Kabul:** f100, f106, f118, f121, f133 ve f136'nın her birinde en az 3 hareketli kabin seçiliyor. Kilit karesinde kabin hareketini bitiriyor (2 mm oturma görünüyor). Kadrajda tek karede dolan siyah boşluk yok.

### 2. (3D) Salon kararmadan önce görülsün ve doruk filmin en parlak anı olsun
**Sorun:** f166'da duvar hâlâ kadrajı dolduruyor. Salon f176'dan sonra görünmeye başlıyor ve o anda zaten karanlık. "Salon kararır" yazısı ızgara görüntüsünün üstüne düşüyor. Kararma da "ekran söndü"den öte okunmuyor. Ölçülen ortalama luma: f60 **100/255** (filmin en parlak karesi, makro dalga kadrajı dolduruyor), açılış sonrası f205 **19/255**. f183–198 arasında luma < 10 (≈ 0,5 sn simsiyah ekran, Reels'te kaydırma riski).
**Yapılacak:**
- Kamera f150'de ≥ 6 m, f166'da ≥ 9 m olsun (`LOG` anahtarları). Tavan kove şeritleri, pilastr konturları ve sıraların üst kenarları f150–166 arasında %40'ta okunsun. Kararma f166–186 arasında olsun.
- Tam karanlık en fazla 9 kare sürsün (f187–195). Karanlıkta duvarın bekleme ızgarası %3–5'te seçilmeye devam etsin.
- Makro dalga (f43–79) bastırılsın: dalga bandı dışındaki pikseller %12 bekleme ışığında kalsın, f60'ta ortalama luma ≤ 45.
- Açılış f205–212 arasında ortalama luma ≥ 40, p99,5 ≥ 230 olsun. Kurgu kabul ölçütü 4 ("f196 filmin en parlak anı") sayısal olarak sağlansın.

### 3. (3D) Makro, ajansın imzası olsun, klavye tuşu değil (kanca)
**Sorun:** f1–60 arası yumuşak köşeli, pürüzsüz, plastik bir tuş takımı gibi duruyor. Hazır bir AI aracının bile daha "gerçek" vereceği tek yer burası. Yanık piksel AgX'te `#A0C4FF`'e patlıyor ve marka mavisi kayboluyor. f1'de piksel zaten %35 yanık. f1 ile f25 arasındaki fark yalnız bir ton açılması, kanca "yanma" olarak okunmuyor.
**Yapılacak:** Gerçek bir SMD yüzeyi kurulsun. Mat, hafif dokulu siyah maske, piksel sıraları arasında gölgelik (louvre) sırtları, epoksi kubbe ve kubbenin altında ayrı R/G/B die'lar olsun. Bunlar 100 mm makroda seçilsin, kubbede ince bir yansıma çizgisi olsun. Yuvarlatılmış kare biçim kubbenin ışık yayılımı olarak kalabilir (seri kuralı). Yanık piksel doygun kalsın: f18'de çekirdeğin dışı `#1F7BFF`'e ΔE ≤ 10, yalnız çekirdek beyaza yaklaşsın. f1'de piksel %0–10 olsun (die'lar ve maske seçilir, ilk kare siyah değil), f10–13'te tıkla birlikte tam yansın.
**Kabul:** f1, f13 ve f20 (kapak) 2× kırpımda "gerçek LED makro" okunuyor. f1 ile f13 arasındaki fark telefonda bir bakışta anlaşılıyor.

### 4. (3D) Salon, 02 revizyonunu devralsın
`sahne_reels.py` 02'nin salonunu "aynen" alıyor. inceleme-9'da 02 için yazılan sorunlar f205–360 arasında da birebir görünüyor: ön masalar kutu gibi, tek renk mavi, sahne platformu ve truss okunmuyor, ekran boşlukta asılı. Ayrıca f226'dan sonra alt kenarda turuncu bir leke var (mum, 8 örnek denoise).
**Yapılacak:** 02 plakası onaylandığında aynı salon modülü (kamera hariç) Reels'e taşınsın. Reels için ayrı bir salon düzeltmesi yapılmasın, tek kaynak olsun. Mum ışığı son ayarda (64 örnek) f250 tek karesinde test edilsin. Leke kalırsa mum ışık yarıçapı büyütülsün ya da dolaylı katkısı kapatılsın.
**Kabul:** Reels f270 karesi ile 02 plakası yan yana açıldığında aynı salon görünüyor ve inceleme-9'daki 02 notlarının üçü de geçerli.

### 5. (Video editörü) Ses "bip": inceleme-7'deki koşul tetiklendi
**Ölçüm (dinleme yerine spektrumla):**
- Tık, 3,2 kHz ve 4,8 kHz saf sinüslerden ve 120 Hz'lik bir gövdeden oluşuyor. Spektral düzlük ≈ 0, yani tamamen tonal. Kısa ve perdeli bir sinüs telefonda "bip" diye duyulur, mekanik "tık" diye değil.
- Kilit de saf sinüs (170 / 2300 / 3100 Hz). Parlama akoru saf harmonik ve 7 Hz tremolo, org gibi duyulur.
- Toplam enerjinin **%91'i 150 Hz'in altında**. Telefon simülasyonunda (200 Hz yüksek geçiren) en yüksek an **0,3 sn'deki tık (−15 dB)**. **Doruk (6,5 sn) −27 dB.** Yani telefonda doruk, kancadaki bip'ten 12 dB daha sessiz. Darbe enerjisinin %98'i 150 Hz altında.
**Yapılacak:** Tık, kilit ve darbe olayları lisansı belgeli bir SFX kütüphanesinden değiştirilsin (inceleme-7 kararı). Lisans belgesi teslim klasörüne girsin. Lisanslı kaynak bu ortamda erişilemezse sentetik yolla yeniden tasarlansın:
- tık: 2–4 ms'lik bant geçiren gürültü patlaması ve mekanik gövde. Tonal çınlama ≤ 15 ms.
- kilit: iki gürültü transienti (gövde + 30 ms sonra mandal). Metal ya da plastik doku, saf sinüs yok.
- darbe: 120–400 Hz harmonik katmanı (doyurma) eklensin, telefonda duyulsun.
- parlama: tremolo kalksın. Harmonikler detune edilsin, altına hafif gürültü "nefes" katmanı gelsin.
**Kabul:** Telefon simülasyonunda en yüksek an f196 doruğu olsun ve kanca tıkından ≥ 6 dB yüksek kalsın. Hiçbir olayda 20 ms'den uzun tonal çınlama olmasın. −14 LUFS ±1, ≤ −1,5 dBTP. Senkron korunsun (şu an ±2 ms).

### 6. (Video editörü + 3D) Animatik V2 yazılar ve son kartla gelsin
Bu animatikte T1, T2, beyan ve son kart yok. Okuma süresi, güvenli alan, eşleşen geçiş (f271–280) ve CTA bu yüzden **değerlendirilemedi**. Ayrıca f276–360 arası durağan geniş plan, son kart olmadan 3 sn ölü süre.
**Yapılacak:**
- V2, kurgu §4'teki PNG katmanlarla gelsin: T1 y 300–500; T2 **y 960–1170** (inceleme-7 düzeltmesi); beyan `Temsilî 3D görselleştirmedir.` y 1205–1235; son kart f271–360. Kılavuzlu ve kılavuzsuz iki sürüm olsun, 390 px telefon önizlemesi eklensin.
- T1 bandı f91–105 arasında %18–27 parlaklıkta, çünkü dalga yayının üst kenarı bandın içinden geçiyor. 3D bu aralıkta bandı ≤ %15'e indirsin. İnmezse T1 girişi f100'e kaysın, tam okunur süre f106–157 = 1,7 sn olsun.
- Eşleşen geçişte ekrandaki logo dikdörtgeni (f270'te ≈ 180/540 px genişlik) ile son kart logosu (520/1080 px) aynı merkezde ölçeklensin. Kontrol için f270, f275 ve f280 kareleri açılsın.
- Döngüde son kart (f360) → f1 makro geçişinin sert olup olmadığı ilk ve son kare yan yana açılarak kontrol edilsin.

## Son render (1080×1920): süre tahmini ve parça planı
**Ön koşul:** Animatik V2 bu kapıdan ONAY almadan son render başlamaz (plan-v5 riski: "animatik onayı olmadan son render yok"). V2 animatiğin render maliyeti ≈ 15–20 dk (2,56 sn/kare ölçüldü).

**Ölçülen tek veri:** f150, 1080×1920, 128 örnek, pus açık, hareket bulanıklığı açık: 1100 sn. CPU paylaşımlıydı, makinede 4 çekirdek var. 3D'nin "4 dk/kare ≈ 24 saat" önerisi bir tahmin, ölçülmüş değil.

**Kararım (ayarlar):** 64 örnek ve OIDN accurate. %100 çözünürlük. %75 + üst ölçekleme yok, çünkü 3,9 mm ızgara ve ince ekran içeriği üst ölçeklemede yumuşar ya da moiré verir. Tasarrufu pus ve hareket bulanıklığından alacağız. Hareket bulanıklığı yalnız hızlı bölümde (f60–200) açık olsun. Pus yalnız salon görünürken (f151–360) açık olsun.

| Parça | Kareler | Ayar | Tahmini sn/kare* | Süre |
|---|---|---|---|---|
| R1 makro | f1–60 | 64 örnek, pus yok, MB kapalı (kamera neredeyse durağan) | ~120 | ~2,0 sa |
| R2 koşu | f61–150 | 64 örnek, pus yok, MB açık 0,5 | ~200 | ~5,0 sa |
| R3 doruk | f151–270 | 64 örnek, pus 0,0030, MB f151–200 açık, sonra kapalı | ~300 | ~10,0 sa |
| R4 iniş | f271–345 | 64 örnek, pus açık, MB kapalı. Arka plan son kart altında −1,5 EV, ana görüntü kartın altında | ~250 | ~5,2 sa |
| R5 sabit | f346–360 | f346 tek kare render edilir, 15 kare kopyalanır. Gren post'ta her karede yenilenir (stil kuralı 6) | — | ~5 dk |
| **Toplam** | | | | **≈ 22 saat (±%30)**, makine yalnız bu işe ayrılırsa |

\* f150 ölçümünden ölçeklendi: 128 → 64 örnek ≈ ×0,5, paylaşımlı CPU payı ≈ ×0,6–0,7, pussuz makro ≈ ×0,5. Bu bir tahmin. Kesinleştirmek için **önce 5 test karesi** alınsın: f20, f90, f200, f230, f300, son ayarlarda, makine boşken (~1,5 saat). Ortalama 300 sn/kareyi aşarsa önce R3/R4'te örnek 48'e iner. Çözünürlük düşürülmez.

**Çalıştırma:**
- Parçalar ayrı süreçlerde ama **sırayla** çalışsın (4 çekirdek. Paralel süreç hızlandırmaz, yalnız belleği böler).
- `use_overwrite=False` ve `use_placeholder=True` zaten açık, yarıda kalan parça devam eder.
- Sıra R3 → R1 → R2 → R4 → R5. En riskli parça (doruk ve pus) önce görülsün. Her parça bitince 3 kare 2× kırpımla müdüre gelsin: R3 için f196, f205, f250; R2 için f106, f121, f136.
- Birleştirme `kare_birlestir.py ... --ses <yeni ses> --kapak 0.633` ile yapılsın, ardından yazı ve son kart bindirilsin.
- Doğrulama `teslim.md` 1–5'e göre yapılsın: bilgi, ebur128, 8 kare + kapak Read ile açılsın, döngü kontrolü, 390 px önizleme.

## Sonraki adım
3D: not 1–4 (önce 1–3, not 4, 02 ONAY'ına bağlı) → animatik V2 (270×480, ~20 dk). Video: not 5 (ses) ve not 6 (yazı katmanları, son kart) → V2 birleştirme. **Müdür kapısı (animatik V2)**: fark testi yeniden, aynı soruyla. Onaydan sonra 5 test karesi, ardından son render (~22 saat). Reels yayını beş gönderiden sonra gelir, kod PX-06 (inceleme-7). Seri dört kareye inerse kod yayın sırasına göre yeniden verilir (inceleme-9).
