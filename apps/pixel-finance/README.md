# PiXeL FINANCE

**PiXeL Digital Display Network** için finansal yönetim, ticari planlama ve kârlılık analizi uygulaması.
PiXeL Walk (yürüyen dijital reklam ağı) ve PiXeL Moto (motosikletli LED Box ağı) operasyonlarının
yatırım, fiyatlandırma, personel, nakit akışı ve kârlılık yönetimini tek panelde toplar.

> ⚠️ **Önemli uyarı.** PiXeL FINANCE bir **yönetim, planlama ve karar destek** aracıdır. Resmi muhasebe kaydı,
> e-fatura / e-arşiv / e-defter, bordro ya da vergi beyanı sisteminin **yerine geçmez**. Vergi, SGK ve bordro
> tutarları yönetim amaçlı tahmindir; resmi işlemler için mali müşavirinizin sistemini kullanın.

> ℹ️ Uygulama, mevcut **PiXeL İş Yönetimi** uygulamasına dokunmaz: ayrı klasörde (`apps/pixel-finance`),
> ayrı veritabanıyla çalışır. PiXeL FIELD ile yalnızca tanımlı API üzerinden konuşur.

![Giriş](docs/ekranlar/giris.png)

![Finans kontrol merkezi](docs/ekranlar/panel.png)

![PDF teklif](docs/ekranlar/teklif-pdf.png)

---

## 1. Kurulum ve çalıştırma

Gereksinim: Python 3.11+ (3.13 ile test edildi). Derleme adımı veya Node.js gerekmez.

```bash
cd apps/pixel-finance
python3 -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# İlk yönetici şifresini kendiniz belirlemek için (önerilir):
export PIXEL_ADMIN_PASSWORD='GüçlüŞifre2026'
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Tarayıcıda `http://localhost:8000` adresini açın; kullanıcı adı `admin`.
`PIXEL_ADMIN_PASSWORD` verilmezse rastgele geçici şifre üretilir, `data/ILK_YONETICI_SIFRESI.txt`
dosyasına yazılır (yalnızca dosya sahibi okuyabilir) ve ilk girişte şifre değiştirmek zorunludur.

iPad / iPhone'dan kullanmak için sunucuyu aynı ağda `--host 0.0.0.0` ile başlatıp
`http://<bilgisayar-ip>:8000` adresini açın; Safari'de "Ana Ekrana Ekle" ile uygulama gibi çalışır.

| Ortam değişkeni | Varsayılan | Açıklama |
|---|---|---|
| `PIXEL_ADMIN_PASSWORD` | – | İlk yöneticinin şifresi (yalnız ilk çalıştırmada kullanılır) |
| `PIXEL_DATA_DIR` | `./data` | Veritabanı ve yedek klasörü |
| `PIXEL_DB` | `data/pixel_finance.db` | Veritabanı dosyası |
| `PIXEL_SAMPLE_DATA` | `1` | `0` ise ilk kurulumda örnek veri oluşturulmaz |
| `PIXEL_AUTO_BACKUP` | `1` | Otomatik günlük yedekleme |
| `PIXEL_SECURE_COOKIE` | `0` | HTTPS arkasında `1` yapın (Secure çerez) |

**Canlı kullanım önerisi:** uygulamayı HTTPS sunan bir ters vekilin (Caddy / Nginx) arkasında çalıştırın,
`PIXEL_SECURE_COOKIE=1` verin ve `data/` klasörünü düzenli olarak sunucu dışına kopyalayın.

### Testleri çalıştırma

```bash
cd apps/pixel-finance
python3 -m pytest          # 30 test
```

---

### Mac'te tek tıkla çalıştırma

