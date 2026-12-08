# Devir / durum dosyası — PiXeL LED v5 serisi + Reels PX-06

Son güncelleme: 2026-12-08. Oturum kesilirse yeni oturum buradan devam eder.

## Kilitli kararlar
- Başlıklar: karar.md (01–05). Beyan: "Temsilî 3D görselleştirmedir." PX-01…05 gönderiler, PX-06 Reels.
- İletişim: WhatsApp 0532 696 72 99 (ikonlu) · info@pixelxnetwork.com. 38 kodu, LED kalp, 7/24 yasak.
- Fark testi (kalite-standartlari §0): fotoğraf+yazı = otomatik ret, ≤70. Kullanıcıya yalnız ≥85 kareler gider.

## Fotoğraf serisi (gorseller/v5/)
| Kare | Durum | Sonraki adım |
|---|---|---|
| 01 | ONAY 86 (kilitli) | — |
| 03 | inceleme-11: 74 REVİZYON (mermer ≤170 luma, AO, bazalt kenar/ışık) | 3D tasarımcı #1 malzeme+ışık turu; 85 altı kalırsa seriden çıkar, PX yeniden numaralanır |
| 04 | inceleme-11: 82 REVİZYON (gökyüzü ≤70, ekran zemini ≥60, panel ≥40 luma) | 3D tasarımcı #1 tek kısa render turu |
| 05 | Revize edildi (bakış 20°, maket ~%91, rezervler temiz) | Müdür tam seri incelemesi (inceleme-12) |
| 02 | Revize edildi; açık: f/1.4 (bokeh ~15 px), truss detayı seçilmiyor, salon camgöbeğine yakın | aynı |

Finaller: final/pixel-v5-0N.png (uret.py --arka-plan ile tipografi bindirilir), son/ plakalar, son/eski/ eski sürümler.

## Reels PX-06 (gorseller/v5/reels/)
- Plan: kurgu-v2.md (hibrit: CGI f1–270, HTML yazı katmanı, kart f282–345, döngü f360=f1), render-plani.md (~15,5 sa, sıra R4→R2→R1→R3→R5).
- Ses v2 hazır: ses/pixel-reels-ses-v2.wav (−14,2 LUFS). Yazı katmanı hazır: yazi/ (360 kare).
- Sahne betiği v2 bitti: sahne/sahne_reels_v2.py + notlar-v2.md (f270 logo 332 px; −1,5 EV post perdesinde). Yönetmen kararları kurgu-v2.md §8 'v2.1 kararları'nda (nefes 0,3; pus_alt; varis=kurgu; LOGO_BAS.cy 585 uygulandı — yazı katmanı kareleri yeniden üretilmeli). Sıradaki iş listesi §8'de. Animatik V2 alınmadı (CPU yükü).
- Kapılar: animatik V2 → yönetmen öz-denetimi → müdür V1 (2. tur) → look-dev + ölçülmüş plan (V2) → son render (02 onaylandıktan sonra, tek seferde bir render) → post → teslim_denetle.py + müdür V3.

## Metin ve finans
- metinler-v5.md: 6 açıklama + PX tablosu hazır. Müdür kararı: PX-06'da "yanar" yasak fiil → "Bir piksel ışır".
- finans-notu.md: fiyat listesine göre asgari karşılık 15.000 TL (KDV hariç); 3D/CGI kalemleri listeye eklenmeli — rakamları kullanıcı belirler. hareketler.csv'ye kayıt yok.

## Komutlar
- Blender: `/home/user/skills/.venv-blender/bin/python betik.py` (Cycles CPU; `addon_utils.enable("cycles")`). `.venv-blender` gitignore'da; yoksa `plugins/sanal-reklam-ajansi/skills/cgi-render/scripts/kurulum.sh`.
- Tipografi: `gorseller/v5/tipografi/uret.py --arka-plan <plaka>`.
- Parça render: `plugins/sanal-reklam-ajansi/skills/video-produksiyon/scripts/parca_render.py tahmin|calistir|durum`.
- Yazı bindirme: `gorseller/v5/reels/yazi/kaynak/bindir.py`. Teslim denetimi: `video-produksiyon/scripts/teslim_denetle.py`.
- Her adımdan sonra commit + push: dal `claude/virtual-ad-agency-system-kmn5f8`.

## Kullanıcıya rapor edilecekler
- polyhaven.com / ambientcg.com proxy 403 → doku için ortam ağ izni gerekir (şimdilik prosedürel malzeme).
- Türkçe TTS yok (Reels seslendirmesiz).
- Teslimde müşteri puanı istenecek; metrikler.csv'ye işlenecek.
- Fiyat listesine 3D/CGI kalemleri için rakam istenecek.

## Uyarı — Reels render bütçesi
3D #2 eski sahne_reels.py ile animatik aldı (reels/animatik/, reels/3d-notu.md): 1080×1920/128 örnek tek kare 1100 sn → tam render ~110 sa; 64 örnek+%75 çözünürlük ile ~24 sa. Yönetmenin hibrit plan tahmini (~15,5 sa) ölçülmemişti. Müdür V2'de bütçeyi bu ölçüme göre karara bağlamalı; geçerli betik sahne_reels_v2.py.
