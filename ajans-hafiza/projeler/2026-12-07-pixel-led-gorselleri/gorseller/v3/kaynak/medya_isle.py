#!/usr/bin/env python3
"""PiXeL v3 — gerçek medyanın işlenmesi (kare çıkarma, ekran içeriği değiştirme, bulanıklaştırma, kırpma).

Girdi : ajans-hafiza/markalar/pixel/medya/{foto,video}/
Çıktı : kaynak/foto/*.jpg (görsellerde kullanılan işlenmiş kırpımlar)
Önce  : python3 ekran_icerik.py  (ekran-sahne.png, ekran-kafe.png)

Kurallar (plan-v3): renk filtresi yok; ekranın boyutu/perspektifi değiştirilmez (yeni içerik ölçülen ekran
dörtgenine perspektifle oturtulur); üçüncü taraf logo/yazı/tarih-yer ≥ 20 px Gauss ile bulanık; kişiler kırpılır
veya bulanık; kaynak en fazla 1,2× büyütülür (kırpımlar burada büyütülmez, HTML'de ölçek kontrol edilir).
"""
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BURADA = Path(__file__).resolve().parent
CIKTI = BURADA / "foto"
MEDYA = Path("/home/user/skills/ajans-hafiza/markalar/pixel/medya")
FOTO, VIDEO = MEDYA / "foto", MEDYA / "video"
CIKTI.mkdir(exist_ok=True)


# ---------------- yardımcılar ----------------
def kare_cikar(video, saniye, hedef):
    """ffmpeg ile tam çözünürlükte tek kare (dönüş üst verisi otomatik uygulanır)."""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{saniye}", "-i", str(video),
                    "-frames:v", "1", str(hedef)], check=True)
    return Image.open(hedef).convert("RGB")


def perspektif_katsayi(hedef_dortgen, kaynak_w, kaynak_h):
    """Çıktıdaki dörtgen -> kaynak dikdörtgen eşlemesi (PIL PERSPECTIVE verisi)."""
    src = [(0, 0), (kaynak_w, 0), (kaynak_w, kaynak_h), (0, kaynak_h)]
    A, b = [], []
    for (x, y), (u, v) in zip(hedef_dortgen, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); b.append(v)
    return np.linalg.solve(np.array(A, float), np.array(b, float)).tolist()


def dortgen_maske(size, dortgen, ss=4, daralt=0.0):
    """Kenarı yumuşatılmış (süper örneklemeli) dörtgen maskesi."""
    W, H = size
    m = Image.new("L", (W * ss, H * ss), 0)
    ImageDraw.Draw(m).polygon([(x * ss, y * ss) for x, y in dortgen], fill=255)
    m = m.resize((W, H), Image.LANCZOS)
    if daralt:
        m = m.filter(ImageFilter.GaussianBlur(daralt))
    return m


def ekran_degistir(foto, dortgen, icerik_png, on_plan_maske=None, parlaklik=1.0, isik=0.35):
    """Ekran içeriğini perspektife uygun değiştirir. on_plan_maske: 255 = ekranın önündeki nesne (korunur)."""
    ic = Image.open(icerik_png).convert("RGB")
    k = perspektif_katsayi(dortgen, *ic.size)
    # süper örnekleme ile çarpıt (LED içeriği keskin ama aşırı keskin değil)
    ss = 2
    buyuk = foto.resize((foto.width * ss, foto.height * ss))
    dort2 = [(x * ss, y * ss) for x, y in dortgen]
    k2 = perspektif_katsayi(dort2, *ic.size)
    carp = ic.transform(buyuk.size, Image.PERSPECTIVE, k2, Image.BICUBIC).resize(foto.size, Image.LANCZOS)
    carp = carp.filter(ImageFilter.GaussianBlur(0.5))
    if parlaklik != 1.0:
        carp = Image.fromarray(np.clip(np.asarray(carp, float) * parlaklik, 0, 255).astype("uint8"))
    m = np.asarray(dortgen_maske(foto.size, dortgen), float) / 255
    if on_plan_maske is not None:
        m = m * (1 - np.asarray(on_plan_maske, float) / 255)
    a = np.asarray(foto, float)
    c = np.asarray(carp, float)
    # LED ışığı: yanık karelerin hafif hâlesi (yalnızca ekran içinde, ekranın kendi ışığı)
    hale = np.asarray(carp.filter(ImageFilter.GaussianBlur(4)), float)
    c = np.clip(c + hale * isik * 0.5, 0, 255)
    out = a * (1 - m[..., None]) + c * m[..., None]
    return Image.fromarray(out.astype("uint8"))


