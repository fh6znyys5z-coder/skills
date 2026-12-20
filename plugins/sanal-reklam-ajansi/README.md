# Sanal Reklam Ajansı (Claude Code eklentisi)

Claude Code içinde çalışan, kendi kendini geliştiren sanal bir reklam ajansı.
Bir müdür (kreatif direktör) ekibi yönetir, her işi kalite rubriğine göre denetler, size
geri bildirim verir ve her projeden öğrendiklerini ajansın bilgi bankasına yazar.

## Ekip

| Ajan | Görev |
|---|---|
| **ajans-muduru** | Plan, görev dağılımı, kalite kontrol (100 puanlık rubrik), revizyon notları, Müdür Raporu, retrospektif, bilgi bankası bakımı |
| **strateji-arastirmaci** | Hedef kitle / rakip analizi, kreatif konseptler; web'de trend ve yapay zeka araç araştırması |
| **metin-yazari** | Slogan, başlık, gönderi metni, CTA, hashtag, video senaryosu, seslendirme metni |
| **grafik-tasarimci** | Afiş, gönderi, carousel, story, banner, kapak, logo taslağı (HTML/SVG → PNG/PDF) |
| **video-editoru** | ffmpeg ile kurgu, kesme, altyazı, ses normalizasyonu, platform formatları, slayt-video |
| **ai-video-uretmeni** | Stil rehberi, storyboard, Sora/Veo/Kling/Runway vb. için prompt paketleri; API anahtarı varsa üretim, yoksa animatik |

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

Gereksinimler: Python 3.10+, `ffmpeg`, Chrome/Chromium (veya Python Playwright).

## Kullanım

| Komut | Ne yapar |
|---|---|
| `/ajans <iş tarifi>` | Yeni iş: brief → plan → üretim → müdür kontrolü → teslim + Müdür Raporu → öğrenme |
| `/ajans-rapor` | Müdürden yönetim raporu: metrikler, trend, açık işler, öneriler |
| `/ajans-gelistir [odak]` | Gelişim döngüsü: trend/araç araştırması, metrik analizi, dersleri ve ajan talimatlarını güncelleme |

Komut kullanmadan da olur: "Kafem için 3 Instagram gönderisi hazırla" gibi bir istek
`reklam-ajansi` skill'ini tetikler.

Örnekler:
- `/ajans Diş kliniğim için kış kampanyası: 2 gönderi, 1 story, 15 sn Reels`
- `/ajans Ürün fotoğraflarım ./urunler klasöründe; bunlardan 20 sn'lik bir TikTok videosu yap`
- `/ajans Yeni enerji içeceğimiz için 30 sn'lik yapay zeka reklam filmi`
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

## Sanal ofis (PiXeL Ad)

Ajanları kendi odalarında, çalışırken görmek için: `apps/pixel-ad-ofis` (çalıştırma:
`python3 apps/pixel-ad-ofis/server.py --hafiza <klasör>/ajans-hafiza`, ayrıntı o klasörün README'sinde).
Eklentideki `hooks/hooks.json`, ajan çağrılarını `ajans-hafiza/ofis/olaylar.jsonl` dosyasına kaydeder;
ofis bu dosyadan her ajanın durumunu (boşta / çalışıyor / bitti) ve son görevini gösterir.

## Sınırlar (dürüstçe)

- Yapay zeka video modelleri (Sora, Veo, Kling, Runway ...) için ortamda API anahtarı ve
  ağ erişimi yoksa ajans video üretmiş gibi yapmaz: prompt paketi + storyboard + animatik
  teslim eder, promptları hangi araçta nasıl çalıştıracağınızı yazar.
- Fotoğraf gerçekçiliğinde görseller için kendi fotoğraflarınızı veya bir görsel üretim
  servisini bağlamanız sonucu belirgin şekilde iyileştirir.
- Telifli müzik, başka markaların logo/karakterleri ve gerçek kişi taklidi kullanılmaz.

## Dosya yapısı

```
plugins/sanal-reklam-ajansi/
  .claude-plugin/plugin.json
  agents/        6 ajan
  commands/      /ajans, /ajans-rapor, /ajans-gelistir
  hooks/         hooks.json: ajan çağrılarını sanal ofis için kaydeder
  skills/reklam-ajansi/
    SKILL.md     koordinatör iş akışı
    references/  iş akışları, gelişim döngüsü
    scripts/     hafiza_baslat.py, metrik_kaydet.py, html_to_png.py, video_araclari.py, ofis_durum.py
    templates/   brief şablonu, ajans-hafiza başlangıç dosyaları
```
