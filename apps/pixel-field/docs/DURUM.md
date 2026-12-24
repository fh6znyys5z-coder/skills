# Özellik durumu

Bu belge, prototipte **neyin gerçekten çalıştığını**, neyin **simülasyonla** gösterildiğini ve neyin **gerçek donanım veya sunucu bağlantısı gerektirdiğini** açıkça listeler.

Göstergeler:
- ✅ **Çalışıyor**: uçtan uca gerçek kodla çalışır, veritabanına kalıcı yazar, testle doğrulandı.
- 🟦 **Simülasyon**: altyapı gerçek, ama veri kaynağı simülatördür. Ekranda `SİMÜLASYON` rozetiyle işaretlenir.
- 🟧 **Gerçek donanım/sunucu gerekli**: kodu veya arayüzü hazır, devreye almak için dış bağlantı ya da altyapı gerekir.
- ⬜ **Kapsam dışı**: bu teslimde yapılmadı.

## Personel uygulaması

| Özellik | Durum | Not |
|---|---|---|
| Güvenli giriş, profil, personel no | ✅ | scrypt parola, HttpOnly oturum çerezi, 5 hatalı denemede 5 dk kilit |
| Mesai başlat/bitir | ✅ | Vardiya planına göre geç kalma otomatik hesaplanır |
| GPS doğrulamalı mesai | ✅ / 🟧 | Tarayıcı konumu (Geolocation API) ile çalışır, bölge (geofence) kontrolü yapılır. Telefonda HTTPS gerekir. Konum alınamazsa "simülasyon konumu" ile başlatılır ve kayıt `simulation` olarak işaretlenir |
| Mola, fazla mesai | ✅ | Haftalık 45 saat üzeri fazla mesai, ×1,5 |
| Günlük/haftalık/aylık görevler | ✅ | Tekrarlayan görev oluşturma, başlat/tamamla |
| Harita üzerinde güzergâh | ✅ / 🟧 | Güzergâh çizimi çalışır. Harita karoları OpenStreetMap'ten gelir, internet gerekir |
| Görev tamamlandı bildirimi | ✅ | Uygulama içi bildirim (push değil) |
| Fotoğraflı saha raporu | ✅ | Kamera/galeri, istemcide sıkıştırma, sunucuda tür ve boyut kontrolü |
| Batarya değişim kaydı | ✅ | |
| Ekran/cihaz arıza bildirimi | ✅ | Fotoğraflı, öncelikli, yönetici çözünce personele bildirim |
| Maaş, prim, avans, hak ediş | ✅ | Brüt hesap; SGK ve vergi hesaplanmaz (bkz. aşağı) |
| İzin talebi | ✅ | Çakışma kontrolü, onay/ret, onaylı izin devamsızlık sayılmaz |
| Duyurular, yöneticiyle mesajlaşma | ✅ | Uygulama içi; anlık iletim için sayfa yoklaması (polling) |
| SOS / acil durum | ✅ / 🟧 | Yöneticilere anında uygulama içi alarm ve konum. **112 veya SMS ile entegre değildir**; uygulama, hayati tehlikede ayrıca 112’yi aramayı hatırlatır |
| Çevrimdışı kayıt ve senkronizasyon | ✅ | IndexedDB kuyruğu, Background Sync (destekleyen tarayıcılarda), tekrar gönderimde çift kayıt oluşmaz |
| Moto sürüş kilidi | ✅ | Hız 8 km/sa üzerindeyken etkileşim kilitlenir, SOS açık kalır |
| Arka planda (ekran kapalı) GPS takibi | 🟧 | **PWA ile mümkün değil.** Native uygulama gerekir, bkz. [MIMARI.md](MIMARI.md) |
| Push bildirim (uygulama kapalıyken) | 🟧 | Web Push / APNs / FCM sunucu anahtarları gerekir; şu an yalnızca uygulama içi bildirim |

## Yönetim paneli

