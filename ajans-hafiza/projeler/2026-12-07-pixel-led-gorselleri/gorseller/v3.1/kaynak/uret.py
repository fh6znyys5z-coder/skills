#!/usr/bin/env python3
"""PiXeL v3.1 — gerçek kimlik + gerçek medya ile 5 Instagram görseli (1080x1350); inceleme-4 revizyonu.

Tek gerçek kaynak: ajans-hafiza/markalar/pixel.md · metinler: metinler-v3.md (Öneri C, SON HALİ + koordinatör düzeltmesi) · plan-v3.md
Sıra (inceleme-4 not 5): 01 Ekranda reklam · 02 Etkinlik kiralama · 03 İşletmelere satış · 04 Sahadan işler · 05 Süreç
Sıra: python3 ekran_icerik.py && python3 medya_isle.py && python3 uret.py   (HTML + PNG + QA)
Her HTML'de yerleşik öz-denetim (body[data-qa]): taşma, güvenli alan, çakışma, başlık ≤ 2 satır,
görsel alanına sığma, fotoğraf büyütme ≤ 1,2×, görsel–CTA aralığı 48 ± 8 px, Poppins yüklü mü.
"""
import re
import subprocess
import sys
from pathlib import Path

BURADA = Path(__file__).resolve().parent
V3 = BURADA.parent
MARKA = Path("/home/user/skills/ajans-hafiza/markalar/pixel")
LOGO = (MARKA / "logo-pixel-acik.svg").as_uri()
FONT = MARKA / "fontlar"
FOTO = BURADA / "foto"
H2P = "/home/user/skills/plugins/sanal-reklam-ajansi/skills/reklam-ajansi/scripts/html_to_png.py"

# --- Ölçülmüş renkler (pixel.md) — yalnız bunlar ---
ZEMIN, KART, CHIP, CIZGI, SONUK = "#06070C", "#0F121B", "#151A27", "#232A3B", "#131A2B"
MAVI, VURGU, CAM, MOR, PEMBE = "#1F7BFF", "#3D8EFF", "#22D3EE", "#8B5CF6", "#EC4899"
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


# ---------------- LED nokta-matris kod yazısı (özgün 5x7 ızgara; logo kopyalanmadı) ----------------
# Nokta biçimi kılavuzdaki LED dili: yuvarlatılmış kare, nokta/adım 0,84, köşe %12.
# X, logodaki X'ten farklı çizildi (ikinci ve altıncı satırda içe kırılan kollar).
GLIF = {
    "3": ["01110", "10001", "00001", "00110", "00001", "10001", "01110"],   # klasik 5x7 "3" (inceleme-4 not 4)
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "X": ["10001", "01010", "01010", "00100", "01010", "01010", "10001"],
    "0": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],   # eğik çizgisiz sıfır
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
}


def led_kod(metin, adim=10.3):
    """'38 PX 01' -> SVG. Harf arası 1 sütun, kelime arası 3 sütun, çevrede 1 sütun/satır sönük kenar."""
    sutunlar = []  # (x, renk) listeleri
    x = 1
    yanik = {}
    for i, k in enumerate(metin):
        if k == " ":
            x += 2  # (1 harf arası zaten eklendi) -> toplam 3
            continue
        renk = MAVI if k == "X" else METIN
        for yy, satir in enumerate(GLIF[k]):
            for xx, c in enumerate(satir):
                if c == "1":
                    yanik[(x + xx, 1 + yy)] = renk
        x += 6
    S, R = x, 9  # son harften sonra 1 sütun boşluk kenar olur
    kare = adim * 0.84
    rx = kare * 0.12
    o = (adim - kare) / 2
    rects = []
    for yy in range(R):
        for xx in range(S):
            r = yanik.get((xx, yy), SONUK)
            rects.append(f'<rect x="{xx*adim+o:.2f}" y="{yy*adim+o:.2f}" width="{kare:.2f}" height="{kare:.2f}" '
                         f'rx="{rx:.2f}" fill="{r}"/>')
    w, h = S * adim, R * adim
    return (f'<svg class="led-kod" width="{w:.1f}" height="{h:.1f}" viewBox="0 0 {w:.1f} {h:.1f}" '
            f'role="img" aria-label="{metin}">{"".join(rects)}</svg>')


