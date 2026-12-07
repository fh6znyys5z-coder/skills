# Metinler v3 — PiXeL LED serisi · kod sistemi · 2026-12-07

Okunanlar: `markalar/pixel.md` (teyitli LED bilgileri, müşterinin içerik dili), `metinler.md` (v2), `inceleme-3.md`,
`grafik-tasarimci-notu-v2.md`, `dersler.md`, `ajan-talimatlari/metin-yazari.md`.

Müşteri yorumu: LED kalp ve "7/24" grafikleri reddedildi. İstek: "PX-01 vb yaratıcı ve özgün bir kod istiyorum."
Bu dosya v2 `metinler.md`'nin yerine geçer. v2'deki "Düğün · Nişan · Kına", "canlı yayın", "7/24", "saniyeler içinde",
"modüler kurulum" ifadeleri tamamen çıkarıldı.

Yerleşim sınırı (grafik-tasarimci-notu-v2): başlık 98 px Poppins Bold, en fazla 2 satır. Satır başına ~14 karakter
hedeflendi (tasarımcı 15–16 sığdığını söylüyor, pay bırakıldı). Kısa yedek: toplam ≤ 22 karakter (28'in %80'i).

---

## 1. Kod sistemi için ortak kurallar

- **Yalnız ASCII harf, rakam, boşluk ve tire.** 5×7 nokta-matris LED karakterinde Ş, Ğ, Ç, Ö, Ü noktalı/kancalı
  çizilmesi zor ve küçükte okunmaz. Türkçe karakter gereken açıklama, kodun yanındaki etikette Poppins ile yazılır.
- **Teknik özellik ima eden biçim yok.** LED sektöründe `P2`, `P3,9` gibi "P + sayı" piksel aralığı demektir; `4K`, `HD`,
  `IP65`, `v2.0`, `%`, `Hz`, `nit` de teknik değer gibi okunur. Bu yüzden kodlarda P tek başına sayıyla yan yana gelmez,
  ondalık ve birim kullanılmaz.
- **Kod ≤ 9 karakter**, ekranda tek satır. Kod LED noktalarıyla çizilir (logodaki yuvarlatılmış kare: nokta/adım ≈ 0,84,
  köşe ≈ %12), en az 50 px yükseklik, açık renk (ders 7).
- **Logo taklidi yok.** Kodda "PiXeL" kelimesi nokta-matrisle yazılmaz; logo yalnızca SVG'den gelir.
- Görselde okuma düzeni: **kod (LED noktalı, büyük)** + altında/yanında **kısa açıklama etiketi** (Poppins Bold, üst harf,
  geniş aralık, `#9AA4BD`). Üst etiket (`01 / BÖLÜM`, camgöbeği) kılavuzdaki yerinde kalır; kod onun yerine geçmez.

---

## 2. Üç kod sistemi önerisi

### Öneri A — Seri numarası: `PX-01`

**Mantık:** Müşterinin verdiği örnek. "PX" PiXeL'in kısaltması, sayı serideki sırayı verir. X, logodaki gibi
`#1F7BFF`, geri kalanı beyaz. Bir koleksiyonun parça numarası gibi okunur.

| Görsel | Kod | Açıklama etiketi |
|---|---|---|
| 01 | `PX-01` | ETKİNLİK KİRALAMA |
| 02 | `PX-02` | İŞLETMELERE SATIŞ |
| 03 | `PX-03` | EKRANDA REKLAM |
| 04 | `PX-04` | SAHADAN İŞLER |
| 05 | `PX-05` | KEŞİF · KURULUM · DESTEK |

**Görselde:** `PX-01` (LED, X mavi) / altında `ETKİNLİK KİRALAMA`.
**Artısı:** 5 karakter, en kısa ve en net. Seri büyüdükçe PX-06, PX-07 diye sürer.
**Eksisi:** Müşterinin kendi örneğinin aynısı; "özgün" isteğini tek başına karşılamaz. "PX" pek çok piksel/ekran
markasının kullandığı bir kısaltma.

### Öneri B — Komut kelimesi: `KIRA` · `SAT` · `ILAN` · `SAHA` · `YOL`

