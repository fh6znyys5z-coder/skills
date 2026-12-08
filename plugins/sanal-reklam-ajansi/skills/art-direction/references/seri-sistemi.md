# Seri sistemi kurma

Seri, "beş güzel kare" değil, **bir kuralın beş uygulamasıdır.** İzleyici üçüncü karede sistemi tanır,
dördüncüde bekler, beşincide ödüllendirilir.

## 1. Değişmez / değişken tablosu (tasarımdan önce yazılır)
| Katman | Değişmez (her karede aynı) | Değişken (kare başına) |
|---|---|---|
| Izgara | kenar boşlukları, sol eksen, ray yükseklikleri | — |
| Kimlik | logo boyu ve yeri, marka satırı | açık/koyu logo dosyası (tema) |
| Başlık | punto, ağırlık, satır aralığı, satır sayısı, vurgu satırının rengi | yuva (üst/orta/alt), metin |
| Bilgi | alt ray düzeni, CTA biçimi, kod satırı, iletişim, beyan | CTA metni, kod numarası |
| Görüntü | ışık ailesi, renk sıcaklığı, lens ailesi, malzeme dili | sahne, kahraman, kamera açısı |
| Renk rolleri | metin/vurgu/etiket/soluk rolleri | tema (koyu/açık) |

Kural: bir öğe hem değişmez hem değişken olamaz. "Bu karede biraz küçülttüm" sistemi bozar;
sığmıyorsa metin kısaltılır ya da görüntü değişir.

## 2. Yuva sistemi
- Başlık bloğu için en fazla 3 yuva: **üst**, **orta**, **alt**. Hangisi kullanılacağına görüntünün negatif alanı karar verir.
- Yuvalar ızgarada sabit koordinatlıdır; görüntü ekibi rezerv bölgeleri bu koordinatlara göre bırakır.
- Seri boyunca yuva dağılımı ritim kurar (ör. alt · alt · üst · orta · üst). Hepsi aynı yuvadaysa görüntüler birbirine benzer.

## 3. Kafiye
- Metin sisteminin ritmi (ör. tek karelerde tanım, çift karelerde fiil) görsel bir karşılıkla eşlenebilir
  (ör. vurgu satırı hep aynı renk). Kafiye en fazla iki boyutta kurulur; üçüncüsü gürültüdür.

## 4. Seri denetimi
- **Kontakt sayfası testi:** beş kare telefon ölçeğinde (≈390 px) yan yana. Logo, başlık hizası ve alt ray
  çizgisi kareler arasında tek bir yatay çizgi gibi akmalı.
- **Tek kare testi:** her kare tek başına da çalışır (akışta tek görülür).
- **Sırasız test:** kareler karıştırılınca da aynı aileden görünür.
- **Ölçüm:** öğe koordinatları kaydedilir (qa.json); değişmez öğelerin koordinat farkı 0 px.

## 5. Parametrik üretim
- Metin ve yuva verisi tek bir veri dosyasında (json); şablon tek; görüntü klasörü parametre.
- Görüntü gelince yeniden üretim tek komut: `uret.py --arka-plan <klasör>`. Tipografi yeniden tasarlanmaz.
