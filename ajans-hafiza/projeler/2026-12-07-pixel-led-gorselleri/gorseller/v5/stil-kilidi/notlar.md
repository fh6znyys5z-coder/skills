# v5 stil kilidi — 03 ve 04 · revizyon 2 (inceleme-7) · 3d-hareket-tasarimcisi · 2026-12-08

**Fark testi: GEÇTİ (koşullu: müdür kapısı 1 yeniden).** 1) Hazır araç + müşteri fotoğrafı bunları
vermez: 03'te ölçekli malzeme sırası, R/G/B üçlüsü seçilen SMD modül ve mesafeyle kurulan camgöbeği→sıcak
düşüşü; 04'te mavi saat + ilk güneş, zemine düşen ekran havuzu tasarlanmış ışıktır. 2) Yazısız fikir:
03'te modülün ışığı sıradaki dört malzemenin beşincisi gibi taşları boyar; 04'te boş fuayede yanık tek
nesne totem, misafirden önce selam veriyor. 3) Portföy: ışık ve set seviyesi geçer. **Zayıf nokta
(dürüst):** taranmış doku kullanılamadı (aşağıda), prosedürel traverten ve meşe 2× kırpımda "iyi CG"
seviyesinde, "tarama" seviyesinde değil. Ceviz damarı rezerv sınırı (≤ %15) yüzünden çok zor seçiliyor.

## Teslim (revizyon 2)
| Dosya | İçerik |
|---|---|
| `pixel-v5-03-plaka.png` · `pixel-v5-04-plaka.png` | 1080×1350 son plakalar (yazısız). Post: bloom 0.3, vinyet 0.20 / 0.22, gren 0.012, siyah tabanı #06070C |
| `ham/pixel-v5-0N-ham16.png` | Post öncesi 16 bit |
| `kirpim/kirpim-03-{numune,modul,kenar}.png` · `kirpim/kirpim-04-{panel,ekran,taban}.png` | 2× kırpımlar (son plakadan) |
| `maket/maket-03-A.png` · `maket/maket-04-A.png` | Tipografi maketi A. `uret.py` geçici bir kopyada çalıştırıldı, proje `tipografi/` klasörüne dokunulmadı. Öz-denetim: ikisi de TEMİZ |
| `sahne/sahne_03_isik_malzeme.py` · `sahne/sahne_04_ilk_selam.py` (+ `.blend`) | Betik kanoniktir, baştan çalışınca aynı kare çıkar (.blend son ayarla kaydedildi, kenarlık bölgesi açık kalmış olabilir) |
| `icerik/modul-smd-24.png` (+ `.txt`) · `icerik/totem-hosgeldiniz.html/.png` | Modül piksel haritası; totem içeriği (DIGITAL DISPLAY NETWORK satırı çıkarıldı, logo + HOŞ GELDİNİZ kaldı) |

Yeniden üretim (her çağrı ayrı süreç, <10 dk):
```
cd sahne; PY=/home/user/skills/.venv-blender/bin/python
for b in 0.62,1 0.46,0.62 0.3,0.46 0,0.3; do $PY sahne_03_isik_malzeme.py -- x=1080 y=1350 ornek=160 bolge=0,1,$b cikti=/tmp/03_$b.png; done
convert /tmp/03_0.62,1.png /tmp/03_0.46,0.62.png /tmp/03_0.3,0.46.png /tmp/03_0,0.3.png -append ../ham/pixel-v5-03-ham16.png
python3 <cgi-render>/scripts/post.py ../ham/pixel-v5-03-ham16.png ../pixel-v5-03-plaka.png --bloom 0.3 --vinyet 0.2 --gren 0.012 --siyah "#06070C"
# 04: bantlar 0.8,1 · 0.6,0.8 · 0.4,0.6 · 0.2,0.4 · 0,0.2; ornek=128; post --vinyet 0.22
```

