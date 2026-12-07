#!/usr/bin/env python3
"""PiXeL v3 — fotoğraflardaki üçüncü taraf ekran içeriğinin yerine konan PiXeL ekran içeriği.

Yalnızca kılavuz öğeleri: #06070C zemin, LED kare ızgarası (#131A2B sönük; #1D75F2 / #20C8E2 / #8457EA yanık),
ortada logo SVG'si (logo-pixel-acik.svg, yeniden çizilmedi), altında marka gradyan şeridi.
Fiyat, ölçü, teknik özellik, küçük yazı yok (ders 7).

Kullanım: python3 ekran_icerik.py  -> ekran-sahne.html/.png (2:1), ekran-kafe.html/.png (16:9)
"""
import math
import random
import subprocess
from pathlib import Path

BURADA = Path(__file__).resolve().parent
LOGO = Path("/home/user/skills/ajans-hafiza/markalar/pixel/logo-pixel-acik.svg").as_uri()
H2P = "/home/user/skills/plugins/sanal-reklam-ajansi/skills/reklam-ajansi/scripts/html_to_png.py"

ZEMIN, SONUK = "#06070C", "#131A2B"
D_MAVI, D_CAM, D_MOR = "#1D75F2", "#20C8E2", "#8457EA"
MAVI, CAM, MOR = "#1F7BFF", "#22D3EE", "#8B5CF6"


def ekran(ad, W, H, sutun, tohum):
    adim = W / sutun
    satir = int(H // adim)
    oy = (H - satir * adim) / 2
    kare = adim * 0.84
    rnd = random.Random(tohum)
    rects = []
    for y in range(satir):
        for x in range(sutun):
            u, v = (x + .5) / sutun, (y + .5) / satir
            # sağ üst mavi/camgöbeği, sol alt mor yoğunluk (belge kapağındaki köşe ışıkları gibi)
            d_sag = math.hypot(1 - u, v * 1.2)
            d_sol = math.hypot(u, (1 - v) * 1.2)
            p_sag = max(0, 1 - d_sag / 0.72)
            p_sol = max(0, 1 - d_sol / 0.66)
            r = rnd.random()
            renk = SONUK
            if r < p_sag * 0.9:
                renk = D_CAM if rnd.random() < 0.3 else D_MAVI
            elif r < p_sag * 0.9 + p_sol * 0.85:
                renk = D_MOR if rnd.random() < 0.75 else D_MAVI
            rects.append(f'<rect x="{x*adim+(adim-kare)/2:.1f}" y="{oy+y*adim+(adim-kare)/2:.1f}" '
                         f'width="{kare:.1f}" height="{kare:.1f}" rx="{kare*.12:.1f}" fill="{renk}"/>')
    logo_w = W * 0.5
    html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;width:{W}px;height:{H}px;overflow:hidden;background:{ZEMIN}}}
svg.izgara{{position:absolute;inset:0}}
.orta{{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);display:flex;flex-direction:column;
  align-items:center;padding:{H*0.07:.0f}px {W*0.06:.0f}px;background:{ZEMIN};border-radius:{adim*0.3:.0f}px;
  box-shadow:0 0 {adim*1.2:.0f}px {adim*0.8:.0f}px {ZEMIN}}}
.orta img{{width:{logo_w:.0f}px;display:block}}
.serit{{margin-top:{H*0.06:.0f}px;width:{logo_w*0.55:.0f}px;height:{max(6,H*0.012):.0f}px;border-radius:99px;
  background:linear-gradient(90deg,{MAVI},{CAM} 50%,{MOR})}}
</style></head><body>
<svg class="izgara" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{''.join(rects)}</svg>
<div class="orta"><img src="{LOGO}" alt="PiXeL"><div class="serit"></div></div>
</body></html>"""
    yol = BURADA / f"ekran-{ad}.html"
    yol.write_text(html, encoding="utf-8")
    png = BURADA / "foto" / f"ekran-{ad}.png"
    subprocess.run(["python3", H2P, str(yol), str(png), "--genislik", str(W), "--yukseklik", str(H)], check=True)
    return png


if __name__ == "__main__":
    ekran("sahne", 1600, 800, 36, 11)
    ekran("kafe", 1600, 900, 32, 23)
    ekran("showroom", 1600, 900, 32, 5)
