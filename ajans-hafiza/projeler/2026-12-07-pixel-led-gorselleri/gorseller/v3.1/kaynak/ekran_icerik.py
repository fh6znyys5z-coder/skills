#!/usr/bin/env python3
"""PiXeL v3.1 — montajlı ekranlara konan içerikler (her ekrana farklı, parlak).

1) ekran-tanitim-duz.png : müşterinin KENDİ ekran içeriği ("Bu Ekranı Kiralayabilir veya Reklam Verebilirsiniz!"),
   pixel-tanitim.mov 1,375 sn karesindeki neredeyse cepheden çekilmiş ekrandan perspektif düzeltmesiyle çıkarıldı.
   Kaynak ekran ~402×234 px (720p) olduğu için yumuşak; montajda zaten küçülüyor.
   ekran-sahne.png : bunun 2:1 sahne duvarına yerleşimi (yanlar içeriğin kendi kenar rengiyle uzatıldı).
2) ekran-kafe.png / ekran-showroom.png : müşterinin kendi ekran dili (mavi zemin, camgöbeği parlayan çerçeve, hap vurgu,
   noktalı ışık) ve tanıtım videosundaki KENDİ cümleleriyle PiXeL içerikleri:
   kafe -> "Birlikte izleme deneyimi." / BÜYÜK EKRAN ; showroom -> "İçerikleriniz ön planda." / TANITIM • DUYURU.
   Yalnız kılavuz renkleri + logo SVG'si. (Temsilî içerik: görselde "Ekran içerikleri temsilîdir." beyanı var.)
"""
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

BURADA = Path(__file__).resolve().parent
FOTO = BURADA / "foto"
FOTO.mkdir(exist_ok=True)
MARKA = Path("/home/user/skills/ajans-hafiza/markalar/pixel")
LOGO = (MARKA / "logo-pixel-acik.svg").as_uri()
FONT = MARKA / "fontlar"
H2P = "/home/user/skills/plugins/sanal-reklam-ajansi/skills/reklam-ajansi/scripts/html_to_png.py"
VIDEO = MARKA / "medya" / "video" / "pixel-tanitim.mov"


def katsayi(hedef, w, h):
    src = [(0, 0), (w, 0), (w, h), (0, h)]
    A, b = [], []
    for (x, y), (u, v) in zip(src, hedef):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); b.append(v)
    return np.linalg.solve(np.array(A, float), np.array(b, float)).tolist()


def tanitim_duz():
    kare = FOTO / "tanitim-kare-1.375s.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1.375", "-i", str(VIDEO), "-frames:v", "1", str(kare)], check=True)
    im = Image.open(kare).convert("RGB")
    # Ekran köşeleri (2× büyütmeyle ölçüldü): TL, TR, BR, BL
    q = [(150, 516), (552.5, 514), (552.5, 747.5), (150, 750)]
    W, H = 1280, 720
    ss = 2
    duz = im.resize((im.width * ss, im.height * ss), Image.LANCZOS).transform(
        (W, H), Image.PERSPECTIVE, katsayi([(x * ss, y * ss) for x, y in q], W, H), Image.BICUBIC)
    duz.save(FOTO / "ekran-tanitim-duz.png")
    # 2:1 sahne duvarı için: yanlara içeriğin kendi kenar sütunları (koyu lacivert) uzatılır, yumuşatılır
    SW = 1440
    a = np.asarray(duz, float)
    sol = a[:, 2:10].mean(axis=1, keepdims=True)
    sag = a[:, -10:-2].mean(axis=1, keepdims=True)
    pad = (SW - W) // 2
    tam = np.concatenate([np.repeat(sol, pad, 1), a, np.repeat(sag, pad, 1)], axis=1)
    sahne = Image.fromarray(tam.clip(0, 255).astype("uint8"))
    yumusak = sahne.filter(ImageFilter.GaussianBlur(6))
    m = Image.new("L", sahne.size, 0)
    m.paste(255, (pad + 4, 0, pad + W - 4, H))
    m = m.filter(ImageFilter.GaussianBlur(3))
    Image.composite(sahne, yumusak, m).save(FOTO / "ekran-sahne.png")


def slayt(ad, baslik, hap, vurgu="#22D3EE", W=1600, H=900):
    ff = "\n".join(
        f"@font-face{{font-family:'Poppins';font-weight:{w};src:url('{(FONT / f'poppins-{s}-{w}-normal.woff2').as_uri()}') format('woff2');"
        f"unicode-range:{r};}}"
        for w in (600, 700) for s, r in (("latin", "U+0000-00FF,U+0131,U+2000-206F"), ("latin-ext", "U+0100-02BA,U+1E00-1E9F")))
    html = f"""<!doctype html><html><head><meta charset="utf-8"><style>{ff}
html,body{{margin:0;width:{W}px;height:{H}px;overflow:hidden}}
body{{font-family:'Poppins';position:relative;
  background:radial-gradient(ellipse 70% 75% at 50% 72%,#3D8EFF 0%,#1F7BFF 34%,#1D75F2 50%,rgba(19,26,43,0) 92%),
    radial-gradient(ellipse 60% 75% at 6% 100%,{vurgu} 0%,rgba(19,26,43,0) 72%),
    linear-gradient(180deg,#06070C 0%,#131A2B 30%,#131A2B 100%)}}
.nokta{{position:absolute;top:0;bottom:0;width:420px;background-image:radial-gradient(rgba(34,211,238,.55) 3px,transparent 3.6px);
  background-size:18px 18px}}
.nokta.sol{{left:0;-webkit-mask-image:linear-gradient(to right,#000,transparent)}}
.nokta.sag{{right:0;-webkit-mask-image:linear-gradient(to left,#000,transparent)}}
.cerceve{{position:absolute;inset:44px 56px;border:6px solid #FFFFFF;border-radius:10px;
  box-shadow:0 0 18px 4px #22D3EE,inset 0 0 18px 4px #22D3EE}}
.ic{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:34px}}
.plaka{{background:#06070C;padding:24px 44px;border-radius:18px;box-shadow:0 0 0 3px #232A3B}}
.ic img{{width:460px;display:block;filter:drop-shadow(0 0 10px rgba(255,255,255,.35))}}
h1{{margin:0;color:#FFFFFF;font-weight:700;font-size:112px;line-height:1.16;text-align:center;letter-spacing:-.01em;
  text-shadow:0 4px 0 #131A2B,0 0 24px rgba(6,7,12,.45)}}
.hap{{background:#22D3EE;color:#131A2B;font-weight:700;font-size:58px;letter-spacing:.12em;padding:14px 58px;border-radius:999px;
  box-shadow:0 0 0 5px #FFFFFF,0 0 28px 6px #22D3EE}}
</style></head><body><div class="nokta sol"></div><div class="nokta sag"></div><div class="cerceve"></div>
<div class="ic"><div class="plaka"><img src="{LOGO}" alt="PiXeL"></div><h1>{baslik}</h1><div class="hap">{hap}</div></div></body></html>"""
    yol = BURADA / f"ekran-{ad}.html"
    yol.write_text(html, encoding="utf-8")
    subprocess.run(["python3", H2P, str(yol), str(FOTO / f"ekran-{ad}.png"), "--genislik", str(W), "--yukseklik", str(H)],
                   check=True, capture_output=True)


if __name__ == "__main__":
    tanitim_duz()
    slayt("kafe", "Birlikte izleme<br>deneyimi.", "BÜYÜK EKRAN", "#22D3EE")
    slayt("showroom", "İçerikleriniz<br>ön planda.", "TANITIM • DUYURU", "#8B5CF6")
    print("ok")
