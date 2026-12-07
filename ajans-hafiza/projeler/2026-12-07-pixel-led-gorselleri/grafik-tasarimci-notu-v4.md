# Grafik tasarımcı notu, v4 · 2026-12-07

Tek brief: `karar.md` (metinler kilitli, düzen §5, kafe §6, kabul K1–K11). Okunanlar: `tartisma/grafik-tasarimci.md`, `markalar/pixel.md`, `dersler.md`, `ajan-talimatlari/grafik-tasarimci.md`, `grafik-tasarimci-notu-v3.1.md`, `v3.1/medya-isleme.md`.

## Teslim
- `gorseller/v4/pixel-v4-01..05.png` (1080×1350), `gorseller/v4/karsilastirma.png`
- `gorseller/v4/kaynak/`: `medya_isle_v4.py` (kafe ton eğrisi, totem logo dolgusu, 1080×710 kırpımlar), `medya_isle.py` (v3.1 yardımcıları),
  `uret_v4.py` (HTML + PNG + öz-denetim), `karsilastirma_v4.py`, `pixel-v4-0N.html`, `qa_sonuc.json`, `telefon-390.png`,
  `foto/` (`v4-0N.jpg` kırpımlar, `kafe-islenmis-tam.jpg`, `totem-hosgeldiniz-logosuz.jpg`, `medya_olcum.json`), WA/IG glifleri (Simple Icons CC0)
- Yeniden üretim: `cd gorseller/v4/kaynak && python3 medya_isle_v4.py && python3 uret_v4.py && python3 karsilastirma_v4.py`