**Mantık:** LED tabelada kayan tek kelimelik komut. Her kod gerçek bir Türkçe kelime, 3–4 harf, hizmeti kendisi söylüyor.
İ harfi noktasız (I) yazılır, çünkü 5×7 matriste üst nokta harfe yapışır. Bu, LED tabela dilinde yaygın bir kabul.

| Görsel | Kod | Açıklama etiketi |
|---|---|---|
| 01 | `KIRA` | 01 · ETKİNLİK İÇİN |
| 02 | `SAT` | 02 · İŞLETMENİZ İÇİN |
| 03 | `ILAN` | 03 · EKRANDA REKLAM |
| 04 | `SAHA` | 04 · KURDUĞUMUZ EKRANLAR |
| 05 | `YOL` | 05 · KEŞİFTEN DESTEĞE |

**Görselde:** `SAHA` (LED, beyaz) / yanında `04 · KURDUĞUMUZ EKRANLAR`.
**Artısı:** Kod kendi başına anlam taşıyor, 1 saniyede okunuyor.
**Eksisi:** Kod ile açıklama aynı şeyi söylüyor, "kod" hissi zayıf. Noktasız I yazım hatası gibi algılanabilir.
"İLAN" sahibinden/emlak ilanı çağrışımı yapıyor. PiXeL'e özgü değil, herhangi bir LED firması kullanabilir.

### Öneri C — Kayseri kodu: `38 PX 01` (SEÇİLEN)

**Mantık:** Türkiye'de herkesin bir bakışta tanıdığı **il kodu + harf + sayı** dizilişi. `38` Kayseri'dir; PiXeL
Kayseri firmasıdır ve 81 ilde randevulu hizmet verir (ikisi de teyitli). Ortadaki `PX` müşterinin istediği kodu korur,
sondaki sayı sıradır. Kod okununca üç şey birden söylenir: **nereden** (38), **kim** (PX), **kaçıncı** (01).
Seri 05'te hikâyesini tamamlar: "Kayseri'den 81 ile."

| Görsel | Kod | Açıklama etiketi |
|---|---|---|
| 01 | `38 PX 01` | ETKİNLİK KİRALAMA |
| 02 | `38 PX 02` | İŞLETMELERE SATIŞ |
| 03 | `38 PX 03` | EKRANDA REKLAM |
| 04 | `38 PX 04` | SAHADAN İŞLER |
| 05 | `38 PX 05` | KEŞİF · KURULUM · DESTEK |

**Görselde:** `38 PX 01` LED noktalarıyla tek satır. 38 ve 01 beyaz, PX'teki X `#1F7BFF` (logodaki tek mavi harfe gönderme).
Altında açıklama etiketi `ETKİNLİK KİRALAMA` (Poppins Bold, üst harf, `#9AA4BD`).
**Artısı:** PiXeL'e ait iki teyitli gerçeği (Kayseri, PX) birleştiriyor; başka bir firma bu kodu kopyalayamaz.
Türk izleyiciye ek açıklama gerekmiyor. 8 karakter, LED'de tek satır. Uydurma teknik özellik yok.
**Eksisi / dikkat:** Plaka çağrışımı yapıyor. **Resmî plaka grafiği (mavi TR şeridi, beyaz zemin, siyah çerçeve)
kesinlikle kullanılmaz;** kod yalnız markanın koyu zemininde LED noktalarıyla durur. Yani bir dizilişi ödünç alıyoruz,
plakayı taklit etmiyoruz. "38 PX 001" geçerli plaka biçimine benzediği için kod bilerek 2 haneli (`01`) tutuldu.

### Seçim ve gerekçe: **Öneri C — `38 PX 0N`**

1. **Müşterinin isteğini koruyup ileri taşıyor.** "PX-01" örneği içinde duruyor; üstüne PiXeL'e özgü bir katman ekleniyor.
   A müşterinin söylediğini tekrar ediyor, C ise "yaratıcı ve özgün" kısmını karşılıyor.
