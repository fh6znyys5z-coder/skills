# Kıyas — PiXeL Reels "Pikselden sahneye" (PX-06) · 2026-12-08 · Video Yönetmeni

> Amaç: V1 fark testinin (inceleme-10 §0) somut karşılaştırma noktası. Hazır bir araç bu istemle ne verirdi,
> ajans filmi ekranda (yazısız, sessiz izlemede) onun veremeyeceği neyi gösteriyor?
> Kaynak: `ajans-hafiza/araclar.md` (2026-12-07). **Ajansın API erişimi yok** → örnek klip üretilmedi; aşağıdaki
> tarif modellerin belgelenmiş/tipik davranışından yazıldı, test çıktısı değildir.

## 1. Düz istem (müşteri/plan diliyle, olduğu gibi)
"PiXeL LED ekran firması için 12 saniyelik dikey Reels. Tek bir LED pikselinin makrosuyla başlasın, kamera geri
çekilsin, piksel bir modülün parçası olsun, modüller birleşip LED duvar olsun, duvar karanlık bir balo salonunun
sahnesi olsun, ekran açılsın, ışık sandalyelere yayılsın, içerik PiXeL logosuna dönüşsün. Mavi tonlar, premium."

## 2. Hazır araç bunu nasıl verir (Veo 3.1 / Omni Flash, Kling 3.0–4.0, Seedance 2.5, Runway Gen-4.5, Hailuo H3)
| Konu | Tipik çıktı |
|---|---|
| Süre ve plan | 5–10 sn tek klip (Seedance 2.5'te 30 sn'ye kadar). 12 sn için iki klip dikilir; dikişte ışık ve ölçek atlar |
| Makro | Genel "parlayan nokta + bokeh". Ya kusursuz ama anlamsız bir ışık noktası ya da yumuşak plastik bir tuş takımı. Piksel aralığı, maske, kubbe tutarsız; kare kare "kaynar" |
| Ölçek koşusu | Sürekli bir dolly-out yerine **morf**: pikseller büyüyüp ekrana "erir". Fiziksel modül/kabin yok, kilitlenme yok. Ölçek tutarsız (piksel ekrandan büyük kalabilir) |
| Salon | Güçlü yanı: inandırıcı atmosfer, pus, avize. Sıklıkla hep karanlık/hep mavi, "aydınlık → kararma → açılış" sırasını tutmaz. Sıralarda kendiliğinden insan siluetleri/yüzler (platform AI beyanı gerekir) |
| Logo ve yazı | `PiXeL` yazımı bozulur (PIXEL/Pixel), 7×27 nokta-matris ve **mavi X** tutmaz; Türkçe karakterler (ı, ş, ğ) bozulur. Ders 4: zaten yazı ürettirilmez → logo/son kart kurguda eklenir, ama ekrandaki içerik markaya ait olamaz |
| Renk | Jenerik neon (camgöbeği-magenta) ya da düz mavi; `#1F7BFF / #22D3EE / #8B5CF6` oranı ve `#06070C` siyah noktası tutmaz (müşteri bu paleti 1/5 ile reddetti) |
| Ses | Sesli modellerde (Veo, Hailuo H3, Kling sesli) jenerik "sinematik synth"; Runway sessiz. Olay–kare senkronu yok |
| Döngü | Son kare ilk kareye bağlanmaz; Reels tekrarında sert kesme |
| Teknik | 720p–1080p, ücretsiz katmanda filigran, ticari lisans plana bağlı |

**Dürüst not:** Animatik V1'in ekranda görünen hâli ("ızgaranın içinden geri zoom, ardından mavi bir salon") bu
tablonun 1., 3. ve 4. satırından ayırt edilemiyordu; müdür bu yüzden fark testini kaldırdı (68, tavan 70). Salonun
atmosferinde hazır araç bugün bizden **daha iyi** olabilir; o yüzden salon 02 plakasının revize hâline bağlanır (not 4).

## 3. Ajans filminin veremeyeceği farklar (yalnız ekranda okunanlar sayıldı)
| # | Fark (fark testi sayılan türü) | Ekranda nerede, nasıl ölçülür |
|---|---|---|
| F1 | **Tek tasarlanmış hareket + fiziksel birleşme** (tek hareket fikri) | f1–270 tek kesintisiz log-mesafe geri çekilme; kabinler kamera ile duvar arasındaki hacimden kadraj **içinde** gelip f106 / f121 / f136'da kilitlenir, her kilit sesle aynı karede (±1). Morf yok: her kabinin kasası, mandalı, 9 mm kenarı görünür |
| F2 | **Markaya birebir döngü kafiyesi** (marka kimliğine birebir görüntü + döngü) | Film logodaki **mavi X**'in 13 noktasıyla başlar (f10–58, X kolları tık tık yanar), içerik f256–270'te SVG'den piksellenen logoya döner, X yine `#1F7BFF`; son kart f346–360'ta X'in orta noktasına iner ve f360 görüntüsü f1'in kendisidir (dikişsiz döngü) |
| F3 | **Bilinçli ışık kurgusu** | f136–166 aydınlık salon (masalar, örtüler, mumlar, sahne eteği), f166–186 kararma, f187–195 nefes (mumlar + bekleme ızgarası, siyah değil), f196 ekran açılışı filmin **ölçülmüş** en parlak anı (f205–212 ort. luma ≥ 40, p99,5 ≥ 230) |
| F4 | Kare-hassas ses-görüntü senkronu ve doğru Türkçe yazı | 15+ ses olayı kare numarasıyla; T1/T2/beyan/son kart Poppins, güvenli alan ve okuma süresi kuralında |

Sayılmayanlar: daha yüksek çözünürlük, daha temiz görüntü, daha uzun süre.

## 4. Kabul (V1 tur 2'de müdür aynı soruyu soracak)
F1, F2, F3'ün her biri **yazı katmanı kapalı ve ses kapalı** temiz animatikte, şu kareler Read ile açılınca
görülebilmeli: F1 → f100, f106, f121, f136 · F2 → f58, f270, f352, f360 + f1 yan yana · F3 → f160, f186, f191, f205.
Biri görünmüyorsa animatik müdüre gitmez (yönetmen kendi önünde geri çevirir).
