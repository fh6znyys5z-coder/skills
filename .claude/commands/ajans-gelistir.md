---
description: Ajansın gelişim döngüsünü çalıştır (trend/araç araştırması, metrik analizi, dersleri ve ajan talimatlarını güncelleme)
argument-hint: "[isteğe bağlı odak — ör. 'yapay zeka video araçları' veya 'TikTok trendleri']"
---

`reklam-ajansi` skill'ini kullan ve `references/gelisim-dongusu.md`'deki **dönemsel gelişim
döngüsünü** uygula. Skill klasörü: `plugins/sanal-reklam-ajansi/skills/reklam-ajansi`.
Odak (varsa): $ARGUMENTS

Adımlar:
1. Hafızayı hazırla (`scripts/hafiza_baslat.py`).
2. `strateji-arastirmaci` → Görev 2 (trend ve araç araştırması); odak verildiyse ona ağırlık ver.
3. `scripts/metrik_kaydet.py ozet` ve `scripts/finans.py ozet` (finans müdürü yorumlar).
4. `ajans-muduru` → Görev E: metrik + dersler + araştırma raporu → `gelisim-plani.md`,
   gerekli `ajan-talimatlari/` güncellemeleri, gerekiyorsa rubrik kalibrasyonu, hafıza bakımı.
5. Kullanıcıya müdür ağzından gelişim raporu: ne öğrenildi, neler değişti (dosya bazında),
   gelecek dönem hedefleri, kullanıcıdan istenenler.
6. `ajans-hafiza/` bir git deposundaysa değişiklikleri commit etmeyi öner.
