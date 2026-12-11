#!/usr/bin/env python3
"""PX-05 Reels son taban dizisi + post reçetesi (inceleme-7 kural 6 / kurgu-v2 §A).

f1–270  : render/ana/NNNN.png
f271–360: render/ana/tasma_f270.png merkez kırpım (81,144) + push-in 1,00→1,07 (f276–345 smoothstep)
post    : bloom 0,3 (eşik 0,55) · vinyet 0,20 · gren 0,012 (tohum = kare no, her karede yeni)
          algoritma cgi-render/scripts/post.py ile aynı (oradan içe aktarılır).
f271–280 −1,5 EV ve f346–352 siyah perdesi burada YOK: bindir.py perde katmanı yapar.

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
G = {}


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
    img = kaynak(f)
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
