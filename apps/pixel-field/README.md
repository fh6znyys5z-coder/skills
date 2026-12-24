# PiXeL FIELD

> **Taşındı.** Uygulamanın güncel kodu artık gizli **fh6znyys5z-coder/PiXeL-Saha-Kontrol** deposundadır. Bu klasör eski kopyadır ve yakında kaldırılacaktır. `scripts/mac-kur.sh` yalnızca köprü olarak tutulur: GitHub erişim anahtarını sorar, kodu yeni depodan indirir ve kurulumu orada sürdürür.

**PiXeL Digital Display Network** için saha operasyonu ve personel yönetim uygulaması: çalışan prototip.
*Görünürlük Gelecektir.*

- **Personel uygulaması** (`/personel`): mobil öncelikli PWA. Mesai, mola, GPS doğrulama, görev ve güzergâh, fotoğraflı saha raporu, batarya, arıza, izin, hak ediş, duyuru, mesaj, SOS, çevrimdışı kayıt.
- **Yönetim paneli** (`/yonetim`): masaüstü ve tablet öncelikli. Canlı saha haritası, personel ve araç, görev ve güzergâh, vardiya takvimi, devam, performans, prim, arıza ve bakım, izin onayı, toplu bildirim, Excel/PDF rapor, denetim kaydı, yedekleme.

Mevcut **PiXeL İş Yönetimi** uygulamasından tamamen bağımsızdır: ayrı klasör, ayrı veritabanı dosyası ve ayrı port kullanır, ona hiçbir bağlantı veya değişiklik yapmaz.

---

## Kurulum

Gereken: **Node.js 22.13 veya üzeri** (yerleşik SQLite için). Harici veritabanı sunucusu gerekmez.

```bash
cd apps/pixel-field
npm install
npm start            # http://localhost:3000
```

Veritabanı ilk açılışta boşsa örnek veriler otomatik yüklenir. Örnek verileri sıfırdan üretmek için:

```bash
npm run seed         # data/pixel-field.db dosyasını silip yeniden üretir
```

| Adres | Açıklama |
|---|---|
| `http://localhost:3000/` | Portal seçimi |
| `http://localhost:3000/personel` | Personel uygulaması |
| `http://localhost:3000/yonetim` | Yönetim paneli |

### Mac'te tek komutla kurulum

Terminal'e yapıştırın (yönetici parolası istemez, Node.js'i de kendisi indirir):

```bash
curl -fsSL https://raw.githubusercontent.com/fh6znyys5z-coder/skills/claude/gifted-fermat-4khgrq/apps/pixel-field/scripts/mac-kur.sh | bash
```

Kurulum `~/PiXeL-Field` klasörüne yapılır. Kurulumdan sonra:

- **Arka planda çalışır.** Mac her açıldığında sunucu kendiliğinden başlar; Terminal penceresi açık kalmak zorunda değildir (LaunchAgent `com.pixel.field`).
- **PiXeL FIELD** uygulama simgesi `~/Applications` klasörüne ve masaüstüne eklenir. Dock'a sürükleyebilirsiniz; tıklayınca yönetim paneli açılır. Safari'de *Dosya → Dock'a Ekle* ile ayrı pencere olarak da kullanılabilir.
- **PiXeL FIELD Güncelle** (masaüstü): verileri koruyarak en son sürümü kurar. Önce yedek alır.
- **PiXeL FIELD iPad Bağlantısı** (masaüstü): iPad için geçici HTTPS adresi verir.
- Günlük yedeğin bir kopyası **iCloud Drive → PiXeL FIELD Yedekler** klasörüne yazılır (iCloud yoksa *Belgeler*). macOS gizlilik ayarları buna izin vermezse uyarı *Ayarlar → Sistem* kartında görünür; asıl yedekler `~/PiXeL-Field/data/backups` içinde alınmaya devam eder.
- Kayıtlar: `~/PiXeL-Field/logs/`. Kaldırmak için: `launchctl bootout gui/$(id -u)/com.pixel.field`, ardından `~/Library/LaunchAgents/com.pixel.field.plist`, `~/Applications/PiXeL FIELD.app` ve `~/PiXeL-Field` silinir.

