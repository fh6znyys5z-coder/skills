KARAR: REVİZYON (seri 83 · gönderilebilir: 01 ONAY 86, 04 ONAY 86 · 05 REVİZYON 84 · 02 REVİZYON 80 · 03 REVİZYON 70 (fark testi tavanı, ham 76) → seriden çıkarıldı)

# İnceleme 12: v5 tam seri + Reels V2 bütçe kararı · 2026-12-08 · Ajans Müdürü

**Bakılanlar (Read ile):** `final/pixel-v5-01..05.png`, `final/telefon-390.png`, `final/qa.json`, `stil-kilidi/notlar.md` Revizyon 4, kendi 2× kırpımlarım (02 salon bandı y 560–1000, 03 mermer plakadan, 05 ekran). Pillow ölçümü: 02 plakası alt yarı ortalama doygunluk **0,72**, sıcak piksel oranı **%0,1**.
**Kalibrasyon:** Bir kez 89 verip müşteriden 1 aldık. Bu yüzden sınırdaki kareyi aşağı yuvarladım. Soru her karede aynıydı: "Bir görüntü üreticisi bunu daha iyi verir mi?" Yalnız ≥ 85 alan kareler gider.

## Fark testi (§0)
| | Hazır araçla elde edilir mi? | Ana görsel ajansın mı? | Portföy | Sonuç |
|---|---|---|---|---|
| 01 | Hayır (duvar ekrana dönüşüyor) | Evet | Evet | GEÇTİ |
| 02 | **Kısmen.** Karanlık salon ve mavi ekran üreticinin en kolay sahnesi. Ayrıştıran tek şey ekrandaki marka içeriği | Evet | Sınırda | SINIRDA (tavan yok, ONAY yok) |
| 03 | **Evet.** Bazalt fırçalı alüminyum gibi okunuyor. Mermerdeki koyu damar harita ya da mürekkep lekesi gibi duruyor. Plinth köpük dokulu. Üretici bu numuneleri daha inandırıcı verir | Evet | Hayır | **KALDI → tavan 70 (ham 76); seriden çıkar** |
| 04 | Hayır. Işık kurgusu (misafirden önce yanan ekran, kapıdan sızan akşam) ve ekrandaki marka içeriği ajansın | Evet | Evet | GEÇTİ |
| 05 | Hayır. Bilgi grafiği gibi kurulmuş maket ve bakış çizgileri | Evet | Evet | GEÇTİ |

## Kare kararları
### 01 · ONAY · 86 (kilitli, değişmedi)

### 04 · "İlk selamı ekran verir." · **ONAY · 86**
inceleme-11'deki iki ışık notu kapandı: gökyüzü 176 → 68, en parlak 1000 piksel "HOŞ" harflerinin içinde, ceviz paneller 1080'de seçiliyor, kapıdan zemine düşen sıcak ışık mekânın bir fuaye olduğunu yazısız söylüyor. Telefonda serinin en "fotoğraf" karesi. Başlığın 2. satırı 3,75:1. Bu 100 px kalın yazıda AA büyük yazı eşiğini (3:1) geçiyor. Okunurluğu 390 px önizlemede kontrol ettim, sorun yok. Onay bu değere bağlı değil.

### 05 · "Yer seçimi tasarımdır." · **REVİZYON · 84** (kısa 3D turu, tipografi kilitli)
Maket büyüdü, ağaçlar artık maket süngeri, ekran sahnenin en parlak olayı. Bakış açısının 20°'ye inmesi doğru bir karar. 85'in altında kalmasının nedeni, 1080'de render hatası gibi okunan iki ayrıntı:
1. Ekranın sağ üst köşesindeki yarım çıkmış kabin bloğu (kare koordinatı yaklaşık x 975–1050, y 540–650) bozuk bir yama gibi duruyor. Bloğu ya tamamen kaldır ya da kabini yuvasından en az 40 px öne çıkar ve kenarını ışıkla ayır. 390 px önizlemede ayrı bir nesne olarak okunmalı.
2. Bakış çizgileri ekranın içine girip "Kurulum" ve "Teknik destek" yazılarını kesiyor. Çizgiler ekranın alt kenarında (y ≤ 760) bitsin, ekran yüzüne girmesin.
3. Yeni plakayı `uret.py --kare 05` ile üret: qa.json TEMİZ çıkmalı, maket genişliği ≥ %88 kalmalı. Ardından 2× kırpımı (ekran) ve 390 px önizlemeyi kendin açıp kontrol et.

