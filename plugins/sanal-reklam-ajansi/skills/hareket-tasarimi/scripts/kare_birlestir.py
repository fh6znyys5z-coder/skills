#!/usr/bin/env python3
"""Render kare dizisini (Blender/Cycles PNG) teslim edilebilir MP4'e çevirir.

  python3 kare_birlestir.py KARE_KLASORU -o cikti.mp4 [seçenekler]

Seçenekler:
  --kaynak-fps 30      kare dizisinin render hızı (alt-kare için 60/90/120)
  --fps 30             teslim hızı
  --harmanla K         hareket bulanıklığı için kare harmanlama:
                         kaynak-fps == fps*K  -> gerçek alt-kare harmanlama (deklanşör açısı
                                                 --deklansor ile; 0.5 = 180°)
                         kaynak-fps == fps    -> yumuşak iz (ghost) harmanlama; gerçek bulanıklık
                                                 değildir, yalnız animatik/acil durum için
  --deklansor 0.5      0–1; alt-kare harmanlamada her çıktı karesine giren alt-kare oranı
  --boyut 1080x1920    çıktı ölçüsü; --mod kirp (doldur+kırp, varsayılan) | kutu (siyah pay)
  --ses ses.wav        ses izi; -14 LUFS / -1.5 dBTP'ye getirilir (--ses-ham ile dokunulmaz)
  --kapak 0.63         kapak karesi zamanı (sn) -> cikti_kapak.png (0 = ilk kare)
  --kilavuz            inceleme için güvenli alan + 3:4 kapak alanı + kare numarası çizer
                       (YALNIZ animatik/inceleme; teslim dosyasında kullanma)
  --crf 18 --preset slow
Çıktı: H.264 High, yuv420p, BT.709 etiketli, +faststart, AAC 48 kHz 192 kb/s.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ses_tasarla import normalize_et  # noqa: E402

UZANTILAR = (".png", ".jpg", ".jpeg", ".tif", ".tiff", ".exr")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def calistir(komut):
    print("$ " + " ".join(str(k) for k in komut), file=sys.stderr)
    r = subprocess.run([str(k) for k in komut], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("ffmpeg hatası:\n" + r.stderr[-3000:])
    return r


def kareleri_bul(klasor: Path):
    dosyalar = sorted(p for p in klasor.iterdir() if p.suffix.lower() in UZANTILAR)
    if not dosyalar:
        sys.exit(f"Kare bulunamadı: {klasor}")
    uz = {p.suffix.lower() for p in dosyalar}
    if len(uz) > 1:
        sys.exit(f"Klasörde karışık uzantılar var: {uz}")
    return dosyalar


def video_filtresi(a, w, h, kare_sayisi):
    f = []
    k = max(1, a.harmanla)
    if k > 1:
        if abs(a.kaynak_fps - a.fps * k) < 1e-6:
            m = max(1, min(k, round(k * a.deklansor)))
            if m > 1:
                f.append(f"tmix=frames={m}")
            f.append(f"select='eq(mod(n\\,{k})\\,{m - 1})'")
            f.append(f"setpts=N/({a.fps}*TB)")
        elif abs(a.kaynak_fps - a.fps) < 1e-6:
            agirlik = " ".join(f"{0.5 ** i:.3f}" for i in reversed(range(k)))
            f.append(f"tmix=frames={k}:weights='{agirlik}'")
            print("[uyarı] aynı hızda harmanlama gerçek hareket bulanıklığı değildir (ghost).",
                  file=sys.stderr)
        else:
            sys.exit(f"--harmanla {k}: kaynak-fps ({a.kaynak_fps}) fps*{k} ya da fps olmalı")
    elif abs(a.kaynak_fps - a.fps) > 1e-6:
        f.append(f"fps={a.fps}")
    if a.mod == "kutu":
        f.append(f"scale={w}:{h}:force_original_aspect_ratio=decrease:flags=lanczos")
        f.append(f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=black")
    else:
        f.append(f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos")
        f.append(f"crop={w}:{h}")
    if a.kilavuz:
        s = h / 1920
        kirmizi = "red@0.28"
        f += [f"drawbox=x=0:y=0:w=iw:h={int(270 * s)}:color={kirmizi}:t=fill",
              f"drawbox=x=0:y={int(1250 * s)}:w=iw:h=ih-{int(1250 * s)}:color={kirmizi}:t=fill",
              f"drawbox=x=0:y=0:w={int(65 * s)}:h=ih:color={kirmizi}:t=fill",
              f"drawbox=x=iw-{int(65 * s)}:y=0:w={int(65 * s)}:h=ih:color={kirmizi}:t=fill",
              f"drawbox=x=0:y={int(240 * s)}:w=iw:h={int(1440 * s)}:color=yellow@0.7:t=2"]
        if Path(FONT).exists():
            f.append(f"drawtext=fontfile={FONT}:text='f%{{eif\\:n+1\\:d\\:3}}  %{{pts\\:hms}}':"
                     f"x={int(80 * s)}:y={int(1270 * s)}:fontsize={max(12, int(40 * s))}:"
                     f"fontcolor=white:box=1:boxcolor=black@0.6")
    f.append("format=yuv420p")
    return ",".join(f)


def bilgi(dosya):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "stream=codec_name,profile,width,height,r_frame_rate,pix_fmt,sample_rate,"
                        "channels,nb_frames:format=duration", "-of", "json", dosya],
                       capture_output=True, text=True)
    return json.loads(r.stdout)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("klasor")
    ap.add_argument("-o", "--cikti", required=True)
    ap.add_argument("--kaynak-fps", type=float, default=30)
    ap.add_argument("--fps", type=float, default=30)
    ap.add_argument("--harmanla", type=int, default=1)
    ap.add_argument("--deklansor", type=float, default=0.5)
    ap.add_argument("--boyut", default="1080x1920")
    ap.add_argument("--mod", choices=["kirp", "kutu"], default="kirp")
    ap.add_argument("--ses")
    ap.add_argument("--ses-ham", action="store_true", help="sesi normalize etme")
    ap.add_argument("--lufs", type=float, default=-14.0)
    ap.add_argument("--kapak", type=float, default=0.0)
    ap.add_argument("--kilavuz", action="store_true")
    ap.add_argument("--crf", type=int, default=18)
    ap.add_argument("--preset", default="slow")
    a = ap.parse_args()

    klasor = Path(a.klasor)
    dosyalar = kareleri_bul(klasor)
    w, h = (int(x) for x in a.boyut.lower().split("x"))
    cikti = Path(a.cikti)
    cikti.parent.mkdir(parents=True, exist_ok=True)
    kare_sayisi = len(dosyalar)
    k = max(1, a.harmanla) if abs(a.kaynak_fps - a.fps * max(1, a.harmanla)) < 1e-6 else 1
    sure = kare_sayisi / a.kaynak_fps
    print(f"[kare] {kare_sayisi} kare @ {a.kaynak_fps} fps -> ~{sure:.3f} sn, {w}x{h} @ {a.fps}",
          file=sys.stderr)

    girdi = ["-framerate", str(a.kaynak_fps), "-pattern_type", "glob",
             "-i", str(klasor / f"*{dosyalar[0].suffix}")]
    ses_arg = []
    if a.ses:
        ses_dosya = a.ses
        if not a.ses_ham:
            ses_dosya = str(cikti.with_suffix(".norm.wav"))
            normalize_et(a.ses, ses_dosya, a.lufs)
        ses_arg = ["-i", ses_dosya]
    komut = ["ffmpeg", "-hide_banner", "-y", *girdi, *ses_arg,
             "-vf", video_filtresi(a, w, h, kare_sayisi), "-r", str(a.fps),
             "-c:v", "libx264", "-profile:v", "high", "-preset", a.preset, "-crf", str(a.crf),
             "-pix_fmt", "yuv420p", "-g", str(int(a.fps)),
             "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
             "-color_range", "tv"]
    if a.ses:
        komut += ["-map", "0:v", "-map", "1:a", "-af", "apad", "-c:a", "aac", "-b:a", "192k",
                  "-ar", "48000", "-ac", "2", "-t", f"{sure:.4f}"]
    komut += ["-movflags", "+faststart", str(cikti)]
    calistir(komut)
    if a.ses and not a.ses_ham:
        Path(ses_dosya).unlink(missing_ok=True)

    kapak = cikti.with_name(cikti.stem + "_kapak.png")
    calistir(["ffmpeg", "-hide_banner", "-y", "-i", str(cikti), "-ss", f"{a.kapak:.3f}",
              "-frames:v", "1", "-update", "1", str(kapak)])
    b = bilgi(str(cikti))
    print(json.dumps(b, ensure_ascii=False))
    print(f"[tamam] {cikti}\n[kapak] {kapak}", file=sys.stderr)


if __name__ == "__main__":
    main()
