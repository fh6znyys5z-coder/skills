#!/usr/bin/env python3
"""PiXeL v2 — kurumsal kimlikle 5 Instagram görseli (1080x1350).

Tek gerçek kaynak: ajans-hafiza/markalar/pixel.md (ölçülmüş kılavuz).
Kullanım: python3 uret.py   -> kaynak/pixel-v2-0N.html üretir.
Render:   html_to_png.py kaynak/pixel-v2-0N.html pixel-v2-0N.png
Her HTML'de yerleşik taşma/çakışma kontrolü vardır (#qa öğesi; hata varsa görselde kırmızı bant).
"""
import random
from pathlib import Path

BURADA = Path(__file__).resolve().parent
MARKA = Path("/home/user/skills/ajans-hafiza/markalar/pixel")
LOGO = (MARKA / "logo-pixel-acik.svg").as_uri()
FONT = MARKA / "fontlar"

# --- Ölçülmüş renkler (pixel.md) ---
ZEMIN, KART, CHIP, CIZGI, SONUK = "#06070C", "#0F121B", "#151A27", "#232A3B", "#131A2B"
MAVI, VURGU, CAM, MOR, PEMBE = "#1F7BFF", "#3D8EFF", "#22D3EE", "#8B5CF6", "#EC4899"
D_MAVI, D_CAM, D_MOR = "#1D75F2", "#20C8E2", "#8457EA"  # desen kareleri
METIN, GOVDE, SOLUK = "#FFFFFF", "#CFD6E6", "#9AA4BD"

LATIN = ("U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, "
         "U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD")
LATIN_EXT = ("U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, "
             "U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C0, "
             "U+2113, U+2C60-2C7F, U+A720-A7FF")


def font_face():
    out = []
    for w in (400, 500, 600, 700):
        for ad, rng in (("latin", LATIN), ("latin-ext", LATIN_EXT)):
            uri = (FONT / f"poppins-{ad}-{w}-normal.woff2").as_uri()
            out.append(f"@font-face{{font-family:'Poppins';font-style:normal;font-weight:{w};"
                       f"font-display:block;src:url('{uri}') format('woff2');unicode-range:{rng};}}")
    return "\n".join(out)


CSS = f"""
{font_face()}
*{{box-sizing:border-box}}
html,body{{margin:0;width:1080px;height:1350px;overflow:hidden}}
body{{background:{ZEMIN};font-family:'Poppins',sans-serif;color:{METIN};position:relative;
  -webkit-font-smoothing:antialiased}}
.isik-sag{{position:absolute;right:-260px;top:-300px;width:900px;height:820px;pointer-events:none;
  background:radial-gradient(closest-side,rgba(31,123,255,.30),rgba(31,123,255,.10) 55%,rgba(31,123,255,0))}}
.isik-sol{{position:absolute;left:-320px;bottom:-300px;width:860px;height:760px;pointer-events:none;
  background:radial-gradient(closest-side,rgba(139,92,246,.22),rgba(139,92,246,.07) 55%,rgba(139,92,246,0))}}
.noktalar{{position:absolute;right:56px;top:146px;width:300px;height:100px;pointer-events:none;
  background-image:radial-gradient(rgba(61,142,255,.30) 1.6px,transparent 1.9px);background-size:24px 24px;
  -webkit-mask-image:linear-gradient(to left,#000 30%,transparent)}}
.serit{{position:absolute;left:0;right:0;bottom:0;height:7px;
  background:linear-gradient(90deg,{MAVI},{CAM} 50%,{MOR})}}
.sayfa{{position:relative;z-index:1;height:1350px;padding:62px 72px 0;display:flex;flex-direction:column}}
header{{display:flex;align-items:center}}
header img{{height:40px;width:auto;display:block}}
.ddn{{margin-left:30px;font-weight:500;font-size:16px;letter-spacing:.22em;color:{SOLUK}}}
.sayfa-no{{margin-left:auto;font-weight:700;font-size:20px;letter-spacing:.08em;color:{CAM}}}
.ayrac{{height:1px;background:{CIZGI};margin-top:30px;flex:none}}
main{{flex:1;min-height:0;display:flex;flex-direction:column;padding-top:50px}}
.etiket{{font-weight:700;font-size:21px;letter-spacing:.14em;color:{CAM};text-transform:uppercase;line-height:1.3}}
h1{{margin:18px 0 0;padding:0 0 18px;font-weight:700;font-size:98px;line-height:1.05;letter-spacing:-.025em;max-width:936px}}
h1 em{{font-style:normal;color:{VURGU}}}
.alt{{margin:6px 0 0;font-weight:400;font-size:30px;line-height:1.45;color:{GOVDE};max-width:900px}}
.gorsel{{flex:1;min-height:0;margin-top:40px;display:flex;align-items:center;justify-content:center;position:relative}}
.cta-satir{{margin-top:38px;display:flex;align-items:center;gap:28px;flex:none}}
.cta{{background:{MAVI};color:#fff;font-weight:600;font-size:27px;line-height:1;padding:22px 36px;
  border-radius:999px;white-space:nowrap;display:flex;align-items:center;gap:16px}}
.cta .ok{{font-weight:500}}
.slogan{{margin-left:auto;text-align:right}}
.slogan small{{display:block;font-weight:500;font-size:17px;color:{SOLUK};letter-spacing:.02em}}
.slogan b{{display:block;font-weight:700;font-size:25px;margin-top:4px}}
footer{{margin-top:40px;border-top:1px solid {CIZGI};padding:24px 0 62px;display:flex;
  justify-content:space-between;font-size:20px;color:{GOVDE};flex:none;white-space:nowrap}}
/* LED kare ızgarası */
.led{{display:grid;flex:none}}
.led i{{display:block;background:{SONUK};border-radius:12%}}
.ekran{{background:{KART};border:1px solid {CIZGI};border-radius:18px;padding:22px;flex:none;position:relative}}
.ekran-ic{{border-radius:8px;overflow:hidden;background-size:cover;background-position:center}}
.chipler{{display:flex;flex-wrap:wrap;gap:14px;margin-top:26px}}
.chip{{background:{CHIP};border:1px solid {CIZGI};border-radius:999px;padding:12px 24px 12px 20px;
  font-size:23px;color:{GOVDE};display:flex;align-items:center;gap:12px;white-space:nowrap}}
.chip svg{{width:20px;height:20px;flex:none}}
.adimlar{{display:grid;grid-template-columns:1fr 1fr;gap:22px;width:100%}}
.adim{{background:{KART};border:1px solid {CIZGI};border-radius:18px;padding:30px 30px 32px;position:relative;overflow:hidden}}
.adim::before{{content:'';position:absolute;left:0;right:0;top:0;height:5px;background:var(--c)}}
.adim .no{{font-weight:700;font-size:19px;letter-spacing:.16em;color:{SOLUK}}}
.adim .rakam{{font-weight:700;font-size:64px;line-height:1;margin-top:16px}}
.adim .ad{{font-weight:500;font-size:27px;line-height:1.3;color:{METIN};margin-top:14px}}
#qa{{position:absolute;z-index:9;left:0;right:0;top:0;font:700 22px monospace;color:#fff;background:#d00;
  white-space:pre-wrap;padding:10px}}
#qa:empty{{display:none}}
"""

