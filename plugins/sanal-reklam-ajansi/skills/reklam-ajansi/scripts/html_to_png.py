#!/usr/bin/env python3
"""HTML tasarım dosyasını PNG veya PDF'e çevirir (Playwright + Chromium).

Kullanım:
    python3 html_to_png.py tasarim.html cikti.png --genislik 1080 --yukseklik 1350 [--olcek 1]
    python3 html_to_png.py afis.html afis.pdf --pdf --genislik 2480 --yukseklik 3508

Notlar:
- Sayfa, verilen genişlik × yükseklikte tam olarak render edilir (html, body için
  margin:0 önerilir). Web fontlarının yüklenmesi beklenir.
- Önce Python Playwright denenir; yoksa sistemdeki Chrome/Chromium komut satırından
  (headless) render edilir. İkisi de yoksa: pip install playwright && playwright install chromium
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

CHROME_ADAYLARI = ["chromium", "chromium-browser", "google-chrome", "google-chrome-stable",
                   "/opt/pw-browsers/chromium",
                   "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]


def chrome_bul() -> str | None:
    for aday in CHROME_ADAYLARI:
        yol = shutil.which(aday) or (aday if os.path.isfile(aday) else None)
        if yol:
            return yol
    return None


def chrome_cli(a, html: Path, cikti: Path) -> None:
    """Playwright yokken Chrome'un kendi headless modu ile render."""
    chrome = chrome_bul()
    if not chrome:
        sys.exit("Ne Playwright ne Chrome/Chromium bulundu: "
                 "pip install playwright && playwright install chromium")
    with tempfile.TemporaryDirectory() as profil:
        ortak = [chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                 f"--user-data-dir={profil}", f"--force-device-scale-factor={a.olcek}",
                 f"--window-size={a.genislik},{a.yukseklik}", "--virtual-time-budget=5000"]
        if a.pdf:
            komut = ortak + ["--no-pdf-header-footer", f"--print-to-pdf={cikti}", html.as_uri()]
        else:
            komut = ortak + [f"--screenshot={cikti}", html.as_uri()]
        r = subprocess.run(komut, capture_output=True, text=True, timeout=120)
    if not cikti.exists():
        sys.exit(f"Render başarısız:\n{r.stderr[-1500:]}")
    print(f"Kaydedildi: {cikti} (Chrome CLI)")
    if a.pdf:
        print("Not: Chrome CLI ile PDF sayfa ölçüsü CSS'teki @page { size: ... } kuralından alınır.")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("html")
    p.add_argument("cikti")
    p.add_argument("--genislik", type=int, default=1080)
    p.add_argument("--yukseklik", type=int, default=1350)
    p.add_argument("--olcek", type=float, default=1.0, help="deviceScaleFactor (2 = retina)")
    p.add_argument("--pdf", action="store_true")
    a = p.parse_args()

    html = Path(a.html).resolve()
    if not html.exists():
        sys.exit(f"Dosya yok: {html}")
    cikti = Path(a.cikti).resolve()
    cikti.parent.mkdir(parents=True, exist_ok=True)

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        chrome_cli(a, html, cikti)
        return

    with sync_playwright() as pw:
        try:
            tarayici = pw.chromium.launch()
        except Exception:
            tarayici = pw.chromium.launch(executable_path="/opt/pw-browsers/chromium")
        sayfa = tarayici.new_page(
            viewport={"width": a.genislik, "height": a.yukseklik},
            device_scale_factor=a.olcek,
        )
        sayfa.goto(html.as_uri(), wait_until="networkidle")
        sayfa.evaluate("document.fonts.ready")
        if a.pdf:
            sayfa.pdf(path=str(cikti), width=f"{a.genislik}px", height=f"{a.yukseklik}px",
                      print_background=True, page_ranges="1")
        else:
            sayfa.screenshot(path=str(cikti), clip={"x": 0, "y": 0,
                             "width": a.genislik, "height": a.yukseklik})
        tasma = sayfa.evaluate(
            "() => ({w: document.documentElement.scrollWidth, h: document.documentElement.scrollHeight})")
        tarayici.close()

    print(f"Kaydedildi: {cikti}")
    if tasma["w"] > a.genislik or tasma["h"] > a.yukseklik:
        print(f"⚠ İçerik tuvalden taşıyor ({tasma['w']}×{tasma['h']} > {a.genislik}×{a.yukseklik}) "
              "— kesilen öğe olabilir, kontrol et.")


if __name__ == "__main__":
    main()
