# Ses tasarımı

## Lisans ilkesi
- Instagram/Facebook işletme hesabı: yalnız Meta Sound Collection, orijinal ses ya da lisansı
  belgeli müzik. Trend şarkı yok. Lisanslı müzikli Reels boost edilemeyebilir/sessize alınabilir.
- Lisanslı müzik yoksa: **tamamen üretilmiş ses** (`scripts/ses_tasarla.py`). Hiçbir örnek, loop
  ya da kütüphane sesi kullanılmaz; her ses ffmpeg `aevalsrc` (matematiksel ifade) ve
  `anoisesrc` (üretilmiş gürültü) + süzgeçtir. Bu "orijinal ses"tir; teslim notunda böyle yazılır.
- Sonradan Sound Collection'dan müzik eklenecekse sentetik iz müziğin altında "ses efekti
  katmanı" olarak kalır; müzik −6/−10 dB altta değil, efektler müziğin üstünde okunur.

## Olay → ses eşlemesi
| Görüntü olayı | Ses | `ses_tasarla.py` türü | Tipik kazanç |
|---|---|---|---|
| Ekran/cihaz enerjisi, karanlık ortam | Düşük frekanslı uğultu + oda havası | `ugultu` (zarf ile) | −10/−12 dB |
| Piksel/ışık yanması | Kısa parlak "tık" | `tik` | 0/−6 dB (kanca), −12 dB (küçükler) |
| Kamera hızlanması, ölçek atlaması | Yükselen whoosh (bant süpürme) | `whoosh yon=yukari` | −6 dB |
| Yavaşlama, oturma | Alçalan whoosh | `whoosh yon=asagi` | −12/−15 dB |
| Mekanik birleşme | Kilit (gövde + mandal) | `kilit` | −4/−7 dB |
| Işıklar kararır | Düşen ton | `dusus` | −12 dB |
| Ekran açılışı (doruk) | Alçak darbe + parlak akor | `darbe` + `parlama` | −3 / −9 dB |
| Ritim/tempo | Düşük tempolu elektronik nabız | `nabiz bpm=60` | −11/−12 dB |
| Piksel dağılması/toplanması | Rastgele küçük tıklar | `serpinti` | −15 dB |

- Ses, görüntü olayıyla **aynı karede** başlar; whoosh'un tepesi olayın karesine denk gelir
  (`yukari` için tepe süresinin %72'sinde → başlangıç = olay − 0,72 × süre).
- Doruktan önce 0,3–0,6 sn ses düşüşü (nefes) doruğu büyütür.
- Telefon hoparlörü ~150 Hz altını vermez: alçak sesler (uğultu, darbe) harmonik içermeli
  (betikteki uğultu 110–275 Hz harmonikleriyle duyulur). Kulaklıkta ve telefonda dinleyerek kontrol et.

## Ses yüksekliği
- Hedef **−14 LUFS entegre (±1)**, gerçek tepe ≤ −1,5 dBTP, 48 kHz.
- `ses_tasarla.py` ve `kare_birlestir.py --ses` bunu doğrusal kazanç + tepe sınırlayıcıyla yapar
  (kısa seste loudnorm'un dinamik modu "pompalama" yapar; o yüzden yinelemeli kazanç).
- Kontrol: `ffmpeg -i film.mp4 -af ebur128=peak=true -f null -`.

## Olay dosyası
`python3 scripts/ses_tasarla.py --ornek` örnek JSON'u verir. Zamanlar saniyedir;
kurgu tablosundaki kare numarasından `t = (f − 1) / 30` ile çevrilir. Betik her çalıştırmada
`<cikti>.filtergraph.txt` bırakır (aynı ses yeniden üretilebilir).