## Tasarım kararları
- **Izgara (karar §5.1, birebir):** üst bant 0–132, fotoğraf 132–842 kenardan kenara, gradyan y=600 %0, y=720 %85, y=842 %100. Metin tek bir akış sütununda (flex), sabit bölge yükseklikleriyle duruyor: etiket 646, başlık 700, gövde 924, chip 1024, CTA 1094–1158, kod satırı 1170, ayraç 1214, iletişim 1228, beyan 1266–1288.
- **05 ritmi:** süreç kartı 1020–1084, CTA 1100–1164. CTA ile kod satırı arasındaki 12 px aralık korunsun diye kod satırı 1176–1202'ye kaydı. Ayraç ve altındaki her şey beş karede aynı y'de.
- **Başlık:** Poppins Bold 92 px, satır aralığı 1.05, harf aralığı −0.01em. 1. satır `#FFFFFF`, 2. satır `#3D8EFF`. 1. satırın kutusu beş karede de 683–812 (ölçüldü).
- **Kod plakası:** 5×7 nokta-matris, glif 40 px (adım 5,71, nokta/adım 0,84, köşe %12). `P` ve tire `#CFD6E6`, `X` `#1F7BFF`, rakamlar `#FFFFFF`. Sıfır oval, rakamlar tabular. Zemin `#0F121B` %80, kenar `#232A3B`, köşe 10. Plaka 204×70, sağ kenar x=1008, üst kenar y=164. Sönük nokta kullanılmadı (LED deseni yasak).
- **Üst etiket okunurluğu:** etiket y=646'da fotoğrafın üstünde duruyor (gradyan orada yaklaşık %33). Bu yüzden yalnız zemin renginden (`#06070C`) yumuşak bir metin gölgesi eklendi. Yeni renk yok.
- **01, yan şeritler:** kaynak, müşterinin 9:16 slaytı. Net görüntü 520 px, yanlarda videonun kendi bulanık dolgusu var. 1,5× sınırı içinde 1080 genişliği ancak bu dolguyla doluyor. Dolgu iki yanda zemin rengine eritildi (0–165 px %95, 330 px'te %0), soldaki net/bulanık dikişi ±46 px yerel yumuşatmayla kapatıldı. Ekran içeriğine dokunulmadı.
- Renkler yalnız `pixel.md` HEX'leri ve bunların rgba ışıkları (`#d00` yalnız gizli QA bandında). Font yalnız Poppins 400/500/700 (yerel woff2). Logo `logo-pixel-acik.svg`, 40 px.

## Fotoğraf kırpımları (kaynak penceresi → 1080×710)
| # | Kaynak | Pencere (x0,y0,x1,y1) | Ölçek | Not |
|---|---|---|---|---|
| 01 | `tanitim-kare-25.0s.png` | 0,360,720,833 | **1,50** | Ekran üst kenarı dahil, açılı duruş korundu. Ekran net alanın yaklaşık %80'ini, tüm karenin yaklaşık %55'ini kaplıyor; 1,5× sınırında %60'ın üstüne çıkmak mümkün değil. Hafif keskinleştirme (yarıçap 1 px, %60) ve gren σ 2,2 |
| 02 | `sahne-islenmis-tam.jpg` (v3.1, %0) | 390,100,1990,1152 | 0,675 | Avize ve tavan şeridi kadrajda, ekran merkezin sağında (yaklaşık %60), önde 3 ya da daha fazla sandalye sırası var. Karartma yok |
| 03 | `kafe-islenmis-tam.jpg` (v4 ton eğrisi) | 0,740,1080,1450 | 1,00 | Taş duvar ve ekran net. Ahşap zemin ve masanın arka kenarı alt kısımda, gradyan altında (bkz. açık konular) |
| 04 | `totem-hosgeldiniz-logosuz.jpg` | 0,380,964,1014 | 1,12 | Totem ekseni x≈605. "HOŞ GELDİNİZ" okunuyor. İnsanlar kadraj dışında |
| 05 | `showroom-islenmis-tam.jpg` (v3.1, %0) | 0,500,1080,1210 | 1,00 | Ekran, masa ve laptop ilişkisi korundu |

## Kafe ekranı (03): §6 tek deneme
- Yöntem: gama bırakıldı. İçerik k kazancıyla çarpılıp omuzlu eğriden (omuz 0,8, üstel doyma) geçirildi, üstüne kendi ışığından bloom eklendi (yarıçap 15 px, %10, screen). k değeri ortalamayı hedefe oturtacak şekilde ikiye bölmeyle bulundu. Bu tek bir parametre seti ve tek bir deneme.
- **Sonuç: orijinal 198,0 → yeni 178,2, fark −%10,0 (hedef −%10, kabul ±%15). KARŞILANDI.** Kazanç 3,07, beyaza kırpılan ekran pikseli %7,2. Kenar parlaması 3 px, masaya ve zemine düşen mavi sızma (r=70, %16) korundu. Ölçüm `v4/kaynak/foto/medya_olcum.json` → `03-kafe`.
- 2× büyütmede "Birlikte izleme deneyimi." ve "BÜYÜK EKRAN" okunuyor. Omuz eğrisi kanal bazında çalıştığı için mavi zemin camgöbeğine kaydı; aşırı pozlanmış gerçek LED çekimine benziyor. Yedek medya eşlemesine geçilmedi.

## Kabul ölçütleri, öz-kontrol
| # | Ölçüt | Durum | Kanıt |
|---|---|---|---|
| K1 | Metinler harf harf aynı | ✓ | Betikle karar.md §2–§3 tablolarıyla karşılaştırıldı: 41/41 dize eşleşti (başlık 2 satır, etiket, gövde, CTA, kod satırı, chip ya da adım). "mekân" şapkalı, İ/ı/ş/ğ/ç/ü render'da doğru |
| K2 | 92 px, aynı taban, 2 satır, 2. satır `#3D8EFF` | ✓ | QA: punto 92px, 2 satır, satır 1 kutusu 5/5'te 683–812, renk rgb(61,142,255) |
| K3 | Taşma yok, yanlar 72, alt ≤ 1290 | ✓ | `body[data-qa]` 5/5 TEMİZ. Son öğenin alt kenarı 1258 (01, 04; beyan gizli) ve 1288 (02, 03, 05) |
| K4 | 1080×710 kenardan kenara; ölçek 01 ≤ 1,5, diğerleri ≤ 1,2; bloklanma yok | ✓ | Ölçek 1,50 / 0,675 / 1,00 / 1,12 / 1,00. 2× bakıldı, bloklanma yok; 01 video kaynaklı olarak yumuşak |
| K5 | 390 px'te etiket, başlık ve kod okunuyor | ✓ | `kaynak/telefon-390.png` açılıp bakıldı. `PX-03` ve `PX-05` ayrışıyor (S/5 karışmıyor), 0 oval |
| K6 | Kart 0/0/0/0/1, chip ≤ 2, nokta deseni yok, pembe yok | ✓ | Yalnız 05'te süreç kartı var. `#EC4899` hiç kullanılmadı |
| K7 | Kafe ölçütü ya da yedek plan | ✓ | −%10,0, tek denemede tuttu, json'a yazıldı |
| K8 | Yalnız kılavuz HEX'leri, Poppins, SVG logo, iletişim v3.1 ile aynı | ✓ | HTML'deki renk dökümü kılavuz dışı renk göstermedi. İletişim: WA glifi + 0532 696 72 99 · info@pixelxnetwork.com · IG glifi + @pixelxnetwork, 26 px. www ve sales@ yok |
| K9 | Beyan 02/03/05'te; 01 ve 04 içerik değişmemiş | ✓ (not var) | 01'de ekrana dokunulmadı. 04'te yalnız HZPC logosu dolduruldu. Etkinlik adı ve tarih satırları karar gereği yerinde bırakıldı (bkz. açık konular) |
| K10 | Web tam metin araması (metin yazarı) | bekliyor | Tasarımcının işi değil, `metinler-v4.md` metin yazarında |
| K11 | Her PNG ve karşılaştırma Read ile açıldı | ✓ | 01–05, karsilastirma.png, telefon-390.png, kafe 2× ve 01 2× kırpımları açılıp incelendi |

## Açık konular (müdür)
1. **04:** totemdeki "Ortaklık ve Yeni Şirket Lansmanı / 2 Aralık 2026 Nevşehir" satırları duruyor. Kanvasta y≈672–800 arasında, gradyanın %50–95 karartmasının altında kalıyor. Yakından bakan biri ilk satırı okuyabilir. Müdür isterse v3.1'deki dolgu (438,838,652,962) tek satırlık değişiklikle eklenir. Bunun K9'u ihlal edip etmediğine müdür karar vermeli.
2. **03:** 1,0× ölçek ve 710 px yükseklikte taş duvar, ekran ve ahşap masa aynı anda net bölgeye sığmıyor. Taş ve ekran net; ahşap zemin ve masanın arka kenarı gradyanın altında, az görünür.
3. **01:** 1080p ya da daha yüksek çözünürlüklü orijinal çekim gelirse yan dolgu ve yumuşaklık sorunu tamamen kalkar.
4. Yayın izni şartları karar §8'de olduğu gibi duruyor (fotoğraf izinleri, kafe ekranının gerçek içeriği).
