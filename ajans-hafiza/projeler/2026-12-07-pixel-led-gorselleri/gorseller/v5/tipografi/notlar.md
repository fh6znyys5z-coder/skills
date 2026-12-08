# v5 tipografi ve seri sistemi — grafik-tasarimci notu · 2026-12-08

**Fark testi (ilk satır, talimat gereği):** Bu klasördeki maketler fark testinden **henüz geçemez**, çünkü arka planlar Pillow ile yapılmış YER TUTUCU sahneler (karede "YER TUTUCU SAHNE · 3D render değil" yazıyor). Bu çalışma yalnız tipografi sistemini sınamak için yapıldı. Test, 3d-hareket-tasarimcisi'nin plakaları gelince yeniden yapılacak. Tipografi katmanı tek başına zaten "gradyan + kutu" şablonundan çıktı: karelerde bant, kart, chip ya da hap yok.

## Ne var
| Yol | İçerik |
|---|---|
| `kaynak/seri.json` | Metinler (karar.md §2–3 ile harf harf aynı), yuva, tema, sütun. 3D'den negatif alan koordinatı gelirse `baslik_y` buraya yazılır |
| `kaynak/uret.py` | HTML → şeffaf PNG → arka planla birleştirme, öz-denetim, karşılaştırma ve negatif alan haritası |
| `kaynak/render.mjs` | Playwright (node), `omitBackground`: alfa kanallı bindirme |
| `kaynak/yer_tutucu.py` | Plan-v5 kompozisyonuna göre kaba koyu sahneler (3D değil) |
| `bindirme/pixel-v5-0N-{A,B}.png` | **Şeffaf tipografi katmanı.** 1080×1350, RGBA |
| `maket/pixel-v5-0N-{A,B}.png`, `maket/karsilastirma-{A,B}.png` | Yer tutucu sahne üzerinde maketler. Karşılaştırma 390 px telefon ölçeğinde |
| `negatif-alan/0N.png` + `qa.json → rezerv` | 3D ekibine verilecek tipografi rezerv bölgeleri (koordinatlı) |
| `qa.json` | Kare başına taşma, kenar, çakışma, satır, font denetimi ve **arka plana göre kontrast** |

Render'lar gelince yalnız arka plan değişir:
`python3 kaynak/uret.py --arka-plan <plaka klasörü>`. Klasörde adı `01`–`05` parçasını içeren png ya da jpg dosyaları olmalı (ör. `03.png`, `plaka-03.png`). Boyut farklıysa görsel ortadan kırpılır ve uyarı verilir. Kontrast eşiğin altında kalırsa betik "SORUN" yazar ve 1 ile çıkar. Böyle bir durumda **görüntü düzeltilir**, yazıya bant eklenmez.

## Sistem (değişmez / değişken)
- **Izgara:** kenar boşluğu 72 px, üstte ve altta 60 px. Bütün metinler sol eksende (x=72) başlar.
- **Üst ray (y 60–100):** `logo-pixel-acik.svg` (açık temada `-koyu`) 34 px yükseklikte, yanında `DIGITAL DISPLAY NETWORK` (Medium 14 px, 0.3em, `#9AA4BD`).
- **Başlık:** Poppins Bold **100 px**, satır aralığı 1.0, harf aralığı −0.025em. Beş karede aynı. 1. satır `#FFFFFF`, 2. satırın tamamı `#3D8EFF`. En geniş satır "Salon kararır," 663 px, yani 936 px sütunda satır başına ~18 karakter sığar. 04'te sütun 600 px: "ekran verir." 560 px ile sığıyor, satır başına en çok ~12 karakter. Satır sayısı en fazla 2.
- **Etiket:** Bold 22 px, 0.16em, `#22D3EE`. Başlığın 30 px üstünde.
- **Alt ray (beş karede aynı y):** CTA Bold 34 px ve ok y=1134. Aynı satırın sağ kenarında `WhatsApp referans kodu: PX-0N` (Medium 20, kod Bold beyaz). Altında iletişim y=1226: WA glifi + `0532 696 72 99` · `info@pixelxnetwork.com` · IG glifi + `@pixelxnetwork` (22 px `#CFD6E6`). En altta beyan y=1271: `Görseller 3D görselleştirmedir.` (16 px). Son öğenin alt kenarı 1290.
- **Değişken:** yuva (01 alt · 02 alt · 03 üst · 04 orta-sol · 05 üst), tema (yalnız 05 açık) ve render.

