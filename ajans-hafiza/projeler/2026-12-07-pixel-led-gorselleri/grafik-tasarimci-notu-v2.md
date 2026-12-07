# Grafik tasarımcı notu — v2 (kurumsal kimlik revizyonu) · 2026-12-07

Bu turda kimlik uydurulmadı. Kullanılan her değer `ajans-hafiza/markalar/pixel.md` dosyasından ve müşterinin
belgesinden (`markalar/pixel/kaynak/sayfa-1…5.png`) alındı. v1 dosyalarına dokunulmadı.

## Dosyalar
- `gorseller/v2/pixel-v2-01.png` … `pixel-v2-05.png` (1080×1350, organik gönderi)
- `gorseller/v2/karsilastirma.png`: solda müşterinin sayfa-1'i, sağda v2-01
- `gorseller/v2/kaynak/uret.py`: tek üretici (HTML'leri yazar), `pixel-v2-0N.html`, `karsilastirma.py`
- Render: `html_to_png.py kaynak/pixel-v2-0N.html pixel-v2-0N.png --genislik 1080 --yukseklik 1350`

## Kimlik — kullanılanlar
- **Logo:** `markalar/pixel/logo-pixel-acik.svg`, `<img>` ile, 40 px yükseklik, sol üstte. Yeniden çizilmedi, renkleri değiştirilmedi.
  Yanında `DIGITAL DISPLAY NETWORK` (Poppins 500, 16 px, 0.22em, #9AA4BD), altında 1 px #232A3B ayraç. Bu düzen belgenin 2-5. sayfalarıyla aynı.
- **Font:** yalnızca Poppins 400/500/600/700. Yerel woff2 dosyalarından `@font-face` + `unicode-range` ile yükleniyor (latin + latin-ext).
  Türkçe karakterler (ğ ş İ ı ç ö ü) render'da doğru çıkıyor. Yüklendiği otomatik kontrolle doğrulandı.
- **Renkler:** zemin #06070C · kart #0F121B · chip #151A27 · kenar #232A3B · sönük LED #131A2B (+ biraz daha koyu #0F1422) ·
  yanık LED #1D75F2 / #20C8E2 / #8457EA · CTA ve 7/24'teki "/" #1F7BFF · başlık vurgusu #3D8EFF · etiket ve sayfa no #22D3EE ·
  gövde #CFD6E6 · soluk #9AA4BD · pembe #EC4899 yalnızca 05'teki 4. kartın üst çizgisinde · alt şerit #1F7BFF → #22D3EE → #8B5CF6.
- **Görsel dil:** sağ üstte mavi, sol altta mor radyal ışık, sağ üstte soluk mavi nokta deseni, LED kare ızgarası
  (köşe yarıçapı %12; 7/24 ekranında nokta/adım oranı 0,85, logoyla aynı), kartlar (#0F121B, 1 px kenar, 18 px köşe,
  renkli üst çizgi sırası mavi → camgöbeği → mor → pembe), camgöbeği onay işaretli hap chip'ler,
  `0N / ETİKET` biçimli üst etiket, sayfa no `0N / 05` (camgöbeği), altta iletişim satırı ve gradyan şerit.

## Görseller
| # | Etiket | Başlık (vurgu #3D8EFF) | Görsel | CTA |
|---|---|---|---|---|
| 01 | 01 / LED EKRAN KİRALAMA & SATIŞ | Sahneniz **parlasın.** | belge kapağındaki serbest LED kare duvarı (9×5) | Teklif için DM'den yazın + slogan |
| 02 | 02 / DÜĞÜN · NİŞAN · KINA | En özel gününüz / **dev ekranda.** | salon ekranı: LED kareleriyle kalp | Tarihinizi şimdi ayırtın |
| 03 | 03 / İŞLETMELER İÇİN SATIŞ | Vitrininiz **7/24** / reklam yapsın. | vitrin ekranı: LED kareleriyle "7/24" (logodaki gibi beyaz + mavi) | Ücretsiz keşif isteyin |
| 04 | 04 / KONSER · FUAR · KURUMSAL | Büyük sahne, / **dev ekran.** | sahne arkası ekranı + iki yan ekran | Etkinliğinizi anlatın |
| 05 | 05 / NASIL ÇALIŞIYORUZ? | Siz anlatın, / **biz kuralım.** | 4 adım kartı (belgedeki paket kartı stili) | DM / WhatsApp'tan teklif alın + slogan |

- Metinler `metinler.md`'nin son hâliyle birebir aynı. Tek fark 04'te: alt metnin ilk cümlesi ("Sahne arkası, yan ekranlar
  ve modüler kurulum.") üç chip'e dönüştürüldü (Sahne arkası · Yan ekranlar · Modüler kurulum). Yeni hizmet iddiası eklenmedi.
- Slogan "Görünürlük Gelecektir." 01 ve 05'te sağ altta, belge kapağındaki gibi `PiXeL` üst satırıyla birlikte kullanıldı.
- İletişim satırının dördü de her görselde var: 0532 696 72 99 · info@pixelxnetwork.com · www.pixelxnetwork.com · @pixelxnetwork (20 px, #CFD6E6).
- Fotoğraflar sonra gelecek. Her ekran `.ekran > .ekran-ic` yapısında kuruldu. Gerçek fotoğraf geldiğinde `.ekran-ic`'in
  içindeki LED ızgarası bir `<img>` ile ya da `background-image` ile değiştirilir; çerçeve aynı kalır. Önerilen oranlar şöyle:
  02 için yaklaşık 17:9 (geniş), 03 için yaklaşık 25:9 (bant), 04'teki orta ekran için yaklaşık 2:1.

## Yerleşim kuralları ve kalite kontrolü
- Akış flex sütun düzeninde: üst bilgi → ayraç → etiket → başlık → alt metin/chip → görsel (`flex:1`) → CTA → iletişim.
  Mutlak konum yalnızca ışıklarda, nokta deseninde ve şeritte kullanıldı.
- Başlık 98 px Poppins Bold, satır yüksekliği 1,05. **Satır başına yaklaşık 15-16 karakter sığıyor, en fazla 2 satır.**
  Satır kırılımları `<br>` ile sabitlendi; böylece vurgu kelimesi ikiye bölünmüyor.
- Kenar boşluğu yanlarda 72 px, üstte 62 px. İletişim satırının altı y ≈ 1288'de, yani ≥ 60 px kuralı sağlanıyor.
- Her HTML'de yerleşik otomatik kontrol var. Taşmaya (`scrollWidth/Height`), 60 px güvenli alana, metin kutularının çakışmasına,
  başlığın 2 satırı geçmemesine, görselin kendi alanına sığmasına ve Poppins'in yüklenmesine bakıyor. Sonuç `body[data-qa]`
  özniteliğine yazılıyor. Hata olursa görselin üstünde kırmızı bir bant çıkıyor. Son durum: **5/5 TEMIZ**.
  Not: H1'de 0,06 em tolerans var. Bunun sebebi Poppins'in glif metriğinin satır kutusunu birkaç px aşması; görselde kesilme yok.
- LED dokusunun üstünde küçük yazı yok. Ekran içindeki tek "yazı" olan 7/24 karakterleri yaklaşık 245 px yüksekliğinde, beyaz ve mavi.
- Her PNG ve karşılaştırma görseli açılıp incelendi. Belgeyle yan yana koyunca logo + DDN düzeni, etiket biçimi,
  başlık vurgusu, LED duvarı, köşe ışıkları ve alt şerit aynı.

## Kılavuzla eşleşme kontrol listesi
- [x] Logo SVG dosyasından alındı. Fontla yazılmadı, yeniden çizilmedi.
- [x] Yalnızca Poppins kullanıldı (tek aile).
- [x] Renklerin hepsi pixel.md tablosundan. Magenta/amber, Big Shoulders ve Tektur yok.
- [x] Pembe yalnızca 4. vurgu olarak kullanıldı (05'te 4. kartın üst çizgisi).
- [x] Üst etiket camgöbeği, büyük harf, geniş harf aralıklı ve `0N / AD` biçiminde.
- [x] Başlıkta vurgu kelimesi #3D8EFF.
- [x] Koyu zemin, köşe ışıkları, nokta deseni, LED kare ızgarası, kart ve chip stili belgedekiyle aynı.
- [x] Üstte logo + DIGITAL DISPLAY NETWORK + ayraç; altta iletişim satırı ve gradyan şerit var.
- [x] Fiyat, şehir ve hizmet detayı uydurulmadı.
- [ ] Müşteri onayı (bekleniyor)

## Açık sorular (müşteriye)
1. **LED hizmet detayları belgede yok.** Kiralama ve satış kapsamı, iç/dış mekân ekran tipleri, "ücretsiz keşif"in gerçekten
   verilip verilmediği, kurulum/teknik destek kapsamı ve hizmet verilen şehirler. Bunlar metinler.md'den geliyor;
   müşteri tarafından doğrulanmadı.
2. İletişimde `info@` mı yoksa satış için `sales@` mi kullanılsın? Belgenin alt bilgisinde sales@ var. pixel.md, info@ adresini müşteri mesajına dayandırıyor.
3. Telefon numarası WhatsApp olarak da yazılsın mı ("WhatsApp: 0532 …")? Şu an etiketsiz yazılı.
4. Gerçek kurulum fotoğrafları ve videoları ne zaman gelecek? Ekran alanları fotoğraf konacak biçimde hazırlandı.
5. 02'deki kalp ve 03'teki "7/24" LED anlatımları markaya uygun mu, yoksa ekranlarda gerçek içerik mi gösterilsin?
