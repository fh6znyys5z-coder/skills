#!/usr/bin/env python3
"""Ajans finans kayıtları: gelir-gider, tahsilat ve kârlılık takibi.

Kayıtlar: <hafiza>/finans/hareketler.csv (tutarlar KDV hariç, TL).

Kullanım:
  finans.py ekle --tur gelir|gider --tutar 7500 --kategori paket --musteri "Firma"
               [--proje ad] [--aciklama "..."] [--kdv 20] [--durum odendi|bekliyor]
               [--vade YYYY-AA-GG] [--tarih YYYY-AA-GG]
  finans.py ode --no 12 [--tarih YYYY-AA-GG]
  finans.py liste [--ay YYYY-AA] [--musteri ad] [--bekleyen]
  finans.py ozet [--ay YYYY-AA]
  finans.py proje --proje ad
Ortak seçenek: --hafiza ajans-hafiza
"""
import argparse
import csv
import datetime as dt
import sys
from collections import defaultdict
from pathlib import Path

ALANLAR = ["no", "tarih", "tur", "kategori", "musteri", "proje", "aciklama",
           "tutar", "kdv_orani", "durum", "vade", "odeme_tarihi"]
BUGUN = dt.date.today()


def tl(x: float) -> str:
    s = f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{s} ₺"


def yuzde(x: float) -> str:
    return f"%{x:.1f}".replace(".", ",")


def dosya(hafiza: str) -> Path:
    yol = Path(hafiza) / "finans" / "hareketler.csv"
    if not yol.exists():
        yol.parent.mkdir(parents=True, exist_ok=True)
        with yol.open("w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(ALANLAR)
    return yol


def oku(yol: Path) -> list[dict]:
    with yol.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def yaz(yol: Path, satirlar: list[dict]) -> None:
    with yol.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=ALANLAR)
        w.writeheader()
        w.writerows(satirlar)


def tarih_dogrula(s: str | None, ad: str) -> str:
    if not s:
        return ""
    try:
        return dt.date.fromisoformat(s).isoformat()
    except ValueError:
        sys.exit(f"{ad} YYYY-AA-GG biçiminde olmalı: {s}")


def ekle(a) -> None:
    if a.tutar <= 0:
        sys.exit("Tutar pozitif olmalı (gider için de pozitif girin, --tur gider seçin).")
    yol = dosya(a.hafiza)
    satirlar = oku(yol)
    no = max((int(s["no"]) for s in satirlar), default=0) + 1
    tarih = tarih_dogrula(a.tarih, "--tarih") or BUGUN.isoformat()
    satirlar.append({
        "no": no, "tarih": tarih, "tur": a.tur, "kategori": a.kategori,
        "musteri": a.musteri or "", "proje": a.proje or "", "aciklama": a.aciklama or "",
        "tutar": f"{a.tutar:.2f}", "kdv_orani": "" if a.kdv is None else a.kdv,
        "durum": a.durum, "vade": tarih_dogrula(a.vade, "--vade"),
        "odeme_tarihi": tarih if a.durum == "odendi" else "",
    })
    yaz(yol, satirlar)
    print(f"#{no} kaydedildi: {a.tur} {tl(a.tutar)} · {a.kategori} · {a.musteri or '-'} · {a.durum}")


def ode(a) -> None:
    yol = dosya(a.hafiza)
    satirlar = oku(yol)
    for s in satirlar:
        if s["no"] == str(a.no):
            if s["durum"] == "odendi":
                sys.exit(f"#{a.no} zaten ödendi ({s['odeme_tarihi']}).")
            s["durum"] = "odendi"
            s["odeme_tarihi"] = tarih_dogrula(a.tarih, "--tarih") or BUGUN.isoformat()
            yaz(yol, satirlar)
            fiil = "tahsil edildi" if s["tur"] == "gelir" else "ödendi"
            print(f"#{a.no} {fiil}: {tl(float(s['tutar']))} · {s['musteri'] or s['kategori']}")
            return
    sys.exit(f"Kayıt bulunamadı: #{a.no}")


