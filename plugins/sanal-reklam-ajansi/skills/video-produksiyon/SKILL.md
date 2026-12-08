---
name: video-produksiyon
description: Ajansın uçtan uca video prodüksiyon hattı. Kullanıcı düz bir istemle video istediğinde ("X için 15 sn Reels", "ürün filmi", "Shorts/TikTok", "YouTube reklamı", "animasyonlu tanıtım", "logo açılışı") ya da bir video işi brief'ten teslime yönetilecekken kullan. İstemi brief'e çevirir, marka kapısından geçirir; konsept → tretman/storyboard/shot listesi → animatik (müdür kapısı V1) → look-dev kareleri ve ölçülmüş render planı (V2) → parça parça, arka planda, kaldığı yerden devam eden son render → kurgu/renk/ses/yazı → 9:16, 1:1, 16:9 ve kapak teslim paketleri → teknik denetim ve müdür kapısı V3. Görüntüyü cgi-render ve hareket-tasarimi skill'leriyle üretir; bu skill sırayı, rolleri, kapıları, süre bütçesini ve teslimi yönetir.
---

# Video prodüksiyon hattı

Ajans "video oluşturabilir" demek, **düz bir istemden yayınlanabilir bir film** teslim edebilmek demektir;
hazır bir yapay zekâ video aracının aynı istemle vereceği klibi değil. Fark üç yerden gelir ve hat bu üçünü
kapılarla kilitler: **fikir** (tek cümle, tek hareket), **zanaat** (kare-hassas ritim, ses-görüntü senkronu,
marka kimliğine birebir görüntü ve yazı) ve **disiplin** (onaylanmamış hiçbir şey pahalı aşamaya geçmez).

Bu skill yönetimi anlatır. Uygulama bilgisi başka yerdedir; burada tekrar edilmez:
| Konu | Nerede |
|---|---|
| Ritim, kanca, bölüm yapısı, geçişler | `../hareket-tasarimi/references/ritim-ve-kurgu.md` |
| Kamera sözlüğü, easing, log-mesafe, DOF | `../hareket-tasarimi/references/kamera-hareketi.md` |
| Ekran yazısı: güvenli alan, okuma süresi, hareket | `../hareket-tasarimi/references/kinetik-tipografi.md` |
| Sentetik ses, olay → ses eşlemesi, lisans | `../hareket-tasarimi/references/ses-tasarimi.md`, `scripts/ses_tasarla.py` |
| Kare dizisi → MP4, kapak, codec | `../hareket-tasarimi/references/teslim.md`, `scripts/kare_birlestir.py` |
| Blender/Cycles sahne, malzeme, ışık, LED | `../cgi-render/SKILL.md`, `scripts/pxlib.py`, `references/isik-tarifleri.md` |
| Render üstüne tipografi, negatif alan | `../art-direction/SKILL.md` |
| Brief, marka kapısı, hafıza, metrik | `../reklam-ajansi/SKILL.md` |

## Kaynaklar (bu skill)
| Yol | Ne |
|---|---|
| `references/asama-kapilari.md` | Her aşamanın girdi/çıktı/sorumlu/kabul ölçütü; V1–V3 kapı listeleri; video fark testi |
| `references/shot-listesi-sablonu.md` | Tretman + shot listesi + yazı/ses/keyframe tabloları (kare numaralı) |
| `references/render-planlama.md` | Ölçülmüş süreler, tahmin yöntemi, bütçe kırmızı çizgileri, maliyet düşürme merdiveni, parça render ve devam |
| `references/teslim-ozellikleri.md` | Teslim paketi, oran türetme (1:1, 16:9), ana kopya, kapaklar, adlandırma, teslim notu |
| `scripts/parca_render.py` | `tahmin` (gerçek ölçüm) · `calistir` (eksik kareleri parça parça, kilitli, devam edebilir) · `durum` |
| `scripts/html_kareler.py` | HTML/CSS/canvas/three.js animasyonu → deterministik PNG dizisi (`--seffaf` ile yazı katmanı) |
| `scripts/teslim_denetle.py` | Teslim dosyalarının ölçü/fps/codec/süre/faststart/LUFS/tepe/ilk kare/kararma/SSIM denetimi + temas baskısı |

