#!/usr/bin/env python3
"""PiXeL v4 — 5 Instagram görseli (1080×1350). Tek brief: karar.md (metinler kilitli, düzen §5, kabul K1–K11).

Sıra: python3 medya_isle_v4.py && python3 uret_v4.py && python3 karsilastirma_v4.py
Her HTML'de öz-denetim (body[data-qa]): taşma, yan kenar 72 px, alt öğe ≤ 1290, metin çakışması, başlık = 2 satır,
92 px punto, 2. satır rengi, Poppins yüklü mü, fotoğraf 1080×710 ve yerinde mi.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

BURADA = Path(__file__).resolve().parent
V4 = BURADA.parent
MARKA = Path("/home/user/skills/ajans-hafiza/markalar/pixel")
LOGO = (MARKA / "logo-pixel-acik.svg").as_uri()
FONT = MARKA / "fontlar"
FOTO = BURADA / "foto"
H2P = "/home/user/skills/plugins/sanal-reklam-ajansi/skills/reklam-ajansi/scripts/html_to_png.py"

# pixel.md HEX'leri — yalnız bunlar
ZEMIN, KART, CHIP, CIZGI = "#06070C", "#0F121B", "#151A27", "#232A3B"
MAVI, VURGU, CAM, MOR = "#1F7BFF", "#3D8EFF", "#22D3EE", "#8B5CF6"
METIN, GOVDE, SOLUK = "#FFFFFF", "#CFD6E6", "#9AA4BD"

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


# ---- Kod plakası: 5×7 nokta-matris, logonun modülü (nokta/adım 0,84, köşe %12), glif yüksekliği 40 px ----
GLIF = {
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "-": ["00000", "00000", "00000", "01110", "00000", "00000", "00000"],
    "0": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],   # oval, eğik çizgisiz
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "3": ["01110", "10001", "00001", "00110", "00001", "10001", "01110"],   # klasik 5×7 (inceleme-4 not 4)
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
}
RENK = {"P": GOVDE, "X": MAVI, "-": GOVDE}


def plaka_svg(kod, glif_y=40.0):
    adim = glif_y / 7
    kare = adim * 0.84
    rx = kare * 0.12
    o = (adim - kare) / 2
    rects, x = [], 0
    for k in kod:
        renk = RENK.get(k, METIN)
        for yy, satir in enumerate(GLIF[k]):
            for xx, c in enumerate(satir):
                if c == "1":
                    rects.append(f'<rect x="{(x + xx) * adim + o:.2f}" y="{yy * adim + o:.2f}" width="{kare:.2f}" '
                                 f'height="{kare:.2f}" rx="{rx:.2f}" fill="{renk}"/>')
        x += 6                                       # 5 sütun glif + 1 sütun boşluk (tabular)
    w = (x - 1) * adim
    return (f'<svg width="{w:.1f}" height="{glif_y:.1f}" viewBox="0 0 {w:.1f} {glif_y:.1f}" role="img" '
            f'aria-label="{kod}">{"".join(rects)}</svg>')


WA_PATH = re.search(r'd="([^"]+)"', (BURADA / "whatsapp-simpleicons-cc0.svg").read_text()).group(1)
IG_PATH = re.search(r'd="([^"]+)"', (BURADA / "instagram-simpleicons-cc0.svg").read_text()).group(1)
WA = f'<svg class="gl" viewBox="0 0 24 24" aria-label="WhatsApp"><path fill="{GOVDE}" d="{WA_PATH}"/></svg>'
IG = f'<svg class="gl" viewBox="0 0 24 24" aria-label="Instagram"><path fill="{GOVDE}" d="{IG_PATH}"/></svg>'
TIK = (f'<svg viewBox="0 0 20 20"><path d="M4 10.5l4 4 8-9" fill="none" stroke="{CAM}" '
       f'stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>')
G = "rgba(6,7,12,"  # #06070C

CSS = f"""
{font_face()}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1080px;height:1350px;overflow:hidden}}
body{{background:{ZEMIN};font-family:'Poppins',sans-serif;color:{METIN};position:relative;-webkit-font-smoothing:antialiased}}
.mor{{position:absolute;left:-340px;bottom:-320px;width:900px;height:800px;pointer-events:none;z-index:1;
  background:radial-gradient(closest-side,rgba(139,92,246,.20),rgba(139,92,246,.06) 55%,rgba(139,92,246,0))}}