# WhatsApp glifi: Simple Icons (CC0) resmî şekil, tek renk #CFD6E6 — yeniden çizilmedi
WA_PATH = re.search(r'd="([^"]+)"', (BURADA / "whatsapp-simpleicons-cc0.svg").read_text()).group(1)
WA = f'<svg class="wa" viewBox="0 0 24 24" aria-label="WhatsApp"><path fill="{GOVDE}" d="{WA_PATH}"/></svg>'
# Instagram glifi: Simple Icons (CC0) resmî şekil, tek renk #CFD6E6
IG_PATH = re.search(r'd="([^"]+)"', (BURADA / "instagram-simpleicons-cc0.svg").read_text()).group(1)
IG = f'<svg class="wa" viewBox="0 0 24 24" aria-label="Instagram"><path fill="{GOVDE}" d="{IG_PATH}"/></svg>'

CSS = f"""
{font_face()}
*{{box-sizing:border-box}}
html,body{{margin:0;width:1080px;height:1350px;overflow:hidden}}
body{{background:{ZEMIN};font-family:'Poppins',sans-serif;color:{METIN};position:relative;-webkit-font-smoothing:antialiased}}
.isik-sag{{position:absolute;right:-260px;top:-300px;width:900px;height:820px;pointer-events:none;
  background:radial-gradient(closest-side,rgba(31,123,255,.30),rgba(31,123,255,.10) 55%,rgba(31,123,255,0))}}
.isik-sol{{position:absolute;left:-320px;bottom:-300px;width:860px;height:760px;pointer-events:none;
  background:radial-gradient(closest-side,rgba(139,92,246,.22),rgba(139,92,246,.07) 55%,rgba(139,92,246,0))}}
.noktalar{{position:absolute;right:56px;top:140px;width:300px;height:96px;pointer-events:none;
  background-image:radial-gradient(rgba(61,142,255,.30) 1.6px,transparent 1.9px);background-size:24px 24px;
  -webkit-mask-image:linear-gradient(to left,#000 30%,transparent)}}
.serit{{position:absolute;left:0;right:0;bottom:0;height:7px;background:linear-gradient(90deg,{MAVI},{CAM} 50%,{MOR})}}
.sayfa{{position:relative;z-index:1;height:1350px;padding:60px 72px 0;display:flex;flex-direction:column}}
header{{display:flex;align-items:center;flex:none}}
header img{{height:40px;width:auto;display:block}}
.ddn{{margin-left:30px;font-weight:500;font-size:16px;letter-spacing:.22em;color:{SOLUK}}}
.ayrac{{height:1px;background:{CIZGI};margin-top:26px;flex:none}}
main{{flex:1;min-height:0;display:flex;flex-direction:column;padding-top:38px}}
.etiket{{font-weight:700;font-size:21px;letter-spacing:.14em;color:{CAM};text-transform:uppercase;line-height:1.3;flex:none}}
h1{{margin:12px 0 0;padding:0 0 16px;font-weight:700;font-size:92px;line-height:1.04;letter-spacing:-.025em;max-width:936px;flex:none}}
h1 em{{font-style:normal;color:{VURGU}}}
.alt{{margin:0;font-weight:400;font-size:28px;line-height:1.42;color:{GOVDE};max-width:936px;flex:none}}
.gorsel{{flex:1;min-height:0;margin-top:34px;display:flex;position:relative}}
.cta-satir{{margin-top:48px;display:flex;align-items:center;gap:28px;flex:none}}
.cta{{background:{MAVI};color:#fff;font-weight:600;font-size:27px;line-height:1;padding:22px 36px;
  border-radius:999px;white-space:nowrap;display:flex;align-items:center;gap:16px}}
.cta .ok{{font-weight:500}}
.slogan{{margin-left:auto;text-align:right}}
.slogan small{{display:block;font-weight:500;font-size:17px;color:{SOLUK};letter-spacing:.02em}}
.slogan b{{display:block;font-weight:700;font-size:25px;margin-top:4px}}
footer{{margin-top:32px;border-top:1px solid {CIZGI};padding:20px 0 60px;flex:none}}
.iletisim{{display:flex;align-items:center;justify-content:space-between;font-size:22px;color:{GOVDE};white-space:nowrap}}
footer .tel{{display:flex;align-items:center;gap:10px}}
.beyan{{margin-top:6px;font-size:18px;line-height:1.3;color:{SOLUK};white-space:nowrap}}
.beyan.yok{{visibility:hidden}}
footer .wa{{width:22px;height:22px;flex:none;display:block}}
/* fotoğraf kartı */
.foto{{position:relative;border-radius:16px;border:1px solid {CIZGI};overflow:hidden;background:{KART};min-height:0}}
.foto img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block}}
/* kod paneli (ekran künyesi) */
.kod{{background:{KART};border:1px solid {CIZGI};border-radius:14px;padding:14px 16px 13px;display:inline-flex;
  flex-direction:column;gap:10px;flex:none}}
.kod svg{{display:block}}
.kod-ad{{font-weight:700;font-size:16px;letter-spacing:.14em;color:{SOLUK};line-height:1.2;white-space:nowrap}}
.foto .kod{{position:absolute;left:18px;top:18px;z-index:2;box-shadow:0 6px 24px rgba(6,7,12,.55)}}
/* chip */
.chipler{{display:flex;flex-wrap:wrap;gap:14px;margin-top:22px;flex:none}}
.chip{{background:{CHIP};border:1px solid {CIZGI};border-radius:999px;padding:11px 22px 11px 18px;
  font-size:22px;color:{GOVDE};display:flex;align-items:center;gap:12px;white-space:nowrap}}
.chip svg{{width:20px;height:20px;flex:none}}
/* yan sütunlu düzen: fotoğraf + künye sütunu (kod paneli + liste kartı) */
.yan{{width:452px;flex:none;margin-left:24px;display:flex;flex-direction:column;gap:14px;min-height:0}}
.yan .kod{{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:16px;padding:14px 10px}}
.yan .kod-ad{{text-align:center;font-size:17px}}
.yan .chipler{{flex:none;flex-direction:column;flex-wrap:nowrap;margin-top:0;gap:0;background:{KART};border:1px solid {CIZGI};
  border-radius:16px;overflow:hidden}}
.yan .chip{{height:72px;flex:none;background:none;border:0;border-radius:0;padding:0 24px;font-size:24px}}
.yan .chip+.chip{{border-top:1px solid {CIZGI}}}
.izgara{{flex:1;display:grid;gap:12px;min-width:0}}
/* süreç adımları (05) */
.adimlar{{flex:none;display:flex;flex-direction:column;gap:10px;min-height:0}}
.adim{{height:72px;flex:none;background:{KART};border:1px solid {CIZGI};border-radius:16px;padding:0 26px;position:relative;
  overflow:hidden;display:flex;align-items:center;gap:20px}}
.adim::before{{content:'';position:absolute;left:0;top:0;bottom:0;width:5px;background:var(--c)}}
.adim .rakam{{font-weight:700;font-size:34px;line-height:1;color:var(--c);flex:none}}
.adim .ad{{font-weight:600;font-size:27px;line-height:1.2;color:{METIN};white-space:nowrap}}
.adim .ok{{margin-left:auto;font-weight:500;font-size:26px;color:{SOLUK}}}
#qa{{position:absolute;z-index:9;left:0;right:0;top:0;font:700 22px monospace;color:#fff;background:#d00;white-space:pre-wrap;padding:10px}}
#qa:empty{{display:none}}
"""

