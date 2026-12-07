---
description: Ajans müdüründen yönetim raporu al (metrikler, açık işler, son dersler, öneriler)
---

`reklam-ajansi` skill'ini kullan. Skill klasörü: `${CLAUDE_PLUGIN_ROOT}/skills/reklam-ajansi`.

1. `ajans-hafiza/` yoksa önce `scripts/hafiza_baslat.py` ile oluştur.
2. `python3 ${CLAUDE_PLUGIN_ROOT}/skills/reklam-ajansi/scripts/metrik_kaydet.py ozet` ve
   `python3 ${CLAUDE_PLUGIN_ROOT}/skills/reklam-ajansi/scripts/finans.py ozet --ay <bu ay>` çalıştır.
3. `ajans-hafiza/projeler/` altında retrospektifi olmayan (açık) projeleri bul.
4. Bu bilgileri, `dersler.md`, `gelisim-plani.md` ve `trendler.md`'nin güncellik tarihini
   `ajans-muduru` ajanına ver; müdür kullanıcıya kısa bir **yönetim raporu** yazsın:
   genel performans ve trend, finansal durum (kâr, marj, bekleyen/geciken alacaklar), açık işler, son öğrenilenler, riskler (ör. eskimiş trend bilgisi,
   kalibrasyon uyarısı), kullanıcıdan istenenler ve önerilen sonraki adımlar.
