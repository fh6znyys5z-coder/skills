#!/usr/bin/env python3
"""PiXeL LED serisi: 5 HTML tasarım üretir, ardından html_to_png.py ile PNG'ye çevrilir."""
from pathlib import Path

BURASI = Path(__file__).resolve().parent
KOK = BURASI.parents[4]  # depo kökü
FONT = (KOK / "skills/canvas-design/canvas-fonts").as_uri()

CSS = f"""
@font-face {{ font-family: Shoulders; src: url('{FONT}/BigShoulders-Bold.ttf'); }}
@font-face {{ font-family: Outfit; src: url('{FONT}/Outfit-Regular.ttf'); }}
@font-face {{ font-family: OutfitB; src: url('{FONT}/Outfit-Bold.ttf'); }}
@font-face {{ font-family: Tektur; src: url('{FONT}/Tektur-Medium.ttf'); }}
:root {{ --bg:#070A14; --cyan:#00E5FF; --mag:#FF2E88; --amber:#FFB020; --txt:#F4F7FF; --mute:#AEB8D0; }}
* {{ box-sizing:border-box; margin:0; padding:0; }}
html,body {{ width:1080px; height:1350px; overflow:hidden; background:var(--bg); }}
body {{ position:relative; font-family:Outfit; color:var(--txt);
  background:
    radial-gradient(ellipse 900px 600px at 85% 8%, rgba(0,229,255,.14), transparent 70%),
    radial-gradient(ellipse 800px 600px at 5% 95%, rgba(255,46,136,.14), transparent 70%),
    var(--bg); }}
body::before {{ content:''; position:absolute; inset:0; pointer-events:none;
  background: radial-gradient(circle, rgba(255,255,255,.07) 1.4px, transparent 1.6px) 0 0/18px 18px; }}
.ust {{ position:absolute; top:64px; left:72px; right:72px; display:flex; justify-content:space-between; align-items:center; }}
.logo {{ display:flex; align-items:center; gap:16px; font-family:Tektur; font-size:44px; letter-spacing:1px; }}
.logo .ikon {{ display:grid; grid-template-columns:repeat(3,12px); gap:4px; }}
.logo .ikon i {{ width:12px; height:12px; border-radius:2px; background:var(--cyan); box-shadow:0 0 8px var(--cyan); }}
.logo .ikon i:nth-child(2n) {{ background:var(--mag); box-shadow:0 0 8px var(--mag); }}
.logo .ikon i:nth-child(5) {{ background:#fff; box-shadow:0 0 8px #fff; }}
.logo small {{ display:block; font-family:Outfit; font-size:15px; letter-spacing:4px; color:var(--mute); margin-top:2px; }}
.no {{ font-family:Tektur; font-size:22px; color:var(--mute); letter-spacing:3px; }}
.etiket {{ position:absolute; top:190px; left:72px; font-family:OutfitB; font-size:22px; letter-spacing:5px;
  color:var(--cyan); padding:12px 22px; border:2px solid rgba(0,229,255,.55); border-radius:40px; }}
h1 {{ position:absolute; top:262px; left:68px; right:72px; font-family:Shoulders; font-weight:700;
  font-size:128px; line-height:.95; text-transform:uppercase; letter-spacing:1px; }}
h1 em {{ font-style:normal; background:linear-gradient(90deg,var(--cyan),var(--mag)); -webkit-background-clip:text; color:transparent; }}
.alt {{ position:absolute; left:72px; right:72px; font-size:31px; line-height:1.4; color:var(--mute); }}
.cta {{ position:absolute; left:72px; right:72px; bottom:64px; display:flex; justify-content:space-between; align-items:center; }}
.btn {{ font-family:OutfitB; font-size:30px; color:#fff; padding:24px 40px; border-radius:60px;
  background:linear-gradient(90deg,#FF2E88,#C2185B); box-shadow:0 10px 40px rgba(255,46,136,.45); }}
.btn::after {{ content:'  →'; }}
.kanal {{ font-family:Tektur; font-size:22px; letter-spacing:3px; color:var(--mute); text-align:right; line-height:1.5; }}
/* LED ekran */
.ekran {{ position:absolute; border-radius:10px; overflow:hidden; border:10px solid #151B2B;
  box-shadow:0 0 0 2px #2A3350, 0 30px 90px rgba(0,229,255,.25); }}
.ekran .icerik {{ position:absolute; inset:0; display:flex; align-items:center; justify-content:center; text-align:center; }}
.ekran::after {{ content:''; position:absolute; inset:0; pointer-events:none;
  background: radial-gradient(circle, transparent 48%, rgba(3,5,10,.92) 58%) 0 0/9px 9px; }}
.ayak {{ position:absolute; width:16px; background:linear-gradient(#2A3350,#121828); }}
.piksel {{ display:grid; gap:5px; }}
.piksel i {{ width:22px; height:22px; border-radius:4px; }}
"""


