---
description: Düz bir istemden video prodüksiyonu (brief → marka kapısı → konsept → shot listesi → animatik V1 → look-dev ve render planı V2 → parça render → post → 9:16/1:1/16:9 teslim paketi V3)
argument-hint: "[ör. 'PiXeL LED için 15 sn Reels' ya da 'kafem için 20 sn ürün filmi, 9:16 + 16:9']"
---

`reklam-ajansi` skill'ini (hafıza, brief, marka kapısı, ekip, öğrenme) ve `video-produksiyon` skill'ini
(aşamalar, kapılar, render planı, teslim) birlikte kullanarak ajansa bir video ürettir.
Skill klasörleri (ajanlara görev verirken mutlak yollarıyla ilet):
- `plugins/sanal-reklam-ajansi/skills/reklam-ajansi`
- `plugins/sanal-reklam-ajansi/skills/video-produksiyon`
- `plugins/sanal-reklam-ajansi/skills/hareket-tasarimi`, `plugins/sanal-reklam-ajansi/skills/cgi-render`, `plugins/sanal-reklam-ajansi/skills/art-direction`

Müşterinin istemi: $ARGUMENTS

İstem boşsa kullanıcıya hangi marka/ürün için, hangi platformda ne süre video istediğini tek cümleyle sor.
Aksi hâlde:
1. Hafızayı hazırla (`reklam-ajansi/scripts/hafiza_baslat.py`), dersleri ve kalite standartlarını (video ek maddeleri) oku.
2. İstemi `brief.md`'ye çevir; eksikleri `video-produksiyon/SKILL.md` A0 varsayılanlarıyla doldur ve brief'e
   "Varsayım" olarak yaz. **Marka kapısı:** marka dosyası müşteriden alınmamışsa yalnız onu sor (tek mesaj,
   `reklam-ajansi/templates/marka-bilgi-istegi.md`) ve bekle. Yaratıcı yön, ton, kurgu sorulmaz: departmanlar
   tartışır, müdür karar verir.
3. `ajans-muduru` → plan (A); ücretli işse `finans-muduru` → fiyat ve render saati maliyeti.
4. Hattı `video-produksiyon/references/asama-kapilari.md` sırasıyla yürüt: konsept + `kiyas.md` → shot listesi →
   ses → animatik → **müdür V1** → look-dev + ölçülmüş `render-plani.md` → **müdür V2** → son render
   (`parca_render.py calistir`, `run_in_background`; uzun render sürerken kullanıcıya durum ve tahmini bitiş saati
   ver, bekleme döngüsü kurma) → post ve teslim paketleri (`teslim_denetle.py`) → **müdür V3**.
   Bağımsız işleri aynı mesajda paralel çağır.
5. V3 ONAY'dan sonra teslim: dosya yolları (9:16, 1:1, 16:9, kapaklar, yazısız sürüm), kapak görseli, Müdür Raporu,
   teslim notu (beyanlar, ses lisansı), 1–5 müşteri puanı isteği.
6. Retrospektif (müdür D) ve `metrik_kaydet.py ekle --tur video`.
Müşteriye yalnız müdürün onayladığı bitmiş iş gider; ara kapı dosyaları (animatik, look-dev) istenirse gösterilir.