/* üst bant 0–132 */
.ust{{position:absolute;left:0;top:0;width:1080px;height:132px;background:{ZEMIN};z-index:3}}
.ust img{{position:absolute;left:72px;top:52px;height:40px;width:auto;display:block}}
.ddn{{position:absolute;left:259px;top:52px;height:40px;line-height:40px;font-weight:500;font-size:16px;
  letter-spacing:.22em;color:{SOLUK};white-space:nowrap}}
.slogan{{position:absolute;right:72px;top:52px;height:40px;line-height:40px;font-weight:700;font-size:24px;
  color:{METIN};white-space:nowrap}}
/* kahraman fotoğraf 132–842 */
.foto{{position:absolute;left:0;top:132px;width:1080px;height:710px;overflow:hidden;z-index:2}}
.foto img{{display:block;width:1080px;height:710px}}
.foto::after{{content:'';position:absolute;inset:0;
  background:linear-gradient(180deg,{G}0) 0px,{G}0) 468px,{G}.85) 588px,{G}1) 710px)}}
.yan-sol,.yan-sag{{position:absolute;top:0;bottom:0;width:330px;z-index:1}}
.yan-sol{{left:0;background:linear-gradient(90deg,{G}.97) 0px,{G}.95) 165px,{G}0) 330px)}}
.yan-sag{{right:0;background:linear-gradient(270deg,{G}.97) 0px,{G}.95) 165px,{G}0) 330px)}}
.plaka{{position:absolute;right:72px;top:164px;z-index:4;background:rgba(15,18,27,.8);border:1px solid {CIZGI};
  border-radius:10px;padding:14px 18px;line-height:0}}
.plaka svg{{display:block}}
/* metin akışı: tek sütun, sabit bölge yükseklikleri (karar §5.1) */
.akis{{position:absolute;left:72px;top:646px;width:936px;z-index:5;display:flex;flex-direction:column}}
.etiket{{height:34px;line-height:34px;font-weight:700;font-size:28px;letter-spacing:.12em;color:{CAM};
  text-transform:uppercase;white-space:nowrap;text-shadow:0 0 3px {G}.85),0 2px 12px {G}.95),0 0 30px {G}.85)}}
h1{{margin-top:20px;height:200px;font-weight:700;font-size:92px;line-height:1.05;letter-spacing:-.01em;white-space:nowrap}}
h1 span{{display:block}}
h1 .v{{color:{VURGU}}}
.govde{{margin-top:24px;height:81px;font-weight:400;font-size:30px;line-height:1.35;color:{GOVDE};overflow:hidden}}
.chipler{{margin-top:19px;height:46px;display:flex;gap:12px}}
.chip{{height:46px;background:{CHIP};border:1px solid {CIZGI};border-radius:999px;padding:0 22px 0 16px;
  font-weight:500;font-size:24px;line-height:44px;color:{GOVDE};display:flex;align-items:center;gap:10px;white-space:nowrap}}
.chip svg{{width:20px;height:20px;flex:none}}
.surec{{margin-top:15px;height:64px;background:{KART};border:1px solid {CIZGI};border-radius:16px;position:relative;
  overflow:hidden;display:flex;align-items:center;padding:0 28px;gap:22px}}
.surec::before{{content:'';position:absolute;left:0;right:0;top:0;height:3px;background:{MAVI}}}
.adim{{display:flex;align-items:baseline;gap:12px;white-space:nowrap;padding-top:3px}}
.adim b{{font-weight:700;font-size:26px;color:{CAM}}}
.adim span{{font-weight:500;font-size:24px;color:{METIN}}}
.surec .ok{{font-weight:500;font-size:24px;color:{SOLUK};padding-top:3px}}
.cta{{margin-top:24px;align-self:flex-start;height:64px;background:{MAVI};border-radius:999px;padding:0 34px 0 36px;
  font-weight:700;font-size:30px;line-height:64px;color:{METIN};display:flex;align-items:center;gap:16px;white-space:nowrap}}