def sayfa(no: int, govde: str) -> str:
    return f"""<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="ust"><div class="logo"><div class="ikon">{'<i></i>' * 9}</div>
<div>PiXeL<small>LED EKRAN · KİRALAMA &amp; SATIŞ</small></div></div><div class="no">0{no} / 05</div></div>
{govde}
</body></html>"""


def piksel_sanati(desen: list[str], renk: str, boyut: int = 22) -> str:
    sutun = len(desen[0])
    hucreler = "".join(
        f'<i style="width:{boyut}px;height:{boyut}px;background:{renk if c == "#" else "transparent"};'
        f'{"box-shadow:0 0 14px " + renk if c == "#" else ""}"></i>'
        for satir in desen for c in satir)
    return f'<div class="piksel" style="grid-template-columns:repeat({sutun},{boyut}px)">{hucreler}</div>'


KALP = [".##...##.", "####.####", "#########", "#########", ".#######.", "..#####..", "...###...", "....#...."]

GORSELLER = {
    1: """
<div class="etiket">LED EKRAN KİRALAMA &amp; SATIŞ</div>
<h1>Sahneniz<br><em>parlasın.</em></h1>
<div class="ekran" style="left:110px; top:560px; width:860px; height:420px;">
  <div class="icerik" style="background:linear-gradient(120deg,#00E5FF,#6A5BFF 45%,#FF2E88);">
    <div style="font-family:Tektur; font-size:150px; color:#fff; text-shadow:0 0 30px rgba(255,255,255,.6);">PiXeL</div>
  </div></div>
<div class="ayak" style="left:300px; top:990px; height:60px;"></div>
<div class="ayak" style="left:764px; top:990px; height:60px;"></div>
<div style="position:absolute; left:220px; right:220px; top:1046px; height:10px; border-radius:6px; background:#2A3350;"></div>
<div class="alt" style="top:1085px;">Etkinliğiniz için kiralayın, işletmeniz için satın alın.<br>Kurulum ve teknik destek bizden.</div>
<div class="cta"><div class="btn">Teklif için DM'den yazın</div><div class="kanal">KİRALAMA<br>SATIŞ</div></div>
""",
    2: f"""
<div class="etiket" style="color:var(--amber); border-color:rgba(255,176,32,.6)">DÜĞÜN · NİŞAN · KINA</div>
<h1>En özel gününüz<br><em>dev ekranda.</em></h1>
<div class="ekran" style="left:150px; top:560px; width:780px; height:440px;">
  <div class="icerik" style="background:radial-gradient(circle at 50% 45%,#5A1036,#1A0613 75%); flex-direction:column; gap:26px;">
    {piksel_sanati(KALP, '#FF2E88', 24)}
    <div style="font-family:Tektur; font-size:56px; letter-spacing:10px; color:#FFD27A; text-shadow:0 0 18px #FFB020;">A ♥ M</div>
  </div></div>
<div class="ayak" style="left:330px; top:1010px; height:44px;"></div>
<div class="ayak" style="left:734px; top:1010px; height:44px;"></div>
<div class="alt" style="top:1080px;">Fotoğraflarınız, videolarınız ve canlı yayın;<br>salonun her köşesinden görünsün.</div>
<div class="cta"><div class="btn">Tarihinizi şimdi ayırtın</div><div class="kanal">DM<br>WHATSAPP</div></div>
""",
    3: """
<div class="etiket">İŞLETMELER İÇİN SATIŞ</div>
<h1>Vitrininiz 7/24<br><em>reklam yapsın.</em></h1>
<!-- dükkân cephesi -->
<div style="position:absolute; left:130px; top:560px; width:820px; height:470px; background:#10162A; border:3px solid #2A3350; border-radius:12px 12px 0 0;"></div>
<div style="position:absolute; left:110px; top:540px; width:860px; height:70px; border-radius:10px;
  background:repeating-linear-gradient(90deg,#00B8D4 0 54px,#E6FBFF 54px 108px); box-shadow:0 10px 30px rgba(0,229,255,.3);"></div>
<div class="ekran" style="left:190px; top:650px; width:470px; height:330px; border-width:8px;">
  <div class="icerik" style="background:linear-gradient(160deg,#FFB020,#FF2E88); flex-direction:column;">
    <div style="font-family:Shoulders; font-size:54px; letter-spacing:4px; color:#fff;">KIŞ KAMPANYASI</div>
    <div style="font-family:Shoulders; font-size:140px; line-height:1; color:#1A0613;">YENİ</div>
    <div style="font-family:Shoulders; font-size:54px; letter-spacing:4px; color:#fff;">ÜRÜNLER İÇERİDE</div>
  </div></div>
<div style="position:absolute; left:700px; top:650px; width:190px; height:380px; border:6px solid #2A3350; border-bottom:none; border-radius:8px 8px 0 0; background:linear-gradient(#0C1222,#151D33);"></div>
<div style="position:absolute; left:860px; top:840px; width:12px; height:12px; border-radius:50%; background:var(--amber);"></div>
<div style="position:absolute; left:110px; top:1030px; width:860px; height:8px; background:#2A3350;"></div>
<div class="alt" style="top:1068px;">Kampanyanızı saniyeler içinde güncelleyin. Mağaza, restoran ve AVM'ler için iç ve dış mekân LED ekranlar.</div>
<div class="cta"><div class="btn">Ücretsiz keşif isteyin</div><div class="kanal">İÇ MEKÂN<br>DIŞ MEKÂN</div></div>
""",
    4: """
<div class="etiket">KONSER · FUAR · KURUMSAL</div>
<h1>Büyük sahne,<br><em>dev ekran.</em></h1>
<!-- ışık huzmeleri -->
<div style="position:absolute; left:0; right:0; top:520px; height:520px; background:
  conic-gradient(from 160deg at 20% 0%, transparent 0 8deg, rgba(0,229,255,.18) 10deg 14deg, transparent 16deg),
  conic-gradient(from 186deg at 80% 0%, transparent 0 8deg, rgba(255,46,136,.18) 10deg 14deg, transparent 16deg);"></div>
<div style="position:absolute; left:90px; right:90px; top:548px; height:14px; background:repeating-linear-gradient(90deg,#3A4566 0 10px,#1A2138 10px 20px); border-radius:4px;"></div>
<div class="ekran" style="left:310px; top:580px; width:460px; height:300px;">
  <div class="icerik" style="background:radial-gradient(circle at 50% 50%,#FFFFFF,#00E5FF 18%,#6A5BFF 52%,#140B3A 85%);">
    <div style="font-family:Shoulders; font-size:96px; color:#fff; letter-spacing:4px; text-shadow:0 0 20px #00E5FF;">LIVE</div>
  </div></div>
<div class="ekran" style="left:110px; top:610px; width:170px; height:240px; border-width:7px;">
  <div class="icerik" style="background:linear-gradient(#FF2E88,#6A5BFF);"></div></div>
<div class="ekran" style="left:800px; top:610px; width:170px; height:240px; border-width:7px;">
  <div class="icerik" style="background:linear-gradient(#FF2E88,#6A5BFF);"></div></div>
<div style="position:absolute; left:90px; right:90px; top:900px; height:26px; background:#141A2C; border-top:3px solid #2A3350;"></div>
<!-- kalabalık -->
<div style="position:absolute; left:40px; right:40px; top:930px; height:110px; overflow:hidden; background:
  radial-gradient(circle at 50% 30%, #000 20px, transparent 21px) 0 0/70px 120px,
  radial-gradient(ellipse 34px 60px at 50% 100%, #000 99%, transparent) 0 0/70px 120px,
  radial-gradient(circle at 50% 30%, #04060C 18px, transparent 19px) 35px 22px/70px 120px;"></div>
<div class="alt" style="top:1080px;">Sahne arkası, yan ekranlar ve modüler kurulum.<br>Ekibimiz etkinlik boyunca yanınızda.</div>
<div class="cta"><div class="btn">Etkinliğinizi anlatın</div><div class="kanal">KURULUM<br>TEKNİK EKİP</div></div>
""",
    5: """
<div class="etiket">NASIL ÇALIŞIYORUZ?</div>
<h1>Siz anlatın,<br><em>biz kuralım.</em></h1>
<div style="position:absolute; left:72px; right:72px; top:560px; display:grid; grid-template-columns:1fr 1fr; gap:22px;">
  ADIMLAR
</div>
<div class="cta"><div class="btn">DM / WhatsApp'tan teklif alın</div><div class="kanal">KİRALAMA<br>SATIŞ</div></div>
""",
}

