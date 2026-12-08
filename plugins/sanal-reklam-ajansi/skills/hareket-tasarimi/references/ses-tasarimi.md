# Ses tasarımı

## Lisans ilkesi
- Instagram/Facebook işletme hesabı: yalnız Meta Sound Collection, orijinal ses ya da lisansı
  belgeli müzik. Trend şarkı yok. Lisanslı müzikli Reels boost edilemeyebilir/sessize alınabilir.
- Lisanslı müzik yoksa: **tamamen üretilmiş ses** (`scripts/ses_tasarla.py`). Hiçbir örnek, loop
  ya da kütüphane sesi kullanılmaz; her ses ya ffmpeg `aevalsrc`/`anoisesrc` + süzgeç (motor `ffmpeg`, v1)
  ya da numpy ile üretilmiş gürültü + süzgeç + kısa modal rezonans (motor `katmanli`, v2) dir.
  Bu "orijinal ses"tir; teslim notunda böyle yazılır.
- Sonradan Sound Collection'dan müzik eklenecekse sentetik iz müziğin altında "ses efekti
  katmanı" olarak kalır; müzik −6/−10 dB altta değil, efektler müziğin üstünde okunur.

## İki motor: hangisi ne zaman
| | `ffmpeg` (v1, varsayılan) | `katmanli` (v2, **müşteri işi için standart**) |
|---|---|---|
| Ses kaynağı | saf sinüs + üstel sönüm, tek gürültü süpürmesi | gürültü patlaması (transient) + kısa modal doku (T60 ≤ 20 ms) + gövde + doyurulmuş 120–400 Hz katmanı + sentetik oda |
| Telefonda | **"bip" duyulur**; enerjinin ~%90'ı 150 Hz altında, doruk telefonda kaybolur (PiXeL inceleme-10: doruk kancadan 12 dB sessiz) | mekanik tık/kilit, darbe 120–400 Hz harmonikleriyle duyulur (PiXeL: doruk kancadan +12,6 dB, 150 Hz altı %53) |
| Kullanım | hızlı taslak, eski dosyaların aynen yeniden üretimi | animatik kapısı ve teslim |

Seçim: JSON'da üst düzey `"motor": "katmanli"` (olay başına `"motor"` ile karıştırılabilir) ya da
`--motor katmanli`. Eski JSON'lar değişmeden **birebir aynı** sesi verir (geri uyumlu, test edildi).
`"tohum"` sabitse çıktı bit düzeyinde tekrarlanır; her çalıştırma `<cikti>.tarif.json` bırakır.

