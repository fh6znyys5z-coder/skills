KARAR: ONAY (89)

# İnceleme 6: PiXeL LED serisi v4, son tur (3/3) · 2026-12-07 · Ajans Müdürü / Kreatif Direktör

> Referans: `karar.md` (K1–K11), `kalite-standartlari.md`, `markalar/pixel.md`, `grafik-tasarimci-notu-v4.md`, `metinler-v4.md`.
> Bakılanlar (Read ile açıldı): `gorseller/v4/pixel-v4-01..05.png` (düzeltme öncesi ve sonrası), `karsilastirma.png`, `kaynak/telefon-390.png`. Ayrıca 2× büyütülmüş kırpımlar: 01 etiket bölgesi, 03 ve 05 plaka bölgesi, 04 totem metin bölgesi.

## 1. Marka kapısı: GEÇTİ
Kimlik müşterinin kendi PDF'inden alındı ve ölçüldü (`pixel.md`). Logo müşterinin SVG'si, font Poppins, renkler yalnız kılavuzdaki HEX'ler. İletişim satırı müşterinin verdiği bilgiyle birebir. Varsayıma dayalı bir değer yok.

## 2. Koordinatörün işaretledikleri: tespit ve karar
| # | İşaret | Tespit (2× büyütmede) | Karar / yapılan |
|---|---|---|---|
| 01 | "REKLAM VE İÇERİK" etiketi ekrandaki IG/telefon satırıyla çakışıyor | Doğru. Etiket, ekrandaki `@pixelxnetwork` satırının hemen altında aynı hizadaydı ve ekrandaki yazıyla birlikte okunuyordu | Kırpım penceresi y0 360→380 (görüntü 30 px yukarı). IG satırı etiketin üstünde kaldı, etiket koyu bir bantta tek başına okunuyor. Ekranın sağ üst köşesi plakanın altına girmedi. Ölçek 1,5 değişmedi |
| 04 | Totemde "Ortaklık ve Yeni Şirket Lansmanı / 2 Aralık 2026 Nevşehir" okunuyor | Doğru. İlk satır rahatça okunuyordu. Bu bilgi müşterinin müşterisine ait ve tarihi geçince gönderiyi eskitir | v3.1'deki dolgu bölgesi (438,838,652,962) geri eklendi. "ETKİNLİĞİMİZE HOŞ GELDİNİZ" yerinde. Ekran içeriği düzenlendiği için 04'e de beyan eklendi (görselde ve Instagram açıklamasında). K9 `karar.md`'de bu yönde güncellendi |
| 03/04 | "Işık" ve "İlk" yazımı | İkisi de doğru: ışık → **I** (noktasız), ilk → **İ** (noktalı). Etiketlerdeki İ/Ş/Ç doğru | Değişiklik yok |
| 05 | Plaka ile ekran üstü arası sıkışık | Doğru. Plakanın alt kenarı ekranın sağ üst köşesindeki nokta bordürüne biniyordu. İlk denemede görüntüyü aşağı kaydırdım (y0 500→450). Bu kez ekrandaki "TANITIM • DUYURU" hapı etiketin hemen sağına geldi ve "KEŞİF VE KURULUM TANITIM • DUYURU" diye okunmaya başladı. Bu çözümü reddettim | Ters yöne gittim: y0 500→590. Ekran kadrajı dolduruyor, plaka bilinçli bir katman gibi ekranın köşesine oturuyor, masa ve laptop tam görünüyor. Böylece karar §5.2'deki "ekran ile masa ilişkisi" de güçlendi. Etiket masanın önündeki koyu alanda temiz duruyor |
| 03 (benim tespitim) | Plaka ekranın sağ üst köşesine değiyordu (teğet) | Teğet duran köşe kazayla olmuş gibi görünüyordu | y0 740→720. Plaka ile ekran köşesi arasında yaklaşık 20 px boşluk açıldı |

Hiçbir metin değiştirilmedi. Izgara, punto ve plaka konumu (§5.1, §5.3) aynı kaldı. Değişen yalnız fotoğraf kırpımları ve 04'ün dolgusu.

## 3. Puan tablosu
| Kriter | Puan | Gerekçe |
|---|---|---|
| Brief'e uyum | 18/20 | Beş teslimat, kod sistemi, iletişim, beyan ve açıklamalar tam. Eksi: 01'in kaynağı 720 px video karesi, 1,5× büyütmede yumuşak |
| Fikir / kreatif güç | 17/20 | Seri sistemi (tek numaralı kartta tanım, çift numaralıda "ekran + fiil") ve fotoğrafla örtüşen başlıklar güçlü. 03 ve 04 portföylük. Eksi: 01'de ekran aslında boş değil, "kiralayabilirsiniz" yazıyor; fikir gövde metniyle kurtuluyor |
| Görsel zanaat | 17/20 | Izgara beş karede birebir, hiyerarşi net, plaka logo ailesinden. Eksi: 01'in yumuşaklığı, 03'te ekranın camgöbeğine kayan aşırı parlaklığı, 04'teki dolgunun tarla dokusunu düz bir banda çevirmesi (gradyan altında kalıyor, feed boyutunda fark edilmiyor), 05'te süreç kartının sağ yarısının boş kalması |
| Mesaj netliği ve CTA | 14/15 | 390 px önizlemede etiket, başlık ve kod 1 saniyede okunuyor. CTA'lar fiille başlıyor, referans kodunun bir işlevi var |
| Marka tutarlılığı | 14/15 | Renk, font, logo ve ses kılavuzu uyumlu, yasak kelime yok. "dahil" müşterinin kendi yazımı, ama seride şapkalı "mekân" ile yan yana duruyor (küçük tutarsızlık) |
| Teknik doğruluk | 9/10 | 1080×1350, öz-denetim 5/5 TEMİZ, yanlar 72 px, son öğe ≤ 1288. Yazım doğru. Eksi: `qa_sonuc.json` kısmi çalıştırmada üzerine yazılıyordu (tam çalıştırmayla düzeldi) |
| **Toplam** | **89/100** | Yayına hazır bandı (85–94) |

