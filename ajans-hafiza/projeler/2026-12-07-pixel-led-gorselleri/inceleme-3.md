KARAR: REVİZYON (85) — marka kapısı GEÇTİ; yayın, LED hizmet detaylarının müşteri teyidine bağlı

# İnceleme 3 — v2 kurumsal kimlik revizyonu · 2026-12-07 · İnceleyen: Ajans Müdürü

İncelenenler (hepsi Read ile açılıp bakıldı): `gorseller/v2/pixel-v2-01..05.png`, `gorseller/v2/karsilastirma.png`,
müşteri belgesi `markalar/pixel/kaynak/sayfa-1.png` ve `sayfa-2.png`, `grafik-tasarimci-notu-v2.md`, `metinler.md`.
Ek olarak HTML kaynaklarında kullanılan renkler ve fontlar, logo SVG'sinin nokta sayısı ve PNG ölçüleri komutla denetlendi.

Kalibrasyon notu: v1'e 89 verdim, müşteri 1/5 verdi (ders 9–10). Bu turda puanı müşterinin gözüyle verdim:
"Bu benim markam mı, bu benim söylediğim şey mi?"

## 1. Marka kapısı — GEÇTİ

| Kontrol | Sonuç | Kanıt |
|---|---|---|
| Kimlik kaynağı | Müşterinin PDF'i, ölçülerek çıkarılmış | `markalar/pixel.md` |
| Logo | Müşterinin logosu: dot-matris, X mavi, yeniden çizilmemiş | 5/5 HTML `logo-pixel-acik.svg` kullanıyor; SVG'de 63 nokta var (13 × #1F7BFF, 50 × #FFFFFF). Sayfa-2 ile yan yana aynı |
| Logo düzeni | Logo + `DIGITAL DISPLAY NETWORK` + ince ayraç, belgenin 2–5. sayfalarıyla aynı | görsel karşılaştırma |
| Font | Yalnızca Poppins (45 tanım, başka aile yok) | HTML taraması |
| Renkler | Kılavuz HEX'leri | Bir istisna var: sönük LED karesi için `#0F1422` (46 kullanım) kılavuzda yok. Ton farkı çok küçük ama kılavuz dışı (not 5) |
| Pembe #EC4899 | Yalnızca 05'te 4. kartın üst çizgisinde | kılavuza uygun |
| İletişim | 4/4 görselde birebir: `0532 696 72 99 · info@pixelxnetwork.com · www.pixelxnetwork.com · @pixelxnetwork` | görsellerde okundu |
| Yan yana bakış | Aynı marka gibi duruyor: etiket biçimi, başlık vurgusu, LED duvarı, köşe ışıkları, alt şerit belgeyle aynı | `karsilastirma.png` |
| Kimlik dışı öğe | v1'deki magenta/amber, Big Shoulders ve Tektur yok | HTML taraması |

## 2. Kesin ret kontrolleri

