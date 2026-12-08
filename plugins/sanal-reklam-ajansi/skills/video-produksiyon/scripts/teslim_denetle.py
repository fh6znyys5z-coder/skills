#!/usr/bin/env python3
"""Teslim edilecek video dosyalarını ölçer ve GEÇTİ/KALDI tablosu üretir (müdür kapısı V3'ün teknik yarısı).

  python3 teslim_denetle.py videolar/*.mp4 [--ana ana-9x16.mp4] [--sure 12-15] [--rapor teslim-kk.md]

Her dosya için: ölçü/oran (dosya adından değil, akıştan), fps, codec/profil, yuv420p, BT.709 etiketi,
süre, +faststart, ses (AAC 48 kHz stereo), entegre ses yüksekliği ve gerçek tepe (EBU R128),
ilk kare siyah mı, 0,6 sn'den uzun kararma, donma bölgeleri (bilgi), piksel başına bit (sıkıştırma),
--ana verilirse aynı oranlı dosyalarda SSIM (kodlama kaybı). Her dosyaya <ad>_temas.png
(12 karelik temas baskısı) yazılır; müdür ve editör bunu Read ile açıp bakar — sayılar bakmanın yerine geçmez.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

PROFIL = {  # (genişlik, yükseklik): ad
    (1080, 1920): "9:16 Reels/Shorts/TikTok/Story",
    (1080, 1080): "1:1 akış",
    (1080, 1350): "4:5 akış",
    (1920, 1080): "16:9 YouTube/web",
}


def calis(k):
    return subprocess.run(k, capture_output=True, text=True)


def probe(yol):
    r = calis(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(yol)])
    return json.loads(r.stdout or "{}")


def faststart(yol):
    with open(yol, "rb") as fh:
        veri = fh.read(4 * 1024 * 1024)
    m, d = veri.find(b"moov"), veri.find(b"mdat")
    return m != -1 and (d == -1 or m < d)


def ses_olc(yol):
    r = calis(["ffmpeg", "-hide_banner", "-nostats", "-i", str(yol), "-map", "0:a:0",
               "-af", "ebur128=peak=true", "-f", "null", "-"])
    ozet = r.stderr[r.stderr.rfind("Summary:"):]
    i = re.search(r"I:\s+(-?[\d.]+) LUFS", ozet)
    tp = re.search(r"Peak:\s+(-?[\d.]+) dBFS", ozet)
    return (float(i.group(1)) if i else None, float(tp.group(1)) if tp else None)


def ilk_kare_parlaklik(yol):
    r = calis(["ffmpeg", "-hide_banner", "-i", str(yol), "-vf", "signalstats,metadata=print",
               "-frames:v", "1", "-f", "null", "-"])
    m = re.search(r"YAVG=([\d.]+)", r.stderr)
    return float(m.group(1)) if m else None


def bolgeler(yol, filtre, anahtar):
    r = calis(["ffmpeg", "-hide_banner", "-i", str(yol), "-vf", filtre, "-an", "-f", "null", "-"])
    if anahtar == "black":
        return [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", r.stderr)]
    bas = [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", r.stderr)]
    son = [float(x) for x in re.findall(r"freeze_end: ([\d.]+)", r.stderr)]
    return list(zip(bas, son + [None] * (len(bas) - len(son))))


def ssim(a, b):
    r = calis(["ffmpeg", "-hide_banner", "-i", str(a), "-i", str(b), "-lavfi", "[0:v][1:v]ssim", "-f", "null", "-"])
    m = re.search(r"All:([\d.]+)", r.stderr)
    return float(m.group(1)) if m else None


def temas(yol, sure):
    cikti = yol.with_name(yol.stem + "_temas.png")
    oran = 12 / max(sure, 0.1)
    calis(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(yol), "-vf",
           f"fps={oran:.5f},scale=240:-2,"
           "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:"
           "text='%{pts\\:hms}':x=6:y=6:fontsize=16:fontcolor=white:box=1:boxcolor=black@0.6,tile=6x2:padding=4",
           "-frames:v", "1", str(cikti)])
    return cikti if cikti.exists() else None


def denetle(yol, a):
    p = probe(yol)
    v = next((s for s in p.get("streams", []) if s.get("codec_type") == "video"), None)
    s = next((s for s in p.get("streams", []) if s.get("codec_type") == "audio"), None)
    sonuc = []  # (madde, değer, durum)  durum: OK / KALDI / UYARI / BİLGİ

    def ekle(m, d, ok, sert=True):
        sonuc.append((m, d, "OK" if ok else ("KALDI" if sert else "UYARI")))

    if not v:
        return [("video akışı", "yok", "KALDI")], None
    w, h = int(v["width"]), int(v["height"])
    ekle("ölçü", f"{w}×{h} ({PROFIL.get((w, h), 'tanımsız profil')})", (w, h) in PROFIL)
    sar = v.get("sample_aspect_ratio", "1:1")
    ekle("piksel oranı (SAR)", sar, sar in ("1:1", "0:1", None))
    n, d = (int(x) for x in v.get("avg_frame_rate", "0/1").split("/"))
    fps = n / d if d else 0
    ekle("fps", f"{fps:.3f}", abs(fps - a.fps) < 0.01 or (a.fps_serbest and fps in (24, 25, 30, 60)))
    ekle("codec", f"{v.get('codec_name')} {v.get('profile', '')}", v.get("codec_name") == "h264")
    ekle("piksel biçimi", v.get("pix_fmt"), v.get("pix_fmt") == "yuv420p")
    ekle("renk etiketi", f"{v.get('color_primaries', '?')}/{v.get('color_transfer', '?')}",
         v.get("color_primaries") == "bt709", sert=False)
    sure = float(p["format"].get("duration", 0))
    if a.sure:
        lo, hi = (float(x) for x in a.sure.split("-"))
        ekle("süre", f"{sure:.2f} sn (hedef {a.sure})", lo - 0.05 <= sure <= hi + 0.05)
    else:
        sonuc.append(("süre", f"{sure:.2f} sn", "BİLGİ"))
    ekle("+faststart (moov başta)", "evet" if faststart(yol) else "hayır", faststart(yol))
    br = float(p["format"].get("bit_rate", 0))
    bpp = br / max(w * h * max(fps, 1), 1)
    ekle("piksel başına bit", f"{bpp:.3f} ({br / 1e6:.1f} Mb/s)", bpp >= 0.05, sert=False)
    if s:
        ekle("ses", f"{s.get('codec_name')} {s.get('sample_rate')} Hz {s.get('channels')} kanal",
             s.get("codec_name") == "aac" and s.get("sample_rate") == "48000" and int(s.get("channels", 0)) == 2)
        lufs, tp = ses_olc(yol)
        ekle("ses yüksekliği", f"{lufs} LUFS", lufs is not None and abs(lufs - a.lufs) <= 1.0)
        ekle("gerçek tepe", f"{tp} dBTP", tp is not None and tp <= -1.0)
    else:
        ekle("ses", "YOK (sessiz teslim gerekçelendirilmeli)", a.sessiz_olabilir, sert=False)
    y = ilk_kare_parlaklik(yol)
    ekle("ilk kare siyah değil", f"YAVG {y}", y is not None and y > 20)
    kara = bolgeler(yol, "blackdetect=d=0.1:pix_th=0.06", "black")
    uzun = [(x, z) for x, z in kara if z - x > 0.6]
    ekle("uzun kararma (> 0,6 sn)", ", ".join(f"{x:.2f}–{z:.2f}" for x, z in kara) or "yok", not uzun)
    donma = bolgeler(yol, "freezedetect=n=0.0005:d=1.0", "freeze")
    sonuc.append(("donma ≥ 1 sn (son kart dışında hata)", ", ".join(
        f"{x:.2f}–{z if z is None else round(z, 2)}" for x, z in donma) or "yok", "BİLGİ"))
    if a.ana and Path(a.ana).resolve() != yol.resolve():
        pa = probe(Path(a.ana))
        va = next((q for q in pa.get("streams", []) if q.get("codec_type") == "video"), {})
        if (int(va.get("width", 0)), int(va.get("height", 0))) == (w, h):
            sk = ssim(Path(a.ana), yol)
            ekle("SSIM (ana kopyaya göre)", f"{sk}", sk is not None and sk >= 0.97, sert=False)
    return sonuc, temas(yol, sure)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dosyalar", nargs="+")
    ap.add_argument("--fps", type=float, default=30)
    ap.add_argument("--fps-serbest", action="store_true", help="24/25/30/60 hepsini kabul et")
    ap.add_argument("--sure", help="kabul aralığı sn, ör. 12-15")
    ap.add_argument("--lufs", type=float, default=-14.0)
    ap.add_argument("--sessiz-olabilir", action="store_true", help="ses yokluğu uyarı olsun, ret değil")
    ap.add_argument("--ana", help="kayıpsız/yüksek bit oranlı ana kopya (SSIM karşılaştırması)")
    ap.add_argument("--rapor", help="markdown rapor yolu")
    a = ap.parse_args()
    satirlar, genel = ["# Teslim teknik denetimi", ""], True
    for d in a.dosyalar:
        yol = Path(d)
        sonuc, temas_yol = denetle(yol, a)
        kaldi = any(x[2] == "KALDI" for x in sonuc)
        genel &= not kaldi
        satirlar += [f"## {yol.name} — {'KALDI' if kaldi else 'GEÇTİ'}", "", "| Madde | Değer | Durum |", "|---|---|---|"]
        satirlar += [f"| {m} | {v} | {s} |" for m, v, s in sonuc]
        satirlar += ["", f"Temas baskısı: `{temas_yol}` (Read ile aç: siyah/boş kare, banding, kayık yazı, filigran)", ""]
    satirlar.insert(1, f"**Genel: {'GEÇTİ' if genel else 'KALDI'}** — sayısal denetim; görsel kontrol ayrıca zorunludur.")
    metin = "\n".join(satirlar)
    print(metin)
    if a.rapor:
        Path(a.rapor).write_text(metin + "\n", encoding="utf-8")
    sys.exit(0 if genel else 1)


if __name__ == "__main__":
    main()