Uyum kontrolü: yanıltıcı iddia yok (her ifade `pixel.md` teyit listesinde). Üçüncü taraf logosu ve etkinlik bilgisi temizlendi. Gerçek kişi yok. Montajlı/düzenlenmiş karelerde (02, 03, 04, 05) beyan var. Kesin ret maddelerinden hiçbiri yok.

## 4. Kabul ölçütleri (son durum)
K1 ✓ · K2 ✓ · K3 ✓ (5/5 TEMİZ) · K4 ✓ (ölçek 1,50 / 0,675 / 1,00 / 1,12 / 1,00) · K5 ✓ · K6 ✓ · K7 ✓ (−%10,0) · K8 ✓ · K9 ✓ (güncellenmiş hâliyle) · K10 ✓ (`metinler-v4.md` §4) · K11 ✓

## 5. Dosyada yapılan değişiklikler
- `gorseller/v4/kaynak/medya_isle_v4.py`: 04'e etkinlik satırı dolgusu eklendi. Kırpım y0 değerleri: 01 360→380, 03 740→720, 05 500→590 (her satırda gerekçeli yorum var)
- `gorseller/v4/kaynak/uret_v4.py`: 04 için `beyan=True`
- Yeniden render: `pixel-v4-01..05.png`, `karsilastirma.png`, `kaynak/telefon-390.png`, `kaynak/qa_sonuc.json` (5/5 TEMİZ)
- `metinler-v4.md`: PX-04 beyanı ve açıklamaya `Ekran içerikleri temsilîdir.` satırı eklendi
- `karar.md`: K9'a güncelleme notu eklendi

## 6. "dahil" kararı
Müşterinin kendi belgesinde yazdığı gibi **"dahil"** kalıyor (marka sesi önerisine katılıyorum). Müşteri tam TDK uyumu (dâhil) isterse görsel, chip ve açıklama metinleri tek seferde değiştirilir. Bunun maliyeti yeniden render almaktan ibaret.

## 7. Müdür Raporu (müşteriye)
PiXeL için beş gönderilik Instagram serisi hazır. Hepsi 1080×1350, aynı ızgarada ve sizin kurumsal kimliğinizle hazırlandı. Seri tek bir fikirle konuşuyor: ekran, mekânın bir parçası olduğunda değer kazanır ("Ekran boşsa duvardır.", "Işık da bir malzemedir.", "Yer seçimi tasarımdır."). Her gönderide bir PX kodu var. WhatsApp'tan bu kodu yazan müşterinin hangi gönderiden geldiğini görebileceksiniz, yani seri bir ölçüm aracı olarak da çalışıyor. Son turda fotoğraf kırpımlarını, yazılar ekrandaki görüntüyle çakışmayacak şekilde düzelttik. Totem fotoğrafındaki başka bir firmaya ait etkinlik adını ve tarihini de kaldırdık. Kalite puanımız 89/100. Güçlü yanlar: sistemli ve premium bir görünüm, her karede fotoğrafla örtüşen başlık, net bir harekete geçirici mesaj. Zayıf yan: 01'deki görüntü videodan alındığı için biraz yumuşak. Orijinal çekimi (1080p ya da üstü) gönderirseniz bu kare belirgin şekilde netleşir. Yayından önce sizden üç şey rica ediyoruz: (1) lansman, kafe ve showroom fotoğraflarını yayımlama izni, (2) 01 için orijinal yüksek çözünürlüklü çekim, (3) kafe ekranında gerçekte oynayan içerik dosyası. Seriyi 1 ile 5 arasında puanlarsanız bir sonraki işi o puana göre ayarlayacağız.

## 8. Yayın öncesi açık konular
1. Fotoğraf kullanım izinleri: 02 lansman salonu, 03 kafe, 05 showroom (ve 04 totem mekânı). İzinler gelmeden yayın yapılmaz
2. 01 için 1080p ya da üstü orijinal çekim (gelirse yalnız `kirp("01")` yeniden çalıştırılır)
3. Kafe ekranının gerçek içerik dosyası (gelirse 03 montajı onunla yenilenir, beyan yine kalır)
4. Müşteri puanı (1–5) istenecek ve `metrik_kaydet.py` ile kaydedilecek
5. Onaydan sonra koordinatör: `pixel.md` "Ses" bölümüne seri sistemi ve `PX-NN` sayacı işlenir (karar §8), PX → gönderi eşleme tablosu yayın tarihleriyle doldurulur
6. Retrospektif notu: v4 kırpımları plaka ve etiket bölgeleri hesaba katılmadan seçildi. Plaka ve etiket ızgarada sabit olduğuna göre, fotoğraf kırpımında bu iki bölgenin "boş alan" olarak kontrol edilmesi grafik tasarımcı talimatına eklenmeli (retrospektif görevinde değerlendirilecek)
