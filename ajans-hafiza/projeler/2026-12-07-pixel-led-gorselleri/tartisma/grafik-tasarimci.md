# Tartışma: Grafik Tasarımcı (art direktör gözüyle) · 2026-12-07

Okunanlar: `konsept.md` (Yön A / Yön B, kod havuzu), `ses-kilavuzu.md`, `inceleme-4.md`, `grafik-tasarimci-notu-v3.1.md`, `markalar/pixel.md` (38 reddi).
Bakılan: `gorseller/v3.1/karsilastirma.png`. Bu turda üretim yapılmadı.

## 1. Başlık ritmi ve kompozisyon
- **Yön A**, satır başına karakter: 11/9 · 15/9 · 11/14 · 12/13 · 10/13. Beş başlığın siluet aralığı dar (en uzun satır 15).
  Bu yüzden beş görselde **tek punto** kullanılabilir (yaklaşık 88–92 px Poppins Bold, 936 px sütun). Taban çizgileri aynı yerde kalır.
  İkinci satır her zaman mavi `-dir` yüklemi. Seri yan yana konunca aynı yerde aynı renkte bir "kafiye" oluşur ve grid kendiliğinden kurulur.
- **Yön B**, satır başına karakter: 10/6 · 6/10 · 6/17 · 10/12 · 6/9. Siluetler çok düzensiz.
  "Salon bana / döner." iri puntoda, salon fotoğrafının üstünde serinin en güçlü tek karesi olur. Ama 6 karakterlik satırlar sabit puntoda büyük boşluk bırakıyor.
  Değişken punto kullanılırsa da seri tutarlılığı kaybolur. Vurgunun yeri de kayıyor: 04'te "ben" beyaz, "veririm" mavi; 05'te vurgu satırın ortasında ("birlikte").
  Sonuç: B tek tek kareleri, A ise **sistemi** güçlendiriyor.
- A'nın riski olan "vaaz tonu" görsel tarafta çözülebilir: başlık kısa, fotoğraf büyük ve kahraman, bilgi alt bantta.

## 2. Kod: PX-01 mi PX-R01 mi?
- **PX-01 tipografik olarak daha temiz.** 5 glif (P X – 0 1). Harf grubu iki harfte kalıyor, rakam grubu tek başına okunuyor.
- **PX-R01'in nokta-matristeki sorunları** (5×7 ızgarada ölçülebilir):
  - S ile 5 neredeyse aynı glif. `PX-S01` telefonda "PX-501" diye okunur.
  - P ile R yalnız sağ alttaki çapraz bacakla ayrılıyor. "PXR" üç harfli bir küme gibi duruyor ve logonun PiXeL kümesiyle yarışıyor.
  - T ile 7, K ile X 26 px glif boyunda birbirine karışıyor.
  - Beş kodun beşi de `01` ile bittiği için seri numarasının görsel işlevi (sayaç) ölüyor. Etikete bir de `01 / 05` eklemek, inceleme-4 not 4'te kaldırdığımız çift numarayı geri getirir.
- **Nokta-matris kod nasıl evrilmeli:**
  - Kod logonun modülünü kullanmalı: nokta/adım 0,84, köşe yarıçapı noktanın %12'si, yuvarlatılmış kare. Böylece logo ile kod aynı aileden görünür.
  - Kod **logodan büyük olmamalı.** v3.1'de kod glifi yaklaşık 70 px, logo yaklaşık 30 px; kod logoyu eziyor ve "ikinci logo" gibi duruyor.
    Hedef: glif yüksekliği logo yüksekliğinin yaklaşık 1,3 katı (38–44 px). Telefonda yine okunur.
  - Renk: harfler `#CFD6E6`. X `#1F7BFF` kalabilir, bu logodan gelen imza. Rakamlar beyaz. Tire tek satırlık 3 nokta.
  - Sıfır eğik çizgisiz, oval. Rakamların genişliği eşit (tabular). Böylece PX-09'dan PX-10'a geçerken kod kaymaz.
  - Kodun rolü değişmeli. Kod bir **cihaz plakası / seri damgası** olmalı, poster öğesi değil.

