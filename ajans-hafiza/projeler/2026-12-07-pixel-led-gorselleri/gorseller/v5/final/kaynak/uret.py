#!/usr/bin/env python3
"""PiXeL v5 FINAL — 3D plakalar + tipografi (varyant A, müdür kararı inceleme-7/8). Kaynak: tipografi/kaynak/uret.py.
(1080×1350).

Mantık: tipografi katmanı render'dan BAĞIMSIZ, şeffaf (alfa) bir bindirmedir. Arka plan değişir, bindirme değişmez.
    1) seri.json + varyant → HTML (kaynak/html/)            — metin karar.md ile harf harf aynı
    2) HTML → şeffaf PNG (render.mjs, Playwright)          → bindirme/pixel-v5-0N-<V>.png
    3) arka plan + bindirme (alfa birleştirme)            → maket/pixel-v5-0N-<V>.png
    4) öz-denetim: taşma, güvenli kenar, çakışma, 2 satır başlık, font, ve ARKA PLANA GÖRE KONTRAST → qa.json
    5) karsilastirma-<V>.png (390 px telefon ölçeğinde 5 kare) + negatif-alan/0N.png (3D ekibine rezerv bölgeler)

Kullanım:
    python3 uret.py                                   # yer tutucu sahnelerle (../yer-tutucu)
    python3 uret.py --arka-plan /yol/plakalar         # 3D plakalar gelince: klasörde 01..05 adlı görseller
    python3 uret.py --arka-plan /yol --varyant A --kare 03 04
Arka plan dosyası: klasörde adı "0N" sayısını ayrı bir parça olarak içeren ilk .png/.jpg/.exr-dışı görsel
(ör. 03.png, plaka-03.png, pixel-v5-03-render.jpg). Boyut 1080×1350 değilse ortadan kırpılarak sığdırılır (uyarı verilir).
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

KAYNAK = Path(__file__).resolve().parent
KOK = KAYNAK.parent                                    # gorseller/v5/final
MARKA = Path("/home/user/skills/ajans-hafiza/markalar/pixel")
FONT = MARKA / "fontlar"
W, H = 1080, 1350
KENAR = 72                                             # yan güvenli kenar (pixel.md: geniş kenar boşluğu)
UST_SINIR, ALT_SINIR = 56, 1294

# pixel.md HEX'leri — yalnız bunlar (alfa ile inceltme serbest, yeni ton yok)
P = dict(ZEMIN="#06070C", CIZGI="#232A3B", MAVI="#1F7BFF", VURGU="#3D8EFF", CAM="#22D3EE",
         METIN="#FFFFFF", GOVDE="#CFD6E6", SOLUK="#9AA4BD")
TEMA = {
    "koyu": dict(metin=P["METIN"], vurgu=P["VURGU"], etiket=P["CAM"], govde=P["GOVDE"], soluk=P["SOLUK"],
                 cizgi="rgba(207,214,230,.30)", ok=P["CAM"], piksel=P["MAVI"],
                 logo=MARKA / "logo-pixel-acik.svg", folyo=dict(P=P["GOVDE"], X=P["MAVI"], d=P["METIN"])),
    # Açık zemin (05 beyaz stüdyo): camgöbeği ve #9AA4BD beyazda okunmaz → mavi ve #232A3B (ikisi de kılavuzda)
    "acik": dict(metin=P["ZEMIN"], vurgu=P["MAVI"], etiket=P["MAVI"], govde=P["CIZGI"], soluk=P["CIZGI"],
                 cizgi="rgba(35,42,59,.35)", ok=P["MAVI"], piksel=P["MAVI"],
                 logo=MARKA / "logo-pixel-koyu.svg", folyo=dict(P=P["CIZGI"], X=P["MAVI"], d=P["ZEMIN"])),
}
BASLIK_PX = 100                                        # beş karede aynı punto (seri değişmezi)

LATIN = ("U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, "
         "U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD")
LATIN_EXT = ("U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, "
             "U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C0, "
             "U+2113, U+2C60-2C7F, U+A720-A7FF")


def font_face():
    out = []
    for w in (400, 500, 700):
        for ad, rng in (("latin", LATIN), ("latin-ext", LATIN_EXT)):
            uri = (FONT / f"poppins-{ad}-{w}-normal.woff2").as_uri()
            out.append(f"@font-face{{font-family:'Poppins';font-style:normal;font-weight:{w};"
                       f"font-display:block;src:url('{uri}') format('woff2');unicode-range:{rng};}}")
    return "\n".join(out)


# ---- Nokta-matris folyo (varyant B): logo modülü (nokta/adım 0,84, köşe %12), karar.md §5.3 glifleri ----
GLIF = {
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "-": ["00000", "00000", "00000", "01110", "00000", "00000", "00000"],
    "0": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "3": ["01110", "10001", "00001", "00110", "00001", "10001", "01110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
}


def folyo_svg(kod, renk, glif_y=22.0):
    adim = glif_y / 7
    kare, o = adim * 0.84, adim * 0.08
    rects, x = [], 0
    for k in kod:
        c = renk["P"] if k in "P-" else renk["X"] if k == "X" else renk["d"]
        for yy, satir in enumerate(GLIF[k]):
            for xx, v in enumerate(satir):
                if v == "1":
                    rects.append(f'<rect x="{(x + xx) * adim + o:.2f}" y="{yy * adim + o:.2f}" width="{kare:.2f}" '
                                 f'height="{kare:.2f}" rx="{kare * 0.12:.2f}" fill="{c}"/>')
        x += 6
    w = (x - 1) * adim
    return (f'<svg data-qa="folyo" width="{w:.1f}" height="{glif_y:.1f}" viewBox="0 0 {w:.1f} {glif_y:.1f}" '
            f'role="img" aria-label="{kod}">{"".join(rects)}</svg>')


def glif_yolu(ad):
    return re.search(r'd="([^"]+)"', (KAYNAK / ad).read_text()).group(1)


WA_D, IG_D = glif_yolu("whatsapp-simpleicons-cc0.svg"), glif_yolu("instagram-simpleicons-cc0.svg")
OK_SVG = ('<svg class="ok" viewBox="0 0 30 16" aria-hidden="true"><path d="M1 8h26M20 1.5 27 8l-7 6.5" '
          'fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="square"/></svg>')

QA_JS = """
window.qa = () => {
  const r = {};
  document.querySelectorAll('[data-qa]').forEach(e => {
    const b = e.getBoundingClientRect();
    let mw = b.width, mx = b.left;
    if (e.tagName === 'SPAN' || e.tagName === 'P') {        // metnin gerçek genişliği (blok değil)
      const rg = document.createRange(); rg.selectNodeContents(e);
      const t = rg.getBoundingClientRect(); mw = t.width; mx = t.left;
    }
    r[e.dataset.qa] = {x: Math.round(mx), y: Math.round(b.top), w: Math.round(mw), h: Math.round(b.height),
      tasma: e.scrollWidth > e.clientWidth + 1,   // dikey: Poppins iniş/çıkışı 1.0 satır kutusunu doğal taşar; satır sayısıyla denetlenir
      satir: Math.round(b.height / parseFloat(getComputedStyle(e).lineHeight || b.height))};
  });
  const yk = new Set([...document.fonts].filter(f => f.family.replace(/['"]/g,'') === 'Poppins' && f.status === 'loaded').map(f => String(f.weight)));
  r._font = ['400','500','700'].every(w => yk.has(w));
  r._sayfa = {w: document.documentElement.scrollWidth, h: document.documentElement.scrollHeight};
  return r;
};
"""


def html_yaz(k, seri, varyant):
    t = dict(TEMA[k["tema"]])
    if k.get("logo") == "beyaz":                     # resmî tek renk beyaz SVG (02: mavi X üst rayda ışıkla yarışıyor)
        t["logo"] = MARKA / "logo-pixel-tek-renk-beyaz.svg"
    ust_pay, alt_pay = {"ust": (0, 1), "orta": (1, 1.25), "alt": (1, 0)}[k["yuva"]]
    blok_stil = ""
    if k.get("baslik_y") is not None:                  # 3D negatif alan koordinatı verilmişse
        blok_stil = f"position:absolute;left:{KENAR}px;top:{k['baslik_y']}px;"
    ic = seri["iletisim"]
    sag_ust = (folyo_svg(k["kod"], t["folyo"]) if varyant == "B"
               else "")
    kural = '<i class="kural"></i>' if varyant == "A" else '<i class="esnek"></i>'
    alt_kural = ""                                     # FINAL: alt kıl çizgi kaldırıldı (05'te maket kenarına teğet düşüyordu)
    cta_on = '<i class="piksel"></i>' if varyant == "B" else ""
    return f"""<!doctype html><html lang="tr"><head><meta charset="utf-8"><style>
{font_face()}
*{{box-sizing:border-box}}
html,body{{margin:0;width:{W}px;height:{H}px;background:transparent;overflow:hidden}}
body{{position:relative;font-family:'Poppins';display:flex;flex-direction:column;padding:60px {KENAR}px 60px;
  -webkit-font-smoothing:antialiased;text-rendering:geometricPrecision;color:{t['metin']}}}
p,h1{{margin:0}}
.ust{{display:flex;align-items:center;gap:24px;height:40px;flex:none}}
.ust img{{height:34px;display:block}}
.ddn{{font:500 14px/1 'Poppins';letter-spacing:.3em;color:{t['soluk']};white-space:nowrap}}
.kural{{flex:1;height:1px;background:{t['cizgi']};margin-left:8px}}
.esnek{{flex:1}}
.bosluk-ust{{flex:{ust_pay}}} .bosluk-alt{{flex:{alt_pay}}}
.yuva-ust .blok{{margin-top:120px}}
.blok{{max-width:{k['sutun']}px;flex:none;{blok_stil}}}
.etiket{{display:flex;align-items:center;gap:16px;font:700 22px/1 'Poppins';letter-spacing:.16em;color:{t['etiket']};
  margin-bottom:30px;white-space:nowrap}}
.A .etiket::before{{content:'';width:40px;height:2px;background:currentColor;flex:none}}
.B .etiket::before{{content:'';width:14px;height:14px;border-radius:1.7px;background:currentColor;flex:none}}
h1{{font:700 {BASLIK_PX}px/1.0 'Poppins';letter-spacing:-.025em}}
h1 span{{display:block;white-space:nowrap;line-height:1.0}}
.s1{{color:{t['metin']}}} .s2{{color:{t['vurgu']}}}
.alt{{flex:none;display:flex;flex-direction:column;margin-top:64px}}
.cta-satir{{display:flex;flex-direction:column;align-items:flex-start;gap:10px}}
.cta{{display:flex;align-items:center;gap:16px;font:700 34px/1.15 'Poppins';letter-spacing:-.01em;
  color:{t['metin']};white-space:nowrap}}
.ok{{width:30px;height:16px;color:{t['ok']};flex:none;margin-top:2px}}
.piksel{{width:16px;height:16px;border-radius:2px;background:{t['piksel']};flex:none}}
.kod{{font:500 20px/1.2 'Poppins';color:{t['soluk']};white-space:nowrap}}
.kod b{{font-weight:700;color:{t['metin']};letter-spacing:.02em}}
.kural-alt{{height:1px;background:{t['cizgi']};margin-top:28px}}
.iletisim{{display:flex;justify-content:space-between;align-items:center;margin-top:40px;
  font:400 22px/1.2 'Poppins';color:{t['govde']};white-space:nowrap}}
.B .iletisim{{margin-top:30px}}
.iletisim span{{display:inline-flex;align-items:center;gap:10px}}
.gl{{width:22px;height:22px;flex:none}}
.beyan{{margin-top:16px;font:400 18px/1.2 'Poppins';color:{t['soluk']};white-space:nowrap}}
</style><script>{QA_JS}</script></head>
<body class="{varyant} yuva-{k['yuva']}" data-kare="{k['no']}">
<header class="ust"><img data-qa="logo" src="{t['logo'].as_uri()}" alt="PiXeL">
  <p class="ddn" data-qa="ddn">DIGITAL DISPLAY NETWORK</p>{kural}{sag_ust}</header>
<div class="bosluk-ust"></div>
<section class="blok" data-qa="blok">
  <p class="etiket" data-qa="etiket">{k['etiket']}</p>
  <h1><span class="s1" data-qa="baslik1">{k['baslik'][0]}</span><span class="s2" data-qa="baslik2">{k['baslik'][1]}</span></h1>
</section>
<div class="bosluk-alt"></div>
<footer class="alt">
  <div class="cta-satir">
    <p class="cta" data-qa="cta">{cta_on}{k['cta']}{OK_SVG}</p>
    <p class="kod" data-qa="kod">WhatsApp referans kodu: <b>{k['kod']}</b></p>
  </div>
  {alt_kural}
  <div class="iletisim" data-qa="iletisim">
    <span><svg class="gl" viewBox="0 0 24 24" aria-label="WhatsApp"><path fill="{t['govde']}" d="{WA_D}"/></svg>{ic['telefon']}</span>
    <span>{ic['eposta']}</span>
    <span><svg class="gl" viewBox="0 0 24 24" aria-label="Instagram"><path fill="{t['govde']}" d="{IG_D}"/></svg>{ic['instagram']}</span>
  </div>
  <p class="beyan" data-qa="beyan">{seri['beyan']}</p>
</footer>
</body></html>"""


# ---------------------------------------------------------------- arka plan
def arka_plan_bul(klasor: Path, no: str):
    rx = re.compile(rf"(^|[^0-9]){no}([^0-9]|$)")
    adaylar = sorted(p for p in klasor.iterdir()
                     if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp") and rx.search(p.stem))
    return adaylar[0] if adaylar else None


def sigdir(im: Image.Image):
    im = im.convert("RGB")
    if im.size == (W, H):
        return im, None
    s = max(W / im.width, H / im.height)
    im2 = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x0, y0 = (im2.width - W) // 2, (im2.height - H) // 2
    return im2.crop((x0, y0, x0 + W, y0 + H)), f"{im.width}×{im.height} → ortadan kırpıldı (ölçek {s:.2f})"


# ---------------------------------------------------------------- kontrast (WCAG göreli parlaklık)
def lum(rgb):
    c = np.asarray(rgb, np.float64) / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return c[..., 0] * 0.2126 + c[..., 1] * 0.7152 + c[..., 2] * 0.0722


def hex_rgb(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def kontrast(bg: np.ndarray, kutu, renk, acik_metin: bool):
    x, y, w, h = kutu
    parca = bg[max(0, y):y + h, max(0, x):x + w]
    if parca.size == 0:
        return None
    L = lum(parca)
    Lt = lum(np.array(hex_rgb(renk)))
    if acik_metin:                                  # açık yazı: en kötü durum = arka planın en parlak %5'i
        Lb = np.percentile(L, 95)
        return round(float((Lt + 0.05) / (Lb + 0.05)), 2)
    Lb = np.percentile(L, 5)                        # koyu yazı: arka planın en karanlık %5'i
    return round(float((Lb + 0.05) / (Lt + 0.05)), 2)


def denetle(k, varyant, q, bg):
    t = TEMA[k["tema"]]
    sorun = []
    if not q.get("_font"):
        sorun.append("Poppins yüklenmedi")
    if q["_sayfa"]["w"] > W or q["_sayfa"]["h"] > H:
        sorun.append(f"sayfa taşıyor {q['_sayfa']}")
    metinler = ["logo", "ddn", "etiket", "baslik1", "baslik2", "cta", "kod", "iletisim", "beyan"] + \
               (["folyo"] if varyant == "B" else [])
    for a in metinler:
        e = q[a]
        if e["tasma"]:
            sorun.append(f"{a}: kutu içinde taşma")
        if e["x"] < KENAR - 1 or e["x"] + e["w"] > W - KENAR + 1:
            sorun.append(f"{a}: yan güvenli kenar dışında (x={e['x']}, sağ={e['x'] + e['w']})")
        if e["y"] < UST_SINIR or e["y"] + e["h"] > ALT_SINIR:
            sorun.append(f"{a}: dikey sınır dışında (y={e['y']}–{e['y'] + e['h']})")
    for a in ("baslik1", "baslik2"):
        if q[a]["satir"] != 1:
            sorun.append(f"{a}: {q[a]['satir']} satır (1 olmalı)")
        if q[a]["w"] > k["sutun"] + 1:
            sorun.append(f"{a}: sütundan geniş ({q[a]['w']} > {k['sutun']})")
    for i, a in enumerate(metinler):                  # çakışma
        for b in metinler[i + 1:]:
            A, B = q[a], q[b]
            if A["x"] < B["x"] + B["w"] and B["x"] < A["x"] + A["w"] and A["y"] < B["y"] + B["h"] and B["y"] < A["y"] + A["h"]:
                sorun.append(f"çakışma: {a} × {b}")
    # kontrast: büyük yazı (başlık, CTA) ≥ 3, küçük yazı ≥ 4.5
    acik = k["tema"] == "koyu"
    knt = {}
    for a, renk, esik in (("baslik1", t["metin"], 3), ("baslik2", t["vurgu"], 3), ("etiket", t["etiket"], 3),
                          ("cta", t["metin"], 3), ("kod", t["soluk"], 4.5), ("iletisim", t["govde"], 4.5),
                          ("beyan", t["soluk"], 4.5)):
        e = q[a]
        oran = kontrast(bg, (e["x"], e["y"], e["w"], e["h"]), renk, acik)
        knt[a] = oran
        if oran is not None and oran < esik:
            sorun.append(f"kontrast düşük: {a} {oran}:1 (eşik {esik}) — 3D'den bu bölgede negatif alan iste, gradyan ekleme")
    return sorun, knt


def rezerv(q, pad=24):
    """3D ekibine verilecek tipografi rezerv bölgeleri (x0, y0, x1, y1)."""
    def kutu(adlar):
        xs = [q[a]["x"] for a in adlar]; ys = [q[a]["y"] for a in adlar]
        x1 = [q[a]["x"] + q[a]["w"] for a in adlar]; y1 = [q[a]["y"] + q[a]["h"] for a in adlar]
        return [max(0, min(xs) - pad), max(0, min(ys) - pad), min(W, max(x1) + pad), min(H, max(y1) + pad)]
    ust = kutu(["logo", "ddn"]); ust[2] = W - KENAR + pad        # A kıl çizgisi / B folyo sağ kenara uzanır
    return {"ust_ray": ust, "baslik": kutu(["etiket", "baslik1", "baslik2"]),
            "alt_ray": kutu(["cta", "kod", "iletisim", "beyan"])}


def font(boy):
    try:
        return ImageFont.truetype("DejaVuSans.ttf", boy)
    except OSError:
        return ImageFont.load_default()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arka-plan", default=str(KOK.parent / "son"), help="01..05 adlı yazısız plakaların klasörü")
    ap.add_argument("--varyant", nargs="+", default=["A"], choices=["A", "B"])
    ap.add_argument("--kare", nargs="+", default=None)
    ap.add_argument("--maket", default=str(KOK))
    a = ap.parse_args()

    seri = json.loads((KAYNAK / "seri.json").read_text())
    kareler = [k for k in seri["kareler"]
               if (k["no"] in a.kare if a.kare else not k.get("seri_disi"))]   # inceleme-12: 03 seri dışı
    bg_klasor = Path(a.arka_plan).resolve()
    htmld, bind, maket = KAYNAK / "html", KAYNAK / "bindirme", Path(a.maket).resolve()
    neg = KAYNAK / "negatif-alan"
    for d in (htmld, bind, maket, neg):
        d.mkdir(parents=True, exist_ok=True)

    isler = []
    for k in kareler:
        for v in a.varyant:
            h = htmld / f"pixel-v5-{k['no']}-{v}.html"
            h.write_text(html_yaz(k, seri, v), encoding="utf-8")
            isler.append({"html": str(h), "png": str(bind / f"pixel-v5-{k['no']}-{v}.png"), "w": W, "h": H})
    (htmld / "isler.json").write_text(json.dumps(isler))
    sonuc_yol = htmld / "sonuc.json"
    subprocess.run(["node", str(KAYNAK / "render.mjs"), str(htmld / "isler.json"), str(sonuc_yol)], check=True)
    olcum = json.loads(sonuc_yol.read_text())

    rapor = {"arka_plan": str(bg_klasor), "kareler": {}}
    for k in kareler:
        yol = arka_plan_bul(bg_klasor, k["no"])
        if not yol:
            print(f"⚠ {k['no']}: arka plan yok ({bg_klasor}) — atlandı"); continue
        bg, uyari = sigdir(Image.open(yol))
        bg_np = np.asarray(bg)
        for v in a.varyant:
            png = str(bind / f"pixel-v5-{k['no']}-{v}.png")
            q = olcum[png]
            ov = Image.open(png).convert("RGBA")
            out = Image.alpha_composite(bg.convert("RGBA"), ov).convert("RGB")
            hedef = maket / f"pixel-v5-{k['no']}.png"
            out.save(hedef)
            sorun, knt = denetle(k, v, q, bg_np)
            rz = rezerv(q)
            rapor["kareler"][f"{k['no']}-{v}"] = {"arka_plan": str(yol), "olcek_uyarisi": uyari,
                                                  "kontrast": knt, "rezerv": rz,
                                                  "durum": "TEMİZ" if not sorun else "SORUN", "sorunlar": sorun}
            print(f"{k['no']}-{v}: {'TEMİZ' if not sorun else 'SORUN'} {sorun if sorun else ''} kontrast={knt}")
            if v == a.varyant[0]:                      # negatif alan haritası (3D ekibi için)
                g = bg.convert("RGBA"); kat = Image.new("RGBA", g.size, (0, 0, 0, 0)); d = ImageDraw.Draw(kat)
                for ad, (x0, y0, x1, y1) in rz.items():
                    d.rectangle([x0, y0, x1, y1], fill=(236, 72, 153, 70), outline=(236, 72, 153, 255), width=3)
                    d.text((x0 + 8, y0 + 6), f"{ad}  x{x0}–{x1}  y{y0}–{y1}", fill=(255, 255, 255, 255), font=font(18))
                Image.alpha_composite(g, kat).convert("RGB").save(neg / f"{k['no']}.png")

    # seri değişmezleri (beş kare aynı elden): başlık x, alt ray y'leri, üst ray y'leri aynı
    if not a.kare:
        alanlar = ["logo", "etiket", "cta", "kod", "iletisim", "beyan"]
        ref = olcum[str(bind / f"pixel-v5-{kareler[0]['no']}-A.png")]
        seri_sorun = []
        for k in kareler[1:]:
            q = olcum[str(bind / f"pixel-v5-{k['no']}-A.png")]
            for f in alanlar:
                dy = abs(q[f]["y"] - ref[f]["y"]) if f not in ("etiket",) else 0
                dx = q[f]["x"] - ref[f]["x"]
                if dy > 1 or abs(dx) > 1:                 # kod sağa hizalı: sağ kenar karşılaştırılır
                    seri_sorun.append(f"{k['no']}.{f} seri dışında (dx={dx}, dy={dy})")
            if q["baslik1"]["x"] != ref["baslik1"]["x"] or q["baslik1"]["h"] != ref["baslik1"]["h"]:
                seri_sorun.append(f"{k['no']}: başlık ekseni/puntosu farklı")
        rapor["seri"] = {"durum": "TEMİZ" if not seri_sorun else "SORUN", "sorunlar": seri_sorun}
        print("seri:", rapor["seri"])
        if seri_sorun:
            rapor["kareler"][f"{kareler[0]['no']}-A"]["durum"] = "SORUN"

    seri_kare = [k for k in seri["kareler"] if not k.get("seri_disi")]
    dosyalar = [d for d in (maket / f"pixel-v5-{k['no']}.png" for k in seri_kare) if d.exists()]
    if len(dosyalar) == len(seri_kare):
        # telefon-390: akıştaki gerçek boy (390 pt genişlik, 4:5 → 390×488), 1:1 piksel
        for ad, tw, ara in (("telefon-390.png", 390, 20), ("karsilastirma.png", 540, 24)):
            th = round(tw * H / W)
            c = Image.new("RGB", (len(dosyalar) * (tw + ara) + ara, th + 2 * ara), P["ZEMIN"])
            for i, d in enumerate(dosyalar):
                c.paste(Image.open(d).resize((tw, th), Image.LANCZOS), (ara + i * (tw + ara), ara))
            c.save(maket / ad)
    (KOK / "qa.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=1), encoding="utf-8")
    kotu = [n for n, r in rapor["kareler"].items() if r["durum"] != "TEMİZ"]
    print("öz-denetim:", "hepsi TEMİZ" if not kotu else f"SORUNLU: {kotu}")
    return 1 if kotu else 0


if __name__ == "__main__":
    sys.exit(main())