TIK = (f'<svg viewBox="0 0 20 20"><path d="M4 10.5l4 4 8-9" fill="none" stroke="{CAM}" '
       f'stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>')

QA_JS = """
<script>
Promise.all([400,500,600,700].map(function(w){return document.fonts.load(w+' 40px Poppins','AağşİıçöüĞŞ');})).then(function(){return document.fonts.ready;}).then(function(){
 var imgs=[].slice.call(document.images);
 return Promise.all(imgs.map(function(i){return i.complete?1:new Promise(function(r){i.onload=i.onerror=r;});}));
}).then(function(){
  var h=[], W=1080, H=1350, K=60;
  var qa=[].slice.call(document.querySelectorAll('.qa'));
  qa.forEach(function(e){
    var n=e.dataset.ad||e.tagName;
    var tol=e.tagName=='H1'?parseFloat(getComputedStyle(e).fontSize)*0.06:1;
    if(e.scrollHeight>e.clientHeight+tol||e.scrollWidth>e.clientWidth+1) h.push('TASMA '+n+' '+[e.scrollWidth,e.clientWidth,e.scrollHeight,e.clientHeight]);
    var r=e.getBoundingClientRect();
    if(r.left<K-0.5||r.top<K-0.5||r.right>W-K+0.5||r.bottom>H-K+0.5) h.push('GUVENLI ALAN '+n+' '+[r.left,r.top,r.right,r.bottom].map(Math.round));
  });
  for(var i=0;i<qa.length;i++)for(var j=i+1;j<qa.length;j++){
    if(qa[i].contains(qa[j])||qa[j].contains(qa[i])) continue;
    if(qa[i].dataset.ust&&qa[i].dataset.ust==qa[j].dataset.ad) continue;
    if(qa[j].dataset.ust&&qa[j].dataset.ust==qa[i].dataset.ad) continue;
    var a=qa[i].getBoundingClientRect(),b=qa[j].getBoundingClientRect();
    if(a.left<b.right&&b.left<a.right&&a.top<b.bottom&&b.top<a.bottom) h.push('CAKISMA '+(qa[i].dataset.ad||'')+' x '+(qa[j].dataset.ad||''));
  }
  var t=document.querySelector('h1'); var lh=parseFloat(getComputedStyle(t).lineHeight);
  var sat=Math.round((t.getBoundingClientRect().height-parseFloat(getComputedStyle(t).paddingBottom))/lh); if(sat>2) h.push('BASLIK '+sat+' SATIR');
  var g=document.querySelector('.gorsel'), gr=g.getBoundingClientRect();
  [].slice.call(g.querySelectorAll('*')).forEach(function(c){ if(c.closest('svg')&&c.tagName!='svg') return; var r=c.getBoundingClientRect(); if(!r.width) return;
    if(r.top<gr.top-0.5||r.bottom>gr.bottom+0.5||r.left<gr.left-0.5||r.right>gr.right+0.5) h.push('GORSEL TASIYOR '+(c.className&&c.className.baseVal!==undefined?c.className.baseVal:c.className)+' '+Math.round(r.bottom)+'>'+Math.round(gr.bottom));});
  /* fotograf buyutme orani (object-fit:cover) <= 1.2 */
  var olc=[];
  [].slice.call(document.querySelectorAll('.foto img')).forEach(function(im){
    var r=im.getBoundingClientRect(); var s=Math.max(r.width/im.naturalWidth, r.height/im.naturalHeight);
    olc.push(s.toFixed(2)); if(s>1.2) h.push('BUYUTME '+im.dataset.ad+' '+s.toFixed(2)); if(!im.naturalWidth) h.push('GORSEL YUKLENMEDI '+im.dataset.ad);});
  /* gorsel - CTA araligi 48 +- 8 */
  var cta=document.querySelector('.cta-satir').getBoundingClientRect(); var ara=Math.round(cta.top-gr.bottom);
  if(Math.abs(ara-48)>8) h.push('GORSEL-CTA ARALIGI '+ara);
  var ok=document.fonts.check('700 40px Poppins','ğşİıçöü'); if(!ok) h.push('FONT YUKLENMEDI');
  document.getElementById('qa').textContent=h.join('\\n');
  document.body.setAttribute('data-qa', h.length?'HATA':'TEMIZ');
  document.body.setAttribute('data-qa-detay', h.join(' | '));
  document.body.setAttribute('data-baslik-satir', sat);
  document.body.setAttribute('data-gorsel', Math.round(gr.width)+'x'+Math.round(gr.height));
  document.body.setAttribute('data-olcek', olc.join(','));
  document.body.setAttribute('data-gorsel-cta', ara);
  document.body.setAttribute('data-iletisim-alt', Math.round(document.querySelector('footer').lastElementChild.getBoundingClientRect().bottom));
});
</script>
"""


