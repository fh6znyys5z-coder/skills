# v5 look-dev: 01, 02, 05 · 3d-hareket-tasarimcisi · 2026-12-08

**Fark testi (öz değerlendirme): 01 GEÇTİ (koşullu) · 02 GEÇTİ (koşullu) · 05 GEÇTİ (koşullu).** Koşul şu: müdür kapısı 1'in yeniden açılması ve aşağıdaki zayıflıkların 1080 renderdan önce kapatılması. Üç kare de sıfırdan kurulmuş Cycles sahnesi. Müşteri fotoğrafı hiçbir karede piksel olarak yok. `sahne-led-duvar.jpg`'den yalnız salon türü alındı (sandalye, örtülü masa, tavan kaseti, avize, ceviz/taş duvar, halı deseni). Son 1080 render alınmadı, müdür kapısı bekleniyor. **Görseller 3D görselleştirmedir.**

| Kare | 1. Müşteri kendi fotoğrafı ve hazır bir yapay zekâ ya da şablonla bunu elde edebilir mi? | 2. Yazı silinince fikir okunuyor mu? | 3. Portföy |
|---|---|---|---|
| 01 · "Ekran boşsa duvardır." | Hayır. Betonun kalıp deliği ızgarası (0,5 m) ile LED kabin ızgarası aynı ritimde kurulu. Beton derzlerle kabin boyunda karolara bölünüyor, bazı karolar yerinden öne çıkmış, ortada sönük ekran var. Bu tasarlanmış bir geometri. | Evet. Bir duvar ekrana dönüşüyor. Ekran boşken duvardan ayırt edilemiyor, yalnız sağ üstte yanık birkaç hücre fark ettiriyor. | Sınırda. Fikir güçlü, uygulama "iyi CG" seviyesinde (zayıflık 1–3). |
| 02 · "Salon kararır, ekran başlar." | Kısmen. Atmosfer üretilebilir. Üretilemeyen kısımlar: marka kılavuzuyla açılış slaytı (nokta-matris dalga ve logo SVG), ekranın tek ışık kaynağı olduğu ışık kurgusu ve referans salon türünün yeniden kurgusu. | Evet. Bütün salon karanlıkta, tek ışık ekran. Masalarda ve sandalye sırtlarında mavi kontur, pusta ışık konileri var. | Sınırda. Işık iyi, mobilya blok gibi duruyor (zayıflık 4–5). |
| 05 · "Yer seçimi tasarımdır." | Hayır. Koyu stüdyoda mat beyaz mimari maket var. Patlatılmış kabinler yuvalarına kesikli kılavuz çizgileriyle bağlı. Maket figürlerinden ekrana bakış çizgileri çiziliyor. Ekranda üç adım (Keşif · Kurulum · Teknik destek) Poppins ile yazılı. | Evet. Ekran cepheye, sokağa ve bakış açısına göre yerleştiriliyor. Maketteki tek renkli öğe ekran. | Evet, en temiz kare. Ancak maket kadrajda küçük (zayıflık 6). |

## Teslim edilenler (`gorseller/v5/look-dev/`)
| Dosya | İçerik |
|---|---|
| `pixel-v5-0N-ld-{A,B,C}.png` | Işık varyantları. 540×675, 48 örnek. Post: bloom 0.3, vinyet 0.2, gren 0.012 |
| `pixel-v5-0N-ld-secim.png` | Seçilen ve geliştirilen hâl, 540×675, 64 örnek. **Kapı için asıl bakılacak dosya bu.** |
| `look-dev.png` | Karşılaştırma: her satırda A · B · C · seçim (01, 02, 05) |
| `seri-onizleme.png` | 01 · 02 · 03 · 04 · 05 yan yana. 03/04 stil kilidi plakaları revizyon öncesinden |
| `deneme/` | Ham 16 bit renderlar ve 1080 ölçeğinde 2× kırpımlar (`kirpim-01-donusum`, `kirpim-02-sira`, `kirpim-05-ekran`, `kirpim-05-icerik`) |
| `sahne/sahne_01_duvar.py`, `sahne_02_salon.py`, `sahne_05_maket.py` | Sahneler. Çözünürlük, örnek, ışık varyantı, `blend=` ve `bolge=` parametreli |
| `sahne/ld_yardim.py` | Sahneye özgü yardımcılar. pxlib değiştirilmedi |
| `sahne/ld_kk.py` | Rezerv parlaklığı, kontrast ve en parlak nokta denetimi |
| `icerik/*.html → *.png` | Ekran içerikleri, HTML → PNG. Yalnız kılavuz HEX'leri, Poppins ve logo SVG kullanıldı |

