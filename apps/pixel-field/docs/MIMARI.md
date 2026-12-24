# Mimari

## Genel bakış

```
Telefon (PWA, /personel)          Masaüstü/Tablet (/yonetim)          Saha cihazları (gelecek)
  IndexedDB kuyruk + SW                  │                              PiXeL Walk / Moto oynatıcı
        │  HTTPS + oturum çerezi          │                              X-Device-Key
        ▼                                 ▼                                   ▼
┌───────────────────────────────── Express API (Node.js 22) ─────────────────────────────────┐
│ /api/auth   /api/me (personel)   /api/admin (yönetim)   /api/ingest/v1   /api/finance/v1    │
│ RBAC · denetim kaydı · KVKK saklama zamanlayıcısı · yedekleme · simülatör (ayrı kaynak)     │
└────────────────────────────────────────────┬────────────────────────────────────────────────┘
                                             ▼
                          SQLite (WAL) · data/pixel-field.db · data/uploads · data/backups
                                             │ salt okunur API
                                             ▼
                                       PiXeL FINANCE (gelecek)
```

- **Sunucu:** Node.js 22, Express 5, yerleşik `node:sqlite`. Harici veritabanı sunucusu yok; tek dosya, kolay kurulum.
- **İstemci:** Derleme adımı olmayan ES modülleri, Leaflet harita, Lucide ikonlar. Personel ve yönetim aynı PWA içinde, ayrı rotalar ve ayrı giriş portalı. Personel hesabı yönetim portalına giremez (sunucuda da kontrol edilir).
- **PiXeL İş Yönetimi ile ilişki:** Yok. Ayrı klasör, ayrı veritabanı, ayrı port. Gelecekte bağlanması gerekirse yalnızca API üzerinden, salt okunur başlanmalıdır.

## Güvenlik