def foto(ad, pos="50% 50%", stil="", kod=None, ek_sinif=""):
    kodh = kod_panel(*kod, ust="foto-" + ad) if kod else ""
    uri = (FOTO / ad).as_uri()
    return (f'<div class="foto {ek_sinif}" data-ad="foto-{ad}" style="{stil}">'
            f'<img data-ad="{ad}" src="{uri}" style="object-position:{pos}" alt="">{kodh}</div>')


def kod_panel(kod, ad, ust=""):
    u = f' data-ust="{ust}"' if ust else ""
    return (f'<div class="kod qa" data-ad="kod"{u}>{led_kod(kod)}'
            f'<div class="kod-ad">{ad}</div></div>')


def chipler(liste, ust=""):
    return '<div class="chipler">' + "".join(
        f'<div class="chip qa" data-ad="chip{i}">{TIK}{c}</div>' for i, c in enumerate(liste)) + "</div>"


def adimlar(liste):
    renk = [MAVI, CAM, MOR, PEMBE]
    return '<div class="adimlar">' + "".join(
        f'<div class="adim qa" data-ad="adim{i}" style="--c:{renk[i]}"><span class="rakam">{i+1}</span>'
        f'<span class="ad">{a}</span>{"<span class=ok>↓</span>" if i < 3 else ""}</div>'
        for i, a in enumerate(liste)) + "</div>"


