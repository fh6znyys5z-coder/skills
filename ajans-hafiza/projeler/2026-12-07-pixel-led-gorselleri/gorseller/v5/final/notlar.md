# v5 FINAL: son kompozisyon · grafik-tasarimci · 2026-12-08

**Fark testi:** Ana görsel ajansın kendi Cycles plakası (`son/pixel-v5-0N-plaka.png`, yazısız). Karede gradyan bandı, kutu, kart ya da yazı gölgesi yok. Okunurluğu yazının sahnedeki yeri sağlıyor. Bunu bir şablon aracı üretemez.

## Teslim
| Dosya | İçerik |
|---|---|
| `pixel-v5-01..05.png` | 1080×1350, plaka ve tipografi (varyant A) |
| `karsilastirma.png` | beş kare yan yana, 540 px genişlikte |
| `telefon-390.png` | akıştaki gerçek boy (390×488), 1:1 piksel, beş kare |
| `qa.json` | 5/5 TEMİZ ve seri denetimi TEMİZ (taşma, kenar, çakışma, satır, font, arka plana göre kontrast, seri hizası) |
| `kaynak/` | `uret.py` (tipografi/kaynak'tan türetildi, çıktıları final'e yazıyor ve seri denetimi ekliyor), `seri.json`, `html/`, `bindirme/` (alfa katman), `negatif-alan/` |

Yeniden üretmek için: `python3 kaynak/uret.py` (varsayılan arka plan `../son`).

## Uygulanan müdür kararları
- Başlık 100 px Poppins Bold, 1. satır `#FFFFFF`, 2. satır `#3D8EFF`. Metinler karar.md §2–3 ile harf harf aynı.
- CTA cümle ve ok, varyant A (üst rayda kıl çizgi, etiket önünde 40×2 px çizgi).
- Beyan `Temsilî 3D görselleştirmedir.` 18 px `#9AA4BD`, beş karede de var.
- 05 koyu tema. Açık tema kodu duruyor ama kullanılmıyor.
- 02'nin üst rayında mavi yok: resmî `logo-pixel-tek-renk-beyaz.svg` kullanıldı. Logo X'inin mavisi salonun mavi ışığında eriyordu (ölçüm 4.04:1, diğer karelerde 3.55–5.11). Logo yeniden renklendirilmedi.

## Art direction ince ayarları (Read ile beş kare tek tek ve karşılaştırma görseli açılarak)
1. **Kod satırı CTA'nın altına alındı (beş karede).** Önceki yerinde, alt rayın sağında, 05'te maket tabanının üstüne düşüyordu (kontrast 1.0:1). Artık bütün sabit bilgiler sol eksende (x=72), sağ alt sahneye bırakıldı.
2. **Alt kıl çizgi kaldırıldı (beş karede).** 05'te maket kenarına teğet düşüyordu. İletişim satırı onun yerine 40 px boşlukla ayrılıyor. Başlık bloğundan CTA'ya kadar olan boşluk da büyüdü.
3. **01 ve 02'de blok 16 px aşağı indirildi** (`baslik_y` 800). 01'de etiket alt sıradaki karoların gölgesine değiyordu. Şimdi başlık duvarın üstünde, zemin çizgisinin hemen üstünde ("duvardır." duvarın üstünde yazıyor). CTA zemin yansımasının üstüne düşüyor. 02'de mavi satır, masa kenarı ışıklarının arasındaki koyu bantta (y 952–1052) duruyor: 5.9:1.
4. **03 ve 05:** başlık sol üstteki karanlık boşlukta. Işık (03'te modülün camgöbeği, 05'te softbox) sağdan ve üstten geliyor, yazı ışığın geldiği değil gittiği karanlık kütlede. 05'te 2. satır ile çatı köşesi arasında hava var.
5. **04:** başlık ceviz panellerin gölgesinde. "İlk selamı" satırı totem ekranındaki "HOŞ" ile, "ekran verir." satırı "GELDİNİZ" ile yaklaşık aynı yükseklikte. Ekranın içindeki selam ile başlık birbirine cevap veriyor.
6. **Seri ritmi:** başlık yuvası 01–02'de altta, 03'te üstte, 04'te ortada, 05'te üstte. Üst ray, CTA, kod, iletişim ve beyan beş karede piksel piksel aynı y'de (qa.json → seri).

## Kontrast (en düşükler, qa.json)
- 01 mavi satır 4.78:1 (büyük yazı eşiği 3:1)
- 04 iletişim 9.9:1
- 02 CTA 6.91:1
- Bütün küçük yazılar ≥ 6.7:1

## Açık kalanlar (plaka kaynaklı, tipografi bunları çözmez)
- 02'de platform eteği ve truss zayıf okunuyor. Ön masalarda hâlâ blok hissi var (3D notlarında da yazılı).
- 05'te maket genişliği ~%76 (hedef ≥ %78).
- 01'deki kapı başlık satırlarının hizasında ama ayrı duruyor. Çakışma yok.