## İki varyant (müdür seçer)
- **A — Kıl çizgi:** üst rayda logodan sağ kenara uzanan 1 px çizgi var, etiketin önünde 40×2 px çizgi, alt rayda CTA ile iletişim arasında 1 px ayraç. Editoryal ve sakin.
- **B — Piksel modül:** çizgi yok. Etiketin ve CTA'nın önünde logonun yuvarlatılmış kare pikseli var, sağ üstte nokta-matris `PX-0N` folyosu (karar.md §5.3 glifleri, 22 px). Marka dili daha güçlü. Kod iki kez görünüyor (folyoda ve CTA satırında). Müdür bunu fazla bulursa folyo kalır, CTA satırındaki kod cümlesi kalır, ikisinden biri seçilir.
- Önerim **A**. Render ekranın içinde zaten piksel gösterecek, B'nin pikselleri onunla yarışabilir. Bu görüş yer tutucuyla verildi, gerçek render'la yeniden bakılmalı.

## Kendi gözümle değerlendirme (Read ile açıldı: karşılaştırma A/B, 02-A, 04-B, 05-A, negatif-alan/04)
- Hiyerarşi 1 saniyede okunuyor: görüntü → başlık → CTA. Türkçe karakterler doğru (İ, ş, ğ, ı, ç). Taşma ve çakışma yok, 10/10 TEMİZ.
- Kontrast en düşük 3.06:1: 05'te `#1F7BFF` vurgu satırı açık zeminde. Büyük yazı eşiği (3:1) karşılanıyor ama pay az. 3D'den 05'te başlık bölgesinin biraz daha koyu gri olmasını isteyeceğim. 04'te mavi satır sıcak kapı ışığına yaklaştığı için 3.9:1.
- **3D ekibine iletilecek riskler:**
  - 04'te totemin tabanı ve 05'te maket alt raya giriyor (y > 1110). Alt ray bölgesi (y 1110–1314) beş karede sakin kalmalı.
  - 01 ve 02'de başlık bölgesi y 794–1094. 03 ve 05'te y 196–496. 04'te x 48–656, y 395–695.
  - En parlak nokta (ekran) başlık rezervine girmemeli.
- 05'in beyaz stüdyosu seriyi iki tona bölüyor. Açık tema hazır, ama müdür kapısı 1'de "koyu stüdyoda beyaz maket" de değerlendirilmeli.

## Kılavuzdan ayrılmalar ve varsayımlar
- Açık temada etiket `#22D3EE` yerine `#1F7BFF`, soluk metin `#9AA4BD` yerine `#232A3B` kullanıldı. Sebep: camgöbeği beyaz zeminde yaklaşık 1.8:1 kontrast veriyor. İki renk de kılavuzda var, yeni HEX eklenmedi. Kıl çizgiler `#CFD6E6`/`#232A3B` rengini alfa ile kullanıyor.
- Başlık 92 px yerine 100 px oldu: kutu ve gövde kalkınca ölçek kontrastı arttı. Beş karede de aynı.
- CTA hap değil, cümle ve ok olarak yazıldı (kutu diyeti). Gövde ve chip'ler açıklama metnine taşındı (plan-v5).
- Beyan metni plan-v5'teki gibi `Görseller 3D görselleştirmedir.` Son ifadeyi marka-sesi verecek, `seri.json → beyan` alanından değiştirilir.
- `www` iletişim satırına konmadı (karar.md §5.1 ile aynı).