## Ekip ve sorumluluk
| Aşama | Sorumlu (yazar/üretir) | Katkı | Kapı |
|---|---|---|---|
| A0 İstem → brief, marka kapısı | koordinatör | — | V0 marka kapısı (ikili: var/yok) |
| A1 Konsept | `marka-sesi-direktoru` (fikir cümlesi, söz) + `video-yonetmeni` (görüntü fikri, tretman) | `ai-video-uretmeni` (`kiyas.md`: düz istem kıyası), `strateji-arastirmaci` (gerekirse) | — (V1'de birlikte) |
| A2 Storyboard + shot listesi | `video-yonetmeni` | `metin-yazari` (ekran yazısı/VO, karakter sınırıyla), `3d-hareket-tasarimcisi` (fizibilite, kaba süre) | — |
| A3 Ses ön tasarımı | `video-editoru` (`ses_tasarla.py`) | yönetmen olay listesini kare numarasıyla verir | — |
| A4 Animatik | `3d-hareket-tasarimcisi` (Y1/Y2-3D) ya da `grafik-tasarimci` (Y2-HTML); birleştirme `video-editoru` | — | **V1 müdür** |
| A5 Look-dev + render planı | `3d-hareket-tasarimcisi` / `grafik-tasarimci`; plan `video-yonetmeni` | `finans-muduru` (ücretli işte süre = maliyet) | **V2 müdür** |
| A6 Son render | `3d-hareket-tasarimcisi` (`parca_render.py`, arka planda) | yönetmen `durum` ve ara KK | — |
| A7 Post (kurgu, renk, yazı, ses, altyazı, ana kopya) | `video-editoru` | yönetmen kurgu kararları (`kurgu-kararlari.md`), `grafik-tasarimci` (yazı/son kart tasarımı) | yönetmen iç onayı |
| A8 Teslim paketleri | `video-editoru` | `grafik-tasarimci` (kapaklar, 16:9 yerleşimi) | `teslim_denetle.py` GEÇTİ |
| A9 Son inceleme, rapor, öğrenme | `ajans-muduru` | — | **V3 müdür** (rubrik ≥ 85) |

Kural: **en az ajanla.** Müşterinin kendi videosunu kesip altyazılamak gibi tek üreticili işlerde
yönetmen ve kapılar sadeleşir (müdür planında gerekçesiyle): `video-editoru → müdür V3`. Ama fark testi
yine uygulanır; müşteri medyası referanstır (ders 15).

## Üretim yolları (A2'de yönetmen seçer, V1'de müdür onaylar)
| Yol | Ne için | Bu makinede hız (ölçülmüş) | Not |
|---|---|---|---|
| **Y1 CGI** (Blender/Cycles, `cgi-render`) | Fotogerçekçi ürün/mekân, malzeme, ışığın fiziği | animatik 270×480/8 örnek ≈ 2,6 sn/kare; son 1080×1920/128 örnek + hacim + MB ≈ 1100 sn/kare (paylaşımlı CPU) | En pahalı yol; render planı zorunlu |
| **Y2 Hareket grafiği** (HTML/CSS/canvas/three.js → `html_kareler.py`) | Kinetik tipografi, son kart, veri/ikon animasyonu, 2.5D, stilize 3D | ≈ 1–1,5 sn/kare (2 paralel Chrome) | Hızlı; marka fontu/SVG birebir |
| **Y3 Müşteri çekimi + ajans kompoziti** | Gerçek mekân/insan kanıtı gereken işler | kurgu hızında | Ham çekim ana görüntü olamaz; art direction'lı kompozit ya da kanıt karesi (kalite-standartlari kesin ret) |
| **Y4 Yapay zekâ video** (API varsa) | Gerçekçi atmosfer, organik hareket, insan siluetli sahne | servis süresi | API yoksa üretilmez; `ai-video-uretmeni` prompt paketi yazar, film Y1/Y2 ile yapılır |
| **Hibrit** (en sık) | Y1 kahraman plan(lar) + Y2 yazı/son kart (+ Y3 kanıt karesi) | — | Pahalı yol yalnız fikri taşıyan saniyelere |

Yazı hiçbir yolda görüntüye gömülmez; Y2 saydam katman (`html_kareler.py --seffaf`) olarak post'ta bindirilir
(ders 4; metin değişince render tekrarlanmaz).

## Hat (sırayla; ayrıntı ve kabul ölçütleri `references/asama-kapilari.md`)
1. **A0 İstem → brief.** Düz istemi `brief.md`'ye çevir. Varsayılanlar (istemde yoksa): 1080×1920, 30 fps,
   istenen süre ±0,5 sn (yoksa 15 sn), reklam güvenli alanı (alt 670 px), sesi kapalı izlemeye göre tasarım,
   sentetik orijinal ses, paket = 9:16 ana + 1:1 + 16:9 + kapaklar + yazısız ana kopya.
   **Marka kapısı (V0):** marka dosyası müşteriden alınmamışsa yalnız bunu sor (tek mesaj, kontrol listesi);
   yaratıcı yön sorulmaz (ders 13) — departmanlar tartışır, müdür karar verir.
2. **A1 Konsept.** Marka sesi fikir cümlesini, yönetmen görüntü fikrini (tek hareket) yazar; `ai-video-uretmeni`
   aynı düz istemin hazır bir araçta ne vereceğini `kiyas.md`'ye yazar (fark testinin somut karşılaştırma noktası).
3. **A2 Tretman + storyboard + shot listesi** (`references/shot-listesi-sablonu.md`): kare numaralı; her planın
   amacı, kamera, ışık/içerik olayı, yazı kodu, ses olayı, üretim yolu ve maliyet sınıfı. Yazılar
   karakter ve okuma süresi sınırıyla metin yazarından gelir.
4. **A3 Ses ön tasarımı.** Olay JSON'u kare numaralarından üretilir; animatik sesle izlenir (senkron V1'de denetlenir).
5. **A4 Animatik → V1.** Tüm süre, düşük çözünürlük, kılavuzlu (güvenli alan + kare no) ve temiz iki sürüm.
   V1 fikri ve zamanlamayı kilitler; fikir burada ucuza ölür, son render'da değil.
