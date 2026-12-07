#!/usr/bin/env python3
"""v3 — 5 görseli yan yana (seri önizlemesi) koyar: ../karsilastirma.png"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
V = Path(__file__).resolve().parent.parent
H, P, G, UST = 900, 48, 32, 76
ims = [Image.open(V / f"pixel-v3-0{i}.png").convert("RGB") for i in range(1, 6)]
ims = [im.resize((round(im.width * H / im.height), H), Image.LANCZOS) for im in ims]
W = P * 2 + sum(i.width for i in ims) + G * 4
tuval = Image.new("RGB", (W, UST + H + P), "#06070C")
d = ImageDraw.Draw(tuval)
try:
    f = ImageFont.truetype("DejaVuSans.ttf", 26)
except OSError:
    f = ImageFont.load_default()
etiket = ["01 · 38 PX 01 · Etkinlik kiralama", "02 · 38 PX 02 · İşletmelere satış", "03 · 38 PX 03 · Ekranda reklam",
          "04 · 38 PX 04 · Sahadan işler", "05 · 38 PX 05 · Keşif · kurulum · destek"]
x = P
for im, e in zip(ims, etiket):
    tuval.paste(im, (x, UST))
    d.text((x, 28), e, fill="#9AA4BD", font=f)
    x += im.width + G
tuval.save(V / "karsilastirma.png")
print(V / "karsilastirma.png", tuval.size)