SLOGAN = '<div class="slogan qa" data-ad="slogan"><small>PiXeL</small><b>Görünürlük Gelecektir.</b></div>'


# ---------------- 5 görsel (metinler-v3.md §4 SON HALİ + koordinatör düzeltmesi; yeni sıra) ----------------
def yan(kod, ad, govde):
    return f'<div class="yan">{kod_panel(kod, ad)}{govde}</div>'


def g01():
    return foto("01-tanitim.jpg", "50% 50%", "flex:1") + yan(
        "38 PX 01", "EKRANDA REKLAM", chipler(["Reklam alanı", "Grafik tasarım", "Video prodüksiyon"]))


def g02():
    return foto("02-sahne.jpg", "50% 50%", "flex:1") + yan(
        "38 PX 02", "ETKİNLİK KİRALAMA", chipler(["Sahne LED duvarı", "Kurulum dahil", "İç ve dış mekân"]))


def g03():
    return foto("03-kafe.jpg", "18% 40%", "flex:1") + yan(
        "38 PX 03", "İŞLETMELERE SATIŞ", chipler(["İç ve dış mekân", "Ücretsiz keşif", "Kurulum dahil"]))


def g04():
    kareler = "".join(foto(f"04-totem-{i}.jpg", "50% 50%") for i in (1, 2))
    return (f'<div class="izgara" style="grid-template-columns:repeat(2,1fr)">{kareler}</div>' + yan(
        "38 PX 04", "SAHADAN İŞLER", chipler(["Karşılama totemi", "Fuaye ve stant", "Tekerlekli, taşınabilir"])))


def g05():
    return (foto("05-showroom.jpg", "50% 50%", "flex:1") +
            f'<div class="yan">{kod_panel("38 PX 05", "KEŞİF · KURULUM · DESTEK")}'
            f'{adimlar(["Randevu", "Ücretsiz keşif", "Kurulum", "Teknik destek"])}</div>')