6. **A5 Look-dev → V2.** Son çözünürlük ve son ayarlarla 3–5 anahtar kare (kanca, doruk, son kart + en riskli
   kare), `montage` karşılaştırması; aynı karelerle `parca_render.py tahmin` → `render-plani.md`. V2 görüntüyü
   ve süre bütçesini birlikte onaylar.
7. **A6 Son render.** `parca_render.py calistir` arka planda (`run_in_background`), kilitli, kaldığı yerden devam
   eder. Her ~60 karede temas baskısıyla ara KK (firefly, flicker, moiré, kayan kare).
8. **A7 Post.** Kareler + yazı katmanları + ses → **ana kopya** (ProRes 422 HQ ya da CRF ≤ 12); renk yalnız
   düzeltme (render'da yapılmayan şey post'ta "kurtarılmaz"); altyazı yalnız konuşma varsa (SRT + gömülü).
9. **A8 Teslim paketleri** (`references/teslim-ozellikleri.md`) → `teslim_denetle.py` hepsi GEÇTİ.
10. **A9 V3.** Müdür rubriği (video ek maddeleriyle) puanlar; ≥ 85 onay. Müdür Raporu, müşteri puanı,
    retrospektif, `metrik_kaydet.py --tur video`.

## Proje klasörü
```
projeler/<YYYY-AA-GG>-<ad>/
  brief.md  plan.md  ses-kilavuzu.md (varsa)
  video/
    kiyas.md  tretman.md  shot-listesi.md  render-plani.md  kurgu-kararlari.md  yonetmen-notu.md
    ses/        olaylar.json  ses.wav  ses.filtergraph.txt
    animatik/   kareler/  animatik-kilavuzlu.mp4  animatik.mp4
    lookdev/    f####.png  lookdev-karsilastirma.png  olcum (render-gunlugu.csv)
    sahne/      sahne.py  sahne.blend          (Y1)   ·   hareket/  *.html (Y2)
    render/<plan>/####.png  render-gunlugu.csv
    post/       yazi/####.png  ana-9x16.mov  altyazi.srt
    teslim/     <marka>-<is>-v<N>-<oran>.mp4  kapaklar  teslim-notu.md  teslim-kk.md
  inceleme-V1.md  inceleme-V2.md  inceleme-V3.md  retrospektif.md
```

## Dürüstlük
- Üretilemeyen şey üretilmiş gibi sunulmaz: API yoksa yapay zekâ klibi yoktur; render bitmediyse "bitti" denmez,
  `durum` çıktısı ve kalan süre söylenir.
- Fotogerçekçi CGI'de teslim notuna "3D görselleştirmedir" yazılır; gerçekte olmayan bir kurulum "referans iş"
  gibi sunulmaz. Gerçekçi yapay zekâ sahnesinde platformun yapay zekâ beyanı hatırlatılır.
- Müzik: yalnız sentetik orijinal ses, Meta Sound Collection ya da lisansı belgeli müzik. Seslendirme (VO) için
  ortamda Türkçe TTS yok: müşteri kaydı ya da lisanslı TTS gelmedikçe film sessiz izlemeye göre kurulur ve
  bu, brief'te varsayım olarak yazılır.
