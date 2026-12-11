# Dersler

Eyleme dönük, kanıtlı kurallar. Biçim:
`N. [alan] Kural. — kanıt: proje-adı, proje-adı (×sayı)`
Alanlar: [genel] [strateji] [metin] [grafik] [video] [ai-video] [müşteri] [süreç]
En fazla 60 madde; fazlası `dersler-arsiv.md`'ye taşınır.

## Başlangıç kuralları (ajans kuruluşu)
1. [süreç] Brief'te başarı ölçütü yoksa üretime başlamadan yaz; müdür ona göre puanlar. — kanıt: kuruluş
2. [grafik] Teslimden önce her PNG açılıp bakılır; bakılmadan teslim edilen iş yoktur. — kanıt: kuruluş
3. [video] Kısa videolarda ekran yazısı/altyazı zorunludur; çoğu izleyici sessiz izler. — kanıt: kuruluş
4. [ai-video] Yapay zeka videosuna yazı ürettirilmez; yazı kurguda eklenir. — kanıt: kuruluş
5. [müşteri] Müşterinin memnuniyet puanı müdürün puanından üstündür. — kanıt: kuruluş

## Öğrenilen dersler
6. [grafik] Mutlak konumlu şablonlarda başlık en fazla 2 satır olmalı; metin yazarı başlığı yerleşime göre karakter sınırıyla yazar (128 px Big Shoulders'da satır başına ~14 karakter). — kanıt: 2026-12-07-pixel-led-gorselleri
7. [grafik] LED/nokta-matris dokulu ekran içinde yalnızca büyük (≥ 50 px) ve açık renkli yazı kullan; küçük koyu yazı okunmaz. — kanıt: 2026-12-07-pixel-led-gorselleri
9. [süreç] Müşterinin logosu, kurumsal renkleri, fontu, iletişim bilgileri ve hizmet detayları alınmadan tasarıma başlanmaz; eksikse önce sorulur, varsayımla kimlik uydurulmaz. Müşteri materyal verirse kimlik ölçülerek çıkarılır, logo yeniden çizilmez. — kanıt: 2026-12-07-pixel-led-gorselleri (müşteri 1/5)
10. [süreç] Müdür, kimliği varsayımla belirlenmiş işe ONAY veremez; "iyi görünüyor" müşterinin markası değilse başarı değildir. — kanıt: 2026-12-07-pixel-led-gorselleri (müdür 89 vs müşteri 1/5)
11. [süreç] Kimlik kapısı geçilse bile müşterinin teyit etmediği hizmet vaatleri (ücretsiz keşif, kurulum, kapsam, şehir) yayını durdurur; kimlik ve içerik teyidi ayrı kontrol edilir, teyitsiz iş müşteriye "önizleme" olarak sunulur. — kanıt: 2026-12-07-pixel-led-gorselleri (inceleme-3)
8. [grafik] Kart içi metinlerde kart yüksekliğini en uzun metne göre ayarla ve render sonrası taşmayı kontrol et. — kanıt: 2026-12-07-pixel-led-gorselleri
12. [metin] Teknoloji/inovasyon markasında yerel-bürokratik çağrışımlı kodlar (plaka no gibi) ve düz, açıklayıcı başlıklar ("Kiralık LED, kurulum dahil") "bayağı" bulunur. Slogan dili markanın konumuna (dijital, yenilikçi, premium) göre yazılır; başlık bilgi değil fikir taşır, bilgi gövdede/chip'te kalır. Müdür, ton uyumunu ayrı bir rubrik maddesi olarak kontrol eder. — kanıt: 2026-12-07-pixel-led-gorselleri (müşteri v3.1 geri bildirimi)
13. [süreç] Müşteri yaratıcı yön seçimini ajansa bıraktığında seçenek listesi sunulmaz: departmanlar (strateji, marka sesi, metin, tasarım) yazılı görüş verir, müdür çatışmaları adlandırıp karar.md'de tek bir kesin brief kilitler; tasarımcı buna göre üretir. Kilitlenen tek yön de fark testinden geçmelidir; tartışma süreci iyi kararın garantisi değildir. — kanıt: 2026-12-07-pixel-led-gorselleri (v4: müdür 89/ONAY, müşteri 1/5)
14. [grafik] Fotoğraf kırparken kod plakası ve üst etiket bölgelerinin fotoğraftaki metin/ekran kenarlarıyla çakışmadığını render sonrası kontrol et. — kanıt: inceleme-6
15. [kreatif] **Yapay zekâ eşdeğerlik testi:** Müşterinin kendi fotoğrafına üstüne yazı eklenmiş iş, herhangi bir hazır yapay zekâ aracının da üreteceği iştir — ajansın farkını ortaya koymaz ve REDDEDİLİR. Müşteri fotoğraf/video verdiğinde bunlar **referanstır**, ham malzeme değil: ajans bu referanslardan art direction ile sıfırdan tasarlanmış görsel ve video üretir (3D/CGI ürün ve mekân sahneleri, kompozit, hareket tasarımı). "Fotoğraf + koyu geçiş + başlık" şablonu ana görsel olarak kullanılamaz. — kanıt: 2026-12-07-pixel-led-gorselleri (v4: müdür 89, müşteri 1/5: "dümdüz fotoğrafı bir yapay zekâya atsam bundan farklı yapmaz")
16. [süreç] Müdür kalibrasyonu iki kez çöktü (89→1, 89→1). Müdür puanı, zanaat kontrol listesine (taşma, hiza, renk) değil önce **fark testine** dayanır: "Bu işi müşteri tek başına yapabilir miydi? Bir ödüllü ajansın portföyünde durur mu?" Hayırsa puan 70'i geçemez. Kural rubriğe bağlandı: `kalite-standartlari.md` §0 (fark testi, tavan 70). Ana görseli `3d-hareket-tasarimcisi` üretir. — kanıt: metrikler.csv kalibrasyon uyarısı, retrospektif-v4.md (×2)
17. [video] Video render süresi look-dev'de **son ayarlarla, CPU boşken, her maliyet bölgesinin en pahalı karesinden** ölçülür (`parca_render.py tahmin`) ve V2'de görüntüyle birlikte onaylanır; ölçülmemiş süreyle son render başlatılmaz, bütçeyi aşan plan ayar düşürülerek kör başlatılmaz (maliyet düşürme merdiveni ya da hibrit yol seçilir) ve aynı makinede aynı anda tek render çalışır. — kanıt: 2026-12-07-pixel-led-gorselleri (v5 Reels: son kare ölçümü animatikten sonra yapıldı, 1100 sn/kare → 360 kare ≈ 110 saat, bütçenin ~5 katı; ölçüm iki render'ın CPU'yu paylaşmasıyla kirliydi; inceleme-10 planı ≈ 22 saate indirip 5 test karesi şartı koydu)
18. [kreatif] Müşteri v5 serisinde 01, 04 ve 05'i beğendi; 02'yi "konser alanı vs belli değil" diyerek kötü buldu. Müdür 02'ye 85 vermişti ve "en zayıf, sınırda" demişti. Ders: hizmet tipini anlatan karede (etkinlik kiralama) mekân türü ilk bakışta okunmalı. Bunun için sahne, seyirci siluetleri ve sahne ışığı gibi işaretler kullanılır; ölçüm hedefleri (doygunluk, sıcak piksel) bu okunurluğun yerine geçmez. "Sınırda" denen kare müşteriye gitmeden önce bir tur daha alır. — kanıt: inceleme-13, müşteri yorumu 2026-12-08

19. **Uzun render bulut oturumunda 2 saatlik arka plan sınırına takılır.** nohup ile başlatılan süreç oturum boşa düşünce ölür; harness'e bağlı görev en fazla 2 sa sürer ve kendiliğinden yeniden başlatılmaz. Render planına "tur sayısı × kullanıcı onayı" maliyeti yazılmalı; ≥ 10 saatlik render'lar ya bütçe ayarıyla ≤ 6 sa'e indirilmeli ya da müşteriye baştan söylenmeli. Kalabalık sahnelerde kameraya yakın telefon/ışık kaynakları yazı bandına göre önceden ölçülmeli (PX-05: 25 kare yeniden render).