TIK = (f'<svg viewBox="0 0 20 20"><path d="M4 10.5l4 4 8-9" fill="none" stroke="{CAM}" '
       f'stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>')

ILETISIM = ["0532 696 72 99", "info@pixelxnetwork.com", "www.pixelxnetwork.com", "@pixelxnetwork"]

QA_JS = """
<script>
Promise.all([400,500,600,700].map(function(w){return document.fonts.load(w+' 40px Poppins','AağşİıçöüĞŞ');})).then(function(){return document.fonts.ready;}).then(function(){
  var h=[], W=1080, H=1350, K=60;
  var qa=[].slice.call(document.querySelectorAll('.qa'));
  qa.forEach(function(e){
    var n=e.dataset.ad||e.tagName;
    var tol=e.tagName=='H1'?parseFloat(getComputedStyle(e).fontSize)*0.06:1; /* H1: Poppins glif metrigi satir kutusunu ~4px asiyor (gorsel kesilme yok) */
    if(e.scrollHeight>e.clientHeight+tol||e.scrollWidth>e.clientWidth+1) h.push('TASMA '+n+' '+[e.scrollWidth,e.clientWidth,e.scrollHeight,e.clientHeight]);
    var r=e.getBoundingClientRect();
    if(r.left<K-0.5||r.top<K-0.5||r.right>W-K+0.5||r.bottom>H-K+0.5) h.push('GUVENLI ALAN '+n+' '+[r.left,r.top,r.right,r.bottom].map(Math.round));
  });
  for(var i=0;i<qa.length;i++)for(var j=i+1;j<qa.length;j++){
    if(qa[i].contains(qa[j])||qa[j].contains(qa[i])) continue;
    var a=qa[i].getBoundingClientRect(),b=qa[j].getBoundingClientRect();
    if(a.left<b.right&&b.left<a.right&&a.top<b.bottom&&b.top<a.bottom) h.push('CAKISMA '+(qa[i].dataset.ad||'')+' x '+(qa[j].dataset.ad||''));
  }
  var t=document.querySelector('h1'); var lh=parseFloat(getComputedStyle(t).lineHeight);
  var sat=Math.round(t.getBoundingClientRect().height/lh); if(sat>2) h.push('BASLIK '+sat+' SATIR');
  var g=document.querySelector('.gorsel'), gr=g.getBoundingClientRect();
  [].slice.call(g.children).forEach(function(c){var r=c.getBoundingClientRect();
    if(r.top<gr.top-0.5||r.bottom>gr.bottom+0.5||r.left<gr.left-0.5||r.right>gr.right+0.5) h.push('GORSEL TASIYOR '+Math.round(r.height)+'>'+Math.round(gr.height));});
  var ok=document.fonts.check('700 40px Poppins','ğşİıçöü'); if(!ok) h.push('FONT YUKLENMEDI');
  document.getElementById('qa').textContent=h.join('\\n');
  document.body.setAttribute('data-qa', h.length?'HATA':'TEMIZ');
  document.body.setAttribute('data-baslik-satir', sat);
  document.body.setAttribute('data-gorsel-h', Math.round(gr.height));
});
</script>
"""


