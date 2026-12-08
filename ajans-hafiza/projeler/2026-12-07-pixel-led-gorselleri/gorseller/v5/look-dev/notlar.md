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
