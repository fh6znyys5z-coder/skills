#!/usr/bin/env python3
"""Render sonrası fotoğrafik bitiş (sistem python3 + Pillow + numpy; Blender gerekmez).

Kullanım:
    python3 post.py girdi.png cikti.png [--bloom 0.18] [--esik 0.72] [--vinyet 0.18]
                    [--gren 0.010] [--tohum 7]

- bloom: parlak bölgelerin (ekran, güneş lekesi) lens içi saçılması; iki yarıçapta Gauss.
  LED ekranın 'yapıştırılmış' değil ışık kaynağı gibi durmasının son adımı. Abartma: 0.1–0.25.
- vinyet: köşeleri hafif karartır (objektif düşüşü), tipografi alanını sakinleştirir.
- gren: ince, renksiz film greni; düz CG yüzeylerdeki 'plastik' pürüzsüzlüğü kırar.
Girdi 8/16 bit PNG; çıktı 8 bit sRGB PNG (tipografi bindirme hattı için).
"""
import argparse

import numpy as np
from PIL import Image


def oku(yol):
    im = Image.open(yol)
    if im.mode in ("I;16", "I;16B", "I"):
        a = np.asarray(im, dtype=np.float32) / 65535.0
        return np.stack([a] * 3, -1)
    try:
        import imageio.v3 as iio  # 16 bit RGB için varsa
        a = iio.imread(yol).astype(np.float32)
        return a[..., :3] / (65535.0 if a.max() > 255 else 255.0)
    except Exception:
        return np.asarray(im.convert("RGB"), dtype=np.float32) / 255.0


def bulanik(a, r):
    """FFT ile Gauss bulanıklığı (scipy gerektirmez); kenarlarda yansıtmalı dolgu."""
    h, w = a.shape[:2]
    pad = int(3 * r) + 1
    b = np.pad(a, ((pad, pad), (pad, pad), (0, 0)), mode="reflect")
    H, W = b.shape[:2]
    fy = np.fft.fftfreq(H)[:, None]
    fx = np.fft.rfftfreq(W)[None, :]
    g = np.exp(-2 * (np.pi * r) ** 2 * (fx ** 2 + fy ** 2)).astype(np.float32)
    out = np.empty_like(b)
    for i in range(b.shape[2]):
        out[..., i] = np.fft.irfft2(np.fft.rfft2(b[..., i]) * g, s=(H, W))
    return out[pad:pad + h, pad:pad + w]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("girdi")
    p.add_argument("cikti")
    p.add_argument("--bloom", type=float, default=0.18)
    p.add_argument("--esik", type=float, default=0.55)
    p.add_argument("--vinyet", type=float, default=0.18)
    p.add_argument("--gren", type=float, default=0.012)
    p.add_argument("--tohum", type=int, default=7)
    p.add_argument("--siyah", default="", help="siyah tabanı (ör. #06070C): en koyu nokta buraya "
                   "kaldırılır, siyah ezilmez; boş = kapalı")
    a = p.parse_args()

    img = oku(a.girdi)
    h, w = img.shape[:2]
    if a.bloom > 0:
        lum = img @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
        maske = np.clip((lum - a.esik) / max(1e-6, 1 - a.esik), 0, 1) ** 1.5
        kaynak = img * maske[..., None]
        b = 0.6 * bulanik(kaynak, w * 0.006) + 0.4 * bulanik(kaynak, w * 0.025)
        img = 1 - (1 - img) * (1 - np.clip(b * a.bloom * 2.2, 0, 1))  # ekran karışımı
    if a.vinyet > 0:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        r2 = ((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2
        img = img * (1 - a.vinyet * np.clip(r2 / 2, 0, 1) ** 1.2)[..., None]
    if a.gren > 0:
        rng = np.random.default_rng(a.tohum)
        g = rng.normal(0, a.gren, (h, w)).astype(np.float32)
        g = bulanik(g[..., None], 0.6)[..., 0]
        # gren orta tonlarda en güçlü, siyahta ~0 (siyahı kaldırmaz)
        agirlik = np.sqrt(np.clip(img, 0, 1)) * (1.15 - np.clip(img, 0, 1))
        img = img + g[..., None] * 1.6 * agirlik
    if a.siyah:
        hx = a.siyah.lstrip("#")
        taban = np.array([int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4)], dtype=np.float32)
        img = taban + np.clip(img, 0, 1) * (1 - taban)
    out = (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
    Image.fromarray(out, "RGB").save(a.cikti, optimize=True)
    print(f"post: {a.cikti} ({w}x{h}) bloom={a.bloom} vinyet={a.vinyet} gren={a.gren} siyah={a.siyah or '-'}")


if __name__ == "__main__":
    main()