### Katmanlı motorun reçeteleri (gerçek bir sesin katmanları)
| Tür | Katmanlar | Ayar anahtarları |
|---|---|---|
| `tik` | 2–4 ms bant geçiren gürültü patlaması (`ton` merkezli) + tek örnek "kenar" (HP 1,5 kHz) + 4 inharmonik mod (T60 6–12 ms) + 650 Hz gövde + alçak "tok" + oda | `ton`, `govde`, `metal`, `sert`, `pan`, `oda`, `oda_rt60` |
| `kilit` | **gövde** (380 Hz bant gürültü + 2–3 periyotluk doyurulmuş thud + snap + alüminyum kasa modları T60 12 ms) → `mandal_ms` (30) sonra **mandal** (4,5 kHz snap + metal modlar T60 8–14 ms + küçük tıkırtı). Saf sinüs yok | `mandal_ms`, `mandal`, `metal`, `pan` |
| `darbe` | çatlama (HP 700) + perde düşüşlü sub (72→38 Hz) + **doyurulmuş 120–400 Hz katmanı** (telefonda duyulan kısım) + 900 Hz punch + gövde + hava kuyruğu + elektrik çıtırtısı + salon odası (RT60 1,4 s) | `harmonik`, `catlama`, `punch`, `alt`, `elektrik` |
| `acilis` (yeni) | ekran açılışı / doruk: `darbe` + tarama "zip"i (120 Hz AM gürültü, 7 kHz→2 kHz) + hızlı şişen hava (600 Hz→5 kHz) + `parlama` pad'i (`pad_db` ile ayrı) | `pad_db`, `hava`, `hava_tepe`, `tarama`, + darbe anahtarları |
| `parlama` | detune harmonikler (her kısmi 3 ses, ±7 sent, rastgele faz), açılan alçak geçiren (900 Hz→7 kHz), altında pembe gürültü **nefes**; **tremolo yok** | `kok`, `atak`, `ac_sure`, `nefes` |
| `vurgu` (yeni) | son kart: 180 ms önden şişen ters hava + keçe "tap" + 420 Hz gövde + küçük doyurulmuş sub + 6,5 kHz parıltı. Zil/sinüs yok | `on`, `tap`, `alt` |
| `whoosh` | iki kanal pembe gürültü STFT bant süpürmesi + 2,2× hava katmanı + kahverengi alt + hafif pan hareketi | `f1`, `f2`, `yon`, `sure`, `tepe` (oran; döngü sonunda 0,8 → iz bitmeden söner) |
| `hava` (yeni) | salon havası: pembe gürültü 150 Hz–6 kHz + 1,1 kHz hafif tepe + salon yansıması, mutlak zarf | `zarf`, `lp`, `tepe_hz`, `oda_rt60` |
| `dusus` | kontaktör "klonk" (`role`) + 8 harmonikli düşen ton, kapanan alçak geçiren + alçalan bant gürültüsü | `role`, `role_kazanc`, `f1`, `f2` |
| `nabiz` | perde düşüşlü kick + doyurulmuş 120–320 Hz + küçük klik | `bpm`, `frekans` |
| `ugultu` | 55 Hz + 8 harmonik (`harmonikler` listesi; temeli değil 2.–4. harmonikleri öne alın) + şebeke vızıltısı + oda havası + zarf | `harmonikler`, `vizilti`, `hava`, `alt`, `zarf` |
| `serpinti` | rastgele `tik`'ler (pan ve ton dağılımlı) | `adet`, `tohum` |