| Özellik | Durum | Not |
|---|---|---|
| Canlı saha haritası, durumlar (aktif, molada, görevde, sinyal yok, çevrim dışı) | ✅ / 🟦 | Örnek personelin konumları simülatörden gelir |
| Personel ekleme, düzenleme, pasifleştirme, parola sıfırlama | ✅ | |
| Araç ve cihaz atama | ✅ | Bir araç aynı anda tek personele atanır |
| Görev ve güzergâh oluşturma | ✅ | Haritaya tıklayarak güzergâh çizimi |
| Vardiya planlama takvimi | ✅ | Haftalık görünüm |
| Geç kalma ve devamsızlık raporu | ✅ | |
| Performans analizi | ✅ | Görev tamamlama %50, dakiklik %30, devam %20 |
| Toplam çalışma saati, kat edilen mesafe | ✅ | Mesafe yalnızca GPS izinden; simülasyon km ayrı gösterilir |
| Maaş ve prim hesaplama, dönem onayı/kilidi | ✅ | Tüm oranlar Ayarlar'dan değiştirilebilir |
| Arıza ve bakım yönetimi | ✅ | |
| İzin onayı | ✅ | Ret için gerekçe zorunlu |
| Toplu bildirim, duyuru | ✅ | Uygulama içi |
| Excel ve PDF rapor | ✅ | Devam, performans, hak ediş, arıza, izin, denetim |
| Denetim kaydı (audit log) | ✅ | Giriş, değişiklik, GPS geçmişi görüntüleme dâhil |
| Yedekleme ve geri yükleme | ✅ | Günlük otomatik yedek (son 14), indirme, doğrulamalı geri yükleme |
| PiXeL FINANCE API | ✅ | Salt okunur, API anahtarlı, yalnızca onaylı dönemler |

## Saha kontrol (sürüm 0.2)

| Özellik | Durum | Not |
|---|---|---|
| Sefer/güzergâh tarifesi (hangi ekran, hangi gün, saat kaçta, hangi güzergâhta) | ✅ | Haftalık görünüm, geçerlilik tarihleri, çakışma ve Walk/Moto güzergâh uyumu kontrolü, pasifleştirme |
| Sefer uyumu (plana uyuldu mu?) | ✅ / 🟦 | Her sefer için mesaide geçen süre, güzergâha yakınlık (tolerans varsayılan 150 m), ekran yayın oranı, yayın kesintisi ve geç başlama hesaplanır. Sonuç: Uyumlu / Kısmi / Gerçekleşmedi / Mazeretli / Konum yok. Örnek verideki konumlar simülasyondur ve `SİMÜLASYON` rozetiyle ayrı gösterilir |
| Ekran yayın oranı | 🟧 | Oynatıcı telemetrisi gelirse hesaplanır. Gerçek oynatıcı bağlı olmadığı için gerçek kullanımda “—” görünür |
| Ekran kontrol listesi (mesai başı ve her 4 saatte bir) | ✅ | Walk ve Moto için ayrı maddeler, batarya %, not, fotoğraf. Sorunlu madde otomatik arıza kaydı açar. Ekran açılmıyor veya içerik yanlışsa yayın kesintisi de başlar. Çevrimdışı çalışır |
| Aksaklık bildirimi (hava, zabıta, yol kapalı, trafik, araç, ekran, içerik, enerji, sağlık, diğer) | ✅ | “Yayın durdu mu?” bilgisi, geriye dönük başlangıç saati, fotoğraf, “Giderildi” ile kapanış. Süre otomatik hesaplanır. Yöneticiye anında bildirim gider |
| Saha durumu panosu | ✅ | Bugünkü seferler, açık aksaklıklar, kontrolü gecikmiş ekranlar, açık arızalar. 30 saniyede bir yenilenir |
| Raporlar | ✅ | Sefer tarifesi uyumu, aksaklık ve yayın kesintisi, ekran kontrolleri (Excel/PDF) |

## Gerçek kullanıma geçiş ve Mac kurulumu (sürüm 0.2)

