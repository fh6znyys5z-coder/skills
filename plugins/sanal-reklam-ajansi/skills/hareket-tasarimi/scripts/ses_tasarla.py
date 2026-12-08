#!/usr/bin/env python3
"""Telifsiz, tamamen ffmpeg ile üretilen sentetik ses tasarımı.

Hiçbir örnek (sample), müzik ya da kütüphane sesi kullanılmaz: her ses matematiksel bir
ifade (aevalsrc) veya üretilmiş gürültüden (anoisesrc) süzgeçle oluşturulur. Bu yüzden
lisans sorunu yoktur; Reels'te "orijinal ses" olarak yayınlanabilir.

Kullanım:
  python3 ses_tasarla.py olaylar.json -o ses.wav [--lufs -14] [--tp -1.5] [--dalga dalga.png]
  python3 ses_tasarla.py --ornek > olaylar.json        # örnek olay dosyası
  python3 ses_tasarla.py --normalize girdi.wav -o cikti.wav   # yalnız -14 LUFS'e getir

Olay türleri (tüm zamanlar saniye; "kazanc_db" her olayda isteğe bağlı):
  ugultu    bas, son, frekans=55, zarf=[[t,kazanc],...] (olay-içi değil, mutlak zaman)
            düşük frekanslı elektrik/ekran uğultusu; yavaş LFO, hafif stereo
  nabiz     bas, son, bpm=60, frekans=46      düşük tempolu elektronik nabız (kick benzeri)
  whoosh    t (başlangıç), sure=0.6, yon=yukari|asagi, f1, f2   süpürülen bant geçiren gürültü
  tik       t, ton=3200                         piksel "tık"ı (kısa, parlak, oda kuyruğu)
  kilit     t                                   mekanik modül kilidi (gövde + mandal)
  darbe     t, sure=1.2                         alçak darbe / sub düşüşü (ekran açılışı)
  parlama   t, sure=2.5, kok=220                ışık yayılımı: yavaş açılan parlak akor
  dusus     t, sure=0.8, f1=220, f2=55          düşen ton (ışıklar kararır)
  serpinti  bas, son, adet=8, tohum=1           rastgele küçük tıklar (piksel dağılması)
"""
import argparse
import json
import math
import random
import re
import subprocess
import sys
import tempfile
from pathlib import Path

SR = 48000

ORNEK = {
    "sure": 6.0,
    "olaylar": [
        {"tur": "ugultu", "bas": 0, "son": 6, "frekans": 55,
         "zarf": [[0, 0], [0.3, 1], [5.4, 1], [6, 0]], "kazanc_db": -8},
        {"tur": "tik", "t": 0.3, "kazanc_db": -6},
        {"tur": "whoosh", "t": 1.0, "sure": 0.7, "yon": "yukari", "kazanc_db": -6},
        {"tur": "kilit", "t": 2.0, "kazanc_db": -6},
        {"tur": "darbe", "t": 3.0, "kazanc_db": -4},
        {"tur": "parlama", "t": 3.0, "sure": 2.5, "kazanc_db": -10},
        {"tur": "serpinti", "bas": 4.5, "son": 5.0, "adet": 6, "kazanc_db": -14},
    ],
}


