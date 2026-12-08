#!/usr/bin/env python3
"""Uzun kare dizisi render'larını parça parça, arka planda ve kaldığı yerden devam ederek yürütür.

Sahne betiği (bpy) kare aralığını `bas=N son=M` (anahtar adları değiştirilebilir) argümanlarıyla
almalı ve kareleri --kareler klasörüne `--desen` adıyla yazmalıdır (ör. 0001.png).

Alt komutlar
  tahmin   Seçilen örnek kareleri gerçekten render eder, süreyi ölçer, tüm aralığa yayar.
  calistir Eksik kareleri bulur, bozuk/yer tutucu dosyaları siler, eksikleri parçalara bölüp sırayla
           render eder; her parçadan sonra günlüğe yazar. Öldürülürse aynı komutla devam eder.
  durum    Biten/eksik kare sayısı, ortalama sn/kare ve kalan süre tahmini.

Örnek
  PY=/home/user/skills/.venv-blender/bin/python
  python3 parca_render.py tahmin   --python $PY --sahne sahne.py --kareler test/ --ornekler 1,150,300 \
          --aralik 1-360 --arg mod=son
  python3 parca_render.py calistir --python $PY --sahne sahne.py --kareler render/ --aralik 1-360 \
          --parca 10 --arg mod=son --nice 10
  python3 parca_render.py durum    --kareler render/ --aralik 1-360

Güvenlik
- Aynı klasörde ikinci bir calistir çalışamaz (.render.kilit; sahibi ölü süreçse kilit devralınır).
- Bir kare yalnız PNG ise IEND ile bitiyorsa, diğer biçimlerde --esik baytından büyükse "bitti" sayılır.
  Blender'ın "Placeholders" seçeneğinin bıraktığı boş dosyalar ve yarım yazılmış PNG'ler silinip yeniden çizilir.
"""
import argparse
import csv
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

GUNLUK = "render-gunlugu.csv"
KILIT = ".render.kilit"


def aralik_coz(metin):
    kareler = []
    for parca in metin.split(","):
        parca = parca.strip()
        if "-" in parca:
            a, b = parca.split("-")
            kareler.extend(range(int(a), int(b) + 1))
        elif parca:
            kareler.append(int(parca))
    return sorted(set(kareler))


def kare_yolu(klasor, desen, f):
    return Path(klasor) / desen.format(f)


def kare_tamam(yol, esik):
    try:
        boyut = yol.stat().st_size
    except FileNotFoundError:
        return False
    if boyut < esik:
        return False
    if yol.suffix.lower() == ".png":
        with open(yol, "rb") as fh:
            fh.seek(-12, os.SEEK_END)
            return b"IEND" in fh.read()
    return True


def eksikleri_bul(a, temizle=False):
    eksik, silinen = [], []
    for f in aralik_coz(a.aralik):
        yol = kare_yolu(a.kareler, a.desen, f)
        if kare_tamam(yol, a.esik):
            continue
        if yol.exists() and temizle:
            yol.unlink()
            silinen.append(f)
        eksik.append(f)
    return eksik, silinen


def parcala(kareler, boy):
    """Eksik kareleri bitişik dizilere, sonra en fazla `boy` karelik parçalara böler."""
    diziler, simdiki = [], []
    for f in kareler:
        if simdiki and (f != simdiki[-1] + 1 or len(simdiki) >= boy):
            diziler.append(simdiki)
            simdiki = []
        simdiki.append(f)
    if simdiki:
        diziler.append(simdiki)
    return [(d[0], d[-1]) for d in diziler]


def komut_kur(a, bas, son):
    k = []
    if a.nice:
        k += ["nice", "-n", str(a.nice)]
    k += [a.python, a.sahne, "--", f"{a.bas_anahtar}={bas}", f"{a.son_anahtar}={son}"]
    k += list(a.arg or [])
    return k


def gunluge_yaz(klasor, satir):
    yol = Path(klasor) / GUNLUK
    yeni = not yol.exists()
    with open(yol, "a", newline="") as fh:
        w = csv.writer(fh)
        if yeni:
            w.writerow(["zaman", "bas", "son", "kare", "sure_sn", "sn_kare", "yuk", "durum"])
        w.writerow(satir)


