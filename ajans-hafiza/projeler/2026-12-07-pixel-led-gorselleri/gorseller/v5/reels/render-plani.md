# Render planı — PiXeL Reels PX-06 · son render 1080×1920 · 2026-12-08 · Video Yönetmeni

> Durum: **v2.3 (§8, 2026-12-08 22:20): tahmin ≈ 19,1 sa ≤ 20 sa → son render BAŞLATILDI (`render/zincir-v23.sh`).** §5 komutları ve §7 tarih kaydıdır; geçerli ayar §8. Önceki durum: ölçüldü (§7) ≈ 29 sa, başlatılmadı. Eski not: Bu dosyadaki sn/kare değerleri tek ölçümden (f150, 1100 sn,
> 128 örnek + pus + MB, CPU iki render'la paylaşımlı) ölçeklenmiş tahmindir. Ders 17 gereği ölçülmemiş süreyle
> son render başlamaz: §3'teki ölçüm, seri renderları (02/03/04/05) bitip CPU boşaldığında yapılır ve "Ölçülen"
> sütunu doldurulmadan V2'ye gidilmez. Yöntem: `video-produksiyon/references/render-planlama.md`.
> Yazım anında (08:35) yük 8,2 (4 çekirdek; `sahne_05_maket.py` + `sahne_03_isik_malzeme.py` çalışıyor) → ölçüm yasak.

## 1. Üretim yolu: hibrit (Y1 yalnız fikri taşıyan saniyelerde)
| Bölüm | Kareler | Yol | Neden |
|---|---|---|---|
| P1–P4 (makro → birleşme → salon → doruk) | f1–270 | **Y1 CGI**, kare kare | Üç fikir (fiziksel birleşme, ışık kurgusu, X) ışığın fiziğiyle anlatılıyor. Y2 bunu "gerçek LED makro" ve "salon" düzeyinde veremez (not 3–4) |
| P5 imza arka planı | f271–345 | **Y1 tek taşmalı kare** (%115) + post'ta 2.5D push-in ≤ %7 + pozlama −1,5 EV | Kamera f270–276 sabit, f276–345 push-in yalnız %7 ölçek: merdiven basamak 1. Kart arka planı −1,5 EV'de, paralaks kaybı görünmez. Kazanç ≈ 75 kare × 250 sn ≈ **5,2 sa** |
| P5 kart, eşleşen geçiş, P6 X döngüsü, T1/T2/beyan | f100–360 | **Y2** `html_kareler.py --seffaf` | Yazı görüntüye gömülmez (ders 4); logo SVG birebir; ≈ 1–1,5 sn/kare |
Ana görüntü %100 ajans (Y1 + Y2); müşteri medyası yok.

## 2. Bölge tablosu (ayarlar sabit: 1080×1920 %100, OIDN accurate, adaptif eşik 0,03, `clamp_indirect` 5, ışık yolları 6/3/3/4/0, Persistent Data, 16 bit PNG, sabit tohum 3)
| Bölge | Kareler | Ayar | Tahmini sn/kare* | Ölçülen sn/kare (kare no) | Kare | Tahmini süre |
|---|---|---|---|---|---|---|
| R1 makro | f1–60 | 64 örnek · pus yok · MB yok · `salon=0` (salon geometri + ışıkları gizli; makroda görünmez) | ~90 | **320 (f60)** | 60 | 1,50 sa |
| R2 birleşme | f61–155 | **48 örnek** (MB gürültüyü örter) · pus yok · MB 0,5 | ~165 | **311 (f121)** | 95 | 4,35 sa |
| R3 salon + kararma | f156–186 | 64 örnek · pus yok · MB yok | ~160 | **215 (f160)** | 31 | 1,38 sa |
| R4 nefes + doruk + varış | f187–270 | 64 örnek · **pus 0,0030 yalnız burada** (`hacim_adim=2`, hacim sekmesi 0) · MB yok · mum 64 örnek | ~260 | **420 (f205)** | 84 | 6,07 sa |
| R5 imza arka planı | tek kare | 1242×2208, lens 24,35 mm, `logo=0`, pus açık, 128 örnek (tek kare, ucuz) | ~450 | ___ | 1 | 0,13 sa |
| Y2 | f100–360 katmanları | `html_kareler.py`, 2 Chrome | ~1,2 | — | ~260 | 0,09 sa |
| **Toplam** | | | | | **271 Y1 + 1** | **13,5 sa × 1,15 = ≈ 15,5 sa** |

\* Ölçeklendirme (tahmin, ölçüm değil): 1100 sn × 0,55 (CPU paylaşımı yok) ≈ 600 sn @128 · ×0,5 (64 örnek) ≈ 300 sn · pus kapalı ×0,55 · MB kapalı ×0,85 · makro (kadrajda yalnız maske) ×0,5. R4'te pus açık ama hacim sekmesi 0 ve adım oranı 2 (×0,85).
Karşılaştırma: inceleme-10 planı ≈ 22 sa (±%30) → bu plan ≈ 15,5 sa. Farkın kaynağı: R4 iniş (5,2 sa) tek kareye indi, pus f151–186'da kapalı (~1 sa), R2'de 48 örnek (~1 sa).
Kırmızı çizgi: tek film ≤ 24 sa ✓ (hedef ≤ 16 sa); ortalama ~178 sn/kare ≤ 300 ✓; R4 260 sn/kare ≤ 300 ✓.
Disk: 16 bit PNG ~7–9 MB × 271 ≈ 2,4 GB; `df`: 56 GB boş ✓ (ilk parçadan sonra gerçek boyut ölçülür).

## 3. Ölçüm (look-dev ile aynı oturum; **yalnız CPU boşken**)
Ön koşul: 3D'nin seri renderları bitti; `cat /proc/loadavg` 1 dk değeri < 1; `pgrep -f venv-blender` boş; 3D iş paketi
(`3d-is-paketi-v2.md`) §G argümanları sahne betiğinde var; müdür V1 tur 2 ONAY verdi; 02 plakası ONAY (salon kaynağı).
```
PY=/home/user/skills/.venv-blender/bin/python
VP=/home/user/skills/plugins/sanal-reklam-ajansi/skills/video-produksiyon/scripts
R=/home/user/skills/ajans-hafiza/projeler/2026-12-07-pixel-led-gorselleri/gorseller/v5/reels
S=$R/sahne/sahne_reels_v2.py
O="--arg mod=son --arg esik=0.03 --arg tohum=3"
python3 $VP/parca_render.py tahmin --python $PY --sahne $S --kareler $R/lookdev/R1 --aralik 1-60    --ornekler 1,13,20,60 \
  $O --arg klasor=$R/lookdev/R1 --arg ornek=64 --arg sis=0 --arg bulanik=0 --arg salon=0
python3 $VP/parca_render.py tahmin --python $PY --sahne $S --kareler $R/lookdev/R2 --aralik 61-155  --ornekler 121 \
  $O --arg klasor=$R/lookdev/R2 --arg ornek=48 --arg sis=0 --arg bulanik=1
python3 $VP/parca_render.py tahmin --python $PY --sahne $S --kareler $R/lookdev/R3 --aralik 156-186 --ornekler 160 \
  $O --arg klasor=$R/lookdev/R3 --arg ornek=64 --arg sis=0 --arg bulanik=0
python3 $VP/parca_render.py tahmin --python $PY --sahne $S --kareler $R/lookdev/R4 --aralik 187-270 --ornekler 191,205,250 \
  $O --arg klasor=$R/lookdev/R4 --arg ornek=64 --arg sis=0.0030 --arg hacim_adim=2 --arg hacim_sekme=0 --arg bulanik=0
/usr/bin/time -f "R5 %e sn" $PY $S -- mod=son kare=270 tasma=1.15 logo=0 ornek=128 sis=0.0030 hacim_adim=2 \
  hacim_sekme=0 bulanik=0 esik=0.03 tohum=3 cikti=$R/lookdev/R5/tasma_f270.png
```
- Seçim gerekçesi (her bölgenin en pahalı karesi): f60 X'in 13 noktası + dalga, en geniş makro · f121 en çok hareketli kabin + MB + hız · f160 salon %40 tam, en çok ışık · f205 açılış patlaması + şaftlar + pus · f250 en geniş kadraj + tüm sıralar + mum. f1/f13/f20/f191 look-dev ve kabul kareleridir (not 3, not 2).
- Ek look-dev (zaman ölçümü değil, kalite): f186 ve f187 çifti (pus başlangıcı sıçraması), f60 ve f61 çifti (`salon=0` sınırı) — `compare -metric RMSE`; hareketsiz bölgede sıçrama varsa sınır kaydırılır (pus f180'e, `salon=0` f1–45'e).
- Süre: ~10 render × (60–450 sn) + sahne kurulumları ≈ 40 dk (look-dev bütçesi ≤ 45 dk ✓).
- Sonuç §2 "Ölçülen" sütununa ve bölge süresi = ölçülen × kare sayısı ile yeniden hesaplanır; `render-gunlugu.csv` her klasörde kalır.

## 4. Karar kuralları (ölçümden sonra, V2'ye gitmeden)
| Ölçülen toplam (×1,15) | Karar |
|---|---|
| ≤ 16 sa | Plan aynen; V2'ye `lookdev-karsilastirma.png` + bu tablo |
| 16–20 sa | Basamak 3: pus kutusu yalnız duvar–kamera arası ilk 14 m'ye (Y −14…0) küçülür, `hacim_adim=4` · basamak 4: R3 48 örnek |
| 20–24 sa | + R4 48 örnek; ardışık çift (f204/f205, f249/f250) RMSE ile flicker kontrolü, 2× kırpım |
| > 24 sa | V2'ye gitmez. Basamak 6: R2'de Cycles MB kapanır, yalnız f61–105'te kompozitör vektör bulanıklığı (Vector pass); 2× kırpımda kabin kenarlarında hale yoksa kabul. Hâlâ > 24: yönetmen R4'ü yeniden yazar (pus yerine Mist pası + yalnız 3 şaft ışığına bağlı yerel hacim) |
| Yasak | %75 çözünürlük + büyütme (müdür kararı: 3,9 mm ızgara ve ekran içeriği yumuşar / moiré). Örnek < 48. Ölçmeden başlatma |

## 5. Çalıştırma (V2 ONAY'dan sonra; tek render, sırayla, arka planda)
Sıra **R4 → R2 → R1 → R3 → R5** (en riskli bölge — pus, açılış, mum — önce görülür). Tek klasör, bölge bölge:
```
K=$R/render/ana
python3 $VP/parca_render.py calistir --python $PY --sahne $S --kareler $K --aralik 187-270 --parca 10 --nice 10 \
  $O --arg klasor=$K --arg ornek=64 --arg sis=0.0030 --arg hacim_adim=2 --arg hacim_sekme=0 --arg bulanik=0 && \
python3 $VP/parca_render.py calistir --python $PY --sahne $S --kareler $K --aralik 61-155  --parca 10 --nice 10 \
  $O --arg klasor=$K --arg ornek=48 --arg sis=0 --arg bulanik=1 && \
python3 $VP/parca_render.py calistir --python $PY --sahne $S --kareler $K --aralik 1-60    --parca 10 --nice 10 \
  $O --arg klasor=$K --arg ornek=64 --arg sis=0 --arg bulanik=0 --arg salon=0 && \
python3 $VP/parca_render.py calistir --python $PY --sahne $S --kareler $K --aralik 156-186 --parca 10 --nice 10 \
  $O --arg klasor=$K --arg ornek=64 --arg sis=0 --arg bulanik=0 && \
$PY $S -- mod=son kare=270 tasma=1.15 logo=0 ornek=128 sis=0.0030 hacim_adim=2 hacim_sekme=0 bulanik=0 esik=0.03 \
  tohum=3 cikti=$K/tasma_f270.png
```
- Claude Code'da `run_in_background: true`. Yarıda kalırsa aynı zincir (var olan kare atlanır, yarım PNG silinir).
- Takip: `python3 $VP/parca_render.py durum --kareler $K --aralik 1-270` iş aralarında; yoklama/uyku yok.
- Ara KK (yönetmen): R4'ün f187–216 / f217–246 / f247–270, R2'nin f61–120 / f121–155, R1, R3 bittikçe `montage` temas baskısı + f196, f205, f250 / f106, f121, f136 / f13, f20 2× kırpım → Read. Bozuk kare: durdur, düzelt, yalnız o kareleri sil, aynı komut.
- Sapma > %25 (bölge ölçülenin 1,25 katını aşarsa) → koordinatöre yeni bitiş saatiyle bildirim.

## 6. Takvim (T0 = seri renderlarının bitişi, CPU boş)
| Adım | Süre | Kümülatif |
|---|---|---|
| 3D sahne değişiklikleri (iş paketi A–G; CPU gerektirmez, seri render sürerken yapılabilir) | ~2–3 sa iş | T0'dan önce |
| Animatik V2 (270×480, 270 kare + taşmalı kare 540×960) + ölçüm kareleri 540×960 | ~25 dk | T0 + 0,4 sa |
| Yönetmen ön kontrolü → müdür V1 tur 2 | ~1 sa | T0 + 1,4 sa |
| Look-dev + ölçüm (§3) → plan güncellemesi → müdür V2 | ~1,5 sa | T0 + 2,9 sa |
| Son render R4→R5 | **≈ 15,5 sa (ölçümle kesinleşir)** | T0 + 18,4 sa |
| Post (yazı, ses, ana kopya, 1:1) + `teslim_denetle.py` → V3 | ~1,5 sa | **T0 + ≈ 20 sa** |
Bağımlılık: 02 ONAY'ı (salon tek kaynak) look-dev'den önce gelmezse R4 ölçümü 02'nin o anki revize modülüyle yapılır, son render 02 ONAY'ını bekler.

## 7. Ölçüm sonucu (2026-12-08 · 3D/Hareket · CPU boş, tek Blender, `nice 10`, 02-K konser salonu, `sahne_reels_v2.py`)
Komut: §3 zinciri (`S=sahne_reels_v2.py`, ek `--arg kontrol=0`), her bölgenin en pahalı tek karesi (`parca_render.py tahmin`). Sahne kurulumu ölçüme dahil (~5–10 sn, ihmal edilebilir). Kareler `lookdev/R1–R5/`.
| Bölge | Kare | Ayar | Ölçülen sn/kare | Kare sayısı | Süre (üst sınır: bölgeye en pahalı kare yayıldı) |
|---|---|---|---|---|---|
| R1 makro | f60 | 64 örnek, salon=0 | 320,0 | 60 | 5,33 sa |
| R2 birleşme | f121 | 48 örnek, MB | 310,6 | 95 | 8,18 sa |
| R3 salon | f160 | 64 örnek | 215,1 | 31 | 1,85 sa |
| R4 doruk+varış | f205 | 64 örnek, pus 0,003, hacim_adim 2, pus_alt 1,2 | 419,8 | 84 | 9,80 sa |
| R5 taşmalı | f270 | 1242×2208, 128 örnek, pus | 596,8 (603 toplam) | 1 | 0,17 sa |
| **Toplam** | | | ort. ≈ 336 | 271 | **25,3 sa × 1,15 ≈ 29,1 sa** |
Sonuç: §4 kuralına göre **> 24 sa → V2'ye gitmez, son render başlatılmadı.** Tahmin ≈ 15,5 sa'nin ~1,9 katı; R1 makro tahminin 3,5 katı (90 → 320; pus yok, maliyet yüzeyde: epoksi kubbe kaplaması, bump, die/tel geometrisi — varsayım, profillenmedi). Bölge başına tek (en pahalı) kare ölçüldüğü için gerçek süre büyük olasılıkla daha düşük (R1'de f1–30 daha ucuz olabilir), ama alt sınır ölçülmedi. Seçenekler `durum.md` "Reels render bütçesi — ölçüm sonrası".

## 8. v2.3 bütçe ayarı (2026-12-08 · 3D/Hareket · müdür talimatı: 20 sa altına in) — GEÇERLİ
Ölçüm: CPU boş, tek Blender, `nice 10`, 1080×1920 %100 (R5 1242×2208), her bölgede en pahalı 2 kare tam çözünürlükte + tüm bölgelerde 270×480 tarama (aynı ayar; tarama süreleri tam çözünürlük çapalarıyla ölçeklendi). Kareler `lookdev/b1–b4/`, profil notları aşağıda. **Makine hızı oturum içinde ±%10 oynadı** (aynı kare f160: 128,7 → 140,9 sn); tahmin yavaş döneme göredir.

| Adım | Değişiklik | Sonuç (en pahalı kareler, sn/kare) |
|---|---|---|
| 1 | Örnek R2/R3 32, R4/R5 48; adaptif eşik 0,02; OIDN accurate (zaten açık) | R2 311→211/204 · R3 215→129/126 · R4 420→335/335 · R5 597→465 · tahmin ≈ 22,9 sa |
| 2 | Işık yolu 4/2/2/2/1 (`sekme=`), kostik kapalı, light tree açık (ikisi zaten öyleydi) | **Kazanç yok** (A/B f160: 140,9 ↔ 141,2 sn; RMSE %0,02). Sahne ışığı doğrudan; yine de uygulandı. Hacim sekmesi R4/R5'te 0 kaldı (≤ 1) |
| 3 | R5/R4 sorunu = **pus** (270×480 profil: pussuz −%41 R5, −%38 f205; kalabalık gizle %0–5 → instance sadeleştirme gereksiz; moving-head −%10–15). `hacim_adim` 2→4 etkisiz (Blender 5.3). Pus kutusu Y ≥ −11 m (`pus_y0=-11`: huzmeler −10,5'te biter, kamera f187'den sonra kutunun dışında) ve f187–195 pus yok (`pus_bas=196`: karanlık nefeste katkısı RMSE %0,26, maliyeti ~%45; ışıklar f196'da 0'dan açıldığı için sıçrama yok). En pahalı R4 kareleri f195/f187 idi (karanlık + pus), artık f196–205 | R4 f205 338 · f198 338 · f250 257 · f195 220 · R5 319 |
| 4 | R1: **odak dışı maliyeti yok** (DOF kapalı −%0, kaplama −%0, bump %19; f/8'de kare neredeyse tümüyle odakta). Ucuzlatma örnek/eşikle: 48 örnek, eşik 0,03 (R1'in eski değeri) | R1 382→255/262 |
| + | R2a f61–120 `salon=0`: salon kadraja ~f130'da giriyor; f75/f121 salonlu-salonsuz RMSE %0,7/%0,6 (yalnız kaplamadaki yansıma). Sınır f120/121 hızlı hareket + MB içinde | f61 188 · f75 152 (−%16…−%31) |
| — | Denendi, alınmadı: eşik 0,03 R2/R3/R4'te kazanç yok; MB kapatma (basamak 6) kazanç yok; OIDN hızlı ön filtre ~1 sn | — |

| Bölge | Kareler | Ayar | Ölçülen sn/kare (kare) | Tarama ort. | Süre |
|---|---|---|---|---|---|
| R1 | f1–60 | 48 örnek, eşik 0,03, `salon=0` | 262 (f35) · 255 (f60) | 248 | 4,13 sa |
| R2a | f61–120 | 32, 0,02, MB, `salon=0` | 188 (f61) · 152 (f75) | 156 | 2,59 sa |
| R2b | f121–155 | 32, 0,02, MB | 237 (f121) · 186 (f128) | 175 | 1,70 sa |
| R3 | f156–186 | 32, 0,02 | 145 (f160) · 138 (f186) | 136 | 1,17 sa |
| R4 | f187–270 | 48, 0,02, pus 0,003 `pus_y0=-11 pus_bas=196` | 339 (f205) · 338 (f198) · 257 (f250) · 220 (f195) | 294 | 6,86 sa |
| R5 | taşmalı tek kare | 48, 0,02, pus, `pus_y0=-11` | 319 | — | 0,09 sa |
| **Toplam** | 271 + 1 | + 29 parça kurulumu × ~8 sn | | | **16,6 sa × 1,15 ≈ 19,1 sa ✓** |
Üst sınır (her bölgeye en pahalı 2 karenin ortalaması yayılırsa): 18,45 × 1,15 ≈ 21,2 sa. Pay dar (~0,9 sa) → kural: R4 bitince `durum` ortalaması 294 sn/kare'yi %10'dan fazla aşarsa koordinatöre yeni bitiş saatiyle bildirim.
Kalite: `animatik-v2/kalite-kiyas-f60.png` (R1 64→48), `-f121.png` (R2 48→32), `-f205.png` (R4 64→48 + pus kutusu); RMSE %0,77 / %0,61 / %0,85. 2× kırpımda gürültü, ateş böceği ve denoise lekesi yok; huzme kenarı ve kalabalık konturu aynı. Not: müdürün inceleme-12 "örnek < 48 yok" kuralı R2/R3'te bu talimatla 32'ye indi.
Yeni betik argümanları (`sahne_reels_v2.py`, varsayılanlar eski davranış): `sekme`, `pus_y0`, `pus_z1` (denendi, kazanç yok, kullanılmıyor), `pus_bas`.

### Çalıştırma (başladı 2026-12-08 22:20, tahmini bitiş ≈ 2026-12-09 17:30)
`render/zincir-v23.sh` (sıra R4 → R2a → R2b → R1 → R3 → R5; `parca_render.py calistir --parca 10 --nice 10`, klasör `render/ana`, günlük `render/zincir.log` + `render/ana/render-gunlugu.csv`). Yarıda kalırsa aynı betik: `nohup setsid render/zincir-v23.sh >> render/zincir.log 2>&1 &` (var olan kare atlanır).
İzleme: `python3 /home/user/skills/plugins/sanal-reklam-ajansi/skills/video-produksiyon/scripts/parca_render.py durum --kareler <R>/render/ana --aralik 1-270` · `tail -3 <R>/render/zincir.log`.

## 9. v2.4 yakın telefon düzeltmesi (2026-12-11 · 3D/Hareket · inceleme-14 madde 1)
- Sorun: f184–203'te kameraya yakın iki telefon ekranı (`kisi_456` ~52×112 px, `kisi_325` ~32×70 px, f190 geometrik ölçü) T2/beyan bandında (x 96–760, y 960–1240) en büyük 113 px beyaz leke yapıyordu. Bu telefonlar f169/f175'ten f270'e kadar kadrajda kalıyor; kollar-aşağı şablona çevirmek (geometri değişimi) sınırlarda kesik yapardı ya da f175–270 tümüyle yeniden render isterdi.
- Çözüm: yeni argüman `yakin_telefon` (vars. 0 = eski davranış). `=2`: `yt_aralik` (178,203) içinde ekranı bantta geometrik olarak `yt_px` (55 px) üstünde görünen telefonlar seçilir (yalnız `kisi_325`, `kisi_456`); kol, telefon ve kalabalık yerinde kalır, yalnız ekran emisyonu söner: `yt_sondur=178,185,196,204` → f178→185 üstel söner, f196→204 açılışla üstel yanar (kare kare anahtar, LINEAR). f178 ve f204'te ekran gücü 3,0 = eski kare. `=1`: seçilenler kollar-aşağı (tüm film; yalnız tam render için). `tel_tablo=1`: telefon başına izdüşüm tablosu.
- Uzaktaki/küçük telefonlar kalır (`kisi_108/150/151`, f190'da ~17×39 px geometrik, bulanıklıkla ≤ 42 px leke): nefes fikri.
- Yeniden render: **f179–203 (25 kare)**, istenen f184–196'dan geniş, çünkü sönme ve yanma eski karelere birebir bağlanmalı. Komut `render/zincir-v24-telefon.sh` (R3 f179–186 ve R4 f187–203, zincir-v23 ayarları + `yakin_telefon=2`), günlük `render/zincir-v24.log`. Eski kareler `render/ana/eski-telefon/`.
- Tek kare testi f193 (R4 son ayarları, 205 sn): bantta en büyük leke 104 → 41 px, bant ortalaması 8,4 → 0,8, p99,5 233,5 → 7,7. Telefon bölgesi dışında RMSE %0,06 (gürültü düzeyi): salon ve kalabalık değişmedi.
- Sonuç (render 11:27–13:01, 1 sa 34 dk; tek Blender süreci, sırayla): R3 f179–186 128,6 sn/kare · R4 f187–196 221 sn/kare · f197–203 341 sn/kare. 25 kare yenilendi, eksik/bozuk kare yok (271 PNG).
- Bant (x 96–760, y 960–1240, L ≥ 128 en büyük leke): f190 113 → 42 px, f193 104 → 41, f195 100 → 40, f196 98 → 34, f197–200 89–95 → 15–16 px. Kalan ≤ 42 px lekeler uzaktaki `kisi_108/150/151` (nefes).
- Sınır: f179 yeni↔eski RMSE %0,66, f203 yeni↔eski %0,45 (ekran gücü 3,0'a yakın) → f178→179 ve f203→204 sıçramasız; telefon bölgesi dışı fark %0,03–0,22 (gürültü, f196+ pus). Ardışık kare farkı yeni dizide eskiden düşük ya da eşit.
- Yan etki: nefes ortalama lumu düştü (f187 6,6 → 5,8 · f190 6,4 → 5,6 · f195 6,0 → 5,3; PIL L). inceleme-14 #6 post düzeltmesi +0,2 EV yetmez, ~+0,5 EV gerekir (siyah noktası korunarak).
- Kalan risk: f201–205'te `kisi_456` yeniden yanmış hâlde bandın üst kenarına ~25 px giriyor (eski karelerde de vardı; T2 satır 2 girişiyle aynı an). f219–226'da `kisi_587` bantta 65–74 px leke (bu düzeltmenin kapsamı dışında, eski hâli).
