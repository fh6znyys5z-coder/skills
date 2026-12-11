#!/usr/bin/env python3
"""PiXeL Reels PX-05 — yazı katmanı + son kart perdesini videoya bindirir, sesi değiştirir.

  python3 bindir.py TABAN.mp4 CIKTI.mp4 [--boyut 540x960] [--ses SES.wav] [--perdesiz] [--yazisiz] [--kilavuz]

Zaman çizelgesi: kurgu-v2.md §2d/§3. Katmanlar (1080×1920 şeffaf PNG, 360 kare, f = 30·t + 1):
  ../perde/%04d.png          post perdesi #06070C: f271→280 −1,5 EV, f346→352 tam siyah
  ../katman/%04d.png         T1, T2, beyan, son kart (logo SVG eşleşen geçiş + X döngüsü, slogan, CTA, iletişim)
  ../katman-yazisiz/%04d.png yalnız logo eşleşen geçişi + X döngüsü (yazısız sürüm)
  + döngü dikişi: f354–360 TABANIN 1. KARESİNE çapraz geçiş (f360 = f1; kurgu-v2 §2d)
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
    ap.add_argument("--yazisiz", action="store_true", help="katman-yazisiz kullanılır")
    ap.add_argument("--ilk", help="döngü dikişi için f1 karesi PNG (verilmezse tabanın 1. karesi)")
    ap.add_argument("--kilavuz", action="store_true", help="güvenli alan + kare no (yalnız inceleme)")
    a = ap.parse_args()
    w, h = a.boyut.split("x")
    k = ["ffmpeg", "-hide_banner", "-v", "error", "-y", "-i", a.taban]
    # renk: taban BT.709 YUV → RGB (gbrp) açıkça; katmanlar RGB üstünde; çıkış açıkça BT.709 YUV.
    # (eski hat: örtük dönüşümler BT.601 matrisiyle kodlayıp BT.709 etiketliyordu → doygun maviler kayıyordu)
    fg = [f"[0:v]scale={w}:{h}:flags=lanczos:in_color_matrix=bt709:in_range=tv,format=gbrp,setsar=1,fps=30[b]"]
    son = "b"
    gir = 1
    if not a.perdesiz:
        k += ["-framerate", "30", "-start_number", "1", "-i", str(KOK / "perde" / "%04d.png")]
        fg.append(f"[{gir}:v]scale={w}:{h}:flags=lanczos,format=rgba[p];[{son}][p]overlay=0:0:format=gbrp:shortest=1[bp]")
        son, gir = "bp", gir + 1
    k += ["-framerate", "30", "-start_number", "1", "-i", str(KOK / ("katman-yazisiz" if a.yazisiz else "katman") / "%04d.png")]
    fg.append(f"[{gir}:v]scale={w}:{h}:flags=lanczos,format=rgba[y];[{son}][y]overlay=0:0:format=gbrp:shortest=1[by]")
    gir += 1
    # döngü: tabanın 1. karesi f354–360 arasında 0 → 1 (f360 = f1)
    if a.ilk:   # f1 karesi PNG olarak (kayıpsız, kare kayması riski yok; son teslimde kullanılır)
        k += ["-loop", "1", "-framerate", "30", "-t", "12", "-i", a.ilk]
        ilk_kaynak = f"[{gir}:v]scale={w}:{h}:flags=lanczos,format=rgba,setsar=1,"
    else:
        k += ["-i", a.taban]
        ilk_kaynak = (f"[{gir}:v]trim=end_frame=1,scale={w}:{h}:flags=lanczos:in_color_matrix=bt709:in_range=tv,format=rgba,"
                      f"setsar=1,loop=loop=359:size=1:start=0,")
    fg.append(ilk_kaynak +
              f"setpts=N/30/TB,format=rgba,fade=t=in:st={353/30:.4f}:d=0.2:alpha=1[ilk];"   # f354 %0 → f360 %100
              f"[by][ilk]overlay=0:0:format=gbrp:eof_action=pass[bd]")
    gir += 1
    s = int(w) / 1080
    kil = ""
    if a.kilavuz:
        kr = "red@0.22"
        kil = (f",drawbox=x=0:y=0:w=iw:h={int(270*s)}:color={kr}:t=fill,drawbox=x=0:y={int(1250*s)}:w=iw:h=ih-{int(1250*s)}:color={kr}:t=fill,"
               f"drawbox=x=0:y=0:w={int(65*s)}:h=ih:color={kr}:t=fill,drawbox=x=iw-{int(65*s)}:y=0:w={int(65*s)}:h=ih:color={kr}:t=fill,"
               f"drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='f%{{eif\\:n+1\\:d\\:3}}':x=10:y=h-th-10:fontsize={int(36*s)}:fontcolor=white:box=1:boxcolor=black@0.6")
    fg.append(f"[bd]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p{kil}[v]")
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
