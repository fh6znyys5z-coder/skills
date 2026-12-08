# Render planı — PiXeL Reels PX-06 · son render 1080×1920 · 2026-12-08 · Video Yönetmeni

> Durum: **ÖLÇÜLDÜ 2026-12-08 (§7) — toplam ≈ 29 sa > 20 sa tavan → son render BAŞLATILMADI.** Eski not: Bu dosyadaki sn/kare değerleri tek ölçümden (f150, 1100 sn,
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
