# Kamera hareketi sözlüğü ve 3D karşılığı

Kamera fiziksel bir kamera gibi davranır (dolly, slider, motion-control, vinç). Rastgele "drone
uçuşu" yapılmaz. Her hareket ürünün bir özelliğini açığa çıkarır.

## Sözlük
| Terim | Gerçekte | 3D'de (Blender) | Ne anlatır |
|---|---|---|---|
| **Dolly in / out** | Kamera rayda öne/arkaya | Kamera konumu (bakış ekseni boyunca) keyframe; odak uzaklığı sabit | Yaklaşma = dikkat; uzaklaşma = bağlam/ölçek |
| **Push-in** | Yavaş, kısa dolly in (%3–10) | Aynı; düşük genlik, uzun süre | Gerilim, "şuna bak" |
| **Pull-back / reveal** | Geri çekilerek bağlamı açma | Dolly out; büyük ölçekte log-mesafe sürücüsü | "Bu, şunun parçası" |
| **Truck / slider** | Yana kayma | Kamera X keyframe | Paralaks → derinlik, 3D olduğu anlaşılır |
| **Pedestal / boom** | Dikey | Kamera Z | Ölçek, görkem (alçaktan) |
| **Orbit / arc** | Özne etrafında yay | Kamera bir Empty'ye ebeveynli, Empty Z dönüşü | Ürünün formu, 3/4 açılar |
| **Tilt / pan** | Kamera yerinde döner | Kamera rotasyonu | Az kullan; mimaride dikeyleri bozar → yerine **lens shift** |
| **Zoom** | Odak uzaklığı değişir | `lens` keyframe | Dolly'den daha "yassı"; dolly ile birlikte kullanılırsa ölçek duygusunu artırır |
| **Dolly zoom (vertigo)** | Dolly + ters zoom | Konum ve `lens` birlikte | Yalnız bilinçli bir anlam varsa |
| **Rack focus** | Odak bir düzlemden diğerine | `dof.focus_distance` ya da odak Empty'si keyframe; f/1.8–2.8 | Dikkati yönlendirme |
| **Settle** | Hareket sonunda hafif oturma | Son key'de 2–4 kare, %0,5–1 aşma | Ağırlık, gerçeklik |

## Odak uzaklığı (35 mm eşdeğeri; dikey 9:16 kadrajda Blender `sensor_fit=AUTO`, 36 mm uzun kenar)
- Dikey kadrajda yatay görüş = mesafe × 20,25 / f (mm). Ör. 14 m'den 28 mm → 10,1 m genişlik.
- 100 mm makro: ürün detayı, sığ alan. 85 mm: ürün portresi. 50 mm: göz. 35/28 mm: mekân.
  24 mm ve altı dikey kadrajda tavan/zemin baskın olur; mekânda dikkatli.

## Easing (keyframe interpolasyonu)
| Eğri | Blender | Ne zaman |
|---|---|---|
| Ease-in-out (S) | Bezier, Auto Clamped | Varsayılan kamera hareketi; başla-dur |
| Ease-out (yumuşak varış) | Bezier; çıkış tutamacı uzun, varış tutamacı yatay | Reveal sonu, logo oturması |
| Ease-in (hızlanan) | Bezier; başlangıç tutamacı yatay | Mekanik parça hedefe "çarpar"; arkasından settle |
| Doğrusal | Linear | Yalnız sürekli dönüş/tarama; kamera için asla başta/sonda |
| Sabit (hold) | Constant | Işık anahtarlama, sert yanma |
| Aşma (overshoot) | Back / Elastic (az) ya da elle 1 key | Mekanik kilit, yanma parlaması (%110 → %100) |

Kural: **İlk karede kamera hareket hâlindedir** (kanca); film başında ease-in yapılmaz. Son kartta
kamera durur ya da çok yavaş push-in yapar (okuma için).

## Büyük ölçek yolculuğu (log-mesafe)
Mesafe 2 cm → 14 m gibi 100×'ü aşan bir geri çekilmede konumu doğrudan keyframe'lemek hareketi
başta donuk, sonda kaçak gösterir. Çözüm: kameraya özel özellik `log_d` ekle, onu keyframe'le,
konumu sürücüyle bağla:
```
# Kamera > Object Properties > Custom Properties: log_d (float)
# location.y sürücüsü (Scripted expression), değişken var = self["log_d"]:
-exp(var)          # hedef düzlem y=0, kamera -Y tarafında
```
`log_d` = ln(mesafe_m). Eşit `log_d` adımları göze eşit hız gibi görünür. Easing `log_d`
eğrisinde yapılır. Graph Editor'de eğrinin monoton olduğunu (geri tepme yok) kontrol et.

## Alan derinliği
- Odak hedefi bir Empty'dir (Camera > Depth of Field > Focus Object); hedef sahne içinde hareket eder.
- Makroda f/8–f/11 bile çok sığdır; değer animatikte görülerek seçilir.
- Mekânda f/2.8–4: ön plan (sandalye sırtları) hafif yumuşar, ekran keskin.
- Hareket bulanıklığı: Cycles Motion Blur, deklanşör 0,5 (180°). Pahalıysa alt-kare render +
  `kare_birlestir.py --harmanla`.

## Işık/pozlama tepkisi
Ani ışık patlamasında gerçek kamera pozlaması gecikir: Film > Exposure (ya da Color Management
Exposure) 3–4 kare içinde −0,3 EV düşer, 12–15 karede geri gelir. Bloom/glare compositor'da.
