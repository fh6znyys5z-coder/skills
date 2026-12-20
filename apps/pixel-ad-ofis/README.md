# PiXeL Ad · Sanal Ofis

`sanal-reklam-ajansi` eklentisinin ajanlarını piksel bir ofiste gösterir. Her ajanın kendi odası
vardır; odada ajanın durumu (**boşta / çalışıyor / bitti**, gerekirse **hata**), üzerinde çalıştığı ya
da en son bitirdiği görev, proje klasörü ve süre görünür. Sağdaki **Ofis akışı** son hareketleri
listeler; bir odaya tıklayınca ajanın tanımı, araçları ve görev geçmişi açılır. Sayfa 2 saniyede bir
kendini yeniler.

![Sanal ofis](docs/ekranlar/ofis.png)

![Oda ayrıntısı](docs/ekranlar/ofis-ayrinti.png)

## Çalıştırma

Gereksinim: Python 3.10+. Ek paket, derleme ya da Node.js gerekmez.

```bash
cd apps/pixel-ad-ofis

# Önce görmek için: örnek olaylar üreten canlı demo
python3 server.py --demo

# Gerçek ajans: ajansı çalıştırdığınız klasördeki ajans-hafiza/ klasörünü verin
python3 server.py --hafiza ~/Projeler/kafem/ajans-hafiza
```

Tarayıcıda <http://localhost:8010> adresini açın.

Mac'te tek tık: Finder'da `baslat.command` dosyasına çift tıklayın. İlk açılışta ajansı çalıştırdığınız
klasörü pencereye sürükleyip bırakın (seçim `~/.pixel-ad-ofis` dosyasına kaydedilir); boş bırakırsanız
demo açılır.

| Seçenek | Varsayılan | Açıklama |
|---|---|---|
| `--hafiza` / `AJANS_HAFIZA` | `./ajans-hafiza` | Ajansın bilgi bankası klasörü |
| `--ajanlar` / `AJANS_AJANLAR` | `plugins/sanal-reklam-ajansi/agents` | Ajan tanımları (`*.md`) |
| `--port` / `PORT` | `8010` | |
| `--host` / `HOST` | `127.0.0.1` | iPad/telefondan aynı Wi-Fi'da açmak için `0.0.0.0` |
| `--bitti-dk` | `60` | "Bitti" rozeti bu kadar dakika sonra "Boşta"ya döner |
| `--zaman-asimi-dk` | `180` | Bundan uzun süre bitmeyen görev (ör. kapanan oturum) artık "Çalışıyor" sayılmaz |
| `--demo` | kapalı | Geçici klasörde örnek olaylar üretir |

## Durumlar nereden geliyor?

Eklenti artık ajan çağrılarını kaydeden bir Claude Code hook'u içeriyor
(`plugins/sanal-reklam-ajansi/hooks/hooks.json`). Koordinatör bir ajanı (`Agent`/`Task` aracı ile
`sanal-reklam-ajansi:<ajan>`) çağırdığında ve ajan bitirdiğinde, hook çalışma klasöründeki
`ajans-hafiza/ofis/olaylar.jsonl` dosyasına bir satır ekler. Sanal ofis yalnızca bu dosyayı ve ajan
tanımlarını okur; hiçbir şeyi değiştirmez.

- Hook yalnızca bu ajansın ajanlarını kaydeder ve `ajans-hafiza/` yoksa hiçbir şey yazmaz.
- Hook hata verse bile ajanları durdurmaz (her zaman 0 ile çıkar).
- Eklentiyi bu sürüme güncelledikten sonra Claude Code'u yeniden başlatın ki hook yüklensin.

Ajanlar alt ajan olarak değil de koordinatörün kendisi tarafından üstlenildiğinde (eklentisiz kullanım),
durum elle de yazılabilir:

```bash
python3 <skill>/scripts/ofis_durum.py basla --ajan metin-yazari --gorev "Kış sloganları" --proje 2026-12-20-kis
python3 <skill>/scripts/ofis_durum.py bitir --ajan metin-yazari --ozet "5 slogan, 2'si seçildi"
```

## Yeni ajan eklemek

`plugins/sanal-reklam-ajansi/agents/` klasörüne eklenen her `.md` ajan dosyası (ör.
`sinematik-prompt-yazari.md`) sunucu yeniden başlatılmadan bir sonraki yenilemede kendi odasını
alır. İsim, simge ve oda rengi `ofis.py` içindeki `ODA_BILGISI` tablosundan gelir; tabloda olmayan
ajanlar dosya adından üretilen isim ve otomatik renkle görünür.

## Testler

```bash
cd apps/pixel-ad-ofis
python3 -m unittest discover -s tests     # ya da: pytest
```

Testler ajan okuma, durum çıkarma (paralel görevler, hata, zaman aşımı), hook betiğinin gerçek
girdiyle çalışması ve HTTP sunucusunu kapsar.

## Dosyalar

```
apps/pixel-ad-ofis/
  server.py        HTTP sunucusu (+ --demo)
  ofis.py          ajan okuma ve olaylardan durum çıkarma
  static/          index.html, styles.css, app.js (piksel sahneler SVG ile çizilir)
  tests/           unittest testleri
  baslat.command   Mac'te çift tıkla başlatma
  docs/ekranlar/   ekran görüntüleri
```
