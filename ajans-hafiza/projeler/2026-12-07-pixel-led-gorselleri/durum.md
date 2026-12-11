# Devir / durum dosyası — PiXeL LED v5 serisi + Reels PX-06

Son güncelleme: 2026-12-08 (Reels animatik V2 + ölçüm). Oturum kesilirse yeni oturum buradan devam eder.

## Kilitli kararlar
- Başlıklar: karar.md (01–05). Beyan: "Temsilî 3D görselleştirmedir." PX-01 (01), PX-02 (02), PX-03 (04), PX-04 (05), PX-05 Reels — inceleme-12 ile yeniden numaralandı; 03 çıktı.
- İletişim: WhatsApp 0532 696 72 99 (ikonlu) · info@pixelxnetwork.com. 38 kodu, LED kalp, 7/24 yasak.
- Fark testi (kalite-standartlari §0): fotoğraf+yazı = otomatik ret, ≤70. Kullanıcıya yalnız ≥85 kareler gider.

## Fotoğraf serisi (gorseller/v5/)
| Kare | Durum | Sonraki adım |
|---|---|---|
| 01 | ONAY 86 → PX-01 | TESLİM (inceleme-13) |
| 04 | ONAY 86 → PX-03 | TESLİM (inceleme-13) |
| 05 | inceleme-13: ONAY 86 → PX-04 | TESLİM |
| 02 | inceleme-13: ONAY 85 → PX-02 | TESLİM (Reels son render şartı açıldı) |
| 03 | 70 — SERİDEN ÇIKARILDI | — |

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
- 2026-12-08: "skills" ortamı açıldı; polyhaven.com, api.polyhaven.com, dl.polyhaven.org, ambientcg.com erişilebilir (CC0 doku kullanılabilir). Yapay zekâ servisi (öneri fal.ai) için kullanıcı anahtar ekleyecek.
- Türkçe TTS yok (Reels seslendirmesiz).
- Teslimde müşteri puanı istenecek; metrikler.csv'ye işlenecek.
- Fiyat listesine 3D/CGI kalemleri için rakam istenecek.

## Uyarı — Reels render bütçesi
3D #2 eski sahne_reels.py ile animatik aldı (reels/animatik/, reels/3d-notu.md): 1080×1920/128 örnek tek kare 1100 sn → tam render ~110 sa; 64 örnek+%75 çözünürlük ile ~24 sa. Yönetmenin hibrit plan tahmini (~15,5 sa) ölçülmemişti. Müdür V2'de bütçeyi bu ölçüme göre karara bağlamalı; geçerli betik sahne_reels_v2.py.

## Reels bütçe kararı (inceleme-12)
Hibrit onaylı: CGI yalnız f1–270 + taşmalı kare; 1080×1920 %100, 64 örnek (R2 48), pus yalnız R4; tavan 20 sa. Sıra: render-plani S= sahne_reels_v2.py → animatik V2 → V1 tur 2 → ölçüm → son render (02 ONAY sonrası). CPU sırası: 05 → 02 → animatik → ölçüm.

## inceleme-13 (2026-12-08)
Seri ONAY 86 (01 86, 02 85, 04 86, 05 86). Kullanıcı raporu: teslim-raporu.md. metrikler.csv'ye 86 işlendi, müşteri puanı bekleniyor. Sıradaki: Reels animatik V2 → V1 tur 2 → ölçüm → V2 → son render.

