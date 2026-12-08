KARAR: REVİZYON (seri ara kapısı: 03 REVİZYON 74 · 04 REVİZYON 82 · 01 kilitli ONAY 86)

# İnceleme 11: v5 seri ara kapısı (03, 04) · 2026-12-08 · Ajans Müdürü

**Bakılanlar:** `final/pixel-v5-03.png`, `final/pixel-v5-04.png`, 01 (referans). Kendi 2× kırpımlarım (03 mermer, 03 bazalt, 04 kapı ve totem, 04 sol yarı) ve Pillow ile parlaklık ölçümü (0–255 luma). `stil-kilidi/notlar.md` Revizyon 3. 02 ve 05'e bakılmadı.
**Çıta:** inceleme-9 ile aynı. Soru: "Bir görüntü üreticisi bunu daha iyi verir mi?" Gönderim eşiği ≥ 85.

## Fark testi (§0)
| | Hazır araçla elde edilir mi? | Ana görsel ajansın mı? | Portföy | Sonuç |
|---|---|---|---|---|
| 03 | **Kısmen.** Kompozisyon ve marka hücreli modül ajansın. Ama iki numune, bir üreticinin vereceğinden zayıf | Evet | Sınırda. Ürün artık kahraman, malzemeler değil | **SINIRDA.** Tavan uygulanmadı (inceleme-9'daki 02 ile aynı ölçü), ONAY yok |
| 04 | Hayır. Ekrandaki marka içeriği ve ışık kurgusu ajansın | Evet | Evet | GEÇTİ |

## inceleme-9 notlarına karşı
| Not | Durum | Kanıt |
|---|---|---|
| 03-1 Ürün kahraman, ölü bant kalksın | **KAPANDI** | Modül genişliğin ~%44'ü. Başlığın altındaki boş bant yok, sahne y 495'ten başlıyor |
| 03-2 LED yüzü kesintisiz, hoparlör ızgarası okuması kalksın | **KAPANDI** | Logo geometrisinde hücreler var. RGB yalnız 2× kırpımda görünüyor. Camgöbeği ışık havuzu plinthte |
| 03-3 Malzeme inandırıcı (mermerde 3+ dallanan damar, ikincil bulut, modülün yansıması) | **KALDI** | Damarlar tek tonlu, camgöbeği renkte, çizilmiş gibi. Bulut yok. Yansıma görünmüyor. Mermerin üst yüzü 222 luma, modül hücreleriyle aynı parlaklıkta ve kendi ışığını veriyor gibi |
| 04-1 Kapıdaki "1", dış mekân −1,5 stop | **Kısmen** | "1" kapandı, kapı kolu olarak okunuyor. Ama gökyüzü ortalama **176**, ekranın zemini **42**, ekranın ortalaması 77. Karenin en parlak alanı hâlâ gökyüzü, seri kuralı 2 bozuk |
| 04-2 Ekran LCD gibi duruyor | **KAPANDI** | Modül ekleri 2× kırpımda görünüyor, koyu çerçeve var, alttaki açık mavi şerit kalkmış, yan kalınlık okunuyor |
| 04-3 Sol yarı ölü, ceviz paneller görünsün | **KALDI** | x 560–700 bölgesi 26 luma, x < 560 bölgesi 14 luma. Panel sızması 1080'de görünmüyor. Yazı olmadan mekânın fuaye olduğu anlaşılmıyor |

## 03 · "Işık da bir malzemedir." · **REVİZYON · 74** (3D)
Kompozisyon sıçrama yaptı, fikir artık görüntüde okunuyor. Kalan sorun malzeme. Müşteri bu kareyi mermerle yargılar.
1. **Mermer:** Yüz parlaklığını 222 luma'dan **≤ 170**'e indir. Modül karenin en parlak öğesi olsun. Albedo kırık beyaz ve sıcak (~#E8E4DC) olsun, camgöbeği renk yalnız ışıktan gelsin. Damarlar gri olsun: bir ana damar, 3 ya da daha fazla dallanma ve ikincil gri bulut. Pürüzlülük 0,05–0,1 olsun ve modülün hücreleri cilada yansısın: üst yarıda en az 6 hücre seçilebilsin. Ön yüzdeki dikey ek izi kalksın.
2. **Temas gölgesi (havada durma):** Mermer ön kenarının altındaki koyu boşluk kalksın. Plinthe oturmalı: z ofseti sıfırlansın. Kontakt AO ve 3–6 px'lik sıkı temas gölgesi olsun, temas çizgisinde ışık sızmasın. Bazalttaki tabana basan köşe için de aynı kural geçerli.
3. **Bazalt:** Turuncu-kahve yan kenar mantar ya da MDF gibi okunuyor. Sahnede sıcak ışık yok, kenar yüzle aynı koyu gri taş olsun. Yuvarlak camgöbeği leke spot ışığı gibi duruyor. Işık modül yönünden (sağdan) gelen bir gradyan olsun ve sağ kenardan sola doğru sönsün. Zımpara gibi duran tanecik doku, fırça yönlü ince anizotropik çizgilere çevrilsin.

## 04 · "İlk selamı ekran verir." · **REVİZYON · 82** (3D, kısa tur)
Tasarımcının bakmadığı final için not: "1" artefaktı kapandı, ekran artık LED gibi duruyor. Kare 85'e iki ışık ayarı uzakta.
1. **Gökyüzü:** Kapı açıklığının ortalamasını 176'dan **≤ 70 luma**'ya indir (dış güç yaklaşık −1,5 stop daha). Ekranın zemini 42'den **≥ 60**'a çıksın. Ölçüt: karenin en parlak 1000 pikseli ekranın içinde olsun.
2. **Sol yarı:** Ekrandan sızan ışık en yakın 2–3 ceviz panelin derzlerine düşsün. x 560–720 bölgesi **≥ 40 luma** olsun ve derz çizgileri 1080'de seçilsin. Başlık rezervinin (x < 560) ortalaması ≤ 20 kalsın.
3. Tipografi ve kompozisyon kilitli. Yeni plaka `uret.py` hattından geçsin ve qa.json TEMİZ çıksın. Tasarımcı 2× kırpımlarını ve 390 px önizlemeyi **kendisi açıp baksın**, sonra teslim etsin.

## Seri durumu
01 kilitli (86). 03 ve 04 bu notlarla ≥ 85'e ulaşabilir. 04 için tek kısa render turu yeterli. 03 için malzeme ve ışık turu gerekiyor, yeniden kurulum gerekmiyor. inceleme-9'daki sabah kuralı geçerli: 03 ≥ 85 olmazsa seri 03 olmadan gider.
