---
description: Finans müdürüne iş ver — gelir/gider/tahsilat kaydı, teklif fiyatlandırması veya aylık finans raporu
argument-hint: "[ör. 'Moka Kafe aralık paketini ödedi 12500' · 'aralık raporu' · 'bu iş için fiyat öner']"
---

`reklam-ajansi` skill'ini kullan. Skill klasörü: `plugins/sanal-reklam-ajansi/skills/reklam-ajansi`.
Önce hafızayı hazırla (`scripts/hafiza_baslat.py`; eksik finans dosyalarını da ekler).

İstek: $ARGUMENTS

`finans-muduru` ajanına bu isteği, skill klasörünün mutlak yolunu ve ilgili proje/müşteri
dosyalarını ver. İstek boşsa güncel ayın finans özetini (`scripts/finans.py ozet --ay <bu ay>`)
çıkarıp kısa bir finans raporu sun. Tutar, tarih ya da müşteri belirsizse uydurma; tek
mesajda sor. Banka/kart bilgisi istemeyin ve kaydetmeyin.
