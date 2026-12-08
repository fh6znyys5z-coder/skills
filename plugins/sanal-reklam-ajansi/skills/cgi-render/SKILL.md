---
name: cgi-render
description: Ajansın 3D/CGI üretim hattı (Blender bpy + Cycles, CPU). Bir markanın ürününü (LED ekran, totem, modüler panel/duvar ya da benzeri nesne) ve mekânını sıfırdan kurulmuş, ışıklandırılmış, fotoğraf gerçekçiliğinde ana görsel olarak render etmek gerektiğinde kullan; müşterinin fotoğrafı yalnız referanssa ve "fotoğraf + yazı" şablonu yetmiyorsa; ürün portresi, mekân görselleştirme, malzeme panosu, LED ekran yakın çekimi, Reels için kamera hareketli kare dizisi istendiğinde. 3d-hareket-tasarimcisi ajanının araç kutusudur.
---

# cgi-render — ürün ve mekân görselleştirme hattı

Bu skill, müşteri medyasını **referans** alıp ana görseli sıfırdan üretmek içindir
(`kalite-standartlari.md` §0 fark testi). Her kare tek bir Python betiğiyle tekrar üretilebilir.

Animasyon (Reels/film) render'ında süre tahmini, parça parça arka plan render'ı ve kaldığı yerden devam:
`../video-produksiyon/references/render-planlama.md` ve `../video-produksiyon/scripts/parca_render.py`
(sahne betiği `bas= son=` argümanlarını almalı).

## Kurulum
```bash
bash <skill>/scripts/kurulum.sh          # .venv-blender + bpy (yaklaşık 1 GB, ağ gerekir)
```
Ortam notları (2026-12 ölçümü): bpy 5.3, Cycles CPU (4 çekirdek, GPU yok). Eevee headless çalışmaz.
`import bpy` **önce** gelmeli (bmesh/mathutils bpy ile yüklenir). AgX görünümü çalışır.

## Dosyalar
| Yol | Ne işe yarar |
|---|---|
| `scripts/pxlib.py` | Kütüphane: sahne sıfırlama, Cycles/AgX ayarı, malzemeler, geometri, LED ekran, totem, modül, duvar, ışık, sis, kamera, render (bölge/kırpım dahil) |
| `scripts/post.py` | Sistem python3 ile fotoğrafik bitiş: lens bloom, vinyet, siyahı kaldırmayan gren |
| `scripts/malzeme_test.py` | Malzeme kartelası (v1 malzemeleri) |
| `scripts/malzeme_test_v2.py` | v2 kartelası: traverten, meşe, mermer, bazalt, sıva, ceviz + SMD modül (`icerik=` ile) |
| `assets/` | Taranmış CC0 PBR setleri için yer + lisans tablosu (`mat_pbr_doku`). Şu an boş: indirme ağ politikasıyla engellendi |
| `scripts/kurulum.sh` | venv + bpy kurulumu ve doğrulama |
| `references/isik-tarifleri.md` | Işık ve kamera tarifleri (ürün portresi, karanlık salon, mavi saat fuaye, malzeme panosu, kontur) + plastik görünüm kontrol listesi |

## Sahne betiği iskeleti
```python
import sys; sys.path.insert(0, "<skill>/scripts")
import pxlib as px
A = px.arg({"x": 540, "y": 675, "ornek": 64, "cikti": "/yol/kare.png", "bolge": ""})
px.sifirla(); px.cycles(ornek=A["ornek"], x=A["x"], y=A["y"]); px.renk_yonetimi(); px.dunya("#000000", 0)
icerik = "/yol/ekran-icerigi.png"                       # html_to_png.py ile marka kılavuzundan
px.led_totem("totem", (0.8, 3.6, 0), don_z=-35, icerik=icerik, px=(256, 768), guc=2.5, maske=0.25)
px.gunes("gunes", (-0.2, -1, -0.5), guc=2.5, k=2600)
px.kamera_duz((0, -1.6, 0.85), 0, 0, mm=50, fstop=4, odak=(0.8, 3.6, 1.2))
px.render(A["cikti"], blend="/yol/sahne.blend")
```
Çalıştırma: `<venv>/bin/python sahne.py -- x=1080 y=1350 ornek=192 cikti=/yol.png`.

## İş akışı (zorunlu sıra)
1. **Ekran içeriği**: HTML → PNG (`reklam-ajansi/scripts/html_to_png.py`), marka fontu/renkleri/logo SVG.
   LED doku çözünürlüğü = içerik PNG'si LED piksel sayısının 2–8 katı; her LED tek renk örneklenir.
2. **Kaba deneme** 432×540 / 32 örnek (≈10–20 sn). Read ile bak. Kompozisyonu tipografi rezerv
   kutularıyla üst üste koy (grafik tasarımcının `negatif-alan/0N.png` koordinatları).
3. **Look-dev** 540×675 / 64 örnek, 2–3 ışık varyantı → `montage` karşılaştırma → gerekçeli seçim.
4. **2× kırpım KK**: `render(..., bolge=(x0,x1,y0,y1))` ile yalnız ilgili bölgeyi tam çözünürlükte render et.
5. **Son render** 1080×1350, 160–256 örnek. Tek çağrı 10 dk'yı geçecekse kareyi `bolge` ile
   üst/alt yarıya böl, `convert ust.png alt.png -append` ile birleştir (OIDN dikişi görülmedi).