## Ölçümler (son plakalar; sRGB → doğrusal parlaklık, rezervde p99)
| | Başlık rezervi | Beyaz | Mavi #1F7BFF | Rezerv p99 | Alt ray |
|---|---|---|---|---|---|
| 03 | x48–719 y196–496 | 17.4:1 | **4.41:1** (hedef ≥4) | %12 (ort. %0.8) | beyaz 17.9:1 |
| 04 | x48–656 y395–695 | 18.0:1 | **4.58:1** (hedef ≥4.5) | %12 (ort. %6) | beyaz 10.1:1 (zemin, sakin) |
`uret.py` kendi ölçümü (gerçek yazı pikselleri): 03 baslik2 5.6:1, 04 baslik2 5.68:1. En koyu nokta (p1) #06070C.

## Render süreleri (ölçüldü; CPU başka tasarımcıyla paylaşıldı, yük ortalaması 6–10)
| İş | Süre |
|---|---|
| 03 son 1080×1350 / 160 örnek, 4 bant | 162 + 70 + 136 + 240 sn = **10,1 dk** |
| 04 son 1080×1350 / 128 örnek, 5 bant | 73 + 141 + 89 + 114 + 244 sn = **11,0 dk** |
| Kaba deneme 540×675 / 32–48 örnek | 03 ≈ 45–70 sn · 04 ≈ 80–110 sn |
| Bölge kırpımı (numune şeridi) 1080 / 48 örnek | 13–90 sn |

## Kararlar ve sapmalar
**03**
- Set: koyu honlu taş plinth (3 mm pah), dört numune 20×20×2 cm, traverten · meşe · mermer · bazalt,
  tek sıra, 2,5 cm kademeli, her biri yüzeyinin tamamını gösteriyor. Alüminyum çubuk kalktı. Pah 1 mm,
  temas gölgesi gerçek geometriden.
- **Sapma:** modül sıranın içinde değil, sıranın sağ ucunun 25 cm arkasında (bazaltın arkası). Tek
  çizgide beşinci eleman olunca kadraj 1,3 m'ye açılıyor, numuneler ~170 px'e iniyordu. Arkada durunca
  numuneler ~200 px kalıyor ve modül ışığı numunelere önden-yukarıdan iniyor (fizik aynı: 45° yaslı).