## Son render (müdür onayından sonra, tek komut)
```
cd gorseller/v5/look-dev/sahne ; PY=/home/user/skills/.venv-blender/bin/python
$PY sahne_01_duvar.py -- x=1080 y=1350 ornek=192 isik=A cikti=../ham/pixel-v5-01-ham16.png blend=sahne_01_duvar.blend
$PY sahne_02_salon.py -- x=1080 y=1350 ornek=160 isik=A cikti=../ham/pixel-v5-02-ham16.png blend=sahne_02_salon.blend
$PY sahne_05_maket.py -- x=1080 y=1350 ornek=192 isik=A cikti=../ham/pixel-v5-05-ham16.png blend=sahne_05_maket.blend
python3 /home/user/skills/plugins/sanal-reklam-ajansi/skills/cgi-render/scripts/post.py ../ham/pixel-v5-0N-ham16.png ../pixel-v5-0N-plaka.png --bloom 0.3 --vinyet 0.2 --gren 0.012
```
Süre tahmini (540'ta 64 örnek ölçümünden ×4 piksel, ×3 örnek): 01 ≈ 15–20 dk, 02 ≈ 20–25 dk, 05 ≈ 6 dk. 01 ve 02 tek çağrıda 10 dakikayı aşar. Bu yüzden `bolge=0,1,0.5,1` ve `bolge=0,1,0,0.5` ile iki yarıya bölünüp `convert -append` ile birleştirilir.

## Ölçülen süreler (CPU 4 çekirdek, diğer tasarımcıyla paylaşımlı, yük 5–7)
| İş | Süre |
|---|---|
| 01 varyant 540/48 | A 77 sn · B 54 sn · C 69 sn. Seçim 540/64: 97 sn |
| 02 varyant 540/48 | 81–97 sn. Seçim 540/64: 120 sn |
| 05 varyant 540/48 | 26–30 sn. Seçim 540/64: 36 sn |
| 2× kırpımlar (1080 ölçeği, bölge) | 7–46 sn |

## Kararlar
**Ortak:** AgX Medium High Contrast. Dünya ve fon `#06070C` çevresinde. Ekran emisyonu ve görünmez "ekran takviye" alan ışığı (ekran yönünde jelatinli softbox; kameraya ve yansımaya görünmez) çevreye düşen ışığı taşıyor. Kapalı LED maskesi kadife mat (pürüz 0.7–0.75, kaplama 0): ilk denemede kaplama gökyüzünü yansıtıyor, sönük ekran gri-mavi fayans gibi okunuyordu (Read ile görüldü, düzeltildi).

**01 · seçim A** (parapetten aşağı yalayan 4500 K duvar ışığı ve sağ altta 2700 K sokak lambası)
- 35 mm, göz hizası 1,6 m, cepheye tam karşıdan, simetrik. Dikeyler düz (lens shift). Duvar 16 m uzakta, 11,5 m yüksek. Ölçek ipucu olarak sağ altta 2,1 m'lik çelik servis kapısı var.
- Dönüşüm elipsi: içi LED (185 kabin). Kenar bandında 95 beton karo, elipse yaklaştıkça 0–20 cm öne çıkıyor. Dışarıda shader çizik ızgarası betonun içinde sönerek kayboluyor. Bu "eriyor" fikrinin üç kademesi.
- Varyantlar: A yalayan ve lamba · B yalnız yalayan · C yalnız lamba. B soğuk ve tek düze kaldı. C'de beton dokusu okunmadı, çünkü mavi saatin önden gelen yumuşak ışığı dokuyu düzlüyor. A'da yalayan ışık kalıp deliklerini ve öne çıkmış karoların aşağı düşen gölgelerini okutuyor. Yalayan ışığın gücü 220'den 130 W'a indirildi, böylece en parlak nokta yanık ekran hücreleri oldu (ld_kk: x 712, y 356; rezerv dışında).
- Ekran içeriği: 40×28 marka hücresi. Sönük hücreler `#131A2B` %50 opaklıkta, siyah üstünde. Bu bilinçli bir karar: %100'de ekran betondan parlak, fayans gibi okunuyordu. Sağ üstte 8 yanık hücre var (`#1D75F2` / `#20C8E2` / `#8457EA`).

**02 · seçim A** (pus 0.003, kove ve aplik %5 civarı)
- Plandaki 24 mm yerine stil kilidindeki **28 mm** kullanıldı. Kamera 1,8 m yerine **2,2 m**'de (plandaki "hafif yukarıdan" ifadesine uygun). 1,8 m'de masa üstleri görünmüyor, ön plan halı koridoruna dönüşüyordu (ilk varyant turu). Kamera orta bloğun arkasında, dikeyler düz.
- Sınıf düzeni: 3 masalık orta blok, iki koridor, iki yan blok, 13 sıra, 468 sandalye (koleksiyon örneklemesi). İlk turda kamera koridordaydı. Kadrajın alt yarısı boş, aydınlık halı oldu ve tünel etkisi verdi. Bu yüzden değiştirildi. Bu turun B/C varyantları eski düzende render edildi, yalnız ışık kararı için kullanılır.
- B (yoğun pus, kove kapalı) tek renk maviye kayıyor ve pus stil aralığının dışında. C'de sıcak kove tavanı %15'in üstünde sıcak gösteriyor. A'da sıcak ışık yalnız tavan çizgisinde ve masalardaki birkaç aplik yansımasında kalıyor.
- Ekran: 9×5 m, 18×10 kabin. Açılış slaytında nokta-matris dalga ve logo SVG var. Slogan yok, logo karede yalnız ekranda (üst rayla birlikte en fazla iki).

**05 · seçim A** (sol üstten nötr 5200 K softbox ve arka kontur)
- 100 mm, üstten 35°, sağ önden 32° (uzak perspektif). f/5.6, odak ekranda. Maket 1:25: 8,5 m cephe, iki kat, zemin katta vitrin (asetat), sağda iç mekân kesiti (merdiven, tezgâh, raf, bölme), solda tek katlı komşu, köpük top ağaçlar, iki yüzsüz soyut figür.
- Ekran 10×6 kabin. Sağ üst köşedeki dört kabin patlatılmış, kademeli olarak sağa ve yukarı çıkıyor. Her biri iki kesikli kılavuz çizgisiyle yuvasına bağlı, boş yuvalar siyah. Figürlerden ekrana iki soluk kesikli bakış çizgisi var. Hiçbir yerde rakam yok.
- B'de (yalnız ekran ışığı) maket maviye boyanıyor ve "mat beyaz maket" okunmuyor. C'deki sıcak yan ışık gereksiz bir üçüncü renk getiriyor. Seçim A: maket beyaz kalıyor, renk yalnız ekranda ve ekranın kaldırıma düşen mavi havuzunda.
- Kompozisyon rezerve göre kuruldu: maket sağ altta, başlık bölgesi (x 48–653, y 196–496) ve alt ray boş. İlk iki denemede komşu bina başlık rezervine yükseliyordu. Komşu tek kata indirildi, taban küçültüldü.
- Düzeltilen hata: kabin yüzünün kasadan içeri payı (4 mm) maket ölçeğinde hücrenin %21'ini yiyordu ve ekrandaki yazı parçalanıyordu (2× kırpımda görüldü). Pay ölçeklendi (`kenar=0.00016`), `kirpim-05-icerik.png`'de üç adım okunuyor.

## Tipografi rezervi (ld_kk, seçim karelerinde; ölçüt: bölgenin p99 parlaklığı)
| Kare | Üst ray | Başlık | Alt ray | En parlak nokta |
|---|---|---|---|---|
| 01 | p99 %2.7 · beyaz 13.7:1 · `#3D8EFF` 4.3:1 | p99 %0.9 · 17.7:1 · 5.5:1 | p99 %0.7 · 18.4:1 | yanık hücreler, rezerv dışında |
| 02 | p99 %5.6 · 9.9:1 · **3.1:1** | p99 %1.4 · 16.4:1 · 5.1:1 | p99 %0.2 · 20.1:1 | ekran, rezerv dışında |
| 05 | %0 · 21:1 | p99 %0.1 · 20.7:1 | p99 %0.4 · 19.4:1 | ekran/kaldırım, rezerv dışında |
02'nin üst rayında tavan kaseti parlıyor. Mavi metin kullanılacaksa (üst rayda yalnız logo ve DDN var, `#9AA4BD`) sorun değil. Gerekirse kove sıfırlanır.

## Açık zayıflıklar (dürüst)
1. **Taranmış CC0 doku kullanılamadı.** Stil kuralı 5 taranmış CC0 doku istiyor, ancak bu ortamdan Poly Haven ve ambientCG'ye erişim proxy tarafından 403 ile kapalı (2026-12-08'de `curl` ile denendi). Bu nedenle bütün malzemeler prosedürel: Ando tipi kalıp betonu (panel tonu, kalıp deliği, gözenek, yağmur izi), ıslak taş, kadife, halı, maket kartonu. 01'in betonu 2× kırpımda "iyi CG" seviyesinde, fotoğraf seviyesinde değil. Doku indirilebilen bir ortam ya da müşteriden/ajanstan lisanslı doku seti gerekiyor. Müdür kararı.
2. **01 genel olarak karanlık ve tek renk.** Mavi saat ve sönük ekran fikri gereği koyu, ama seride (03/04 yanında) en düşük anahtar ışıklı kare bu. Islak zemin yanık hücreleri yansıtmıyor: hücreler 3,5 m üstünde ve geometri bunu kadraja düşürmüyor. Zeminde yalnız lamba ve kapı yansıyor. Plandaki "yanık piksellerin mavi yansıması ıslak zeminde" bu yüzden **karşılanmadı**. Çözüm seçenekleri: dönüşüm alanını sağ altta zemine kadar indirmek ya da yanık hücreleri alçaltmak. Kompozisyon kararı, müdüre soruluyor.
3. 01'de yalayan ışığın hare dizisi mimari olarak doğru, ama klişeye yakın. Alternatif olarak tek bir yan sıyırma ışığı denenebilir.
4. **02'nin mobilyası blok gibi.** Masa örtüleri sarkan kumaş yerine plise tümsekli kutu olarak modellendi. 2× kırpımda oluklu sac gibi okunuyor. Sandalyeler basit kutu ve çubuk. Orta mesafede siluet yeterli, ön sıralarda yetersiz. 1080'den önce örtü draping'i (kumaş simülasyonu ya da elle modellenmiş etek) ve banket sandalye detayı (kavisli sırt, tutamak boşluğu) gerekiyor.
5. 02'de avize, düz sarkıtların halkası olarak kuruldu ve uzaktan yağmur çizgisi gibi okunabiliyor. Ekranda da pus konisi ve ışık var, ama "sandalye sırtlarından geçen ışın" pus 0.003'te zayıf. Stil aralığı korunarak bırakıldı.
6. **05'te maket kadrajın ~%45'i.** Başlık rezervi ve boş alt ray nedeniyle küçük kaldı. Ekrandaki üç adım 1080'de okunuyor, 540'ta okunmuyor (telefon önizlemesinde ekran yalnız ışıklı bir dikdörtgen gibi görünecek). 05'te hacimsel pus **kullanılmadı** (`sis=0`), stil kuralı 3'ten sapma: stüdyo masasında pus maketin beyazını griye çekiyordu. İstenirse `sis=0.0025` parametresiyle eklenir.
7. Gerçek mekânlar değil, referans türünün yeniden kurgusu. "Referans işimiz" olarak sunulamaz. Beyan: `Temsilî 3D görselleştirmedir.`