## 3. v3.1 düzeninde değişmesi gerekenler
- **Fotoğraf küçük.** Ölçek 0,49–0,61. Foto kartı yaklaşık 330×380 px ve kod paneliyle eşit ağırlıkta. Kanıt (gerçek kurulum) ile süs (kod) aynı yeri paylaşıyor.
- **Kutu kalabalığı.** Bir görselde 6–7 ayrı kart var: foto, kod paneli, 3 chip hücresi, CTA, slogan. Göz duracak yer bulamıyor ve beş görsel aynı "form" gibi görünüyor.
- **Başlık ile fotoğraf ilişkisi kopuk.** Başlık üstte, fotoğraf ortada sol kartta. Başlık fotoğrafın üstünde veya hemen kenarında olmalı, iki öğe birlikte okunmalı.
- **Kafe ekranı −%22.** Kabul ölçütü ±%15'ti, yani ölçüt karşılanmadı. "Gama 2,5 sınırı" bir yöntem sınırı, fotoğrafın sınırı değil.
  Önerim: gama yerine vurguları koruyan omuzlu bir ton eğrisi (highlight roll-off) ve içeriğe hafif bloom. Hedef −%10.
  Bu da tutmazsa kafe kahraman kare olmaz, ikincil iç kareye (inset) iner. Müşteriden ekranın gerçek içerik dosyası istenir.
  Montajı yapay kalan bir fotoğraf büyütülürse kusuru da büyür. Bu yüzden "fotoğrafı büyüt" kararı yalnız gerçek içerikli ya da onaylı karelerde uygulanır.

## 4. Somut 5 tasarım önerisi
1. **Fotoğraf kahraman olsun.** Üst yaklaşık %58 (1080×780) kenardan kenara gerçek fotoğraf. Altı zemine `#06070C` gradyanla erisin.
   Başlık bu geçişin üstüne, fotoğrafın alt üçte birine otursun. Fotoğrafın ölçeği 1,0–1,2 aralığına çıksın.
   Önce 01'deki müşteri ekranı (en güçlü kare), sahne duvarı ve totemler büyütülsün; kafe ile showroom ancak §3'teki parlaklık şartı karşılanırsa.
2. **Kod panelini kaldır, kodu plaka yap.** `PX-0N` fotoğrafın sol alt köşesinde, 40 px glif, `#0F121B` %80 zeminli ince bir plakanın içinde dursun.
   Kod gerçek kurulumun "envanter etiketi" gibi okunsun. Üst etiket yalnız bölüm adı olsun (`REKLAM VE İÇERİK`), numara tekrar etmesin.
3. **Tek punto ızgarası.** A başlıkları beş görselde aynı punto ve aynı taban çizgisinde dursun. İkinci satır her zaman `#3D8EFF`.
   Gövde tek satır ya da iki satır olsun, en fazla 110 karakter, 30 px. Hiyerarşi şöyle: fotoğraf, başlık, gövde, CTA.
4. **Chip ve kart diyeti.** 3 chip hücresi tek satırlık bir chip şeridine insin: en fazla 2 hap, `#151A27`, camgöbeği onay işareti.
   Sınır: görsel başına en fazla 1 kart. Yalnız 05'teki süreç adımları kart olarak kalsın; orada da tek kartta 3 adım (keşif, kurulum, destek), pembe kullanılmasın.
5. **Alt bant sabitlensin.** CTA hapı sol altta, slogan "Görünürlük Gelecektir." yalnız 01 ve 05'te sağda.
   İletişim satırı ve "Ekran içerikleri temsilîdir." beyanı beş görselde aynı y koordinatında dursun. Altta gradyan şerit kalsın.
   LED nokta deseni yalnız boş zemin bölgesinde ve sönük (`#131A2B`) kullanılsın; fotoğrafın üstüne binmesin.

## 5. Oy: **Yön A** (Tanım + `PX-NN` sayaç)
1. **Sistem kurar.** Dar siluet aralığı (en uzun satır 15) tek punto ve tek taban çizgisi grid'ini mümkün kılıyor. Mavi `-dir` ikinci satır beş karede görsel kafiye oluşturuyor. B güçlü tekil kareler veriyor ama sabit bir grid'e oturmuyor.
2. **Kod daha temiz.** `PX-01` nokta-matriste kararsız glif çifti taşımıyor; PX-R01 ise S/5, P/R, T/7 karışıklığı taşıyor. Sayaç seri sırasını görsel olarak da taşıyor. Ayrıca müşterinin kendi örneğiyle birebir aynı.
3. **Fotoğrafa yer açar.** Tespit eden kısa başlık görseli anlatmaya çalışmıyor, gerçek kurulumu kahraman yapıyor. B'deki "konuşan ekran" fotoğrafla birlikte kişileştirme ve maskot riskini artırır, ki müşteri ton reddinden yeni çıktı.
Not: B'nin "Salon bana / döner." satırı en güçlü tek kare. Ama sesleri karıştırmak sistemi bozar, sentez önermiyorum.
