#!/usr/bin/env python3
"""PX-05 Reels son taban dizisi + post reçetesi (inceleme-7 kural 6 / kurgu-v2 §A).

f1–270  : render/ana/NNNN.png
f271–360: render/ana/tasma_f270.png merkez kırpım (81,144) + push-in 1,00→1,07 (f276–345 smoothstep)
post    : bloom 0,3 (eşik 0,55) · vinyet 0,20 · gren 0,012 (tohum = kare no, her karede yeni)
          algoritma cgi-render/scripts/post.py ile aynı (oradan içe aktarılır).
f271–280 −1,5 EV ve f346–352 siyah perdesi burada YOK: bindir.py perde katmanı yapar.
pozlama : kare bazlı EV eğrisi (inceleme-14 madde 2/3/6), post'tan ÖNCE, doğrusal ışıkta,
          siyah noktası #06070C çevresinde (altı dokunulmaz); EV > 0'da omuz (p99,5 ≤ 250).
          rötuş (müdür 2. bakış): f181→184→199→202 T2 bandı yakını 3 küçük telefon ekranı yerel karartma
          (retus-t2.json: kare→merkez 2. derece uyum, render/ana'dan izlendi), post'tan önce.
          f40–60 −0,2 · f80→88→138→150 +0,6 · f179→187→196 +0,5 · f196→230 +0,5→0

  python3 taban_son.py RENDER_ANA CIKTI_DIZIN [--is 3] [--aralik 1-360]
"""
import argparse
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, "/home/user/skills/plugins/sanal-reklam-ajansi/skills/cgi-render/scripts")
import post  # noqa: E402  (bulanik)

W, H = 1080, 1920
BLOOM, ESIK, VINYET, GREN = 0.3, 0.55, 0.20, 0.012
EV_GIRIS = -0.2
CIKIS2 = 138          # madde 2 plato sonu (ilk brief: 150, geçiş 150→160)
G = {}


def _ss(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def ev(f):
    """inceleme-14: kare bazlı pozlama eğrisi (EV)."""
    e = 0.0
    e += EV_GIRIS * _ss((f - 34) / 6) * (1 - _ss((f - 60) / 6))          # f40–60 (34→40, 60→66 geçiş)
    # madde 2: f80→88 giriş, +0,6 plato. ÇIKIŞ f138→150'ye çekildi (brief: f150→160): f140–155 ham
    # zaten parlak (ham ort. 15–27); +0,6 ile f150 = 31,6 olup doruğu (f204 = 28,3) geçiyordu (madde 3 hedefi).
    e += 0.6 * _ss((f - 80) / 8) * (1 - _ss((f - CIKIS2) / 12))
    if 179 <= f <= 196:
        e += 0.5 * _ss((f - 179) / 8)                                      # madde 6 (+ 195→196 tepe ile birleşik)
    elif 196 < f < 230:
        t = (f - 196) / (230 - 196)
        e += 0.5 * (1 - t * t)                                             # madde 3: tepe f196, f230'da 0
    return e


def _lin(x):
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def _srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055)


SIYAH = _lin(np.array([6, 7, 12], dtype=np.float32) / 255.0).astype(np.float32)   # #06070C
OMUZ_K, OMUZ_L = 0.55, 0.955     # doğrusal; L ≈ sRGB 251


def pozla(img, e):
    if abs(e) < 1e-4:
        return img
    li = _lin(img)
    g = 2.0 ** e
    out = np.where(li > SIYAH, SIYAH + (li - SIYAH) * g, li)
    if e > 0:
        k, L = OMUZ_K, OMUZ_L
        om = np.where(out > k, k + (L - k) * (1 - np.exp(-(out - k) / (L - k))), out)
        w = min(1.0, e / 0.2)
        out = out + (om - out) * w
    return _srgb(out).astype(np.float32)


RETUS_DOSYA = Path(__file__).resolve().parent / "retus-t2.json"
RETUS_PAD, RETUS_YUM = 9, 4.0          # kutu payı (px), kenar bulanıklığı (sigma px)


def retus_agirlik(f):
    return _ss((f - 181) / 3) * (1 - _ss((f - 199) / 3))


