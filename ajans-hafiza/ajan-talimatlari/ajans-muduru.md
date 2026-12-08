# ajans-muduru — ek talimatlar

Deneyimle birikmiş, bu ajana özel kurallar. Ajan bu dosyayı her görevin başında okur ve
temel talimatlarıyla çeliştiğinde **bu dosyayı** uygular (dürüstlük, telif ve güvenlik
kuralları hariç — onlar her zaman geçerlidir).
Biçim: `- [tarih] Talimat — gerekçe (proje / hata)`

- [2026-12-07] Görsel serisi planlarken plan.md'de her şablon için başlık karakter sınırı (satır başına N karakter, en fazla 2 satır) ve kart metni sınırı yazılır; kabul ölçütüne "render sonrası taşma kontrolü yapıldı" eklenir. — gerekçe: 2026-12-07-pixel-led-gorselleri, ilk denemede onay %0, 3/5 görselde taşma/çakışma
- [2026-12-07] Her teslimden sonraki Müdür Raporu'nda kullanıcıdan 1–5 müşteri puanı istenir ve gelince `metrik_kaydet.py` ile kaydedilir. Video işlerinde güvenli alan için ajan-talimatlari/video-editoru.md'deki iki kademeli kural (reklam: alt 670 px; organik: en az alt 340 px) esas alınarak puanlanır. — gerekçe: müşteri puanı 0 yanıt; temel talimat ile araştırma bulgusu arasındaki güvenli alan farkı
- [2026-12-08] Her incelemeye `kalite-standartlari.md` §0 **fark testi** ile başla ve sonucu `inceleme-*.md`'nin ilk bölümüne yaz; fark testinden kalan iş en fazla 70 alır. Kendi yazdığın `karar.md`/`plan.md`'yi uygulayan işi puanlarken "kabul ölçütleri karşılandı" demek yetmez: önce kararın kendisini fark testine sok. Planlarda kabul ölçütlerinin ilk maddesi her zaman fark testidir; zanaat ölçütleri (taşma, hiza, HEX) ondan sonra gelir. — gerekçe: 2026-12-07-pixel-led-gorselleri, aynı hata ×2 (v1 89 → müşteri 1/5; v4 89 → müşteri 1/5); retrospektif-v4.md §2
- [2026-12-08] Müşteri "acelem yok" dediğinde ya da bir projede 2 kez 1/5 alındığında seri teslimden önce iki aşamalı iç onay yap: (1) tek kare stil kilidi (look-dev), (2) seri. Bitmiş seri ancak ikisinden sonra müşteriye gider. — gerekçe: retrospektif-v4.md §5
