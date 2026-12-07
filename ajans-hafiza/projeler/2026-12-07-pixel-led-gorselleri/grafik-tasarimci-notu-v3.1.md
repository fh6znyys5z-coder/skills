# Grafik tasarımcı notu — v3.1 (inceleme-4 revizyonu) · 2026-12-07

Okunanlar: `inceleme-4.md` (5 not), `metinler-v3.md` (sondaki koordinatör düzeltmesi dahil; 01/04 metinleri korundu), `pixel.md`, v3 kaynakları.
Medya müdahalelerinin koordinatları: `gorseller/v3.1/medya-isleme.md`.

## Teslim
- `gorseller/v3.1/pixel-v31-01..05.png` (1080×1350 RGB), `gorseller/v3.1/karsilastirma.png`, `gorseller/v3.1/medya-isleme.md`
- `gorseller/v3.1/kaynak/`: `ekran_icerik.py`, `medya_isle.py`, `uret.py`, `karsilastirma.py`, `pixel-v31-0N.html`, `ekran-*.html`,
  `foto/` (kırpımlar, tam boy işlenmiş kareler, `medya_olcum.json`), `whatsapp-simpleicons-cc0.svg`, `instagram-simpleicons-cc0.svg`
- Yeniden üretim: `python3 ekran_icerik.py && python3 medya_isle.py && python3 uret.py && python3 karsilastirma.py`

## Yeni sıra (not 5)
| # | Kod · kod adı | Üst etiket | Medya | Montaj |
|---|---|---|---|---|
| 01 | 38 PX 01 · EKRANDA REKLAM | REKLAM & İÇERİK | müşterinin kendi "Bu Ekranı Kiralayabilir…" ekranı | yok |
| 02 | 38 PX 02 · ETKİNLİK KİRALAMA | KİRALAMA | sahne LED duvarı | var: müşterinin kendi ekranı, düzeltilerek yerleştirildi |
| 03 | 38 PX 03 · İŞLETMELERE SATIŞ | SATIŞ | kafe | var: "Birlikte izleme deneyimi. / BÜYÜK EKRAN" |
| 04 | 38 PX 04 · SAHADAN İŞLER | SAHADAN | 2 totem | yok (dolgu) |
| 05 | 38 PX 05 · KEŞİF · KURULUM · DESTEK | SÜREÇ | showroom | var: "İçerikleriniz ön planda. / TANITIM • DUYURU" |
Slogan açılışta (01) ve kapanışta (05).

## Notlara karşılık
1. **Ekran içerikleri:** Dev LED kareli şablon tamamen kaldırıldı. Üç ekranın üçünde de farklı içerik var.
   - 02'de müşterinin kendi ekran içeriği kullanıldı: tanıtım videosundan perspektif düzeltmesiyle çıkarıldı.
   - 03 ve 05 için müşterinin videosunda başka, üçüncü taraf olmayan, parlak bir yatay ekran içeriği yok. Diğer ekran içerikleri üye panosu, maç yayını ve fabrika videosu.
     Bu yüzden müşterinin ekran dilinde (mavi zemin, parlayan çerçeve, hap) ve kendi cümleleriyle iki PiXeL içeriği hazırlandı.
   - Görünür hücre ızgarası yok. İçeriğe 1,0 px Gauss, fotoğraftan ölçülen gren, kenarda 3 px parlama ve çevreye renkli ışık sızması uygulandı.
   - Parlaklık farkı: 02'de %0, 05'te %0, 03'te **−%22**. Kafedeki maç yayını aşırı pozlanmıştı; ±%15'e çekmek içeriği beyaza boğuyordu (gama 2,5 sınırı).
2. **Işık:** 03'te masa, zemin ve sandalyedeki yeşil yayın yansıması nötrlendi; üstüne yeni içerikten mavi sızma eklendi.
   02'de ekran salona yumuşak mavi ışık düşürüyor (r=70, %10), kürsü logosu kendi zemin rengiyle dolduruldu.
3. **04:** Bulanık lekeler yerine ekranın kendi zemininden Coons/dikey degrade dolgusu kullanıldı (6 px kenar + gren).
   Totemler 390 px önizlemede temiz ekran gibi duruyor.
   - "ALTIN DÖRTLÜ" seride yok: kırmızı totem çıkarıldı, çünkü 72 px kod paneli için ızgara 2 toteme indi.
   - "BİRLİKTE YENİ BİR DÖNEM" (lansman sloganı) duruyor. İstenirse aynı yöntemle doldurulabilir.
4. **Numara:** Üst etiketlerde numara yok, seri numarasını yalnız kod taşıyor.
   - Kod glifi 7 nokta × 10,3 px adım: yaklaşık 70 px (v3'te 52 px). Yan sütun 452 px'e genişledi, kod paneli sütunun boş kalan yüksekliğini dolduruyor ve kod ortalı.
   - Liste hücreleri 72 px. 05'te adımlar 1–4.
   - "3" klasik 5×7 biçiminde (sol üst ve sol altta nokta). "0" eğik çizgisiz.
5. Carousel 03 ile açılıyor, dosya adları ve kodlar yeni sıraya göre güncellendi.
6. **İletişim:** WhatsApp ve Instagram glifleri (Simple Icons CC0, tek renk #CFD6E6) + `0532 696 72 99 · info@pixelxnetwork.com · @pixelxnetwork`.
   IG glifiyle satır 936 px'e sığmadığı için www çıkarıldı (müdür kuralı). sales@ yok.
   Beyan "Ekran içerikleri temsilîdir." yalnız 02, 03 ve 05'te, iletişim satırının altında (18 px, #9AA4BD).
   01 ve 04'te aynı satır görünmez tutuldu, böylece yerleşim beş görselde aynı.
7. `medya-isleme.md` yazıldı.

## Kontrol
- Öz-denetim `body[data-qa]`: **5/5 TEMIZ**. Başlık 2 satır. Görsel–CTA aralığı 48 px. Alt öğenin alt kenarı y=1290.
  Fotoğraf ölçeği 0,96 / 0,61 / 0,54 / 0,57 / 0,49 (hepsi ≤ 1,2).
- Renkler yalnız kılavuz HEX'leri ve bunların rgba ışıkları; `#0F1422` yok (#d00 gizli QA bandında, #000 maskede). Font Poppins, logo SVG.
- Her PNG ve karşılaştırma Read ile açılıp incelendi.

## Açık konular (müdür / müşteri)
- 03 ve 05'teki ekran içerikleri müşterinin ekran dilinde, ama bizim hazırladığımız temsilî içerikler. Müşteri isterse kendi ekran dosyalarını (yatay, tam çözünürlük) göndersin, onlarla değiştirilir.
- 03'teki parlaklık farkı −%22 (yukarıda).
- Fotoğraf kullanım izni (HZPC lansmanı, kafe, showroom) hâlâ bekleniyor. Set "önizleme".
- inceleme-4 §8/4: 01 gövdesindeki "tasarımı ve videoyu ekibimiz hazırlasın" ifadesinin ücret durumu metin tarafında açık.