## Kütüphaneye önerilir (pxlib'e taşınabilir; pxlib'e dokunulmadı)
- `ld_yardim.beton_kalip`: dünya koordinatında sürekli kalıp betonu. İsteğe bağlı `izgara` ile elips merkezine doğru beliren kabin ızgarası çizikleri.
- `ld_yardim.islak_tas`: birikintilerde ayna gibi pürüz ve düz normal.
- `ld_yardim.dunya_gradyan(yan=...)`: mavi saat gradyanı ve gün batımı yönünden yumuşak sıyırma.
- `ld_yardim.led_kabin(kenar=...)`: kabin başına UV alt bölgesi. `kenar` ölçeklenebilir, maket ölçeğinde zorunlu (yukarıdaki hata).
- `ld_yardim.koleksiyon / ornek / gizle_kaynak`: koleksiyon örneklemesi (468 sandalye ve 220 kristal sarkıt hafif kaldı).
- `ld_kk.py`: rezerv p99 parlaklığı, kontrast ve en parlak nokta konumu (tipografi hattıyla aynı koordinatlar).

---
## Revizyon (inceleme-8) ve 1080 son plakalar — 2026-12-08
Çıktılar: `son/pixel-v5-01-plaka.png`, `son/pixel-v5-02-plaka.png`, `son/pixel-v5-05-plaka.png` (yazısız, 1080×1350). Ham 16 bit: `son/ham/`, sahneler: `son/sahne/*.blend`. Zincir: Cycles → `post.py` (bloom 0.3, vinyet 0.2, gren 0.012) → `ld_siyah.py` (en koyu %5'in ortalaması #06070C'ye eşlenir). Hepsi 3D görselleştirmedir, gerçek kurulum değil.