Olaylar tepe 0,9'a normalize edilir; denge **yalnız `kazanc_db`** ile kurulur. Karışım normalizasyondan önce
**yumuşak kırpıcıdan** geçer (birkaç ms'lik çatlama tepelerini tavanda yuvarlar; sınırlayıcı pompalamaz).
Sınırlayıcı `latency=1` ile çalışır: v1'deki 2 ms'lik ses gecikmesi giderildi (senkron artık 0–0,6 ms).

## Ölçüm: "dinleyerek değil, telefonda ölçerek"
`--rapor rapor.md` (üretimle) ya da `--olc ses.wav olaylar.json --rapor rapor.md` (herhangi bir iz) şunları yazar:
- −14 LUFS / dBTP / LRA, toplam enerjinin 150 Hz altı payı;
- **telefon simülasyonu** (4. derece yüksek geçiren, `--telefon-hp` 300 ve 200 Hz): en yüksek 50 ms RMS ve tepe anı;
- olay başına telefonda tepe / 50 ms / 400 ms RMS, **maskeleme marjı** (olayın 10 ms RMS tepesi − önceki 300 ms
  medyanı) ve olay penceresinin 150 Hz altı payı;
- `"etiket": "kanca"` ve `"etiket": "doruk"` verilen olaylar için **doruk − kanca** farkı (her iki süzgeçte);
- katmanlı motorda olay başına **tonal çınlama** (500 Hz–12 kHz, aynı frekansta ≥ 22 ms kalan dar bant bileşen,
  −30 dB'ye düşüş süresi; algılama tabanı ≈ 20 ms → "0" = 20 ms'den kısa) ve tonal pay.

**Kabul (müşteri işi):** telefonda en yüksek an doruk; doruk − kanca ≥ 6 dB (tepe, 50 ms, 400 ms); her olayın
marjı ≥ +3 dB; transient olaylarda çınlama 0 (≤ 20 ms); −14 ±1 LUFS; ≤ −1,5 dBTP. Pad (`parlama`, `acilis-pad`)
tasarım gereği tonaldır, çınlama ölçütüne girmez; tremolo kullanılmaz.

### Kanca ↔ doruk dengesi (öğrenilen)
- Seyrek bir SFX izinde −14 LUFS için ~+14 dB kazanç gerekir; doruk tavana dayanır. Doruğu telefonda büyük
  yapan şey kazanç değil **içeriktir**: sub'ı kısın (`alt` 0,45), çatlama/harmonik/elektriği açın.
- Kancanın tepesi doruktan 6 dB aşağıda kalmalı; kanca tıkını `sert` 0,6 + `govde` 1,5 ile "tok" yapın
  (tepe düşer, telefonda gövde kalır) ve ilk 2 sn uğultuyu %35–45'e indirin → kanca zeminden +20 dB sıyrılır.
- Komşu küçük olaylar (komşu tık, ikincil kilit) kanca/ana kilitten 4–6 dB aşağıda; kanca hiçbir küçük olaydan sessiz olmasın.

## Olay → ses eşlemesi
| Görüntü olayı | Ses | `ses_tasarla.py` türü | Tipik kazanç |
|---|---|---|---|
| Ekran/cihaz enerjisi, karanlık ortam | Düşük frekanslı uğultu + oda havası | `ugultu` (zarf ile) | −10/−12 dB |
| Piksel/ışık yanması | Kısa parlak "tık" | `tik` | 0/−6 dB (kanca), −12 dB (küçükler) |
| Kamera hızlanması, ölçek atlaması | Yükselen whoosh (bant süpürme) | `whoosh yon=yukari` | −6 dB |
| Yavaşlama, oturma | Alçalan whoosh | `whoosh yon=asagi` | −12/−15 dB |
| Mekanik birleşme | Kilit (gövde + mandal) | `kilit` | −4/−7 dB (v2: −11/−12) |
| Işıklar kararır | Düşen ton | `dusus` | −12 dB |
| Ekran açılışı (doruk) | Alçak darbe + parlak akor | `darbe` + `parlama` (v2: tek `acilis`) | −3 / −9 dB (v2: −8, pad −5) |
| Son kart / logo | Yumuşak ama duyulan vurgu | `vurgu` (v2) | −10 dB |
| Ritim/tempo | Düşük tempolu elektronik nabız | `nabiz bpm=60` | −11/−12 dB |
| Piksel dağılması/toplanması | Rastgele küçük tıklar | `serpinti` | −15 dB |

- Ses, görüntü olayıyla **aynı karede** başlar; whoosh'un tepesi olayın karesine denk gelir
  (`yukari` için tepe süresinin %72'sinde → başlangıç = olay − 0,72 × süre).
- Doruktan önce 0,3–0,6 sn ses düşüşü (nefes) doruğu büyütür.
- Telefon hoparlörü ~150–300 Hz altını vermez: alçak sesler (uğultu, darbe) harmonik içermeli; kontrol
  `--rapor` telefon simülasyonuyla yapılır (yukarıda). Saf sinüs + üstel sönümlü "tık" telefonda bip olur: v2 kullan.

## Ses yüksekliği
- Hedef **−14 LUFS entegre (±1)**, gerçek tepe ≤ −1,5 dBTP, 48 kHz.
- `ses_tasarla.py` ve `kare_birlestir.py --ses` bunu doğrusal kazanç + tepe sınırlayıcıyla yapar
  (kısa seste loudnorm'un dinamik modu "pompalama" yapar; o yüzden yinelemeli kazanç).
- Kontrol: `ffmpeg -i film.mp4 -af ebur128=peak=true -f null -`.

## Olay dosyası
`python3 scripts/ses_tasarla.py --ornek` (v1) / `--ornek --motor katmanli` (v2) örnek JSON'u verir.
Örnek gerçek iş: `ajans-hafiza/projeler/2026-12-07-pixel-led-gorselleri/gorseller/v5/reels/ses/pixel-reels-olaylar-v2.json`. Zamanlar saniyedir;
kurgu tablosundaki kare numarasından `t = (f − 1) / 30` ile çevrilir. Betik her çalıştırmada
`<cikti>.filtergraph.txt` bırakır (aynı ses yeniden üretilebilir).