2. **Kod süs değil, mesaj.** "38" Kayseri'yi, "81 ile" ulaşan hizmeti anlatıyor. İkisi de teyitli bilgi.
   Kalp ve 7/24 gibi genel semboller yerine yalnızca PiXeL'in söyleyebileceği bir şey var.
3. **LED'de doğal.** ASCII, 8 karakter, tek satır. Logodaki nokta-matris ve mavi X ile aynı aileden görünüyor.
4. **Riskleri kontrol edilebilir.** Teknik özellik imasını yukarıdaki ortak kurallar, plaka taklidi riskini ise
   "resmî plaka grafiği yok" kuralı kapatıyor.

Yedek: Müşteri plaka çağrışımını istemezse **A (`PX-01`)** kullanılır. Metinlerde başka hiçbir şey değişmez,
yalnız kod satırı değişir.

---

## 3. Başlık alternatifleri (her görsel için 5 alternatif, seçilen 2)

Sayılar satır başına karakter sayısıdır (boşluk ve noktalama dahil).

**01 Kiralama:** (1) Kiralık LED, / kurulum dahil. 12/14 · (2) Misafiri / ekran karşılar. 8/15 · (3) Etkinliğiniz / ekranda. 12/8 ·
(4) Organizasyona / LED ekran. 13/10 · (5) Her etkinliğe / bir ekran. 13/10
→ **Seçilen: 1.** Başlıkta hem "LED" hem teyitli bir vaat var. inceleme-3, 01'in başlığında LED geçmemesini eleştirmişti.
→ Yedek: 2. Totem "hoş geldiniz" fotoğrafıyla birebir örtüşüyor ama satır 2 sınırı (15) aşıyor.

**02 Satış:** (1) Ekranınız / sizin olsun. 9/12 · (2) Kendi LED / ekranınız. 9/10 · (3) İşletmenize / kalıcı ekran. 11/13 ·
(4) Kiralamayın, / sahip olun. 12/11 · (5) Vitrin değil, / ekran. 13/6
→ **Seçilen: 1.** Satışı sahiplik duygusuyla söylüyor, kısa ve sıcak. → Yedek: 4. Net ama 01'deki kiralamayı küçümseyen bir ton taşıyor.

**03 Reklam / içerik:** (1) Ekranda yer, / içerik bizden. 12/14 · (2) Reklamınız / ekranda. 10/8 · (3) Ekran hazır, / içerik bizden. 12/14 ·
(4) Siz anlatın, / ekran göstersin. 12/16 · (5) Markanız / görünür olsun. 8/14
→ **Seçilen: 1.** İki hizmeti (reklam alanı + ajans içerik desteği) tek satır çiftinde veriyor.
→ Yedek: 5. Müşterinin kendi cümlesi ("Markanız görünür olsun."), ama hizmeti anlatmıyor.

**04 Referans:** (1) İşimiz / ortada. 6/7 · (2) Sözle değil, / sahada. 12/7 · (3) Sahneden / kafeye. 8/7 · (4) Kurduk, / izlendi. 6/8 ·
(5) Ekranlarımız / sahada. 12/7
→ **Seçilen: 1.** "Ortada" deyimi hem "kanıt belli" hem "görünür" demek; sloganla aynı damar. → Yedek: 2.

**05 Süreç:** (1) Kayseri'den / 81 ile. 11/7 · (2) Keşif bizden, / ekran sizden. 12/13 · (3) Keşiften / desteğe. 8/7 ·
(4) 81 ilde / randevuyla. 7/10 · (5) Siz arayın, / biz gelelim. 11/11
→ **Seçilen: 1.** Kod sistemindeki 38'i 81'e bağlıyor, seri burada kapanıyor. → Yedek: 3. Süreci anlatıyor ama yerel kimlik yok.

---

## 4. SON HALİ — tasarımcı bunu kullanır

Biçim: başlıkta `/` satır kırılımı, **kalın** = vurgu (`#3D8EFF`). Karakter sayıları boşluk ve noktalama dahil.
Slogan "Görünürlük Gelecektir." 01 ve 05'te sağ altta (v2 düzeni). İletişim satırı v2'deki gibi her görselde.