| Özellik | Durum | Not |
|---|---|---|
| Demo verilerini temizleme | ✅ | Yalnızca sistem yöneticisi. “SİL” onayı ve yeni güçlü parola zorunlu. Önce otomatik güvenlik yedeği alınır. Bölge ve güzergâhlar isteğe bağlı olarak korunur. Simülasyon kapanır |
| Excel ile toplu personel ve ekran aktarımı | ✅ | Şablon indirilir. Önce kontrol edilir, hata varken hiçbir şey kaydedilmez. Aktarımdan önce yedek alınır. Geçici parolalar yalnızca bir kez gösterilir |
| Kurumsal logo ve yazı tipi | ✅ | **Yalnızca yönetici yüklerse kullanılır; tahminle logo veya font eklenmez.** SVG/PNG/JPG/WebP logo (≤2 MB, komut içeren SVG reddedilir), WOFF2/WOFF/TTF/OTF yazı tipi |
| Mac'te arka planda çalışma | ✅* | LaunchAgent (`com.pixel.field`): oturum açılınca başlar, kapanırsa yeniden başlar. Uygulamalar klasöründe Dock'a sürüklenebilen “PiXeL FIELD” simgesi. *Betik Linux'ta test edildi; gerçek bir Mac'te bu ortamdan denenemedi |
| Günlük yedeğin iCloud Drive kopyası | ✅* | Her yedek `iCloud Drive/PiXeL FIELD Yedekler` klasörüne de yazılır (son 30). *macOS gizlilik ayarı arka plan işleminin iCloud'a yazmasını engelleyebilir; bu durumda hata Ayarlar → Sistem kartında görünür, yedekler yine `~/PiXeL-Field/data/backups` içinde alınır |
| Veriyi koruyarak güncelleme | ✅ | Masaüstündeki “PiXeL FIELD Güncelle” simgesi: hizmeti durdurur, yedek alır, yeni sürümü kurar, yeniden başlatır |

## GPS ve cihaz entegrasyonu

| Özellik | Durum | Not |
|---|---|---|
| Konum yalnızca aktif mesaide | ✅ | Mesai dışı veya moladaki konum sunucuda reddedilir |
| Geofence (çalışma bölgesi) | ✅ | Bölge dışı başlangıçta yöneticiye bildirim |
| GPS geçmişi | ✅ | |
| Son bağlantı zamanı | ✅ | |
| Batarya/telemetri API'si (`/api/ingest/v1/telemetry`) | ✅ / 🟧 | Uç nokta çalışır ve testli. **Gerçek PiXeL Walk/Moto donanımı bağlı değildir.** Cihaz yazılımının bu API'ye `X-Device-Key` ile veri göndermesi gerekir |
| Reklam oynatıcı (player) entegrasyon katmanı | 🟧 | Ping/durum uç noktası hazır (`/api/ingest/v1/ping`). Oynatıcı yazılımının protokolü bilinmediği için gerçek bağlantı yoktur |
| Örnek cihaz telemetrisi | 🟦 | 11 aracın batarya ve ekran durumu simülatörden gelir |
| Gerçek/simülasyon verisi ayrımı | ✅ | Veritabanı trigger'larıyla zorunlu: simülasyon cihazına gerçek veri, gerçek cihaza simülasyon verisi yazılamaz; bir mesaiye iki kaynak karışamaz. Km primi yalnızca gerçek GPS'ten hesaplanır. `PIXEL_SIMULATION=off` simülatörü tamamen kapatır |

## Teknik altyapı

| Konu | Durum | Not |
|---|---|---|
| Kalıcı veritabanı | ✅ | SQLite (Node yerleşik). Üretim için PostgreSQL önerilir |
| Rol tabanlı yetki (admin, yönetici, personel) | ✅ | |
| KVKK: veri minimizasyonu, erişim kontrolü, saklama süresi | ✅ | Saatlik otomatik silme; personel kendi verisini indirebilir |
| Europe/Istanbul saat dilimi | ✅ | Kayıtlar UTC; hesaplar İstanbul saatine göre |
| PWA (kurulabilir, çevrimdışı açılış) | ✅ | |
| Karanlık/aydınlık tema, Türkçe arayüz | ✅ | |
| HTTPS, alan adı, sunucu barındırma | 🟧 | Prototip yerelde HTTP çalışır. Telefonda konum ve PWA kurulumu için HTTPS gerekir |
| Ticari harita karosu | 🟧 | OSM halka açık karoları yoğun kullanım için uygun değildir; üretimde lisanslı sağlayıcı gerekir |
| SGK primi ve gelir vergisi | ⬜ | Bilinçli olarak PiXeL FINANCE'e bırakıldı; burada brüt hak ediş hesaplanır |
| Kurumsal logo ve yazı tipi | ⬜ | Verilmediği için yer tutucu kullanıldı |
| PiXeL İş Yönetimi entegrasyonu | ⬜ | Talimat gereği dokunulmadı |
