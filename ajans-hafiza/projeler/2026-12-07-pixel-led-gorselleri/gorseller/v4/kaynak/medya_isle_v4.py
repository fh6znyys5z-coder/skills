#!/usr/bin/env python3
"""PiXeL v4 — medya işleme (karar.md §5.2, §6).

- 03 kafe: gama yerine omuzlu ton eğrisi (highlight roll-off, omuz 0,8) + hafif bloom. Hedef: orijinal ekranın −%10'u,
  kabul ±%15. TEK DENEME: kazanç, ortalama hedefi tutacak şekilde ikiye bölmeyle bulunur (bir parametre seti, yeniden deneme yok).
- 04 totem: yalnız HZPC logosu dolgu ile temizlenir (K9). "HOŞ GELDİNİZ" ve diğer yazılar dokunulmaz.
- 01, 02, 05: v3.1 dosyaları birebir (01 montajsız; 02 ve 05 v3.1 montajı, fark %0).
- Kahraman kırpımlar 1080×710 (karar §5.1). Ölçek ve kaynak pencereleri medya_olcum.json'a yazılır.
Yardımcılar (perspektif, maske, gren, dolgu) v3.1 medya_isle.py'den (aynı klasöre kopyalandı) alınır.
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import medya_isle as M

BURADA = Path(__file__).resolve().parent
FOTO = BURADA / "foto"
OLCUM = {}
RNG = np.random.default_rng(38)
W, H = 1080, 710


def omuz(y, s=0.8):
    """Vurguları koruyan omuzlu eğri: s'ye kadar doğrusal, sonrası üstel yumuşak doyma (1'e asimptot)."""
    ust = s + (1 - s) * (1 - np.exp(-(y - s) / (1 - s)))
    return np.where(y <= s, y, ust)


def ekran_degistir_ton(ad, foto, dortgen, icerik_png, on_plan_maske, gren_kutu, sizma, sizma_r,
                       hedef_oran=0.90, bloom_r=15, bloom_op=0.10):
    orj = np.asarray(foto, float)
    ic = Image.open(icerik_png).convert("RGB")
    ss = 2
    buyuk = (foto.width * ss, foto.height * ss)
    k2 = M.perspektif_katsayi([(x * ss, y * ss) for x, y in dortgen], *ic.size)
    carp = ic.transform(buyuk, Image.PERSPECTIVE, k2, Image.BICUBIC).resize(foto.size, Image.LANCZOS)
    carp = carp.filter(ImageFilter.GaussianBlur(1.0))
    m = np.asarray(M.dortgen_maske(foto.size, dortgen), float) / 255
    m = m * (1 - np.asarray(on_plan_maske, float) / 255)
    c0 = np.asarray(carp, float) / 255
    sec = m > 0.9
    orijinal = M.lum(orj)[sec].mean()
    hedef = orijinal * hedef_oran
    # bloom: içeriğin kendi ışığı, ekran içinde screen karışımı
    bl = np.asarray(Image.fromarray((c0 * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(bloom_r)), float) / 255

    def isle(k):
        c = omuz(c0 * k, 0.8)
        b = omuz(bl * k, 0.8) * bloom_op
        return 1 - (1 - c) * (1 - b)
    lo, hi = 1.0, 4.0
    for _ in range(40):
        k = (lo + hi) / 2
        ort = M.lum(255 * isle(k))[sec].mean()
        lo, hi = (k, hi) if ort < hedef else (lo, k)
    c = 255 * isle(k)
    yeni = M.lum(c)[sec].mean()
    sigma = M.gren_olc(foto, gren_kutu)
    gurultu = RNG.normal(0, sigma, c.shape[:2])[..., None] + RNG.normal(0, sigma * .35, c.shape)
    c = np.clip(c + gurultu, 0, 255)
    out = orj * (1 - m[..., None]) + c * m[..., None]
    isik = Image.fromarray((c * m[..., None]).astype("uint8"))
    parlama = np.asarray(isik.filter(ImageFilter.GaussianBlur(3)), float) / 255      # kenar parlaması ~3 px
    sizinti = np.asarray(isik.filter(ImageFilter.GaussianBlur(sizma_r)), float) / 255
    ek = np.clip(parlama * 0.55 + sizinti * sizma, 0, 1) * (1 - m[..., None])
    o = out / 255
    out = 1 - (1 - o) * (1 - ek)
    fark = 100 * (yeni - orijinal) / orijinal
    OLCUM[ad] = dict(yontem="omuzlu ton egrisi (omuz 0.8) + bloom", kazanc=round(k, 3), omuz=0.8,
                     bloom_yaricap=bloom_r, bloom_opaklik=bloom_op, orijinal_ekran_parlaklik=round(orijinal, 1),
                     hedef_parlaklik=round(hedef, 1), yeni_ekran_parlaklik=round(yeni, 1), fark_yuzde=round(fark, 1),
                     kabul="±15", hedef_yuzde=-10, sonuc="KARSILANDI" if abs(fark) <= 15 else "KARSILANMADI",
                     deneme_sayisi=1, gren_sigma=round(sigma, 2), sizma_opaklik=sizma, sizma_yaricap=sizma_r,
                     beyaz_kirpilma_yuzde=round(100 * float((c[sec].min(axis=1) >= 250).mean()), 1))
    return Image.fromarray((out * 255).clip(0, 255).astype("uint8"))


def kafe():
    foto = Image.open(FOTO / "kafe-kare-8.75s.png").convert("RGB")
    dortgen = [(99, 868), (833, 835), (836, 1351), (107, 1273)]
    a = np.asarray(foto, float)
    # v3.1 ile aynı yeşil yansıma nötrleme
    mk = Image.new("L", foto.size, 0)
    ImageDraw.Draw(mk).polygon([(0, 1250), (1080, 1250), (1080, 1920), (0, 1920)], fill=255)
    ekr = M.dortgen_maske(foto.size, dortgen)
    mm = (np.asarray(mk.filter(ImageFilter.GaussianBlur(40)), float) / 255) * (1 - np.asarray(ekr, float) / 255)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    fazla = np.clip(g - (r + b) / 2, 0, None)
    a[..., 1] = g - fazla * 0.6 * mm
    foto = Image.fromarray(a.clip(0, 255).astype("uint8"))
    on = np.zeros(foto.size[::-1], float)
    L = a.mean(axis=2)
    bolge = np.zeros_like(on, bool)
    bolge[1340:1360, 600:840] = True
    on[bolge & (L < 95)] = 255
    on_plan = Image.fromarray(on.astype("uint8")).filter(ImageFilter.GaussianBlur(1))
    foto = ekran_degistir_ton("03-kafe", foto, dortgen, FOTO / "ekran-kafe.png", on_plan,
                              gren_kutu=(880, 1000, 960, 1100), sizma=0.16, sizma_r=70)
    foto.save(FOTO / "kafe-islenmis-tam.jpg", quality=95)
    return foto


def totem():
    foto = Image.open(M.FOTO / "totem-hosgeldiniz.jpg").convert("RGB")
    foto = M.dolgu(foto, (468, 556, 622, 644))      # HZPC logosu (K9)
    foto = M.dolgu(foto, (438, 838, 652, 962))      # müdür inceleme-6: üçüncü taraf etkinlik adı + tarih/yer (K9 güncellendi)
    foto.save(FOTO / "totem-hosgeldiniz-logosuz.jpg", quality=95)
    return foto


def kirp(ad, kaynak, x0, y0, w, cikti, dikis=()):
    """Kaynak penceresini (x0,y0,w,w*710/1080) 1080×710'a ölçekler; ölçek = 1080/w."""
    im = Image.open(kaynak).convert("RGB") if not isinstance(kaynak, Image.Image) else kaynak
    h = w * H / W
    kutu = (x0, y0, x0 + w, y0 + h)
    assert kutu[2] <= im.width + .5 and kutu[3] <= im.height + .5 and x0 >= 0 and y0 >= 0, (ad, kutu, im.size)
    out = im.resize((W, H), Image.LANCZOS, box=kutu)
    s = W / w
    if s > 1.01:  # büyütmede hafif keskinleştirme (yarıçap ≤ 1 px) + gren eşleme
        out = out.filter(ImageFilter.UnsharpMask(radius=1, percent=60, threshold=2))
        g = RNG.normal(0, 2.2, (H, W))[..., None]
        out = Image.fromarray(np.clip(np.asarray(out, float) + g, 0, 255).astype("uint8"))
    if dikis:   # 01: müşteri slaytındaki net görüntü / bulanık yan dolgu dikişi (çıktı x) yerel yumuşatılır
        bl = out.filter(ImageFilter.GaussianBlur(16))
        x = np.arange(W)[None, :]
        mk = np.zeros((H, W))
        for dx in dikis:
            mk = np.maximum(mk, np.clip(1 - np.abs(x - dx) / 46, 0, 1) ** 0.7 * np.ones((H, 1)))
        out = Image.composite(bl, out, Image.fromarray((mk * 255).astype("uint8")))
    out.save(FOTO / cikti, quality=95)
    OLCUM.setdefault("kirpim", {})[ad] = dict(kaynak=Path(kaynak).name if not isinstance(kaynak, Image.Image) else "bellek",
                                               pencere=[round(v, 1) for v in kutu], olcek=round(s, 3))
    print(cikti, round(s, 3))