def yuk():
    try:
        return float(open("/proc/loadavg").read().split()[0])
    except OSError:
        return -1.0


def sure_yaz(sn):
    sn = int(sn)
    return f"{sn // 3600} sa {sn % 3600 // 60:02d} dk" if sn >= 3600 else f"{sn // 60} dk {sn % 60:02d} sn"


def kilit_al(klasor):
    yol = Path(klasor) / KILIT
    if yol.exists():
        try:
            pid = int(yol.read_text().strip() or 0)
            os.kill(pid, 0)
            sys.exit(f"Bu klasörde başka bir render sürüyor (pid {pid}). İki render aynı CPU'yu paylaşırsa "
                     f"ölçümler ve süre bütçesi bozulur. Bekleyin ya da o süreci durdurun.")
        except (ValueError, ProcessLookupError):
            print(f"Eski kilit (ölü süreç) devralındı: {yol}", file=sys.stderr)
        except PermissionError:
            sys.exit(f"Kilit sahibi süreç başka kullanıcıya ait: {yol}")
    yol.write_text(str(os.getpid()))
    return yol


def calistir(a):
    Path(a.kareler).mkdir(parents=True, exist_ok=True)
    kilit = kilit_al(a.kareler)
    try:
        eksik, silinen = eksikleri_bul(a, temizle=True)
        toplam = len(aralik_coz(a.aralik))
        if silinen:
            print(f"Bozuk/yer tutucu silindi: {len(silinen)} kare ({silinen[:8]}{'…' if len(silinen) > 8 else ''})")
        if not eksik:
            print(f"Tüm kareler hazır ({toplam}/{toplam}).")
            return
        parcalar = parcala(eksik, a.parca)
        print(f"Eksik {len(eksik)}/{toplam} kare → {len(parcalar)} parça. Günlük: {Path(a.kareler) / GUNLUK}")
        if yuk() > (os.cpu_count() or 4) * 0.5:
            print(f"UYARI: başlangıç yükü {yuk():.1f}; CPU başka işle paylaşılıyor olabilir, süreler şişer.")
        biten = toplam - len(eksik)
        gecen, cizilen = 0.0, 0
        for i, (bas, son) in enumerate(parcalar, 1):
            komut = komut_kur(a, bas, son)
            print(f"[{i}/{len(parcalar)}] f{bas}–{son}: {' '.join(komut)}", flush=True)
            t0 = time.time()
            log = Path(a.kareler) / f".parca_{bas:05d}_{son:05d}.log"
            with open(log, "w") as fh:
                r = subprocess.run(komut, stdout=fh, stderr=subprocess.STDOUT)
            sure = time.time() - t0
            n = son - bas + 1
            yapilan = sum(kare_tamam(kare_yolu(a.kareler, a.desen, f), a.esik) for f in range(bas, son + 1))
            durum = "tamam" if (r.returncode == 0 and yapilan == n) else f"HATA rc={r.returncode} {yapilan}/{n}"
            gunluge_yaz(a.kareler, [datetime.now().isoformat(timespec="seconds"), bas, son, n,
                                    f"{sure:.1f}", f"{sure / max(n, 1):.1f}", f"{yuk():.2f}", durum])
            if durum != "tamam":
                print(f"  {durum}; ayrıntı: {log}", file=sys.stderr)
                if not a.devam_et:
                    sys.exit(2)
            else:
                log.unlink(missing_ok=True)
            biten += yapilan
            gecen += sure
            cizilen += yapilan
            if cizilen:
                kalan = (toplam - biten) * gecen / cizilen
                print(f"  {sure:.0f} sn ({sure / n:.1f} sn/kare) · {biten}/{toplam} · kalan ≈ {sure_yaz(kalan)}",
                      flush=True)
        print("Bitti." if biten == toplam else f"Eksik kaldı: {toplam - biten} kare (aynı komutla devam edin).")
    finally:
        kilit.unlink(missing_ok=True)