def bolge_bulanik(foto, kutu, yaricap=22, yumusak=6, elips=False):
    """kutu=(x0,y0,x1,y1) içini Gauss (yaricap px) ile bulanıklaştırır; kenar yumuşak geçişli."""
    x0, y0, x1, y1 = kutu
    pad = yaricap * 3
    bx = (max(0, x0 - pad), max(0, y0 - pad), min(foto.width, x1 + pad), min(foto.height, y1 + pad))
    parca = foto.crop(bx).filter(ImageFilter.GaussianBlur(yaricap))
    m = Image.new("L", foto.size, 0)
    d = ImageDraw.Draw(m)
    (d.ellipse if elips else d.rectangle)(kutu, fill=255)
    if yumusak:
        m = m.filter(ImageFilter.GaussianBlur(yumusak))
    tam = foto.copy()
    tam.paste(parca, bx[:2])
    return Image.composite(tam, foto, m)


def cokgen_bulanik(foto, nokta, yaricap=20):
    """Çokgenin içini, yalnız çokgen içindeki piksellerin ortalamasına yakın tonla bulanıklaştırır
    (komşu ekran ışığı taşmasın diye: dış alan önce çokgen ortalamasıyla doldurulur)."""
    m = Image.new("L", foto.size, 0)
    ImageDraw.Draw(m).polygon(nokta, fill=255)
    a = np.asarray(foto, float)
    mm = np.asarray(m, float) / 255
    ort = (a * mm[..., None]).sum((0, 1)) / mm.sum()
    dolu = a * mm[..., None] + ort * (1 - mm[..., None])
    bul = Image.fromarray(dolu.astype("uint8")).filter(ImageFilter.GaussianBlur(yaricap))
    return Image.composite(bul, foto, m.filter(ImageFilter.GaussianBlur(1)))


def kaydet(im, ad, kutu=None):
    if kutu:
        im = im.crop(kutu)
    yol = CIKTI / ad
    im.save(yol, quality=93)
    print(yol, im.size)
    return yol


