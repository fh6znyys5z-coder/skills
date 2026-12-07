#!/usr/bin/env python3
"""PiXeL v3.1 — gerçek medyanın işlenmesi (inceleme-4 notları 1–3).

Önce: python3 ekran_icerik.py  (ekran-sahne.png, ekran-kafe.png, ekran-showroom.png)
Çıktı: kaynak/foto/*.jpg (görsellerde kullanılan kırpımlar) + *-islenmis-tam.jpg + medya_olcum.json

Ekran montajı (sahne, kafe, showroom):
  - içerik ölçülen ekran dörtgenine perspektifle oturtulur (ekran boyutu değişmez); ön plan nesneleri maskeyle korunur
  - parlaklık: içeriğin ekran içindeki ortalama parlaklığı, orijinal ekranın ortalamasına gama ile eşitlenir (hedef ±%15)
  - fotoğrafa uyum: 1,0 px Gauss + fotoğrafın düz bir bölgesinden ölçülen gren (gürültü) kadar gürültü
  - ekran kenarında 3 px parlama, çevreye renkli ışık sızması (geniş Gauss, düşük opaklık)
Dolgu (04 totemler, 02 kürsü): bulanıklaştırma yok; bölge ekranın kendi zemin rengiyle Coons yüzeyi (kenarlardan
  degrade) ile doldurulur, 6 px yumuşak kenar + gren.
"""
import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BURADA = Path(__file__).resolve().parent
CIKTI = BURADA / "foto"
MEDYA = Path("/home/user/skills/ajans-hafiza/markalar/pixel/medya")
FOTO, VIDEO = MEDYA / "foto", MEDYA / "video"
CIKTI.mkdir(exist_ok=True)
OLCUM = {}
RNG = np.random.default_rng(38)


# ---------------- yardımcılar ----------------
def kare_cikar(video, saniye, hedef):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{saniye}", "-i", str(video),
                    "-frames:v", "1", str(hedef)], check=True)
    return Image.open(hedef).convert("RGB")


def perspektif_katsayi(hedef_dortgen, kaynak_w, kaynak_h):
    src = [(0, 0), (kaynak_w, 0), (kaynak_w, kaynak_h), (0, kaynak_h)]
    A, b = [], []
    for (x, y), (u, v) in zip(hedef_dortgen, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); b.append(v)
    return np.linalg.solve(np.array(A, float), np.array(b, float)).tolist()


def dortgen_maske(size, dortgen, ss=4):
    W, H = size
    m = Image.new("L", (W * ss, H * ss), 0)
    ImageDraw.Draw(m).polygon([(x * ss, y * ss) for x, y in dortgen], fill=255)
    return m.resize((W, H), Image.LANCZOS)


def gren_olc(foto, kutu):
    """Düz bir bölgede yüksek frekans std (fotoğrafın greni)."""
    p = foto.crop(kutu).convert("L")
    a = np.asarray(p, float)
    b = np.asarray(p.filter(ImageFilter.GaussianBlur(1.5)), float)
    return float((a - b).std())


