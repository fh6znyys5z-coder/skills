# Grafik tasarımcı notu — v3 (gerçek kimlik + gerçek medya) · 2026-12-07

Okunanlar: `markalar/pixel.md`, `plan-v3.md`, `metinler-v3.md` (Öneri C, §4 SON HALİ, birebir), `inceleme-3.md`,
`dersler.md`, `ajan-talimatlari/grafik-tasarimci.md`, v2 kaynakları. Medya eşlemesi koordinatör uzlaştırmasına göre yapıldı.

## Teslim
- `gorseller/v3/pixel-v3-01..05.png` (1080×1350, sRGB), `gorseller/v3/karsilastirma.png` (5'li seri önizlemesi)
- `gorseller/v3/kaynak/`: `ekran_icerik.py` (değiştirilen ekranlara konan PiXeL içeriği), `medya_isle.py` (kare çıkarma,
  ekran değiştirme, bulanıklaştırma, kırpma), `uret.py` (HTML + PNG + öz-denetim), `karsilastirma.py`, `pixel-v3-0N.html`,
  `ekran-*.html`, `foto/` (işlenmiş kırpımlar + tam boy işlenmiş kareler), `whatsapp-simpleicons-cc0.svg`
- Yeniden üretim: `python3 ekran_icerik.py && python3 medya_isle.py && python3 uret.py && python3 karsilastirma.py`

## Eşleme ve yerleşim
| # | Kod / etiket | Medya | Yerleşim |
|---|---|---|---|
| 01 | 38 PX 01 · ETKİNLİK KİRALAMA | sahne-led-duvar.jpg | Seriyi açan tam genişlik fotoğraf (936×477), kod paneli fotoğrafın sol üst köşesinde; chip'ler alt metnin altında; slogan |
| 02 | 38 PX 02 · İŞLETMELERE SATIŞ | img-1435.mov 8,75 sn (1080×1920 tam çözünürlük) | Fotoğraf 580×556 + künye sütunu (kod paneli + chip liste kartı) |
| 03 | 38 PX 03 · EKRANDA REKLAM | pixel-tanitim.mov 25,0 sn (müşterinin kendi ekranı) | Fotoğraf 580×556 (büyütme 1,11×) + künye sütunu |
| 04 | 38 PX 04 · SAHADAN İŞLER | totem-hosgeldiniz, totem-kapi-kamera, totem-kirmizi-fuaye | 3'lü totem ızgarası + künye sütunu |
| 05 | 38 PX 05 · KEŞİF · KURULUM · DESTEK | video-1.mp4 4,5 sn | Küçük showroom fotoğrafı (400×556) + kod paneli ve 4 adım (Randevu → Ücretsiz keşif → Kurulum → Teknik destek); başlık "Kayseri'den 81 ile."; slogan |

## Kod görseli (38 PX 0N)
- Kendi çizdiğim 5×7 LED ızgarası (`uret.py` › `GLIF`); harf arası 1, kelime arası 3 sütun, çevrede 1 sönük nokta kenar.
  Nokta dili kılavuzdan (nokta/adım 0,84, köşe %12). Sönük noktalar `#131A2B`, rakamlar ve P beyaz, **X `#1F7BFF`**.
  X logodaki X'ten farklı çizildi (2. ve 6. satırda içe kırılan kollar), 0 eğik çizgili LED sıfırı. Logo kopyalanmadı.
- Glif yüksekliği 52 px (ders 7: ≥ 50 px), panel `#0F121B` + 1 px `#232A3B`, altında kod etiketi Poppins Bold 16 px `#9AA4BD`.
- Resmî plaka grafiği (beyaz zemin, TR şeridi, çerçeve) yok. Kalp ve "7/24" yok. Üst etiket (`0N / BÖLÜM`) ayrı satırda, kodla aynı hizada değil.
  Header'daki "0N / 05" sayfa numarası kaldırıldı; aynı görselde üç numara (etiket, kod, sayfa) kalabalık yapıyordu.

## Medya işleme (koordinatlar kaynak piksel)
- **01 sahne:** Ekran dörtgeni TL(1065,584) TR(1648,548) BR(1647,850) BL(1065,823). Üst kenar ve sol/sağ yüksekliklerden hesaplanan
  kaçış noktası tutarlı. HZPC / Gözde Zirai içeriği, PiXeL ekran içeriğiyle (`ekran-sahne.png`, 2:1: `#06070C` zemin, LED ızgarası, logo SVG, gradyan şerit)
  perspektife oturtularak değiştirildi. Ekranın önündeki sandalye ve şişeler "mavilik" maskesiyle korundu (y > 790). Kürsü logosu ve tarih
  (1005–1057, 747–828) 22 px Gauss ile bulanık. Kırpım x 760–2016: x≈650'deki kişi silüeti kadraj dışında.
- **02 kafe:** Kare 8,75 sn'den alındı (kişi yok, en keskin kareler arasında). Ekran TL(99,868) TR(833,835) BR(836,1351) BL(107,1273).
  Maç yayını (S Sport, skor, #ElClasico, saha reklamları) tamamen PiXeL içeriğiyle (`ekran-kafe.png`, 16:9) değiştirildi, bulanıklaştırma değil.
  Sağ alttaki masa kenarı ön plan maskesiyle korundu. Kişi yok. Sıcak ton korundu, renk filtresi uygulanmadı.
- **03 tanıtım:** 25,0 sn karesi (24,5–28,5 sn aralığında ölçülen en keskin kareler arasında). Müşterinin slayt çerçevesi dışarıda, yalnız iç çekim alanı
  x 100–620, y 352–904. Ekran içeriği müşterinin kendi içeriği, değiştirilmedi. Kart 580 px, büyütme 1,11× (≤ 1,2).
- **04 totemler:** Totem ortalı dikey kırpımlar. hosgeldiniz: HZPC logosu ve etkinlik adı/tarih/yer bulanık, "Etkinliğimize HOŞ GELDİNİZ" genel ifade olduğu için duruyor.
  kapi-kamera: logo, "Tohumculuk A.Ş.", etkinlik adı, tarih/gün/otel/şehir ve duvardaki küçük ekran bulanık. "Birlikte yeni bir dönem" duruyor.
  Kameraman ve kişiler kadraj dışında. kirmizi-fuaye: ürün kartı ve çeşit adı bulanık, sağ kenardaki kişi şeridi bulanık ve kadraj dışında. "Altın Dörtlü" duruyor.
  Tüm bulanıklaştırmalar 22 px Gauss. Hiçbir karede tanınabilir yüz yok.
- **05 showroom:** 4,5 sn karesi. Ekran TL(145,579) TR(974,590) BR(960,1062) BL(163,1106). Kamera aşağı baktığı için dikeyler aşağıda daralıyor.
  Fabrika videosu (üçüncü taraf ürün) PiXeL içeriğiyle değiştirildi. İlk denemede 24 px bulanıklaştırma inandırıcı olmadığı için bırakıldı.
  Masa, eşyalar ve sandalyeler elle çizilen masa çokgeni ve kenar bandında renk kuralıyla (ahşap/koyu = ön plan) korundu.
  Laptop ekranı (çokgen), su şişesi etiketi ve karton bardak yazısı 20 px Gauss ile bulanık.
- Bütün fotoğraflarda ekranlar yerinde ve kendi boyutunda bırakıldı. İçerik ölçülen dörtgene oturtuldu, ekran büyütülmedi.

## Kimlik ve teknik kontrol
- Renkler: yalnız `pixel.md` HEX'leri (HTML taraması: #06070C, #0F121B, #131A2B, #151A27, #232A3B, #1F7BFF/#1D75F2, #3D8EFF, #22D3EE/#20C8E2,
  #8B5CF6/#8457EA, #EC4899 [yalnız 05'te 4. adım], #FFFFFF, #CFD6E6, #9AA4BD ve bunların rgba ışıkları). `#0F1422` hiç yok.
  (#d00 yalnız gizli QA hata bandında, #000 yalnız maske.)
- Font yalnız Poppins (yerel woff2). Logo yalnız `logo-pixel-acik.svg`.
- İletişim (5/5 aynı): WhatsApp glifi (Simple Icons CC0 resmî şekil, yeniden çizilmedi, tek renk #CFD6E6, 22 px) + `0532 696 72 99`,
  `info@pixelxnetwork.com`, `www.pixelxnetwork.com`, `@pixelxnetwork`; 22 px. sales@ yok. Koordinatör satırına uyularak Instagram ikonu eklenmedi
  (pixel.md resmî IG ikonunu da öneriyor; eklenirse satır 936 px'e sığmaz, web adresi düşer).
- Öz-denetim (`body[data-qa]`, Chrome dump-dom ile okundu): **5/5 TEMIZ**. Başlık 2 satır. Görsel–CTA aralığı 48 px (5/5).
  İletişim satırının altı y = 1290. Fotoğraf ölçeği: 0,74 / 0,57 / 1,11 / 0,60 / 0,43 (hepsi ≤ 1,2). Güvenli alan 60 px, yanlar 72 px.
- Başlık kutusu: Poppins Bold 92 px, satır başına yaklaşık 16 karakter, en fazla 2 satır. Alt metin 28 px, en fazla 2 satır (936 px'te yaklaşık 64 karakter/satır).
- Her PNG ve karşılaştırma görseli Read ile açılıp incelendi. Değiştirilen ekranlar perspektife uyuyor, ön plan nesneleri ekranın önünde kalıyor.
  Bulanık bölgeler okunmuyor.

## Açık noktalar / müdüre
1. **Fotoğraf kullanım izni bekleniyor (önizleme).** 01 ve 04 HZPC lansmanından; 02 kafe ve 05 showroom üçüncü taraf mekânlar.
   Ekran içerikleri değiştirildi, kişiler çıkarıldı. Yine de mekân ve etkinlik tanınabilir. Yayın öncesinde müşteriden kullanım izni teyidi gerekiyor.
   Not görsellere konmadı, buraya yazıldı.
2. **04 metin–medya uyumsuzluğu:** metinler-v3'teki 04 gövdesi ve chip'leri ("Sahne LED duvarı · Kafe ve salon · Showroom ve ofis")
   sahne/kafe/showroom'u anlatıyor. Koordinatör eşlemesinde 04'ün medyası ise totemler. Metin birebir kullanıldı.
   Metin yazarından totemlere uygun chip ve gövde istenmesini öneririm (ör. "Portatif totem · Fuaye · Karşılama"; teyitli kapsamda).
3. 01 metninde "Portatif totem" chip'i var, fotoğraf sahne. Seri açılışı için kabul edilebilir, ama 01 ile 04'ün medyası takas edilirse metin daha iyi oturur.
4. 01'de kod paneli fotoğrafın üstünde, 02–05'te künye sütununda. Açılış görseli için bilinçli bir fark.
5. Değiştirilen ekran içeriği gerçek kurulumu temsil ediyor, ama ekranda gösterilen içerik bizim tasarımımız. Müşteriye bu "temsili içerik" olarak söylenmeli.