- Kamera 100 mm, 21°, f/5.6, odak modülün ön-alt kenarında (betikte modülün dünya koordinatından).
- SMD modül: 24×24 LED, kesintisiz eşit adımlı ızgara; marka deseni içerikte (4×4 hücre, köşeleri sönük
  5×5 LED + 1 LED sönük aralık). LED başına R/G/B üçlüsü 2× kırpımda seçiliyor; kapalı alan kadife maske
  (pürüz 0.72), 3,5 mm alüminyum çerçeve, 18 mm gövde, köşe vidaları. LED sayısı yalnız modelleme
  kararıdır (üçlünün 1080'de çözülebilmesi için), ürün özelliği olarak hiçbir metne yazılmaz.
- Işık: modül takviyesi marka camgöbeği #22C6E6, pusu aydınlatmaz (ekran önünde sis perdesi yok);
  sıcak 3100 K sıyırma ışığı soldan, plinthe kaşeli; ince kontur; duvarda sönük camgöbeği sekme; pus 0.0025.
  Sonuç: bazalt ve mermer camgöbeği, meşe ve traverten sıcak, plinth üstünde sağdan sola düşüş.
- Duvar: koyu perdah sıva (mala izi + kum gren), rezervde p99 %12.

**04**
- Sol duvar ceviz dikey paneller (60 cm, 25 mm gerçek gölge derzi, panel başına desen kayması); kapı
  kasasından paneli yalayan sönük soğuk sızma (5 W). Zemin 60×120 bej honlu taş karo, 3 mm derz, karo
  başına ton farkı, pürüz 0.55. Kapı: 80×100 mm kasa profili, kanat çıtaları, ince cam (yansıma açık).
  Dışarıda odak dışı ağaç siluetleri ve alçak bina (sıcak pencereler) + korkuluk.
- Totem `led_totem_pro`: 9 mm alüminyum çerçeve, 50 mm kasa (yan profil), modül ekleri 4×12 (çok hafif),
  modül başına ±%4 kalibrasyon farkı, pahlı ayak + vidalar, teker frenleri, platform vidaları.
- Ekran havuzu: ekranın alt yarısından öne-aşağı görünmez kaynak (25 W, mavi-mor), totem önünde ~1–1,5 m'de
  söner ve güneş lekesine karışıyor.
- **Sapma:** pus 0.009 → 0.0035 (seri kuralı 0.0025–0.0035). Güneş huzmesi artık daha az görünür.

## Taranmış doku (not 2) — uygulanamadı
`api.polyhaven.com` ve `ambientcg.com` bu ortamın ağ politikasıyla engelli (proxy 403). Kurallar gereği
engel aşılmadı. Bunun yerine `cgi-render` v2 prosedürel malzemeleri yazıldı (çok ölçekli gürültü, alan
bükme, Wave damar modeli, Voronoi gözenekler, pürüz haritaları, gerçek tümsek). `assets/README.md` lisans
tablosu ve `mat_pbr_doku()` hazır: ağ izni olan bir ortamda CC0 setler konunca malzemeler tek satırla
değiştirilebilir. Önerim: kapı 1'den önce bu ortam için polyhaven/ambientcg izni istenmesi; 03'ün
"tarama" seviyesine çıkması için en etkili adım bu.

---

# Arşiv: v1 (ilk stil kilidi teslimi)

# v5 stil kilidi — 03 ve 04 · 3d-hareket-tasarimcisi · 2026-12-08

**Fark testi: GEÇTİ (koşullu: müdür kapısı 1).** İki kare de sıfırdan kurulmuş, ışıklandırılmış Cycles
render'ı. Müşteri fotoğrafı hiçbir karede piksel olarak yok, yalnız oran, malzeme ve mekân bilgisi
için kullanıldı. 1) Hazır yapay zekâ/şablon aracı + müşteri fotoğrafı bu kareleri vermez: 03'teki
gerçek SMD ızgarası, malzemeye düşen modül ışığı ve 04'teki mavi saat ve ilk güneş kurgusu tasarlanmış
ışıktır. 2) Yazı silinince fikir kalıyor mu? 03: koyu taş, meşe, traverten ve mermer numunelerinin
arasında bir LED modülü duruyor ve modülün ışığı diğer numunelerin üstüne düşüyor, yani ışık burada da
bir numune. 04: boş, karanlık fuayede tek açık nesne totem; kapıdan ilk güneş giriyor, ekran misafirden
önce yanmış. 3) Portföy testi: 04 güçlü. 03 iyi ama numune dokuları 2× kırpımda hâlâ "iyi CG"
seviyesinde, "fotoğraf" seviyesine ulaşmıyor (aşağıda, zayıflıklar).

## Teslim edilenler (yazısız plakalar)
| Dosya | İçerik |
|---|---|
| `pixel-v5-03-plaka.png` | 1080×1350, 8 bit, son plaka (post: bloom 0.3, vinyet 0.18, gren 0.012) |
| `pixel-v5-04-plaka.png` | 1080×1350, 8 bit, son plaka (post: bloom 0.3, vinyet 0.22, gren 0.012) |
| `ham/pixel-v5-0N-ham16.png` | Post öncesi 16 bit render |
| `look-dev.png` | Karşılaştırma: 03 A/B/C + son, 04 A/B/C + son (varyantlar 540×675, 64 örnek) |
| `deneme/` | Look-dev varyantları (03 varyantları eski malzeme sürümüyle üretildi, ışık kararı içindir) |
| `sahne/sahne_03_isik_malzeme.py` · `.blend` | 03 sahnesi. Baştan çalıştırınca aynı kare çıkar |
| `sahne/sahne_04_ilk_selam.py` · `.blend` | 04 sahnesi (`safak=0/1/2` varyantları) |
| `icerik/*.html → *.png` | Ekran içerikleri, marka kılavuzuna göre HTML→PNG |