.surec+.cta{{margin-top:16px}}
.k05 .ayrac{{margin-top:12px}}
.kodsatir{{margin-top:12px;height:26px;line-height:26px;font-weight:500;font-size:22px;color:{SOLUK};white-space:nowrap}}
.kodsatir b{{font-weight:700;color:{METIN}}}
.ayrac{{margin-top:18px;height:1px;background:{CIZGI};flex:none}}
.iletisim{{margin-top:13px;height:30px;display:flex;align-items:center;justify-content:space-between;
  font-weight:400;font-size:26px;line-height:30px;color:{GOVDE};white-space:nowrap}}
.iletisim .g{{display:flex;align-items:center;gap:10px}}
.gl{{width:26px;height:26px;display:block;flex:none}}
.beyan{{margin-top:8px;height:22px;line-height:22px;font-size:18px;color:{SOLUK};white-space:nowrap}}
.beyan.yok{{visibility:hidden}}
.serit{{position:absolute;left:0;right:0;bottom:0;height:5px;z-index:6;background:linear-gradient(90deg,{MAVI},{CAM} 50%,{MOR})}}
#qa{{position:absolute;z-index:9;left:0;right:0;top:0;font:700 22px monospace;color:#fff;background:#d00;white-space:pre-wrap;padding:10px}}
#qa:empty{{display:none}}
"""

QA_JS = """
<script>
Promise.all([400,500,700].map(function(w){return document.fonts.load(w+' 40px Poppins','AağşİıçöüĞŞâ');})).then(function(){return document.fonts.ready;}).then(function(){
 return Promise.all([].slice.call(document.images).map(function(i){return i.complete?1:new Promise(function(r){i.onload=i.onerror=r;});}));
}).then(function(){
  var h=[];
  var qa=[].slice.call(document.querySelectorAll('.qa'));
  qa.forEach(function(e){
    var n=e.dataset.ad;
    var fs=parseFloat(getComputedStyle(e).fontSize)||0;
    if(e.scrollHeight>e.clientHeight+0.2*fs+1||e.scrollWidth>e.clientWidth+1) h.push('TASMA '+n+' '+[e.scrollWidth,e.clientWidth,e.scrollHeight,e.clientHeight]);
    var r=e.getBoundingClientRect();
    if(e.dataset.metin){ if(r.left<71.5||r.right>1008.5) h.push('YAN KENAR '+n+' '+Math.round(r.left)+'-'+Math.round(r.right));
      if(r.bottom>1290.5) h.push('ALT SINIR '+n+' '+Math.round(r.bottom)); }
    /* metin içeriği kutunun içinde mi (gerçek mürekkep genişliği) */
    if(e.dataset.metin){ var rg=document.createRange(); rg.selectNodeContents(e); var rr=rg.getBoundingClientRect();
      if(rr.right>r.right+1||rr.left<r.left-1) h.push('METIN KUTU DISI '+n+' '+Math.round(rr.right)+'>'+Math.round(r.right)); }
  });
  var m=qa.filter(function(e){return e.dataset.metin;});
  for(var i=0;i<m.length;i++)for(var j=i+1;j<m.length;j++){
    if(m[i].contains(m[j])||m[j].contains(m[i])) continue;
    var a=m[i].getBoundingClientRect(),b=m[j].getBoundingClientRect();
    if(a.left<b.right&&b.left<a.right&&a.top<b.bottom&&b.top<a.bottom) h.push('CAKISMA '+m[i].dataset.ad+' x '+m[j].dataset.ad);
  }
  var t=document.querySelector('h1'), cs=getComputedStyle(t);
  if(cs.fontSize!='92px') h.push('BASLIK PUNTO '+cs.fontSize);
  var sp=t.querySelectorAll('span'); if(sp.length!=2) h.push('BASLIK SATIR '+sp.length);
  [].forEach.call(sp,function(s){var rg=document.createRange();rg.selectNodeContents(s); if(rg.getClientRects().length!=1) h.push('BASLIK SATIR KIRILDI');});
  if(getComputedStyle(sp[1]).color!='rgb(61, 142, 255)') h.push('2. SATIR RENGI '+getComputedStyle(sp[1]).color);
  if(getComputedStyle(sp[0]).color!='rgb(255, 255, 255)') h.push('1. SATIR RENGI');
  var rg0=document.createRange(); rg0.selectNodeContents(sp[0]); var r0=rg0.getClientRects()[0];
  var im=document.querySelector('.foto img'), ir=im.getBoundingClientRect();
  if(im.naturalWidth!=1080||im.naturalHeight!=710||ir.left!=0||ir.top!=132||ir.width!=1080||ir.height!=710) h.push('FOTO 1080x710 DEGIL');
  var pl=document.querySelector('.plaka').getBoundingClientRect();
  if(Math.abs(pl.right-1008)>0.5||Math.abs(pl.top-164)>0.5) h.push('PLAKA KONUM '+pl.right+','+pl.top);
  if(!document.fonts.check('700 40px Poppins','ğşİıçöüâ')) h.push('FONT YUKLENMEDI');
  var son=0; m.forEach(function(e){ if(getComputedStyle(e).visibility!='hidden') son=Math.max(son,e.getBoundingClientRect().bottom);});
  document.getElementById('qa').textContent=h.join('\\n');
  var B=document.body;
  B.setAttribute('data-qa', h.length?'HATA':'TEMIZ');
  B.setAttribute('data-qa-detay', h.join(' | '));
  B.setAttribute('data-h1-ust', Math.round(t.getBoundingClientRect().top));
  B.setAttribute('data-h1-satir1-kutu', Math.round(r0.top)+'-'+Math.round(r0.bottom));
  B.setAttribute('data-govde-satir', Math.round(document.querySelector('.govde').scrollHeight/40.5));
  B.setAttribute('data-son-alt', Math.round(son));
  B.setAttribute('data-cta', Math.round(document.querySelector('.cta').getBoundingClientRect().top)+'-'+Math.round(document.querySelector('.cta').getBoundingClientRect().bottom));
  B.setAttribute('data-plaka', Math.round(pl.width)+'x'+Math.round(pl.height));
});
</script>
"""

# ---- karar.md §2–§3 birebir ----
GORSELLER = [
    dict(no=1, etiket="REKLAM VE İÇERİK", b1="Ekran boşsa", b2="duvardır.",
         govde="PiXeL ekranlarında reklam verin; tasarım ve video prodüksiyonunu ajans ekibimiz üstlenebilir.",
         chip=["Grafik tasarım", "Video prodüksiyon"], cta="Reklam alanı için yazın", slogan=True, beyan=False, yan=True),
    dict(no=2, etiket="ETKİNLİK KİRALAMA", b1="Salon kararır,", b2="ekran başlar.",
         govde="Lansman, zirve ve tüm organizasyonlar için sahne LED ekranı kiralayın; kurulum ve teknik destek dahil.",
         chip=["Kurulum dahil", "Teknik destek dahil"], cta="Etkinliğinizi anlatın", beyan=True),
    dict(no=3, etiket="İŞLETMELERE SATIŞ", b1="Işık da bir", b2="malzemedir.",
         govde="İç ve dış mekân için LED ekranınızı satın alın; keşif ücretsiz, kurulum ve teknik destek dahil.",
         chip=["İç ve dış mekân", "Ücretsiz keşif"], cta="Ücretsiz keşif isteyin", beyan=True),
    dict(no=4, etiket="LED TOTEM", b1="İlk selamı", b2="ekran verir.",
         govde="Lansman ve zirvelerde misafiri kapıda karşılayan, tekerlekli ve portatif LED totemler.",
         chip=["Tekerlekli, portatif", "Lansman ve zirve"], cta="Totem için yazın", beyan=True),  # müdür inceleme-6: ekran içeriği dolguyla düzenlendi
    dict(no=5, etiket="KEŞİF VE KURULUM", b1="Yer seçimi", b2="tasarımdır.",
         govde="Kayseri merkezliyiz; satış ve kiralamada 81 ilde randevuyla çalışıyoruz.",
         surec=["Ücretsiz keşif", "Kurulum", "Teknik destek"], cta="Keşif randevusu alın", slogan=True, beyan=True),
]


def sayfa(d):
    kod = f"PX-{d['no']:02d}"
    foto = (FOTO / f"v4-{d['no']:02d}.jpg").as_uri()
    yan = '<div class="yan-sol"></div><div class="yan-sag"></div>' if d.get("yan") else ""
    slogan = '<div class="slogan qa" data-ad="slogan">Görünürlük Gelecektir.</div>' if d.get("slogan") else ""
    if d.get("surec"):
        parcalar = []
        for i, a in enumerate(d["surec"]):
            if i:
                parcalar.append('<span class="ok">→</span>')
            parcalar.append(f'<div class="adim"><b>{i + 1}</b><span>{a}</span></div>')
        orta = f'<div class="surec qa" data-ad="surec" data-metin="1">{"".join(parcalar)}</div>'
    else:
        orta = ('<div class="chipler">' + "".join(
            f'<div class="chip qa" data-ad="chip{i}" data-metin="1">{TIK}{c}</div>' for i, c in enumerate(d["chip"]))
            + "</div>")
    beyan = ('<div class="beyan qa" data-ad="beyan" data-metin="1">Ekran içerikleri temsilîdir.</div>' if d["beyan"]
             else '<div class="beyan yok"></div>')
    return f"""<!doctype html><html lang="tr"><head><meta charset="utf-8">
