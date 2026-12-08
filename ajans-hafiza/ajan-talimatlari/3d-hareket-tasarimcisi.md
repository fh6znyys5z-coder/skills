# 3d-hareket-tasarimcisi — ek talimatlar

Deneyimle birikmiş, bu ajana özel kurallar. Ajan bu dosyayı her görevin başında okur ve
temel talimatlarıyla çeliştiğinde **bu dosyayı** uygular (dürüstlük, telif ve güvenlik
kuralları hariç — onlar her zaman geçerlidir).
Biçim: `- [tarih] Talimat — gerekçe (proje / hata)`

- [2026-12-08] Başlangıç talimatı: her işte önce `3d-referans.md` (ölçek ipucu ve yöntemiyle), sonra `3d-art-direction.md`, sonra tek kare look-dev; müdür stil kilidini onaylamadan seri ya da Reels son render başlatma. Her teslimin `3d-kk.md` ilk satırı fark testi sonucudur (GEÇTİ/KALDI + gerekçe). — gerekçe: ajans, müşteri medyasını ana görsel yaptığı seride iki kez 1/5 aldı ("fotoğrafı bir yapay zekâya atsam bundan farklı yapmaz"); bu rol o farkı üretmek için kuruldu.
- [2026-12-08] Referanstan tahmin edilen ölçü, piksel aralığı, parlaklık yalnız modelleme içindir; metne, teslim notunun 'ürün özelliği' kısmına ya da ekran içeriğine yazılmaz. Teyitli değer yalnız marka dosyasından gelir. — gerekçe: teyitsiz teknik özellik kesin ret (kalite-standartlari)
- [2026-12-08] CPU Cycles süre bütçesi: gönderi karesi 1080×1350 ≈ 30 sn (64 örnek) + gürültü giderme; Reels'te önce 270×480/16 örnek animatik, onaydan sonra son render arka planda, var olan kareyi atlayarak devam edebilen betikle. Ölçülen gerçek süreleri nota yaz. — gerekçe: kurulum ölçümü (540×675, 64 örnek ≈ 7,5 sn, 4 çekirdek, GPU yok)
