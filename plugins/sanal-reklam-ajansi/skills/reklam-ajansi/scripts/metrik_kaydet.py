#!/usr/bin/env python3
"""Ajans performans metriklerini kaydeder ve özetler.

Kullanım:
    python3 metrik_kaydet.py ekle --proje ADI --tur gorsel --puan 88 --revizyon 1 \
        [--musteri-puani 4] [--not "kısa not"] [--hafiza ajans-hafiza]
    python3 metrik_kaydet.py musteri --proje ADI --musteri-puani 5 [--hafiza ...]
    python3 metrik_kaydet.py ozet [--hafiza ajans-hafiza]
"""
import argparse
import csv
import datetime as dt
import statistics
import sys
from pathlib import Path

ALANLAR = ["tarih", "proje", "tur", "mudur_puani", "revizyon_sayisi", "musteri_puani", "not"]


def dosya(hafiza: str) -> Path:
    yol = Path(hafiza) / "metrikler.csv"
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


def ekle(a) -> None:
    if not 0 <= a.puan <= 100:
        sys.exit("puan 0-100 arasında olmalı")
    if a.musteri_puani is not None and not 1 <= a.musteri_puani <= 5:
        sys.exit("müşteri puanı 1-5 arasında olmalı")
    yol = dosya(a.hafiza)
    with yol.open("a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([
            dt.date.today().isoformat(), a.proje, a.tur, a.puan, a.revizyon,
            "" if a.musteri_puani is None else a.musteri_puani, a.not_ or "",
        ])
    print(f"Kaydedildi: {a.proje} ({a.tur}) puan={a.puan} revizyon={a.revizyon}")


def musteri(a) -> None:
    yol = dosya(a.hafiza)
    satirlar = oku(yol)
    eslesen = [s for s in satirlar if s["proje"] == a.proje]
    if not eslesen:
        sys.exit(f"Proje bulunamadı: {a.proje}")
    eslesen[-1]["musteri_puani"] = str(a.musteri_puani)
    yaz(yol, satirlar)
    print(f"Müşteri puanı güncellendi: {a.proje} → {a.musteri_puani}/5")


def ort(degerler: list[float]) -> str:
    return f"{statistics.mean(degerler):.1f}" if degerler else "-"


def ozet(a) -> None:
    satirlar = oku(dosya(a.hafiza))
    if not satirlar:
        print("Henüz kayıtlı proje yok.")
        return
    puan = [float(s["mudur_puani"]) for s in satirlar]
    rev = [float(s["revizyon_sayisi"]) for s in satirlar]
    mus = [float(s["musteri_puani"]) for s in satirlar if s["musteri_puani"]]
    print(f"Toplam proje: {len(satirlar)}")
    print(f"Ortalama müdür puanı: {ort(puan)} · ortalama revizyon: {ort(rev)} · "
          f"müşteri memnuniyeti: {ort(mus)}/5 ({len(mus)} yanıt)")
    print(f"İlk denemede onay oranı: %{100 * sum(r == 0 for r in rev) / len(rev):.0f}")

    if len(satirlar) >= 6:
        son, onceki = satirlar[-5:], satirlar[:-5]
        p_son = statistics.mean(float(s["mudur_puani"]) for s in son)
        p_onc = statistics.mean(float(s["mudur_puani"]) for s in onceki)
        r_son = statistics.mean(float(s["revizyon_sayisi"]) for s in son)
        r_onc = statistics.mean(float(s["revizyon_sayisi"]) for s in onceki)
        yon = "↑ gelişiyor" if p_son > p_onc else ("↓ geriliyor" if p_son < p_onc else "→ sabit")
        print(f"Trend (son 5 vs önceki): puan {p_onc:.1f} → {p_son:.1f} {yon}; "
              f"revizyon {r_onc:.1f} → {r_son:.1f}")
    else:
        print("Trend için en az 6 proje gerekli.")

    # Kalibrasyon: müdür yüksek puan verdi ama müşteri memnun değil
    uyumsuz = [s for s in satirlar if s["musteri_puani"]
               and float(s["mudur_puani"]) >= 85 and float(s["musteri_puani"]) <= 2]
    if uyumsuz:
        print("⚠ Kalibrasyon uyarısı — müdür onayladı ama müşteri memnun değil:")
        for s in uyumsuz:
            print(f"  - {s['proje']}: müdür {s['mudur_puani']}, müşteri {s['musteri_puani']}/5")

    turler: dict[str, list[float]] = {}
    for s in satirlar:
        turler.setdefault(s["tur"], []).append(float(s["mudur_puani"]))
    print("İş türüne göre ortalama puan:")
    for t, p in sorted(turler.items(), key=lambda x: statistics.mean(x[1])):
        print(f"  {t}: {statistics.mean(p):.1f} ({len(p)} proje)")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    alt = p.add_subparsers(dest="komut", required=True)

    e = alt.add_parser("ekle")
    e.add_argument("--proje", required=True)
    e.add_argument("--tur", required=True)
    e.add_argument("--puan", type=float, required=True)
    e.add_argument("--revizyon", type=int, default=0)
    e.add_argument("--musteri-puani", type=int)
    e.add_argument("--not", dest="not_")
    e.add_argument("--hafiza", default="ajans-hafiza")
    e.set_defaults(f=ekle)

    m = alt.add_parser("musteri")
    m.add_argument("--proje", required=True)
    m.add_argument("--musteri-puani", type=int, required=True, choices=range(1, 6))
    m.add_argument("--hafiza", default="ajans-hafiza")
    m.set_defaults(f=musteri)

    o = alt.add_parser("ozet")
    o.add_argument("--hafiza", default="ajans-hafiza")
    o.set_defaults(f=ozet)

    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