## Müşteri geri bildirimi (2026-12-08)
01 "çok güzel", 04 (PX-03) ve 05 (PX-04) iyi. 02 (PX-02) kötü: "konser alanı vs belli değil". → 02 konser/etkinlik alanı ilk bakışta okunacak şekilde yeniden kurulacak (revizyon 02-K). Reels salonu 02'den aldığı için Reels de bundan etkilenir.
- 02-K yapıldı (3D, 2026-12-08): konser sahnesi, kalabalık, moving-head; plaka/final/telefon-390/karşılaştırma güncel, qa TEMİZ; eskiler son/eski/*-musteri1. Müdür incelemesi bekleniyor. Reels P3–P4 salonu notlar.md "02-K" tablosuna göre güncellenmeli.
- 02-K (müşteri revizyonu): konser sahnesi kuruldu. Müdür kontrolü: 390 px'te konser ilk bakışta okunuyor → ONAY, müşteriye gönderildi. Bilinen zayıflıklar: kalabalık silüetleri stilize, telefon ışıkları düz beyaz dikdörtgen, sahne kenar ışığı kesik. Reels P3–P4 salonu look-dev/notlar.md "02-K" tablosuna göre güncellenecek.

## Reels animatik V2 + ölçüm (2026-12-08 · 3D/Hareket)
- Betik `reels/sahne/sahne_reels_v2.py` 02-K konser salonuna göre güncellendi (notlar-v2.md "v2.2"); render-plani S= v2. nefes 0,3 · pus_alt 1,2 · varis=kurgu.
- **LOGO_BAS 585 değil 508:** 02-K ekranı 10,8×6 m olduğu için f270 logo ölçüsü değişti ([F]: w 398, merkez 540/507,6). İki HTML `{cx:540, cy:508, w:398}`; yazı katmanları (katman, katman-yazisiz) yeniden üretildi.
- Animatik V2: `reels/animatik/pixel-reels-animatik-v2.mp4` (kılavuzlu), `-temiz.mp4`, `-yazisiz.mp4` (540×960, 12 sn, ses v2). Temas: `reels/animatik-v2/temas-v2.png`, `temas-v2-bindirme.png`. Sıradaki: yönetmen öz-denetimi → müdür V1 tur 2.
- Dikkat (metin, 3D'nin işi değil): son kart CTA'sı hâlâ "WhatsApp'tan PX-06 yazın" — inceleme-12 ile Reels PX-05 oldu; metin yazarı/editör kontrol etmeli.

## Reels render bütçesi — ölçüm sonrası (2026-12-08)
Ölçüm (render-plani.md §7, 1080×1920, CPU boş, en pahalı kare/bölge): R1 320 · R2 311 · R3 215 · R4 420 sn/kare · R5 597 sn → **≈ 25,3 sa × 1,15 ≈ 29 sa > 20 sa tavan. Son render BAŞLATILMADI.**
Seçenekler (müdür karar verir; her biri yeniden tek kare ölçümüyle doğrulanır):
1. **Ölçümü inceltmek (ucuz, önce bu):** bölge başına 2–3 kare (R1 f13/f30, R2 f90, R4 f250) — tek en pahalı kare üst sınır; gerçek toplam düşük çıkabilir (tahmin ±%20, ~30 dk CPU).
2. **render-plani §4 basamakları:** pus kutusu yalnız ilk 14 m + `hacim_adim=4` (R4), R3 48 örnek, R4 48 örnek (flicker çifti kontrolüyle), R2'de Cycles MB kapalı + vektör bulanıklığı. Kaba beklenti −5…−7 sa → ~22–24 sa; tek başına tavanın altına inmesi belirsiz.
3. **R1 makroyu ucuzlatmak:** 320 sn/kare tahminin 3,5 katı; adaptif eşik 0,05, 48 örnek ya da makro yüzey (kubbe kaplaması/bump) sadeleştirmesi. 60 kare × ~150 sn olursa −2,8 sa.
4. **Tavanı yükseltmek** (müdür kararı, ~29 sa ≈ 1,2 gün CPU) ya da **%75 çözünürlük** — §4'te yasak; yalnız müdür açabilir.
5. Önerim: 1 + 3 + 2'nin R4/R3 basamakları birlikte → yeniden ölçüm; ≤ 20 sa çıkarsa `parca_render.py calistir` zinciri (render-plani §5, `S=sahne_reels_v2.py`, `--arg kontrol=0` ekli) `run_in_background` ile başlar.
- İzleme (başlatılınca): `python3 /home/user/skills/plugins/sanal-reklam-ajansi/skills/video-produksiyon/scripts/parca_render.py durum --kareler <R>/render/ana --aralik 1-270`; kilit dosyası varsa render sürüyor; yarıda kalırsa aynı zincir kaldığı yerden devam eder.

## Reels son render — v2.3 bütçe (2026-12-08 22:20 · 3D/Hareket)
Müdür talimatıyla tahmin 29 → **≈ 19,1 sa** (üst sınır 21,2 sa); ayrıntı `gorseller/v5/reels/render-plani.md` §8. **Son render BAŞLADI** (`reels/render/zincir-v23.sh`, sıra R4→R2a→R2b→R1→R3→R5, tahmini bitiş ≈ 09.12 17:30). Kalite kıyası: `reels/animatik-v2/kalite-kiyas-f60/f121/f205.png`.
- İzleme: `python3 /home/user/skills/plugins/sanal-reklam-ajansi/skills/video-produksiyon/scripts/parca_render.py durum --kareler /home/user/skills/ajans-hafiza/projeler/2026-12-07-pixel-led-gorselleri/gorseller/v5/reels/render/ana --aralik 1-270` · günlük: `tail -3 .../reels/render/zincir.log`
- Yarıda kalırsa: `cd .../reels && nohup setsid render/zincir-v23.sh >> render/zincir.log 2>&1 &` (kaldığı yerden devam). Render sürerken başka Blender çalıştırılmaz.

## 2026-12-08 22:30 — Müdür kararı: render bütçesi v2.3
- 3D ekibi tahmini 29 sa → ~19,1 sa'e indirdi (üst sınır 21,2 sa). Son render 22:20'de başladı (`reels/render/zincir-v23.sh`, sıra R4→R2a→R2b→R1→R3→R5, kaldığı yerden devam). Tahmini bitiş 09.12 ≈ 17:30.
- **ONAY:** R2 f61–120 aralığında `salon=0` (salon kadraja ~f130'da giriyor; fark RMSE %0,6–0,7). Kalite kıyası `animatik-v2/kalite-kiyas-f60/-f121/-f205.png`: eski ve yeni gözle ayırt edilmiyor.
- **ONAY:** R2/R3'te 32 örnek (eski "örnek < 48 yok" kuralı bu proje için kalktı; OIDN ile gürültü yok).
- Sonraki adım: render bitince editör → bindir 1080×1920 + perde → teslim_denetle.py → müdür V3.

## 2026-12-09 15:55 — Render yeniden başlatıldı
- Konteyner 08.12 ~22:21'de geri alındı; render yalnız f187'yi bitirdi (nohup ile başlatılan süreç oturum boşta kalınca öldü).
- Ders: uzun render harness'e bağlı arka plan görevi (Bash run_in_background, 2 sa sınır) olarak koşmalı; her 2 sa'te sonlanınca zincir aynı komutla yeniden başlatılır (kaldığı yerden devam).
- Yeni tahmini bitiş: 10.12 ≈ 11:00 UTC (oturum aktif kaldığı sürece).

## 2026-12-09 17:55 — Render durdu (2 sa arka plan sınırı)
- 2 saatlik arka plan görevi sınırında durduruldu; harness en uzun süreyle başlatılan görevi kendiliğinden yeniden başlatmamayı söylüyor.
- Biten: f187–207 (21 kare). R4 gerçek hızı 273–386 sn/kare (yük 4.0) → 2 sa'te ~20 kare. Kalan ~339 kare.
- Kullanıcıya rapor edildi; devam için açık onay bekleniyor (aynı komut kaldığı yerden sürer: `render/zincir-v23.sh`).
- 2026-12-10 01:50 — 2. tur 2 sa sınırında durdu. Biten kare: 48/360 (f187–234). Devam için kullanıcı onayı bekleniyor.
- 2026-12-10 — 3. tur 2 sa sınırında durdu. Biten kare: 66/360. Devam için kullanıcı onayı bekleniyor.
- 2026-12-10 — 4. tur 2 sa sınırında durdu. Biten kare: 88/360. Devam için kullanıcı onayı bekleniyor.
- 2026-12-10 — 5. tur 2 sa sınırında durdu. Biten kare: 122/271. Devam için kullanıcı onayı bekleniyor.
- 2026-12-11 00:05 — 6. tur ~2 sa sonra konteyner yeniden başlatmasıyla kesildi (kare kaybı yok). Biten: 149/271 (R2a tamam). Zincir yeniden başlatıldı (R2b f121–155).
- 2026-12-11 — 7. tur 2 sa sınırında durdu. Biten kare: 181/271. Devam için kullanıcı onayı bekleniyor.
- 2026-12-11 — 8. tur 2 sa sınırında durdu. Biten kare: 214/271. Devam için kullanıcı onayı bekleniyor.
- 2026-12-11 — 9. tur 2 sa sınırında durdu. Biten kare: 250/270 (+ taşmalı kare). Devam için kullanıcı onayı bekleniyor.
- 2026-12-11 10:59 — **Son render TAMAM**: 270/270 kare + tasma_f270.png. Post-prodüksiyon video editörüne verildi (teslim/ klasörü).
- 2026-12-11 11:20 — Editör: son post + teslim hazır (`reels/teslim/`: 9x16 temiz + yazısız mp4, 12 sn, −13,6 LUFS; kapak 9:16 ve 3:4; temas-son.png). `teslim_denetle.py` GEÇTİ. Görsel kusurlar video-editoru-notu §6'da (f271 logo zemini, nefes ve doruk luma ölçütleri, T2'de telefon çakışması, CTA metni). bindir.py'de renk matrisi ve döngü dikişi hataları düzeltildi.
- 2026-12-11 — **Reels PX-05 V3 ONAY 85** (inceleme-14). Teslim: gorseller/v5/reels/teslim/pixel-px05-reels-9x16.mp4 (+yazısız, kapaklar). Kullanıcıya gönderildi.
- 2026-12-11 — Müşteri geri bildirimi (Reels PX-05): "Gayet güzel buldum, kurgusal ekibe teşekkür ediyorum, beklediğimize değmiş belli." Proje tamam.
