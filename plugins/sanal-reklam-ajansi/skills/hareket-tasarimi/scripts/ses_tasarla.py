#!/usr/bin/env python3
"""Telifsiz, tamamen ffmpeg ile üretilen sentetik ses tasarımı.

Hiçbir örnek (sample), müzik ya da kütüphane sesi kullanılmaz: her ses matematiksel bir
ifade (aevalsrc) veya üretilmiş gürültüden (anoisesrc) süzgeçle oluşturulur. Bu yüzden
lisans sorunu yoktur; Reels'te "orijinal ses" olarak yayınlanabilir.

İki motor (JSON'da "motor"): "ffmpeg" (v1, varsayılan: aevalsrc sinüs + anoisesrc; eski dosyalar birebir aynı)
ve "katmanli" (v2, numpy: gürültü transient + kısa modal doku + gövde + doyurulmuş 120–400 Hz + sentetik oda;
telefonda duyulan, "bip" olmayan SFX). Ayrıntı: references/ses-tasarimi.md.

Kullanım:
  python3 ses_tasarla.py olaylar.json -o ses.wav [--lufs -14] [--tp -1.5] [--dalga dalga.png] [--rapor rapor.md]
  python3 ses_tasarla.py --ornek --motor katmanli > olaylar.json   # v2 örneği
  python3 ses_tasarla.py --olc ses.wav olaylar.json --rapor rapor.md  # telefon simülasyonu ölçümü (her iz için)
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
  Yalnız katmanlı motorda:
  acilis    t, sure=2.8, kok=220, pad_db=-7     ekran açılışı/doruk: darbe + tarama zip + yükselen hava + pad
  vurgu     t, on=0.18, tap=0.9, alt=0.55       son kart: önden şişen hava + yumuşak tap + gövde (zil yok)
  hava      bas, son, zarf, oda_rt60=1.6        salon havası / oda tonu (pembe gürültü + salon yansıması)
  ugultu    ... dongu=true                      döngülü Reels: periyodik bileşenler, dairesel gürültü → dikişsiz
  Üst düzey "giris_ms" (10) / "cikis_ms" (30): döngülü izde 3 / 0.
  Ölçüm için olaylara "etiket": "kanca" / "doruk" verin (rapor doruk − kanca farkını yazar).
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


ORNEK_KATMANLI = {
    "motor": "katmanli",
    "tohum": 7,
    "sure": 6.0,
    "olaylar": [
        {"tur": "ugultu", "bas": 0, "son": 6, "frekans": 55,
         "zarf": [[0, 0], [0.3, 1], [5.4, 1], [6, 0]], "kazanc_db": -20},
        {"tur": "tik", "t": 0.3, "ton": 3200, "kazanc_db": -9, "etiket": "kanca"},
        {"tur": "whoosh", "t": 1.0, "sure": 0.7, "yon": "yukari", "kazanc_db": -12},
        {"tur": "kilit", "t": 2.0, "mandal_ms": 30, "kazanc_db": -8},
        {"tur": "dusus", "t": 2.6, "sure": 0.6, "role": True, "kazanc_db": -14},
        {"tur": "acilis", "t": 3.0, "sure": 2.5, "kok": 220, "pad_db": -8, "kazanc_db": -1, "etiket": "doruk"},
        {"tur": "serpinti", "bas": 4.5, "son": 5.0, "adet": 6, "kazanc_db": -20},
        {"tur": "vurgu", "t": 5.2, "kazanc_db": -6},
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
    pay = 0.5                        # örnek tepesi sınırı = tp − pay; gerçek tepe aşılırsa pay büyür
    with tempfile.TemporaryDirectory() as g:
        ara = str(Path(g) / "ara.wav")
        for _ in range(8):
            sinir = 10 ** ((tp - pay) / 20)
            calistir(["ffmpeg", "-hide_banner", "-y", "-i", girdi, "-af",
                      f"volume={kazanc:.3f}dB,alimiter=limit={sinir:.4f}:attack=2:release=60:level=0:latency=1",
                      "-ar", str(SR), "-c:a", "pcm_f32le", ara], sessiz=True)
            i1, tp1, _ = olcum(ara)
            if tp1 > tp + 0.05:      # keskin transient'ler örnekler arası tepe yapar (v2 katmanlı motor)
                pay += tp1 - tp + 0.1
                continue
            if abs(i1 - lufs) <= 0.3:
                break
            kazanc += lufs - i1
        calistir(["ffmpeg", "-hide_banner", "-y", "-i", ara, "-ar", str(SR), *kodek, cikti],
                 sessiz=True)
    i2, tp2, lra = olcum(cikti)
    print(f"[ses] {cikti}: {i2:.1f} LUFS, gerçek tepe {tp2:.1f} dBTP, LRA {lra:.1f} LU "
          f"(girdi {i0:.1f} LUFS / {tp0:.1f} dBTP)", file=sys.stderr)
    return i2, tp2


# =====================================================================================
# KATMANLI MOTOR (v2, 2026-12-08) — gürültü tabanlı, katmanlı, gerçekçi transient sentezi
# -------------------------------------------------------------------------------------
# Neden: v1 (ffmpeg aevalsrc) olayları saf sinüs + üstel sönümdür. Telefonda "bip" duyulur,
# enerji 150 Hz altında toplanır (inceleme-10, not 5). v2 her olayı gerçek bir sesin
# katmanlarından kurar: gürültü patlaması (transient) + kısa modal rezonans (T60 ≤ 20 ms)
# + gövde + doyurulmuş 120–400 Hz harmonik katmanı + sentetik oda yansıması.
# Hepsi numpy ile üretilir (örnek/kütüphane sesi yok → lisans riski yok). Aynı tohum aynı sesi verir.
# Seçim: olay JSON'unda üst düzey "motor": "katmanli" (ya da olay başına "motor").
# Varsayılan "ffmpeg" → eski dosyalar birebir aynı sesi üretir (geri uyumlu).
# =====================================================================================

def _np():
    try:
        import numpy as np
    except ImportError:
        sys.exit("katmanlı motor numpy ister: pip install numpy")
    return np


def _biquad_H(tur, f0, Q, w):
    """RBJ biquad'ın karmaşık frekans yanıtı (w: rad/örnek)."""
    np = _np()
    w0 = 2 * math.pi * min(f0, SR * 0.49) / SR
    al = math.sin(w0) / (2 * Q)
    c = math.cos(w0)
    if tur == "lp":
        b = [(1 - c) / 2, 1 - c, (1 - c) / 2]
    elif tur == "hp":
        b = [(1 + c) / 2, -(1 + c), (1 + c) / 2]
    elif tur == "bp":                       # 0 dB tepe
        b = [al, 0.0, -al]
    else:
        raise ValueError(tur)
    a = [1 + al, -2 * c, 1 - al]
    z1 = np.exp(-1j * w)
    z2 = z1 * z1
    return (b[0] + b[1] * z1 + b[2] * z2) / (a[0] + a[1] * z1 + a[2] * z2)


_BUTTER_Q = {2: [0.7071], 4: [0.5412, 1.3066], 6: [0.5176, 0.7071, 1.9319]}