### Gerçek kullanıma geçiş

1. **Ayarlar → Gerçek kullanıma geç → Demo verilerini temizle**: örnek kişiler ve kayıtlar silinir, sizin hesabınız kalır ve yeni parola belirlersiniz. Önce otomatik yedek alınır.
2. **Ayarlar → Excel'den aktarım**: şablonu indirin, *Personel* ve *Ekranlar* sayfalarını doldurup yükleyin. Önce kontrol edilir, onaylayınca kaydedilir. Geçici parolalar bir kez gösterilir.
3. **Görev ve güzergâh**: güzergâhları haritaya çizin. **Sefer tarifesi**: her ekranın gün ve saatlerini girin.
4. **Ayarlar → Kurumsal kimlik**: logo (SVG/PNG) ve yazı tipi dosyanızı yükleyin.

### Demo hesapları (örnek veri)

| Hesap | Personel no | Parola |
|---|---|---|
| Sistem yöneticisi | `ADM001` | `Admin2026!` |
| Operasyon müdürü | `YNT001` | `Yonetim2026!` |
| PiXeL Walk personeli (6 kişi) | `PW001` … `PW006` | `Saha2026!` |
| PiXeL Moto personeli (5 kişi) | `PM001` … `PM005` | `Saha2026!` |

Giriş ekranlarında tek tıkla giriş için demo butonları vardır. `PW001` ve `PM005` mesaiye başlamamış durumdadır; mesai akışını bu hesaplarla deneyin. Diğerleri simülasyonla "sahada" görünür. Kişiler kurgusaldır. Ücret ve prim tutarları **örnek değerdir** ve yönetim panelinden değiştirilebilir.

Demo entegrasyon anahtarları (donanım cihazı ve PiXeL FINANCE) `data/demo-anahtarlar.txt` dosyasına yazılır.

### Ortam değişkenleri

| Değişken | Varsayılan | Açıklama |
|---|---|---|
| `PORT` | `3000` | HTTP portu |
| `PIXEL_DATA_DIR` | `./data` | Veritabanı, yedek ve fotoğraf klasörü |
| `PIXEL_DB` | `data/pixel-field.db` | Veritabanı dosyası |
| `PIXEL_TRUST_PROXY` | — | Ters vekil arkasında vekil sayısı (Render için `1`); HTTPS çerezleri için gerekir |
| `PIXEL_SIMULATION` | açık | `off` verilirse simülatör hiç çalışmaz ve simülasyon konumu reddedilir |
| `PIXEL_BACKUP_COPY_DIR` | — | Her yedeğin kopyalanacağı ikinci klasör (ör. iCloud Drive). Son 30 kopya tutulur |

### Bilgisayarsız deneme (GitHub Codespaces, yalnızca tarayıcıdan)

1. GitHub'a giriş yapmış tarayıcıda açın: `https://codespaces.new/fh6znyys5z-coder/skills/tree/claude/gifted-fermat-4khgrq`
2. **Create codespace** → birkaç dakika içinde kurulum (`.devcontainer/devcontainer.json`) biter ve sunucu kendiliğinden başlar.
3. **Ports** sekmesinde 3000 portunun adresini (`…app.github.dev`) açın, sonuna `/yonetim` veya `/personel` ekleyin.

Codespace 30 dakika boş kalınca durur; ücretsiz kotası aylıktır. Port adresi varsayılan olarak yalnızca sizin GitHub oturumunuzla açılır.

### Bilgisayarsız yayın (Render, yalnızca tarayıcıdan)

1. render.com'da ücretsiz hesap açın → **New → Web Service → Public Git Repository**.
2. Depo adresi: `https://github.com/fh6znyys5z-coder/skills`, dal: `claude/gifted-fermat-4khgrq`.
3. Root Directory `apps/pixel-field`, Build `npm install`, Start `npm start`, plan **Free**.
4. Ortam değişkenleri: `NODE_VERSION=22`, `PIXEL_TRUST_PROXY=1`.

