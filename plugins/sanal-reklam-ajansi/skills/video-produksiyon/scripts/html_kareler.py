#!/usr/bin/env python3
"""HTML/CSS/WebGL animasyonunu kare kare, deterministik olarak PNG dizisine çevirir (headless Chrome).

Hareket grafiği, kinetik tipografi, son kart, 2.5D ve three.js sahneleri için hızlı yol (Y2):
Cycles'ta dakikalar süren kare burada ~1 sn'dir. Gerçek zamana bağlı değildir: her kare için sayfa
t anına "dondurulur", bu yüzden takılma/atlanan kare olmaz ve render kaldığı yerden devam eder.

  python3 html_kareler.py animasyon.html kareler/ --sure 15 --fps 30 --boyut 1080x1920 [--is 2] [--webgl]
  python3 html_kareler.py animasyon.html kareler/ --kareler 1,90,450      # yalnız seçili kareler (look-dev)
  python3 html_kareler.py yazilar.html yazi/ --sure 15 --seffaf            # saydam yazı katmanı (overlay için)
  python3 html_kareler.py --ornek > son-kart.html                          # sözleşmeye uyan örnek sayfa

Sayfa sözleşmesi (betik bunu sayfaya kendisi enjekte eder):
  * Tüm CSS animasyonları/geçişleri ve Web Animations API animasyonları duraklatılır ve
    currentTime = t·1000 ms'ye alınır. Yani normal CSS @keyframes ile yazılmış sayfa olduğu gibi çalışır.
  * Sayfa `window.kareCiz = (t, kare) => {...}` tanımlarsa (canvas, three.js, GSAP seek) o da çağrılır;
    t saniye, kare 1'den başlar. Bu fonksiyon yalnız t'ye bağlı olmalı (Math.random yerine tohumlu üreteç).
  * requestAnimationFrame/Date.now ile ilerleyen animasyon deterministik DEĞİLDİR; kullanmayın.
Kare n'in zamanı t = (n − 1) / fps (hareket-tasarimi/ritim-ve-kurgu.md ile aynı).
Var olan (IEND ile biten) kare atlanır → yarıda kalırsa aynı komutla devam eder.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

CHROME = ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
          "/opt/pw-browsers/chromium-1243/chrome-linux/chrome"]

ENJEKTE = """
<script>
(function(){
  var m = /t=([0-9.]+)/.exec(location.hash); var t = m ? parseFloat(m[1]) : 0;
  var k = /k=([0-9]+)/.exec(location.hash); var kare = k ? parseInt(k[1]) : 1;
  function dondur(){
    try { document.getAnimations().forEach(function(a){ a.pause(); a.currentTime = t*1000; }); } catch(e) {}
    if (typeof window.kareCiz === 'function') { window.kareCiz(t, kare); }
  }
  function hazir(){ (document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve())
      .then(function(){ dondur(); requestAnimationFrame(function(){ dondur(); document.documentElement.dataset.kareHazir = '1'; }); }); }
  if (document.readyState === 'complete') hazir(); else window.addEventListener('load', hazir);
})();
</script>
"""

ORNEK = """<!doctype html><html lang="tr"><head><meta charset="utf-8">
<style>
  html,body{margin:0;width:1080px;height:1920px;background:#0B0F1A;overflow:hidden;font-family:Poppins,sans-serif}
  .satir{position:absolute;left:96px;font-weight:700;font-size:88px;color:#fff;opacity:0;
         animation:gir .33s cubic-bezier(.2,.7,.2,1) forwards}
  .s1{top:300px;animation-delay:.5s} .s2{top:400px;color:#3D8EFF;animation-delay:.67s}
  @keyframes gir{from{opacity:0;transform:translateY(24px)}to{opacity:1;transform:none}}
  canvas{position:absolute;inset:0}
</style></head><body>
<canvas id="c" width="1080" height="1920"></canvas>
<div class="satir s1">Işık da bir</div><div class="satir s2">malzemedir.</div>
<script>
  // tohumlu üreteç: her kare aynı t için aynı görüntüyü verir
  function rng(s){return function(){s=(s*1664525+1013904223)>>>0;return s/4294967296}}
  window.kareCiz = function(t){
    var c=document.getElementById('c').getContext('2d'), r=rng(7);
    c.clearRect(0,0,1080,1920);
    for(var i=0;i<400;i++){var x=r()*1080,y=r()*1920,ac=Math.min(1,0.3+Math.max(0,(t*2-r()*1.5)));  // t=0'da da görünür: ilk kare siyah olmaz
      c.fillStyle='rgba(31,123,255,'+ac+')';c.fillRect(Math.round(x/12)*12,Math.round(y/12)*12,8,8);}
  };
</script></body></html>
"""


def chrome_bul():
    for a in CHROME:
        y = shutil.which(a) or (a if os.path.isfile(a) else None)
        if y:
            return y
    sys.exit("Chrome/Chromium bulunamadı.")


def png_tamam(yol):
    try:
        if yol.stat().st_size < 1024:
            return False
        with open(yol, "rb") as fh:
            fh.seek(-12, os.SEEK_END)
            return b"IEND" in fh.read()
    except FileNotFoundError:
        return False


def kare_al(chrome, sayfa, cikti, t, n, gen, yuk, webgl, butce, seffaf=False):
    with tempfile.TemporaryDirectory() as profil:
        k = [chrome, "--headless=new", "--no-sandbox", "--hide-scrollbars", "--mute-audio",
             "--allow-file-access-from-files", f"--user-data-dir={profil}",
             "--force-device-scale-factor=1", f"--window-size={gen},{yuk}",
             f"--virtual-time-budget={butce}", "--run-all-compositor-stages-before-draw",
             f"--screenshot={cikti}.tmp.png"]
        if seffaf:
            k.append("--default-background-color=00000000")
        k += (["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]
              if webgl else ["--disable-gpu"])
        k.append(f"{sayfa.as_uri()}#t={t:.6f}&k={n}")
        r = subprocess.run(k, capture_output=True, text=True, timeout=180)
    gecici = Path(f"{cikti}.tmp.png")
    if not gecici.exists():
        return f"f{n}: HATA {r.stderr[-400:]}"
    gecici.replace(cikti)
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("html", nargs="?")
    ap.add_argument("klasor", nargs="?")
    ap.add_argument("--sure", type=float, help="saniye")
    ap.add_argument("--fps", type=float, default=30)
    ap.add_argument("--boyut", default="1080x1920")
    ap.add_argument("--kareler", help="yalnız bu kareler, ör. 1,90,450 ya da 1-30")
    ap.add_argument("--is", dest="isci", type=int, default=2, help="paralel Chrome sayısı (CPU'yu render ile paylaşıyorsanız 1)")
    ap.add_argument("--webgl", action="store_true", help="three.js/WebGL için SwiftShader")
    ap.add_argument("--seffaf", action="store_true",
                    help="saydam arka planlı PNG (yazı/son kart katmanı; sayfada html,body background: transparent olmalı)")
    ap.add_argument("--butce", type=int, default=3000, help="sayfa başına sanal zaman bütçesi (ms)")
    ap.add_argument("--desen", default="{:04d}.png")
    ap.add_argument("--ornek", action="store_true")
    a = ap.parse_args()
    if a.ornek:
        print(ORNEK)
        return
    if not (a.html and a.klasor):
        ap.error("html ve klasor gerekli")
    gen, yuk = (int(v) for v in a.boyut.lower().split("x"))
    kaynak = Path(a.html).resolve()
    hedef = Path(a.klasor).resolve()
    hedef.mkdir(parents=True, exist_ok=True)
    if a.kareler:
        kareler = []
        for p in a.kareler.split(","):
            if "-" in p:
                x, y = p.split("-")
                kareler += range(int(x), int(y) + 1)
            else:
                kareler.append(int(p))
    else:
        if not a.sure:
            ap.error("--sure ya da --kareler gerekli")
        kareler = list(range(1, int(round(a.sure * a.fps)) + 1))
    # sözleşme betiğini enjekte et; göreli yollar (font, görsel) çalışsın diye aynı klasöre yaz
    html = kaynak.read_text(encoding="utf-8")
    html = re.sub(r"</body>", ENJEKTE + "</body>", html, count=1, flags=re.I) if re.search(r"</body>", html, re.I) \
        else html + ENJEKTE
    sayfa = kaynak.with_name(f".{kaynak.stem}.kare.html")
    sayfa.write_text(html, encoding="utf-8")
    chrome = chrome_bul()
    yapilacak = [n for n in kareler if not png_tamam(hedef / a.desen.format(n))]
    print(f"{len(kareler) - len(yapilacak)}/{len(kareler)} kare hazır; {len(yapilacak)} kare çizilecek ({a.isci} iş).",
          flush=True)
    hatalar = []
    try:
        with ThreadPoolExecutor(max_workers=max(1, a.isci)) as ex:
            isler = [ex.submit(kare_al, chrome, sayfa, hedef / a.desen.format(n), (n - 1) / a.fps, n,
                               gen, yuk, a.webgl, a.butce, a.seffaf) for n in yapilacak]
            for i, s in enumerate(isler, 1):
                h = s.result()
                if h:
                    hatalar.append(h)
                if i % 30 == 0 or i == len(isler):
                    print(f"  {i}/{len(isler)}", flush=True)
    finally:
        sayfa.unlink(missing_ok=True)
    if hatalar:
        print("\n".join(hatalar[:10]), file=sys.stderr)
        sys.exit(f"{len(hatalar)} kare başarısız; aynı komutla yeniden çalıştırın.")
    print(f"Tamam: {hedef}")


if __name__ == "__main__":
    main()
