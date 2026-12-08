# Render ve fotoğraf üzerine tipografi

Temel ilke: **okunurluğu kadraj sağlar, efekt değil.** Koyu gradyan bandı, yarı saydam kutu, kalın gölge
"bu görüntü yazı için kurulmamış" itirafıdır ve yapay zekâ/şablon araçlarının varsayılan çıktısıdır.

## 1. Gradyan bandı yerine
| Sorun | Amatör çözüm | Art direction çözümü |
|---|---|---|
| Başlık görüntü üstünde okunmuyor | Alta koyu gradyan | Kadrajı yeniden kur: başlık bölgesine karanlık zemin/tavan/duvar gelsin; ya da ışık düşüşünü o bölgeye yönlendir |
| Yazının altı karmaşık | Yarı saydam kutu | Rezerv bölgeyi görüntü ekibine ver; ayrıntıyı oradan kaldır (sığ alan derinliği, sis, vinyet) |
| Kontrast sınırda | Text-shadow / glow | Yazı rengini tema rolüne göre değiştir (açık zemin teması) ya da başlığı daha sakin yuvaya taşı |
| Çok bilgi | Kart, chip, ikon dizisi | Bilgiyi açıklama metnine taşı; karede yalnız etiket · başlık · CTA · kimlik |

Ölç: rezerv bölgede arka planın en parlak %5'i (açık yazı) ile yazı rengi arasındaki WCAG oranı;
büyük yazı ≥ 3:1, küçük yazı ≥ 4.5:1. Altındaysa görüntü düzeltilir.

## 2. Işık yönüyle uyum
- Yazı, ışığın **geldiği değil gittiği** tarafta, gölge/karanlık kütlede durur.
- Arka ışık (kontur) varsa yazı ön plandaki karanlık kütleye; tepe ışığı varsa üstteki karanlık boşluğa.
- Renkli emisyon (ekran, neon) yazının vurgu rengiyle akraba olmalı; vurgu rengi sahnede ışık olarak zaten varsa yazı "yerleştirilmiş" değil "sahneden doğmuş" görünür.
- Açık zemin (beyaz stüdyo) için ayrı tema: koyu metin, aynı ızgara. Ton değişir, sistem değişmez.

## 3. Editoryal hiyerarşi
- Üç katman, üç punto: **etiket** (küçük, ÜST HARF, geniş harf aralığı, renkli) → **başlık** (büyük, sıkı satır aralığı ~1.0, hafif negatif harf aralığı) → **bilgi** (CTA + iletişim, küçük, sakin).
- Başlık en fazla 2 satır; vurgu bütün satırdır, tek kelime değil (renk değişimi satır sınırında = ritim).
- Tek font ailesi, en fazla iki ağırlık. Ağırlık ve renk hiyerarşiyi taşır; kutu taşımaz.

## 4. İnce çizgi ve ızgara sistemleri
- Sabit kenar boşluğu (ör. 72 px) + sol hiza ekseni: bütün metinlerin sol kenarı aynı x'te.
- 1 px kıl çizgiler (hairline): üst rayda logodan kenara uzanan çizgi, alt rayda CTA ile iletişim arasında ayraç.
  Çizgi renk değil **yapı** taşır: düşük opaklıkta gövde rengi.
- Etiketin önünde kısa çizgi (40×2 px) ya da markanın kendi modülü (ör. logo pikseli) — süs değil, işaretçi.
- Izgara görünmez ama ölçülür: öğeler arası boşluklar 8'in katı; aynı tür öğe her karede aynı y'de.

## 5. Etiket–başlık–CTA ritmi
- Etiket → başlık arası dar (~0.3 × başlık puntosu), başlık → CTA arası geniş (≥ 0.6 × başlık puntosu).
  Yakınlık ilişkiyi, mesafe ayrımı anlatır.
- CTA buton değil cümle + yön işareti (ok). Referans/ölçüm kodu CTA'nın hemen altında, aynı sol eksende (bkz. §7.1); karşı kenara konursa sahnedeki nesneyle çarpışır.
- Alt ray (CTA · ayraç · iletişim · beyan) bütün seride sabit; başlık bloğu yuvalar arasında yer değiştirir.

## 6. Teknik uygulama
- Tipografiyi **şeffaf (alfa) bindirme** olarak üret; görüntü değişince yalnız arka plan değişsin.
- Bindirme HTML'i akış düzeniyle (flex) kurulur; yuva değişimi = boşluk oranlarının değişimi, mutlak `top` değil.
- Öz-denetim: yatay taşma, güvenli kenar, metin kutusu çakışması, satır sayısı, font yüklendi mi, arka plana göre kontrast.

## 7. Son kompozisyon dersleri (PiXeL v5, 2026-12-08)
1. **Seri sabitlerini sol eksende topla, sağ alt köşeyi sahneye bırak.** Ürün/maket karelerinde nesne çoğu zaman sağ alttan kadraj dışına taşar (05'te maket tabanı kod satırının üstüne düştü, kontrast 1.0:1). Kod/ikincil bilgi karşı kenarda değil, CTA'nın altında durur; böylece tek bir karenin sorunu seriyi bozmadan çözülür.
2. **Teğet kontrolü.** Kıl çizgi ya da ayraç bir nesnenin kenarına "değiyorsa" (05'te alt ayraç maket kenarına teğetti) karede hata gibi okunur. Çözüm tek karede istisna değil, seri genelinde çizgiyi kaldırıp boşlukla ayırmaktır (aynı elden çıkma kuralı).
3. **Başlığı sahnenin yatay yapılarına oturt.** Yazı "üstüne konmuş" değil "sahnede" görünsün: 01'de başlık duvarın üstünde, zemin çizgisinin hemen üstünde, CTA zemin yansımasında; 04'te başlık satırları totem ekranındaki HOŞ / GELDİNİZ satırlarıyla aynı yükseklikte; 03/05'te ışığın geldiği taraftaki karanlık boşlukta. Etiket, sahnedeki gölge ya da nesne kenarından en az 16 px uzakta kalır (01'de karo gölgesine değiyordu, blok 16 px indirildi).
4. **Yuvaya karar vermeden önce kontrast haritası çıkar.** Plakayı 180×75 px hücrelere böl, her hücrede p95 parlaklığa göre beyaz ve vurgu rengi oranını yaz. 02'de "başlık bölgesinde mavi 2:1" uyarısına rağmen ikinci satır, haritadaki koyu bant (y 900–1050) üstüne denk getirilerek 5.9:1 ile kilitli rengini korudu: rengi değiştirmeden önce konumu dene.
5. **Logonun vurgu rengi sahne ışığıyla aynıysa resmî tek renk varyantı kullan.** Mavi ışıklı salonda (02) logodaki mavi X üst rayda ışıkla eriyor; logo yeniden renklendirilmez, markanın kendi tek renk beyaz SVG'si seçilir. Kontrast ölçümü logoya da uygulanır (grafik öğe ≥ 3:1).