def lum(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def ekran_degistir(ad, foto, dortgen, icerik_png, on_plan_maske=None, gren_kutu=None, sizma=0.12, sizma_r=60):
    orj = np.asarray(foto, float)
    ic = Image.open(icerik_png).convert("RGB")
    ss = 2
    buyuk = (foto.width * ss, foto.height * ss)
    k2 = perspektif_katsayi([(x * ss, y * ss) for x, y in dortgen], *ic.size)
    carp = ic.transform(buyuk, Image.PERSPECTIVE, k2, Image.BICUBIC).resize(foto.size, Image.LANCZOS)
    carp = carp.filter(ImageFilter.GaussianBlur(1.0))           # fotoğraf keskinliğine uyum
    m = np.asarray(dortgen_maske(foto.size, dortgen), float) / 255
    if on_plan_maske is not None:
        m = m * (1 - np.asarray(on_plan_maske, float) / 255)
    c = np.asarray(carp, float)
    # parlaklık eşleme (gama): ekran pikselleri (m > .9) üzerinde ortalama
    sec = m > 0.9
    hedef = lum(orj)[sec].mean()
    lo, hi = 0.5, 2.5
    for _ in range(40):
        g = (lo + hi) / 2
        ort = lum(255 * (c / 255) ** (1 / g))[sec].mean()
        lo, hi = (g, hi) if ort < hedef else (lo, g)
    c = 255 * (c / 255) ** (1 / g)
    yeni = lum(c)[sec].mean()
    # gren
    sigma = gren_olc(foto, gren_kutu) if gren_kutu else 2.0
    gurultu = RNG.normal(0, sigma, c.shape[:2])[..., None] + RNG.normal(0, sigma * .35, c.shape)
    c = np.clip(c + gurultu, 0, 255)
    out = orj * (1 - m[..., None]) + c * m[..., None]
    # parlama + ışık sızması (yalnız ekran dışına, ekranla aynı renkte)
    isik = Image.fromarray((c * m[..., None]).astype("uint8"))
    parlama = np.asarray(isik.filter(ImageFilter.GaussianBlur(3)), float) / 255
    sizinti = np.asarray(isik.filter(ImageFilter.GaussianBlur(sizma_r)), float) / 255
    ek = np.clip(parlama * 0.55 + sizinti * sizma, 0, 1) * (1 - m[..., None])
    o = out / 255
    out = 1 - (1 - o) * (1 - ek)                                  # screen karışımı
    OLCUM[ad] = dict(gama=round(g, 3), orijinal_ekran_parlaklik=round(hedef, 1), yeni_ekran_parlaklik=round(yeni, 1),
                     fark_yuzde=round(100 * (yeni - hedef) / hedef, 1), gren_sigma=round(sigma, 2),
                     sizma_opaklik=sizma, sizma_yaricap=sizma_r)
    return Image.fromarray((out * 255).clip(0, 255).astype("uint8"))


def dolgu(foto, kutu, yumusak=6, gren=1.6, dikey=False):
    """Kutuyu kenarlarındaki renklerden Coons yüzeyiyle doldurur (düz/degrade ekran zemini)."""
    a = np.asarray(foto, float).copy()
    x0, y0, x1, y1 = kutu
    w, h = x1 - x0, y1 - y0

    def yumusat(v, n=41):
        n = min(n, len(v) // 2 * 2 - 1)
        k = np.ones(n) / n
        return np.stack([np.convolve(np.pad(v[:, i], n // 2, mode="edge"), k, "valid") for i in range(3)], 1)
    # kenar profilleri birkaç piksel kalınlıkta ortalanır ve kenar boyunca güçlü yumuşatılır (dokulu zeminde çizgi olmasın)
    ust = yumusat(a[y0 - 7:y0 - 1, x0:x1].mean(0))
    alt = yumusat(a[y1 + 1:y1 + 7, x0:x1].mean(0))
    sol = yumusat(a[y0:y1, x0 - 7:x0 - 1].mean(1))
    sag = yumusat(a[y0:y1, x1 + 1:x1 + 7].mean(1))
    t = np.linspace(0, 1, h)[:, None, None]
    u = np.linspace(0, 1, w)[None, :, None]
    V = ust[None] * (1 - t) + alt[None] * t
    Hh = sol[:, None] * (1 - u) + sag[:, None] * u
    c00, c10, c01, c11 = (ust[0] + sol[0]) / 2, (ust[-1] + sag[0]) / 2, (alt[0] + sol[-1]) / 2, (alt[-1] + sag[-1]) / 2
    B = (c00 * (1 - u) * (1 - t) + c10 * u * (1 - t) + c01 * (1 - u) * t + c11 * u * t)
    # dikey=True: yalnız üst/alt kenardan degrade (yanlardaki koyu çerçeve örneklenmesin)
    yuzey = np.clip(V if dikey else V + Hh - B, 0, 255)
    yuzey = yuzey + RNG.normal(0, gren, yuzey.shape[:2])[..., None]
    dolu = a.copy()
    dolu[y0:y1, x0:x1] = yuzey
    m = Image.new("L", foto.size, 0)
    ImageDraw.Draw(m).rectangle((x0 + yumusak // 2, y0 + yumusak // 2, x1 - yumusak // 2, y1 - yumusak // 2), fill=255)
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(yumusak / 2)), float)[..., None] / 255
    return Image.fromarray((a * (1 - m) + dolu * m).clip(0, 255).astype("uint8"))


def cokgen_bulanik(foto, nokta, yaricap=20):
    m = Image.new("L", foto.size, 0)
    ImageDraw.Draw(m).polygon(nokta, fill=255)
    a = np.asarray(foto, float)
    mm = np.asarray(m, float) / 255
    ort = (a * mm[..., None]).sum((0, 1)) / mm.sum()
    dolu = a * mm[..., None] + ort * (1 - mm[..., None])
    bul = Image.fromarray(dolu.astype("uint8")).filter(ImageFilter.GaussianBlur(yaricap))
    return Image.composite(bul, foto, m.filter(ImageFilter.GaussianBlur(1)))


def bolge_bulanik(foto, kutu, yaricap=20, yumusak=3):
    x0, y0, x1, y1 = kutu
    pad = yaricap * 3
    bx = (max(0, x0 - pad), max(0, y0 - pad), min(foto.width, x1 + pad), min(foto.height, y1 + pad))
    parca = foto.crop(bx).filter(ImageFilter.GaussianBlur(yaricap))
    m = Image.new("L", foto.size, 0)
    ImageDraw.Draw(m).rectangle(kutu, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(yumusak))
    tam = foto.copy()
    tam.paste(parca, bx[:2])
    return Image.composite(tam, foto, m)


def kaydet(im, ad, kutu=None):
    if kutu:
        im = im.crop(kutu)
    yol = CIKTI / ad
    im.save(yol, quality=93)
    print(yol, im.size)
    return yol


# ---------------- 02 · sahne (etkinlik kiralama) ----------------
def sahne():
    foto = Image.open(FOTO / "sahne-led-duvar.jpg").convert("RGB")
    # Kürsü önündeki HZPC logosu ve tarih: kürsü panelinin kendi mavi zeminiyle dolgu
    foto = dolgu(foto, (1008, 752, 1054, 826), yumusak=4)
    dortgen = [(1065, 584), (1648, 548), (1647, 850), (1065, 823)]
    a = np.asarray(foto, int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mavilik = np.clip((b - np.maximum(r, g) - 25) / 45.0, 0, 1)
    onp = (1 - mavilik) * 255
    onp[:790, :] = 0
    on_plan = Image.fromarray(onp.astype("uint8")).filter(ImageFilter.GaussianBlur(0.8))
    foto = ekran_degistir("02-sahne", foto, dortgen, CIKTI / "ekran-sahne.png", on_plan,
                          gren_kutu=(1700, 620, 1780, 720), sizma=0.10, sizma_r=70)
    foto.save(CIKTI / "sahne-islenmis-tam.jpg", quality=93)
    # Kırpım: ekran ortada, üstte tavan ışıkları, altta ilk masa sıraları; x≈650'deki kişi kadraj dışında
    return kaydet(foto, "02-sahne.jpg", (985, 300, 1735, 1180))


# ---------------- 03 · kafe (işletmelere satış) ----------------
def kafe():
    foto = kare_cikar(VIDEO / "img-1435.mov", 8.75, CIKTI / "kafe-kare-8.75s.png")
    dortgen = [(99, 868), (833, 835), (836, 1351), (107, 1273)]
    a = np.asarray(foto, float)
    # Maç yayınının yeşil yansımasını nötrle: ekranın altındaki masa/zemin/sandalye bölgesinde yeşilin
    # kırmızı-mavi ortalamasını aşan kısmı %60 azaltılır (yaklaşık −%20 yeşil), yumuşak geçişli maske
    m = Image.new("L", foto.size, 0)
    ImageDraw.Draw(m).polygon([(0, 1250), (1080, 1250), (1080, 1920), (0, 1920)], fill=255)
    ekr = dortgen_maske(foto.size, dortgen)
    mm = (np.asarray(m.filter(ImageFilter.GaussianBlur(40)), float) / 255) * (1 - np.asarray(ekr, float) / 255)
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
    foto = ekran_degistir("03-kafe", foto, dortgen, CIKTI / "ekran-kafe.png", on_plan,
                          gren_kutu=(880, 1000, 960, 1100), sizma=0.16, sizma_r=70)
    foto.save(CIKTI / "kafe-islenmis-tam.jpg", quality=93)
    return kaydet(foto, "03-kafe.jpg", (20, 620, 1060, 1600))


# ---------------- 01 · müşterinin kendi ekranı (ekranda reklam) ----------------
def tanitim():
    foto = kare_cikar(VIDEO / "pixel-tanitim.mov", 25.0, CIKTI / "tanitim-kare-25.0s.png")
    return kaydet(foto, "01-tanitim.jpg", (100, 352, 620, 904))


# ---------------- 04 · totemler (2'li) ----------------
def totemler():
    yollar = []
    isler = [
        ("totem-hosgeldiniz.jpg", (349, 380, 739, 1300),
         # HZPC logosu (gök zemin); etkinlik adı + tarih/yer satırları (tarla görüntüsü üstü)
         [(468, 556, 622, 644), (438, 838, 652, 962)]),
        ("totem-kapi-kamera.jpg", (1030, 340, 1420, 1260),
         # HZPC logosu + "Tohumculuk A.Ş."; etkinlik adı; tarih/gün/otel/şehir; duvardaki küçük ekran
         [(1140, 462, 1292, 582, 'dikey'), (1140, 656, 1292, 712, 'dikey'), (1140, 726, 1292, 830, 'dikey'), (1058, 428, 1114, 562)]),
    ]
    for i, (ad, kutu, bolgeler) in enumerate(isler, 1):
        foto = Image.open(FOTO / ad).convert("RGB")
        for b in bolgeler:
            dikey = len(b) == 5
            foto = dolgu(foto, b[:4], dikey=dikey)
        yollar.append(kaydet(foto, f"04-totem-{i}.jpg", kutu))
    return yollar


# ---------------- 05 · showroom ----------------
def showroom():
    foto = kare_cikar(VIDEO / "video-1.mp4", 4.5, CIKTI / "showroom-kare-4.5s.png")
    dortgen = [(145, 579), (974, 590), (960, 1062), (163, 1106)]
    a = np.asarray(foto, float)
    L = a.mean(axis=2)
    H, W = L.shape
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon([(341, 988), (560, 981), (563, 973), (646, 975), (650, 981), (692, 984), (697, 983),
                               (742, 1030), (800, 1090), (880, 1160), (880, 1300), (355, 1300), (346, 1120)], fill=255)
    cekirdek = np.asarray(m.filter(ImageFilter.MinFilter(13)), float) > 0
    bant = np.asarray(m.filter(ImageFilter.MaxFilter(45)), float) > 0
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    renk_on = ((r - b > 40) & (r > 100) & (r > g)) | (L < 60)
    on = (cekirdek | (bant & renk_on)).astype(float) * 255
    sandalye = np.zeros_like(on)
    sandalye[995:1200, 100:345] = (L[995:1200, 100:345] < 60) * 255.0
    on = np.maximum(on, sandalye)
    on_plan = Image.fromarray(on.astype("uint8")).filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    foto = ekran_degistir("05-showroom", foto, dortgen, CIKTI / "ekran-showroom.png", on_plan,
                          gren_kutu=(20, 640, 120, 760), sizma=0.14, sizma_r=60)
    foto = cokgen_bulanik(foto, [(566, 980), (640, 1004), (606, 1112), (530, 1088)], yaricap=20)
    foto = bolge_bulanik(foto, (643, 1060, 684, 1106))
    foto = bolge_bulanik(foto, (572, 1102, 613, 1150))
    foto.save(CIKTI / "showroom-islenmis-tam.jpg", quality=93)
    return kaydet(foto, "05-showroom.jpg", (70, 420, 1010, 1720))


if __name__ == "__main__":
    import sys
    secim = sys.argv[1:] or ["tanitim", "sahne", "kafe", "totemler", "showroom"]
    for s in secim:
        globals()[s]()
    yol = CIKTI / "medya_olcum.json"
    eski = json.loads(yol.read_text()) if yol.exists() else {}
    eski.update(OLCUM)
    yol.write_text(json.dumps(eski, ensure_ascii=False, indent=1))
    print(json.dumps(OLCUM, ensure_ascii=False))