def led(sutun, satir, hucre, bosluk, renk_fn, sinif="led", stil=""):
    kareler = []
    for y in range(satir):
        for x in range(sutun):
            r = renk_fn(x, y)
            kareler.append(f'<i style="background:{r}"></i>' if r else "<i></i>")
    return (f'<div class="{sinif}" style="grid-template-columns:repeat({sutun},{hucre}px);'
            f'grid-auto-rows:{hucre}px;gap:{bosluk}px;{stil}">{"".join(kareler)}</div>')


def sacilmis(tohum, oran=0.36, renkler=(D_MAVI, D_MAVI, D_MAVI, D_CAM, D_MOR)):
    rnd = random.Random(tohum)
    cache = {}

    def f(x, y):
        if (x, y) not in cache:
            cache[(x, y)] = rnd.choice(renkler) if rnd.random() < oran else (
                "#0F1422" if rnd.random() < 0.35 else None)
        return cache[(x, y)]
    return f


# ---------- görsel blokları ----------
def gorsel_01():
    # Belgenin kapağındaki serbest LED kare duvarı (sayfa-1) — portreye uyarlanmış
    return led(9, 5, 88, 18, sacilmis(7, 0.40))


KALP = ["011000110",
        "111101111",
        "111111111",
        "111111111",
        "011111110",
        "001111100",
        "000111000",
        "000010000"]


def gorsel_02():
    # Salon ekranı: LED kalbi (ileride ekran içine çift fotoğrafı/video karesi konabilir)
    S, R, ox, oy = 17, 9, 4, 1
    parilti = {(5, 2), (10, 3), (7, 5)}

    def f(x, y):
        yy, xx = y - oy, x - ox
        if 0 <= yy < len(KALP) and 0 <= xx < 9 and KALP[yy][xx] == "1":
            if (x, y) in parilti:
                return D_CAM
            return D_MAVI if xx <= 4 else D_MOR
        return None
    ekran = led(S, R, 42, 8, f)
    return f'<div class="ekran"><div class="ekran-ic">{ekran}</div></div>'


RAKAM = {
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
}


def gorsel_03():
    # Vitrin ekranı: LED kareleriyle "7/24" (logodaki beyaz + mavi kuralı)
    metin = "7/24"
    S, R = 25, 9
    harita = {}
    x0 = 1
    for k in metin:
        for yy, satir in enumerate(RAKAM[k]):
            for xx, c in enumerate(satir):
                if c == "1":
                    harita[(x0 + xx, 1 + yy)] = MAVI if k == "/" else "#FFFFFF"
        x0 += 6
    rnd = random.Random(3)

    def f(x, y):
        if (x, y) in harita:
            return harita[(x, y)]
        return "#0F1422" if rnd.random() < 0.25 else None
    ekran = led(S, R, 30, 5.5, f)
    return f'<div class="ekran"><div class="ekran-ic">{ekran}</div></div>'


def gorsel_04():
    # Sahne: ortada sahne arkası ekranı, iki yanda dikey yan ekranlar
    def dalga(sutun_ofset, toplam):
        rnd = random.Random(40 + sutun_ofset)

        def f(x, y):
            gx = x + sutun_ofset
            t = gx / toplam
            renk = D_MAVI if t < 0.4 else (D_CAM if t < 0.62 else D_MOR)
            # yukarıdan inen ışık dalgası
            esik = 0.55 + 0.35 * ((gx * 7 + y * 3) % 5) / 5
            return renk if rnd.random() < (0.62 if y >= 2 else 0.35) * esik else None
        return f
    h, g = 34, 7
    yan_sol = led(3, 8, h, g, dalga(0, 21))
    orta = led(13, 7, h, g, dalga(4, 21))
    yan_sag = led(3, 8, h, g, dalga(18, 21))
    return f'''<div style="display:flex;align-items:flex-end;gap:22px">
      <div class="ekran" style="padding:16px">{yan_sol}</div>
      <div class="ekran" style="padding:18px;margin-bottom:34px">{orta}</div>
      <div class="ekran" style="padding:16px">{yan_sag}</div></div>'''