Tipografi hattı için `--arka-plan` olarak bu klasör verilebilir. Burada adında `03`/`04` geçen yalnız
iki plaka var. `ham/` ve `deneme/` alt klasör olduğu için hatta girmez.

Yeniden üretmek için (her parça ayrı süreçte, 10 dk sınırının altında):
```
cd sahne
PY=/home/user/skills/.venv-blender/bin/python
$PY sahne_03_isik_malzeme.py -- x=1080 y=1350 ornek=192 bolge=0,1,0.5,1 cikti=../ham/03_ust.png
$PY sahne_03_isik_malzeme.py -- x=1080 y=1350 ornek=192 bolge=0,1,0,0.5 cikti=../ham/03_alt.png
convert ../ham/03_ust.png ../ham/03_alt.png -append ../ham/pixel-v5-03-ham16.png
python3 <skill>/scripts/post.py ../ham/pixel-v5-03-ham16.png ../pixel-v5-03-plaka.png --bloom 0.3
# 04: aynı, ornek=160, post --vinyet 0.22
```

## Render süreleri (ölçüldü, CPU 4 çekirdek)
| İş | Süre |
|---|---|
| Kaba deneme 432×540 / 32 örnek | 03 ≈ 10 sn · 04 ≈ 20 sn |
| Look-dev 540×675 / 64 örnek | 03 ≈ 30 sn (puslu 48 sn) · 04 ≈ 60 sn |
| **03 son**, 1080×1350 / 192 örnek, iki yarı | 164 + 180 sn = **5,7 dk** |
| **04 son**, 1080×1350 / 160 örnek, iki yarı | 218 + 233 sn = **7,5 dk** |
| Seri tahmini (5 plaka) | ≈ 35–45 dk |
Not: Ortam bir kez yeniden başladı (bir test süreci 137 ile öldü). Dosya kaybı yok.

## Kararlar
**Ortak (seri dili):** AgX Medium High Contrast. Palet gece laciverti/siyah ve ekran emisyonu
(camgöbeği/mavi). Sıcak ışık yalnız kontrast için kullanıldı (03'te 4300 K tepe ışığı, 04'te 2600 K ilk
güneş). Ekran ışığı her karede çevreye düşüyor. Hafif hacimsel pus var. Fotoğrafik bitiş `post.py`
ile yapıldı. Bu ailenin 01, 02 ve 05'e taşınması önerilir.

**03 · "Işık da bir / malzemedir."**
- Kamera 85 mm, f/5.6, ~25° yukarıdan. Planın önerdiği "plinth hizasında 3/4, f/2.8" denendi ve
  reddedildi: hizadan bakınca numuneler aynı tabanda dizilmiş kutulara dönüşüyor (plastik risk).
  f/2.8'de numune dokuları okunmuyor.
- Malzeme panosu: koyu taş zemin üstünde üst üste yatan traverten, mermer ve meşe, bazalt karo ve
  fırçalanmış alüminyum çubuk. LED modülü 45° geriye yaslı. Dik durduğunda ışığı yatay numunelere
  ulaşmıyordu (fizik, Read ile doğrulandı).
- **Planın dışına çıktığım nokta:** plan, modülde logonun bir parçasını istiyordu. Logo yeniden
  renklendirilemediği için modül camgöbeği ışık yayamıyordu. Bu yüzden modülde marka kılavuzunun
  kendi deseni var (`#20C8E2` / `#1D75F2` / `#8457EA` / sönük `#131A2B`). Her marka hücresi 6×6
  gerçek LED'den oluşuyor, yani markanın yuvarlatılmış karesi fiziksel pikselle yapılmış. Logo
  grafik tasarımcının katmanında.
