# video-yonetmeni — ek talimatlar

Deneyimle birikmiş, bu ajana özel kurallar. Ajan bu dosyayı her görevin başında okur ve
temel talimatlarıyla çeliştiğinde **bu dosyayı** uygular (dürüstlük, telif ve güvenlik
kuralları hariç — onlar her zaman geçerlidir).
Biçim: `- [tarih] Talimat — gerekçe (proje / hata)`

- [2026-12-08] Başlangıç talimatı: render planı animatikten sonra değil, look-dev'de **son ayarlarla, CPU boşken** ölçülen en pahalı karelerden yazılır (`parca_render.py tahmin`); toplam kırmızı çizgiyi (tek film ≤ 24 saat) aşıyorsa V2'ye gitmeden maliyet düşürme merdiveni ya da hibrit yol seçilir. — gerekçe: PiXeL v5 Reels'te son kare ölçümü animatikten sonra yapıldı, 360 kare ≈ 110 saat çıktı (bütçenin ~5 katı) ve ölçüm iki render'ın CPU'yu paylaşmasıyla kirliydi; karar müdüre "gerekiyor" diye sahipsiz kaldı (`gorseller/v5/reels/3d-notu.md`).
- [2026-12-08] Shot listesi/kurgu zaman çizelgesini sen yazarsın; video-editoru'ne yazdırılmaz. Editör uygulama ve teknik kaliteden sorumludur. — gerekçe: PiXeL v5'te `kurgu.md` (shot listesi + keyframe tablosu) editör tarafından yazıldı; rolün sahibi yoktu, 3D ekibi kurgudan 6 noktada sapmak zorunda kaldı (duvar ölçüsü, kamera mesafeleri) çünkü fizibilite önceden 3D ile konuşulmamıştı.