def gecikmis(s: dict) -> bool:
    return s["durum"] == "bekliyor" and bool(s["vade"]) and dt.date.fromisoformat(s["vade"]) < BUGUN


def liste(a) -> None:
    satirlar = oku(dosya(a.hafiza))
    if a.ay:
        satirlar = [s for s in satirlar if s["tarih"].startswith(a.ay)]
    if a.musteri:
        satirlar = [s for s in satirlar if s["musteri"].lower() == a.musteri.lower()]
    if a.bekleyen:
        satirlar = [s for s in satirlar if s["durum"] == "bekliyor"]
    if not satirlar:
        print("Kayıt yok.")
        return
    print("| No | Tarih | Tür | Kategori | Müşteri | Proje | Tutar | Durum | Vade |")
    print("|---|---|---|---|---|---|---|---|---|")
    for s in satirlar:
        durum = "GECİKMİŞ" if gecikmis(s) else s["durum"]
        print(f"| {s['no']} | {s['tarih']} | {s['tur']} | {s['kategori']} | {s['musteri']} | "
              f"{s['proje']} | {tl(float(s['tutar']))} | {durum} | {s['vade']} |")


def ozet(a) -> None:
    tum = oku(dosya(a.hafiza))
    if not tum:
        print("Henüz finans kaydı yok.")
        return
    donem = [s for s in tum if not a.ay or s["tarih"].startswith(a.ay)]
    baslik = a.ay or "tüm zamanlar"

    def toplam(kayitlar, tur, durum=None):
        return sum(float(s["tutar"]) for s in kayitlar
                   if s["tur"] == tur and (durum is None or s["durum"] == durum))

    gelir_tahsil = toplam(donem, "gelir", "odendi")
    gelir_fatura = toplam(donem, "gelir")
    gider = toplam(donem, "gider")
    net = gelir_fatura - gider
    marj = (net / gelir_fatura * 100) if gelir_fatura else 0.0

    print(f"## Finans özeti — {baslik}")
    print("| Kalem | Tutar |\n|---|---|")
    print(f"| Kesilen / kaydedilen gelir | {tl(gelir_fatura)} |")
    print(f"| Tahsil edilen gelir | {tl(gelir_tahsil)} |")
    print(f"| Gider | {tl(gider)} |")
    print(f"| Net kâr (gelir − gider) | {tl(net)} |")
    print(f"| Kâr marjı | {yuzde(marj)} |")
    print(f"| Nakit farkı (tahsilat − ödenen gider) | {tl(gelir_tahsil - toplam(donem, 'gider', 'odendi'))} |")

    # Alacaklar her zaman tüm kayıtlardan
    bekleyen = [s for s in tum if s["tur"] == "gelir" and s["durum"] == "bekliyor"]
    geciken = [s for s in bekleyen if gecikmis(s)]
    print(f"\nBekleyen alacak: {tl(sum(float(s['tutar']) for s in bekleyen))} ({len(bekleyen)} kayıt)")
    borc = [s for s in tum if s["tur"] == "gider" and s["durum"] == "bekliyor"]
    if borc:
        print(f"Ödenmemiş gider: {tl(sum(float(s['tutar']) for s in borc))} ({len(borc)} kayıt)")

    musteri_gelir: dict[str, float] = defaultdict(float)
    musteri_gider: dict[str, float] = defaultdict(float)
    kategori_gider: dict[str, float] = defaultdict(float)
    for s in donem:
        if s["tur"] == "gelir":
            musteri_gelir[s["musteri"] or "-"] += float(s["tutar"])
        else:
            kategori_gider[s["kategori"]] += float(s["tutar"])
            if s["musteri"]:
                musteri_gider[s["musteri"]] += float(s["tutar"])
    if musteri_gelir:
        print("\n| Müşteri | Gelir | Doğrudan gider | Katkı |\n|---|---|---|---|")
        for m, g in sorted(musteri_gelir.items(), key=lambda x: -x[1]):
            print(f"| {m} | {tl(g)} | {tl(musteri_gider[m])} | {tl(g - musteri_gider[m])} |")
    if kategori_gider:
        print("\n| Gider kategorisi | Tutar |\n|---|---|")
        for k, g in sorted(kategori_gider.items(), key=lambda x: -x[1]):
            print(f"| {k} | {tl(g)} |")

    uyarilar = []
    for s in geciken:
        gun = (BUGUN - dt.date.fromisoformat(s["vade"])).days
        uyarilar.append(f"Vadesi {gun} gün geçmiş alacak: #{s['no']} {s['musteri']} {tl(float(s['tutar']))}")
    if gelir_fatura and marj < 30:
        uyarilar.append(f"Kâr marjı düşük ({yuzde(marj)}); fiyatları veya maliyetleri gözden geçirin.")
    if gelir_fatura and gelir_tahsil / gelir_fatura < 0.6:
        uyarilar.append(f"Tahsilat oranı düşük ({yuzde(gelir_tahsil / gelir_fatura * 100)}).")
    if musteri_gelir and gelir_fatura and max(musteri_gelir.values()) / gelir_fatura > 0.5 and len(musteri_gelir) > 1:
        m = max(musteri_gelir, key=musteri_gelir.get)
        uyarilar.append(f"Gelirin {yuzde(musteri_gelir[m] / gelir_fatura * 100)} kadarı tek müşteriden ({m}): bağımlılık riski.")
    if net < 0:
        uyarilar.append("Dönem zararda.")
    print("\n### Uyarılar")
    print("\n".join(f"- ⚠ {u}" for u in uyarilar) if uyarilar else "- Yok")