**01 (uygulandı):**
- Islak ama ayna olmayan zemin: pürüz 0.25, birikinti yalnız sağ altta (pürüz 0.15).
- 7 hare yerine tek sıyırma spotu: sol üstten 4500 K, soldan sağa gradyan, çıkıntı karolardan uzun gölge.
- Yanık küme 16 hücre ve karedeki en parlak nokta (1080'de x=828, y=375).
- Gerçek kalıp delikleri: Ø30 mm, 9 mm derin, 0,5 m ızgara, yaklaşık 628 örnek. Dikey çizgiler kaldırıldı.
- Kabin yüzü kadife siyah (pürüz 0.7–0.8), derz 1,5 mm.
- **Sapma:** panel 1,8×0,9 yerine 2,0×1,0. Gerekçe: 0,5 m delik ızgarasıyla kafiyeli olsun.
- **Halka ölçümü:** 90–120 px halkada ham mavi kanal arka planın yalnız 1,4×'i, çünkü sıyırma ışığı duvarı zaten aydınlatıyor. Mavi fazlası (B−R) ise halkada +64, arka planda −3. Işık düşüşü ölçülebilir, ama "≥2× mavi" ölçütü ham kanalda karşılanmadı.
- Render: 413 + 487 + 371 sn (160 örnek, 3 parça).

**02 (uygulandı):**
- Kamera 28 mm, 2,2 m yükseklik, ön iki sıra kadraj dışında, f/2.8 ekrana odaklı.
- Tabana inen dalgalı etekler (7 dalga) ve kemerli sırtlı, tutamak boşluklu banket sandalyeler.
- Turuncu dikdörtgenler kaldırıldı, masa başına 2 tealight kondu.
- Pus 0.0035 ve sahne yönünden 3 görünmez şaft ışığı.
- **Avize tamamen kaldırıldı.** Kristal küme hâlinde de üst raya taşıyordu.
- Ekran 70 cm platformda: siyah etek, yan kadife maskeleme, truss silueti. Kove 0.
- **Grafik tasarımcıya:** 02'nin üst rayında #3D8EFF yaklaşık 3.5:1, yani mavi metin kullanılmasın; beyaz uygun. Başlık bölgesinde masa kenarı ışıkları var: beyaz 6.4:1 uygun, mavi 2.0:1 kullanılmasın.
- Render: 4 parça × 128 örnek: 326 + 290 + 343 + 323 sn. KK: en parlak nokta ekran (487,444), siyah #06070D, üst ray #3D8EFF 3.5:1, başlık beyaz 6.2:1.

**05:**
- Maket genişliği yaklaşık %76, sağ kenarda kesit kırpılıyor. Ekran yaklaşık 390 px.
- Patlak kabinler 1,6–4 cm önde, kılavuz çizgileri ince.
- sis=0, masa havuzu ve #0A0B10 fon (siyah noktası #06070C'ye eşlendi).
- Köpük levha sandviçi ve pah, kırık beyaz karton, gri figürler, tel ağaç gövdeleri.
- Render: 155 + 300 sn.

**Kütüphaneye önerilir:** `levha` (köpük sandviç), `delik_geometri` (gerçek kalıp deliği), `ld_siyah.py`, `ortu` / `boru` / `etek` (kumaş ve boru mobilya üreticileri).

**Açık zayıflıklar (son plakalar):**
- 02: platform eteği ve truss silueti 1080'de çok zayıf okunuyor; pus ekran altını yumuşatıyor. Masalar dikdörtgen sınıf düzeninde, ön masalar hâlâ blok hissi veriyor.
- 01: 120 px halkada ham mavi kanal arka planın 1,4×'i (B−R fazlasıyla ölçülebilir, ham ölçütte 2× karşılanmadı).
- 05: maket genişliği yaklaşık %76 (hedef ≥%78), sağ kesit kırpık.

---
## inceleme-9 revizyonu (05, 02) — 2026-12-08
Eski plakalar `son/eski/` altında (`*-inceleme8.png`).

**05**
- Kamera: `aci=20 azimut=25 mesafe=2.2 hx=-0.18 kaydir=0.11`. Seçenek (a) uygulandı: sağ kesit tamamen kadraj dışında, çatı tam kapalı, mavi boşluk kalktı.
- **Sapma:** bakış açısı 28–30° yerine 20°. Bu açı olmadan maket ≥%82 iken başlık ve alt ray rezervleri aynı anda temiz kalmıyordu.
- Taban sola uzatıldı (0,74 m), sokak 3 cm. Maket genişliği yaklaşık %91, ekran yaklaşık 400 px.
- Fasetli ağaç topları kaldırıldı. Yerlerine tel gövde, tel dallar ve displace edilmiş pürüzlü sünger taç (4 ağaç) geldi.
- Boş kabin yuvaları kadife siyah. Patlak kabinlerde modül eki ve doku var (maske açık, ek_gen 3).
- İçerikteki mavi köşe parıltısı 0,5'ten 0,22'ye indi.
- KK:
  - siyah noktası #06070C
  - üst ray p99 %0,2 · başlık p99 %0,4 · alt ray p99 %1,0
  - en parlak nokta ekranda
- Render 108 + 250 sn (192 örnek).
- Kırpımlar: `son/kirpim/kirpim-05-*.png`, `telefon-05-390.png`.

**02**
- Kamera 3,6 m ileri (y −13,9), 1,8 m yükseklik, odak ekranda.
- **f/2.0 yerine f/1.4:** 28 mm f/2'de 1,3–2 m'deki mum bokeh'i hesapla yalnız 5–10 px çıkıyor, Ø25–40 px optik olarak mümkün değil.
  - f/1.4'te ön sıra siluet hâline geliyor; mum diskleri 1080'de yaklaşık 15 px.
  - Ø25–40 px için 35–50 mm ya da kameraya <1 m mesafede bir ön plan gerekir. Karar müdürün.
- En yakın sıra ekran takviyesinden ve şaftlardan hariç tutuldu (light linking). Masa başına 3 tealight.
- Örtü sheen 1,0'dan 0,35'e indi (ekranı ayna gibi yansıtmıyor).
- Takviye ışığı neredeyse nötr. Şaftlar ekran bölgesinin renginde: mavi / camgöbeği / mor.
- İçerik dalgası %64 camgöbeği + mor (ton ölçümü).
- Sahne:
  - Platform 80 cm, önünde 4 m boş pist (platform sandalyelerin üstünden okunuyor).
  - Platformda alüminyum burun profili ve sönük `#3D8EFF` basamak ışığı şeridi.
  - Truss'a üstten 3 kontur spotu.
- Pus 0,0028.
- 540 KK:
  - en parlak nokta ekranda · siyah #06070D
  - üst ray p99 %3,5 (#3D8EFF 3,8:1)
  - başlık p99 %22 (beyaz 3,9:1; masa uçları). **Başlıkta mavi kullanılmasın.**
- **Hâlâ zayıf:** salon tonu camgöbeği ağırlıklı. Truss yalnız pus içindeki 3 ışık noktası olarak okunuyor, boru detayı seçilmiyor.

**02 son (1080)**
- Render: 4 parça × 144 örnek. İlk turun 1080 kontrolünde iki sorun çıktı:
  - Mum alevi ekrandan parlaktı.
  - Başlığın 2. satırında kontrast 2,1:1 kaldı.
- Düzeltmeler (yalnız alt parçalar yeniden alındı, 2×415 + 389 sn):
  - Alev gücü 9.
  - Şaftlar hiçbir masa ve sandalyeye düşmüyor.
  - Takviye ışığı en yakın 3 sırayı aydınlatmıyor.
  - Örtü rengi #2E2F34.
- KK:
  - en parlak nokta ekranda · siyah #06080D
  - başlık p99 %2,7, #3D8EFF 4,2:1
  - final uret.py: 02-A TEMİZ (baslik2 5,16:1), seri TEMİZ
- Kove kodu düzeltildi (`serit_yonu`): 28 m'lik şerit artık düşeye dönmüyor. Düzeltme sahne_reels.py'de de yapıldı.

---
## inceleme-12 revizyonu (05, 02) — 2026-12-08
Eski plakalar, hamlar, finaller, karşılaştırma/telefon/qa ve kırpımlar `son/eski/` altında (`*-inceleme12*`). 03 finali ve plakası `*-seridisi` adıyla arşivde. Görseller 3D görselleştirmedir.

**05 (PX-04)** — `sahne_05_maket.py`, yeni parametreler `patlak=0 bakis_y=760`
- Sağ üstteki patlatılmış kabin bloğu ve kılavuz çizgileri **tamamen kaldırıldı** (`patlak=0`; ekran 12×7 tam). `patlak=1` eski hâli verir.
- Bakış çizgileri ekranın alt kenarında biter: uç noktası alt kenar boyunca, kamerada y ≤ 760 olan ve figüre yakın noktadan seçilir (betik kamera projeksiyonuyla hesaplar ve yazdırır). Ölçülen uçlar: (768, 760) ve (704, 750). Çizgiler ekran yüzüne girmiyor.
- Komut: `$PY sahne_05_maket.py -- x=1080 y=1350 ornek=192 isik=A aci=20 azimut=25 mesafe=2.2 hx=-0.18 kaydir=0.11 patlak=0 cikti=../../son/ham/pixel-v5-05-ham16.png blend=../../son/sahne/sahne_05_maket.blend`. Render: tek parça, **209 sn**.

**02 (PX-02)** — `sahne_02_salon.py`. **Reels salonu (P3–P4) bu değerleri aynen almalı:**
| Parametre | Eski | Yeni | Neden |
|---|---|---|---|
| `dolgu` / `dolgu_k` | yok | 320 W / 5000 K | Salonun arka tavanından sahneye doğru nötr dolgu (18×3 m alan ışığı, yayılma 90°). En yakın 3 sıra ve etek bu ışıktan hariç |
| `saft_renk` | mavi/camgöbeği/mor | #D6DCE4 (nötr) | Pus nötr, renk yalnız ekrandan |
| `saft` | 90 | 30 | Ekranın alt kenarında gri perde olmasın |
| `sis` / `pus_aniz` / `pus_on` | 0.0028 / 0.55 / tüm salon | 0.0028 / 0.22 / y ≤ −5 m | Pus yalnız seyirci alanında. Düşük anizotropi ekrana bakarken oluşan peçeyi kaldırır, etek siyah okunur |
| `hali_b` | #34475E | #4A4B4F | Halı nötr gri |
| `plat_gen` / `plat_on` | 12 m / −2,6 m | 9,2 m / −1,5 m | Platform ekran genişliğinde |
| `kenar` / `kenar_renk` | 3 / #3D8EFF (kesikli) | 8 / #DCE6F5 | Eteğin önünde kesintisiz sahne kenarı ışığı. Yalnız kameraya görünür, eteği yıkamaz |
| etek malzemesi | kadife #08080A, sheen 0,5 | `etek_kadife` #040405, sheen 0 | Bütün ışıklardan hariç (bayrak karşılığı) |
| `truss_yan` / `truss_kontur` / `kontur` | yalnız kiriş, mat siyah / – / 400 | goal post: iki 40 cm kule + kiriş, alüminyum / 450 W ×6 / 300 W ×3 | Kulelere arka-yandan 3'er kontur, kirişe önden-üstten 3 dar kontur. Kiriş 0,3 m indirildi (TZ +0,6) |
| `votive` / `votive_em` / `mum_isik` | tealight, alev 9 | buzlu kehribar votive Ø6×7 cm, 0,7 / 1,2 W, 1900 K | Masa başına 6 votive, sandalye sırtları arasında |
| `on_sira` / `on_kaydir` | 6 sıra | 5 sıra, en yakın sıra 0,5 m öne | Votive dizisi başlık bandının (y 852–1052) altına düşer |
- Komut: `$PY sahne_02_salon.py -- x=1080 y=1350 ornek=144 cikti=../../son/ham/pixel-v5-02-ham16.png blend=../../son/sahne/sahne_02_salon.blend`. Eski betik: `sahne_02_salon.py` git geçmişinde.

## 02-K: müşteri revizyonu (konser alanı) · 2026-12-08
Müşteri: "konser alanı vs belli değil". Gala salonu (masa, votive) kaldırıldı; `sahne_02_salon.py` artık varsayılan `konser=1` (`konser=0` eski salonu verir; eski betik `son/eski/sahne_02_salon-musteri1.py`). Kalabalık, sanatçı ve moving-head ayrı modülde: `sahne/konser_kalabalik.py`. Eski plaka, final, ham, blend, telefon/karşılaştırma ve qa `son/eski/*-musteri1*`. 3D görselleştirmedir, kişiler soyut silüettir.

**Reels salonu (P3–P4) bu değerleri almalı** (inceleme-12 tablosunun yerine geçer):
| Parametre | inceleme-12 | 02-K | Neden |
|---|---|---|---|
| salon | 26 × 7 m, ceviz/taş duvar, halı | 26 × 9,5 m kara kutu (duvar #0A0A0C, tavan #060607, zemin #141416), aplik/kove 0 | Konser salonu |
| LED duvar | 18×10 kabin, 0,5 m (9×5 m) | 18×10 kabin, 0,6 m (10,8×6 m) | Dev ekran |
| `PLATFORM` / `plat_gen` / `plat_on` | 0,8 / 9,2 / −1,5 | 1,2 / 13 / −2,0 | Yükseltilmiş konser sahnesi |
| masa/sandalye/votive | 5 sıra | yok (`on_sira=-2`, `mum=0`) | Ayakta seyirci |
| kalabalık | — | ~740 kişi, y −4,0 → kamera+1,8 m, ~3,3 kişi/m², 5 şablon (kollar aşağı ×2, kalkık el, V, telefon), ölçek 0,9–1,07, dönüş ±18° | Telefon/el projeksiyonla başlık ve alt ray rezervinden süzülür |
| kişi malzemesi | — | #070709, pürüz 0,5, sheen 1,0 (`kisi_sheen`) | Ekran ışığıyla kontur |
| sanatçı | — | 1 silüet, x −1,6, sahne y −1,3, mikrofon sehpası (`sanatci=1`) | |
| moving-head | — | 6 gövde truss altında x ±1,6 / ±3,2 / ±4,8; camgöbeği #22D3EE / mor #8457EA / sıcak #FFB36B; 6°, 120 kW (dış 0,8×), hedef (±(2,4·x+1,2), kamera+7, 1,9); yalnız pusta görünür (kalabalık ve etek ışıktan hariç) | Huzme, kalabalıkta patlama yok |
| `takviye` / `takviye_doy` | 130 / 0,25 | 500 / 0,55 | Ekran ışığı camgöbeği-mor taşır, silüetleri konturlar |
| `saft` / `saft_renk` | 30 / #D6DCE4 | 45 / ekran renkleri (mavi, camgöbeği, mor) | |
| `dolgu` | 320 W | 0 | Silüet kalsın |
| `sis` / `pus_on` / `pus_aniz` | 0,0028 / −5 / 0,22 | 0,0024 / −1,0 / 0,35 | Huzmeler sahne önünden başlasın |
| kamera | 28 mm, y −13,9, z 1,8, ust_tan 0,54, f/1,4 | 28 mm, y −14,5, z 3,0 (FOH yükseltisi), ust_tan 0,50, f/2,0 | Seyircinin arkasından, kalabalık alt üçte birde |
- Komut: `$PY sahne_02_salon.py -- x=1080 y=1350 ornek=128 cikti=../../son/ham/pixel-v5-02-ham16.png blend=../../son/sahne/sahne_02_salon.blend` → `post.py --bloom 0.3 --vinyet 0.2 --gren 0.012` → `ld_siyah.py`.
- Önizleme: 540×675 / 32 örnek 41 sn (`deneme/02k/t3.png`, 390 px karşılaştırma `deneme/02k/t3_kars.png`).
- Son render 1080×1350 / 128 örnek: 599,6 sn (tek parça). qa.json 02-A TEMİZ (başlık 2. satır 6,10:1), seri TEMİZ.
