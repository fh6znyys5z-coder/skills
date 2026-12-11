# Gelişim Planı

## Güncel dönem hedefleri
Dönem: 2026-12-07 → 2027-01-31 (gelişim döngüsü #1). Başlangıç verisi: 1 proje, müdür puanı 89,
2 revizyon turu, ilk denemede onay %0, müşteri puanı 0 yanıt, finans kaydı 0.
> **Revizyon 2026-12-08 (kalite krizi):** müdür 89 → müşteri 1/5 iki kez tekrarlandı. 1. hedef yeniden yazıldı;
> "ilk denemede onay" kalibrasyon kırıkken yanlış şeyi optimize ediyordu. Kaynak: `projeler/2026-12-07-pixel-led-gorselleri/retrospektif-v4.md`.

1. **Kalibrasyon: müdür–müşteri farkı ≤ 15 puan** (müşteri puanı ×20 ile müdür puanı arası) — 2027-01-31'e kadar
   teslim edilen her projede. Araç: `kalite-standartlari.md` §0 fark testi (tavan 70), müdür ek talimatı 2026-12-08,
   iki kapılı iç onay (stil kilidi → seri). PiXeL v5 müşteri puanı ≥ 4/5.
   (Önceki 1. hedef "ilk denemede onay ≥ %50" destekleyici iş listesine indirildi; taşma kaynaklı kesin ret 0 kalır.)
   **Yetenek:** `3d-hareket-tasarimcisi` ilk projesinde (PiXeL v5) look-dev'den seri render'a ölçülmüş render süreleriyle
   çalışır; görsel işlerin ≥ %80'inde ana görsel ajans üretimi (fotoğraf + gradyan + başlık: 0).
2. **Finans kayıtlarının başlaması** — 2026-12-21'e kadar `finans/fiyat-listesi.md` (en az tek
   seferlik işler tablosu) ve `finans/butce.md` (aylık gelir hedefi + sabit giderler) dolu;
   PiXeL LED işi için gelir kaydı girilmiş; 2027-01-31'e kadar teslim edilen projelerin %100'ünde
   gelir kaydı ve ilk aylık `finans.py ozet` raporu.
3. **Müşteri puanı toplama** — PiXeL LED serisinin müşteri puanı 2026-12-14'e kadar alınır;
   2027-01-31'e kadar teslim edilen projelerin ≥ %80'inde 1–5 müşteri puanı `metrikler.csv`'de
   kayıtlı; ortalama ≥ 4,0.

Destekleyici (hedef değil, iş listesi): araştırma döngüsü #2'de [doğrulanmadı] kritik maddelerin
resmi kaynaktan teyidi; Türkçe TTS araştırması (video hattında seslendirme açığı).
**Video yeteneği (2026-12-08, kullanıcı talebi):** `video-produksiyon` hattı ve `video-yonetmeni` kuruldu (eklenti v1.4.0).
İlk uygulama: PiXeL v5 Reels V2 kapısından yeni hatla devam eder — `kiyas.md` geriye dönük yazılır, render planı
ölçülmüş sürelerle ≤ 24 saate indirilir (hibrit/merdiven), teslim 9:16 + 1:1 + 16:9 + kapak paketiyle ve
`teslim_denetle.py` GEÇTİ ile yapılır. Video işleri hedef 1'in kalibrasyon ölçümüne dahildir (`metrik_kaydet.py --tur video`).

## Geçmiş dönemler
- **[2026-12-11] Ekip genişledi:** sinematik-prompt-yazari eklendi (kullanıcı talebi; eklenti v1.5.0, /ajans-prompt). Müşterinin kendi AI aracında çalıştıracağı kopyala-yapıştır prompt'lar artık bu ajanın işi; ai-video-uretmeni kıyas + Y4 üretimde kalır.