if __name__ == "__main__":
    import sys
    yap = sys.argv[1:] or ["kafe", "totem", "kirp"]
    if "kafe" in yap:
        kafe()
    if "totem" in yap:
        totem()
    if "kirp" in yap:
        kirp("01", FOTO / "tanitim-kare-25.0s.png", 0, 380, 720, "v4-01.jpg", dikis=(150,))              # 1,5× (müdür inceleme-6: 360→380, etiket ile ekrandaki IG satırı ayrıldı)
        kirp("02", FOTO / "sahne-islenmis-tam.jpg", 390, 100, 1600, "v4-02.jpg")           # 0,675×
        kirp("03", FOTO / "kafe-islenmis-tam.jpg", 0, 720, 1080, "v4-03.jpg")              # 1,0× (müdür inceleme-6: 740→720, plaka ekran köşesine değmesin)
        kirp("04", FOTO / "totem-hosgeldiniz-logosuz.jpg", 0, 380, 964, "v4-04.jpg")       # 1,12×
        kirp("05", FOTO / "showroom-islenmis-tam.jpg", 0, 590, 1080, "v4-05.jpg")          # 1,0× (müdür inceleme-6: 500→590, plaka ve etiket çakışması)
    yol = FOTO / "medya_olcum.json"
    eski = json.loads((Path(str(BURADA).replace("/v4/", "/v3.1/")) / "foto/medya_olcum.json").read_text())
    eski.pop("03-kafe", None)
    eski["03-kafe-v3.1-arsiv"] = {"fark_yuzde": -21.8, "yontem": "gama 2.5 (reddedildi)"}
    if yol.exists():
        eski.update(json.loads(yol.read_text()))
    eski.update(OLCUM)
    yol.write_text(json.dumps(eski, ensure_ascii=False, indent=1))
    print(json.dumps(OLCUM, ensure_ascii=False, indent=1))
