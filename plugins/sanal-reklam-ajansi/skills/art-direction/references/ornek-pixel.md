# Örnek: PiXeL v5 — 3D LED serisi (2026-12-08)

Bağlam: v1 ve v4'te müdür 89 verdi, müşteri 1/5 ("dümdüz fotoğrafı bir yapay zekâya atsam bundan farklı yapmaz").
v4'ün formülü madde 1 + 3 (kaçınılacak şablonlar): müşteri fotoğrafı + gradyan + başlık + gövde + chip + hap CTA.
v5'te ana görsel Blender render'ı, tipografi şeffaf bindirme.
Kaynak: `ajans-hafiza/projeler/2026-12-07-pixel-led-gorselleri/gorseller/v5/tipografi/`.

## Değişmez / değişken
| Değişmez | Değer |
|---|---|
| Izgara | 1080×1350, kenar 72 px, üst ray y≈60–100, alt ray y≈1134–1290 |
| Başlık | Poppins Bold 100 px, satır aralığı 1.0, −0.025em; 1. satır beyaz, 2. satırın tamamı `#3D8EFF` |
| Etiket | Poppins Bold 22 px, ÜST HARF, 0.16em, `#22D3EE`; önünde 40×2 çizgi (A) ya da 14 px logo pikseli (B) |
| Alt ray | CTA (Bold 34 + ok) ↔ `WhatsApp referans kodu: PX-0N`; kıl çizgi; WA glifi + telefon · e-posta · IG glifi + kullanıcı adı; beyan |
| Değişken | yuva (01 alt · 02 alt · 03 üst · 04 orta/sol, sütun 600 · 05 üst), tema (05 açık), render |

## Işık ve yuva eşleşmesi
- 01 anıtsal beton duvar, simetrik: başlık sol altta, duvarın düz bölümünde; yanık pikseller sağ üstte (ışık–yazı karşıtlığı).
- 02 salon: ekran üst üçte bir (en parlak nokta), başlık karanlık sandalye denizinde (ışığın gittiği yer).
- 03 malzeme panosu: tepe ışığı altta numunelere; üstteki karanlık boşluk başlığın.
- 04 fuaye: kapıdan arka ışık, totem sağ üçte bir; başlık soldaki koyu ahşap panelde.
- 05 beyaz stüdyo maket: açık tema (koyu metin, mavi etiket), başlık üstte.

## Görüntü ekibine verilen ders
Rezerv bölgeler (`negatif-alan/0N.png`): alt ray y 1110–1314 bütün karelerde sakin olmalı.
Yer tutucu denemede totem tabanı (04) ve maket (05) alt raya taşıyordu; çözüm görüntüde (nesneyi yukarı al ya da kamerayı yükselt), yazıya bant eklemek değil.