def durum(a):
    toplam = len(aralik_coz(a.aralik))
    eksik, _ = eksikleri_bul(a)
    biten = toplam - len(eksik)
    print(f"Biten {biten}/{toplam} (%{100 * biten / max(toplam, 1):.0f})")
    if eksik:
        print(f"Eksik parçalar: {parcala(eksik, 10**9)[:12]}")
    g = Path(a.kareler) / GUNLUK
    if g.exists():
        satirlar = [s for s in csv.DictReader(open(g)) if s["durum"] == "tamam"]
        if satirlar:
            sn = sum(float(s["sure_sn"]) for s in satirlar) / sum(int(s["kare"]) for s in satirlar)
            print(f"Ölçülen ortalama {sn:.1f} sn/kare · kalan ≈ {sure_yaz(sn * len(eksik))}")
    k = Path(a.kareler) / KILIT
    if k.exists():
        print(f"Kilit: pid {k.read_text().strip()} (render sürüyor olabilir)")


def tahmin(a):
    Path(a.kareler).mkdir(parents=True, exist_ok=True)
    ornekler = aralik_coz(a.ornekler)
    hepsi = aralik_coz(a.aralik)
    if yuk() > (os.cpu_count() or 4) * 0.5:
        print(f"UYARI: yük {yuk():.1f}; ölçüm başka bir işle kirlenebilir. Mümkünse CPU boşken ölçün.")
    olcum = {}
    for f in ornekler:
        t0 = time.time()
        r = subprocess.run(komut_kur(a, f, f), capture_output=True, text=True)
        sure = time.time() - t0
        ok = r.returncode == 0 and kare_tamam(kare_yolu(a.kareler, a.desen, f), a.esik)
        olcum[f] = sure
        print(f"f{f}: {sure:.1f} sn {'' if ok else '(HATA: kare yok; ' + r.stdout[-300:] + r.stderr[-300:] + ')'}")
        gunluge_yaz(a.kareler, [datetime.now().isoformat(timespec="seconds"), f, f, 1, f"{sure:.1f}",
                                f"{sure:.1f}", f"{yuk():.2f}", "tahmin" if ok else "tahmin-HATA"])
    # her kare en yakın ölçülmüş örneğin süresini alır (bölüm bazlı yayma)
    toplam = sum(olcum[min(ornekler, key=lambda o: abs(o - f))] for f in hepsi)
    print(f"\n{len(hepsi)} kare için tahmin: {sure_yaz(toplam)} "
          f"(ortalama {toplam / len(hepsi):.1f} sn/kare; sahne yükleme süresi her parçada bir kez eklenir).")
    print("Tahmin, betiğin her çağrıda sahneyi yeniden kurma süresini içerir; parça boyu büyüdükçe gerçek süre düşer.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    alt = ap.add_subparsers(dest="komut", required=True)
    for ad in ("tahmin", "calistir", "durum"):
        s = alt.add_parser(ad)
        s.add_argument("--kareler", required=True, help="kare klasörü (sahnenin yazdığı yer)")
        s.add_argument("--aralik", default="1-360", help="ör. 1-360 ya da 1-60,151-270")
        s.add_argument("--desen", default="{:04d}.png", help="kare dosya adı deseni")
        s.add_argument("--esik", type=int, default=1024, help="bu bayttan küçük dosya bozuk sayılır")
        if ad != "durum":
            s.add_argument("--python", default=sys.executable, help="bpy kurulu python")
            s.add_argument("--sahne", required=True)
            s.add_argument("--arg", action="append", help="sahneye ek argüman k=v (tekrarlanabilir)")
            s.add_argument("--bas-anahtar", default="bas")
            s.add_argument("--son-anahtar", default="son")
            s.add_argument("--nice", type=int, default=0)
        if ad == "calistir":
            s.add_argument("--parca", type=int, default=10, help="parça başına en fazla kare")
            s.add_argument("--devam-et", action="store_true", help="hatalı parçadan sonra durma")
        if ad == "tahmin":
            s.add_argument("--ornekler", required=True, help="ölçülecek kareler, ör. 1,150,300")
    a = ap.parse_args()
    {"tahmin": tahmin, "calistir": calistir, "durum": durum}[a.komut](a)


if __name__ == "__main__":
    main()