6. `post.py` → 8 bit son plaka. Ham 16 bit PNG'yi sakla.
7. Rezerv bölgelerde beyaz metin kontrastını ölç (p99 parlaklığa karşı ≥ 4.5:1).

## v2 API (2026-12-08, geriye uyumlu ekler; eski imzalar değişmedi)
| Fonksiyon | Ne verir |
|---|---|
| `mat_traverten(yon, gozenek, uzama, bant, dolgulu, rastgele)` | Honlu, damar kesim traverten: bantlar, `yon` boyunca uzamış yırtık kenarlı derin gözenekler (iki ölçek), kalsit lekesi. `dolgulu=True` zemin karosu |
| `mat_mese(yon, ceyrek, halka_sik, fleck)` | Çeyrek biçilmiş meşe: düz halka çizgileri, ışın lekeleri (parlak), gözenek tümseği; kesitte halka yayları. Camgöbeği ışıkta zeytine kaymasın diye albedoyu kırmızıya ısıt |
| `mat_mermer(olcek, yogun, sss, kaplama)` | Calacatta: Wave+bozulma ana damar (kalınlık değişken) + gri hale + altın iz, ikincil damar ailesi, kıl damar, bulut, cila, SSS |
| `mat_bazalt(parilti)` | Alevli/fırçalı bazalt: iki ölçekli benek, kristal pırıltısı, mikro çukur; `parilti=0` koyu honlu plinth |
| `mat_siva`, `mat_ceviz` | Koyu perdah sıva duvar; ceviz panel (nesne başına desen kayması) |
| `mat_pbr_doku(renk, puruz, normal, yukseklik, olcek)` | assets/ altındaki taranmış set, kutu izdüşüm |
| `mat_led_smd(px_x, px_y, nokta, paket)` | Yakın çekim SMD: her LED'de R/G/B üçlüsü, koyu paket, kadife maske (pürüz 0.72). LED başına ≥ 8 render pikseli gerekir |
| `led_modul_pro(gen, yuk, govde, cerceve, px, takviye, takviye_renk)` | 25×25 cm modül: 3,5 mm alüminyum çerçeve, 18 mm gövde, köşe vidaları |
| `led_totem_pro(ek, modul_sapma, ek_gen, takviye_*)` | Totem: 9 mm alüminyum çerçeve, 50 mm kasa, modül ekleri, modül başına kalibrasyon farkı, pahlı ayak, vidalar, teker frenleri |
| `mat_led(..., ek, modul_sapma, ek_gen)` | Var olan LED shader'a modül eki/sapma (varsayılan kapalı) |
| `panel_duvar`, `karo_zemin` | Gerçek gölge derzli dikey paneller; her karosu ayrı nesne olan büyük format zemin |
| `isik_haric(isik, nesneler)` | Işık bağlama (kaşe/cutter): ör. LED maskesi set ışığını almasın, sıyırma ışığı plinthe düşmesin |
| `ekran_takviye(..., hacim)` | `hacim=False`: takviye pusu aydınlatmaz (ekran önünde sis perdesi olmaz) |
| `post.py --siyah "#06070C"` | En koyu noktayı seri siyahına kaldırır (siyah ezilmez) |

Ölçek notu: 1080 plakada 20 cm numune ≈ 200 px (≈ 1 px/mm). Desen frekanslarını buna göre seç:
2× kırpımda 1–4 mm gözenek 2–8 px olur. Malzemeyi önce `malzeme_test_v2.py` ile tepeden, sonra
sahnede `bolge` kırpımıyla değerlendir.

## LED ekranı gerçek gösteren ayarlar
- `mat_led(maske=...)`: 1.0 yakın çekim (SMD noktaları görünür), 0.2–0.3 orta mesafe, 0 uzak.
  Piksel/render pikseli < 2 ise maskeyi düşür (moiré).
- `dolu_oran` 0.38–0.45: gerçek modülde yayıcı küçük, arası derin siyah. 0.6+ "tel kafes" gibi durur.
- Ekran ışığı çevreye düşmüyorsa `takviye` (kameraya ve yansımaya görünmeyen, ekranla aynı boyda alan
  ışığı; renk içerikten ortalanır). Değerler W cinsindendir: 25 cm modülde 30–40 W fark edilir.
  Fotoğrafçının ekran yönündeki jelatinli softbox'ı gibidir; ekranın kendisini patlatmaz.
- Ekran içeriği emisyonu 1.5–3: AgX'te daha yükseği doygun camgöbeğini beyaza çevirir.

## Dürüstlük
- Görsel 3D görselleştirmedir; teslim notunda yazılır. Referanstan tahmin edilen ölçü/piksel aralığı
  yalnız modelleme içindir, hiçbir metne "ürün özelliği" olarak girmez.
- Doku yalnız CC0 kaynaktan (Poly Haven / ambientCG) ve `assets/README.md` lisans tablosuna yazılarak
  kullanılır; rastgele internet dokusu yok. Ağ politikası engellerse (proxy 403) aşmaya çalışma,
  v2 prosedürel malzemeleri kullan ve nedenini teslim notuna yaz.
- Üçüncü taraf logosu, gerçek kişi, telifli doku sahneye girmez.
