#!/usr/bin/env python3
"""Look-dev KK: tipografi rezervlerinde parlaklık ve kontrast (sistem python3, Pillow + numpy).

Kullanım: python3 ld_kk.py kare.png 01|02|05
Rezervler 1080x1350 koordinatında (grafik tasarımcının negatif-alan/0N.png'si); görüntü ölçeğine
çevrilir. Ölçüt (stil kilidi): rezervde parlaklık <= %15 (ortalama göreli parlaklık ve p99),
beyaz metin kontrastı p99; siyah noktası p5 ≈ #06070C ±2'a karşı >= 4.5:1, #3D8EFF >= 3:1 (büyük başlık). En parlak nokta rezerv dışı.
"""
import sys

import numpy as np
from PIL import Image

REZ = {"ust_ray": (48, 39, 1032, 121), "alt_ray": (48, 1110, 1032, 1314)}
BASLIK = {"01": (48, 794, 695, 1094), "02": (48, 794, 695, 1094), "05": (48, 196, 653, 496)}


def lin(c):
    c = c / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def L(a):
    l_ = lin(a.astype(np.float32))
    return l_[..., 0] * 0.2126 + l_[..., 1] * 0.7152 + l_[..., 2] * 0.0722


def kontrast(l1, l2):
    a, b = max(l1, l2), min(l1, l2)
    return (a + 0.05) / (b + 0.05)


def main():
    yol, kare = sys.argv[1], sys.argv[2]
    im = np.asarray(Image.open(yol).convert("RGB"))
    h, w = im.shape[:2]
    s = w / 1080.0
    lum = L(im)
    mavi = L(np.array([[[0x3D, 0x8E, 0xFF]]]))[0, 0]
    bolgeler = dict(REZ, baslik=BASLIK[kare])
    if kare == "05":   # inceleme-8: 05'te alt rayın yalnız sol 2/3'ü sakin kalmalı
        bolgeler["alt_ray"] = (48, 1110, 700, 1314)
    tepe = np.unravel_index(np.argmax(lum), lum.shape)
    p5 = np.percentile(im.reshape(-1, 3), 5, axis=0)
    print(f"  siyah noktası (p5 RGB): #{int(p5[0]):02X}{int(p5[1]):02X}{int(p5[2]):02X}  (hedef #06070C ±2)")
    print(f"{yol}  {w}x{h}  en parlak nokta: x={tepe[1] / s:.0f} y={tepe[0] / s:.0f} (1080 ölçeği)")
    for ad, (x0, y0, x1, y1) in bolgeler.items():
        b = lum[int(y0 * s):int(y1 * s), int(x0 * s):int(x1 * s)]
        p99 = float(np.percentile(b, 99))
        ort = float(b.mean())
        icinde = (x0 <= tepe[1] / s <= x1) and (y0 <= tepe[0] / s <= y1)
        print(f"  {ad:8s} ort {ort * 100:5.1f}%  p99 {p99 * 100:5.1f}%  beyaz {kontrast(1.0, p99):5.1f}:1"
              f"  #3D8EFF {kontrast(mavi, p99):4.1f}:1{'  EN PARLAK NOKTA İÇİNDE!' if icinde else ''}")


if __name__ == "__main__":
    main()
