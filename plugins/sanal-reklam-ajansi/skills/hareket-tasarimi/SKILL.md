---
name: hareket-tasarimi
description: Hareketli görüntü tasarımı — kamera hareketli 3D/CGI Reels ve Shorts, ürün animasyonu, kinetik tipografi, animatik ve sentetik (telifsiz) ses tasarımı. 3D ekibine kare kare keyframe'lenebilir shot listesi yazarken, 10–15 sn'lik bir ürün/marka filmini ritim ve kurgu olarak planlarken, render kare dizisini teslim edilebilir MP4'e çevirirken (hareket bulanıklığı, ses, -14 LUFS, kapak karesi) ve lisanslı müzik yokken ffmpeg ile uğultu/whoosh/tık ses izi üretirken kullan.
---

# Hareket Tasarımı

Hareket tasarımı "kayan görsel" değildir: her hareketin bir **sebebi** (bir şeyi açığa çıkarır), bir
**fiziği** (easing, ağırlık, oturma) ve bir **sesi** vardır. Bu skill, Blender/Cycles ya da başka bir
3D aracıyla üretilen görüntüyü ritim, kamera, yazı ve sesle birlikte tek bir zaman çizelgesine
bağlar. Araçtan bağımsızdır; teslim ffmpeg ile yapılır.

Bir video işinin **yönetimi** (aşamalar, roller, müdür kapıları V1–V3, render bütçesi, teslim paketleri)
`../video-produksiyon/SKILL.md`'dedir; bu skill o hattın zanaat başvurusudur (ritim, kamera, yazı, ses, kodlama).

## Ne zaman
- 3D/CGI Reels, Shorts, ürün animasyonu, logo açılışı, "tek plan" ölçek yolculuğu planlanırken.
- 3D ekibine keyframe tablosu verilecekken (kare, değer, easing).
- Ekran yazısı (kinetik tipografi) zamanlanırken.
- Lisanslı müzik yokken ya da istenmezken ses izi gerektiğinde.
- Render bittiğinde: kare dizisi → MP4 + kapak.

## Yöntem (sırayla)
1. **Tek cümle + tek hareket.** Film ne anlatıyor, hangi kamera hareketi bunu kendiliğinden
   anlatıyor? (ör. "piksel → sahne" = log ölçekli geri çekilme). → `references/ritim-ve-kurgu.md`
2. **Zaman ızgarası.** Süreyi kareye çevir (30 fps; Blender karesi `f = t×30 + 1`), bir vuruş
   ızgarası seç (60 BPM = 30 kare) ve bölüm sınırlarını ızgaraya oturt.
3. **Kamera.** Her bölüm için hareket, odak uzaklığı, diyafram, odak hedefi, easing. →
   `references/kamera-hareketi.md`
4. **Yazı.** Güvenli alan + okuma süresi (≥ kelime × 0,3 sn, en az 1,5 sn) + giriş/çıkış. →
   `references/kinetik-tipografi.md`
5. **Ses olayları.** Görüntüdeki her fiziksel olayın (yanma, kilit, açılış) bir ses karşılığı;
   aynı kareye senkron. → `references/ses-tasarimi.md`, `scripts/ses_tasarla.py`
6. **Animatik önce.** Düşük çözünürlük/düşük örnekle tüm süreyi render et, sesle birleştir,
   kılavuzlu izle; zamanlama onaylanmadan son render yok.
7. **Teslim.** → `references/teslim.md`, `scripts/kare_birlestir.py`; kareleri Read ile kontrol et.

## Betikler
```
# sentetik ses izi (olay JSON'u -> 48 kHz/24 bit WAV, -14 LUFS, -1.5 dBTP)
python3 scripts/ses_tasarla.py --ornek > olaylar.json
python3 scripts/ses_tasarla.py olaylar.json -o ses.wav --dalga dalga.png --rapor ses-olcum.md
# müşteri işi: "motor": "katmanli" (v2; telefonda duyulan, bip olmayan SFX) — references/ses-tasarimi.md

# kare dizisi -> MP4 (+ kapak PNG)
python3 scripts/kare_birlestir.py render/ -o videolar/film.mp4 --ses ses.wav --kapak 0.63
python3 scripts/kare_birlestir.py render60/ -o film.mp4 --kaynak-fps 60 --harmanla 2 --deklansor 1
python3 scripts/kare_birlestir.py animatik/ -o animatik.mp4 --boyut 540x960 --kilavuz --ses ses.wav
```
`ses_tasarla.py` her çalıştırmada `<cikti>.filtergraph.txt` bırakır (tekrarlanabilirlik).

## Kalite kapısı (teslimden önce)
- [ ] İlk kare siyah değil; 0,5 sn içinde görsel olay var (kanca).
- [ ] Her kamera hareketinin bir sebebi var; hiçbir hareket doğrusal (linear) başlayıp bitmiyor.
- [ ] Yazılar güvenli alanda, okuma süresi kuralına uyuyor, sessiz izlemede film anlaşılıyor.
- [ ] Ses olayları görüntü olaylarıyla aynı karede (animatikte kare numarasıyla kontrol).
- [ ] -14 LUFS (±1), gerçek tepe ≤ -1 dBTP; telifli/kütüphane sesi yok ya da lisansı belgeli.
- [ ] 1080×1920, 30 fps, H.264 High, yuv420p, AAC 48 kHz; kapak PNG'si ayrı.
- [ ] `kareler` ile en az 6 kare + kapak Read ile açıldı (siyah kare, banding, firefly, kayık yazı).
