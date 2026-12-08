# Retrospektif v4 — PiXeL LED serisi · 2026-12-08 · Ajans Müdürü / Kreatif Direktör

> Sonuç: Müdür 89/ONAY → müşteri **1/5**. Bu, aynı projede ikinci kez yaşanan aynı sonuç (v1: 89 → 1/5).
> Müşteri: "Tarif edemeyeceğim kadar amatör; dümdüz fotoğrafı bir yapay zekâya atsam bundan farklı yapmaz,
> farkını ortaya koymuyor bu yazılım. Acelem yok. Sadece görselle değil, bunları referans alıp foto video
> tasarlayabilir ama dümdüz üstüne yazı yazılıyor ve ben bunu kabul etmeyeceğim."

## 1. Dürüst tespit: ne teslim ettik?
`gorseller/v4/karsilastirma.png`'ye bugün yeniden baktım. Beş karenin beşi aynı formül:
**müşterinin kendi fotoğrafı (kırpılmış) + alta koyu gradyan + başlık + gövde + chip + CTA + iletişim.**
Görselin %55'i müşterinin zaten elinde olan, zaten Instagram'da paylaşabileceği fotoğraf. Ajansın kattığı şey
yazı ve ızgara. Müşterinin cümlesi teknik olarak doğru: bu iş, fotoğrafı herhangi bir hazır yapay zekâ
şablon aracına verip "üstüne başlık koy" demekle elde edilir. Fark üretmedik; **düzen ürettik.**

Ek olarak fotoğraflar ürünü kötü gösteriyordu: 01 720 px video karesi (yumuşak), 02'de ekran kadrajın
küçük bir kısmı, 04 sıradan bir otel koridoru ve dolguyla temizlenmiş içerik. Ürün (LED ekran) hiçbir
karede "kahraman" değildi; arka planda bir nesneydi.

## 2. Neden iki kez 89 verdim? (kalibrasyonun kök nedeni)
1. **Yanlış soruyu puanladım.** Rubriğim "iş doğru yapılmış mı?" diye soruyor (taşma, hiza, HEX, yazım,
   kabul ölçütleri K1–K11). "Bu işi yapmak için bir ajansa gerek var mıydı?" sorusu rubrikte yoktu.
   Zanaat maddeleri (teknik 10, marka 15, netlik 15, brief 20) toplam puanın %60'ını kontrol listesine
   bağlıyor; kontrol listesi kusursuz olunca vasat bir fikir bile 85'i geçiyor.
2. **Kendi kararımı puanladım.** `karar.md`'yi ben yazdım ve kabul ölçütlerini ben koydum; inceleme-6
   "ölçütler karşılandı mı?" incelemesine dönüştü. Yazdığım brief'in kendisi (fotoğraf + gradyan + başlık
   ızgarası) zayıftı ve bunu sorgulayacak bir adım yoktu. Hakem ile oyun kurucu aynı kişi oldu.
3. **Önceki 1/5'in dersini dar okudum.** v1'den sonra "kimlik varsayıldı" dedim, kimlik kapısını
   ekledim. Doğruydu ama eksikti: v1'de de asıl sorun yalnızca renk değil, işin şablon hissiydi.
   Semptomu düzelttim, hastalığı değil.
4. **Revizyon turları zanaata harcandı.** inceleme-6'nın tamamı kırpım y0 değerleri, plaka teğetliği,
   dolgu bölgesi. Bunlar tek tek doğruydu ama hepsi yanlış bir binanın boyasıydı.
5. **"Gerçek medya kanıttır" dersini (pixel.md tercihleri) "gerçek medyayı ana görsel yap" diye uyguladık.**
   Müşteri medyayı kanıt ve **referans** olarak verdi; biz onu ham malzeme yaptık.
6. **Araç tavanı → fikir tavanı.** Tasarımcının üretim yolu HTML/CSS → PNG idi. Bu yol tipografi ve
   yerleşim üretir, görüntü üretemez. Görüntü üretemeyen bir ekip, eldeki fotoğrafa yaslanır. Ekipte
   CGI/3D ya da hareket tasarımı rolü yoktu; şimdi ortamda Blender (bpy, Cycles) ve WebGL çalışıyor.

## 3. Sayılar
| Tur | Müdür | Müşteri | Asıl sorun |
|---|---|---|---|
| v1 | 89 | 1/5 | Varsayılmış kimlik + şablon hissi |
| v3.1 | — | ret ("bayağı") | Ses/ton, plaka kodu |
| v4 | 89 | 1/5 | Fark yok: fotoğraf + gradyan + başlık |

Müdür–müşteri farkı iki ölçümde de ~70 puan (89 ↔ 1/5 ≈ 20/100). Kalibrasyon kırık; ağırlıklar ve
sorular yeniden kurulmalı. Toplam 4 tur, 0 kabul edilmiş teslim.

## 4. Ne iyi gitti (korunacaklar)
- Marka kapısı: kimlik ölçüldü, logo SVG, iletişim teyitli. Müşteri bu kez kimlikten şikâyet etmedi.
- Ses: başlık sistemi ("Işık da bir malzemedir.") ve PX-NN kod sistemi eleştiri almadı; v5'te korunabilir.
- Teyit disiplini: uydurma teknik özellik yok.

## 5. Ne öğrendik (dersler.md 15–16'ya işlendi, rubriğe bağlandı)
1. **Fark testi kesin ret kuralıdır:** "Müşteri bu görseli kendi fotoğrafı + hazır bir yapay zekâ/şablon
   aracıyla yapabilir miydi?" Evet ise iş en fazla 70 alır ve ONAY alamaz.
2. **Müşteri medyası referanstır**, ana görsel değil: ondan oran, malzeme, ışık, mekân ölçülür; ana görsel
   sıfırdan kurulur (3D/CGI sahne, kompozit, hareket).
3. **Ana görseli üreten rol tipografi rolünden ayrılır:** yeni ajan `3d-hareket-tasarimcisi`
   ana görseli üretir; `grafik-tasarimci` tipografi, yerleşim ve seri sistemini kurar.
4. **Müdür kendi yazdığı kararı puanlarken önce kararın kendisini fark testine sokar.**
   Kabul ölçütlerinin ilk maddesi her zaman fark testidir; zanaat ölçütleri ondan sonra gelir.
5. Müşteri "acelem yok" dedi: v5'te hız değil kalite optimize edilir. Ön izleme (look-dev) müşteriye
   bitmiş seri gitmeden önce müdür içinde iki aşamada onaylanır (tek kare stil kilidi → seri).

## 6. Süreç değişiklikleri (bu retrospektifle yapıldı)
- `kalite-standartlari.md`: fark testi kesin ret + 70 puan tavanı; "fotoğraf + gradyan + başlık"
  ana görsel olarak yasak; değişiklik günlüğü.
- Yeni ajan: `plugins/sanal-reklam-ajansi/agents/3d-hareket-tasarimcisi.md` (+ ajan talimatı, şablon, symlink).
- `grafik-tasarimci.md`: "müşteri fotoğrafı ana görsel değil referanstır" kuralı.
- `SKILL.md`: görsel işlerde üretim sırası marka sesi → 3D/hareket → grafik (tipografi/sistem).
- `plan-v5.md`: v5 yaratıcı planı.
