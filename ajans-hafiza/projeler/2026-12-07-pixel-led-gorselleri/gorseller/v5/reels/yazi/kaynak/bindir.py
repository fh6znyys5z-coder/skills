#!/usr/bin/env python3
"""PiXeL Reels PX-06 — yazı katmanı + son kart perdesini videoya bindirir, sesi değiştirir.

  python3 bindir.py TABAN.mp4 CIKTI.mp4 [--boyut 540x960] [--ses SES.wav] [--perdesiz]

Katmanlar (1080×1920 şeffaf PNG, 360 kare, f = 30·t + 1):
  ../perde/%04d.png   son kart perdesi (f271–280 → %80 #06070C; f355–360 → %94, döngü sönüşü)
  ../katman/%04d.png  T1, T2, beyan, son kart (logo SVG eşleşen geçiş, slogan, CTA, iletişim)
Kaynaklar: pixel-reels-yazi.html, pixel-reels-perde.html → html_kareler.py --seffaf ile üretilir:
  python3 <video-produksiyon>/scripts/html_kareler.py kaynak/pixel-reels-yazi.html katman --sure 12 --fps 30 --boyut 1080x1920 --seffaf
  python3 <video-produksiyon>/scripts/html_kareler.py kaynak/pixel-reels-perde.html perde --sure 12 --fps 30 --boyut 1080x1920 --seffaf
Son render'da 3D −1,5 EV'yi render içinde yaparsa --perdesiz kullanılır ve döngü sönüşü ayrıca eklenir.
Çıktı: H.264 High yuv420p BT.709, 30 fps, AAC 48 kHz 192 kb/s, +faststart. Ses ses_tasarla.py çıktısıdır (zaten −14 LUFS).
"""
import argparse
import subprocess
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("taban")
    ap.add_argument("cikti")
    ap.add_argument("--boyut", default="1080x1920")
    ap.add_argument("--ses")
    ap.add_argument("--perdesiz", action="store_true")
    a = ap.parse_args()
    w, h = a.boyut.split("x")
    k = ["ffmpeg", "-hide_banner", "-v", "error", "-y", "-i", a.taban]
    fg = [f"[0:v]scale={w}:{h}:flags=lanczos,setsar=1,fps=30[b]"]
    son = "b"
    gir = 1
    if not a.perdesiz:
        k += ["-framerate", "30", "-start_number", "1", "-i", str(KOK / "perde" / "%04d.png")]
        fg.append(f"[{gir}:v]scale={w}:{h}:flags=lanczos,format=rgba[p];[{son}][p]overlay=0:0:format=auto:shortest=1[bp]")
        son, gir = "bp", gir + 1
    k += ["-framerate", "30", "-start_number", "1", "-i", str(KOK / "katman" / "%04d.png")]
    fg.append(f"[{gir}:v]scale={w}:{h}:flags=lanczos,format=rgba[y];[{son}][y]overlay=0:0:format=auto:shortest=1,"
              f"format=yuv420p[v]")
    gir += 1
    harita = ["-map", "[v]"]
    if a.ses:
        k += ["-i", a.ses]
        harita += ["-map", f"{gir}:a"]
    else:
        harita += ["-map", "0:a?"]
    k += ["-filter_complex", ";".join(fg), *harita, "-c:v", "libx264", "-profile:v", "high", "-crf", "18",
          "-preset", "slow", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709",
          "-color_trc", "bt709", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
          "-t", "12", "-movflags", "+faststart", a.cikti]
    print("$ " + " ".join(k), file=sys.stderr)
    r = subprocess.run(k)
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()