GORSELLER = [
    dict(no=1, etiket="REKLAM &amp; İÇERİK", baslik="Ekranda yer,<br><em>içerik bizden.</em>",
         alt="PiXeL ekranlarında reklam verin; tasarımı ve videoyu ekibimiz hazırlasın.",
         gorsel=g01, cta="Reklam için yazın", slogan=True, montaj=False),
    dict(no=2, etiket="KİRALAMA", baslik="Kiralık LED,<br><em>kurulum dahil.</em>",
         alt="Lansman, zirve ve tüm organizasyonlar için LED ekran kiralayın; teknik destek bizden.",
         gorsel=g02, cta="Etkinliğinizi anlatın", montaj=True),
    dict(no=3, etiket="SATIŞ", baslik="Ekranınız<br><em>sizin olsun.</em>",
         alt="Kafeden showroom'a her işletmeye uygun LED ekranı birlikte seçelim.",
         gorsel=g03, cta="Ücretsiz keşif isteyin", montaj=True),
    dict(no=4, etiket="SAHADAN", baslik="İşimiz<br><em>ortada.</em>",
         alt="Lansman ve zirvelerde karşılamadan stanta: totem ekranlarımız sahada.",
         gorsel=g04, cta="Sıradaki siz olun", montaj=False),
    dict(no=5, etiket="SÜREÇ", baslik="Kayseri'den<br><em>81 ile.</em>",
         alt="81 ilde randevuyla çalışıyoruz: keşif ücretsiz, kurulum ve teknik destek dahil.",
         gorsel=g05, cta="Keşif randevusu alın", slogan=True, montaj=True),
]


def sayfa(d):
    alt = f'<p class="alt qa" data-ad="alt">{d["alt"]}</p>' if d.get("alt") else ""
    slogan = SLOGAN if d.get("slogan") else ""
    # IG glifi eklendi; satır 936 px'e sığmadığı için www adresi çıkarıldı (müdür kuralı)
    iletisim = (f'<div class="iletisim"><span class="tel qa" data-ad="ilt0">{WA}<span>0532 696 72 99</span></span>'
                f'<span class="qa" data-ad="ilt1">info@pixelxnetwork.com</span>'
                f'<span class="tel qa" data-ad="ilt3">{IG}<span>@pixelxnetwork</span></span></div>')
    beyan = ('<div class="beyan qa" data-ad="beyan">Ekran içerikleri temsilîdir.</div>' if d.get("montaj")
             else '<div class="beyan yok">.</div>')
    return f"""<!doctype html><html lang="tr"><head><meta charset="utf-8">
<title>PiXeL v3.1 — {d['no']:02d}</title><style>{CSS}</style></head><body>
<div class="isik-sag"></div><div class="isik-sol"></div><div class="noktalar"></div>
<div class="sayfa">
  <header><img class="qa" data-ad="logo" src="{LOGO}" alt="PiXeL">
    <span class="ddn qa" data-ad="ddn">DIGITAL DISPLAY NETWORK</span></header>
  <div class="ayrac"></div>
  <main>
    <div class="etiket qa" data-ad="etiket">{d['etiket']}</div>
    <h1 class="qa" data-ad="baslik">{d['baslik']}</h1>
    {alt}{d.get('ek', '')}
    <div class="gorsel">{d['gorsel']()}</div>
    <div class="cta-satir"><div class="cta qa" data-ad="cta">{d['cta']}<span class="ok">→</span></div>{slogan}</div>
  </main>
  <footer>{iletisim}{beyan}</footer>
</div>
<div class="serit"></div>
<div id="qa"></div>
{QA_JS}
</body></html>"""


def qa_oku(html):
    """Chrome --dump-dom ile body[data-*] öz-denetim sonuçlarını okur."""
    r = subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                        "--window-size=1080,1350", "--virtual-time-budget=6000", "--dump-dom", html.as_uri()],
                       capture_output=True, text=True, timeout=120)
    m = re.search(r"<body([^>]*)>", r.stdout)
    return dict(re.findall(r'data-([\w-]+)="([^"]*)"', m.group(1))) if m else {"qa": "OKUNAMADI"}


if __name__ == "__main__":
    secim = [int(a) for a in sys.argv[1:]] or [1, 2, 3, 4, 5]
    hata = 0
    for d in GORSELLER:
        if d["no"] not in secim:
            continue
        yol = BURADA / f"pixel-v31-{d['no']:02d}.html"
        yol.write_text(sayfa(d), encoding="utf-8")
        png = V3 / f"pixel-v31-{d['no']:02d}.png"
        subprocess.run(["python3", H2P, str(yol), str(png), "--genislik", "1080", "--yukseklik", "1350"],
                       check=True, capture_output=True)
        q = qa_oku(yol)
        hata += q.get("qa") != "TEMIZ"
        print(f"{png.name}: {q}")
    sys.exit(1 if hata else 0)