- Işık kurgusu: modül (emisyon 1.6) + görünmez ekran takviyesi 40 W (yalnız çevreye düşen ışık) +
  sönük sıcak tepe ışığı + kontur + fon halesi + pus 0.0035. A (tepe ışığı ağırlıklı), B (yalnız
  modül) ve C (yoğun pus) varyantları karşılaştırıldı. Seçilen, A'ya hafif pus eklenmiş hâli: ışık
  havada görünür hâle gelince başlıktaki fikir görüntüye geçiyor.

**04 · "İlk selamı / ekran verir."**
- Kamera 50 mm, 0,85 m, yatay (dikeyler düz), f/4. Totem sağ üçte birde ve kapıya karşı siluet olarak
  duruyor. Ceviz panelli sol duvar başlık için koyu ve sakin bırakıldı.
- Üç varyant denendi: A sabah güneşi (bej-sıcak; marka paletinden uzak, terrazzo gibi zemin
  gürültüsü), B güneşsiz mavi saat (sakin ama sıcak kontrast yok), **C mavi saat ve ufuktan ilk sıcak
  güneş (seçildi)**. C'de güneş totemin altına düşüyor ve totemin gölgesi kameraya doğru uzanıyor.
  Fikir: "misafirden önce orada".
- **Planın dışına çıktığım noktalar:** (1) "Sabah ışığı" yerine şafak/ilk güneş kullandım: hem marka
  paletini hem sıcak kontur isteğini birlikte karşılıyor. (2) Totem kapıya değil, içeriye ve
  kameraya ~40° dönük. Kapıya dönük olsaydı ekran görünmezdi. Kapıdan gelen ışık totemin arkasından
  kontur ve siluet veriyor.
- Zemin cilalı değil, honlanmış taş (pürüz 0.55). 0.4'te kapı ve ekran yansıması alt rayda beyaz
  metin kontrastını 3.7:1'e düşürüyordu.
- Ekran içeriği: marka logosu SVG'si, `DIGITAL DISPLAY NETWORK`, "HOŞ / GELDİNİZ" (Poppins Bold,
  `#3D8EFF` vurgu) ve marka deseni. Etkinlik adı, tarih ve üçüncü taraf logosu yok.

## Tipografi rezervi kontrolü (grafik tasarımcının koordinatları, Read ile bindirildi)
Ölçüt: bölgenin en parlak %1'ine karşı en kötü durum kontrastı.
| Kare / bölge | Beyaz metin | `#3D8EFF` |
|---|---|---|
| 03 üst ray / başlık (x48–719, y196–496) / alt ray | 16.6 / **10.6** / 19.8 :1 | 5.2 / **3.3** / 6.1 :1 |
| 04 üst ray / başlık (x48–656, y395–695) / alt ray | 19.1 / **14.5** / 10.5 :1 | 5.9 / **4.5** / 3.2 :1 |
- Totem tabanı y < 1000'de, alt raya girmiyor. En parlak nokta (ekran) iki karede de başlık
  rezervinin dışında.
- 03 başlık bölgesinde mavi vurgu satırı 3.3:1. Büyük başlık için (≥3:1) yeterli ama pay az; pus ve
  fon halesi bu bölgeyi aydınlatıyor. Grafik tasarımcı isterse pus 0.0025'e çekilir (≈4:1).