def suz(x, *filtreler, kuyruk=0.0, dairesel=False):
    """Nedensel IIR süzgeç zincirini FFT'de uygular (biquad'ın gerçek karmaşık yanıtı).
    filtreler: ("hp"|"lp", f, derece) Butterworth ya da ("bp", f, Q). kuyruk sn: sona sıfır ekler."""
    np = _np()
    x = np.asarray(x, dtype=np.float64)
    tek = x.ndim == 1
    if tek:
        x = x[:, None]
    n = x.shape[0] + int(kuyruk * SR)
    nfft = x.shape[0] if dairesel else 1 << int(math.ceil(math.log2(n + SR // 4)))
    w = 2 * math.pi * np.fft.rfftfreq(nfft)
    H = np.ones_like(w, dtype=complex)
    for tur, f0, p in filtreler:
        if tur == "bp":
            H *= _biquad_H("bp", f0, p, w)
        else:
            for q in _BUTTER_Q[int(p)]:
                H *= _biquad_H(tur, f0, q, w)
    X = np.fft.rfft(x, nfft, axis=0)
    y = np.fft.irfft(X * H[:, None], nfft, axis=0)[:n]   # dairesel: döngüde dikişsiz (süzgeç kuyruğu başa sarar)
    return y[:, 0] if tek else y


def _gurultu(n, renk="beyaz", tohum=0, dairesel=False):
    np = _np()
    r = np.random.default_rng(tohum)
    x = r.standard_normal(n)
    if renk == "beyaz":
        return x
    nfft = n if dairesel else 1 << int(math.ceil(math.log2(max(n, 2))))   # dairesel: n'de periyodik
    X = np.fft.rfft(x, nfft)
    f = np.fft.rfftfreq(nfft, 1 / SR)
    f[0] = f[1]
    us = 0.5 if renk == "pembe" else 1.0          # pembe 1/f güç, kahverengi 1/f²
    X *= (20.0 / np.maximum(f, 20.0)) ** us
    y = np.fft.irfft(X, nfft)[:n]
    return y / (np.std(y) + 1e-12)


def _norm(x, tepe=1.0):
    np = _np()
    m = np.max(np.abs(x)) if len(x) else 0
    return x * (tepe / m) if m > 0 else x


def _zaman(n):
    np = _np()
    return np.arange(n) / SR


def _zarf(n, atak=0.0003, tau=0.005, gecikme=0.0):
    """Doğrusal atak + üstel sönüm; gecikme öncesi sıfır."""
    np = _np()
    t = _zaman(n) - gecikme
    e = np.where(t < 0, 0.0, np.minimum(np.maximum(t, 0) / max(atak, 1e-6), 1.0) * np.exp(-np.maximum(t - atak, 0) / tau))
    return e


def _moddlar(n, frekanslar, t60, genlikler=None, tohum=0, gecikme=0.0):
    """Kısa modal rezonans (metal/plastik gövde). t60 sn; T60 ≤ 0,02 → 'çınlama' değil, doku."""
    np = _np()
    r = np.random.default_rng(tohum)
    t = _zaman(n) - gecikme
    y = np.zeros(n)
    genlikler = genlikler or [1.0] * len(frekanslar)
    t60s = t60 if isinstance(t60, (list, tuple)) else [t60] * len(frekanslar)
    for f, g, T in zip(frekanslar, genlikler, t60s):
        faz = r.uniform(0, 2 * math.pi)
        y += g * np.sin(2 * math.pi * f * np.maximum(t, 0) + faz) * np.exp(-6.91 * np.maximum(t, 0) / T)
    y[t < 0] = 0
    return y


def _doyur(x, surus=3.0):
    np = _np()
    return np.tanh(surus * x) / math.tanh(surus)


def _stft_suz(x, kazanc_fn, N=1024, hop=256):
    """Zamanla değişen süzgeç: kazanc_fn(t_merkez, f_dizisi) -> genlik. Hann + OLA."""
    np = _np()
    n = len(x)
    pad = np.concatenate([np.zeros(N), x, np.zeros(N)])
    w = np.hanning(N + 1)[:-1]
    f = np.fft.rfftfreq(N, 1 / SR)
    y = np.zeros(len(pad))
    ws = np.zeros(len(pad))
    for s in range(0, len(pad) - N, hop):
        tm = (s + N / 2 - N) / SR
        X = np.fft.rfft(pad[s:s + N] * w)
        y[s:s + N] += np.fft.irfft(X * kazanc_fn(tm, f), N) * w
        ws[s:s + N] += w * w
    y = y / np.maximum(ws, 1e-6)
    return y[N:N + n]


def _bp_kazanc(fc, Q, derece=1):
    np = _np()
    def g(tm, f):
        c = max(fc(tm), 20.0)
        ff = np.maximum(f, 1.0)
        return (1.0 / np.sqrt(1 + (Q * (ff / c - c / ff)) ** 2)) ** derece
    return g


def _lp_kazanc(fc, derece=2):
    np = _np()
    def g(tm, f):
        c = max(fc(tm), 20.0)
        return 1.0 / np.sqrt(1 + (f / c) ** (2 * derece))
    return g


def _oda_ir(rt60=0.35, sure=None, tohum=0, lp=6000.0, on_gecikme=0.006):
    """Sentetik oda dürtü yanıtı (stereo): seyrek erken yansımalar + üstel gürültü kuyruğu."""
    np = _np()
    sure = sure or min(rt60 * 1.2, 2.5)
    n = int(sure * SR)
    r = np.random.default_rng(tohum)
    ir = np.zeros((n, 2))
    t = _zaman(n)
    for k in range(2):
        kuyruk = r.standard_normal(n) * np.exp(-6.91 * t / rt60)
        kuyruk[: int(on_gecikme * SR)] = 0
        for _ in range(64):                                   # erken yansımalar: yoğun ve kısa
            i = int(r.uniform(on_gecikme, on_gecikme + 0.035) * SR)  # gürültü taneleri (tek dürtü
            g = r.standard_normal(24) * np.hanning(24)               # taraması 'tarak' rengi verir)
            kuyruk[i:i + 24] += 0.2 * g[: len(kuyruk[i:i + 24])]
        ir[:, k] = kuyruk
    ir = suz(ir, ("lp", lp, 2), ("hp", 120, 2))
    return ir / np.sqrt(np.sum(ir ** 2) / 2)


def _konvolve(x, ir):
    """x: (n,) ya da (n,2); ir: (m,2) -> (n+m-1, 2)."""
    np = _np()
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    n = x.shape[0] + ir.shape[0] - 1
    nfft = 1 << int(math.ceil(math.log2(n)))
    return np.fft.irfft(np.fft.rfft(x, nfft, axis=0) * np.fft.rfft(ir, nfft, axis=0), nfft, axis=0)[:n]


def _stereo(x, pan=0.0, genislik=0.0, tohum=0):
    """Mono -> stereo (eşit güç pan); genişlik > 0 ise kanal başına 0–0,6 ms küçük gecikme farkı."""
    np = _np()
    a = (pan + 1) * math.pi / 4
    L, R = x * math.cos(a) * math.sqrt(2), x * math.sin(a) * math.sqrt(2)
    if genislik > 0:
        d = int(genislik * 0.0006 * SR)
        R = np.concatenate([np.zeros(d), R[: len(R) - d]]) if d else R
    return np.stack([L, R], 1)


def _islak(kuru, rt60, islak, tohum, lp=6000.0):
    """Kuru stereo sinyale oda ekler; uzunluk = kuru + IR."""
    np = _np()
    if islak <= 0:
        return kuru
    ir = _oda_ir(rt60, tohum=tohum, lp=lp)
    yas = _konvolve(kuru, ir)
    out = np.zeros_like(yas)
    out[: len(kuru)] += kuru
    return out + islak * yas


class Katmanli:
    """Her olay (stereo dizi, başlangıç sn) üretir. Ad ve parametreler ffmpeg motoruyla aynıdır;
    ek olarak 'acilis' ve 'vurgu' türleri vardır. Bütün olaylar tepe 0,9'a normalize edilip
    sonra kazanc_db uygulanır (olaylar arası denge yalnız kazanc_db ile kurulur)."""

    TRANSIENT = ("tik", "kilit", "darbe", "vurgu", "acilis", "serpinti")

    def __init__(self, tohum=0):
        self.kok = int(tohum)
        self.sayac = 0
        self.parcalar = []          # (ad, bas_sn, stereo dizi, olay sözlüğü)

    def _tohum(self, o, ek=0):
        self.sayac += 1
        self._son = int(o.get("tohum") if o.get("tohum") is not None else self.kok * 1000 + self.sayac * 17) + ek
        return self._son

    def ekle(self, ad, bas, x, o, normalize=True):
        np = _np()
        if normalize:
            x = _norm(x, 0.9)
        x = x * 10 ** (float(o.get("kazanc_db", -6)) / 20)
        self.parcalar.append((ad, float(bas), np.asarray(x, dtype=np.float64), dict(o, _tohum=self._son)))

    # --- yapı taşları (olaylar arasında paylaşılır) ----------------------------------------
    def _mekanik_tik(self, s, ton=3200.0, n=None, govde=1.0, metal=1.0, sert=1.0):
        """2–4 ms bant geçiren gürültü patlaması + kenar 'snap' + kısa modal doku + gövde."""
        np = _np()
        n = n or int(0.12 * SR)
        r = np.random.default_rng(s)
        snap = _gurultu(n, "beyaz", s) * _zarf(n, 0.0002, 0.0009)
        snap = suz(snap, ("bp", ton, 0.9), ("hp", 900, 2))
        kenar = np.zeros(n)
        kenar[0] = 1.0
        kenar = _norm(suz(kenar, ("hp", 1500, 2), ("lp", 11000, 2)))
        doku = _moddlar(n, [ton * 0.61, ton * 1.0 * r.uniform(0.97, 1.03), ton * 1.73, ton * 2.41],
                        [0.012, 0.010, 0.008, 0.006], [0.5, 0.35, 0.25, 0.15], tohum=s + 1)
        bd = _gurultu(n, "beyaz", s + 2) * _zarf(n, 0.0004, 0.005)
        bd = suz(bd, ("bp", 650 * r.uniform(0.9, 1.1), 1.2), ("lp", 1800, 2))
        alt = suz(_gurultu(n, "beyaz", s + 3) * _zarf(n, 0.0008, 0.008), ("lp", 320, 2), ("hp", 90, 2))
        return (sert * (1.0 * _norm(snap) + 0.55 * kenar) + metal * 0.22 * _norm(doku)
                + govde * (0.55 * _norm(bd) + 0.30 * _norm(alt)))

    def _darbe_katman(self, s, d, alt_f=(72.0, 38.0), elektrik=1.0, harmonik=0.75, catlama=0.55, punch=0.40, alt=1.0):
        """Alçak darbe: çatlama + sub (perde düşüşlü) + DOYURULMUŞ 120–400 Hz katmanı
        (telefonda duyulan kısım) + orta 'punch' + hava kuyruğu + elektrik çıtırtısı."""
        np = _np()
        n = int(d * SR)
        t = _zaman(n)
        fa, fb = alt_f
        frek = fb + (fa - fb) * np.exp(-t / 0.09)
        faz = 2 * math.pi * np.cumsum(frek) / SR
        sub = np.sin(faz) * _zarf(n, 0.002, 0.30)
        harm = _doyur(np.sin(faz) * _zarf(n, 0.002, 0.11) + 0.25 * suz(_gurultu(n, "pembe", s), ("lp", 400, 2)) * _zarf(n, 0.002, 0.06), 4.0)
        harm = suz(harm, ("hp", 120, 4), ("lp", 420, 2))
        catlama_ = suz(_gurultu(n, "beyaz", s + 1) * _zarf(n, 0.0002, 0.0018), ("hp", 700, 2))
        punch_ = suz(_gurultu(n, "beyaz", s + 2) * _zarf(n, 0.0008, 0.018), ("bp", 900, 0.7))
        govde = suz(_gurultu(n, "beyaz", s + 3) * _zarf(n, 0.001, 0.045), ("lp", 500, 2))
        hava = suz(_gurultu(n, "pembe", s + 4) * _zarf(n, 0.005, 0.25), ("bp", 2500, 0.5))
        r = np.random.default_rng(s + 5)
        cit = np.zeros(n)
        for _ in range(int(26 * elektrik)):                 # elektrik çıtırtısı (ilk 60 ms)
            i = int(r.exponential(0.018) * SR)
            if i < n:
                cit[i] += r.uniform(-1, 1) * math.exp(-i / SR / 0.03)
        cit = suz(cit, ("hp", 2000, 2), ("lp", 9000, 2))
        return (alt * _norm(sub) + harmonik * _norm(harm) + catlama * _norm(catlama_) + punch * _norm(punch_)
                + 0.45 * _norm(govde) + 0.12 * _norm(hava) + 0.22 * elektrik * _norm(cit))

    # --- olay türleri -----------------------------------------------------------------------
    def tik(self, o):
        s = self._tohum(o)
        x = self._mekanik_tik(s, float(o.get("ton", 3200)), govde=float(o.get("govde", 1.0)),
                              metal=float(o.get("metal", 1.0)), sert=float(o.get("sert", 1.0)))
        st = _stereo(x, float(o.get("pan", 0.0)), 1.0)
        self.ekle("tik", o["t"], _islak(st, float(o.get("oda_rt60", 0.25)), float(o.get("oda", 0.10)), s), o)

    def kilit(self, o):
        """İki gürültü transienti: gövde (t) + mandal (t + mandal_ms). Saf sinüs yok."""
        np = _np()
        s = self._tohum(o)
        n = int(0.20 * SR)
        m = float(o.get("mandal_ms", 30)) / 1000
        # gövde: alüminyum kasanın oturması — gürültü + kısa thud (doyurulmuş, 2–3 periyot)
        g1 = suz(_gurultu(n, "beyaz", s) * _zarf(n, 0.0006, 0.009), ("bp", 380, 0.8), ("lp", 1500, 2))
        tt = _zaman(n)
        thud = _doyur(np.sin(2 * math.pi * np.cumsum(85 + 45 * np.exp(-tt / 0.01)) / SR) * _zarf(n, 0.001, 0.012), 2.5)
        snap1 = suz(_gurultu(n, "beyaz", s + 1) * _zarf(n, 0.0002, 0.0015), ("hp", 1000, 2), ("lp", 6000, 2))
        kasa = _moddlar(n, [740, 1270, 1960], 0.012, [0.6, 0.4, 0.3], tohum=s + 2)
        govde = 1.0 * _norm(g1) + 0.6 * _norm(thud) + 0.5 * _norm(snap1) + 0.14 * _norm(kasa)
        # mandal: sert metal klik + kısa metalik modlar + küçük tıkırtı
        mandal = np.zeros(n)
        i0 = int(m * SR)
        k = n - i0
        sn = suz(_gurultu(k, "beyaz", s + 3) * _zarf(k, 0.0001, 0.0008), ("bp", 4500, 0.7))
        metal = _moddlar(k, [2350, 3480, 5120, 6890], [0.014, 0.012, 0.010, 0.008], [0.5, 0.4, 0.3, 0.2], tohum=s + 4)
        bd = suz(_gurultu(k, "beyaz", s + 5) * _zarf(k, 0.0002, 0.003), ("bp", 1100, 1.0))
        mandal[i0:] = 0.8 * _norm(sn) + 0.30 * float(o.get("metal", 1.0)) * _norm(metal) + 0.4 * _norm(bd)
        for gec, g in ((0.011, 0.15), (0.022, 0.08)):         # tıkırtı
            j = i0 + int(gec * SR)
            kk = n - j
            mandal[j:] += g * _norm(suz(_gurultu(kk, "beyaz", s + 6 + j) * _zarf(kk, 0.0001, 0.0006), ("hp", 2500, 2)))
        x = govde + float(o.get("mandal", 0.85)) * mandal
        st = _stereo(x, float(o.get("pan", 0.0)), 1.0)
        self.ekle("kilit", o["t"], _islak(st, float(o.get("oda_rt60", 0.35)), float(o.get("oda", 0.14)), s), o)

    def darbe(self, o):
        np = _np()
        s = self._tohum(o)
        d = float(o.get("sure", 1.2))
        x = self._darbe_katman(s, d, elektrik=float(o.get("elektrik", 1.0)), harmonik=float(o.get("harmonik", 0.75)))
        x *= np.minimum(1.0, np.maximum(0.0, (d - _zaman(len(x))) / (0.3 * d)))   # son %30 sönüş
        st = _stereo(x, 0.0, 1.0)
        self.ekle("darbe", o["t"], _islak(st, float(o.get("oda_rt60", 1.4)), float(o.get("oda", 0.22)), s, lp=5000), o)

    def parlama(self, o, ad="parlama"):
        """Işık yayılımı: detune edilmiş harmonikler (her kısmi 3 ses, ±7 sent), açılan alçak geçiren,
        altında gürültü 'nefes'. Tremolo YOK."""
        np = _np()
        s = self._tohum(o)
        d = float(o.get("sure", 2.5))
        k = float(o.get("kok", 220))
        n = int(d * SR)
        t = _zaman(n)
        r = np.random.default_rng(s)
        oranlar = [1, 1.5, 2, 3, 4.0, 6.0]
        genlik = [0.30, 0.22, 0.18, 0.10, 0.06, 0.035]
        st = np.zeros((n, 2))
        for ch in range(2):
            for rr, g in zip(oranlar, genlik):
                for sent in (-7, 0, 6):
                    sapma = sent + r.uniform(-2.5, 2.5)
                    f = k * rr * 2 ** (sapma / 1200)
                    st[:, ch] += g / 3 * np.sin(2 * math.pi * f * t + r.uniform(0, 2 * math.pi))
        zarf = (1 - np.exp(-t / float(o.get("atak", 0.12)))) * np.exp(-t * 2.2 / d)
        st *= zarf[:, None]
        ac = float(o.get("ac_sure", 0.8))
        acilan = _lp_kazanc(lambda tm: 900 * (7.8 ** min(max(tm, 0) / ac, 1.0)), 2)
        for ch in range(2):
            st[:, ch] = _stft_suz(st[:, ch], acilan)
        nefes = np.stack([_stft_suz(_gurultu(n, "pembe", s + 10 + ch),
                                    _bp_kazanc(lambda tm: 1200 * (2.9 ** min(max(tm, 0) / ac, 1.0)), 0.6))
                          for ch in range(2)], 1)
        nefes *= ((1 - np.exp(-t / 0.05)) * np.exp(-t * 1.8 / d))[:, None]
        x = _norm(st) + float(o.get("nefes", 0.35)) * _norm(nefes)
        x = suz(x, ("hp", 150, 2))
        x *= np.minimum(1.0, (d - t) / (0.25 * d))[:, None]
        self.ekle(ad, o["t"], _islak(x, float(o.get("oda_rt60", 1.6)), float(o.get("oda", 0.30)), s, lp=7000), o)

    def acilis(self, o):
        """Ekran açılışı (doruk): elektriksel 'thump' (darbe) + tarama çizgisi 'zip'i +
        yükselen hava + parlama pad'i. Tek olay, tek kazanç (katmanlar içten dengeli)."""
        np = _np()
        s = self._tohum(o)
        d = float(o.get("sure", 2.8))
        n = int(d * SR)
        t = _zaman(n)
        dd = float(o.get("darbe_sure", 1.4))
        darbe = np.zeros(n)
        darbe[: int(dd * SR)] = self._darbe_katman(s, dd, elektrik=float(o.get("elektrik", 1.3)),
                                                   harmonik=float(o.get("harmonik", 0.85)),
                                                   catlama=float(o.get("catlama", 1.0)), punch=float(o.get("punch", 0.7)),
                                                   alt=float(o.get("alt", 0.7)))
        darbe[: int(dd * SR)] *= np.minimum(1.0, (dd - t[: int(dd * SR)]) / (0.3 * dd))
        ts = float(o.get("tarama_sure", 0.30))                 # tarama: 120 Hz AM gürültü, aşağı süpürme
        ns = int((ts + 0.15) * SR)
        zip_ = _gurultu(ns, "beyaz", s + 20) * (0.55 + 0.45 * np.sign(np.sin(2 * math.pi * 120 * t[:ns])))
        zip_ = _stft_suz(zip_, _bp_kazanc(lambda tm: 7000 * (0.3 ** min(max(tm, 0) / ts, 1.0)), 1.8))
        zip_ *= (np.minimum(t[:ns] / 0.01, 1) * np.exp(-np.maximum(t[:ns] - ts, 0) / 0.04))
        hs = float(o.get("hava_sure", 1.2))                    # yükselen hava: hızlı şişer (tepe ≈ hava_tepe),
        nh = int(min(d, hs) * SR)                               # yavaş söner; doruğu darbeden sonra büyütmez
        hv_tepe = float(o.get("hava_tepe", 0.18))
        hava = _stft_suz(_gurultu(nh, "pembe", s + 21), _bp_kazanc(lambda tm: 600 * (8.3 ** min(max(tm, 0) / 0.6, 1.0)), 0.9))
        th = t[:nh]
        hava *= np.where(th < hv_tepe, np.sin(0.5 * math.pi * th / hv_tepe), np.exp(-(th - hv_tepe) / (0.3 * hs)))
        kuru = (_norm(darbe) + float(o.get("tarama", 0.22)) * np.pad(_norm(zip_), (0, n - ns))
                + float(o.get("hava", 0.18)) * np.pad(_norm(hava), (0, n - nh)))
        st = _islak(_stereo(kuru, 0.0, 1.0), float(o.get("oda_rt60", 1.4)), float(o.get("oda", 0.22)), s, lp=5000)
        self.ekle("acilis", o["t"], st, o)
        if float(o.get("pad_db", -7)) > -60:                   # parlama pad'i ayrı kazançla
            p = dict(o)
            p.update({"sure": d, "kazanc_db": float(o.get("kazanc_db", -3)) + float(o.get("pad_db", -7)), "_ic": True,
                      "kok": o.get("kok", 220), "tohum": s + 30})
            self.parlama(p, ad="acilis-pad")

    def vurgu(self, o):
        """Son kart vurgusu: yumuşak ama telefonda duyulan. Ters hava (önden şişen) + keçe 'tap' +
        gövde + küçük doyurulmuş sub + parıltı (gürültü). Zil/sinüs çınlaması yok."""
        np = _np()
        s = self._tohum(o)
        on = float(o.get("on", 0.18))                           # olaydan önce başlayan şişme
        d = float(o.get("sure", 0.9))
        n = int((on + d) * SR)
        i0 = int(on * SR)
        t = _zaman(n)
        sis = _gurultu(i0, "pembe", s) * (t[:i0] / on) ** 2.2
        sis = _stft_suz(sis, _bp_kazanc(lambda tm: 1200 + 3000 * min(max(tm, 0) / on, 1), 0.9))
        k = n - i0
        tap = suz(_gurultu(k, "beyaz", s + 1) * _zarf(k, 0.0006, 0.004), ("bp", 1400, 0.8))
        gv = suz(_gurultu(k, "beyaz", s + 2) * _zarf(k, 0.001, 0.014), ("bp", 420, 0.9))
        sub = self._darbe_katman(s + 3, d, alt_f=(80.0, 50.0), elektrik=0.0, harmonik=0.9)
        sub[: k] *= _zarf(k, 0.002, 0.16)
        par = suz(_gurultu(k, "beyaz", s + 4) * _zarf(k, 0.002, 0.03), ("bp", 6500, 1.2))
        x = np.zeros(n)
        x[:i0] = 0.35 * _norm(sis)
        x[i0:] = float(o.get("tap", 0.9)) * _norm(tap) + 0.6 * _norm(gv) + float(o.get("alt", 0.55)) * _norm(sub[:k]) + 0.15 * _norm(par)
        st = _islak(_stereo(x, 0.0, 1.0), float(o.get("oda_rt60", 1.2)), float(o.get("oda", 0.25)), s, lp=6000)
        self.ekle("vurgu", float(o["t"]) - on, st, o)

    def whoosh(self, o):
        np = _np()
        s = self._tohum(o)
        d = float(o.get("sure", 0.6))
        yukari = o.get("yon", "yukari") == "yukari"
        f1 = float(o.get("f1", 250 if yukari else 5000))
        f2 = float(o.get("f2", 5000 if yukari else 250))
        tepe = float(o.get("tepe", 0.72 if yukari else 0.3))   # tepe anı = t + tepe × sure
        a = math.log(0.5) / math.log(tepe)
        n = int(d * SR)
        t = _zaman(n)
        fc = lambda tm: f1 * (f2 / f1) ** min(max(tm / d, 0), 1)
        zarf = np.sin(math.pi * np.minimum(t / d, 1) ** a) ** 2
        st = np.zeros((n, 2))
        for ch in range(2):
            gov = _stft_suz(_gurultu(n, "pembe", s + ch), _bp_kazanc(fc, 1.4))
            hava = _stft_suz(_gurultu(n, "beyaz", s + 5 + ch), _bp_kazanc(lambda tm: min(fc(tm) * 2.2, 14000), 0.8))
            alt = suz(_gurultu(n, "kahverengi", s + 9 + ch), ("lp", 300, 2), ("hp", 60, 2))
            st[:, ch] = (_norm(gov) + 0.35 * _norm(hava) + 0.20 * _norm(alt)) * zarf
        p = np.linspace(-0.35, 0.35, n) if yukari else np.linspace(0.35, -0.35, n)   # hafif hareket
        aci = (p + 1) * math.pi / 4
        st[:, 0] *= np.cos(aci) * math.sqrt(2)
        st[:, 1] *= np.sin(aci) * math.sqrt(2)
        self.ekle("whoosh", o["t"], _islak(st, float(o.get("oda_rt60", 0.6)), float(o.get("oda", 0.15)), s), o)

    def dusus(self, o):
        """Işıklar kararır: kontaktör 'klonk' + harmonik zengin düşen ton (kapanan alçak geçiren) +
        alçalan bant gürültüsü."""
        np = _np()
        s = self._tohum(o)
        d = float(o.get("sure", 0.8))
        f1, f2 = float(o.get("f1", 220)), float(o.get("f2", 55))
        n = int(d * SR)
        t = _zaman(n)
        frek = f1 * (f2 / f1) ** (t / d)
        faz = 2 * math.pi * np.cumsum(frek) / SR
        ton = sum(np.sin(h * faz * (1 + 0.0006 * h)) / h ** 1.2 for h in range(1, 9))
        ton = _doyur(_norm(ton), 1.6)
        ton = _stft_suz(ton, _lp_kazanc(lambda tm: 3000 * (0.13 ** min(max(tm, 0) / d, 1)), 2))
        gur = _stft_suz(_gurultu(n, "pembe", s), _bp_kazanc(lambda tm: 2500 * (0.12 ** min(max(tm, 0) / d, 1)), 0.9))
        zarf = np.sin(math.pi * np.minimum(t / d, 1)) * np.exp(-t / (0.8 * d))
        x = (_norm(ton) + 0.4 * _norm(gur)) * zarf
        if o.get("role", True):
            kl = self._mekanik_tik(s + 3, 1800.0, n=int(0.1 * SR), govde=1.4, metal=0.6, sert=0.6)
            x[: len(kl)] += float(o.get("role_kazanc", 0.55)) * _norm(kl)
        st = _islak(_stereo(x, 0.0, 1.0), float(o.get("oda_rt60", 1.2)), float(o.get("oda", 0.25)), s)
        self.ekle("dusus", o["t"], st, o)

    def nabiz(self, o):
        """Düşük tempolu nabız: perde düşüşlü kick + doyurulmuş 120–300 Hz katmanı + küçük gürültü klik."""
        np = _np()
        s = self._tohum(o)
        bas, son = float(o["bas"]), float(o["son"])
        p = 60.0 / float(o.get("bpm", 60))
        f = float(o.get("frekans", 46))
        n = int((son - bas) * SR)
        x = np.zeros(n)
        nk = int(min(p, 0.5) * SR)
        tt = _zaman(nk)
        faz = 2 * math.pi * np.cumsum(f + f * 1.6 * np.exp(-tt / 0.03)) / SR
        kick = np.sin(faz) * _zarf(nk, 0.002, 0.13)
        harm = suz(_doyur(kick, 3.0), ("hp", 120, 2), ("lp", 320, 2))
        klik = suz(_gurultu(nk, "beyaz", s) * _zarf(nk, 0.0003, 0.0015), ("bp", 1800, 0.8))
        tek = _norm(kick) + 0.45 * _norm(harm) + 0.12 * _norm(klik)
        i = 0
        while i < n:
            m = min(nk, n - i)
            x[i:i + m] += tek[:m]
            i += int(p * SR)
        x[-int(0.15 * SR):] *= np.linspace(1, 0, int(0.15 * SR))
        self.ekle("nabiz", bas, _stereo(x, 0.0, 0.0), o)

    def ugultu(self, o):
        """Ekran/oda uğultusu: 55 Hz + 8 harmonik (stereo detune, 0,23 Hz yavaş LFO) + şebeke vızıltısı
        (tek harmonikler 150–700 Hz, çok düşük) + oda havası. Zarf mutlak zamandır."""
        np = _np()
        s = self._tohum(o)
        bas, son = float(o["bas"]), float(o["son"])
        f = float(o.get("frekans", 55))
        n = int((son - bas) * SR)
        t = _zaman(n)
        dg = bool(o.get("dongu", False))      # döngü: tüm bileşenler süre içinde tam periyot → f_son = f_ilk, dikişsiz
        if dg:
            per = son - bas
            f = round(f * per) / per
        det_r = (round(0.35 * (son - bas)) / (son - bas)) if dg else 0.35
        lfo = (round(0.23 * (son - bas)) / (son - bas)) if dg else 0.23
        g = [float(v) for v in o.get("harmonikler", [0.5, 0.30, 0.15, 0.08, 0.06, 0.04, 0.03, 0.02])]
        st = np.zeros((n, 2))
        for ch, (det, fz) in enumerate(((0.0, 0.0), (det_r, 1.1))):
            h = sum(gg * np.sin(2 * math.pi * (k + 1) * (f + det) * t + fz * k) for k, gg in enumerate(g))
            h *= 0.86 + 0.14 * np.sin(2 * math.pi * lfo * t + fz)
            vz = sum(np.sin(2 * math.pi * k * f * t + k * fz) / k for k in (3, 5, 7, 9, 11))
            vz = suz(vz, ("hp", 150, 2), ("lp", 700, 2), dairesel=dg)
            hava = suz(_gurultu(n, "pembe", s + ch, dg), ("lp", 1800, 2), ("hp", 120, 2), dairesel=dg)
            alt = suz(_gurultu(n, "kahverengi", s + 4 + ch, dg), ("lp", 260, 2), ("hp", 30, 2), dairesel=dg)
            st[:, ch] = (_norm(h) + float(o.get("vizilti", 0.05)) * _norm(vz)
                         + float(o.get("hava", 0.10)) * _norm(hava) + float(o.get("alt", 0.25)) * _norm(alt))
        zarf = o.get("zarf", [[bas, 1], [son, 1]])
        zn = sorted([[float(a) - bas, float(b)] for a, b in zarf])
        e = np.interp(t, [z[0] for z in zn], [z[1] for z in zn])
        self.ekle("ugultu", bas, st * e[:, None], o)

    def hava(self, o):
        """Salon havası / oda tonu: pembe gürültü (150 Hz–6 kHz, 1 kHz civarı hafif tepe) + uzun salon
        yansıması; zarf mutlak zaman [[t, kazanç], ...]. Telefonda duyulan, tonal olmayan 'büyük oda' hissi."""
        np = _np()
        s = self._tohum(o)
        bas, son = float(o["bas"]), float(o["son"])
        n = int((son - bas) * SR)
        t = _zaman(n)
        st = np.zeros((n, 2))
        for ch in range(2):
            g = _gurultu(n, "pembe", s + ch)
            st[:, ch] = _norm(suz(g, ("hp", 150, 2), ("lp", float(o.get("lp", 6000)), 2))) \
                + 0.35 * _norm(suz(_gurultu(n, "beyaz", s + 5 + ch), ("bp", float(o.get("tepe_hz", 1100)), 0.7)))
        zarf = o.get("zarf", [[bas, 1], [son, 1]])
        zn = sorted([[float(a) - bas, float(b)] for a, b in zarf])
        st *= np.interp(t, [z[0] for z in zn], [z[1] for z in zn])[:, None]
        self.ekle("hava", bas, _islak(st, float(o.get("oda_rt60", 1.6)), float(o.get("oda", 0.35)), s, lp=5000), o)

    def serpinti(self, o):
        rnd = random.Random(o.get("tohum", 1))
        bas, son = float(o["bas"]), float(o["son"])
        g = float(o.get("kazanc_db", -14))
        for _ in range(int(o.get("adet", 8))):
            self.tik({"t": rnd.uniform(bas, son), "ton": rnd.uniform(3800, 7200), "govde": 0.5,
                      "pan": rnd.uniform(-0.5, 0.5), "kazanc_db": g + rnd.uniform(-5, 0),
                      "tohum": rnd.randrange(1 << 30)})

    def karistir(self, sure):
        np = _np()
        N = int(round(sure * SR))
        mix = np.zeros((N, 2))
        for ad, bas, x, _ in self.parcalar:
            i = int(round(bas * SR))
            j0 = max(0, -i)
            i = max(i, 0)
            m = min(len(x) - j0, N - i)
            if m > 0:
                mix[i:i + m] += x[j0:j0 + m]
        return mix


def _yumusak_kirp(mix, lufs, gecici, tavan_db=-2.0):
    """Normalizasyondan ÖNCE, hedef kazanç uygulanınca tavanı aşacak birkaç ms'lik transient tepelerini
    (çatlama, snap) yumuşak kırpar (tavanın yarısına kadar doğrusal, üstü tanh). Böylece son tepe
    sınırlayıcı yalnız artık işi yapar, 60 ms'lik release 'pompalaması' gövdeyi bastırmaz."""
    np = _np()
    yol = str(Path(gecici) / "kirp_olcum.wav")
    _wav_yaz(yol, mix)
    i0, _, _ = olcum(yol)
    g = 10 ** ((lufs - i0) / 20)
    c = 10 ** (tavan_db / 20)
    k = c * 0.5
    y = mix * g
    a = np.abs(y)
    y = np.sign(y) * np.where(a < k, a, k + (c - k) * np.tanh((a - k) / (c - k)))
    azalma = 20 * np.log10(np.maximum(np.abs(y), 1e-12) / np.maximum(a, 1e-12))
    print(f"[katmanli] yumuşak kırpıcı: >1 dB azaltılan süre {np.sum(azalma.min(1) < -1) / SR * 1000:.1f} ms, "
          f">3 dB {np.sum(azalma.min(1) < -3) / SR * 1000:.1f} ms", file=sys.stderr)
    return y / g


def _wav_oku(yol):
    np = _np()
    r = subprocess.run(["ffmpeg", "-hide_banner", "-v", "error", "-i", str(yol), "-f", "f32le", "-ac", "2",
                        "-ar", str(SR), "-"], capture_output=True)
    if r.returncode != 0:
        sys.exit("okunamadı: " + str(yol))
    return np.frombuffer(r.stdout, dtype=np.float32).reshape(-1, 2).astype(np.float64)


def _wav_yaz(yol, x, kodek="pcm_f32le"):
    np = _np()
    r = subprocess.run(["ffmpeg", "-hide_banner", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2",
                        "-i", "-", "-c:a", kodek, str(yol)], input=np.asarray(x, dtype=np.float32).tobytes(),
                       capture_output=True)
    if r.returncode != 0:
        sys.exit("yazılamadı: " + r.stderr.decode()[-500:])


# --- ÖLÇÜM / TELEFON SİMÜLASYONU ---------------------------------------------------------

def _db(v):
    return 20 * math.log10(max(float(v), 1e-9))


def _kayan_rms(x, pencere):
    np = _np()
    k = max(1, int(pencere * SR))
    c = np.concatenate([[0.0], np.cumsum(x * x)])
    r = np.sqrt(np.maximum(c[k:] - c[:-k], 0) / k)
    return r                                                  # r[i] = [i, i+k) penceresi


def _tonal_cinlama(x, onset_sn=0.0, fmin=500.0, fmax=12000.0, esik_db=30.0):
    """Tonal çınlama süresi (ms) ve tonal pay. STFT 1024 örnek (21,3 ms, 47 Hz), 1 ms adım.
    Her karede fmin–fmax bandında ±15 bin medyanından ≥ 12 dB çıkıntılı yerel tepeler işaretlenir;
    tepe enerjisi olayın en yüksek kare enerjisinin esik_db altındaysa sayılmaz. Aynı frekansta (±1 bin)
    kesintisiz işaretli kalan en uzun dizinin süresinden pencere boyu (21,3 ms) düşülür → durağan dar bant
    bileşenin −esik_db'ye kadar süren ömrü. Gürültü (ve oda kuyruğu) tepeleri ≥ 22 ms aynı frekansta yaşamaz.
    Aday bileşen bulunursa süre, o frekansta dar bant (Q≈30) zarfın olay başlangıcından −esik_db'ye
    düştüğü andır (ihtiyatlı: kuramsal değerin ~8 ms üstünü verir). Kalibrasyon: T60 50 ms mod → 33 ms
    (kuramsal 25), v1 tık exp(−95t) sinüsü → 45 ms (kuramsal 36), T60 15 ms mod → algılanmaz (0).
    tonal_pay: −esik_db içindeki karelerde tonal tepe enerjisinin bant enerjisine oranı (0 gürültü … 1 sinüs)."""
    np = _np()
    N, hop = 1024, 48
    i0 = max(0, int(onset_sn * SR) - N // 2)
    y = x[i0:i0 + int(0.45 * SR) + N]
    if len(y) < N + hop:
        return 0.0, 0.0
    w = np.hanning(N)
    f = np.fft.rfftfreq(N, 1 / SR)
    bant = (f >= fmin) & (f <= fmax)
    from numpy.lib.stride_tricks import sliding_window_view as swv
    kareler = range(0, len(y) - N, hop)
    P = np.array([np.abs(np.fft.rfft(y[s:s + N] * w))[bant] ** 2 + 1e-20 for s in kareler])
    ref = P.sum(1).max()
    L = 10 * np.log10(P)
    med = np.median(swv(np.pad(L, ((0, 0), (15, 15)), mode="edge"), 31, axis=1), axis=2)
    tepe = (L > med + 12) & (L >= np.roll(L, 1, 1)) & (L >= np.roll(L, -1, 1)) & (P * 3 >= ref * 10 ** (-esik_db / 10))
    gen = tepe | np.roll(tepe, 1, 1) | np.roll(tepe, -1, 1)          # ±1 bin tolerans
    # dar bant bileşen adayları: ≥ 22 ms (pencere + 1 ms) aynı frekansta kalan tepeler (gürültü tepesi bu kadar yaşamaz)
    adaylar = []
    for b in range(gen.shape[1]):
        k = 0
        for v in gen[:, b]:
            k = k + 1 if v else 0
            if k >= 22:
                adaylar.append(b)
                break
    fb = f[bant]
    secili = []
    for b in adaylar:                                        # komşu binleri tek bileşene indir
        if not secili or b - secili[-1][-1] > 2:
            secili.append([b])
        else:
            secili[-1].append(b)
    # her bileşenin zarfı: dar bant (Q≈30) süzgeç + 2 ms RMS → olay başlangıcından −esik_db'ye düşüş süresi
    ms = 0.0
    y0 = x[int(onset_sn * SR):int(onset_sn * SR) + int(0.45 * SR)]
    toplam_tepe = np.max(_kayan_rms(suz(y0, ("hp", fmin, 2)), 0.002)) if len(y0) > 200 else 1e-9
    for grup in secili:
        b = max(grup, key=lambda j: P[:, j].max())
        fc = float(fb[b])
        zr = _kayan_rms(suz(y0, ("bp", fc, 30.0)), 0.002)
        tp = zr.max()
        esik = max(tp * 10 ** (-esik_db / 20), toplam_tepe * 10 ** (-(esik_db + 10) / 20))
        ust = np.nonzero(zr >= esik)[0]
        if len(ust):
            ms = max(ms, (ust[-1] + 0.001 * SR) / SR * 1000)
    agir = P.sum(1) >= ref * 10 ** (-esik_db / 10)
    pay = float(np.sum((P * tepe)[agir]) * 3 / max(np.sum(P[agir]), 1e-20))
    return ms, min(pay, 1.0)


def rapor_uret(wav, tanim, hp=300.0, parcalar=None, cikti_json=None, cikti_md=None, fps=30):
    """Telefon hoparlörü simülasyonu (HP hp Hz, 4. derece) + olay bazlı ölçüm raporu.
    parcalar verilirse (katmanlı motor) her olayın tek başına tonal çınlama ölçümü de eklenir."""
    np = _np()
    x = _wav_oku(wav)
    mono = x.mean(1)
    lufs, tp, lra = olcum(str(wav))
    sonuc = {"dosya": str(wav), "lufs": round(lufs, 2), "dbtp": round(tp, 2), "lra": round(lra, 2),
             "telefon_hp_hz": hp, "olaylar": []}
    k50 = int(0.05 * SR)
    ilk, son_ = _db(np.sqrt(np.mean(mono[:k50] ** 2))), _db(np.sqrt(np.mean(mono[-k50:] ** 2)))
    sonuc["dongu"] = {"ilk_50ms_db": round(ilk, 1), "son_50ms_db": round(son_, 1), "fark_db": round(son_ - ilk, 1),
                      "dikis_sicrama_db": round(_db(abs(mono[0] - mono[-1]) + 1e-9) - _db(np.sqrt(np.mean(mono ** 2))), 1)}
    Xf = np.abs(np.fft.rfft(mono)) ** 2
    ff = np.fft.rfftfreq(len(mono), 1 / SR)
    sonuc["enerji_150hz_alti_yuzde"] = round(100 * Xf[ff < 150].sum() / Xf.sum(), 1)
    for hz in sorted({hp, 200.0}):
        tel = suz(mono, ("hp", hz, 4))
        r50 = _kayan_rms(tel, 0.05)
        r400 = _kayan_rms(tel, 0.4)
        sonuc[f"telefon_{int(hz)}"] = {
            "en_yuksek_50ms_rms_sn": round((int(np.argmax(r50)) + 0.025 * SR) / SR, 3),
            "en_yuksek_50ms_rms_db": round(_db(r50.max()), 1),
            "en_yuksek_tepe_sn": round(int(np.argmax(np.abs(tel))) / SR, 3),
            "en_yuksek_tepe_db": round(_db(np.abs(tel).max()), 1)}
    tel = suz(mono, ("hp", hp, 4))
    r50 = _kayan_rms(tel, 0.05)
    r400 = _kayan_rms(tel, 0.4)
    r10 = _kayan_rms(tel, 0.01)
    for o in tanim["olaylar"]:
        tur = o["tur"]
        if "t" not in o:
            continue
        t = float(o["t"])
        uz = min(float(o.get("sure", 0.30)), 0.6) if tur in ("whoosh", "dusus", "acilis", "darbe", "parlama") else 0.30
        a, b = int(max(t - 0.01, 0) * SR), int(min(t + uz, len(tel) / SR) * SR)
        a4 = int(max(t - 0.2, 0) * SR)
        b4 = int(min(t + 0.6, len(tel) / SR) * SR)
        satir = {"tur": tur, "t": t, "kare": round(t * fps + 1, 2), "etiket": o.get("etiket", ""),
                 "tel_tepe_db": round(_db(np.abs(tel[a:b]).max()), 1),
                 "tel_rms50_db": round(_db(r50[a:max(a + 1, b - int(0.05 * SR))].max()), 1),
                 "tel_rms400_db": round(_db(r400[a4:max(a4 + 1, b4 - int(0.4 * SR))].max()), 1)}
        # maskeleme marjı: olayın 10 ms RMS tepesi − olaydan hemen önceki 300 ms'nin medyan 10 ms RMS'i
        # (tık/kilit gibi 2–20 ms'lik transient'lerin zeminden sıyrılması 10 ms ölçeğinde okunur)
        o0, o1 = int(max(t - 0.32, 0) * SR), int(max(t - 0.02, 0.001) * SR)
        satir["marj_db"] = round(_db(r10[a:max(a + 1, b - int(0.01 * SR))].max())
                                 - _db(np.median(r10[o0:max(o1, o0 + 1)])), 1)
        seg = mono[a:b]
        Ps = np.abs(np.fft.rfft(seg)) ** 2
        fs = np.fft.rfftfreq(len(seg), 1 / SR)
        satir["alt150_yuzde"] = round(100 * Ps[fs < 150].sum() / max(Ps.sum(), 1e-20), 1)
        sonuc["olaylar"].append(satir)
    # kanca ↔ doruk (her iki telefon süzgecinde)
    for hz in sorted({hp, 200.0}):
        t2 = suz(mono, ("hp", hz, 4))
        r50b, r400b = _kayan_rms(t2, 0.05), _kayan_rms(t2, 0.4)
        olc = {}
        for o in tanim["olaylar"]:
            if o.get("etiket") in ("kanca", "doruk"):
                t = float(o["t"])
                a, b = int(max(t - 0.01, 0) * SR), int((t + 0.30) * SR)
                a4, b4 = int(max(t - 0.2, 0) * SR), int((t + 0.6) * SR)
                olc[o["etiket"]] = (_db(np.abs(t2[a:b]).max()), _db(r50b[a:b - int(0.05 * SR)].max()),
                                    _db(r400b[a4:b4 - int(0.4 * SR)].max()))
        if len(olc) == 2:
            sonuc[f"doruk_eksi_kanca_db_hp{int(hz)}"] = dict(zip(("tel_tepe_db", "tel_rms50_db", "tel_rms400_db"),
                                                         [round(d - k, 1) for d, k in zip(olc["doruk"], olc["kanca"])]))
    # olay başına (tek başına) tonal çınlama
    if parcalar:
        cin = []
        for ad, bas, arr, o in parcalar:
            if o.get("_ic") or ad not in Katmanli.TRANSIENT + ("tik",):
                continue
            # kaynak sesi ölçülür: aynı tohumla odasız yeniden üretilir. Oda kuyruğu dağınık gürültüdür; 21 ms
            # pencerede rastgele dar tepeler gösterir ve çınlama gibi sayılırdı (ölçüm yanılgısı, ses değil).
            km = Katmanli()
            getattr(km, o["tur"] if o.get("tur") in Katmanli.TRANSIENT else ad)(dict(o, tohum=o["_tohum"], oda=0.0, kazanc_db=0))
            _, bas2, arr2, _ = km.parcalar[0]
            onset = float(o.get("t", bas2)) - bas2
            ms, duz = _tonal_cinlama(arr2.mean(1), onset)
            cin.append({"olay": ad, "t": round(float(o.get("t", bas)), 3), "cinlama_ms_500hz_ustu": round(ms, 1),
                        "tonal_pay": round(duz, 3)})
        sonuc["tonal_cinlama"] = cin
    if cikti_json:
        Path(cikti_json).write_text(json.dumps(sonuc, ensure_ascii=False, indent=1))
    if cikti_md:
        Path(cikti_md).write_text(_rapor_md(sonuc))
    return sonuc


def _rapor_md(s):
    L = [f"# Ses ölçüm raporu · `{Path(s['dosya']).name}`", "",
         f"- Entegre: **{s['lufs']} LUFS** · gerçek tepe **{s['dbtp']} dBTP** · LRA {s['lra']} LU",
         f"- Toplam enerjinin 150 Hz altındaki payı: **%{s['enerji_150hz_alti_yuzde']}**",
         f"- Döngü dikişi: son 50 ms {s['dongu']['son_50ms_db']} dB · ilk 50 ms {s['dongu']['ilk_50ms_db']} dB · "
         f"**fark {s['dongu']['fark_db']:+} dB** · son→ilk örnek sıçraması, iz RMS'ine göre {s['dongu']['dikis_sicrama_db']} dB"]
    for k in [k for k in s if k.startswith("telefon_") and isinstance(s[k], dict)]:
        v = s[k]
        L.append(f"- {k.replace('telefon_', 'Telefon simülasyonu HP ')} Hz: en yüksek 50 ms RMS "
                 f"**{v['en_yuksek_50ms_rms_sn']} sn** ({v['en_yuksek_50ms_rms_db']} dB), en yüksek tepe "
                 f"{v['en_yuksek_tepe_sn']} sn ({v['en_yuksek_tepe_db']} dB)")
    for k in [k for k in s if k.startswith("doruk_eksi_kanca_db_hp")]:
        d = s[k]
        L.append(f"- **Doruk − kanca (telefon HP {k.rsplit('hp', 1)[1]} Hz):** tepe {d['tel_tepe_db']:+} dB · "
                 f"50 ms RMS {d['tel_rms50_db']:+} dB · 400 ms RMS {d['tel_rms400_db']:+} dB")
    L += ["", f"## Olaylar (telefon HP {int(s['telefon_hp_hz'])} Hz)", "",
          "Marj = olayın 10 ms RMS tepesi − olaydan hemen önceki 300 ms'nin medyan 10 ms RMS'i (telefonda zeminden ne kadar sıyrıldığı).", "",
          "| t (sn) | kare | olay | etiket | tepe dB | 50 ms RMS dB | 400 ms RMS dB | marj dB | enerji <150 Hz % |", "|---|---|---|---|---|---|---|---|---|"]
    for o in s["olaylar"]:
        L.append(f"| {o['t']:.3f} | {o['kare']:g} | {o['tur']} | {o['etiket']} | {o['tel_tepe_db']} | "
                 f"{o['tel_rms50_db']} | {o['tel_rms400_db']} | {o['marj_db']:+} | {o['alt150_yuzde']} |")
    if s.get("tonal_cinlama"):
        L += ["", "## Tonal çınlama (transient olay tek başına, kaynak = aynı tohum, odasız; 500 Hz–12 kHz, −30 dB eşik)", "",
              "| olay | t | çınlama ms (0 = algılanmadı) | tonal pay |", "|---|---|---|---|"]
        for c in s["tonal_cinlama"]:
            L.append(f"| {c['olay']} | {c['t']} | {c['cinlama_ms_500hz_ustu']} | {c['tonal_pay']} |")
    return "\n".join(L) + "\n"


def uret(tanim, cikti, lufs, tp, dalga=None, rapor=None, telefon_hp=300.0):
    """Olay JSON'undan ses izi üretir. tanim["motor"] = "ffmpeg" (varsayılan, v1) | "katmanli" (v2);
    olay başına "motor" ile karışık kullanılabilir. rapor: .md yolu (yanına .json da yazılır)."""
    sure = float(tanim["sure"])
    varsayilan = tanim.get("motor", "ffmpeg")
    ff_olaylar = [o for o in tanim["olaylar"] if o.get("motor", varsayilan) == "ffmpeg"]
    km_olaylar = [o for o in tanim["olaylar"] if o.get("motor", varsayilan) == "katmanli"]
    km = None
    with tempfile.TemporaryDirectory() as g:
        gecici = Path(g)
        ham = str(gecici / "ham.wav")
        if ff_olaylar:
            gr = Grafik(gecici)
            for o in ff_olaylar:
                tur = o["tur"]
                if not hasattr(gr, tur) or tur.startswith("_") or tur in ("ekle", "yeni"):
                    sys.exit(f"Bilinmeyen olay türü (ffmpeg motoru): {tur}")
                getattr(gr, tur)(o)
            n = len(gr.etiketler)
            karisim = ("".join(f"[{e}]" for e in gr.etiketler)
                       + f"amix=inputs={n}:normalize=0:duration=longest,"
                       f"apad,atrim=0:{sure},afade=t=in:d=0.01,afade=t=out:st={sure - 0.03}:d=0.03[out]")
            betik = gecici / "graf.txt"
            betik.write_text(";\n".join(gr.zincirler + [karisim]))
            calistir(["ffmpeg", "-hide_banner", "-y", "-filter_complex_script", str(betik),
                      "-map", "[out]", "-ar", str(SR), "-c:a", "pcm_f32le", ham])
            (Path(cikti).with_suffix(".filtergraph.txt")).write_text(betik.read_text())
        if km_olaylar:
            np = _np()
            km = Katmanli(tanim.get("tohum", 0))
            for o in km_olaylar:
                tur = o["tur"]
                if tur.startswith("_") or tur in ("ekle", "karistir") or not callable(getattr(km, tur, None)):
                    sys.exit(f"Bilinmeyen olay türü (katmanlı motor): {tur}")
                print(f"[katmanli] {tur} {o.get('t', o.get('bas'))}", file=sys.stderr)
                getattr(km, tur)(o)
            mix = km.karistir(sure)
            if ff_olaylar:
                mix += _wav_oku(ham)[: len(mix)]
            nf_i = int(float(tanim.get("giris_ms", 10)) / 1000 * SR)   # döngülü iz: giris_ms ≤ 5, cikis_ms 0
            nf_o = int(float(tanim.get("cikis_ms", 30)) / 1000 * SR)
            if nf_i:
                mix[:nf_i] *= np.linspace(0, 1, nf_i)[:, None]
            if nf_o:
                mix[-nf_o:] *= np.linspace(1, 0, nf_o)[:, None]
            if tanim.get("kirpici", True):
                mix = _yumusak_kirp(mix, lufs, gecici)
            _wav_yaz(ham, mix)
            tarif = {"motor": "katmanli", "surum": 2, "sr": SR, "tanim": tanim}
            Path(cikti).with_suffix(".tarif.json").write_text(json.dumps(tarif, ensure_ascii=False, indent=1))
        normalize_et(ham, cikti, lufs, tp)
    if dalga:
        calistir(["ffmpeg", "-hide_banner", "-y", "-i", cikti, "-filter_complex",
                  "showwavespic=s=1800x360:split_channels=0:colors=#22D3EE", "-frames:v", "1",
                  dalga], sessiz=True)
        print(f"[ses] dalga görseli: {dalga}", file=sys.stderr)
    if rapor:
        s = rapor_uret(cikti, tanim, telefon_hp, km.parcalar if km else None,
                       Path(rapor).with_suffix(".json"), rapor)
        print(f"[ses] rapor: {rapor}", file=sys.stderr)
        return s


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("olaylar", nargs="?", help="olay JSON dosyası")
    ap.add_argument("-o", "--cikti", help="çıktı WAV (48 kHz, 24 bit, stereo)")
    ap.add_argument("--lufs", type=float, default=-14.0)
    ap.add_argument("--tp", type=float, default=-1.5, help="gerçek tepe sınırı (dBTP)")
    ap.add_argument("--dalga", help="kontrol için dalga biçimi PNG")
    ap.add_argument("--ornek", action="store_true", help="örnek olay JSON'unu yazdır (--motor katmanli ile v2 örneği)")
    ap.add_argument("--motor", choices=["ffmpeg", "katmanli"], help="JSON'daki motoru geçersiz kılar")
    ap.add_argument("--normalize", help="yalnız bu ses dosyasını hedef LUFS'e getir")
    ap.add_argument("--rapor", help="ölçüm raporu .md (telefon simülasyonu, olay bazlı tepe/RMS, tonal çınlama)")
    ap.add_argument("--olc", help="yalnız ölç: bu WAV/MP4 için rapor üret (olaylar JSON ile, --rapor gerekli)")
    ap.add_argument("--telefon-hp", type=float, default=300.0, help="telefon hoparlörü yüksek geçiren (Hz)")
    a = ap.parse_args()
    if a.ornek:
        print(json.dumps(ORNEK_KATMANLI if a.motor == "katmanli" else ORNEK, ensure_ascii=False, indent=2))
        return
    if a.normalize:
        normalize_et(a.normalize, a.cikti, a.lufs, a.tp)
        return
    if a.olc:
        if not (a.olaylar and a.rapor):
            ap.error("--olc için olaylar.json ve --rapor gerekli")
        tanim = json.loads(Path(a.olaylar).read_text(encoding="utf-8"))
        rapor_uret(a.olc, tanim, a.telefon_hp, None, Path(a.rapor).with_suffix(".json"), a.rapor)
        print(a.rapor)
        return
    if not (a.olaylar and a.cikti):
        ap.error("olaylar.json ve -o gerekli")
    tanim = json.loads(Path(a.olaylar).read_text(encoding="utf-8"))
    if a.motor:
        tanim["motor"] = a.motor
    uret(tanim, a.cikti, a.lufs, a.tp, a.dalga, a.rapor, a.telefon_hp)
    print(a.cikti)


if __name__ == "__main__":
    main()
