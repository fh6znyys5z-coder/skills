KARAR: REVİZYON (70: fark testi tavanı, rubrikten gelen ham puan 74)

# İnceleme 7: v5 stil kilidi (müdür kapısı 1) · 2026-12-08 · Ajans Müdürü / Kreatif Direktör

**Bakılanlar (Read ile açıldı):** `stil-kilidi/pixel-v5-03-plaka.png`, `pixel-v5-04-plaka.png`, `look-dev.png`; 2× kırpımlar (03: numuneler, modül, sağ alt; 04: ekran üstü, taban/teker, sol duvar); tipografi katmanıyla maketler (`uret.py --arka-plan`, 03-A, 04-A, 04-B; hepsi TEMİZ, kontrast en düşük 3.68:1 03'ün mavi satırında). Maketler proje klasörünü kirletmesin diye geçici klasöre üretildi; `qa.json`, `negatif-alan/` ve `kaynak/html/*.json` eski hâllerine döndürüldü.
**Okunanlar:** plan-v5.md, referans-arastirma.md, stil-kilidi/notlar.md, tipografi/notlar.md, reels/kurgu.md, karar.md (§2–5), markalar/pixel.md, kalite-standartlari.md, dersler.md, ajans-muduru talimatları.

**Çıta:** "iyi CG" yetmez. Ölçüt, ödüllü bir 3D stüdyonun ya da ürün fotoğrafçısının portföyü.

## Fark testi (§0)
| Soru | 03 · "Işık da bir malzemedir." | 04 · "İlk selamı ekran verir." |
|---|---|---|
| 1. Müşteri kendi fotoğrafını hazır bir yapay zekâ ya da şablon aracına verse bunu elde eder mi? | **Evet, hatta daha iyisini elde eder.** Hazır bir görüntü üreticisi "karanlıkta malzeme numuneleri ve ışıklı LED modül" komutuyla bu kareden daha inandırıcı taş ve ahşap verir. Ajansın farkı fikirde var ama uygulamada görünmüyor | **Kısmen.** Atmosfer üretilebilir. Üretilemeyenler: marka kılavuzuna uygun ekran içeriği, referanstan ölçülen totem oranı ve ışığın anlattığı fikir (misafirden önce orada) |
| 2. Ana görsel ajansın mı? | Evet, sıfırdan Cycles sahnesi | Evet, sıfırdan Cycles sahnesi |
| 3. Portföy testi | **Hayır.** 2× kırpımda mermerin tek bir "çatlak" damarı var, travertenin gözeneği yok, meşe çam ya da balsa gibi duruyor, bazalt boyalı MDF gibi. Kenarlarda pah ve temas gölgesi yok. Numuneler bir set tasarımcısının elinden çıkmamış, masaya rastgele dökülmüş duruyor. Modül, gerçek bir SMD modülü yerine delikli bir panel illüstrasyonu gibi okunuyor | **Sınırda, evet.** Işık kurgusu (mavi saat, ilk güneşin uzun lekesi, totemin kameraya uzanan gölgesi) gerçek bir art direction kararı ve fikri yazısız anlatıyor. Ancak karenin %45'i boş siyah: brief'teki fuayenin ceviz paneli, taş kaplaması ve zemini yok. Ekran düz bir LCD posteri gibi duruyor ve ışığı zemine düşmüyor |

**Sonuç:** Stil kilidi bir çift olarak sınanır. 03 portföy testinden kalıyor, bu yüzden **puan tavanı 70, KARAR REVİZYON.** 04'ün ışık, renk, lens ve post dili onaylandı (kısmi kilit, aşağıda). Malzeme ve set kalitesi kilitlenmedi.

## Rubrik (stil kilidi kapsamında, ham puan)
| Kriter | Puan | Gerekçe |
|---|---|---|
| Brief'e uyum | 16/20 | Fikirler plan-v5'e sadık. 04'te referans fuaye kurulmamış (sol yarı boşluk). Teslim edilen yalnız 2 kare, bu da kapsamın gereği |
| Fikir / kreatif güç | 15/20 | 04 güçlü: görüntü başlığın kendisi. 03'ün fikri doğru ama kare "LED panelin önüne dökülmüş tahtalar" olarak okunuyor, "ışık da bir numune" fikri görüntüye geçmiyor |
| Görsel zanaat | 10/20 | Işık iyi, malzeme zayıf (03). Mekân eksik (04 sol yarı). Ekran LCD gibi. Pah, temas gölgesi ve taranmış doku yok |
| Mesaj netliği ve CTA | 12/15 | Maketlerde hiyerarşi 1 saniyede okunuyor. 04'te ekrandaki "HOŞ GELDİNİZ" başlıkla yarışmıyor, onu destekliyor |
| Marka tutarlılığı | 12/15 | HEX, Poppins ve logo doğru. 04'te logo ve `DIGITAL DISPLAY NETWORK` aynı karede iki kez geçiyor (üst ray ve ekran). Ses kılavuzuna uyuyor |
| Teknik doğruluk | 9/10 | 1080×1350, güvenli alan ve kontrast temiz. Reels'te T2 ile beyan arasında çakışma var (aşağıda) |
| **Toplam** | **74 → 70 (tavan)** | |

## 3D tasarımcıya revizyon notları (6)
1. **03 set tasarımı (yeniden kurulacak, ışık kurgusu kalabilir).** Koyu honlanmış taş plinth (kenarında 3 mm pah) üstünde **aynı formatta** dört numune: 20×20 cm, 2 cm kalınlık. Sıra soldan sağa traverten · meşe · mermer · bazalt. Numuneler düzenli, kademeli bir yelpaze ya da sıra hâlinde dizilsin, her biri yüzeyinin en az %60'ını göstersin. Yığın olmasın. LED modülü (25×25 cm) **sıranın parçası** olarak sağ arkada, 45° yaslı kalsın (fiziği doğruydu), ama numunelerle aynı ölçek ailesinde dursun. Alüminyum çubuk kalksın, karede bir nesne fazla. Kamera 100 mm, ~20° yukarıdan, f/5.6, odak modülün ön kenarında. Başlık rezervi (y 196–496) korunur.
2. **03 malzeme gerçekçiliği: prosedürel yerine taranmış doku.** CC0 lisanslı taranmış 4K PBR setleri kullanılsın (Poly Haven / ambientCG; lisans `notlar.md`'ye yazılır), displacement ya da bump gerçek olsun. **Traverten:** honlanmış, dolgusuz, 1–4 mm yatay gözenek kanalları, hafif bantlı damar. **Mermer:** Calacatta tipi, dallanan çoklu ince damar ve ikincil gri bulut. Cilalı (pürüz 0.08–0.12, clearcoat), küçük yarıçaplı subsurface ile kenarlardan ışık geçsin. **Meşe:** çeyrek biçilmiş, ışın lekeleri (fleck) ve gözenek bump'ı olsun, kesit yüzünde yıllık halkalar görünsün, bal tonu, yağlı mat (pürüz 0.45). Zeytin yeşili kayması albedoyu kırmızıya doğru ısıtarak giderilsin (fizik bozulmadan). **Bazalt:** alevli ya da fırçalı mikro doku ve ince speküler. **Tüm numunelerde** 0,5–1,5 mm pah (kenar parlaması) ve görünür temas gölgesi/AO olsun. 2× kırpımda hiçbir yüzey "boyalı düzlem" gibi durmamalı.
3. **03 LED modülü gerçek bir SMD modülü olsun.** Piksel ızgarası **kesintisiz ve eşit adımlı** olsun. Marka hücreleri arasında fiziksel boşluk olmasın: yuvarlatılmış kare desen, ızgaranın içinde **içerik** olarak yansın. Kapalı pikseller kadife mat siyah maske olsun (pürüz ~0.7, research ilke 2: siyahın kalitesi ürün mesajıdır). 2× kırpımda her pikselde RGB üçlüsü seçilsin. Kenarda 3–4 mm alüminyum kasa ve görünür 15–20 mm gövde kalınlığı, köşelerde vida başları olsun.
4. **03 ışığı fikri taşısın.** Şu an numuneleri büyük ölçüde sıcak tepe ışığı aydınlatıyor. Modüle bakan yarılarda camgöbeği ağırlıkta olsun (hedef: camgöbeği/sıcak ≈ 60/40) ve uzaklaştıkça sıcağa geçen görünür bir düşüş gradyanı oluşsun. Traverten gözenekleri ve meşe damarı bu sıyırma ışığında okunsun. Pus 0.0025'e insin (başlıktaki mavi satırın kontrastı ≥ 4:1 olsun). Üst yarıdaki düz teal fon yerine çok hafif dokulu koyu bir sıva duvar kullanılsın, parlaklığı rezervde ≤ %15 olsun.
5. **04'te mekân kurulsun.** Sol duvarda **ceviz dikey paneller** olsun (2–3 cm gölge derzleri, damar görünür). Kapı ışığının ve ekranın sızması paneller üzerinde çok düşük seviyede okunsun: başlık rezervi x 48–656 / y 395–695 içinde parlaklık ≤ %15, mavi satır kontrastı ≥ 4.5:1. Zeminde düz gri yerine büyük formatlı (60×120) bej honlanmış taş karolar, ince derz ve hafif pürüz varyasyonu olsun. Mevcut 0.55 pürüz korunsun. Cam kapıda kasa profili ve camda hafif yansıma olsun. Dışarıda yalnız gradyan ve korkuluk değil, odak dışı bir dış mekân (ağaç ya da bina silueti) görünsün.
6. **04 totemi ürün kalitesine çıksın.** Ekranın ışığı zemine düşsün: totem önünde 1–1,5 m'lik mavi-mor bir emisyon havuzu olsun ve güneş lekesiyle karıştığı yer görünsün (research ilke 1). Kabinde 8–10 mm alüminyum çerçeve ve yan profilde görünür kasa kalınlığı olsun. 2× kırpımda modül birleşim çizgileri çok hafif seçilsin (moiré yok). Ekran düz gradyan LCD gibi durmasın. Platformda vida başları, teker frenleri ve orta ayakta pah olsun. **Ekran içeriğinden** `DIGITAL DISPLAY NETWORK` satırı çıkarılsın: üst rayda zaten var ve eğik açıda okunmuyor. Logo ve "HOŞ GELDİNİZ" kalsın.

Revizyon teslimi: 03 ve 04, 1080×1350 son plaka. Her karede 3 adet 2× kırpım (`kirpim-03-{numune,modul,kenar}.png`, `kirpim-04-{panel,ekran,taban}.png`) ve tipografili maket (A) teslim edilecek. Kapı 1 yeniden açılır.

## Kısmi kilit: 04'ün dili onaylandı (seri look-dev paralel başlayabilir)
Sabah teslimine yetişmek için **01, 02 ve 05'in look-dev'i (540×675)** aşağıdaki kurallarla 03 revizyonuyla paralel başlayabilir. **1080 son render, kapı 1 yeniden geçildikten sonra** alınır.

**Seri stil kuralları (bütün karelerde ve Reels'te ortak):**
1. **Renk yönetimi:** AgX Medium High Contrast. En koyu bölgeler `#06070C` çevresinde ama ezilmemiş: gölgede doku seçilmeli.
2. **Işık hiyerarşisi:** anlatıyı ekranın emisyonu taşır (`#1F7BFF` / `#22D3EE`, aksan `#8B5CF6`). Sıcak pratik ya da güneş ışığı (2600–3200 K) yalnız kontrast içindir ve karenin ≤ %15'ini kaplar. Ekran ışığı her karede çevreye **ölçülebilir** biçimde düşer (zemin, yüzey, sis).
3. **Hava:** hacimsel pus 0.0025–0.0035. Başlık rezervinde parlaklık ≤ %15. En parlak nokta rezervin dışında. Alt ray (y 1110–1314) sakin kalır.
4. **Lens ve kamera:** dikeyler düz (gerekirse shift). Göz hizası ya da altı. Mekân 28–35 mm (01, 02), ürün ve mekân 50 mm (04), still life 85–100 mm (03, 05). f/4–5.6. Drone ya da rastgele açı yok.
5. **Malzeme:** taranmış CC0 doku, her kenarda pah, her temas noktasında gölge. Kusursuz ya da plastik yüzey olmaz. Kapalı LED kadife siyahtır.
6. **Post (sabit reçete):** bloom 0.3, vinyet 0.18–0.22, gren 0.012. Keskinleştirme ve renk filtresi yok. Reels'te gren her karede yenilenir (statik desen olmaz).
7. **Ekran içeriği:** yalnız kılavuz HEX'leri ve Poppins. Bir karede logo en fazla iki kez görünür (üst ray + ekran). Slogan alt satırı ekranda tekrar edilmez. Teknik değer, üçüncü taraf logosu ve insan yüzü yok.
8. **05:** beyaz stüdyo değil, **koyu stüdyoda mat beyaz maket**. Fon `#06070C`'a yakın. Tek renkli ve ışıklı öğe ekran. Seri tek tema (koyu) olarak kalır.

## Tipografi sapmaları (grafik tasarımcı): kararlar
| Sapma | Karar |
|---|---|
| Başlık 92 → 100 px | **Onay.** Kutular ve gövde kalkınca ölçek kontrastı gerekiyor. 04'ün 600 px sütununda sığıyor. Beş karede sabit |
| 05 açık tema | **Ret.** Seri iki tona bölünüyor. 05 koyu stüdyoda üretilir, koyu tema kullanılır. Açık tema kodu silinmez ama kullanılmaz |
| CTA hap yerine cümle + ok | **Onay.** "Kutu diyeti"yle tutarlı. "Ücretsiz keşif" teyitli (`pixel.md` satır 18) |
| Beyan metni | **Kilit: `Temsilî 3D görselleştirmedir.`** 18 px (16 değil; karar.md ile aynı ölçü), `#9AA4BD`, her karede. Gerekçe: "Görseller" tek karede çoğul kalıyor. "Temsilî" de kurgulanmış fuayenin "referans işimiz" sanılmasını önlüyor (plan-v5 riski). Instagram açıklamasında aynı cümle kullanılır |
| Varyant A / B | **A.** B'deki piksel imleri ve folyo render'daki gerçek piksellerle yarışıyor, kod da iki kez görünüyor |

## Reels sapmaları (video editörü): kararlar
| Sapma | Karar |
|---|---|
| Lisanslı müzik yerine tamamen sentetik ses | **Koşullu onay.** Lisans riski sıfır ve kare-senkron. Koşul: kapı 2'de animatikle dinlenecek. "Demo bip" gibi duyulursa tık, kilit ve darbe olayları lisans belgeli bir SFX kütüphanesinden değiştirilir |
| 24 → 28 mm | **Onay.** Bozulma azalıyor, duvar ≈ 640 px okunuyor |
| Beyan f151–360 sabit | **Onay, metin ve konum düzeltmesiyle.** Metin `Temsilî 3D görselleştirmedir.` olacak. **Çakışma:** T2 bandı y 1010–1220, beyan y 1205–1235, yani 15 px üst üste biniyor. T2 bandı y 960–1170'e çekilecek, beyan y 1205–1235'te kalacak (≤ 1250 reklam güvenli alanı) |
| CTA "WhatsApp'tan PX-06 yazın." | **Onay.** karar.md §5: PX sayacı yayın sırasıdır ve **sıfırlanmaz**. 01–05'ten sonraki yayın PX-06'dır. Koşul: Reels, beş gönderiden **sonra** yayımlanacak. Önce çıkarsa kodu yayın sırasına göre yeniden verilir. Açıklamanın ilk satırı: `Teklif için WhatsApp'tan PX-06 yazmanız yeterli.` |

## Sonraki adım
3D: notlar 1–6 → 03 ve 04 revizyonu ve 01/02/05 look-dev (paralel) → müdür kapısı 1 (yeniden). Grafik: beyan ve varyant A güncellemesi, 05 koyu tema. Video: T2 bandını taşı, beyan metnini güncelle.
