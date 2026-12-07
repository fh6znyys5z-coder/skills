#!/usr/bin/env python3
"""Ajans hafızasını (bilgi bankası) çalışma klasöründe oluşturur.

Kullanım:
    python3 hafiza_baslat.py [hedef-klasor]   # varsayılan: ./ajans-hafiza

Var olan dosyaların üzerine asla yazmaz; yalnızca eksik olanları şablondan ekler.
Böylece eklenti güncellendiğinde yeni şablon dosyaları da güvenle eklenebilir.
"""
import shutil
import sys
from pathlib import Path

SABLON = Path(__file__).resolve().parent.parent / "templates" / "ajans-hafiza"


def main() -> None:
    hedef = Path(sys.argv[1] if len(sys.argv) > 1 else "ajans-hafiza").resolve()
    eklenen, korunan = [], 0
    for kaynak in sorted(SABLON.rglob("*")):
        if kaynak.is_dir():
            continue
        goreli = kaynak.relative_to(SABLON)
        varis = hedef / goreli
        if varis.exists():
            korunan += 1
            continue
        varis.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(kaynak, varis)
        eklenen.append(str(goreli))
    print(f"Ajans hafızası: {hedef}")
    print(f"  eklenen: {len(eklenen)} dosya, korunan (zaten var): {korunan} dosya")
    for e in eklenen:
        print(f"  + {e}")


if __name__ == "__main__":
    main()