def proje(a) -> None:
    kayit = [s for s in oku(dosya(a.hafiza)) if s["proje"] == a.proje]
    if not kayit:
        sys.exit(f"Projeye ait kayıt yok: {a.proje}")
    gelir = sum(float(s["tutar"]) for s in kayit if s["tur"] == "gelir")
    gider = sum(float(s["tutar"]) for s in kayit if s["tur"] == "gider")
    tahsil = sum(float(s["tutar"]) for s in kayit if s["tur"] == "gelir" and s["durum"] == "odendi")
    marj = (gelir - gider) / gelir * 100 if gelir else 0
    print(f"Proje: {a.proje}")
    print(f"Gelir {tl(gelir)} (tahsil edilen {tl(tahsil)}) · Gider {tl(gider)} · "
          f"Kâr {tl(gelir - gider)} · Marj {yuzde(marj)}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    alt = p.add_subparsers(dest="komut", required=True)

    def ortak(sp):
        sp.add_argument("--hafiza", default="ajans-hafiza")
        return sp

    e = ortak(alt.add_parser("ekle"))
    e.add_argument("--tur", choices=["gelir", "gider"], required=True)
    e.add_argument("--tutar", type=float, required=True)
    e.add_argument("--kategori", required=True,
                   help="ör. paket, tek-is, reklam-yonetimi / abonelik, freelancer, reklam-butcesi, ekipman, vergi")
    e.add_argument("--musteri"); e.add_argument("--proje"); e.add_argument("--aciklama")
    e.add_argument("--kdv", type=float)
    e.add_argument("--durum", choices=["odendi", "bekliyor"], default="odendi")
    e.add_argument("--vade"); e.add_argument("--tarih")
    e.set_defaults(f=ekle)

    o = ortak(alt.add_parser("ode")); o.add_argument("--no", type=int, required=True)
    o.add_argument("--tarih"); o.set_defaults(f=ode)

    li = ortak(alt.add_parser("liste")); li.add_argument("--ay"); li.add_argument("--musteri")
    li.add_argument("--bekleyen", action="store_true"); li.set_defaults(f=liste)

    oz = ortak(alt.add_parser("ozet")); oz.add_argument("--ay"); oz.set_defaults(f=ozet)

    pr = ortak(alt.add_parser("proje")); pr.add_argument("--proje", required=True); pr.set_defaults(f=proje)

    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