def retusla(img, f):
    w = retus_agirlik(f)
    if w <= 0:
        return img
    tel = G.get("retus")
    if tel is None:
        import json
        tel = G["retus"] = json.load(open(RETUS_DOSYA))
    h, wd = img.shape[:2]
    lum = img @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    out = img.copy()
    for t in tel.values():
        cx, cy = np.polyval(t["cx"], f), np.polyval(t["cy"], f)
        x0, x1 = int(cx - t["w"] / 2 - RETUS_PAD), int(cx + t["w"] / 2 + RETUS_PAD)
        y0, y1 = int(cy - t["h"] / 2 - RETUS_PAD), int(cy + t["h"] / 2 + RETUS_PAD)
        X0, X1, Y0, Y1 = max(0, x0 - 24), min(wd, x1 + 24), max(0, y0 - 24), min(h, y1 + 24)
        bolge = img[Y0:Y1, X0:X1]
        m = np.zeros(bolge.shape[:2], np.float32)
        m[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = 1
        halka = (m == 0) & (lum[Y0:Y1, X0:X1] < 60 / 255)
        dolgu = np.median(bolge[halka], axis=0) if halka.sum() > 20 else np.zeros(3, np.float32)
        m = post.bulanik(m[..., None], RETUS_YUM)[..., 0] * w
        out[Y0:Y1, X0:X1] = bolge * (1 - m[..., None]) + dolgu * m[..., None]
    return out


def olcek(f):
    if f <= 276:
        return 1.0
    if f >= 345:
        return 1.07
    t = (f - 276) / (345 - 276)
    return 1.0 + 0.07 * (t * t * (3 - 2 * t))


def kaynak(f):
    if f <= 270:
        return np.asarray(Image.open(G["ana"] / f"{f:04d}.png").convert("RGB"), dtype=np.float32) / 255.0
    im = G.get("tasma_im")
    if im is None:
        im = G["tasma_im"] = Image.open(G["ana"] / "tasma_f270.png").convert("RGB")
    s = olcek(f)
    cx, cy = im.width / 2, im.height / 2
    bw, bh = W / s, H / s
    kutu = (cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2)
    if s == 1.0:
        k = im.crop(tuple(int(round(v)) for v in kutu))
    else:
        k = im.resize((W, H), Image.LANCZOS, box=kutu)
    return np.asarray(k, dtype=np.float32) / 255.0


def isle(f):
    img = pozla(retusla(kaynak(f), f), ev(f))
    h, w = img.shape[:2]
    lum = img @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    maske = np.clip((lum - ESIK) / (1 - ESIK), 0, 1) ** 1.5
    kay = img * maske[..., None]
    b = 0.6 * post.bulanik(kay, w * 0.006) + 0.4 * post.bulanik(kay, w * 0.025)
    img = 1 - (1 - img) * (1 - np.clip(b * BLOOM * 2.2, 0, 1))
    img = img * G["vin"][..., None]
    rng = np.random.default_rng(f)
    g = rng.normal(0, GREN, (h, w)).astype(np.float32)
    g = post.bulanik(g[..., None], 0.6)[..., 0]
    ag = np.sqrt(np.clip(img, 0, 1)) * (1.15 - np.clip(img, 0, 1))
    img = img + g[..., None] * 1.6 * ag
    out = (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
    Image.fromarray(out, "RGB").save(G["cikti"] / f"{f:04d}.png", compress_level=1)
    return f


def baslat(ana, cikti):
    G["ana"], G["cikti"] = Path(ana), Path(cikti)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r2 = ((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2
    G["vin"] = (1 - VINYET * np.clip(r2 / 2, 0, 1) ** 1.2).astype(np.float32)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ana")
    ap.add_argument("cikti")
    ap.add_argument("--is", dest="isci", type=int, default=3)
    ap.add_argument("--aralik", default="1-360")
    a = ap.parse_args()
    Path(a.cikti).mkdir(parents=True, exist_ok=True)
    b, s = map(int, a.aralik.split("-"))
    kareler = [f for f in range(b, s + 1) if not (Path(a.cikti) / f"{f:04d}.png").exists()]
    print(f"{len(kareler)} kare işlenecek", flush=True)
    with Pool(a.isci, initializer=baslat, initargs=(a.ana, a.cikti)) as p:
        for i, f in enumerate(p.imap_unordered(isle, kareler), 1):
            if i % 30 == 0:
                print(f"{i}/{len(kareler)}", flush=True)
    print("bitti", flush=True)


if __name__ == "__main__":
    main()
