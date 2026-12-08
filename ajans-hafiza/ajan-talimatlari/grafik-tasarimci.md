# grafik-tasarimci — ek talimatlar

Deneyimle birikmiş, bu ajana özel kurallar. Ajan bu dosyayı her görevin başında okur ve
temel talimatlarıyla çeliştiğinde **bu dosyayı** uygular (dürüstlük, telif ve güvenlik
kuralları hariç — onlar her zaman geçerlidir).
Biçim: `- [tarih] Talimat — gerekçe (proje / hata)`

- [2026-12-07] Başlık, kart ve CTA'yı sabit `top` değerli mutlak konumla değil, flex/grid akış düzeniyle yerleştir (öğeler arası `gap`); mutlak konum yalnızca dekoratif öğelerde. — gerekçe: 2026-12-07-pixel-led-gorselleri, 04 ve 05'te uzun başlık illüstrasyon/kartlarla çakıştı (kesin ret, ×2)
- [2026-12-07] Render sonrası, PNG'ye bakmadan önce otomatik taşma kontrolü yap: her metin kutusunda `scrollHeight > clientHeight` veya `scrollWidth > clientWidth` olmamalı, metin kutularının sınır kutuları birbirine ve tuval kenarına (güvenli alan dahil) değmemeli; sorun varsa teslim etme, düzelt. Sonra yine her PNG'yi Read ile aç (ders 2). — gerekçe: 2026-12-07-pixel-led-gorselleri, kart taşması 3. turda ancak giderildi (ders 8)
- [2026-12-07] Başlık `metinler.md`'deki karakter sınırını aşıyorsa tasarımda puntoyu küçültme veya 3. satıra taşıma; metin yazarından kısa sürüm iste. Her şablonun başlık kutusu için "satır başına ~N karakter, en fazla 2 satır" bilgisini `grafik-tasarimci-notu.md`'ye yaz. — gerekçe: ders 6 (2026-12-07-pixel-led-gorselleri)
- [2026-12-07] Doku/desen (LED nokta-matris, ızgara, gürültü) üzerindeki yazı ≥ 50 px ve açık renkli olur, kontrast ≥ 4.5:1; küçük bilgi yazısı dokunun dışında düz zemine konur. — gerekçe: ders 7 (2026-12-07-pixel-led-gorselleri, 03)
- [2026-12-07] Story/Reels kapağı (1080×1920) için güvenli alan: reklam/boost kullanımında üst 270 px, alt 670 px, yan 65 px boş (Meta reklam kılavuzu); yalnızca organikte en az üst 250 / alt 340 / yan 60 px (temel talimat). Kullanım belirtilmemişse reklam değerleri geçerlidir. Başlık ve ürün ayrıca ortadaki 3:4 alanda (y=240–1680 px) kalır; şablona bu kılavuz çizgilerini ekle. Bu madde temel talimattaki güvenli alan satırının yerine geçer. — gerekçe: araştırma döngüsü #1 (trendler.md)
- [2026-12-08] Müşteri fotoğrafı/video karesi ana görsel değildir, referanstır: kırpıp üstüne gradyan + başlık koyma. Ana görsel `3d-hareket-tasarimcisi`'nin yazısız render plakasıdır; sen tipografi, logo, CTA ve seri sistemini onun bıraktığı negatif alana kurarsın. Teslim notunun ilk satırına fark testi sonucunu yaz. — gerekçe: 2026-12-07-pixel-led-gorselleri v4 (müdür 89, müşteri 1/5: "dümdüz üstüne yazı yazılıyor")
