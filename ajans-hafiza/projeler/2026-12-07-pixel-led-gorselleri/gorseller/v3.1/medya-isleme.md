# Medya işleme kaydı — PiXeL v3.1 · 2026-12-07

Kaynak klasör: `ajans-hafiza/markalar/pixel/medya/`. Betikler: `gorseller/v3.1/kaynak/ekran_icerik.py`, `medya_isle.py`.
Koordinatlar kaynak piksel cinsinden: (x0, y0, x1, y1). Dörtgenler TL, TR, BR, BL sırasında.
Ölçümler `kaynak/foto/medya_olcum.json` dosyasında. Renk filtresi uygulanmadı. Ekranlar yerinde ve kendi boyutunda bırakıldı.
Montajlı karelerde (02, 03, 05) görselin altında "Ekran içerikleri temsilîdir." beyanı var.

## Ekran içerikleri (ekran_icerik.py)
| Dosya | Kaynak | İşlem |
|---|---|---|
| `ekran-tanitim-duz.png` | `video/pixel-tanitim.mov` 1,375 sn, 720×1280 | Müşterinin kendi "Bu Ekranı Kiralayabilir veya Reklam Verebilirsiniz!" ekranı, neredeyse cepheden çekilmiş. Dörtgen (150,516) (552.5,514) (552.5,747.5) (150,750), perspektif düzeltilip 1280×720'ye yumuşak büyütüldü (kaynak ekran yaklaşık 402×234 px) |
| `ekran-sahne.png` | yukarıdaki dosya | 2:1 sahne duvarı için yanlar içeriğin kendi kenar sütunlarıyla (koyu lacivert) 1440×720'ye uzatıldı, ek kısım 6 px yumuşatıldı |
| `ekran-kafe.png` | müşterinin ekran dili + tanıtım videosundaki kendi cümlesi | "Birlikte izleme deneyimi." ve hapın içinde "BÜYÜK EKRAN". Mavi zemin, camgöbeği parlayan çerçeve, noktalı ışık. Logo SVG koyu plaka üstünde (X'in maviye karışmaması için). Yalnız kılavuz renkleri kullanıldı |
| `ekran-showroom.png` | aynı yöntem | "İçerikleriniz ön planda." ve hapın içinde "TANITIM • DUYURU". Sol altta mor ışık var, kafe içeriğinden ayrışıyor |

## Kareler
### 01 · Ekranda reklam: `01-tanitim.jpg`
- Kaynak: `pixel-tanitim.mov` 25,0 sn (720×1280). Kırpım (100,352,620,904): yalnız iç çekim alanı, müşterinin slayt çerçevesi dışarıda.
- Müdahale yok. Ekran içeriği müşterinin kendi içeriği.

### 02 · Etkinlik kiralama: `02-sahne.jpg` (montajlı)
- Kaynak: `foto/sahne-led-duvar.jpg` (2016×1512). Kırpım (985,300,1735,1180): tavan ışıkları, ekran ve ilk masa sıraları kadrajda; x≈650'deki kişi dışarıda.
- Kürsü paneli (HZPC logosu ve tarih) (1008,752,1054,826): panelin kendi mavi zeminiyle Coons dolgusu, 4 px kenar.
- Ekran dörtgeni (1065,584) (1648,548) (1647,850) (1065,823). İçerik `ekran-sahne.png`.
  Ön plan maskesi: y>790 bölgesinde mavi olmayan pikseller (sandalye, şişe, masa) korundu.
- Parlaklık: orijinal ekran 64,2, yeni 64,2 (gama 0,635, fark %0). Gren σ 3,04, içerik 1,0 px Gauss ile yumuşatıldı.
  Kenarda 3 px parlama, çevreye mavi ışık sızması (r=70 px, %10): ilk masa sıralarına yumuşak mavi ışık düşüyor.

### 03 · İşletmelere satış: `03-kafe.jpg` (montajlı)
- Kaynak: `video/img-1435.mov` 8,75 sn (1080×1920, tam çözünürlük, kişi yok). Kırpım (20,620,1060,1600). Görselde object-position %18 ile ekran bütünüyle görünüyor.
- Ekran dörtgeni (99,868) (833,835) (836,1351) (107,1273). Maç yayını (S Sport, skor, #ElClasico) tamamen `ekran-kafe.png` ile değiştirildi.
  Masa kenarı (y 1340–1360, x 600–840, koyu pikseller) korundu.
- Yeşil yansıma nötrleme: y>1250 bölgesinde (40 px yumuşak maske, ekran hariç) yeşilin (R+B)/2'yi aşan kısmı %60 azaltıldı.
  Bu masa, zemin ve sandalyede yaklaşık −%20 yeşile denk geliyor. Üstüne yeni içerikten mavi ışık sızması eklendi (r=70 px, %16).
- Parlaklık: orijinal ekran 198,0, yeni 154,5 (gama 2,5 sınırında, **fark −%22**). Orijinal yayın aşırı pozlanmıştı.
  Daha fazla açmak içeriği beyaza boğuyordu, bu yüzden sınırda bırakıldı. Gren σ 2,91.

### 04 · Sahadan işler: `04-totem-1.jpg`, `04-totem-2.jpg`
- `foto/totem-hosgeldiniz.jpg`, kırpım (349,380,739,1300). Dolgu (Coons, ekranın kendi zemininden degrade, 6 px kenar, gren 1,6):
  HZPC logosu (468,556,622,644); etkinlik adı ve tarih/yer (438,838,652,962). "Etkinliğimize HOŞ GELDİNİZ" genel ifade olduğu için duruyor.
- `foto/totem-kapi-kamera.jpg`, kırpım (1030,340,1420,1260). Kişiler ve kameraman kadraj dışında. Dikey dolgu (yalnız üst/alt kenardan, beyaz zemin):
  logo ve "Tohumculuk A.Ş." (1140,462,1292,582); "Ortaklık ve Yeni Şirket Lansmanı" (1140,656,1292,712); tarih/gün/otel/şehir (1140,726,1292,830).
  Duvardaki küçük ekran (1058,428,1114,562) için Coons dolgusu.
- `totem-kirmizi-fuaye.jpg` ("ALTIN DÖRTLÜ" ve ürün kartı) v3.1'de kullanılmadı. Yan sütundaki 72 px kod için ızgara 2 totemle sınırlandı.
  Bunun ikinci bir yararı da üçüncü tarafın ürün adının seriden tamamen çıkmış olması.
  `dolgu()` fonksiyonu bu kareye de hazır: (782,345,992,1110) bölgesi kırmızı zeminle doldurulabilir.
- Bulanıklaştırma yok, hepsi düz veya degrade ekran dolgusu.

### 05 · Süreç: `05-showroom.jpg` (montajlı)
- Kaynak: `video/video-1.mp4` 4,5 sn (1080×1920). Kırpım (70,420,1010,1720).
- Ekran dörtgeni (145,579) (974,590) (960,1062) (163,1106). Fabrika videosu (üçüncü taraf ürün) `ekran-showroom.png` ile değiştirildi.
- Ön plan: masa çokgeni (341,988)…(346,1120). Çekirdek her zaman korundu; ±22 px bantta renk kuralı uygulandı (ahşap: r−b>40, r>g; koyu: lum<60).
  Sandalyeler (995–1200, 100–345) için de lum<60.
- Parlaklık: orijinal ekran 124,3, yeni 124,3 (gama 1,71, fark %0). Gren σ 0,27 (video sıkıştırması nedeniyle düşük). Parlama 3 px, sızma r=60 px, %14.
- Laptop ekranı (çokgen (566,980) (640,1004) (606,1112) (530,1088)), su şişesi etiketi (643,1060,684,1106) ve karton bardak (572,1102,613,1150): 20 px Gauss.

## Müdür düzeltmesi (inceleme-5, 2026-12-07)
- `ekran_icerik.py` slayt başlığı `line-height` 1,02 → 1,16. 05'te "İçerikleriniz" içindeki Ç'nin çengeli alt satırdaki "ön"ün noktalarına değiyordu ve "ö" bozuk okunuyordu.
  Bütün zincir yeniden çalıştırıldı (RNG tohumu 38). 01 piksel piksel aynı kaldı; 02 ve 04'te yalnız gren farkı var (en fazla 19/255). 03'ün parlaklık farkı şimdi −%21,8.
