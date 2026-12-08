---
name: art-direction
description: Görsel bir işin "nasıl görüneceğine" karar verirken kullanılır — ana görsel (3D render, fotoğraf, illüstrasyon) ile tipografinin birlikte kurgulanması, kompozisyon, negatif alan, render/fotoğraf üzerine yazı yerleştirme, çok kareli seri sistemi kurma ve "premium mu amatör mü" denetimi. Tasarımcı bir sosyal medya serisi, afiş, kapak veya kampanya karesi tasarlamadan önce; 3D/fotoğraf ekibine kadraj ve negatif alan brief'i yazarken; müdür bir işi fark testine sokarken ya da müşteri "şablon gibi, amatör, yapay zekâ işi gibi" dediğinde kullan.
---

# Art Direction

Art direction, görüntü ile yazının **aynı fikirden** çıkmasıdır. Görüntü üretildikten sonra üstüne
yazı "yerleştirilmez"; yazının nereye oturacağı kadraj kurulurken belirlenir. Bu skill bir karar
yöntemi ve kontrol listesidir; HTML/CSS, Blender ya da Pillow fark etmez.

## Ne zaman
- Ana görsel (3D plaka, çekim, illüstrasyon) planlanırken: önce bu skill, sonra üretim.
- Tek karelik bir tasarım "şablon gibi" duruyorsa ya da müşteri "amatör" dediyse.
- 3+ karelik seri, kampanya ya da carousel kurulurken.
- Müdür incelemesinde fark testinden (`kalite-standartlari.md` §0) önce.

## Yöntem (sırayla)
1. **Tek cümle fikir.** "Yazı silinince bu kare ne anlatıyor?" Cevap yoksa görüntü fikri yoktur; tipografi kurtarmaz.
2. **Kadraj ve kahraman.** Tek kahraman, gerçek ölçek, bilinçli kamera (lens, yükseklik, açı) → `references/kompozisyon.md`.
3. **Negatif alanı görüntü üretilmeden ayır.** Başlık, üst/alt ray için piksel koordinatlı rezerv bölgeleri
   yaz ve görüntü ekibine ver (ışık yönüyle birlikte). Rezerv bölgesi "sakin" olmalı: düşük ayrıntı, tek ton.
4. **Tipografiyi görüntünün mantığıyla yerleştir** → `references/render-uzerine-tipografi.md`.
   Gradyan bandı, kutu, gölge ile okunurluk "satın alınmaz"; okunurluk kadrajdan gelir.
5. **Seri sistemi**: değişmez/değişken tablosu → `references/seri-sistemi.md`.
6. **Denetim**: `references/premium-amator-kontrol.md` + `references/kacinilacak-sablonlar.md`.
   Fark testinden kalan iş zanaat temizliğine bakılmadan geri döner.

## Çıktılar (tasarımcı notuna yazılır)
- Kare başına: fikir cümlesi · kahraman · kamera · ışık yönü · rezerv bölgeleri (x0,y0,x1,y1) · tipografi yuvası.
- Seri tablosu: değişmezler (ızgara, punto, renk rolleri, ray düzeni) ve değişkenler (yuva, tema, görüntü).
- Ölçülebilir denetim: rezerv bölgelerde arka plan kontrastı (açık yazı için arka planın en parlak %5'i,
  koyu yazı için en karanlık %5'i ile WCAG oranı). Düşükse **görüntü** değişir, yazıya bant eklenmez.

## Projeye özgü örnekler
- PiXeL v5 (3D LED serisi): `references/ornek-pixel.md`.
