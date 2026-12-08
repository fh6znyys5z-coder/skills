# Sanal Reklam Ajansı (Claude Code eklentisi)

Claude Code içinde çalışan, kendi kendini geliştiren sanal bir reklam ajansı.
Bir müdür (kreatif direktör) ekibi yönetir, her işi kalite rubriğine göre denetler, size
geri bildirim verir ve her projeden öğrendiklerini ajansın bilgi bankasına yazar.

## Ekip

| Ajan | Görev |
|---|---|
| **ajans-muduru** | Plan, görev dağılımı, kalite kontrol (100 puanlık rubrik), revizyon notları, Müdür Raporu, retrospektif, bilgi bankası bakımı |
| **strateji-arastirmaci** | Hedef kitle / rakip analizi, kreatif konseptler; web'de trend ve yapay zeka araç araştırması |
| **marka-sesi-direktoru** | Kıdemli kreatif yazar: marka ses kılavuzu (ton, kelime hazinesi, yasak klişeler), büyük fikir, slogan sistemi, isim/kod sistemleri; "bayağılık testi" |
| **metin-yazari** | Ses kılavuzuna uyarak slogan varyantı, başlık, gönderi metni, CTA, hashtag, video senaryosu, seslendirme metni |
| **3d-hareket-tasarimcisi** | CGI/3D ve hareket: müşteri medyasını referans alıp Blender (bpy, Cycles) ile ürün/mekân modelleme, ana görsel render, patlatılmış gösterim, kamera hareketli Reels (kare kare → ffmpeg); "fark testi" |
| **grafik-tasarimci** | Tipografi, yerleşim, seri sistemi; afiş, gönderi, carousel, story, banner, kapak, logo taslağı (HTML/SVG → PNG/PDF) |
| **video-yonetmeni** | Düz istemden filme: tretman, kare numaralı shot listesi, üretim yolu (CGI / hareket grafiği / müşteri çekimi / yapay zekâ), ölçülmüş render planı, render takibi, kurgu kararları, teslim paketi tanımı |
| **video-editoru** | Post-prodüksiyon: sentetik ses tasarımı ve miksaj, animatik, conform, yazı katmanı, renk düzeltme, ana kopya, 9:16/1:1/16:9 paketleri ve teknik denetim; tek üreticili kurgu, altyazı, slayt-video |
| **ai-video-uretmeni** | Her videoda "düz istem kıyası" (hazır bir yapay zekâ aracının aynı istemle vereceği; müdürün fark testi için), istenirse Veo/Kling/Runway vb. prompt paketi; API anahtarı varsa üretim, yoksa üretmez |
| **finans-muduru** | Teklif fiyatı, maliyet ve kâr marjı, gelir-gider ve tahsilat takibi, geciken alacak uyarıları, aylık finans raporu |

## Kurulum

```
/plugin install sanal-reklam-ajansi --marketplace fh6znyys5z-coder/skills
```

Eski Claude Code sürümlerinde iki adımda:

```
/plugin marketplace add fh6znyys5z-coder/skills
/plugin install sanal-reklam-ajansi@anthropic-agent-skills
```

Ya da yerel klasörden: `/plugin marketplace add ./` (bu deponun kökünde).

**`/plugin` komutu olmayan ortamlarda (ör. Claude Code bulut oturumları):** ajans bu depoda
proje düzeyinde de kuruludur — `.claude/skills/reklam-ajansi` ve `.claude/agents/*` eklentiye
bağlantıdır (symlink), `.claude/commands/*` ise eklenti komutlarının proje yoluna uyarlanmış
kopyalarıdır (komut dosyası değişirse oraya da yansıtın). Bu depoda açılan yeni bir oturumda
`/ajans`, `/ajans-video`, `/ajans-rapor`, `/ajans-finans`, `/ajans-gelistir` komutları, 10 ajan ve
`.claude/skills/` altındaki skill'ler (reklam-ajansi, video-produksiyon, hareket-tasarimi, cgi-render, art-direction) yüklü gelir.