### 01 — Kiralama (totem fotoğrafları)
| Alan | Metin | Karakter |
|---|---|---|
| Kod | `38 PX 01` | 8 |
| Kod etiketi | ETKİNLİK KİRALAMA | 17 |
| Üst etiket | 01 / KİRALAMA | 13 |
| Başlık | Kiralık LED, / **kurulum dahil.** | 12 / 14 |
| Kısa yedek | Kiralık **LED ekran.** | 18 |
| Gövde | Lansman, zirve ve tüm organizasyonlar için LED ekran kiralayın; teknik destek bizden. | 85 |
| Chip'ler | Portatif totem · Sahne ekranı · İç ve dış mekân | 14 · 12 · 15 |
| CTA | Etkinliğinizi anlatın | 21 |

### 02 — Satış (tüm işletmeler, iç + dış mekân)
| Alan | Metin | Karakter |
|---|---|---|
| Kod | `38 PX 02` | 8 |
| Kod etiketi | İŞLETMELERE SATIŞ | 17 |
| Üst etiket | 02 / SATIŞ | 10 |
| Başlık | Ekranınız / **sizin olsun.** | 9 / 12 |
| Kısa yedek | Ekran **sizin olsun.** | 18 |
| Gövde | Kafeden showroom'a her işletmeye uygun LED ekranı birlikte seçelim. | 67 |
| Chip'ler | İç ve dış mekân · Ücretsiz keşif · Kurulum dahil | 15 · 14 · 13 |
| CTA | Ücretsiz keşif isteyin | 22 |

### 03 — Ekranlarda reklam / içerik
| Alan | Metin | Karakter |
|---|---|---|
| Kod | `38 PX 03` | 8 |
| Kod etiketi | EKRANDA REKLAM | 14 |
| Üst etiket | 03 / REKLAM & İÇERİK | 20 |
| Başlık | Ekranda yer, / **içerik bizden.** | 12 / 14 |
| Kısa yedek | Reklamınız **ekranda.** | 19 |
| Gövde | PiXeL ekranlarında reklam verin; tasarımı ve videoyu ekibimiz hazırlasın. | 73 |
| Chip'ler | Reklam alanı · Grafik tasarım · Video prodüksiyon | 12 · 14 · 17 |
| CTA | Reklam için yazın | 17 |

Not: Gövdede "PiXeL" düz metin olarak geçiyor (logo değil). Yazımı `PiXeL`.

### 04 — Referans / kanıt (sahne LED duvarı, kafe maç gecesi, showroom)
| Alan | Metin | Karakter |
|---|---|---|
| Kod | `38 PX 04` | 8 |
| Kod etiketi | SAHADAN İŞLER | 13 |
| Üst etiket | 04 / SAHADAN | 12 |
| Başlık | İşimiz / **ortada.** | 6 / 7 |
| Kısa yedek | (gerek yok, başlık zaten 13 karakter) | — |
| Gövde | Zirve sahnesinde, kafede maç gecesinde, showroom'da tanıtımda: ekranlarımız sahada. | 83 |
| Chip'ler | Sahne LED duvarı · Kafe ve salon · Showroom ve ofis | 16 · 13 · 16 |
| CTA | Sıradaki siz olun | 17 |

Not: "maç gecesi" bilerek seçildi; "canlı yayın" yasak. Fotoğraflarda üçüncü taraf logoları ve kişiler var:
yayından önce müşteriden kullanım izni alınmalı (pixel.md).

### 05 — Süreç (ücretsiz keşif → kurulum → teknik destek; Kayseri merkezli, 81 ilde randevulu)
| Alan | Metin | Karakter |
|---|---|---|
| Kod | `38 PX 05` | 8 |
| Kod etiketi | KEŞİF · KURULUM · DESTEK | 24 |
| Üst etiket | 05 / SÜREÇ | 10 |
| Başlık | Kayseri'den / **81 ile.** | 11 / 7 |
| Kısa yedek | **81 ilde** randevulu. | 18 |
| Gövde | 81 ilde randevuyla çalışıyoruz: keşif ücretsiz, kurulum ve teknik destek dahil. | 79 |
| Chip'ler (adım) | 1 Ücretsiz keşif · 2 Kurulum dahil · 3 Teknik destek | 16 · 15 · 15 |
| CTA | Keşif randevusu alın | 20 |

