# Test sonuçları

Çalıştırma tarihi: 24 Aralık 2026 (sürüm 0.2.0). Ortam: Linux, Node.js 22, Chromium (Playwright).

## API ve iş kuralı testleri: `npm test`

**31/31 başarılı** (`api.test.js` 20 + `field.test.js` 11). Her test dosyası kendi geçici veritabanını kullanır.

| # | Test | Sonuç |
|---|---|---|
| 1 | Örnek veri: 6 Walk + 5 Moto personel, 11 araç | ✔ |
| 2 | Kimlik doğrulama: hatalı parola, kilitleme, parola özeti | ✔ |
| 3 | Rol tabanlı yetki: personel yönetim API'sine ve yönetim portalına erişemez | ✔ |
| 4 | Mesai: GPS doğrulaması, bölge kontrolü, mola, konum yalnızca mesai içinde | ✔ |
| 5 | Mesai: bölge dışı başlangıç işaretlenir ve yöneticiye bildirilir | ✔ |
| 6 | Canlı harita: mesai dışındaki personelin konumu döndürülmez | ✔ |
| 7 | Görev atama → personel başlatır → tamamlar → yöneticiye bildirim | ✔ |
| 8 | İzin talebi → çakışma kontrolü → yönetici onayı → devamsızlık sayılmaz | ✔ |
| 9 | Prim hesaplama: fazla mesai, görev primi, avans, kesinti ve onay kilidi | ✔ |
| 10 | Prim: haftalık 45 saat üzeri fazla mesai (ay sınırını aşan hafta dâhil) | ✔ |
| 11 | Arıza bildirimi (fotoğraflı) → yönetici çözer → personele bildirim | ✔ |
| 12 | Çevrimdışı senkronizasyon: idempotent, zaman damgası korunur, kalıcı hata raporlanır | ✔ |
| 13 | Gerçek donanım ve simülasyon verileri ayrı tutulur (DB + API) | ✔ |
| 14 | KVKK: kişisel veri dökümü, saklama süresi temizliği | ✔ |
| 15 | Raporlar: Excel (.xlsx) ve PDF üretimi, Türkçe karakterler | ✔ |
| 16 | PiXeL FINANCE API: anahtarla yalnızca onaylı hak edişler | ✔ |
| 17 | Yönetim: personel ekleme, pasifleştirme, araç atama kuralları, denetim kaydı | ✔ |
| 18 | Vardiya planı → geç kalma ve devamsızlık tespiti | ✔ |
| 19 | Yedekleme ve geri yükleme | ✔ |
| 20 | Europe/Istanbul zaman yardımcıları | ✔ |
| 21 | Geometri: noktanın güzergâha uzaklığı | ✔ |
| 22 | Örnek veri: her ekran için sefer tarifesi, kontroller ve aksaklıklar | ✔ |
| 23 | Sefer tarifesi: doğrulama, çakışma, birim uyumu, pasifleştirme | ✔ |
| 24 | Sefer uyumu: mesai, güzergâh sapması ve yayın kesintisi değerlendirmesi | ✔ |
| 25 | Ekran kontrolü: sorunlu madde arıza ve yayın kesintisi açar, idempotent | ✔ |
| 26 | Aksaklık: personel bildirir, yönetici bildirim alır, başkası kapatamaz, yönetici düzenler | ✔ |
| 27 | Yeni raporlar: sefer uyumu, aksaklık, ekran kontrolü (Excel + PDF) | ✔ |
| 28 | Kurumsal kimlik: logo yalnızca yüklenince kullanılır, zararlı SVG reddedilir | ✔ |
| 29 | Yedek kopyası (iCloud klasörü) ve günlük yedek telafisi | ✔ |
| 30 | Excel aktarımı: şablon, kontrol (hatalar), kayıt ve tek seferlik parolalar | ✔ |
| 31 | Gerçek veriye geçiş: demo verileri temizlenir, yönetici kalır, yedek alınır | ✔ |

