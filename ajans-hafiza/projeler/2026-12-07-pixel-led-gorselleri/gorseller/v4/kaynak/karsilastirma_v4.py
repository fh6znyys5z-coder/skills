#!/usr/bin/env python3
"""v4 — seri önizlemesi (../karsilastirma.png) + 390 px telefon önizlemesi (telefon-390.png, yalnız öz-denetim için)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
B = Path(__file__).resolve().parent
V = B.parent
F = "/home/user/skills/ajans-hafiza/markalar/pixel/fontlar"
try:
    f = ImageFont.truetype("DejaVuSans.ttf", 26)
except OSError:
    f = ImageFont.load_default()
ad = ["PX-01 · Reklam ve içerik", "PX-02 · Etkinlik kiralama", "PX-03 · İşletmelere satış", "PX-04 · LED totem",
      "PX-05 · Keşif ve kurulum"]
ims = [Image.open(V / f"pixel-v4-0{i}.png").convert("RGB") for i in range(1, 6)]


def sayfa(h, cikti, pad=48, gap=32, ust=76):
    k = [im.resize((round(im.width * h / im.height), h), Image.LANCZOS) for im in ims]
    W = pad * 2 + sum(i.width for i in k) + gap * 4
    t = Image.new("RGB", (W, ust + h + pad), "#06070C")
    d = ImageDraw.Draw(t)
    x = pad
    for im, e in zip(k, ad):
        t.paste(im, (x, ust))
        d.text((x, 28), e, fill="#9AA4BD", font=f)
        x += im.width + gap
    t.save(cikti)
    print(cikti, t.size)


sayfa(900, V / "karsilastirma.png")
sayfa(487, B / "telefon-390.png", pad=20, gap=16, ust=60)   # 390×487 = 390 px genişlikte telefon akışı