İsteğe bağlı (müdür kararı): 05'te kod `38 PX 05` yerine `38 > 81` yazılabilir. Hikâye daha güçlü olur ama seri
tutarlılığı bozulur. Önerim: kod `38 PX 05` kalsın, "38 → 81" fikrini başlık taşısın.

**Kontrol:** Başlık satırları en fazla 14 karakter. Gövdeler 67–85 karakter (oran 1,27). Chip'ler görsel başına
en uzun / en kısa ≤ 1,42. CTA'lar 17–22 karakter. Emoji yok. "En iyi", "%100", fiyat, ölçü, piksel aralığı,
parlaklık, teslim süresi, "canlı yayın" ve "saniyeler içinde" yok.

---

## 5. Teyit tablosu (ders 11 — her vaadin kaynağı)

| İfade | Görsel | Kaynak (pixel.md, müşteri yanıtı 2026-12-07) |
|---|---|---|
| Kiralama, tüm organizasyon/etkinlikler | 01 | "Kiralama ve satış … tüm organizasyon ve etkinlikler" |
| Lansman, zirve, portatif totem, sahne ekranı | 01, 04 | Örnek referans: lansman/zirve fuayesi, tekerlekli LED poster totem, sahne LED duvarı |
| Kurulum ve teknik destek dahil | 01, 02, 05 | "Kurulum ve teknik destek dahil." |
| Tüm işletmelere satış, iç + dış mekân | 02 | "İç mekân ve dış mekân … tüm işletmelere satış/kiralama" |
| Ücretsiz keşif | 02, 05 | "Keşif ücretsiz." |
| Ekranlarda reklam verme | 03 | "Bu Ekranı Kiralayabilir veya Reklam Verebilirsiniz!" |
| Tasarım/video ekibi | 03 | Ajans faaliyeti: grafik tasarım, video prodüksiyon; ajans ekranlara içerik desteği için kuruldu |
| Kafe maç gecesi, showroom tanıtımı | 04 | Örnek referans: kafede maç yayını, showroom/ofiste tanıtım videosu |
| Kayseri, 81 ilde randevulu | 05 | "Kayseri firmasıdır; satış ve kiralama 81 ilde randevulu" |

---

## 6. Instagram açıklamaları (SON HALİ)

İletişim satırı ortak: `WhatsApp: 0532 696 72 99 · info@pixelxnetwork.com`
Hashtag'ler Türkçe karakter olmadan yazıldı (aramada yaygın biçim). Her gönderide 8–9 hashtag var, `#pixelxnetwork` hepsinde.

**01 — Kiralama**
```
Misafirleriniz kapıda bir ekranla karşılansın.
Lansman, zirve ve tüm organizasyonlarınız için PiXeL ile LED ekran kiralayın. Portatif totemden sahne ekranına, iç ve dış mekânda; kurulum ve teknik destek dahil.
Etkinliğinizi anlatın: WhatsApp 0532 696 72 99 ya da DM.
38 PX 01 · Kiralama
Görünürlük Gelecektir.

#ledekran #ledekrankiralama #etkinlik #organizasyon #lansman #kayseri #kayserietkinlik #pixelxnetwork
```

**02 — Satış**
```
Her gün açılan bir vitrin düşünün: kendi LED ekranınız.
Kafeden showroom'a, iç ve dış mekân için işletmenize uygun ekranı birlikte seçelim. Keşif ücretsiz; kurulum ve teknik destek dahil.
Ücretsiz keşif için: WhatsApp 0532 696 72 99 · info@pixelxnetwork.com
38 PX 02 · Satış
Görünürlük Gelecektir.

#ledekran #ledekransatis #dismekanledekran #icmekanledekran #isletme #kayseri #kayseriisletmeleri #pixelxnetwork
```
Not: Müdür kararı (plan-v3.md) gereği tüm görsel ve açıklamalarda yalnız info@ kullanılır.