### 02 · "Salon kararır, ekran başlar." · **REVİZYON · 80** (orta 3D turu)
Ön plandaki kutu okuması kalktı, masa konturu ve tealight'lar artık bir gala salonu dili kuruyor. 28 mm'de bokeh ~15 px kabul. Daha büyüğünü istemiyorum, o not kapandı. Ancak kare hâlâ tek renk bir "filtre" gibi duruyor ve ekran havada asılı:
1. **Renk:** Alt yarıda ortalama doygunluk 0,72 → **≤ 0,45** olsun. Pus ve salon dolgusu nötr gri olsun, renk yalnız ekrandan gelsin. Sıcak (tealight) piksel oranı %0,1 → **%2–4** olsun: alt üçte birde 8–12 tealight, her biri ≥ 6 px çekirdekli.
2. **Kesikli çizgi (y 662):** Karenin iki kenarına kadar uzanan mavi kesikli çizgi bir arayüz kılavuz çizgisi gibi okunuyor. Bunu yalnız platform genişliğinde (x ≈ 190–890) **kesintisiz** bir sahne kenarı ışığı yap. Altında siyah etek seçilsin: etek ile salon arasında ≥ 15 luma fark olsun.
3. **Truss:** Ekranın iki yanında birer dikey truss ve üstte yatay kiriş olsun, her biri 2–3 kontur ışığı (≥ 60 luma) alsın. Ölçüt: 390 px önizlemede ekranın bir sahneye asıldığı görülsün.

### 03 · "Işık da bir malzemedir." · **REVİZYON · 70 (ham 76, fark testi tavanı) → seriden ÇIKARILDI**
Modül ve kompozisyon iyi, mermerdeki hücre yansıması fikri taşıyor. Ama müşteri bu kareyi malzemeyle yargılar ve iki numunenin ikisi de ilk bakışta yanlış malzeme okunuyor. inceleme-9 sabah kuralı uygulanıyor: seri bu kare olmadan gider. Kare arşive kalır. v6'da yeniden açılırsa notlar şunlar:
1. Bazalt anizotropisini 0,5 → 0 yap, speküler ≤ 0,05 olsun. Yüze mat, gözenekli tanecik (bump ≤ 0,1) gelsin, fırça çizgisi kalksın.
2. Mermer damarı tek koyu "nehir" yerine ≤ #8A8780 tonunda ince damar ağı olsun. Ön yüzdeki koyu leke kalksın.
3. Taranmış doku izni (polyhaven/ambientcg) gelmeden bu kare yeniden render edilmesin.

## Seri bütünlüğü
Dört kare (01, 02, 04, 05) tutarlı: siyah zemin, ekranın tek ışık kaynağı olması, mavi-camgöbeği-mor dil, aynı tipografi ızgarası. 03'ün çıkması seriyi zayıflatmıyor, güçlendiriyor, çünkü serideki tek "ucuz CG" kare oydu. Başlık yuvaları 01 ve 02'de altta, 04'te ortada, 05'te üstte. Ritim korunuyor. 02 seriden renk olarak ayrışıyor (tek ton camgöbeği): 02-1 notu bunu kapatır.