- Parolalar scrypt ile tuzlanıp özetlenir; parola gücü kuralı vardır.
- Oturum: 256 bit rastgele belirteç, veritabanında yalnızca SHA-256 özeti; `HttpOnly`, `SameSite=Strict` çerez, 12 saat.
- 5 hatalı girişte hesap 5 dakika kilitlenir.
- Roller: `admin` (her şey, dönem kilidini açma, denetim raporu, geri yükleme), `manager` (operasyon), `staff` (yalnızca kendi verisi).
- Fotoğraflara erişim sahiplik kontrolüyle; yükleme türü dosya imzasından doğrulanır, 3 MB sınırı.
- Güvenlik başlıkları (CSP, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`).
- Tüm yönetim işlemleri ve GPS geçmişi görüntüleme denetim kaydına yazılır.
- Cihaz ve finans anahtarları yalnızca özet olarak saklanır, oluşturulurken bir kez gösterilir.

## KVKK

| İlke | Uygulama |
|---|---|
| Amaçla sınırlılık | Konum yalnızca aktif mesaide ve molada değilken alınır; sunucu mesai dışı konumu reddeder |
| Veri minimizasyonu | Canlı harita mesai dışındaki personelin konumunu hiç döndürmez |
| Aydınlatma | İlk girişte aydınlatma metni gösterilir, onay zamanı kaydedilir |
| Saklama süresi | Konum 90, telemetri 180, mesaj 365, denetim kaydı 730 gün (Ayarlar'dan değişir); saatlik otomatik silme |
| İlgili kişi hakları | Personel kendi verisinin JSON dökümünü indirebilir |
| Erişim kontrolü | Rol tabanlı; GPS geçmişini kimin görüntülediği kayıt altında |

Not: Bu teknik önlemler hukuki değerlendirmenin yerine geçmez. Aydınlatma metni ve saklama süreleri hukuk danışmanı ile kesinleştirilmelidir.

## Gerçek ve simülasyon verisinin ayrılması

Ayrım arayüz seviyesinde değil, **veritabanı seviyesinde** zorunludur:

- `devices.source` (`hardware` | `simulation`) sonradan değiştirilemez (trigger).
- `device_telemetry.source`, cihazın kaynağıyla aynı olmak zorunda (trigger).
- `locations.source` (`gps` | `simulation`), mesainin konum kaynağıyla aynı olmak zorunda; bir mesaide iki kaynak karışamaz (trigger).
- Donanım alım uç noktası (`/api/ingest/v1`) yalnızca `hardware` cihaz anahtarını kabul eder.
- Simülatör yalnızca `simulation` kayıtlarına yazar; `PIXEL_SIMULATION=off` ile tamamen kapanır ve simülasyon konumu reddedilir.
- Hak edişteki km primi yalnızca gerçek GPS mesafesinden hesaplanır.
- Her ekranda `SİMÜLASYON` / `GERÇEK` rozeti.

## Çevrimdışı çalışma

1. Service Worker uygulama kabuğunu önbelleğe alır (API yanıtları önbelleğe alınmaz).
2. Bağlantı yokken her işlem (mesai, mola, konum, görev, rapor, arıza, izin, mesaj, SOS) IndexedDB kuyruğuna benzersiz `op_id` ve **gerçek oluş zamanıyla** yazılır.
3. Bağlantı gelince `/api/me/sync` ile sırayla gönderilir. Sunucu `op_id` ile tekrarları tanır (idempotent). 72 saatten eski veya gelecekteki zaman damgaları reddedilir.
4. Background Sync destekleyen tarayıcılarda (Android Chrome) sayfa kapalıyken de denenir; iOS'ta uygulama açıldığında gönderilir.

## Arka plan GPS: iOS/Android sınırları ve native öneri

**PWA ile sınır:** Tarayıcılar, sayfa arka plana alındığında veya ekran kilitlendiğinde konum izlemeyi durdurur. iOS Safari'de bu kesindir; Android Chrome'da da güvenilmezdir. Bu yüzden PWA, mesai başlat/bitir doğrulaması ve uygulama açıkken takip için uygundur, **ekran kapalıyken sürekli güzergâh takibi için uygun değildir.**

**Önerilen yol:** Personel uygulamasının native kabuğu. Sunucu API'si aynen kullanılır.

| Seçenek | Artı | Eksi |
|---|---|---|
| **React Native (Expo) + arka plan konum modülü** (önerilen) | Tek kod tabanı, mevcut API ve iş mantığı aynen, hızlı geliştirme | Arka plan konum modülü yapılandırması dikkat ister |
| Native Swift + Kotlin | En iyi pil ve kontrol | İki ayrı kod tabanı, maliyet |
| Capacitor (mevcut PWA'yı sarmak) | En hızlı geçiş | Arka plan konumu için yine native eklenti gerekir |

**Android:**
- Mesai süresince **Foreground Service** (`foregroundServiceType="location"`), kalıcı bildirim: "PiXeL FIELD: mesai aktif, konum paylaşılıyor". Mesai bitince servis durur. Bu, KVKK şeffaflığıyla da uyumludur.
- `ACCESS_FINE_LOCATION`; arka plan için `ACCESS_BACKGROUND_LOCATION` (Google Play gerekçe beyanı gerekir).
- Üretici pil optimizasyonları (Xiaomi, Huawei, Samsung) servisi öldürebilir; ilk kurulumda pil optimizasyonundan muaf tutma yönlendirmesi.

**iOS:**
- "Her zaman" konum izni ve `UIBackgroundModes: location`, `allowsBackgroundLocationUpdates = true`, `showsBackgroundLocationIndicator = true` (mavi gösterge).
- Uygulama kapatılırsa "significant location change" ile yeniden uyanma; hassasiyet düşer.
- Bölge izleme (geofence) uygulama başına **en fazla 20 bölge**; bölgeler dönüşümlü kaydedilmeli.
- App Store incelemesinde arka plan konum kullanım amacı açıkça gerekçelendirilmelidir.

**Ortak:** Konum yalnızca mesai aktifken alınır (sunucu da bunu zorunlu tutar). Gönderim 15–30 sn aralıkla, toplu ve çevrimdışı kuyruklu yapılır. Moto personelinde hız eşiği üzerindeyken arayüz kilitlenir; bildirimler sesli/sade tutulur.

## Saha kontrol ve sefer uyumu

**Veri modeli.** `timetable_entries` (ekran, güzergâh, ISO hafta günleri, başlangıç/bitiş saati, geçerlilik aralığı, isteğe bağlı güzergâh toleransı), `screen_checks` (madde başına `ok`/`fail`/`na`, batarya %, not, fotoğraf, açılan arıza), `incidents` (kategori, yayını etkiledi mi, başlangıç/bitiş, çözüm). Personel işlemleri diğer saha işlemleri gibi `client_id` ile idempotenttir ve çevrimdışı kuyruğa girer.

**Uyum hesabı** (`server/services/field.js → evaluate`), her sefer ve gün için:

1. *Mesai kapsamı*: sefer penceresinin, o ekranla (yoksa ekrana atanmış personelin ekransız) mesaisiyle kesişen kısmı, molalar düşülerek.
2. *Güzergâhta*: pencere içindeki konum kayıtlarından (doğruluk ≤ 100 m) güzergâh çizgisine uzaklığı toleranstan (varsayılan 150 m) küçük olanların oranı. Uzaklık yerel eşdikdörtgen izdüşümüyle, doğru parçalarına dik iz düşürülerek hesaplanır.
3. *Yayın*: oynatıcı telemetrisinde `screen_status = on` ve `player_status = playing` olan örneklerin oranı. Telemetri yoksa “—”.
4. *Kesinti*: “yayın durdu” işaretli aksaklıkların pencereyle kesişen süresi (çakışan aksaklıklar birleştirilerek).
5. *Sonuç*: kesinti pencerenin yarısını aşarsa veya personel onaylı izindeyse **Mazeretli**; mesai kapsamı %10'un altındaysa **Gerçekleşmedi**; konum yoksa **Konum yok**; kapsam ≥ %90 ve güzergâh/yayın oranları eşiğin (varsayılan %80) üzerindeyse **Uyumlu**; diğer durumlarda **Kısmi**.

Konum kaynağı (`gps` / `simulation` / karışık) her sonuçta ayrıca döner; panel ve raporlar simülasyonu ayrı rozetle gösterir.

**Otomatik bağlantılar.** Sorunlu kontrol maddesi, en ağır maddenin kategorisi ve önceliğiyle tek bir arıza kaydı açar. “Ekran açılıyor” veya “doğru içerik oynuyor” maddesi sorunluysa, o ekran için açık bir ekran/içerik aksaklığı yoksa yayın kesintisi de otomatik başlar. Simülatör, personelin o anki seferindeki güzergâhı izler.

## Mac'te kişisel kullanım

`scripts/mac-kur.sh` her şeyi kullanıcının ev klasörüne kurar (yönetici parolası gerekmez): `~/PiXeL-Field/{node,app,data,logs}`. Sunucu bir **LaunchAgent** (`~/Library/LaunchAgents/com.pixel.field.plist`, `RunAtLoad` + `KeepAlive`) olarak çalışır ve yalnızca `localhost:3000`'de dinler. `~/Applications/PiXeL FIELD.app`, `osacompile` ile üretilmiş küçük bir AppleScript uygulamasıdır: sunucu yanıt vermiyorsa hizmeti yeniden başlatır, ardından tarayıcıda paneli açar. Güncelleme hizmeti durdurur, veritabanının `VACUUM INTO` ile tutarlı bir yedeğini alır, yalnızca `app/` klasörünü yeniler ve hizmeti yeniden yükler; `data/` klasörüne dokunmaz. Şema değişiklikleri `CREATE TABLE IF NOT EXISTS` ve `INSERT OR IGNORE` ile eski veritabanına otomatik eklenir.

**Yedek kopyası.** `PIXEL_BACKUP_COPY_DIR` tanımlıysa her yedek oraya da kopyalanır (son 30). Kurulum betiği iCloud Drive varsa `iCloud Drive/PiXeL FIELD Yedekler`, yoksa `~/Documents/PiXeL FIELD Yedekler` klasörünü ayarlar. macOS, arka plan işlemlerinin bu klasörlere yazmasını gizlilik ayarlarıyla engelleyebilir. Bu durumda hata kaydedilir ve panelde gösterilir; asıl yedekler etkilenmez. Mac uzun süre kapalı kaldıysa günlük yedek, açılıştan bir dakika sonra telafi edilir.

**Gerçek veriye geçiş.** `POST /api/admin/system/clear-demo` (yalnızca sistem yöneticisi, “SİL” onayı ve yeni güçlü parola) önce güvenlik yedeği alır, ardından tek işlemde tüm operasyonel tabloları yabancı anahtar sırasına göre boşaltır, diğer kullanıcıları ve oturumlarını siler, simülasyonu ve demo modunu kapatır.

## Cihaz entegrasyonu (PiXeL Walk / Moto)

```
POST /api/ingest/v1/telemetry     X-Device-Key: <cihaz anahtarı>
{ "recorded_at": "2026-12-07T09:00:00Z", "battery_pct": 76, "voltage": 24.1,
  "temperature_c": 38, "screen_status": "on", "player_status": "playing", "campaign": "..." }

GET  /api/ingest/v1/ping           X-Device-Key: <cihaz anahtarı>
```

Cihaz anahtarı yönetim panelinde Araçlar → Cihazlar'dan oluşturulur veya yenilenir. Oynatıcı yazılımı doğrudan bu API'ye yazamıyorsa, araya küçük bir **adaptör** (oynatıcı API'sini okuyup bu formata çeviren servis) konur. Bunun için oynatıcının protokol belgesi gerekir.

## PiXeL FINANCE API

Salt okunur, `X-Api-Key` ile (`finance:read` yetkisi):

- `GET /api/finance/v1/payroll?period=2026-11`: yalnızca **onaylı** dönemlerin brüt hak edişleri
- `GET /api/finance/v1/advances?period=2026-11`
- `GET /api/finance/v1/staff`

SGK primi, gelir/damga vergisi ve net ücret FINANCE tarafında hesaplanmalıdır.

## Üretime geçiş önerileri

1. HTTPS ve alan adı (ör. `field.pixel...`), ters vekil (Caddy/nginx).
2. Çok kullanıcılı yük için **PostgreSQL + PostGIS** (konum sorguları, bölge hesapları). Şema bire bir taşınabilir.
3. Fotoğraflar için nesne depolama (S3 uyumlu), şifreli yedekler ve sunucu dışı kopya.
4. Lisanslı harita karosu sağlayıcısı.
5. Push bildirim: Web Push (VAPID), native uygulamada APNs/FCM.
6. Gerçek zamanlı güncelleme için yoklama (polling) yerine WebSocket/SSE.
7. Kurumsal kimlik: logo, yazı tipi, ikonlar.
8. İsteğe bağlı iki aşamalı doğrulama (yöneticiler için).
