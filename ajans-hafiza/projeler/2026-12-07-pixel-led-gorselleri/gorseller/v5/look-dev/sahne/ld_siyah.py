#!/usr/bin/env python3
"""Seri siyah noktası (inceleme-8, stil kuralı 1): en koyu %5'i #06070C'ye oturtur.
out = hedef + (in - p5) * (1 - hedef) / (1 - p5), alt sınır hedef. Beyazlar korunur.
Kullanım: python3 ld_siyah.py girdi.png cikti.png   (post.py'den SONRA uygulanır)"""
import sys

import numpy as np
from PIL import Image

HEDEF = np.array([6, 7, 12], dtype=np.float32) / 255.0
a = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(np.float32) / 255.0
lum = a @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
esik = np.percentile(lum, 5)
p5 = a[lum <= esik].mean(axis=0)            # en koyu %5'in ortalama rengi (kanal başına)
out = HEDEF + (a - p5) * (1 - HEDEF) / np.maximum(1 - p5, 1e-6)
out = np.clip(np.maximum(out, HEDEF * 0.75), 0, 1)
Image.fromarray((out * 255 + 0.5).astype(np.uint8), "RGB").save(sys.argv[2], optimize=True)
print(f"siyah: {sys.argv[2]}  p5 önce #{''.join(f'{int(c * 255):02X}' for c in p5)} -> #06070C")