<title>PiXeL v4 — {kod}</title><style>{CSS}</style></head><body class="k{d['no']:02d}">
<div class="ust"><img class="qa" data-ad="logo" src="{LOGO}" alt="PiXeL">
  <div class="ddn qa" data-ad="ddn">DIGITAL DISPLAY NETWORK</div>{slogan}</div>
<div class="foto"><img src="{foto}" alt="">{yan}</div>
<div class="plaka qa" data-ad="plaka">{plaka_svg(kod)}</div>
<div class="mor"></div>
<div class="akis">
  <div class="etiket qa" data-ad="etiket" data-metin="1">{d['etiket']}</div>
  <h1 class="qa" data-ad="baslik" data-metin="1"><span>{d['b1']}</span><span class="v">{d['b2']}</span></h1>
  <p class="govde qa" data-ad="govde" data-metin="1">{d['govde']}</p>
  {orta}
  <div class="cta qa" data-ad="cta" data-metin="1">{d['cta']}<span>→</span></div>
  <div class="kodsatir qa" data-ad="kodsatir" data-metin="1">WhatsApp referans kodu: <b>{kod}</b></div>
  <div class="ayrac"></div>
  <div class="iletisim qa" data-ad="iletisim" data-metin="1"><span class="g">{WA}<span>0532 696 72 99</span></span>
    <span>info@pixelxnetwork.com</span><span class="g">{IG}<span>@pixelxnetwork</span></span></div>
  {beyan}
