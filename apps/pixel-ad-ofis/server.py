#!/usr/bin/env python3
"""PiXeL Ad sanal ofis sunucusu (yalnızca Python standart kütüphanesi).

    python3 server.py --hafiza /yol/ajans-hafiza      # gerçek ajans
    python3 server.py --demo                          # örnek verilerle canlı demo

Tarayıcıda http://localhost:8010 adresini açın.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import sys
import tempfile
import threading
import time
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

KOK = Path(__file__).resolve().parent
sys.path.insert(0, str(KOK))
import ofis  # noqa: E402

VARSAYILAN_AJANLAR = KOK.parent.parent / "plugins" / "sanal-reklam-ajansi" / "agents"


def isleyici_olustur(ayar: argparse.Namespace):
    class Isleyici(SimpleHTTPRequestHandler):
        def __init__(self, *a, **k):
            super().__init__(*a, directory=str(KOK / "static"), **k)

        def log_message(self, *a):  # konsolu her 2 sn'lik sorgu ile doldurma
            if ayar.ayrintili:
                super().log_message(*a)

        def end_headers(self):
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Cache-Control", "no-store")
            super().end_headers()

        def do_GET(self):
            yol = urlparse(self.path).path
            if yol == "/api/ofis":
                veri = ofis.ofis_durumu(Path(ayar.ajanlar), Path(ayar.hafiza),
                                        bitti_dk=ayar.bitti_dk, zaman_asimi_dk=ayar.zaman_asimi_dk)
                veri["demo"] = ayar.demo
                govde = json.dumps(veri, ensure_ascii=False).encode("utf-8")
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(govde)))
                self.end_headers()
                self.wfile.write(govde)
                return
            if yol.startswith("/api/"):
                self.send_error(HTTPStatus.NOT_FOUND)
                return
            super().do_GET()

    return Isleyici


DEMO_GOREVLER = {
    "ajans-muduru": ["Kış kampanyası iş planı", "Görsel teslimatı kalite kontrolü (rubrik)", "Retrospektif ve dersler"],
    "strateji-arastirmaci": ["Hedef kitle ve rakip analizi", "Aralık trend taraması", "3 kreatif konsept önerisi"],
    "metin-yazari": ["Kış kampanyası sloganları", "Reels senaryosu ve altyazılar", "Instagram gönderi metinleri"],
    "grafik-tasarimci": ["Instagram carousel (5 kare)", "Story görseli 1080×1920", "A3 afiş, baskıya hazır PDF"],
    "video-editoru": ["15 sn Reels kurgusu", "Altyazı ve ses normalizasyonu", "TikTok formatına dönüştürme"],
    "ai-video-uretmeni": ["Storyboard ve stil rehberi", "Veo/Kling prompt paketi", "Animatik çıkarımı"],
    "sinematik-prompt-yazari": ["Sinematik çekim promptları", "Işık ve lens dili rehberi"],
}
PROJE = "2026-12-20-kis-kampanyasi"


def demo_baslat(ayar: argparse.Namespace) -> None:
    hafiza = Path(tempfile.mkdtemp(prefix="pixel-ad-ofis-demo-")) / "ajans-hafiza"
    ayar.hafiza = str(hafiza)
    ajanlar = [a["ad"] for a in ofis.ajanlari_oku(Path(ayar.ajanlar))]
    rnd = random.Random(7)
    sayac = {"n": 0}

    def gorev(ad):
        return rnd.choice(DEMO_GOREVLER.get(ad, ["Brief üzerinde çalışıyor"]))

    def basla(ad):
        sayac["n"] += 1
        ofis.olay_yaz(hafiza, {"olay": "basla", "ajan": ad, "id": f"demo-{sayac['n']}",
                               "gorev": gorev(ad), "proje": PROJE, "kaynak": "demo"})
        return f"demo-{sayac['n']}"

    def bitir(ad, kimlik):
        ofis.olay_yaz(hafiza, {"olay": "bitir", "ajan": ad, "id": kimlik, "kaynak": "demo",
                               "ozet": "Teslim edildi, müdür incelemesine gönderildi."})

    # Başlangıç sahnesi: birkaç ajan çalışıyor, biri bitirmiş, gerisi boşta.
    acik = {}
    for i, ad in enumerate(ajanlar):
        if i % 3 == 0:
            bitir(ad, basla(ad))
        elif i % 3 == 1:
            acik[ad] = basla(ad)

    def dongu():
        while True:
            time.sleep(ayar.demo_aralik)
            ad = rnd.choice(ajanlar)
            if ad in acik:
                bitir(ad, acik.pop(ad))
            else:
                acik[ad] = basla(ad)

    threading.Thread(target=dongu, daemon=True).start()


def main(argv=None) -> None:
    p = argparse.ArgumentParser(description="PiXeL Ad sanal ofis")
    p.add_argument("--hafiza", default=os.environ.get("AJANS_HAFIZA", "ajans-hafiza"),
                   help="ajans-hafiza klasörü (varsayılan: ./ajans-hafiza veya $AJANS_HAFIZA)")
    p.add_argument("--ajanlar", default=os.environ.get("AJANS_AJANLAR", str(VARSAYILAN_AJANLAR)),
                   help="ajan tanımlarının (agents/*.md) klasörü")
    p.add_argument("--host", default=os.environ.get("HOST", "127.0.0.1"),
                   help="aynı ağdaki iPad/telefondan açmak için 0.0.0.0")
    p.add_argument("--port", type=int, default=int(os.environ.get("PORT", "8010")))
    p.add_argument("--bitti-dk", type=float, default=60, help="'bitti' kaç dakika sonra 'boşta'ya döner")
    p.add_argument("--zaman-asimi-dk", type=float, default=180,
                   help="bu süreden uzun açık kalan görev artık 'çalışıyor' sayılmaz")
    p.add_argument("--demo", action="store_true", help="örnek olaylar üreten canlı demo")
    p.add_argument("--demo-aralik", type=float, default=4.0)
    p.add_argument("--ayrintili", action="store_true", help="istek günlüğünü göster")
    ayar = p.parse_args(argv)

    if not Path(ayar.ajanlar).is_dir():
        p.error(f"Ajan klasörü bulunamadı: {ayar.ajanlar}")
    if ayar.demo:
        demo_baslat(ayar)

    sunucu = ThreadingHTTPServer((ayar.host, ayar.port), isleyici_olustur(ayar))
    print("PiXeL Ad sanal ofis açıldı")
    print(f"  Adres  : http://localhost:{ayar.port}")
    print(f"  Ajanlar: {Path(ayar.ajanlar).resolve()}")
    print(f"  Hafıza : {Path(ayar.hafiza).resolve()}" + ("  (demo)" if ayar.demo else ""))
    print("  Durdurmak için Ctrl+C")
    try:
        sunucu.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
