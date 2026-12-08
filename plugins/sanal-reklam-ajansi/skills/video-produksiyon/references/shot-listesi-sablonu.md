# Tretman + shot listesi şablonu

`video/tretman.md` kısa (≤ 1 sayfa), `video/shot-listesi.md` uygulanabilir (3D ekibi doğrudan keyframe'ler,
editör doğrudan bindirir). İkisini de **video-yonetmeni** yazar. Kural: saniye değil **kare**; her değer bir
sebebe bağlı. Ritim, kamera ve yazı kuralları `hareket-tasarimi/references/` içindedir; burada yalnız biçim var.
Dolu örnek: `ajans-hafiza/projeler/2026-12-07-pixel-led-gorselleri/gorseller/v5/reels/kurgu.md` (PiXeL v5 Reels).

---

## tretman.md
```
# Tretman — <marka> · <iş> · v<N> · <tarih>
Fikir (tek cümle, marka-sesi ile aynı): ...
Tek hareket: <filmi taşıyan kamera/biçim hareketi, ör. "pikselden salona tek plan geri çekilme">
Neden bu hareket: <ürünün hangi özelliğini kendiliğinden anlatıyor>
Görüntü dili: lens aralığı · ışık (anahtar/kontur/pratik) · renk (marka HEX'leriyle ilişki) · doku (gren, bloom)
Ses dili: <uğultu/nabız/olay sesleri; müzik politikası>
Yazı dili: <font, ağırlık, renk kuralı; kaç yazı kartı>
Üretim yolu: Y1 / Y2 / Y3 / Y4 / hibrit — gerekçe
Kıyas (kiyas.md'den): hazır araç ne verirdi → bizim filmde onun veremeyeceği 2+ şey
Riskler: <moiré, hacim maliyeti, insan yüzü, okunurluk ...>
```

## shot-listesi.md

### 0. Teknik çerçeve
| | |
|---|---|
| Süre | `<S>` sn = `<S×30>` kare, `frame_start=1`, 30 fps; `t = (f−1)/30` |
| Ana oran | 1080×1920; türetilen: 1:1, 16:9 (bkz. §6) |
| Vuruş ızgarası | 60 / 90 / 120 BPM = 30 / 20 / 15 kare |
| Güvenli alan | reklam: üst 270, alt 670 (yazı y ≤ 1250), yan 65 px · kapak 3:4: y 240–1680 |
| Plan yapısı | tek plan / kesmeli / eşleşen geçiş(ler) |
| Kapak karesi | f`<n>` (kancanın tepe anı + 0,1–0,3 sn) |

### 1. Plan tablosu
| # | Kareler | Süre | Amaç (tek yeni bilgi) | Kadraj · lens · f-stop | Kamera hareketi · easing | Işık / içerik olayları (kare) | Yazı | Ses olayı (kare) | Yol | Maliyet sınıfı | Risk |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P1 Kanca | 1–45 | 0,00–1,47 | "Bu ne?" | makro · 100 mm · f/8 | yavaş geri kayma, f1'de hareketli | f10 yanma %115 → f18 %100 | — | f10 tık | Y1 | B | firefly |
| P2 ... | | | | | | | T1 | | | | |
| P4 İmza | ... | ≥ 2 sn | logo, söz, CTA | | yavaş push-in / sabit | | Kart | son kart tık | Y2 | A | — |

Maliyet sınıfı (`render-planlama.md`): **A** ≤ 5 sn/kare · **B** ≤ 60 · **C** ≤ 300 · **D** > 300 (yalnız kahraman anı).

### 2. Keyframe tablosu (Y1/Y2 hareketli her kanal)
| Kanal | Kare → değer (easing) |
|---|---|
| Kamera (konum ya da `log_d`, lens, f-stop, shift) | f1 … (Vector) · f60 … (Auto Clamped) · f270 … (ease-out varış) |
| Işık / emisyon | |
| Nesne / modül | |
| Pozlama tepkisi | |

### 3. Yazı tablosu (metin-yazari doldurur; yönetmen zamanlar)
| Kod | Metin | Kelime | Giriş · tam okunur · çıkış (kare) | Okuma kuralı (≥ kelime×0,3 sn, ≥ 1,5 sn) | Konum (x, y bandı, px) | Font · renk |
|---|---|---|---|---|---|---|
| T1 | | | f91–100 · f105–150 · f150–157 | 4 → 1,5 sn ✓ | x 96, y 300–500 | |
| Beyan | "Görseller 3D görselleştirmedir." | 4 | | | y ≤ 1250, 26–28 px | |
| Kart | logo · söz · CTA · iletişim | | | toplam kelime | | |

### 4. Ses olayları (video-editoru `ses_tasarla.py` JSON'una çevirir)
| Kare | t (sn) | Olay | Tür (`ugultu`, `tik`, `whoosh yon=…`, `kilit`, `darbe`, `parlama`, `dusus`, `nabiz`, `serpinti`) | Kazanç | Görüntü karşılığı |
|---|---|---|---|---|---|

### 5. Animatik ve look-dev ayarları
| | Animatik | Look-dev / son |
|---|---|---|
| Çözünürlük | 270×480 (Y1) / 540×960 (Y2) | 1080×1920 |
| Örnek / ışık yolları / hacim / MB | 8 / 2 / kapalı / kapalı | plan |
| Look-dev kareleri | — | f`<kanca>`, f`<doruk>`, f`<kart>`, f`<en riskli>` |

### 6. Oran türetme notu (her plan için)
| Plan | 1:1 (1080×1080) | 16:9 (1920×1080) |
|---|---|---|
| P1 | merkez kırpım y=420 güvenli | ayrı kamera render (Y1, sınıf B) |
| P4 | Y2 yeniden yerleşim | Y2 yeniden yerleşim |
Seçenekler ve yasaklar: `teslim-ozellikleri.md` §2.

### 7. Sürüm notları
`v1 (V1 öncesi) · v2: f196 → f190 (ses yeniden üretildi, T2 kaydı)` gibi; V1 kilidinden sonraki her kare
kaydırması burada, gerekçesiyle.