ADIMLAR = [
    ("01", "Keşif", "İhtiyacınızı ve mekânı birlikte inceleriz.", "var(--cyan)"),
    ("02", "Teklif", "Bütçenize ve alana uygun ekranı öneririz.", "#8C7BFF"),
    ("03", "Kurulum", "Ekranı kurar, görüntüyü test ederiz.", "var(--mag)"),
    ("04", "Destek", "Etkinlik boyunca teknik ekip yanınızda.", "var(--amber)"),
]


def adim_kartlari() -> str:
    return "".join(f"""
  <div style="position:relative; height:292px; border-radius:22px; padding:30px 34px; background:rgba(16,22,42,.85);
       border:2px solid #232C47; box-shadow:inset 0 0 60px rgba(0,0,0,.4);">
    <div style="font-family:Tektur; font-size:80px; line-height:1; color:{r}; text-shadow:0 0 24px {r};">{n}</div>
    <div style="font-family:OutfitB; font-size:40px; margin-top:16px;">{b}</div>
    <div style="font-size:25px; line-height:1.35; color:var(--mute); margin-top:8px;">{a}</div>
  </div>""" for n, b, a, r in ADIMLAR)


def main() -> None:
    for no, govde in GORSELLER.items():
        govde = govde.replace("ADIMLAR", adim_kartlari())
        (BURASI / f"pixel-led-0{no}.html").write_text(sayfa(no, govde), encoding="utf-8")
    print("5 HTML üretildi")


if __name__ == "__main__":
    main()