## Referans çözümlemesi (kısa; model içindir, ürün özelliği değildir)
| Referans | Ne alındı | Yöntem |
|---|---|---|
| `totem-hosgeldiniz.jpg`, `totem-kirmizi-fuaye.jpg` | Ekran oranı ≈ 1:3 (ölçülen 230×735 px ve 255×795 px; perspektif payıyla 1:3.1–3.2) | Piksel oranı |
| `totem-kirmizi-fuaye.jpg`, `totem-kapi-kamera.jpg` | Toplam yükseklik ≈ 2,0–2,1 m. Ekranın alt kenarı yerden ≈ 15 cm yukarıda. Alçak siyah platform ekrandan geniş, 4 döner teker | Aynı derinlikteki insan boyu (~1,75 m) ve kapı (~2,1 m) ile oran |
| Fotoğraflar (fuaye) | Bej honlanmış taş zemin (büyük karolar), koyu ceviz dikey paneller, açık taş kaplama, cam kapı ve dışta korkuluk | Gözlem |
| — | LED piksel sayıları (totem 256×768, modül 64×64 / 25 cm) | **Varsayım**, yalnız görsel yoğunluk için. Hiçbir metinde kullanılmaz |
Kişiler, üçüncü taraf logoları ve etkinlik bilgisi sahneye taşınmadı.

## Açık zayıflıklar (dürüst)
1. **03 numune dokuları:** Mermer damarı ve traverten gözenekleri prosedürel. 2× kırpımda "iyi CG"
   seviyesinde, gerçek taramalı doku kalitesinde değil. Numunelerin dizilişi biraz rastlantısal;
   bir set tasarımcısının elinden çıkmış titizlikte değil.
2. **03'te ışığın düştüğü yüzeyler:** Meşe, camgöbeği ışık altında hafif zeytin yeşiline kayıyor.
   Fizik olarak doğru ama iştah açıcı değil. Tepe ışığı bunu kısmen dengeliyor.
3. **Ekran takviye ışığı** kameraya ve yansımalara görünmeyen, sanatsal bir dolgu. Çekimde jelatinli
   softbox'a karşılık geliyor. Görüntü yine de "temsilî/3D görselleştirme" beyanıyla yayınlanmalı.
4. **04 totem detayı:** Ekran orta mesafede pürüzsüz görünüyor (LED dokusu bilinçli olarak kısık;
   moiré riski). Platformda vida ya da birleşim detayı yok, orta ayak düz bir kutu. Dış mekân soyut
   (düzlem tepe ve korkuluk). Kapının dışında gerçek bir manzara yok.
5. Gerçek mekân değil, referanstaki fuaye türünün yeniden kurgusu. "Referans işimiz" diye
   sunulamaz.
6. Look-dev varyantlarından 03'tekiler malzeme düzeltmesinden önce render edildi. Işık kararını
   etkilemiyor, doku kalitesini temsil etmiyor.

## Kütüphane (yeni skill)
`/home/user/skills/plugins/sanal-reklam-ajansi/skills/cgi-render/`: `SKILL.md`, `scripts/pxlib.py`,
`scripts/post.py`, `scripts/malzeme_test.py`, `scripts/kurulum.sh`, `references/isik-tarifleri.md`.

## Revizyon 3 (inceleme-9, 2026-12-08)
- **04:** kapı KX=0,4 kaydırıldı (totem sol kenarı kasayla örtüşür), dış güç 3,5 (≈ −1,5 stop), ağaçlar yerine alçak bina silueti; kasa derinliği 55 mm + pah + yan yüz kontur yansıması; ekran 4×12 modül eki (sapma %2,5), piksel başı ±%8 ton, 9 mm koyu alüminyum çerçeve, alt açık mavi şerit kaldırıldı; ceviz panellere ekrandan sızan ışık (panel_sizma). 1080/128 örnek bantlı ≈ 15 dk.
- **03:** baştan kuruldu. Modül 64×64 SMD (25 cm), 45° yaslı, kadraj genişliğinin ≈ %45'i, sağ-orta; 100 mm f/4, odak modül yüzü. Numuneler 2: cilalı mermer (4° eğik, yüzünde soluk hücre yansıması) + fırçalı bazalt (50° yaslı). Yüz: paket 0,95 / hale 0,93 → 1:1'de kesintisiz hücre, RGB üçlüsü yalnız 2× kırpımda. Camgöbeği havuz plinthte (yerel alan ışığı, mermer hariç). 1080/160 örnek, 4 bant: 133+162+322+475 sn ≈ 18 dk (CPU paylaşımlı).
- uret.py: 01–05 hepsi TEMİZ (03 baslik2 6,05; 04 5,29). Eski plakalar: son/eski/.

