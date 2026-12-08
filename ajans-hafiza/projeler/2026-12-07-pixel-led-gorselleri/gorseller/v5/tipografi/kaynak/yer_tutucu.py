#!/usr/bin/env python3
"""PiXeL v5 — YER TUTUCU koyu sahneler (1080×1350). 3D render DEĞİLDİR.

Amaç yalnız tipografi sistemini plan-v5 art direction tablosundaki kompozisyona göre denemek:
ekranın/ana nesnenin yeri, ışığın yönü ve negatif alan kabaca doğru; malzeme, ölçek ve ışık kalitesi temsilî değil.
3d-hareket-tasarimcisi'nin yazısız plakaları gelince bu klasör kullanılmaz:
    python3 uret.py --arka-plan ../../stil-kilidi   (ya da plakaların olduğu klasör)

Çıktı: ../yer-tutucu/01.png … 05.png
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1350
CIKTI = Path(__file__).resolve().parent.parent / "yer-tutucu"
RNG = np.random.default_rng(7)


def hx(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32) / 255.0


def tuval(renk):
    return np.ones((H, W, 3), np.float32) * hx(renk)


def dikey_gecis(img, y0, y1, ust, alt, x0=0, x1=W):
    t = np.linspace(0, 1, y1 - y0, dtype=np.float32)[:, None, None]
    img[y0:y1, x0:x1] = hx(ust) * (1 - t) + hx(alt) * t


def parilti(img, cx, cy, rx, ry, renk, guc):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
    img += np.exp(-d)[:, :, None] * hx(renk) * guc


def maske_bulanik(cizim, r):
    m = Image.new("L", (W, H), 0)
    cizim(ImageDraw.Draw(m))
    if r:
        m = m.filter(ImageFilter.GaussianBlur(r))
    return np.asarray(m, np.float32)[:, :, None] / 255.0


def boya(img, maske, renk, guc=1.0):
    img[:] = img * (1 - maske * guc) + hx(renk) * maske * guc


def ekle(img, maske, renk, guc):
    img += maske * hx(renk) * guc


def gren(img, g=0.012):
    img += RNG.normal(0, g, img.shape[:2])[:, :, None].astype(np.float32)


def kaydet(img, ad, acik=False):
    img = np.clip(img, 0, 1)
    im = Image.fromarray((img * 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(im)
    try:
        f = ImageFont.truetype("DejaVuSans.ttf", 15)
    except OSError:
        f = ImageFont.load_default()
    d.text((W - 72, H - 24), "YER TUTUCU SAHNE · 3D render değil", fill=(60, 66, 80) if acik else (70, 78, 96),
           font=f, anchor="rs")
    CIKTI.mkdir(parents=True, exist_ok=True)
    im.save(CIKTI / ad)
    print("yer tutucu:", CIKTI / ad)


def led_izgara(img, x0, y0, x1, y1, adim, yanik, sonuk="#131A2B", sonuk_guc=1.0):
    k = adim * 0.84
    m = maske_bulanik(lambda d: [d.rounded_rectangle([x, y, x + k, y + k], radius=k * 0.12, fill=255)
                                 for y in np.arange(y0, y1 - k, adim) for x in np.arange(x0, x1 - k, adim)], 0)
    boya(img, m, sonuk, sonuk_guc)
    for (gx, gy, renk) in yanik:
        x, y = x0 + gx * adim, y0 + gy * adim
        mm = maske_bulanik(lambda d: d.rounded_rectangle([x, y, x + k, y + k], radius=k * 0.12, fill=255), 0)
        boya(img, mm, renk)
        parilti(img, x + k / 2, y + k / 2, adim * 2.2, adim * 2.2, renk, 0.35)


# ---------------------------------------------------------------- 01 · Ekran boşsa / duvardır.
def s01():
    img = tuval("#06070C")
    dikey_gecis(img, 0, 420, "#0B1730", "#0A1020")                      # mavi saat gökyüzü
    beton = maske_bulanik(lambda d: d.rectangle([0, 150, W, 1010], fill=255), 1)
    boya(img, beton, "#171A21")
    gren_beton = RNG.normal(0, 0.018, (H, W))[:, :, None].astype(np.float32)
    img += gren_beton * beton
    for yk in (420, 760):                                                # kalıp derzleri
        boya(img, maske_bulanik(lambda d: d.line([0, yk, W, yk], fill=255, width=2), 1), "#0F121B")
    yanik = [(24, 2, "#1F7BFF"), (25, 2, "#1F7BFF"), (26, 3, "#22D3EE"), (24, 3, "#1F7BFF"), (23, 4, "#8B5CF6")]
    led_izgara(img, 150, 270, 930, 690, 28, yanik, sonuk_guc=0.9)
    parilti(img, -80, 520, 360, 520, "#E8A25A", 0.16)                     # sokak lambası, sıcak yan ışık
    dikey_gecis(img, 1010, H, "#0A0D14", "#06070C")                       # ıslak zemin
    for (gx, gy, renk) in yanik:                                          # yansıma çizgileri
        x = 150 + gx * 28 + 12
        m = maske_bulanik(lambda d: d.rectangle([x - 6, 1030, x + 6, 1250], fill=255), 9)
        ekle(img, m, renk, 0.22)
    gren(img)
    kaydet(img, "01.png")


# ---------------------------------------------------------------- 02 · Salon kararır, / ekran başlar.
def s02():
    img = tuval("#05060A")
    for y in (70, 112):                                                   # sönmeye yakın tavan şeritleri
        ekle(img, maske_bulanik(lambda d: d.line([120, y, 960, y + 6], fill=255, width=3), 3), "#C98B4A", 0.25)
    ekran = maske_bulanik(lambda d: d.rectangle([190, 190, 890, 520], fill=255), 1)
    boya(img, ekran, "#0E2A66")
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dalga = (np.sin((xx - 190) / 52 + np.cos((yy - 190) / 40) * 1.4) * 0.5 + 0.5) ** 3
    ekle(img, ekran * dalga[:, :, None], "#22D3EE", 0.55)
    ekle(img, ekran * (1 - dalga[:, :, None]), "#1F7BFF", 0.35)
    parilti(img, 540, 360, 520, 260, "#1F7BFF", 0.28)
    isin = maske_bulanik(lambda d: d.polygon([(230, 520), (850, 520), (1080, 1100), (0, 1100)], fill=255), 40)
    ekle(img, isin, "#1F7BFF", 0.07)                                      # sis içinde ışın
    for i, y in enumerate(range(700, 1400, 70)):                          # sandalye sıraları (alçalan ölçek)
        s = 1 + i * 0.22
        w, h = 46 * s, 54 * s
        for x in np.arange(-20 + (i % 2) * w * 0.6, W + 40, w * 1.35):
            m = maske_bulanik(lambda d: d.rounded_rectangle([x, y, x + w, y + h], radius=10 * s, fill=255), 1)
            boya(img, m, "#07080D")
            kenar = maske_bulanik(lambda d: d.arc([x, y, x + w, y + 30 * s], 200, 340, fill=255, width=2), 1)
            ekle(img, kenar, "#3D8EFF", 0.35 / s)
    gren(img)
    kaydet(img, "02.png")


# ---------------------------------------------------------------- 03 · Işık da bir / malzemedir.
def s03():
    img = tuval("#06070C")
    parilti(img, 540, 620, 620, 380, "#CFD6E6", 0.05)                     # tepe softbox havuzu
    boya(img, maske_bulanik(lambda d: d.rectangle([0, 860, W, H], fill=255), 1), "#0E0F13")    # plinth ön yüz
    boya(img, maske_bulanik(lambda d: d.rectangle([0, 820, W, 862], fill=255), 1), "#24262C")  # üst yüzey
    numune = [("#3A3631", 110, 600, 320), ("#5A3F26", 350, 660, 545), ("#6E737C", 575, 690, 745)]
    for renk, x0, y0, x1 in numune:
        boya(img, maske_bulanik(lambda d: d.rectangle([x0, y0, x1, 840], fill=255), 1), renk, 0.9)
        boya(img, maske_bulanik(lambda d: d.rectangle([x0, y0, x1, y0 + 6], fill=255), 1), "#CFD6E6", 0.25)
    boya(img, maske_bulanik(lambda d: d.rectangle([785, 570, 985, 840], fill=255), 1), "#0A0F1A")
    led_izgara(img, 797, 582, 975, 830, 14,
               [(x, y, "#22D3EE") for x in range(12) for y in range(17) if (x + y) % 3 and 3 < y < 14],
               sonuk_guc=1.0)
    parilti(img, 885, 840, 300, 50, "#22D3EE", 0.35)                       # plinth'e düşen camgöbeği
    parilti(img, 700, 720, 180, 160, "#22D3EE", 0.10)                      # metal/meşeye sızma
    gren(img)
    kaydet(img, "03.png")


# ---------------------------------------------------------------- 04 · İlk selamı / ekran verir.
def s04():
    img = tuval("#06070C")
    panel = maske_bulanik(lambda d: d.rectangle([0, 0, 640, 1040], fill=255), 1)
    boya(img, panel, "#120D0A")
    for x in range(0, 640, 80):                                           # ahşap panel derzleri
        boya(img, maske_bulanik(lambda d: d.line([x, 0, x, 1040], fill=255, width=2), 1), "#0A0706")
    kapi = maske_bulanik(lambda d: d.rectangle([660, 120, 1080, 1040], fill=255), 2)
    boya(img, kapi, "#3A2A1C")
    parilti(img, 900, 520, 320, 520, "#F0B070", 0.38)                      # kapıdan sabah ışığı (arka ışık)
    boya(img, maske_bulanik(lambda d: d.rectangle([0, 1040, W, H], fill=255), 1), "#0D0E12")  # mermer
    parilti(img, 900, 1120, 300, 60, "#F0B070", 0.10)
    tot = maske_bulanik(lambda d: d.rounded_rectangle([730, 250, 905, 1120], radius=8, fill=255), 1)
    boya(img, tot, "#0A0C12")
    ekran = maske_bulanik(lambda d: d.rectangle([742, 275, 893, 1010], fill=255), 1)
    boya(img, ekran, "#0F2E6E")
    ekle(img, maske_bulanik(lambda d: d.rectangle([760, 560, 875, 640], fill=255), 6), "#FFFFFF", 0.55)
    kontur = maske_bulanik(lambda d: d.rounded_rectangle([730, 250, 905, 1120], radius=8, outline=255, width=3), 2)
    ekle(img, kontur, "#F0B070", 0.45)
    yans = maske_bulanik(lambda d: d.rectangle([742, 1130, 893, 1340], fill=255), 14)
    ekle(img, yans, "#1F7BFF", 0.16)                                       # cilalı mermerde yansıma
    parilti(img, 640, 640, 220, 380, "#1F7BFF", 0.08)                     # ön dolgu panelin kenarında
    gren(img)
    kaydet(img, "04.png")


# ---------------------------------------------------------------- 05 · Yer seçimi / tasarımdır.
def s05():
    img = tuval("#E4E6EA")
    dikey_gecis(img, 0, H, "#ECEEF1", "#D3D6DC")
    def izo(x, y, z):                                                     # kaba aksonometrik izdüşüm
        return (540 + (x - y) * 0.87, 1040 + (x + y) * 0.5 - z)
    def kutu(x0, y0, x1, y1, z1, ust, sag, sol):
        p = lambda a, b, c: izo(a, b, c)
        for poly, renk in (([p(x0, y1, 0), p(x1, y1, 0), p(x1, y1, z1), p(x0, y1, z1)], sol),
                           ([p(x1, y0, 0), p(x1, y1, 0), p(x1, y1, z1), p(x1, y0, z1)], sag),
                           ([p(x0, y0, z1), p(x1, y0, z1), p(x1, y1, z1), p(x0, y1, z1)], ust)):
            boya(img, maske_bulanik(lambda d: d.polygon(poly, fill=255), 0.6), renk)
    golge = maske_bulanik(lambda d: d.ellipse([250, 1000, 860, 1200], fill=255), 30)
    boya(img, golge, "#9AA4BD", 0.35)
    kutu(-220, -120, 200, 180, 300, "#F6F7F9", "#D9DCE2", "#C5C9D1")
    ekran = [izo(-150, 180, 70), izo(130, 180, 70), izo(130, 180, 240), izo(-150, 180, 240)]
    boya(img, maske_bulanik(lambda d: d.polygon(ekran, fill=255), 0.6), "#1F7BFF")
    parilti(img, *izo(-10, 220, 155), 200, 120, "#1F7BFF", 0.10)
    for i in range(5):                                                    # havada patlatılmış modüller
        cx, cy = izo(-150 + i * 60, 260 + i * 8, 300 + i * 26)
        boya(img, maske_bulanik(lambda d: d.rectangle([cx - 22, cy - 18, cx + 22, cy + 18], fill=255), 0.6),
             "#1F7BFF" if i % 2 else "#22D3EE")
    for a, b in ((izo(-220, 180, 0), izo(-220, 180, 380)), (izo(200, 180, 0), izo(200, 180, 380))):
        boya(img, maske_bulanik(lambda d: d.line([a, b], fill=255, width=1), 0), "#9AA4BD", 0.6)
    gren(img, 0.006)
    kaydet(img, "05.png", acik=True)


if __name__ == "__main__":
    for f in (s01, s02, s03, s04, s05):
        f()