**03 — Reklam / içerik**
```
Ekran hazır. Peki ekranda ne göstereceksiniz?
PiXeL ekranlarında reklam verin; tasarımı ve videoyu ajans ekibimiz hazırlasın. Ekranda ve sosyal medyada markanız aynı dili konuşsun.
Reklam için yazın: WhatsApp 0532 696 72 99 ya da DM.
38 PX 03 · Reklam
Görünürlük Gelecektir.

#dijitalreklam #ekranreklam #ledekranreklam #grafiktasarim #videoproduksiyon #kayseri #kayserireklam #pixelxnetwork
```
("aynı dili konuşsun" müşterinin belgesindeki konumlandırma cümlesinden.)

**04 — Referans**
```
Anlatmak yerine gösterelim.
Bir zirvede sahne LED duvarı, bir kafede maç gecesi, bir showroom'da tanıtım videosu. Hepsi sahada, hepsi PiXeL.
Sıradaki siz olun: WhatsApp 0532 696 72 99 ya da DM.
38 PX 04 · Sahadan
Görünürlük Gelecektir.

#ledekran #ledduvar #sahneekrani #etkinlik #kafe #showroom #kayseri #pixelxnetwork
```

**05 — Süreç**
```
Kayseri'den 81 ile, randevuyla geliyoruz.
1. Ücretsiz keşif: yerinizi görür, ihtiyacınızı dinleriz.
2. Kurulum: ekranınızı kurar, çalışır halde teslim ederiz.
3. Teknik destek: kurulumdan sonra da yanınızdayız.
Kiralama da satış da bu üç adımla ilerler.
Keşif randevusu için: WhatsApp 0532 696 72 99 · info@pixelxnetwork.com
38 PX 05 · Süreç
Görünürlük Gelecektir.

#ledekran #ledekrankiralama #ledekransatis #ucretsizkesif #kayseri #turkiye #pixelxnetwork
```
Dikkat (müdür): 05'teki adım açıklamaları ("yerinizi görür", "çalışır halde teslim ederiz") teyitli üç maddenin
(ücretsiz keşif, kurulum, teknik destek) doğal açılımı. Yeni bir vaat eklemiyor ama müşteri onayına sunulurken
gösterilmeli. Daha temkinli sürüm: adım satırlarında yalnızca "1. Ücretsiz keşif · 2. Kurulum · 3. Teknik destek" yazılır.

---

## 7. Tasarımcıya kısa not

- Kod: LED nokta-matris 5×7, logodaki kare biçimiyle (oran 0,84, köşe %12), ≥ 50 px yükseklik. 38 ve 0N beyaz,
  PX'te X `#1F7BFF`, P beyaz. Kod etiketi altında: Poppins Bold, üst harf, 0,12em, `#9AA4BD`.
- Yer önerisi: fotoğraf alanının sol üst köşesinde, `#0F121B` panel üstünde. Ekranda yazıyormuş gibi durur ve fotoğrafla
  çakışmaz. Üst etiket `0N / BÖLÜM` ile aynı hizaya koyma, yoksa iki numara yan yana gelir.
- **Resmî plaka grafiği yok:** beyaz zemin, mavi TR şeridi, siyah çerçeve kullanma.
- 02 ve 03'te kalp ve 7/24 gibi illüstrasyonlar yok. Ekran alanına gerçek medya ya da kodun kendisi konur
  (pixel.md: gerçek medya varken illüstrasyonla ekran temsili yapılmaz). 02 ve 03 için gerçek fotoğraf yoksa
  ekran alanında büyük boy kod (`38 PX 02`) gösterilebilir: kod, ekran içeriği görevini görür.

## Koordinatör düzeltmesi (v3 üretimi sonrası)
Medya eşlemesi gereği: 04 gövde → "Lansman ve zirvelerde karşılamadan stanta: totem ekranlarımız sahada."; 04 chip'ler → Karşılama totemi · Fuaye ve stant · Tekerlekli, taşınabilir; 01 chip'ler → Sahne LED duvarı · Kurulum dahil · İç ve dış mekân (fotoğraflarla ve teyitli bilgiyle uyum).
