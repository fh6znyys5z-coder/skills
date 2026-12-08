# Render planlama — süre tahmini, parça render, kaldığı yerden devam

Bu makinede (4 çekirdek CPU, GPU yok) video maliyetinin neredeyse tamamı render süresidir. Plan **tahminle değil
ölçümle** yapılır ve V2'de görüntüyle birlikte onaylanır. Kural: ölçülmemiş bir süreyle son render başlamaz.

## 1. Ölçülmüş referans değerler (güncelle: her projede `render-gunlugu.csv`'den)
| Yol / ayar | Çözünürlük | Süre | Kaynak |
|---|---|---|---|
| Y1 animatik: 8 örnek, ışık yolu 2, hacim/MB kapalı | 270×480 | **2,6 sn/kare** (360 kare 921 sn) | PiXeL v5 Reels `3d-notu.md` |
| Y1 son: 128 örnek, hacim (pus) + motion blur açık | 1080×1920 | **≈ 1100 sn/kare** (CPU paylaşımlı ölçüm) | aynı |
| Y1 durağan gönderi karesi, 64 örnek | 1080×1350 | ≈ 30 sn + denoise | 3d talimatı |
| Y1 look-dev, 64 örnek | 540×675 | ≈ 7,5 sn | kurulum ölçümü |
| Y2 `html_kareler.py` (CSS + canvas, 2 paralel Chrome) | 1080×1920 | ≈ 1–1,5 sn/kare | 2026-12-08 test |
| Y2 WebGL (SwiftShader) | 1080×1920 | sahneye bağlı — ölç | — |
Ders: PiXeL v5'te son kare ölçümü animatikten sonra yapıldı ve 360 kare ≈ **110 saat** çıktı; plan bütçeyi
~5 kat aşıyordu ve CPU başka bir render'la paylaşıldığı için ölçüm de kirliydi (ders 17). Müdürün
düzelttiği plan (`inceleme-10-reels-animatik.md`): 64 örnek, makroda pus kapalı, bölge tablosu → ≈ 22 saat (±%30);
kesinleşmesi için makine boşken 5 test karesi (f20, f90, f200, f230, f300) — bu belgedeki yöntemin ta kendisi.