# ---------------- 01 · sahne LED duvarı ----------------
def sahne():
    foto = Image.open(FOTO / "sahne-led-duvar.jpg").convert("RGB")
    # Ekran dörtgeni (piksel ölçümü: mavi alan sınırları; alt kenar sol/sağ yükseklik oranı ve
    # üst kenarın kaçış noktası ile tutarlı): TL, TR, BR, BL
    dortgen = [(1065, 584), (1648, 548), (1647, 850), (1065, 823)]
    a = np.asarray(foto, int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    # ekran pikseli = belirgin mavi; ekranın önündeki sandalye/şişe/masa mavi değil -> korunur
    mavilik = np.clip((b - np.maximum(r, g) - 25) / 45.0, 0, 1)
    on_plan = Image.fromarray(((1 - mavilik) * 255).astype("uint8"))
    # yalnızca ekranın alt bandında (y > 790) ön plan var; üst kısım tamamen ekran
    onp = np.asarray(on_plan, float)
    onp[:790, :] = 0
    on_plan = Image.fromarray(onp.astype("uint8")).filter(ImageFilter.GaussianBlur(0.8))
    foto = ekran_degistir(foto, dortgen, CIKTI / "ekran-sahne.png", on_plan, parlaklik=1.0, isik=0.45)
    # Kürsü önündeki HZPC logosu ve tarih: ≥ 20 px Gauss
    foto = bolge_bulanik(foto, (1005, 747, 1057, 828), yaricap=22, yumusak=2)
    foto.save(CIKTI / "sahne-islenmis-tam.jpg", quality=93)
    # Kırpım: tavan büyük ölçüde dışarıda, solda x≈650'deki kişi silüeti kadraj dışında (x0 = 760)
    return kaydet(foto, "01-sahne.jpg", (760, 400, 2016, 1060))


# ---------------- 02 · kafe (img-1435.mov) ----------------
def kafe():
    foto = kare_cikar(VIDEO / "img-1435.mov", 8.75, CIKTI / "kafe-kare-8.75s.png")
    dortgen = [(99, 868), (833, 835), (836, 1351), (107, 1273)]
    a = np.asarray(foto, int)
    # ön plan: ekranın sağ alt köşesine değen masa tablası (koyu) — ölçülen bölgede korunur
    on = np.zeros(foto.size[::-1], float)
    lum = a.mean(axis=2)
    bolge = np.zeros_like(on, bool)
    bolge[1340:1360, 600:840] = True
    on[bolge & (lum < 95)] = 255
    on_plan = Image.fromarray(on.astype("uint8")).filter(ImageFilter.GaussianBlur(1))
    foto = ekran_degistir(foto, dortgen, CIKTI / "ekran-kafe.png", on_plan, parlaklik=1.0, isik=0.45)
    foto.save(CIKTI / "kafe-islenmis-tam.jpg", quality=93)
    return kaydet(foto, "02-kafe.jpg", (20, 620, 1060, 1600))


# ---------------- 03 · müşterinin kendi ekranı (pixel-tanitim.mov) ----------------
def tanitim():
    foto = kare_cikar(VIDEO / "pixel-tanitim.mov", 25.0, CIKTI / "tanitim-kare-25.0s.png")
    # müşterinin slayt çerçevesi (logo, 07/07, alt yazı) dışarıda: yalnız iç çekim alanı x 100–620
    return kaydet(foto, "03-tanitim.jpg", (100, 352, 620, 904))


# ---------------- 04 · totemler ----------------
def totemler():
    yollar = []
    # (dosya, kırpım [totem ortalı], bulanık bölgeler)
    isler = [
        ("totem-hosgeldiniz.jpg", (374, 380, 714, 1300),
         # HZPC logosu; alt satırlar: etkinlik adı + tarih/yer
         [(470, 560, 620, 640), (440, 840, 650, 960)]),
        ("totem-kapi-kamera.jpg", (1055, 340, 1395, 1260),
         # HZPC logosu + "Tohumculuk A.Ş."; etkinlik adı; tarih/gün/otel/şehir satırları; duvardaki küçük ekran
         [(1150, 470, 1300, 590), (1150, 655, 1300, 705), (1150, 712, 1305, 835), (1060, 430, 1112, 560)]),
        ("totem-kirmizi-fuaye.jpg", (700, 290, 1030, 1210),
         # ürün kartı (ambalaj) + ürün adı (üçüncü taraf çeşit/marka); sağ kenardaki kişi şeridi
         [(790, 600, 975, 1100), (1012, 330, 1030, 1250)]),
    ]
    for i, (ad, kutu, bulaniklar) in enumerate(isler, 1):
        foto = Image.open(FOTO / ad).convert("RGB")
        for b in bulaniklar:
            foto = bolge_bulanik(foto, b, yaricap=22, yumusak=5)
        yollar.append(kaydet(foto, f"04-totem-{i}.jpg", kutu))
    return yollar


# ---------------- 05 · showroom (video-1.mp4) ----------------
def showroom():
    foto = kare_cikar(VIDEO / "video-1.mp4", 4.5, CIKTI / "showroom-kare-4.5s.png")
    # Ekran dörtgeni (köşe büyütmeleriyle ölçüldü; kamera hafif aşağı baktığı için dikeyler aşağıda daralıyor)
    dortgen = [(145, 579), (974, 590), (960, 1062), (163, 1106)]
    a = np.asarray(foto, float)
    lum = a.mean(axis=2)
    H, W = lum.shape
    # Ön plan (korunur): masa + üstündeki eşyalar + sandalyeler.
    # Elle çizilmiş masa çokgeni; çekirdeği (6 px içeri) her zaman ön plan, kenar bandında (±22 px) renk kuralı:
    # ahşap/krem (r-b>40, r>g) ya da koyu (lum<60) = ön plan, ekranın camgöbeği/beyaz pikselleri = ekran.
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon([(341, 988), (560, 981), (563, 973), (646, 975), (650, 981), (692, 984), (697, 983),
                               (742, 1030), (800, 1090), (880, 1160), (880, 1300), (355, 1300), (346, 1120)], fill=255)
    cekirdek = np.asarray(m.filter(ImageFilter.MinFilter(13)), float) > 0
    bant = np.asarray(m.filter(ImageFilter.MaxFilter(45)), float) > 0
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    renk_on = ((r - b > 40) & (r > 100) & (r > g)) | (lum < 60)
    on = (cekirdek | (bant & renk_on)).astype(float) * 255
    sandalye = np.zeros_like(on)
    sandalye[995:1200, 100:345] = (lum[995:1200, 100:345] < 60) * 255.0
    on = np.maximum(on, sandalye)
    on_plan = Image.fromarray(on.astype("uint8")).filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    foto = ekran_degistir(foto, dortgen, CIKTI / "ekran-showroom.png", on_plan, isik=0.45)
    # laptop ekranı (kapak içi, çokgen), su şişesi etiketi, karton bardak yazısı: ≥ 20 px Gauss
    foto = cokgen_bulanik(foto, [(566, 980), (640, 1004), (606, 1112), (530, 1088)], yaricap=20)
    foto = bolge_bulanik(foto, (643, 1060, 684, 1106), yaricap=20, yumusak=3)
    foto = bolge_bulanik(foto, (572, 1102, 613, 1150), yaricap=20, yumusak=3)
    foto.save(CIKTI / "showroom-islenmis-tam.jpg", quality=93)
    return kaydet(foto, "05-showroom.jpg", (70, 420, 1010, 1720))


if __name__ == "__main__":
    import sys
    secim = sys.argv[1:] or ["sahne", "kafe", "tanitim", "totemler", "showroom"]
    for s in secim:
        globals()[s]()
