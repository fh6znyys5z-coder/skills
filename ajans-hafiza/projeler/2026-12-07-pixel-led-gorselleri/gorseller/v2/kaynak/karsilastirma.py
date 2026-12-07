#!/usr/bin/env python3
"""Müşteri belgesi (sayfa-1) ile pixel-v2-01'i yan yana koyar."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
V = Path(__file__).resolve().parent.parent
sol = Image.open("/home/user/skills/ajans-hafiza/markalar/pixel/kaynak/sayfa-1.png").convert("RGB")
sag = Image.open(V / "pixel-v2-01.png").convert("RGB")
H = 900
sol = sol.resize((round(sol.width * H / sol.height), H), Image.LANCZOS)
sag = sag.resize((round(sag.width * H / sag.height), H), Image.LANCZOS)
P, G, UST = 48, 48, 70
tuval = Image.new("RGB", (P * 2 + sol.width + G + sag.width, UST + H + P), "#06070C")
tuval.paste(sol, (P, UST)); tuval.paste(sag, (P + sol.width + G, UST))
d = ImageDraw.Draw(tuval)
try:
    f = ImageFont.truetype("DejaVuSans.ttf", 24)
except OSError:
    f = ImageFont.load_default()
d.text((P, 24), "Müşteri belgesi — sayfa 1", fill="#9AA4BD", font=f)
d.text((P + sol.width + G, 24), "PiXeL v2 — görsel 01", fill="#9AA4BD", font=f)
tuval.save(V / "karsilastirma.png")
print(V / "karsilastirma.png", tuval.size)