| Madde | Durum |
|---|---|
| Ölçü/format | 5/5 1080×1350 RGB. Uygun |
| Taşma, kesilme, çakışma | Yok (gözle bakıldı; tasarımcının otomatik QA'sı 5/5 temiz) |
| Güvenli alan | Yanlarda 72 px, iletişim satırının altı y≈1288. Uygun |
| Yazım / Türkçe karakter | Hata yok (ğ ş İ ı ç ö ü â doğru; "mekân" TDK'ye uygun) |
| Telif / taklit | Yok |
| **Yanıltıcı veya kanıtsız iddia** | **VAR.** Teklifler ve hizmet kapsamı müşteriden teyit edilmedi. Müşterinin belgesinde LED kiralama/satış hiç geçmiyor. Teyitsiz ifadeler: 01 "Kurulum ve teknik destek bizden" · 02 "canlı yayın" · 03 **"Ücretsiz keşif isteyin"**, "iç ve dış mekân LED ekranlar", "saniyeler içinde güncelleyin" · 04 "Modüler kurulum", "Ekibimiz etkinlik boyunca yanınızda" · 05 4 adımın tamamı ve "Keşif". En ağırı "ücretsiz keşif": doğrudan bir ticari vaat |

**Yayın kararına etkisi:** Tasarım ve marka uygulaması yayına hazır seviyede. Ancak her görselde müşterinin onaylamadığı
bir hizmet vaadi var. Bu nedenle hiçbiri müşteri teyidi gelmeden **yayınlanamaz**. Müşteri ifadeleri olduğu gibi onaylarsa
not 1 kapanır, 03 dışındaki görseller tasarım değişikliği olmadan ONAY'a geçer. 03 için ayrıca not 2 uygulanmalı.
Bu set müşteriye "önizleme / teyit için" adıyla gösterilebilir, "yayına hazır" denmemeli.

## 3. Puan tablosu

| Kriter (ağırlık) | 01 | 02 | 03 | 04 | 05 |
|---|---|---|---|---|---|
| Brief'e uyum (20) | 17 | 18 | 17 | 18 | 17 |
| Fikir / kreatif güç (20) | 12 | 15 | 14 | 14 | 13 |
| Görsel zanaat (20) | 18 | 18 | 17 | 18 | 18 |
| Mesaj netliği + CTA (15) | 12 | 13 | 12 | 13 | 14 |
| Marka tutarlılığı (15) | 14 | 14 | 14 | 14 | 14 |
| Teknik doğruluk (10) | 9 | 9 | 9 | 9 | 9 |
| **Toplam** | **82** | **87** | **83** | **86** | **85** |
| **KARAR** | REVİZYON (not 1, 3) | REVİZYON — yalnız içerik teyidi (not 1) | REVİZYON (not 1, 2) | REVİZYON — yalnız içerik teyidi (not 1) | REVİZYON (not 1, 4) |

**Seri ortalaması: 84,6 ≈ 85.** Kesin ret olmasaydı eşikte olurdu. Puanı yükseltmedim: kimlik doğru uygulandı,
ama içerik hâlâ ajansın varsayımı ve fikir tarafı şablona sadık, güvenli bir yorum.

### Gerekçeler
- **Güçlü:** Belgeyle yan yana bakınca aynı marka (v1'in asıl sorunu kapandı). Hiyerarşi temiz, 98 px başlık 2 satır
  ve vurgu kelimesi bölünmüyor. CTA hapı aynı yerde, seri tutarlı. 02'deki kalp ve 04'teki üç ekran 1–2 saniyede okunuyor.
- **01:** Kanvasın yaklaşık %40'ını rastgele bir LED karesi duvarı kaplıyor ve bir şey anlatmıyor. Belge kapağında bu duvar
  başlığın yanında aksesuardı; burada ana görsel olmuş. Başlıkta "LED" geçmiyor, ne satıldığını yalnızca 20 px'lik etiket söylüyor.
- **03:** "7/24" hem başlıkta hem panelde var, aynı bilgi iki kez veriliyor. Panelin vaat ettiği "kampanyayı güncelleme" fikri
  görselde yok. Panel ile CTA arasında yaklaşık 108 px boşluk kalıyor (02'de bu aralık yaklaşık 44 px).
- **05:** 4. adım "Etkinlik boyunca teknik destek" yalnızca kiralamaya uyuyor. Seri satışı da anlatıyor ama işletme müşterisi
  bu süreçte kendini göremiyor.
- **Teknik:** İletişim satırı 20 px; telefonda küçük ama okunuyor ve belgeyle tutarlı. Kesinti yok.

## 4. Revizyon notları (en fazla 5)

1. **[metin-yazari, sonra grafik-tasarimci] Teyitsiz vaatleri müşteri teyidine bağla.** Bölüm 2'deki 8 ifadenin her birini
   "teyitli / kaldır / nötr" diye işaretleyen bir tablo hazırla. Teyit gelmeyen ifadeler için nötr sürümü kullan:
   03 CTA "Ücretsiz keşif isteyin" → "Keşif için yazın"; "iç ve dış mekân" → çıkar; 02 "canlı yayın" → çıkar;
   04 chip'ler → yalnızca teyitli olanlar. Kabul ölçütü: yayın sürümünde müşterinin yazılı olarak teyit etmediği hiçbir
   hizmet/teklif ifadesi kalmasın.
2. **[03] Tekrarı kaldır, boşluğu kapat.** Panel "7/24" yazmaya devam etsin, ama başlıktaki vurgu "7/24"ten
   "reklam yapsın."a geçsin (vurgu rengi #3D8EFF; 7/24 başlıkta beyaz kalsın). Ya da panelin içeriği değiştirilsin:
   aynı ızgarada iki kare gösterilsin (sol yarı mavi blok, sağ yarı mor blok, ortada "→"); böylece "güncelleme" fikri görselleşir.
   Panel yüksekliğini, panel ile CTA arası **48 px ± 8** kalacak şekilde artır.
3. **[01] Ana görsele anlam ver.** LED duvarını 9×5'ten 9×4'e indir (yükseklik ≤ 420 px). Altına belgedeki chip stilinde
   (#151A27 zemin, camgöbeği onay) tek satır chip ekle: "Kiralama · Satış" ve teyit gelirse "Kurulum · Teknik destek".
   Alternatif: ızgaradaki yanık kareler bir sahne/ekran silüeti çizsin. Rastgele dağılım kalmasın.
   Görsel-CTA aralığı 48 px ± 8 olsun (04 için de aynı ölçü geçerli).
4. **[05] Satış müşterisini sürece dahil et.** 4. adımı her iki hizmeti kapsayacak, ≤ 24 karakter, tek satırlık bir metinle
   değiştir: "Teknik destek ve servis" (teyit sonrası). Böylece 4 kartın hepsi tek satır olur ve kart yükseklikleri eşitlenir.
5. **[grafik-tasarimci + metin-yazari] Son kılavuz uyumu.** (a) `#0F1422` tonunu sayfa-1.png'deki koyu karelerden ölçerek
   doğrula. Ölçümde varsa `pixel.md` renk tablosuna ekle, yoksa `#131A2B` ile değiştir. (b) İletişimde info@ / sales@ ve
   "WhatsApp" etiketi müşterinin cevabına göre güncellensin. (c) Instagram açıklamasında `#pixelled` yerine `#pixelxnetwork`
   kullanılsın; ton "abartısız" olduğu için ✨ emojisini çıkar ve açıklamadaki "keşif, kurulum ve teknik destek" ifadesini
   not 1 ile aynı teyide bağla.

## 5. Müşteriye sorulacaklar (yayın için zorunlu)
1. LED ekran kiralama ve satış, PiXeL markası altında verilen bir hizmet mi? Belgede yalnızca ajans hizmetleri var. LED hizmeti ayrı bir isimle mi sunuluyor?
2. Kiralama kapsamı: düğün/nişan/kına, konser, fuar, kurumsal etkinlik. Hangileri yapılıyor? Sahne arkası, yan ekran ve modüler kurulum var mı?
3. Satış kapsamı: iç mekân mı, dış mekân mı, ikisi de mi? Mağaza, restoran ve AVM'ye satış yapılıyor mu? İçerik güncelleme uzaktan/anında mı yapılıyor?
4. Keşif ücretsiz mi? Hangi şehirlerde veya bölgelerde hizmet veriliyor?
5. Kurulum ve teknik destek dahil mi? Etkinlik boyunca sahada ekip bulunuyor mu? Canlı yayın veya kamera aktarımı veriliyor mu?
6. Görsellerde info@ mu, sales@ mi kullanılsın? Numara "WhatsApp" etiketiyle yazılsın mı?
7. Gerçek kurulum fotoğrafları veya videoları var mı? Varsa ekran alanlarına konacak.
8. 02'deki kalp ve 03'teki "7/24" LED anlatımı beğenildi mi?