## Revizyon 4 (inceleme-11, 2026-12-08) · 3d-hareket-tasarimcisi
**Fark testi: GEÇTİ (03 müdür kapısına bağlı).** 03'te modülün hücreleri mermer cilasında yansıyor ve ışığı bazaltı sağdan boyuyor: fikir yazısız okunuyor. 04: en parlak alan artık ekran.

**03 (yeniden kurulum yok):** sıcak sıyırma kapalı (`sicak=0`). Mermer düz, plinthe oturuk (`mermer_egim=0`, z ofseti 0), 4,5 cm öne alındı (`m_y=-0.09`, ışınım ↓, yansıma ↑). Albedo #E8E4DC, damar #55534F gri, bulut #B9B5AE, `tohum=7.3` (bir ana damar + dallanma), pürüz 0,06, cila 1,0. Modül takviyesi mermer ve bazaltı aydınlatmaz (bazalttaki yuvarlak leke kalktı); mermere sönük nötr 6000 K tepe (0,3 W, yansımada görünmez). Bazalt: yeni `mat_bazalt_firca` (yüz ve kenar aynı koyu gri, yerel X'te ince fırça çizgisi, anizotropi 0,5, speküler 0,15, pürüz 0,6–0,82) + sağdan yayınık camgöbeği tarama (2 W, yalnız yayınık). Temas: iki numunede gerçek geometri temas gölgesi, ışık sızması yok (2× kırpım).
**04 (tek tur):** `dis_guc` 3,5 → 0,45 (−3 stop; −1,5 stop önizlemede 108 luma verdi), `ekran` 2,5 → 4,0, `panel_isik` 4 → 16 W, yayılma 28° → 40°.

| Ölçüm (son plaka, 0–255 luma) | Hedef | Ölçülen |
|---|---|---|
| 03 mermer üst yüzü (x560–950, y960–1080) | ≤ 170 | ort **149** (p95 172) |
| 03 bazalt yüzü | — | ort 91 |
| 03 modül (p95) | en parlak öğe | 189 |
| 04 gökyüzü (kapı açıklığı x965–1055, y360–600) | ≤ 70 | **68** |
| 04 ekran zemini (x740–930, y340–470) | ≥ 60 | **64** |
| 04 panel bölgesi x560–720 (y300–900) | ≥ 40 | **44** |
| 04 başlık rezervi x<560 | ≤ 20 | **9** |
| 04 en parlak 1000 piksel | ekranın içinde | x750–847 y486–534 ("HOŞ") |
uret.py (`--kare 03 04`): 03 TEMİZ (baslik2 6,05), 04 TEMİZ (baslik2 **3,75**, önceki 5,29: panel sızması başlık rezervinin sağ ucuna giriyor; eşiğin üstünde ama pay azaldı). qa.json birleştirildi (01/02/05 önceki çalıştırmadan).
Render (CPU paylaşımlı, yük 5–10): 03 1080/160, 4 bant 261+103+121+276 sn ≈ **12,7 dk**; 04 1080/128, 5 bant 61+75+88+111+122 sn ≈ **7,6 dk**. Önizlemeler 540/32: 03 64–76 sn, 04 31–34 sn.
Eskiler: `son/eski/*-r3-inceleme11.png`, `*-final-inceleme11.png`, `*-ham16-r3.png`. Kırpımlar: `son/kirpim/kirpim-03-{mermer,bazalt,modul}.png`, `kirpim-04-{panel,kapi,ekran,taban}.png`.
**Dürüst zayıf nokta:** bazaltın fırçalı anizotropik parlaması 2× kırpımda taştan çok fırçalanmış metale yakın okunabilir; mermer ön yüzünde damarın ön yüze taşan koyu lekesi var (dikey ek izi değil, damar devamı).