Ücretsiz planda disk geçicidir: sunucu her yeniden başladığında örnek veriler sıfırdan yüklenir. Sunucu 15 dakika boş kalırsa uyur, ilk açılış yaklaşık 1 dakika sürer. Adres herkese açıktır ve demo parolaları bilinir; yalnızca deneme için kullanın.

### Telefona kurulum (PWA)

PWA kurulumu ve konum izni için tarayıcılar **HTTPS** ister (`localhost` hariç). Telefonda denemek için sunucuyu HTTPS arkasında yayınlayın (ör. Caddy/nginx + Let's Encrypt). Sonra:

- **iPhone**: Safari'de Paylaş → Ana Ekrana Ekle
- **Android**: Chrome menüsü → Uygulamayı yükle

## Testler

```bash
npm test             # 31 API/iş kuralı testi (node:test, geçici veritabanı)
npm run e2e          # 36 adımlı uçtan uca tarayıcı testi (Playwright + Chromium)
```

`npm run e2e` için Playwright ve Chromium kurulu olmalıdır (`npm i -D playwright && npx playwright install chromium`). Ekran görüntüleri `test-results/screens/` klasörüne yazılır. Son sonuçlar için: [docs/TEST_SONUCLARI.md](docs/TEST_SONUCLARI.md).

## Belgeler

- [docs/DURUM.md](docs/DURUM.md): özelliklerin durumu (çalışan / simülasyon / gerçek donanım veya sunucu gerektiren)
- [docs/MIMARI.md](docs/MIMARI.md): mimari, güvenlik, KVKK, arka plan GPS ve native uygulama önerisi, API
- [docs/TEST_SONUCLARI.md](docs/TEST_SONUCLARI.md): test sonuçları

## Klasör yapısı

```
server/            Express API + SQLite
  db.js            şema, trigger'lar (gerçek/simülasyon ayrımı), ayarlar
  auth.js          scrypt parola, oturum, rol yetkisi, API anahtarı, denetim kaydı
  routes/          auth, staff (/api/me), admin (/api/admin), integrations (ingest + finance)
  services/        shifts, hr (devam/performans/prim), ops (saha işlemleri + çevrimdışı senkron),
                   live, reports (xlsx/pdf), simulator, maintenance (KVKK temizliği, yedek + kopya),
                   field (sefer tarifesi, uyum hesabı, ekran kontrolü, aksaklık), brand (logo/yazı tipi)
  routes/admin-field.js  tarife, saha durumu, aksaklık, demo temizliği, Excel aktarımı, kurumsal kimlik
  seed.js          örnek veri
public/            PWA (derleme adımı yok; ES modülleri)
  js/staff.js      personel uygulaması
  js/admin.js      yönetim paneli
  js/admin-field.js  saha durumu, sefer tarifesi, kontrol/aksaklık kayıtları, ayarlardaki geçiş araçları
  js/queue.js      IndexedDB çevrimdışı kuyruk (sayfa + Service Worker)
  sw.js            Service Worker
tests/             api.test.js, field.test.js, e2e/smoke.js
scripts/mac-kur.sh tek komutla Mac kurulumu, arka plan hizmeti, güncelleme
```

## Kurumsal kimlik notu

Logo ve kurumsal yazı tipi verilmediği için **yeniden çizilmedi veya tahmin edilmedi**. Yazılı "PiXeL FIELD" işareti ve uygulama ikonu (`public/icons/`) geçici yer tutuculardır; yazı tipi sistem fontudur. Renkler verilen kurumsal palettir: siyah, beyaz, #168BFF.

Kendi logonuzu ve yazı tipinizi **Ayarlar → Kurumsal kimlik** bölümünden yükleyebilirsiniz; yüklenen dosyalar `data/brand/` klasöründe saklanır ve güncellemelerde korunur. Ana ekran/Dock ikonunun (`public/icons/`) değişmesi için logo dosyasının iletilmesi gerekir.
