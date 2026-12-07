# Test sonuçları

Çalıştırma tarihi: 7 Aralık 2026. Ortam: Linux, Node.js 22, Chromium (Playwright).

## API ve iş kuralı testleri: `npm test`

**20/20 başarılı.** Her test kendi geçici veritabanını kullanır.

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

## Uçtan uca tarayıcı testi: `npm run e2e`

**31/31 adım başarılı.** Gerçek Chromium'da; personel iPhone 13 ve Pixel 7 öykünmesiyle, yönetim 1440×900 masaüstü ve iPad ile.

| # | Adım | Sonuç |
|---|---|---|
| 1 | Karşılama ekranı | ✔ |
| 2 | Personel girişi (PW001) | ✔ |
| 3 | KVKK aydınlatma onayı | ✔ |
| 4 | Mesai başlatma (simülasyon konumu, bölge doğrulama) | ✔ |
| 5 | Mola başlat / bitir | ✔ |
| 6 | Görev başlat ve tamamlandı bildirimi | ✔ |
| 7 | Fotoğraflı arıza bildirimi | ✔ |
| 8 | İzin talebi oluşturma | ✔ |
| 9 | Çevrimdışı batarya kaydı + otomatik senkronizasyon | ✔ |
| 10 | Hak ediş ekranı | ✔ |
| 11 | Yöneticiye mesaj | ✔ |
| 12 | Mesaiyi bitir | ✔ |
| 13 | Aydınlık tema | ✔ |
| 14 | PM001 girişi ve sürüş kilidi kontrolü | ✔ |
| 15 | Personel hesabı yönetim paneline giremez | ✔ |
| 16 | Yönetici girişi (ADM001) ve genel bakış | ✔ |
| 17 | Canlı saha haritası | ✔ |
| 18 | Personel listesi ve yeni personel | ✔ |
| 19 | Görev atama (PW001, günlük, güzergâhlı) | ✔ |
| 20 | Vardiya planlama takvimi | ✔ |
| 21 | Mesai kayıtları ve GPS geçmişi | ✔ |
| 22 | Performans analizi | ✔ |
| 23 | İzin onayı | ✔ |
| 24 | Arıza çözümü | ✔ |
| 25 | Prim hesaplama, avans ve dönem onayı | ✔ |
| 26 | Excel ve PDF rapor indirme | ✔ |
| 27 | Toplu bildirim ve mesaj yanıtı | ✔ |
| 28 | Araç ve cihaz telemetrisi (simülasyon/gerçek ayrımı) | ✔ |
| 29 | Ayarlar, yedekleme ve denetim kaydı | ✔ |
| 30 | Tablet görünümü (iPad) | ✔ |
| 31 | Tarayıcı konsolunda JS hatası yok | ✔ |

Ekran görüntüleri `test-results/screens/` klasörüne yazılır (git'e eklenmez; `npm run e2e` ile yeniden üretilir).

## Bilinen sınırlar

- Test ortamında internet olmadığı için OpenStreetMap karoları yüklenmedi; harita işaretçileri, güzergâhlar ve bölgeler çizildi, haritada "karolar yüklenemedi" uyarısı göründü.
- GPS testleri tarayıcı konum öykünmesi ve simülasyonla yapıldı. Gerçek telefon GPS'i ve gerçek cihaz telemetrisi bu ortamda test edilemedi.