| Kriter (4 kare, ham) | Puan |
|---|---|
| Brief'e uyum | 17/20 (satış kalemi görseli yok, açıklama ve Reels taşıyacak) |
| Fikir / kreatif güç | 17/20 |
| Görsel zanaat | 15/20 (02 ve 05'teki hatalar) |
| Mesaj netliği ve CTA | 13/15 |
| Marka tutarlılığı | 13/15 |
| Teknik doğruluk | 8/10 |
| **Toplam** | **83** |

**Gönderim:** Şu an kullanıcıya **01 ve 04** gidebilir. 05 kısa turdan, 02 orta turdan sonra yeniden müdür kapısına gelir. Kullanıcıya eksik seri değil, hazır olan kareler ve kalanların takvimi gider.

## PX yeniden numaralandırma (karar.md §5: sayaç yayın sırasıdır)
| Yeni kod | Kare | Not |
|---|---|---|
| PX-01 | 01 Reklam ve içerik | değişmedi |
| PX-02 | 02 Etkinlik kiralama | değişmedi (onaya bağlı) |
| PX-03 | **04 LED totem** (eski PX-04) | finalde "PX-04" yazıyor → `uret.py` ile PX-03 basılarak yeniden üretilmeli |
| PX-04 | **05 Keşif ve kurulum** (eski PX-05) | revize plakayla birlikte PX-04 basılır |
| PX-05 | **Reels** (eski PX-06) | kart CTA'sı "WhatsApp'tan PX-05 yazın.", yazı katmanı yeniden üretilmeli |
`metinler-v5.md` tablosu güncellendi. Açıklama metinlerinin ilk satırları ve kod satırları metin yazarınca yeni kodlarla yeniden yazılmalı. 03 açıklaması arşive alınır. Yayın sırası değişirse (ör. 04 erken çıkarsa) kural aynıdır: kod yayın sırasına göre verilir.

---

## B) Reels V2 render bütçe kararı

**Durum tespiti:** Elimizde tek bir ölçüm var: f150, 1080×1920, 128 örnek, pus ve hareket bulanıklığı açık, CPU paylaşımlı, eski `sahne_reels.py`: **1100 sn**. Yönetmenin 15,5 saatlik planı bu tek ölçümden türetilmiş bir tahmin. Animatik V2 alınmadı. Mevcut animatik eski betikle alındığı için V1 2. tur için kanıt sayılmaz. `render-plani.md` §3 ve §5'te `S=` hâlâ eski betiği (`sahne_reels.py`) gösteriyor.

**Karar:**
1. **Yol: yönetmenin hibrit planı onaylandı.** CGI yalnız f1–270'te (271 kare) ve R5'te tek taşmalı kare. Kart, geçiş, X döngüsü, T1, T2 ve beyan HTML katmanı (Y2). Tam 360 karelik CGI (~110 sa) reddedildi.
2. **Çözünürlük: 1080×1920, %100.** %75 + büyütme yasağı sürüyor (3,9 mm ızgara ve ekrandaki logo yumuşar, moiré riski).
3. **Kalite:** R1, R3 ve R4'te 64 örnek, R2'de 48 örnek, OIDN accurate, adaptif eşik 0,03. Pus yalnız R4'te (0,0030, `hacim_adim=2`, hacim sekmesi 0). Hareket bulanıklığı yalnız R2'de. Hiçbir bölgede örnek sayısı 48'in altına inmez.
4. **Bütçe tavanı: 20 sa** (planın 24 sa çizgisi değil). Ölçülen toplam ×1,15 ≤ 16 sa ise plan aynen uygulanır. 16–20 sa arasındaysa `render-plani.md` §4 basamak 3–4 uygulanır. 20 saatin üstündeyse V2'ye gelmez: önce basamak 6 (R2'de Cycles MB yerine vektör bulanıklığı) uygulanır, sonra R4 pus yerine Mist pası denenir.
5. **Ölçmeden başlatma yok.** Ölçüm `sahne_reels_v2.py` ile, CPU boşken (1 dk yük < 1; şu an 0,37), §3'teki 10 kareyle yapılır (~40 dk) ve "Ölçülen" sütunu doldurulur. Ölçümden önce `render-plani.md` §3 ve §5'teki `S=` satırı `sahne_reels_v2.py` olarak düzeltilmeli. Tahmindeki gibi f150 tipi bir kare 64 örnek ve pussuz olarak ≤ 330 sn çıkmazsa plan tutmaz.
6. **Sıra (değişmedi):** animatik V2, `sahne_reels_v2.py` ile 270×480 / 8 örnek (~12 dk) → yönetmen öz-denetimi → müdür V1 tur 2 → ölçüm + look-dev → müdür V2 → son render. **Son render 02 ONAY'ından sonra başlar**, çünkü P3–P4 salonu 02 sahnesinden geliyor. 02-1 ve 02-3 notları (nötr pus, truss, sahne kenarı) Reels salonuna da aynen işlenir. Aksi hâlde Reels, gönderiden kalan kusuru 270 kare boyunca taşır. Yazı katmanı yeni PX-05 koduyla ve LOGO_BAS.cy 585 ile yeniden üretilir.
7. **CPU sırası:** 05 kısa turu → 02 orta turu → Reels animatik V2 → ölçüm. Aynı anda tek render (ders 17). Reels ölçümü seri renderlarıyla aynı anda yapılamaz.