## Uçtan uca tarayıcı testi: `npm run e2e`

**36/36 adım başarılı.** Gerçek Chromium'da; personel iPhone 13 ve Pixel 7 öykünmesiyle, yönetim 1440×900 masaüstü ve iPad ile.

| # | Adım | Sonuç |
|---|---|---|
| 1 | Karşılama ekranı | ✔ |
| 2 | Personel girişi (PW001) | ✔ |
| 3 | KVKK aydınlatma onayı | ✔ |
| 4 | Mesai başlatma (simülasyon konumu, bölge doğrulama) | ✔ |
| 5 | Mola başlat / bitir | ✔ |
| 6 | Görev başlat ve tamamlandı bildirimi | ✔ |
| 7 | Fotoğraflı arıza bildirimi | ✔ |
| 8 | Ekran kontrol listesi (mesai başı) | ✔ |
| 9 | Aksaklık bildir ve giderildi olarak kapat | ✔ |
| 10 | İzin talebi oluşturma | ✔ |
| 11 | Çevrimdışı batarya kaydı + otomatik senkronizasyon | ✔ |
| 12 | Hak ediş ekranı | ✔ |
| 13 | Yöneticiye mesaj | ✔ |
| 14 | Mesaiyi bitir | ✔ |
| 15 | Aydınlık tema | ✔ |
| 16 | PM001 girişi ve sürüş kilidi kontrolü | ✔ |
| 17 | Personel hesabı yönetim paneline giremez | ✔ |
| 18 | Yönetici girişi (ADM001) ve genel bakış | ✔ |
| 19 | Canlı saha haritası | ✔ |
| 20 | Personel listesi ve yeni personel | ✔ |
| 21 | Görev atama (PW001, günlük, güzergâhlı) | ✔ |
| 22 | Vardiya planlama takvimi | ✔ |
| 23 | Mesai kayıtları ve GPS geçmişi | ✔ |
| 24 | Performans analizi | ✔ |
| 25 | İzin onayı | ✔ |
| 26 | Arıza çözümü | ✔ |
| 27 | Saha durumu: sefer uyumu, açık aksaklıklar, kontrol bekleyenler | ✔ |
| 28 | Sefer tarifesi: haftalık görünüm ve yeni sefer | ✔ |
| 29 | Kontrol ve aksaklık kayıtları, sefer uyumu sekmesi | ✔ |
| 30 | Prim hesaplama, avans ve dönem onayı | ✔ |
| 31 | Excel ve PDF rapor indirme | ✔ |
| 32 | Toplu bildirim ve mesaj yanıtı | ✔ |
| 33 | Araç ve cihaz telemetrisi (simülasyon/gerçek ayrımı) | ✔ |
| 34 | Ayarlar (gerçek kullanıma geçiş, kurumsal kimlik), yedekleme ve denetim kaydı | ✔ |
| 35 | Tablet görünümü (iPad) | ✔ |
| 36 | Tarayıcı konsolunda JS hatası yok | ✔ |

Ekran görüntüleri `test-results/screens/` klasörüne yazılır (git'e eklenmez; `npm run e2e` ile yeniden üretilir).

## Bilinen sınırlar

- Test ortamında internet olmadığı için OpenStreetMap karoları yüklenmedi; harita işaretçileri, güzergâhlar ve bölgeler çizildi, haritada "karolar yüklenemedi" uyarısı göründü.
- Mac kurulum betiği (`scripts/mac-kur.sh`) Linux'ta uçtan uca denendi: Node indirme ve doğrulama, kod indirme, bağımlılıklar, başlatıcılar, güncelleme öncesi yedek. **macOS'a özgü kısımlar (LaunchAgent, `osacompile` ile uygulama simgesi, iCloud klasörü) gerçek bir Mac'te bu ortamdan denenemedi.**
- GPS testleri tarayıcı konum öykünmesi ve simülasyonla yapıldı. Gerçek telefon GPS'i ve gerçek cihaz telemetrisi bu ortamda test edilemedi.