1. Python 3.10+ kurulu değilse https://www.python.org/downloads/macos/ adresinden kurun.
2. Terminal'de `bash ` yazıp `apps/pixel-finance/baslat.command` dosyasını pencereye sürükleyin ve Enter'a basın
   (veya Finder'da dosyaya sağ tıklayıp **Aç**).
3. İlk seferde Python ortamı kurulur ve `admin` için şifre sorulur. Sonraki seferlerde doğrudan açılır.
4. Betik, iPad/iPhone için yerel ağ adresini de yazar (ör. `http://192.168.1.20:8000`).
5. Kayıtlar uygulama klasöründe değil, **Belgeler → PiXeL FINANCE Veri** klasöründe tutulur (yedekler `backups` alt klasöründe).
   Uygulama klasörü silinse veya yeni sürümle değiştirilse de veriler korunur; güncellemek için yeni sürümü indirip başlatmak yeterlidir.
   Eski sürümlerdeki `data` klasörü ilk açılışta buraya otomatik kopyalanır.

### Bilgisayar olmadan, internette çalıştırma (Render.com – iPad'den yapılabilir)

Depo kökündeki `render.yaml`, uygulamayı kalıcı diskli bir https:// adresinde kurar.

1. iPad'de Safari ile **render.com** → *Get Started* → **GitHub ile giriş**.
2. GitHub, Render'a erişim izni sorar: `skills` deposunu seçin.
3. Render panelinde **New → Blueprint** → `skills` deposu → dal: `claude/pixel-finance-app-mopkpi`.
4. Render `PIXEL_ADMIN_PASSWORD` değerini sorar: güçlü bir yönetici şifresi yazın.
5. **Apply / Deploy**. Birkaç dakika sonra `https://pixel-finance-xxxx.onrender.com` adresi çıkar.
6. Adresi Safari'de açın, `admin` ve 4. adımdaki şifreyle girin; Paylaş → **Ana Ekrana Ekle**.

Notlar: Kalıcı disk (veritabanı ve yedekler `/var/data`) Render'da ücretli plan gerektirir; ücretsiz planda
sunucu yeniden başladığında veriler silinir. Uygulama internete açık olduğundan güçlü şifre kullanın ve
kullanıcıları gerektiği kadar yetkiyle açın.

## 2. Modüller

| Menü | İçerik |
|---|---|
| **Finans kontrol merkezi** | Günlük/haftalık/aylık/yıllık gelir ve net kâr, kasa ve banka bakiyeleri, alacak/borç ve gecikmişler, aylık gelir tablosu (brüt / faaliyet / net kâr), son 12 ay gelir–gider grafiği, 13 haftalık nakit akışı tahmini, 30 günlük ödeme takvimi, bütçe–gerçekleşen, ünite doluluğu, alacak yaşlandırma |
| **Gelir tablosu** | Tarih aralığına göre kademeli gelir tablosu, sabit/değişken ayrımı, kategori kırılımı, Excel dışa aktarma |
| **Kasa ve banka** | Hareketler (TL/USD, KDV oranı, ünite/şube/müşteri/personel bağlantısı), hesap bakiyeleri, düzenli ödemeler |
| **Alacaklar ve tahsilat** | Açık faturalar, vade planı (taksitli / vadeli), kapora, kısmi ve tam tahsilat; her tahsilat otomatik banka/kasa hareketi oluşturur |
| **Borçlar ve ödemeler** | Tedarikçi faturaları, kısmi/tam ödeme, gecikme takibi |
| **Ödeme takvimi ve nakit** | 90 günlük tahsilat/borç/düzenli ödeme/bordro takvimi ve haftalık nakit bakiyesi tahmini |
| **Bütçe / gerçekleşen** | Kategori bazında aylık bütçe, fark ve olumlu/olumsuz göstergesi |
| **Yatırım ve envanter** | Motosiklet, LED, batarya, bağlantı, montaj, kuruluş, yenileme kalemleri; amortisman, net defter değeri, ünite bazında TCO, gelir, kâr, ROI, geri dönüş; planlanan ve gerçekleşen geri dönüş/ROI/başabaş; bakım giderleri; şehir/şube/bayilik |
| **Personel giderleri** | Aylık/saatlik ücret, çalışma gün/saat, fazla mesai, işveren SGK, yemek/ulaşım/yan haklar, prim/avans/maaş ödemeleri, personel kârlılığı, PiXeL FIELD API |
| **Fiyatlandırma motoru** | Dakika/saat/gün/hafta/ay × 5/10/15/20/30 sn tarifeleri, döngü ve tekrar hesabı, birim yayın maliyeti, bölge ve zaman dilimi (yoğun saat) çarpanları, Bronz/Silver/Gold/Platinum paketleri, kurumsal özel indirim, minimum satış fiyatı, azami indirim, zarar uyarıları, kapasite/doluluk raporu |
| **Simülasyon merkezi** | 39 değiştirilebilir girdi ile canlı aylık ciro, maliyet, faaliyet ve net kâr, marj, başabaş, geri dönüş ve ROI; iyimser/gerçekçi/kötümser senaryolar; mevcut ve yeni yatırım senaryosu karşılaştırması |
| **Müşteriler** | Müşteri kartları, kurumsal özel indirim, vade; müşteri bazında satış, maliyet, kâr, tahsilat ve açık bakiye |
| **Kampanya ve teklifler** | Canlı fiyat önizlemeli kampanya formu, PDF teklif, rezervasyon (çifte rezervasyon ve kapasite aşımı engellenir), kampanyadan fatura oluşturma |
| **Ayarlar ve yönetim** | Kur, KDV, vergi, tarife parametreleri, kategoriler, kullanıcılar ve roller, API anahtarları, otomatik/manuel yedek ve geri yükleme, örnek verileri hariç tutma/silme, işlem geçmişi |

Para birimi: üst çubuktan **TL / USD** görüntüleme seçilir. Kur Ayarlar'dan düzenlenir. USD hesaplar, faturalar
ve borçlar kendi para biriminde ve kayıt anındaki kurla saklanır; raporlar TL tabanlıdır, USD görünümü güncel kurla çevrilir.
Saat dilimi: **Europe/Istanbul** (tüm "bugün", dönem ve yedek saatleri).

---

## 3. Finansal formüller

Tüm formüller `app/finance.py` içinde saf fonksiyonlardır ve `tests/test_finance.py` ile test edilir.
Yüzde girdileri insan okunur biçimdedir (20 = %20). Para birimi hesapları **`decimal.Decimal`** ile yapılır,
kuruşa **yarım-yukarı** yuvarlanır; float kullanılmaz. Veritabanında tutarlar metin olarak saklanır.

### 3.1 Gelir tablosu (yönetim raporu)

```
Gelir                = Fatura tutarları (KDV hariç, fatura tarihinde) + diğer gelir hareketleri (KDV hariç)
Doğrudan maliyetler  = "Doğrudan hizmet maliyeti" sınıfı hareket/borçlar (KDV hariç) + saha personeli bordro tahakkuku
Brüt kâr             = Gelir − Doğrudan maliyetler
Faaliyet kârı (FVÖK) = Brüt kâr − Faaliyet giderleri (ofis personeli tahakkuku dahil) − Amortisman
Vergi öncesi kâr     = FVÖK − Finansman giderleri
Vergi                = kayıtlı vergi gideri; yoksa max(0, VÖK) × kurumlar vergisi oranı (tahmini)
Net kâr              = VÖK − Vergi
Marjlar              = ilgili kâr / Gelir × 100
```

* Hareketlerde tutar KDV dahil girilir; gelir tablosu `net = tutar / (1 + KDV%)` kullanır.
* **Gelir tablosuna girmeyenler:** müşteri tahsilatı, borç ödemesi, maaş/avans ödemesi, SGK ödemesi (bunlar zaten
  tahakkuk ettirilmiş tutarların nakit karşılığıdır), yatırım harcaması (amortismanla gider olur), sermaye/kredi/virman.
* **Sabit / değişken:** her kategori "sabit" veya "değişken" işaretlenir; bordro ve amortisman sabittir.
* Kısmi dönemler (gün/hafta) için bordro ve amortisman gün oranıyla dağıtılır.

### 3.2 Amortisman ve yatırım

```
Aylık amortisman     = (Maliyet − Hurda değer) / Faydalı ömür (ay)            [doğrusal]
Dönem amortismanı    = Aylık amortisman × dönemin ay karşılığı (gün oranlı)
Kural                : satın alma ayı tam ay sayılır (ay başı kuralı), ömür sonunda durur
Net defter değeri    = Maliyet − Birikmiş amortisman
Ünite yatırımı       = Üniteye bağlı kalemler + genel kuruluş kalemlerinin aktif üniteler arasında eşit payı
TCO (bugüne)         = Ünite yatırımı + üniteye bağlı işletme giderleri + atanmış personel maliyeti
TCO (plan, ömür boyu)= (Yatırım − hurda) + ünite aylık işletme maliyeti (amortisman hariç, genel gider payı dahil) × amortisman süresi
ROI (yıllık)         = Yıllık net kâr / Toplam yatırım × 100
Geri dönüş (ay)      = Toplam yatırım / Aylık faaliyet nakit akışı;  nakit akışı = Net kâr + Amortisman
                       (nakit akışı ≤ 0 ise "geri dönmüyor")
Başabaş ciro         = Sabit giderler / Katkı payı oranı;  katkı payı oranı = 1 − değişken gider oranı
Gerçekleşen değerler = son 3 tam ayın gelir tablosu ortalamasından
```

### 3.3 Personel maliyeti

```
Temel ücret          = Aylık brüt maaş  |  Saatlik ücret × normal saat
Normal saat          = Çalışma kayıtları (PiXeL FIELD / manuel) varsa toplamı, yoksa günlük saat × aylık gün
Fazla mesai          = Saatlik eşdeğer × fazla mesai saati × çarpan (varsayılan 1,5)
                       Saatlik eşdeğer = saatlik ücret | aylık maaş / aylık saat böleni (varsayılan 225)
Brüt (SGK matrahı)   = Temel ücret + Fazla mesai + Prim
İşveren SGK          = Brüt × işveren SGK oranı (varsayılan %22,75 – değiştirilebilir)
Yan haklar           = (Günlük yemek + günlük ulaşım) × çalışılan gün + diğer aylık yan haklar
Toplam işveren mal.  = Brüt + İşveren SGK + Yan haklar
Ay içinde giriş/çıkış: aylık maaş ve aylık yan haklar aktif gün oranıyla orantılanır
Avans                = ödeme kaydıdır, ayrıca gider yazılmaz (maliyet tahakkuktan gelir)
Personel kârlılığı   = Atanan gelir − Toplam işveren maliyeti;  ünite geliri çalışma saati payına göre
                       (kayıt yoksa ünite atamasına göre) personele dağıtılır
```

Gelir vergisi, damga vergisi, asgari ücret istisnası, teşvikler ve net maaş hesaplanmaz.

### 3.4 Reklam fiyatlandırma motoru

```
Saatte tekrar (ünite) = 3600 / Döngü süresi (sn)
Döngüdeki slot        = ⌊Döngü süresi / Spot süresi⌋
Yayın saati (ünite)   = Adet × { dakika: 1/60 | saat: 1 | gün: günlük saat | hafta: günlük saat × haftalık gün | ay: günlük saat × aylık gün }
                        (zaman dilimi seçilirse günlük saat = dilim süresi)
Liste fiyatı          = Baz fiyat (10 sn · 1 saat · 1 ünite) × Spot süresi çarpanı × Yayın saati × Ünite
                        × Bölge çarpanı × Zaman dilimi çarpanı × Dönem çarpanı
Etkin indirim         = 1 − (1 − paket%) × (1 − kurumsal özel%) × (1 − teklif%)
Net fiyat (KDV hariç) = Liste fiyatı × (1 − etkin indirim)
Doğrudan pay maliyeti = Ünite-saat maliyeti × Yayın saati × Ünite × (Spot / Döngü)
Tam maliyet           = Doğrudan pay maliyeti / Hedef doluluk         (boş kapasitenin maliyetini de taşır)
Minimum satış fiyatı  = Tam maliyet / (1 − Hedef marj − Satış komisyonu)
Kâr                   = Net fiyat × (1 − komisyon) − Tam maliyet;  Marj = Kâr / Net fiyat
Birim yayın maliyeti  = Tam maliyet / Toplam gösterim;  Toplam gösterim = Yayın saati × Saatte tekrar × Ünite
Azami indirim         = 1 − Minimum fiyat / Liste fiyatı
Ünite-saat maliyeti   = Baz senaryodaki ünite aylık maliyeti / (günlük saat × aylık gün)
```

**Uyarılar:** ⛔ *ZARAR* – net fiyat tam dolulukta bile doğrudan maliyeti karşılamıyor · ⚠ *ZARAR RİSKİ* – hedef
dolulukta zarar · ⚠ *Hedef marj altı* – net fiyat minimum satış fiyatının altında. İndirim değişince fiyat, maliyet,
kâr ve uyarılar anında yeniden hesaplanır.

**Kapasite ve çifte rezervasyon:** her rezervasyon *(tarih aralığı × saat aralığı × spot süresi)* olarak bir ünitede
yer kaplar. Bir ünitedeki eşzamanlı spot süreleri toplamı döngü süresini aşamaz. Kontrol kesindir: dikdörtgenlerin
üst üste binme toplamının en büyük değeri yalnızca rezervasyon başlangıç tarih/saatlerinde oluşabileceğinden bu noktalar
denetlenir. Aynı kampanyanın aynı ünitede çakışan ikinci rezervasyonu "çifte rezervasyon" olarak reddedilir; ağ türü
uyuşmayan ve pasif üniteye rezervasyon yapılamaz. İptal edilen kampanyalar kapasite ayırmaz, teklif aşamasındakiler ayırır.

```
Kapasite (dönem)  = Döngü süresi × günlük yayın saati × gün            [spot-saniye × saat]
Satılmış kapasite = Σ spot süresi × saat aralığı × dönemle kesişen gün
Doluluk           = Satılmış / Kapasite
```

### 3.5 Simülasyon

```
Ciro (tür)   = Ünite × aylık saat × (döngü / 10) × 10 sn birim fiyatı × doluluk × (1 − ort. indirim)
Doğrudan     = Walk ve Moto personel maliyeti (3.3) + yakıt + bakım + batarya + internet + satış komisyonu
Faaliyet     = Ofis personeli + diğer sabit genel giderler
Amortisman   = (Walk + Moto + ek yatırım) × (1 − hurda%) / amortisman süresi
Finansman    = Ortalama aylık faiz = (taksit × vade − kredi) / vade;  taksit = P·r / (1 − (1+r)^−n)
Başabaş doluluk = Başabaş ciro / Tam doluluk cirosu
Ünite maliyeti  = (türün doğrudan giderleri + türün amortismanı + ünite sayısına göre ortak gider payı) / ünite sayısı
İyimser  = doluluk ×1,30 · fiyat ×1,10 · operasyon giderleri ×0,95
Kötümser = doluluk ×0,60 · fiyat ×0,90 · operasyon giderleri ×1,10
```

"Fiyatlandırma maliyet tabanı" olarak işaretlenen senaryo, fiyat motorunun ünite-saat maliyetini ve Yatırım
ekranındaki plan değerlerini besler.

### 3.6 Fatura, KDV, vade

```
KDV = Net × KDV%  (kuruşa yuvarlanır);  Brüt = Net + KDV
Taksit tutarı = Brüt / taksit sayısı (son taksit yuvarlama farkını alır); vadeler ilk vadeden itibaren aylık
Tahsilatlar taksitlere ilk vadeden başlayarak (FIFO) dağıtılır; kalan > 0 ve vadesi geçmişse "gecikmiş"
Alacak yaşlandırma: vadesi gelmemiş / 0–30 / 31–60 / 61–90 / 90+ gün
Nakit tahmini = Bugünkü toplam nakit + vadesi gelen tahsilatlar − borçlar − düzenli ödemeler − tahmini bordro
                (gecikmiş kalemler ilk haftaya yazılır)
```

---

## 4. Varsayımlar ve örnek veriler

Aşağıdaki değerlerin **tamamı değiştirilebilir planlama varsayımlarıdır**, doğrulanmış muhasebe kaydı değildir.

| Varsayım | Değer | Nerede değişir |
|---|---|---|
| Yürüyen reklam ağı başlangıç yatırımı | **292.000 TL** (6 ünite) | Simülasyon → Yatırım; Yatırım → Yatırım kalemleri |
| Motosikletli reklam ağı başlangıç yatırımı | **1.330.450 TL** (5 motosiklet) | Simülasyon → Yatırım; Yatırım → Yatırım kalemleri |
| Envanter | 6 Walk + 5 Moto ünite | Yatırım → Reklam üniteleri |
| Döngü süresi | 120 sn | Ünite kartı, simülasyon |
| Günlük yayın / aylık gün / haftalık gün | 8 sa / 26 gün / 6 gün | Fiyatlandırma → Tarife ayarları |
| Baz fiyat (10 sn · 1 saat · 1 ünite) | Walk 85 TL, Moto 170 TL | Tarife ayarları |
| Spot süresi çarpanı | 5 sn 0,6 · 10 sn 1 · 15 sn 1,5 · 20 sn 2 · 30 sn 3 | Tarife ayarları |
| Dönem çarpanı | dakika 1,25 · saat 1 · gün 0,9 · hafta 0,8 · ay 0,7 | Tarife ayarları |
| Bölge / zaman dilimi çarpanları | Merkezi iş bölgesi 1,3 · AVM 1,2 · Akşam yoğun saat (17–21) 1,35 | Bölgeler, Zaman dilimleri |
| Paketler | Bronz, Silver, Gold, Platinum (paket indirimi %0–12) | Paketler |
| Hedef marj / hedef doluluk / komisyon | %20 / %45 / %5 | Tarife ayarları |
| İşveren SGK | %22,75 | Personel kartı, simülasyon |
| Kurumlar vergisi | %25 | Ayarlar |
| KDV | %20 | Ayarlar, her kayıtta ayrıca |
| USD/TRY | 51,3241 (TCMB, 18.12.2026) | Her gün TCMB'den otomatik güncellenir; Ayarlar → Genel |
| Ücretler, yakıt, bakım, batarya, internet, genel giderler | `app/finance.py → SIM_DEFAULTS` | Simülasyon merkezi |

**Örnek veriler.** İlk kurulumda tüm ekranları dolu göstermek için **ÖRNEK** etiketli kayıtlar oluşturulur
(1 şube, 11 ünite ve yatırım kalemleri, 3 hesap, 12 personel, 5 müşteri, kampanyalar, rezervasyonlar, faturalar,
tahsilatlar, giderler, borçlar, bütçe, PiXeL FIELD'dan gelmiş gibi çalışma kayıtları). Örnek kayıtlar
`is_sample = 1` alanıyla gerçek kayıtlardan ayrılır, her listede sarı **ÖRNEK** etiketi taşır; üst çubuktaki
"Örnek veriler" kutusuyla raporlardan hariç tutulur, Ayarlar → Örnek veriler ile kalıcı silinir (öncesinde otomatik
yedek alınır). Kullanıcının girdiği kayıtlar her zaman gerçek kayıttır. Örnek şube, müşteri ve personel adları
bilinçli olarak gerçek kişi/şirket adı içermez.

---

## 5. Güvenlik ve yetkilendirme

* Şifreler **scrypt** ile tuzlanarak saklanır; güçlü şifre kuralı (≥10 karakter, büyük/küçük harf, rakam).
* Oturum: rastgele jeton, veritabanında yalnızca SHA-256 özeti; `HttpOnly`, `SameSite=Strict` çerez, 12 saat ömür.
* 5 hatalı girişte hesap 15 dakika kilitlenir. Yeni kullanıcı ve sıfırlanan şifre ilk girişte değiştirilmek zorundadır.
* CSRF: tüm değiştirici istekler özel `X-PiXeL` başlığı ister. Sıkı **Content-Security-Policy**, `X-Frame-Options: DENY`.
* Roller: **Yönetici** (her şey) · **Finans** (finansal kayıt ve ayarlar) · **Satış** (müşteri, kampanya, rezervasyon) ·
  **İzleyici** (yalnızca görüntüleme). Yetki kontrolü sunucu tarafında yapılır.
* **İşlem geçmişi:** her oluşturma/güncelleme/silme, tahsilat/ödeme, ayar değişikliği, giriş, yedek ve geri yükleme
  önceki ve sonraki değerleriyle `audit_log` tablosuna yazılır; her kayıt formunda "İşlem geçmişi" düğmesi vardır.
* API anahtarları yalnızca bir kez gösterilir, özet olarak saklanır, iptal edilebilir.

## 6. Yedekleme

* **Otomatik:** sunucu açıkken her gün ayarlanan saatte (Europe/Istanbul) ve son yedek 24 saatten eskiyse
  başlangıçta. Son *N* otomatik yedek saklanır (varsayılan 14).
* **Manuel:** Ayarlar → Yedekleme → "Şimdi yedek al"; yedekler indirilebilir.
* **Geri yükleme:** bütünlük kontrolünden sonra yapılır; öncesinde mevcut durumun ayrı bir yedeği alınır.
* Yedekler SQLite çevrimiçi yedekleme API'siyle tutarlı anlık görüntüdür (`data/backups/`).

## 7. PiXeL FIELD entegrasyon API'si

Yönetici, Ayarlar → API anahtarları'ndan anahtar üretir. Tüm şema `http://<sunucu>/docs` (OpenAPI) adresindedir.

```http
POST /api/v1/field/work-logs
X-API-Key: pxf_...
Content-Type: application/json

{"records": [
  {"external_id": "FIELD-2026-000123", "employee_code": "P-W01", "unit_code": "W01",
   "date": "2026-12-01", "hours": 8, "overtime_hours": 1, "verified": true, "note": "Rota A"}
]}
```

Yanıt: `{"created": 1, "updated": 0, "errors": []}`

* `external_id` ile **idempotent**: aynı kayıt tekrar gelirse güncellenir, çift kayıt oluşmaz.
* Yalnızca `verified: true` (PiXeL FIELD'da doğrulanmış) kayıtlar kabul edilir.
* Personel `employee_code` (personel kartındaki "Sicil / FIELD kodu") ve ünite `unit_code` ile eşleştirilir.
* Hatalı kayıtlar diğerlerini engellemez; `errors` listesinde sıra numarası ve nedeniyle döner.
* Diğer uçlar: `GET /api/v1/field/health`, `GET /api/v1/field/employees`, `GET /api/v1/field/units`.

Gelen kayıtlar bordro maliyetinde (saatlik modelde ücrete, tüm modellerde fazla mesai ve yan haklara) ve personel
kârlılığında (ünite gelirinin saat payına göre dağıtımı) otomatik kullanılır.

## 8. Mimari

```
apps/pixel-finance/
├── app/
│   ├── main.py       FastAPI uç noktaları, güvenlik başlıkları, CSRF, yetki
│   ├── finance.py    Saf finansal formüller (test edilen çekirdek)
│   ├── money.py      Decimal yardımcıları
│   ├── services.py   İş kuralları: fiyat, kapasite, tahsilat/ödeme, bordro, raporlar
│   ├── schema.py     Veri modeli (tablolar, formlar ve doğrulama tek kaynaktan)
│   ├── crud.py       Şema güdümlü doğrulama, kayıt, silme, denetim izi
│   ├── db.py         SQLite (WAL), ayarlar, saat dilimi
│   ├── security.py   scrypt, oturum, roller, API anahtarları
│   ├── backup.py     Otomatik / manuel yedek ve geri yükleme
│   ├── exports.py    PDF teklif (reportlab), Excel (openpyxl)
│   └── seed.py       Başlangıç yapılandırması ve ÖRNEK veriler
├── static/           Bağımlılıksız arayüz (index.html, app.js, styles.css)
├── tests/            test_finance.py (formüller), test_api.py (API, güvenlik, iş kuralları)
└── docs/ekranlar/    Ekran görüntüleri
```

* **Veritabanı:** SQLite (WAL modu), tek dosya, kalıcı. Şehir/şube/bayilik tablosu ve kayıtlardaki `branch_id`
  ile çok şubeli yapıya hazırdır. Daha büyük ölçekte aynı şema PostgreSQL'e taşınabilir.
* **Arayüz:** derleme gerektirmeyen tek sayfa uygulama; masaüstü, iPad ve iPhone için duyarlı tasarım.
  Grafikler SVG, harici CDN yok.

### Ürün ve hizmet kataloğu, teklifler

**Ürün ve hizmet kataloğu** ekranı PiXeL X'in 2026 belgelerindeki fiyatlarla gelir (`app/catalog.py`, rakamlar belgelerden birebir):

| Belge | İçerik | Fiyat |
|---|---|---|
| Satış Fiyat Listesi 2026 | 6 iç mekân, 9 dış mekân LED Poster, 4 Küp LED Box | USD / adet, KDV hariç |
| LED Kiralama Kataloğu 2026 | P1.86 GOB iç mekân LED Poster: tekli düz 10.000 TL, katlanabilir 12.000 TL | TL / gün / adet, KDV hariç |
| Ajans Hizmetleri 2026 | Sosyal medya Paket A–D, video/drone/fotoğraf, tasarım ve web | TL, KDV hariç, peşin |

Katalog yalnızca boşken bir kez yüklenir ve gerçek kayıt sayılır (örnek veri silinince kaybolmaz); her kalem düzenlenebilir,
isteğe bağlı birim maliyet girilirse tekliflerde kâr gösterilir. **Teklifler** ekranında katalogdan satış, kiralama ve ajans kalemleri
tek teklifte birleştirilir; kiralama gün sayısı etkinlik tarihlerinden hesaplanır, USD fiyatlar teklif kuruyla TL'ye çevrilir.
Teklif kurumsal PDF olarak indirilir; kabul edilince “Faturala” alacak faturası oluşturur ve gelir, en büyük payı taşıyan türün
kategorisine (LED ekran satış / kiralama / ajans hizmet geliri) yazılır. Faturalanmış teklifin tutarı değiştirilemez.

```
Satır tutarı = miktar × gün (yalnız günlük kiralama) × birim fiyat × (1 − satır indirimi) × kur (para birimi farklıysa)
Toplam (KDV hariç) = Σ satır − genel indirim;  KDV = Σ satır payı × KDV oranı;  Genel toplam = toplam + KDV
Geçerlilik sonu = teklif tarihi + Ayarlar'daki süre (“3 iş günü”: hafta sonu sayılmaz)
```

### Döviz kuru (TCMB)

USD/TRY kuru her gün TCMB gösterge kurlarından (`tcmb.gov.tr/kurlar/today.xml`, ABD Doları döviz satış) otomatik çekilir
(`app/fx.py`). Üst çubuktaki kur düğmesi veya Ayarlar → Genel → “TCMB'den şimdi güncelle” anında günceller. İnternet yoksa
son kur korunur; kur elle de girilebilir (kaynak “Elle girildi” olarak işaretlenir). Otomatik güncelleme Ayarlar'dan kapatılabilir.

### Kurumsal kimlik

Kaynak: **“PiXeL X Ajans Hizmetleri 2026”** PDF'i. Değerler bu belgeden ölçülmüştür; tahmin edilmemiştir.

| Öğe | Değer | Nerede |
|---|---|---|
| Logo | PDF'teki vektör yolları birebir çıkarıldı (yeniden çizilmedi) | `static/brand/pixel-logo.svg`, `pixel-logo-dark.svg` |
| Zemin / yüzey / çizgi | `#06070C` / `#0F121B`, `#131A2B` / `#232A3B` | `static/styles.css` `:root` |
| Elektrik mavisi | `#1F7BFF` (açık ton `#3D8EFF`) | butonlar, vurgular, logo noktaları |
| Vurgu renkleri | camgöbeği `#22D3EE`, mor `#8B5CF6`, pembe `#EC4899` | başlık etiketleri, kart üst çizgileri, geçişli şerit |
| Metin | `#F4F6FB`, ikincil `#CFD6E6`, soluk `#9AA4BD` | |
| Yazı tipi | Poppins 400–700 (SIL OFL 1.1) | `static/fonts/` (web), `app/fonts/` (PDF) |
| Slogan / iletişim | “Görünürlük Gelecektir.”, sales@pixelxnetwork.com, www.pixelxnetwork.com, @pixelxnetwork | Ayarlar → Teklif belgesi |
| Teklif geçerliliği | 3 iş günü | Ayarlar → Teklif belgesi |

Grafiklerde gelir `#1F7BFF`, gider `#EC4899`'dur. Bu çift renk körlüğü simülasyonunda ayırt edilebilirlik testinden geçti.
Mavi–mor ve mavi–camgöbeği çiftleri bu testten geçemediği için veri serilerinde kullanılmaz.

## 9. Test sonuçları

`python3 -m pytest` → **35 passed** (Python 3.13.18, FastAPI 0.165, 2026-12-08).

| Dosya | Test | Doğrulanan |
|---|---|---|
| test_finance.py | test_decimal_no_float_drift | Decimal hassasiyeti, yarım-yukarı yuvarlama |
| | test_vat | KDV dahil/hariç |
| | test_currency_conversion | TL↔USD, sıfır kur hatası |
| | test_straight_line_depreciation | Aylık/dönemsel amortisman, ay başı kuralı, ömür sonu toplamı, defter değeri |
| | test_payroll_monthly_and_hourly | Aylık/saatlik ücret, fazla mesai, prim, SGK, yan haklar |
| | test_income_statement_layers | Brüt / faaliyet / vergi öncesi / net kâr, zarar durumunda vergi |
| | test_roi_payback_breakeven | ROI, geri dönüş, başabaş |
| | test_annuity | Kredi taksiti (100.000 TL, %12, 12 ay = 8.884,88 TL) |
| | test_loop_and_airtime | Döngü, tekrar, slot, dönem saatleri |
| | test_price_quote_and_warnings | Liste/net fiyat, maliyet, minimum fiyat, azami indirim, zarar ve marj uyarıları |
| | test_capacity_max_load_exact | Kesin kapasite hesabı, satılmış kapasite |
| | test_simulation_defaults_consistency | Maliyet kırılımı toplamı, 292.000 + 1.330.450 yatırım, başabaşta kâr ≈ 0 |
| | test_simulation_responds_to_inputs | Girdi değişimine tepki, kredi etkisi, negatif girdi reddi |
| | test_derive_scenarios | İyimser > gerçekçi > kötümser |
| test_api.py | test_requires_login, test_csrf_header_required | Oturum ve CSRF koruması |
| | test_dashboard_and_reports | Tüm raporlar, gelir tablosu iç tutarlılığı |
| | test_crud_validation_and_audit | Zorunlu alan, tekil alan, sayı doğrulaması, işlem geçmişi |
| | test_transaction_direction_rules | Kategori–yön kuralı, bakiye hesabı |
| | test_campaign_pricing_booking_capacity | Kampanya fiyatlama, çifte rezervasyon, kapasite aşımı, ağ türü uyuşmazlığı |
| | test_discount_recalculates_and_warns | İndirimle yeniden hesaplama ve zarar uyarısı |
| | test_invoice_installments_payments_and_receivables | Taksit planı, kapora/kısmi/tam tahsilat, fazla tahsilat reddi, bağlı hareket koruması |
| | test_payable_payment | Borç ödemesi, kategori kuralı |
| | test_roles_and_users | Zorunlu şifre değişimi, izleyici yetkileri, zayıf şifre reddi |
| | test_login_lockout | 5 hatalı denemede kilit |
| | test_field_api | API anahtarı, doğrulanmamış/bilinmeyen kayıt reddi, idempotent güncelleme |
| | test_simulation_endpoints | Simülasyon ve karşılaştırma uçları |
| | test_exports | Excel (.xlsx) ve PDF teklif |
| | test_quote_pdf_brand_and_editable_contact | PDF teklifte kurumsal Poppins yazı tipi gömülü; geçerlilik ve iletişim Ayarlar'dan değişir |
| | test_catalog_seeded_from_documents | Katalog fiyatları belgelerle birebir, örnek veri değil |
| | test_catalog_quote_rental_sale_agency_to_invoice | Kiralama+satış+ajans teklifi, kur, indirim, KDV, geçerlilik, PDF, faturalama, gelir türü |
| | test_tcmb_parse_and_update | TCMB bülteninden USD kuru, hata halinde eski kurun korunması, elle giriş kaynağı |
| | test_sample_toggle_and_delete_and_backup_restore | Örnek veri filtresi, yedek, geri yükleme, yol geçişi engeli |
| | test_settings_validation | Ayar doğrulaması |

Ayrıca Playwright ile masaüstü (1440 px), iPad Pro 11 ve iPhone 13 görünümünde tüm menüler açılıp konsol hatası
olmadığı; kampanya canlı fiyat önizlemesi, çifte rezervasyon engeli, tahsilat kaydı ve manuel yedek akışları denendi.

## 10. Bilinen sınırlar ve sonraki adımlar

* Resmi muhasebe, e-fatura/e-arşiv, e-defter, bordro (gelir/damga vergisi, net maaş) ve beyanname üretmez.
* PDF teklif, gömülü Poppins yazı tipiyle üretilir. Dosya bulunamazsa sırasıyla DejaVu Sans, Arial ve Helvetica kullanılır.
* Tek sunuculu SQLite; çok yüksek eşzamanlı yazma için PostgreSQL'e geçiş önerilir.
