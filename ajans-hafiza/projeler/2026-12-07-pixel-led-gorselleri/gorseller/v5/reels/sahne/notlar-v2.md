# Reels PX-06 · 3D iş paketi V2: betik notları · 2026-12-08 · 3D/Hareket Tasarımcısı

Bu iş 3D görselleştirmedir. Betik: `sahne/sahne_reels_v2.py` (V1 `sahne_reels.py` tarih kaydı olarak duruyor). Blend: `sahne/sahne_reels_v2.blend`.
Doğrulama yalnız düşük maliyetle yapıldı: 135×240 piksel, 4 örnek, pus yok. Kareler `kk-v2-135x240.png` dosyasında (f1, 13, 18, 31, 58, 60, 106, 121 / 150, 166, 186, 191, 205, 270, 346, 360).
**Bu çözünürlükteki luma değerleri yalnız yön gösterir.** Paketin istediği 540×960 / 32 örnek ölçüm kareleri alınmadı, çünkü CPU doluydu (yük 6–10; 02 revizyonu ve 03 render'ı çalışıyordu). Animatik V2 de aynı nedenle alınmadı (koşul: yük < 3).
Sahne kurulumu ≈ 55 sn. 135×240/4 örnekte render ≈ 1 sn/kare.

## Video editörüne iki yanıt
1. **f270'te ekrandaki logo dikdörtgeni (1080×1920):** x=374,1 · y=543,6 · w=331,8 · h=83,5 · merkez (540,0; 585,3).
   Kaynak: logo köşelerinin kamera izdüşümü (betik `[F]` satırında basıyor). Kurgu-v2'deki "≈360 px" yerine **332 px** kullanılmalı.
   Kamera `varis=02` ile değişirse bu değer de değişir, betik yeniden basar.
2. **−1,5 EV kararma render'da YOK.** Pozlama anahtarları yalnız f196 0 → f199 −0,3 → f212 0. f271–280 kararması post perdesinde kalır, perdeden çıkarılacak bir şey yok.

## A–G durumu (yapıldı / ölçülen / sapma)
| Paket | Durum | Ölçülen | Sapma / not |
|---|---|---|---|
| A Kamera | yapıldı | LOG, lens, f-stop, x/z/shift anahtarları pakette yazıldığı gibi. log_d monoton (uyarı yok). Hız tepesi **f77** (Δln d 0,097/kare). d/lens/H tablosu her 5 karede basılıyor (`[A]`) | f60 FREE tutamaç ±6 kare. Hız tepesi f77–80 arasında, whoosh f79 ile uyumlu |
| B Makro SMD | yapıldı | Mat dokulu maske; geometrik louvre (P0 kabini; f84–96 yüzün arkasına çekiliyor, f97'de gizleniyor) + shader sırtı; epoksi kubbe (kaplama + kubbe tümseği, şerit ışıkla yansıma çizgisi); kubbe altında ayrı R/G/B die, ped ve 5 altın bağ teli. f1 (p0 0,05): die ve teller seçiliyor, kare siyah değil. f13: tam yanık. **f58'de X'in 13 noktası temiz okunuyor.** Kubbe rengi AgX ön telafisiyle: L=(0,00006; 0,0293; 1,372), kuramsal ΔE76 7,5 | f18 ΔE ölçümü 135 px'te güvenilir değil (ilk ölçüm 22'ydi, Coat Tint kaldırıldı; yeniden ölçülmeli). Dalga, X tamamlansın diye **f58'de** başlıyor (R 3 mm'den, SIO); bant X'in %60'ı |
| B f60 luma ≤ 45 | geçti (düşük çözünürlük) | ort. 27 | — |
| C Kabinler | yapıldı | Yol: L→C(F) doğrusu üzerinde Δ 0,8/1,0/0,6 m + radyal 0,05 m + 6–10° tek eksen dönüş. Oturma kareleri değişmedi. Kasa: alüminyum gövde (1 mm pah), arka kapak, mandal, kablo. Kabin kontur ışığı yalnız kasaları aydınlatıyor (ışık bağlama). İzdüşüm: f100 **5** · f106 **10** · f118 **19** · f121 **23** · f133 **45** · f136 **55** (hepsi ≥ 3) | Karanlık alan vekili (ışın ızgarası; boş yuva + sönük yüz) f109'da %91→%79 düşüyor. Sebep: halka 1 yüzlerinin F+1'de "yanık" sayılması (ikili sayım). Gerçek yanma F+1→F+6 arasında kademeli. Boş yuva oranı f96–112'de %6–16 ve kademeli. Luma ile doğrulama 540×960 ölçümünde yapılacak |
| C İçerik | yapıldı | f88–150 düz bekleme (ızgara görüntüsünün doğrusal ortalaması); `izgara` f150→166 %0→%100 | — |
| D Salon ışığı | yapıldı | %40 = 02 plaka değerinin 8 katı (plaka = %5). f166→186 plaka değerine iner, `genel` f186'da `nefes`. Ekran takviyesi ve aplikler f186. Mumlar sabit. f150/166: tavan sıcak yıkaması, truss, sahne eteği ve ön kenar okunuyor, ort. 44/49 | **02'deki kove hatası:** şeridin 28 m'lik kenarı `_bak()` yüzünden düşeye dönüyor, yarısı tavanın üstünde kalıyor (02 plakasında kove=0 olduğu için görünmüyor). Reels'te yalnız yönelim düzeltildi. 02 tasarımcısına iletilmeli. LED yüzleri kove ışığını almıyor (02'deki `isik_haric` ilkesi) |
| D Nefes f187–195 | KALDI (düşük çözünürlük) | `nefes=0,2` + mum ışığı 1 W ile ort. **5,6**, p99 **35** (ölçüt: ≥ 8 / ≥ 60) | Bu değerler paketteki %3–5'in üstünde ve hâlâ yetmiyor. Küçük parlak noktalar 135 px'te p99'u düşük gösteriyor, 540×960'ta yeniden ölçülmeli. Kalırsa yönetmen karar vermeli: nefes ışığını ne taşıyacak? (mum gücü / sahne şeridi / ızgara) |
| D Doruk f205–212 | kısmi | Pussuz `doruk=1,25`: ort. 21. Pus 0,003 + `doruk=2,0`: ort. **55**, p99,5 **201** (ölçüt ≥ 40 / ≥ 230) | Pus doruğu taşıyor, ama aynı karede **T2 bandı %28**'e çıkıyor (sınır %15). Ölçütler birbiriyle çelişiyor, yönetmen kararı gerekli. p99,5 ölçümü 540×960'ta yeniden yapılmalı |
| E Salon kaynağı | yapıldı | 02 betiği `runpy` ile modül olarak çalışıyor (`salon_kaynak=`, `salon_arg=k=v,...`). `px.render` etkisiz; kamera ve 02 LED duvarı siliniyor; geri kalan (geometri, malzeme, ışık, pus) 02'nin kodu. Reels'in verdiği argümanlar: `cam_y=-17.5` (sıralar varış kamerasına kadar kurulsun), `kove=6` (yalnız nesne kurulumu), `sis` | 02'nin revize kamerası (cam_y −13,9 · z 1,8 · ust_tan 0,54) kurgu-v2'deki varıştan (17,3 m · 2,2 · K02) farklı. Varsayılan `varis=kurgu`, `varis=02` seçeneği hazır, **karar yönetmenin**. Mum lekesi için `mum_leke=1` (vars.): alev yalnız kamerada görünür, ışığı 3 cm yarıçaplı nokta ışıktan gelir. f250 / 64 örnek testi yapılmadı (CPU) |
| F Bantlar | kısmi | T1 (f100–157): f106 %2,7 · f121 %4,4 · f150 %10,7 (p95 ≤ %21) ✓. T2 (f175–263): f186 %1,7 · f191 %1,4 · f205 %0,8 (pussuz) · f270 %12,4 ✓; f166 %16,6 ✓ (≤ 20) | Pus açıkken T2 f205 %28 (yukarıdaki çelişki) |
| G Argümanlar | yapıldı | `salon` · `esik` (son: 0,03) · `hacim_adim` (2) · `hacim_sekme` (0) · `logo` · `tasma` · `bas/son/klasor` · `kareler=` · `kontrol=` · son modda 16 bit PNG, sabit tohum, ışık yolları (6,3,3,4,0) | Ek ayar argümanları: `nefes`, `doruk`, `kontur`, `mum_guc`, `mum_leke`, `varis`, `salon_arg`. Taşma (1,15) kontrolü betikte var (`[G]` satırı), bu oturumda çalıştırılmadı |

## Açık işler (CPU boşalınca, sırayla)
1. Ölçüm kareleri (540×960 / 32 örnek; f60, f150, f160, f187–195, f205–212). Pus açık ve kapalı ayrı ayrı alınacak; f18 ΔE ölçülecek.
2. `tasma=1.15 logo=0` tek kare ve `[G]` kontrolü.
3. Animatik V2: `$PY sahne_reels_v2.py -- mod=animatik bas=1 son=270`
4. f250 / 64 örnek mum lekesi testi.

R1 (f1–60) `salon=0` ile render edilecek. Makrodaki paketlerin sıcak tonu salon ışığının yansıması; `salon=0` ile kalkması bekleniyor, ölçülmedi.

## v2.2 — 02-K konser salonu + v2.1 kararları (2026-12-08 · 3D/Hareket)
- Salon: 02 betiği `konser=1` varsayılanıyla modül olarak çağrılıyor (kara kutu, ekran 18×10 × 0,6 m = 10,8×6 m, sahne 1,2 m, sanatçı, 6 moving-head). Reels `cam_y=-17.5` verdiği için kalabalık 958 kişi (02'de ~740). Masa/mum/kove/aplik yok → `mum_leke`/`mum_guc` etkisiz kaldı.
- Reels ekleri: `ev` (house light, 700 W, 4000 K, tavan arkası; f1–166 açık → f186 0; LED yüzleri ve sanatçı hariç), `mh_ac=1` (moving-head ışık + lens emisyonu f196 0 → f205 1,25× → f212 1×), kamera yolu altındaki kalkık el/telefon/V şablonları kollar-aşağıya çevrilir (2 kişi; lens–el ≥ 0,45 m).
- v2.1: `nefes=0.3` varsayılan · `pus_alt=1.2 pus_ust=2.0 pus_k=0.3` (pus malzemesinde dünya z'ye smoothstep çarpanı; `pus_alt=0` kapatır) · `varis=kurgu` varsayılan.
- **[F] f270 logo değişti** (ekran büyüdü): x 340,9 · y 457,5 · w 398,2 · h 100,2 · merkez (540; 507,6). İki HTML'de `LOGO_BAS = {cx:540, cy:508, w:398}` yapıldı (585/332 eski 9×5 m ekranın ölçüsüydü). SVG oran farkı %1,2 (< %2 ✓). Bindirmede f270→f271 logo oturuyor (`animatik-v2/temas-v2-bindirme.png`).
- Animatik V2: 270×480 / 8 örnek, f1–270, 737,6 sn (2,73 sn/kare) + kontrol tabloları; günlük `animatik-v2/animatik-v2.log`. Taşmalı kare 310×552 `animatik-v2/tasma_f270_270x480.png`; f271–360 tabanı bundan push-in (%7, f276–345 smoothstep).
- Düşük çözünürlük gözlemi: f150/166'da ev ışığı kalabalığı bronz gösteriyordu (2500 W) → 700 W'a indirildi; f186–195 alt yarı neredeyse siyah, yalnız telefon ekranları (ölçüt ort. ≥ 8: 540×960 ölçümü yapılmadı).
- Ölçüm 1080×1920: render-plani.md §7 (≈ 29 sa, başlatılmadı).

## v2.3 — bütçe argümanları (2026-12-08 · 3D/Hareket)
`sekme=t,d,g,tr,v` (ışık yolu), `pus_y0` (pus kutusu kamera tarafı, dünya Y), `pus_z1` (üst sınır; kullanılmıyor), `pus_bas` (bu kareden önce pus gizli). Varsayılanlar eski davranıştır. Değerler ve gerekçe: render-plani.md §8.