</div>
<div class="serit"></div>
<div id="qa"></div>
{QA_JS}
</body></html>"""


def qa_oku(html):
    r = subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                        "--window-size=1080,1350", "--virtual-time-budget=6000", "--dump-dom", html.as_uri()],
                       capture_output=True, text=True, timeout=120)
    m = re.search(r"<body([^>]*)>", r.stdout)
    return dict(re.findall(r'data-([\w-]+)="([^"]*)"', m.group(1))) if m else {"qa": "OKUNAMADI"}


if __name__ == "__main__":
    secim = [int(a) for a in sys.argv[1:]] or [1, 2, 3, 4, 5]
    hata, rapor = 0, {}
    for d in GORSELLER:
        if d["no"] not in secim:
            continue
        yol = BURADA / f"pixel-v4-{d['no']:02d}.html"
        yol.write_text(sayfa(d), encoding="utf-8")
        png = V4 / f"pixel-v4-{d['no']:02d}.png"
        subprocess.run(["python3", H2P, str(yol), str(png), "--genislik", "1080", "--yukseklik", "1350"],
                       check=True, capture_output=True)
        q = qa_oku(yol)
        hata += q.get("qa") != "TEMIZ"
        rapor[png.name] = q
        print(f"{png.name}: {q}")
    (BURADA / "qa_sonuc.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=1))
    sys.exit(1 if hata else 0)