def calistir(komut, sessiz=False):
    if not sessiz:
        print("$ " + " ".join(str(k) for k in komut), file=sys.stderr)
    r = subprocess.run([str(k) for k in komut], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("ffmpeg hatası:\n" + r.stderr[-3000:])
    return r.stderr


def _zarf_ifadesi(noktalar, degisken="t"):
    """[[t,g],...] -> parçalı doğrusal ffmpeg ifadesi."""
    n = sorted(noktalar)
    if len(n) == 1:
        return f"{n[0][1]}"
    ifade = f"{n[-1][1]}"
    for (t0, g0), (t1, g1) in reversed(list(zip(n[:-1], n[1:]))):
        dt = max(t1 - t0, 1e-6)
        ifade = f"if(lt({degisken},{t1}),{g0}+({g1}-{g0})*({degisken}-{t0})/{dt},{ifade})"
    return f"if(lt({degisken},{n[0][0]}),{n[0][1]},{ifade})"


class Grafik:
    def __init__(self, gecici: Path):
        self.zincirler = []
        self.etiketler = []
        self.gecici = gecici
        self.sayac = 0

    def yeni(self):
        self.sayac += 1
        return f"o{self.sayac}"

    def ekle(self, kaynak_zincir: str, bas: float, kazanc_db: float):
        e = self.yeni()
        gecikme = max(0, int(round(bas * 1000)))
        self.zincirler.append(
            f"{kaynak_zincir},aformat=sample_fmts=fltp:sample_rates={SR}:channel_layouts=stereo,"
            f"volume={kazanc_db}dB,adelay={gecikme}:all=1[{e}]")
        self.etiketler.append(e)

    # --- olay üreticileri ---------------------------------------------------------------
    def ugultu(self, o):
        bas, son = float(o["bas"]), float(o["son"])
        f = float(o.get("frekans", 55))
        d = son - bas
        def kanal(detune, faz):
            # temel + harmonikler: telefon hoparlörü ~150 Hz altını vermez, uğultu
            # harmoniklerden (110–275 Hz) duyulur
            return (f"(0.50*sin(2*PI*{f + detune}*t+{faz})+0.30*sin(2*PI*{2 * f + detune}*t+0.4)"
                    f"+0.15*sin(2*PI*{3 * f}*t)+0.08*sin(2*PI*{4 * f + 0.7}*t)"
                    f"+0.04*sin(2*PI*{5 * f - 0.4}*t))"
                    f"*(0.86+0.14*sin(2*PI*0.23*t+{faz}))")
        ton = f"aevalsrc=exprs='{kanal(0, 0)}|{kanal(0.35, 1.1)}':s={SR}:d={d}"
        hava = self.yeni()
        # hava: alçak geçiren kahverengi gürültü (oda/klima dokusu)
        self.zincirler.append(
            f"anoisesrc=color=brown:r={SR}:d={d}:a=0.5:seed=11,lowpass=f=260,highpass=f=30,"
            f"volume=0.35,aformat=channel_layouts=stereo[{hava}]")
        t_ = self.yeni()
        self.zincirler.append(f"{ton}[{t_}]")
        zarf = o.get("zarf", [[bas, 1], [son, 1]])
        zarf_yerel = [[float(a) - bas, float(b)] for a, b in zarf]
        zincir = (f"[{t_}][{hava}]amix=inputs=2:normalize=0,lowpass=f=900,"
                  f"volume=volume='{_zarf_ifadesi(zarf_yerel)}':eval=frame")
        self.ekle(zincir, bas, o.get("kazanc_db", -8))

    def nabiz(self, o):
        bas, son = float(o["bas"]), float(o["son"])
        bpm = float(o.get("bpm", 60))
        f = float(o.get("frekans", 46))
        p = 60.0 / bpm
        tb = f"mod(t,{p})"
        ifade = (f"0.9*sin(2*PI*({f}*{tb}+2.6*(1-exp(-{tb}*28))))*exp(-{tb}*7.5)"
                 f"+0.12*sin(2*PI*1800*{tb})*exp(-{tb}*300)")
        zincir = (f"aevalsrc=exprs='{ifade}':s={SR}:d={son - bas},lowpass=f=2500,"
                  f"afade=t=out:st={max(0, son - bas - 0.15)}:d=0.15")
        self.ekle(zincir, bas, o.get("kazanc_db", -10))

    def whoosh(self, o):
        t, d = float(o["t"]), float(o.get("sure", 0.6))
        yukari = o.get("yon", "yukari") == "yukari"
        f1 = float(o.get("f1", 250 if yukari else 5000))
        f2 = float(o.get("f2", 5000 if yukari else 250))
        tepe = 0.72 if yukari else 0.3
        a = math.log(0.5) / math.log(tepe)
        kollar = []
        for i, tohum in enumerate((3, 7)):
            ad = f"bandpass@w{self.sayac}_{i}"
            cmd = self.gecici / f"w{self.sayac}_{i}.cmd"
            cmd.write_text(f"0.0-{d:.4f} [expr] {ad} f '{f1}*pow({f2 / f1},TI)';\n")
            k = self.yeni()
            self.zincirler.append(
                f"anoisesrc=color=pink:r={SR}:d={d}:a=0.9:seed={tohum + int(t * 100)},"
                f"asendcmd=f='{cmd}',{ad}=f={f1}:width_type=q:w=1.4,"
                f"volume=volume='pow(sin(PI*pow(min(t/{d},1),{a:.4f})),2)':eval=frame[{k}]")
            kollar.append(k)
        zincir = (f"[{kollar[0]}][{kollar[1]}]amerge=inputs=2,"
                  f"aecho=0.8:0.5:45|90:0.25|0.15,highpass=f=80")
        self.ekle(zincir, t, o.get("kazanc_db", -6))

    def tik(self, o):
        t = float(o["t"])
        ton = float(o.get("ton", 3200))
        ifade = (f"0.85*sin(2*PI*{ton}*t)*exp(-t*95)+0.45*sin(2*PI*{ton * 1.51}*t)*exp(-t*150)"
                 f"+0.35*sin(2*PI*120*t)*exp(-t*38)")
        zincir = (f"aevalsrc=exprs='{ifade}|{ifade}':s={SR}:d=0.35,"
                  f"aecho=0.8:0.35:23|41:0.22|0.12")
        self.ekle(zincir, t, o.get("kazanc_db", -6))

    def kilit(self, o):
        t = float(o["t"])
        m = 0.034
        ifade = (f"0.8*sin(2*PI*170*t)*exp(-t*42)+0.4*sin(2*PI*2300*t)*exp(-t*220)"
                 f"+if(gt(t,{m}),0.45*sin(2*PI*3100*(t-{m}))*exp(-(t-{m})*240),0)")
        zincir = (f"aevalsrc=exprs='{ifade}|{ifade}':s={SR}:d=0.4,"
                  f"aecho=0.8:0.3:31|57:0.2|0.1,lowpass=f=7000")
        self.ekle(zincir, t, o.get("kazanc_db", -6))

    def darbe(self, o):
        t, d = float(o["t"]), float(o.get("sure", 1.2))
        ifade = (f"0.95*sin(2*PI*(38*t+6.5*(1-exp(-t*12))))*exp(-t*3.2)"
                 f"+0.25*sin(2*PI*(76*t+3*(1-exp(-t*12))))*exp(-t*5)")
        zincir = (f"aevalsrc=exprs='{ifade}|{ifade}':s={SR}:d={d},"
                  f"afade=t=out:st={d * 0.7}:d={d * 0.3}")
        self.ekle(zincir, t, o.get("kazanc_db", -4))

    def parlama(self, o):
        t, d = float(o["t"]), float(o.get("sure", 2.5))
        k = float(o.get("kok", 220))
        oranlar = [1, 1.5, 2, 3, 4.0, 6.0]
        genlik = [0.30, 0.22, 0.18, 0.10, 0.06, 0.035]
        def kanal(det):
            return "+".join(f"{g}*sin(2*PI*{k * r * (1 + det * (i % 2 * 2 - 1))}*t)"
                            for i, (r, g) in enumerate(zip(oranlar, genlik)))
        zarf = f"(1-exp(-t*7))*exp(-t*{2.2 / d:.4f})*(0.9+0.1*sin(2*PI*7*t))"
        zincir = (f"aevalsrc=exprs='({kanal(0.0015)})*{zarf}|({kanal(-0.0015)})*{zarf}':s={SR}:d={d},"
                  f"lowpass=f=6000,aecho=0.8:0.6:120|190:0.3|0.22,"
                  f"afade=t=out:st={d * 0.75}:d={d * 0.25}")
        self.ekle(zincir, t, o.get("kazanc_db", -10))

    def dusus(self, o):
        t, d = float(o["t"]), float(o.get("sure", 0.8))
        f1, f2 = float(o.get("f1", 220)), float(o.get("f2", 55))
        r = math.log(f2 / f1) / d
        faz = f"{f1}*(exp({r}*t)-1)/{r}"
        ifade = f"0.7*sin(2*PI*{faz})*sin(PI*min(t/{d},1))"
        zincir = f"aevalsrc=exprs='{ifade}|{ifade}':s={SR}:d={d},lowpass=f=1200"
        self.ekle(zincir, t, o.get("kazanc_db", -10))

    def serpinti(self, o):
        rnd = random.Random(o.get("tohum", 1))
        bas, son = float(o["bas"]), float(o["son"])
        g = float(o.get("kazanc_db", -14))
        for _ in range(int(o.get("adet", 8))):
            self.tik({"t": rnd.uniform(bas, son), "ton": rnd.uniform(3800, 7200),
                      "kazanc_db": g + rnd.uniform(-5, 0)})


def olcum(dosya):
    """(entegre LUFS, gerçek tepe dBTP, LRA) döndürür."""
    err = calistir(["ffmpeg", "-hide_banner", "-nostats", "-i", dosya, "-af",
                    "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                   sessiz=True)
    j = json.loads(re.findall(r"\{[^{}]*\}", err, re.S)[-1])
    return float(j["input_i"]), float(j["input_tp"]), float(j["input_lra"])


def normalize_et(girdi, cikti, lufs=-14.0, tp=-1.5, kodek=("-c:a", "pcm_s24le")):
    """Kazanç + tepe sınırlayıcı ile hedef LUFS'e yaklaştırır (doğrusal, pompalamasız).
    Kısa (10–20 sn) tasarım seslerinde loudnorm'un dinamik moduna düşmemek için yinelemeli."""
    i0, tp0, _ = olcum(girdi)
    kazanc = lufs - i0
    sinir = 10 ** ((tp - 0.5) / 20)  # örnek tepesi; gerçek tepe için 0.5 dB pay
    with tempfile.TemporaryDirectory() as g:
        ara = str(Path(g) / "ara.wav")
        for _ in range(4):
            calistir(["ffmpeg", "-hide_banner", "-y", "-i", girdi, "-af",
                      f"volume={kazanc:.3f}dB,alimiter=limit={sinir:.4f}:attack=2:release=60:level=0",
                      "-ar", str(SR), "-c:a", "pcm_f32le", ara], sessiz=True)
            i1, tp1, _ = olcum(ara)
            if abs(i1 - lufs) <= 0.3:
                break
            kazanc += lufs - i1
        calistir(["ffmpeg", "-hide_banner", "-y", "-i", ara, "-ar", str(SR), *kodek, cikti],
                 sessiz=True)
    i2, tp2, lra = olcum(cikti)
    print(f"[ses] {cikti}: {i2:.1f} LUFS, gerçek tepe {tp2:.1f} dBTP, LRA {lra:.1f} LU "
          f"(girdi {i0:.1f} LUFS / {tp0:.1f} dBTP)", file=sys.stderr)
    return i2, tp2


def uret(tanim, cikti, lufs, tp, dalga=None):
    sure = float(tanim["sure"])
    with tempfile.TemporaryDirectory() as g:
        gecici = Path(g)
        gr = Grafik(gecici)
        for o in tanim["olaylar"]:
            tur = o["tur"]
            if not hasattr(gr, tur) or tur.startswith("_") or tur in ("ekle", "yeni"):
                sys.exit(f"Bilinmeyen olay türü: {tur}")
            getattr(gr, tur)(o)
        n = len(gr.etiketler)
        karisim = ("".join(f"[{e}]" for e in gr.etiketler)
                   + f"amix=inputs={n}:normalize=0:duration=longest,"
                   f"apad,atrim=0:{sure},afade=t=in:d=0.01,afade=t=out:st={sure - 0.03}:d=0.03[out]")
        betik = gecici / "graf.txt"
        betik.write_text(";\n".join(gr.zincirler + [karisim]))
        ham = str(gecici / "ham.wav")
        calistir(["ffmpeg", "-hide_banner", "-y", "-filter_complex_script", str(betik),
                  "-map", "[out]", "-ar", str(SR), "-c:a", "pcm_f32le", ham])
        (Path(cikti).with_suffix(".filtergraph.txt")).write_text(betik.read_text())
        normalize_et(ham, cikti, lufs, tp)
    if dalga:
        calistir(["ffmpeg", "-hide_banner", "-y", "-i", cikti, "-filter_complex",
                  "showwavespic=s=1800x360:split_channels=0:colors=#22D3EE", "-frames:v", "1",
                  dalga], sessiz=True)
        print(f"[ses] dalga görseli: {dalga}", file=sys.stderr)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("olaylar", nargs="?", help="olay JSON dosyası")
    ap.add_argument("-o", "--cikti", help="çıktı WAV (48 kHz, 24 bit, stereo)")
    ap.add_argument("--lufs", type=float, default=-14.0)
    ap.add_argument("--tp", type=float, default=-1.5, help="gerçek tepe sınırı (dBTP)")
    ap.add_argument("--dalga", help="kontrol için dalga biçimi PNG")
    ap.add_argument("--ornek", action="store_true", help="örnek olay JSON'unu yazdır")
    ap.add_argument("--normalize", help="yalnız bu ses dosyasını hedef LUFS'e getir")
    a = ap.parse_args()
    if a.ornek:
        print(json.dumps(ORNEK, ensure_ascii=False, indent=2))
        return
    if a.normalize:
        normalize_et(a.normalize, a.cikti, a.lufs, a.tp)
        return
    if not (a.olaylar and a.cikti):
        ap.error("olaylar.json ve -o gerekli")
    tanim = json.loads(Path(a.olaylar).read_text(encoding="utf-8"))
    uret(tanim, a.cikti, a.lufs, a.tp, a.dalga)
    print(a.cikti)


if __name__ == "__main__":
    main()
