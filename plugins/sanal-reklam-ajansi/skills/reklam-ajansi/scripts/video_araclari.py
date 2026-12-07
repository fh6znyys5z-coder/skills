#!/usr/bin/env python3
"""Video editörü ve yapay zeka video üreticisi için ffmpeg yardımcıları.

Komutlar:
  bilgi     girdi.mp4                              ölçü, süre, fps, codec, ses
  formatla  girdi.mp4 cikti.mp4 --oran 9:16 [--mod doldur|kutu] [--fps 30]
  slayt     g1.png g2.png ... -o cikti.mp4 [--sure 2.5] [--oran 9:16] [--gecis 0.5] [--muzik m.mp3]
  altyazi   girdi.mp4 altyazi.srt cikti.mp4 [--boyut 14]
  kes       girdi.mp4 cikti.mp4 --bas 00:00:03 [--son 00:00:12]
  kareler   girdi.mp4 klasor/ [--adet 6]           inceleme için eşit aralıklı kareler (PNG)
  ses       girdi.mp4 cikti.mp4                     sesi -14 LUFS'e normalize et
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ORANLAR = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080), "4:5": (1080, 1350)}
KODLAMA = ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "20",
           "-movflags", "+faststart"]


def calistir(komut: list[str]) -> str:
    print("$ " + " ".join(komut), file=sys.stderr)
    r = subprocess.run(komut, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(r.stderr[-2000:])
    return r.stdout


def probe(yol: str) -> dict:
    return json.loads(calistir(["ffprobe", "-v", "error", "-print_format", "json",
                                "-show_format", "-show_streams", yol]))


def sure(yol: str) -> float:
    return float(probe(yol)["format"]["duration"])


def ses_var_mi(yol: str) -> bool:
    return any(s["codec_type"] == "audio" for s in probe(yol)["streams"])


def olcek_filtresi(oran: str, mod: str) -> str:
    w, h = ORANLAR[oran]
    if mod == "doldur":
        return f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1"
    return (f"scale={w}:{h}:force_original_aspect_ratio=decrease,"
            f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1")


def bilgi(a) -> None:
    d = probe(a.girdi)
    print(f"Dosya: {a.girdi}")
    print(f"Süre: {float(d['format']['duration']):.2f} sn · Boyut: "
          f"{int(d['format']['size']) / 1e6:.1f} MB")
    for s in d["streams"]:
        if s["codec_type"] == "video":
            fps = s.get("avg_frame_rate", "0/1").split("/")
            fps = float(fps[0]) / float(fps[1]) if float(fps[1]) else 0
            oran = s["width"] / s["height"]
            print(f"Video: {s['width']}×{s['height']} (oran {oran:.3f}) · {fps:.2f} fps · "
                  f"{s['codec_name']} · {s.get('pix_fmt')}")
        elif s["codec_type"] == "audio":
            print(f"Ses: {s['codec_name']} · {s.get('sample_rate')} Hz · {s.get('channels')} kanal")


def formatla(a) -> None:
    calistir(["ffmpeg", "-y", "-i", a.girdi, "-vf", olcek_filtresi(a.oran, a.mod),
              "-r", str(a.fps), *KODLAMA, "-c:a", "aac", "-b:a", "192k", a.cikti])
    print(f"Kaydedildi: {a.cikti}")


def slayt(a) -> None:
    n = len(a.gorseller)
    if n == 0:
        sys.exit("En az bir görsel gerekli")
    w, h = ORANLAR[a.oran]
    gecis = min(a.gecis, a.sure / 2) if n > 1 else 0
    fps = 30
    komut = ["ffmpeg", "-y"]
    for g in a.gorseller:
        komut += ["-i", g]  # tek kare; hareketi zoompan üretir
    if a.muzik:
        komut += ["-i", a.muzik]
    parcalar = []
    kare = int(round(a.sure * fps))
    for i in range(n):
        # hafif yakınlaşma (Ken Burns) ile hareket
        parcalar.append(
            f"[{i}:v]{olcek_filtresi(a.oran, 'doldur')},scale={w * 2}:{h * 2},"
            f"zoompan=z='min(zoom+0.0008,1.08)':d={kare}:s={w}x{h}:fps={fps}:"
            f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)',"
            f"setpts=PTS-STARTPTS,format=yuv420p[v{i}]")
    if n == 1:
        son = "v0"
    else:
        onceki = "v0"
        for i in range(1, n):
            ofset = i * (a.sure - gecis)
            cikis = f"x{i}"
            parcalar.append(f"[{onceki}][v{i}]xfade=transition=fade:duration={gecis}:"
                            f"offset={ofset:.3f}[{cikis}]")
            onceki = cikis
        son = onceki
    toplam = n * a.sure - (n - 1) * gecis
    komut += ["-filter_complex", ";".join(parcalar), "-map", f"[{son}]"]
    if a.muzik:
        komut += ["-map", f"{n}:a", "-af",
                  f"afade=t=out:st={max(toplam - 1.5, 0):.2f}:d=1.5,loudnorm=I=-14",
                  "-c:a", "aac", "-b:a", "192k", "-ar", "48000"]
    komut += ["-t", f"{toplam:.3f}", "-r", str(fps), *KODLAMA, a.o]
    calistir(komut)
    print(f"Kaydedildi: {a.o} ({toplam:.1f} sn, {w}×{h})")


def altyazi(a) -> None:
    srt = str(Path(a.srt).resolve()).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
    stil = (f"FontName=DejaVu Sans,FontSize={a.boyut},PrimaryColour=&H00FFFFFF,"
            "OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=0,MarginV=60,Alignment=2")
    calistir(["ffmpeg", "-y", "-i", a.girdi, "-vf", f"subtitles='{srt}':force_style='{stil}'",
              *KODLAMA, "-c:a", "copy", a.cikti])
    print(f"Kaydedildi: {a.cikti}")


def kes(a) -> None:
    komut = ["ffmpeg", "-y", "-ss", a.bas, "-i", a.girdi]
    if a.son:
        komut += ["-to", a.son, "-copyts"]
    komut += [*KODLAMA, "-c:a", "aac", a.cikti]
    calistir(komut)
    print(f"Kaydedildi: {a.cikti}")


def kareler(a) -> None:
    hedef = Path(a.klasor)
    hedef.mkdir(parents=True, exist_ok=True)
    t = sure(a.girdi)
    yollar = []
    for i in range(a.adet):
        an = t * (i + 0.5) / a.adet
        yol = hedef / f"kare_{i + 1:02d}_{an:05.1f}s.png"
        calistir(["ffmpeg", "-y", "-ss", f"{an:.3f}", "-i", a.girdi, "-frames:v", "1",
                  "-vf", "scale='min(720,iw)':-2", str(yol)])
        yollar.append(yol)
    print("Kareler (Read ile açıp bakın):")
    for y in yollar:
        print(f"  {y}")


def ses(a) -> None:
    if not ses_var_mi(a.girdi):
        sys.exit("Videoda ses yok")
    calistir(["ffmpeg", "-y", "-i", a.girdi, "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
              "-c:a", "aac", "-b:a", "192k", "-ar", "48000", a.cikti])
    print(f"Kaydedildi: {a.cikti}")


def main() -> None:
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg bulunamadı (apt-get install ffmpeg / brew install ffmpeg)")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    alt = p.add_subparsers(dest="komut", required=True)

    s = alt.add_parser("bilgi"); s.add_argument("girdi"); s.set_defaults(f=bilgi)

    s = alt.add_parser("formatla")
    s.add_argument("girdi"); s.add_argument("cikti")
    s.add_argument("--oran", choices=ORANLAR, default="9:16")
    s.add_argument("--mod", choices=["doldur", "kutu"], default="doldur")
    s.add_argument("--fps", type=int, default=30)
    s.set_defaults(f=formatla)

    s = alt.add_parser("slayt")
    s.add_argument("gorseller", nargs="+"); s.add_argument("-o", required=True)
    s.add_argument("--sure", type=float, default=2.5)
    s.add_argument("--oran", choices=ORANLAR, default="9:16")
    s.add_argument("--gecis", type=float, default=0.5)
    s.add_argument("--muzik")
    s.set_defaults(f=slayt)

    s = alt.add_parser("altyazi")
    s.add_argument("girdi"); s.add_argument("srt"); s.add_argument("cikti")
    s.add_argument("--boyut", type=int, default=14)
    s.set_defaults(f=altyazi)

    s = alt.add_parser("kes")
    s.add_argument("girdi"); s.add_argument("cikti")
    s.add_argument("--bas", default="0"); s.add_argument("--son")
    s.set_defaults(f=kes)

    s = alt.add_parser("kareler")
    s.add_argument("girdi"); s.add_argument("klasor"); s.add_argument("--adet", type=int, default=6)
    s.set_defaults(f=kareler)

    s = alt.add_parser("ses"); s.add_argument("girdi"); s.add_argument("cikti"); s.set_defaults(f=ses)

    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
