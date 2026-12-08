# Finans Notu: PiXeL LED görselleri + Reels

**Tarih:** 2026-12-08 · **Hazırlayan:** Finans Müdürü
**Durum:** İç iş (müşteri = kullanıcının kendi şirketi PiXeL). Ücret ve ödeme bilgisi verilmedi.
`hareketler.csv`'ye kayıt **eklenmedi**. Bu not yönetim amaçlıdır, resmi muhasebe kaydı değildir.

## 1. Fiyat listesine göre piyasa karşılığı (KDV hariç, TL)
Kaynak: `ajans-hafiza/finans/fiyat-listesi.md` (2026-12-07). Listede olmayan rakam uydurulmadı.

| İş | Uygun kalem | Hesap | Liste karşılığı |
|---|---|---|---|
| 5 statik görsel (1080×1350) | Grafik tasarım (sosyal medya) | 5 × 1.500 (5'li kademe yok; 10'lu kademe 1.125/adet 5 adede uygulanmaz) | 7.500 |
| 1 Reels (12 sn, 1080×1920, CGI) | Instagram video içeriği, 1 adet | Tek adet fiyatı | 7.500 |
| **Toplam (liste tabanı)** | | | **15.000** |

**Gerekçe ve çekinceler**
- **Grafik tasarım** doğru kalem ama işin içeriğini tam karşılamıyor: görseller şablon tasarım değil,
  sıfırdan kurulmuş Cycles 3D sahneler + tipografi. 7.500 bu iş için **taban** sayılmalı.
- **Instagram video içeriği** (20–40 sn, çekim + montaj) en yakın kalem. Reels 12 sn ve çekim yok,
  bunun yerine 3D sahne, animasyon, ~15,5 sa render ve ses tasarımı var. Emek karşılığı
  liste fiyatının üstünde, bu yüzden 7.500 de **taban**.
- **Tanıtım klibi** (37.500) uygun değil: 30–60 sn ve drone çekimi içeriyor. Bu işte ikisi de yok.
- **3D/CGI için listede kalem yok.** Fiyat listesine eklenmeli (bkz. §3).

## 2. Ölçülen üretim süreleri (makine/render süresi, insan emeği hariç)
Kaynak: `gorseller/v5/look-dev/notlar.md`, `gorseller/v5/stil-kilidi/notlar.md`, `gorseller/v5/reels/render-plani.md`.

| İş | Süre | Tür |
|---|---|---|
| Son render 03 (1080×1350) | 5,7 dk / 10,1 dk / ≈18 dk (turlara göre, CPU paylaşımlı) | Ölçüldü |
| Son render 04 (1080×1350) | 7,5 dk / 11,0 dk / ≈15 dk (turlara göre) | Ölçüldü |
| Look-dev 01 / 02 / 05 (540, 64 örnek) | 97 sn / 120 sn / 36 sn | Ölçüldü |
| Seri, 5 plaka son render | ≈ 35–45 dk | Tahmin |
| Reels son render (271 kare + 1 taşmalı kare) | ≈ 15,5 sa (13,5 sa × 1,15) | **Tahmin**, henüz ölçülmedi |
| Reels: 3D sahne işleri + animatik + look-dev | ~2–3 sa + ~25 dk + ~1,5 sa | Tahmin (plan) |

- Sürelerin büyük kısmı tasarımcı/ajan çalışma süresi ve revizyon turları (v1–v5, 10 inceleme);
  bunlar **ölçülmedi**, saat olarak raporlanamaz.
- Not: inceleme-10'daki ilk Reels planı ≈ 22 sa idi, render planıyla ≈ 15,5 sa'e indi.
- 16:9 versiyon ayrı kamera render'ı ≈ +15 sa (tahmin); brief'te yok, istenirse **kapsam dışı iş / ayrı teklif**.

## 3. Maliyet, kâr, marj
- Dış hizmet, abonelik payı, stok/müzik lisansı: **bilinmiyor** (`butce.md` sabit giderleri boş).
- İç iş olduğu için gelir yok; kâr ve marj **hesaplanamaz**. Asgari marj (%30) kontrolü yapılamadı.
- Reklam bütçesi (Meta/Google) bu projede tanımlı değil; ajans ücretinden ayrı izlenir.

## 4. Öneri: fiyat listesine 3D/CGI kalemleri eklenmeli (rakamı kullanıcı belirler)

| Hizmet | Kapsam önerisi | Adet | Adet başı | Toplam |
|---|---|---|---|---|
| 3D/CGI ürün/mekân görseli | Sıfırdan 3D sahne, look-dev, 1080×1350 son render, tipografi, 2 revizyon | 1 | | |
| 3D/CGI ürün/mekân görseli | aynı | 5 | | |
| 3D Reels (CGI animasyon) | 10–15 sn, 1080×1920, 3D sahne + animasyon + render + ses + yazı katmanı, 2 revizyon | 1 | | |
| Ek format (ör. 16:9 ayrı render) | aynı sahneden ayrı kamera ve render | 1 | | |

Fiyatı belirlerken dikkate alınmalı (kullanıcı onayı gerekir):
- Tabanlar: CGI görsel ≥ grafik tasarım (1.500/adet), 3D Reels ≥ Instagram video içeriği (7.500).
- Render süresi (Reels ≈ 15,5 sa makine zamanı) ve revizyon turu sayısı fiyatın içine yazılmalı;
  revizyon hakkını aşan tur "ek revizyon" olarak ücretlendirilir (`butce.md`). Ek revizyon ücreti listede hâlâ yok.
- Hedef marj %50, asgari %30 (`butce.md`, öneri değerleri).

## 5. Açık sorular (kullanıcıya)
1. 3D/CGI görsel ve 3D Reels için birim fiyatlar.
2. Bu iç iş ajans tarafında maliyet olarak kayda geçsin mi (abonelik/lisans payı)?
3. `butce.md` sabit giderleri ve aylık gelir hedefi.
