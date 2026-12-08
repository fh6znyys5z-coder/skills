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