Gereksinimler: Python 3.10+, `ffmpeg`, Chrome/Chromium (veya Python Playwright). 3D/hareket işleri için
Blender Python modülü: `python3 -m venv .venv-blender && .venv-blender/bin/pip install bpy` (~1 GB; CPU Cycles yeterli, `.gitignore`'da).

## Kullanım

| Komut | Ne yapar |
|---|---|
| `/ajans <iş tarifi>` | Yeni iş: brief → plan → üretim → müdür kontrolü → teslim + Müdür Raporu → öğrenme |
| `/ajans-video <istem>` | Düz istemden video: brief + marka kapısı → konsept → shot listesi → animatik (müdür V1) → look-dev + render planı (V2) → parça render → post → 9:16/1:1/16:9 + kapak paketi (V3) |
| `/ajans-rapor` | Müdürden yönetim raporu: metrikler, trend, açık işler, öneriler |
| `/ajans-finans [istek]` | Finans: ödeme/gider/tahsilat kaydı, teklif fiyatı, aylık finans raporu |
| `/ajans-gelistir [odak]` | Gelişim döngüsü: trend/araç araştırması, metrik analizi, dersleri ve ajan talimatlarını güncelleme |

Komut kullanmadan da olur: "Kafem için 3 Instagram gönderisi hazırla" gibi bir istek
`reklam-ajansi` skill'ini tetikler.

Örnekler:
- `/ajans Diş kliniğim için kış kampanyası: 2 gönderi, 1 story, 15 sn Reels`
- `/ajans Ürün fotoğraflarım ./urunler klasöründe; bunlardan 20 sn'lik bir TikTok videosu yap`
- `/ajans Yeni enerji içeceğimiz için 30 sn'lik yapay zeka reklam filmi`
- `/ajans-video PiXeL LED için 15 sn Reels`
- `/ajans-gelistir yapay zeka video araçları`

## Bilgi bankası ve kendini geliştirme

İlk kullanımda çalışma klasörünüzde `ajans-hafiza/` oluşturulur:

```
ajans-hafiza/
  dersler.md              projelerden çıkarılan kurallar (en fazla 60, gerisi arşiv)
  kalite-standartlari.md  müdürün rubriği, onay eşiği (85), değişiklik günlüğü
  trendler.md, araclar.md güncel trend ve araç bilgisi (araştırmacı günceller)
  gelisim-plani.md        dönem hedefleri
  metrikler.csv           puan, revizyon, müşteri memnuniyeti
  finans/                 fiyat listesi, bütçe kuralları, gelir-gider kayıtları, aylık raporlar
  markalar/               marka profilleri
  ajan-talimatlari/       her ajana özel birikmiş talimatlar
  projeler/               her işin brief'i, çıktıları, incelemeleri, retrospektifi
```

Üç öğrenme döngüsü vardır (ayrıntı: `skills/reklam-ajansi/references/gelisim-dongusu.md`):
1. **Proje döngüsü:** Her işten sonra müdür retrospektif yapar; dersler ve ajan talimatları
   güncellenir, sonraki işte her ajan bunları okuyarak başlar.
2. **Dönemsel döngü** (`/ajans-gelistir`, haftalık önerilir): araştırmacı trendleri ve
   yeni araçları tarar, müdür metrikleri analiz edip gelişim hedefleri koyar.
3. **Kalibrasyon:** Müdürün puanı ile sizin memnuniyet puanınız karşılaştırılır; uyuşmazsa
   rubrik ayarlanır. Sizin geri bildiriminiz her zaman müdürünkinden ağır basar.

Haftalık otomatik çalıştırma için Claude Code'da `/loop 7d /ajans-gelistir` veya zamanlanmış
görev (scheduled task) kullanılabilir.

Tüm hafıza düz metindir: okuyabilir, düzenleyebilir, `git` ile sürümleyebilirsiniz.
Ajanlar eklentinin kendi dosyalarını değiştirmez; öğrendiklerini yalnızca `ajans-hafiza/`
içine yazar.

## Sınırlar (dürüstçe)

- Video, ajansın kendi hattıyla (Blender/Cycles CGI ve HTML/three.js hareket grafiği, ffmpeg post) üretilir.
  Yapay zeka video modelleri (Veo, Kling, Runway ...) için API anahtarı yoksa yapay zekâ klibi üretilmiş gibi
  yapılmaz; istenirse prompt paketi yazılır. CPU'da CGI render'ı yavaştır (1080×1920'de kare başı dakikalar):
  süre look-dev'de ölçülür, render arka planda parça parça ve kaldığı yerden devam ederek yürür; teslim saati
  bu ölçüme göre verilir.
- Lisanslı müzik ve Türkçe seslendirme (TTS) ortamda yok: ses izi tamamen sentetik "orijinal ses"tir;
  seslendirme için kendi kaydınızı ya da lisanslı bir TTS'i vermeniz gerekir.
- Fotoğraf gerçekçiliğinde görseller için kendi fotoğraflarınızı veya bir görsel üretim
  servisini bağlamanız sonucu belirgin şekilde iyileştirir.
- Telifli müzik, başka markaların logo/karakterleri ve gerçek kişi taklidi kullanılmaz.
- Finans kayıtları yönetim amaçlıdır; resmi muhasebe kaydının yerine geçmez. Vergi, KDV ve
  e-fatura kararları için mali müşavirinize danışın. Finans müdürü rakam uydurmaz; fiyat
  listesini (`ajans-hafiza/finans/fiyat-listesi.md`) sizin doldurmanız gerekir.

## Dosya yapısı

```
plugins/sanal-reklam-ajansi/
  .claude-plugin/plugin.json
  agents/        10 ajan
  commands/      /ajans, /ajans-video, /ajans-rapor, /ajans-finans, /ajans-gelistir
  skills/reklam-ajansi/
    SKILL.md     koordinatör iş akışı
    references/  iş akışları, gelişim döngüsü
    scripts/     hafiza_baslat.py, metrik_kaydet.py, finans.py, html_to_png.py, video_araclari.py
    templates/   brief şablonu, ajans-hafiza başlangıç dosyaları
  skills/art-direction/
    SKILL.md     kompozisyon, render üzerine tipografi, seri sistemi, premium/amatör denetimi
    references/  kompozisyon, tipografi, seri, kontrol listesi, kaçınılacak şablonlar, PiXeL örneği
  skills/cgi-render/        Blender/Cycles ürün ve mekân hattı (pxlib.py, post.py, ışık tarifleri)
  skills/hareket-tasarimi/  ritim, kamera, kinetik tipografi, sentetik ses (ses_tasarla.py), kare_birlestir.py
  skills/video-produksiyon/
    SKILL.md     düz istemden teslime video hattı, roller, üretim yolları, müdür kapıları V1–V3
    references/  asama-kapilari, shot-listesi-sablonu, render-planlama, teslim-ozellikleri
    scripts/     parca_render.py (tahmin/calistir/durum), html_kareler.py, teslim_denetle.py
```