def gorsel_05():
    adimlar = [("Keşif ve ihtiyaç analizi", MAVI), ("Teklif ve doğru ekran seçimi", CAM),
               ("Kurulum ve test", MOR), ("Etkinlik boyunca teknik destek", PEMBE)]
    kartlar = "".join(
        f'<div class="adim qa" data-ad="adim{i}" style="--c:{c}"><div class="no">ADIM</div>'
        f'<div class="rakam">0{i}</div><div class="ad">{a}</div></div>'
        for i, (a, c) in enumerate(adimlar, 1))
    return f'<div class="adimlar">{kartlar}</div>'


def chipler(liste):
    return '<div class="chipler">' + "".join(
        f'<div class="chip qa" data-ad="chip{i}">{TIK}{c}</div>' for i, c in enumerate(liste)) + "</div>"


SLOGAN = '<div class="slogan qa" data-ad="slogan"><small>PiXeL</small><b>Görünürlük Gelecektir.</b></div>'

GORSELLER = [
    dict(no=1, etiket="01 / LED EKRAN KİRALAMA &amp; SATIŞ", baslik="Sahneniz <em>parlasın.</em>",
         alt="Etkinliğiniz için kiralayın, işletmeniz için satın alın. Kurulum ve teknik destek bizden.",
         gorsel=gorsel_01, cta="Teklif için DM'den yazın", slogan=True),
    dict(no=2, etiket="02 / DÜĞÜN · NİŞAN · KINA", baslik="En özel gününüz<br><em>dev ekranda.</em>",
         alt="Fotoğraflarınız, videolarınız ve canlı yayın; salonun her köşesinden görünsün.",
         gorsel=gorsel_02, cta="Tarihinizi şimdi ayırtın"),
    dict(no=3, etiket="03 / İŞLETMELER İÇİN SATIŞ", baslik="Vitrininiz <em>7/24</em><br>reklam yapsın.",
         alt="Kampanyanızı saniyeler içinde güncelleyin. Mağaza, restoran ve AVM'ler için iç ve dış mekân LED ekranlar.",
         gorsel=gorsel_03, cta="Ücretsiz keşif isteyin"),
    dict(no=4, etiket="04 / KONSER · FUAR · KURUMSAL", baslik="Büyük sahne,<br><em>dev ekran.</em>",
         alt="Ekibimiz etkinlik boyunca yanınızda.",
         ek=chipler(["Sahne arkası", "Yan ekranlar", "Modüler kurulum"]),
         gorsel=gorsel_04, cta="Etkinliğinizi anlatın"),
    dict(no=5, etiket="05 / NASIL ÇALIŞIYORUZ?", baslik="Siz anlatın,<br><em>biz kuralım.</em>",
         alt=None, gorsel=gorsel_05, cta="DM / WhatsApp'tan teklif alın", slogan=True),
]


def sayfa(d):
    alt = f'<p class="alt qa" data-ad="alt">{d["alt"]}</p>' if d.get("alt") else ""
    ek = d.get("ek", "")
    slogan = SLOGAN if d.get("slogan") else ""
    iletisim = "".join(f'<span class="qa" data-ad="ilt{i}">{t}</span>' for i, t in enumerate(ILETISIM))
    return f"""<!doctype html><html lang="tr"><head><meta charset="utf-8">
<title>PiXeL v2 — {d['no']:02d}</title><style>{CSS}</style></head><body>
<div class="isik-sag"></div><div class="isik-sol"></div><div class="noktalar"></div>
<div class="sayfa">
  <header><img class="qa" data-ad="logo" src="{LOGO}" alt="PiXeL">
    <span class="ddn qa" data-ad="ddn">DIGITAL DISPLAY NETWORK</span>
    <span class="sayfa-no qa" data-ad="sayfano">{d['no']:02d} / 05</span></header>
  <div class="ayrac"></div>
  <main>
    <div class="etiket qa" data-ad="etiket">{d['etiket']}</div>
    <h1 class="qa" data-ad="baslik">{d['baslik']}</h1>
    {alt}{ek}
    <div class="gorsel">{d['gorsel']()}</div>
    <div class="cta-satir"><div class="cta qa" data-ad="cta">{d['cta']}<span class="ok">→</span></div>{slogan}</div>
  </main>
  <footer>{iletisim}</footer>
</div>
<div class="serit"></div>
<div id="qa"></div>
{QA_JS}
</body></html>"""


if __name__ == "__main__":
    for d in GORSELLER:
        yol = BURADA / f"pixel-v2-{d['no']:02d}.html"
        yol.write_text(sayfa(d), encoding="utf-8")
        print(yol)