## 2. Tahmin yöntemi (A5, look-dev ile aynı oturumda)
1. CPU boşken (`cat /proc/loadavg` < 1) ve başka render yokken ölç; `parca_render.py` yük > 2'de uyarır.
2. Her **maliyet bölgesinden** en pahalı kareyi seç (hacim, en çok ışık, motion blur'un en hızlı anı, en yakın makro).
3. Son ayarlarla ölç:
   ```
   PY=/home/user/skills/.venv-blender/bin/python
   python3 <video-produksiyon>/scripts/parca_render.py tahmin --python $PY --sahne video/sahne/sahne.py \
     --kareler video/lookdev --aralik 1-450 --ornekler 1,80,196,300,420 --arg mod=son
   ```
   Her kare, en yakın ölçülmüş örneğin süresini alır (bölgesel yayma). Sahne kurulum süresi de ölçüme dahildir.
4. `render-plani.md`'ye yaz:
   ```
   | Bölge | Kareler | Ölçülen sn/kare (kare no) | Kare | Süre |
   Toplam (×1,15 pay) = ... sa · Başlangıç ... · Tahmini bitiş ... · Disk: kare başı ... MB × N = ... GB (df: ... GB boş)
   Seçilen maliyet düşürme basamakları ve görüntü etkisi (2× kırpım yolu): ...
   ```

## 3. Bütçe kırmızı çizgileri (bu makine için; müdür V2'de uygular)
| Ölçü | Sınır | Aşılırsa |
|---|---|---|
| Animatik (Y1) | ≤ 30 dk | `frame_step=2` + `kare_birlestir.py --kaynak-fps 15` |
| Look-dev turu | ≤ 45 dk | daha az kare, bölge (`bolge=`) kırpımı |
| Son render, tek film (tüm oranlar dahil) | **≤ 24 saat** duvar saati; standart iş ≤ 12 saat | §4 merdiveni; hâlâ aşıyorsa yol değişir (hibrit) |
| Tek kare | ≤ 300 sn ortalama; > 300 sn yalnız ≤ 2 sn'lik kahraman anında | aynı |
Ücretli işte render saati maliyettir: `finans-muduru` teklifte bu satırı görür.

## 4. Maliyet düşürme merdiveni (görüntüye en az zarar verenden başla; her basamağı 2× kırpımla doğrula)
1. **Tekrar eden kareyi render etme:** bekleme (hold) ve sabit son kart tek kare render + post'ta tekrar;
   sabit kameralı bölümde tek büyük kare (%110–115 taşmalı) + post'ta ≤ %8 push-in (2.5D).
2. **Katmanlara ayır:** hareketsiz arka plan tek kare; hareketli nesne `film_transparent` + gölge yakalayıcı
   (shadow catcher) ile kare kare. Yansıma/ışık etkileşimi kayboluyorsa yapma.
3. **Hacmi (pus/sis) yalnız gereken bölgede aç;** en pahalı tek ayar budur. Mümkünse kompozitte derinlik pası
   ile sahte sis.
4. **Örnek + gürültü giderici:** adaptif örnekleme (eşik 0,02–0,05), OIDN (accurate), `clamp_indirect` 10;
   örneği yarıla, ardışık iki karede flicker kontrolü yap. Denoise'lu animasyonda tohum sabit (`seed` animasyonsuz).
5. **Işık yolları:** toplam 6–8, kostik kapalı, şeffaflık sınırı gerekene kadar.
6. **Motion blur:** yalnız hızlı bölümde; diğerlerinde kapalı. Alt-kare harmanlama daha pahalıdır, önerilmez.
7. **Persistent Data** açık; doku boyutu sınırı (Simplify) yalnız uzak planlarda.
8. **Son çare:** %75 çözünürlük (810×1440) + Lanczos büyütme + hafif keskinleştirme. Yazı bu katmana girmez
   (yazı post'ta tam çözünürlükte). Müdür onayı ve teslim notunda beyan gerekir.
9. Hâlâ sığmıyorsa **yol değişir**: Y1 yalnız kahraman saniyelerine, gerisi Y2.

## 5. Parça render ve devam
```
python3 <video-produksiyon>/scripts/parca_render.py calistir --python $PY --sahne video/sahne/sahne.py \
  --kareler video/render/ana --aralik 1-450 --parca 10 --arg mod=son --nice 10
```
- Claude Code'da `run_in_background: true` ile başlat; uzun süreli beklemeler için uyku/yoklama yerine
  `durum` komutunu iş aralarında çalıştır:
  `python3 <video-produksiyon>/scripts/parca_render.py durum --kareler video/render/ana --aralik 1-450`
- Sahne betiği sözleşmesi: `bas=N son=M` alır, kareleri `--kareler` klasörüne `####.png` yazar
  (`sc.render.filepath = klasor + "/####"`), `use_overwrite=False` önerilir. Farklı ad: `--bas-anahtar`, `--desen`.
- Devam: aynı komut. Boş yer tutucu ve yarım yazılmış PNG'ler (IEND yok) silinip yeniden çizilir.
- Kilit: aynı klasörde ikinci render başlamaz. **Aynı makinede aynı anda tek Cycles render** — 4 çekirdeği iki
  render paylaşınca ikisi de yavaşlar ve ölçümler geçersizleşir.
- Her parça `render-gunlugu.csv`'ye yazılır (süre, sn/kare, yük, durum); hatalı parçanın Blender çıktısı
  `.parca_<bas>_<son>.log`'da kalır.
- Kareleri 16 bit PNG (ya da EXR) yaz; ara dosyada JPEG yok (banding). Disk: 1080×1920 16 bit PNG kare başı
  birkaç MB'tır — ilk parçadan sonra gerçek boyutu ölç, `df -h` ile toplamı karşılaştır.

## 6. Ara kalite kontrolü (render sürerken)
- Her ~60 karede: `montage video/render/ana/00[0-6]?.png -tile 10x -geometry 216x384+2+2 ara-kk.png` → Read.
- Titreme: ardışık iki kare `compare -metric RMSE a.png b.png null:`; hareketsiz bölgede ani artış = flicker.
- Hata: render'ı durdur, sahneyi düzelt, yalnız etkilenen kareleri sil, `calistir` ile devam et; düzeltmeyi
  `yonetmen-notu.md`'ye yaz.
