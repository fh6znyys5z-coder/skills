#!/usr/bin/env python3
"""Müşterinin gönderdiği materyalden (PDF, PNG, JPG) kurumsal kimliği ÖLÇEREK çıkarır.

Kullanım:
    python3 marka_analiz.py kaynak.pdf [kaynak2.png ...] -o markalar/<marka>/analiz [--dpi 200]

Çıktı klasörüne:
  - sayfa-N.png          PDF sayfalarının render'ı (Read ile açıp bak)
  - analiz.md            gömülü fontlar, renk paleti (HEX, oran), doygun vurgu renkleri,
                         nötr tonlar, PDF'ten metin (iletişim bilgisi, slogan arayışı için)

Bu araç bir başlangıçtır: rengin ROLÜNÜ (zemin, vurgu, metin) belirlemek için render'lara
bakıp ilgili bölgeden ölçüm yapmak tasarımcının işidir. Ölçülmeyen değer kılavuza yazılmaz.
"""
import argparse
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

from PIL import Image


def pdf_render(pdf: Path, hedef: Path, dpi: int) -> list[Path]:
    if not shutil.which("pdftoppm"):
        sys.exit("pdftoppm bulunamadı (poppler-utils kurun)")
    onek = hedef / f"{pdf.stem}-sayfa"
    subprocess.run(["pdftoppm", "-r", str(dpi), "-png", str(pdf), str(onek)], check=True)
    return sorted(hedef.glob(f"{pdf.stem}-sayfa-*.png"))


def pdf_fontlar_ve_metin(pdf: Path) -> tuple[set[str], str]:
    try:
        from pypdf import PdfReader
    except ImportError:
        return set(), "(pypdf yok: pip install pypdf)"
    r = PdfReader(str(pdf))
    fontlar, metin = set(), []
    for p in r.pages:
        res = p.get("/Resources") or {}
        for v in (res.get("/Font") or {}).values():
            ad = str(v.get_object().get("/BaseFont", ""))
            fontlar.add(re.sub(r"^/[A-Z]{6}\+", "", ad).lstrip("/"))
        metin.append(p.extract_text() or "")
    return fontlar, "\n".join(metin)


def palet(goruntuler: list[Path]) -> tuple[list, list]:
    sayac: Counter = Counter()
    for g in goruntuler:
        im = Image.open(g).convert("RGB")
        im.thumbnail((900, 900))
        sayac.update(im.getdata())
    toplam = sum(sayac.values())
    # yakın renkleri birleştir (±6)
    gruplar: list[list] = []
    for renk, adet in sayac.most_common(3000):
        for grup in gruplar:
            if all(abs(a - b) <= 6 for a, b in zip(renk, grup[0])):
                grup[1] += adet
                break
        else:
            gruplar.append([renk, adet])
    gruplar.sort(key=lambda x: -x[1])
    doygun = [(r, a / toplam) for r, a in gruplar if max(r) - min(r) >= 60][:10]
    notr = [(r, a / toplam) for r, a in gruplar if max(r) - min(r) < 60][:10]
    return doygun, notr


def hexle(r) -> str:
    return "#%02X%02X%02X" % r


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("kaynaklar", nargs="+")
    p.add_argument("-o", "--cikti", required=True)
    p.add_argument("--dpi", type=int, default=200)
    a = p.parse_args()
    hedef = Path(a.cikti)
    hedef.mkdir(parents=True, exist_ok=True)

    goruntuler, fontlar, metinler = [], set(), []
    for k in map(Path, a.kaynaklar):
        if not k.exists():
            sys.exit(f"Dosya yok: {k}")
        if k.suffix.lower() == ".pdf":
            goruntuler += pdf_render(k, hedef, a.dpi)
            f, m = pdf_fontlar_ve_metin(k)
            fontlar |= f
            metinler.append(m)
        else:
            goruntuler.append(k)

    doygun, notr = palet(goruntuler)
    tum_metin = "\n".join(metinler)
    epostalar = sorted(set(re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", tum_metin)))
    webler = sorted(set(re.findall(r"(?:www\.)?[\w-]+\.(?:com|net|org|com\.tr|io)(?:\.tr)?\b", tum_metin)) - {e.split("@")[1] for e in epostalar})
    instagram = sorted(set(re.findall(r"@[A-Za-z0-9_.]{3,}", tum_metin)) - {"@" + e.split("@")[1] for e in epostalar})

    satirlar = ["# Marka analizi (otomatik ölçüm)", "",
                "Kaynaklar: " + ", ".join(a.kaynaklar), "",
                "## Gömülü fontlar", *(f"- {f}" for f in sorted(fontlar) or ["(PDF değil ya da font bulunamadı)"]), "",
                "## Doygun (vurgu) renkler — alan oranıyla", "| HEX | Oran |", "|---|---|",
                *(f"| `{hexle(r)}` | %{o * 100:.2f} |" for r, o in doygun), "",
                "## Nötr tonlar (zemin, metin, çizgi adayları)", "| HEX | Oran |", "|---|---|",
                *(f"| `{hexle(r)}` | %{o * 100:.2f} |" for r, o in notr), "",
                "## Metinden bulunan iletişim izleri",
                f"- E-posta: {', '.join(epostalar) or '-'}",
                f"- Web: {', '.join(webler) or '-'}",
                f"- Sosyal: {', '.join(instagram) or '-'}", "",
                "## Render'lar", *(f"- {g}" for g in goruntuler), "",
                "## Sıradaki adımlar (tasarımcı)",
                "1. Render'lara Read ile bak; logo, başlık, etiket, kart, zemin bölgelerini belirle.",
                "2. Her rol için o bölgeden ölçüm yap (rengin rolünü bu tablo tek başına söylemez).",
                "3. Logoyu kırpıp yeniden çizmeden kullan ya da birebir vektörleştir; orijinalle yan yana karşılaştır.",
                "4. `ajans-hafiza/markalar/<marka>.md` kılavuzunu yalnızca ölçülmüş/verilmiş değerlerle yaz; eksikleri müşteriye sor."]
    (hedef / "analiz.md").write_text("\n".join(satirlar) + "\n", encoding="utf-8")
    print(f"Analiz: {hedef / 'analiz.md'} · {len(goruntuler)} görüntü · {len(fontlar)} font")


if __name__ == "__main__":
    main()
