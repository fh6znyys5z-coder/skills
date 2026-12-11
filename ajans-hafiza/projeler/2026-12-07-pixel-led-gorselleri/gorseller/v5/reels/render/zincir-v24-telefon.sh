#!/bin/bash
# inceleme-14 #1: yakın telefon ekranları (kisi_325, kisi_456) f178→185 söner, f196→204 yanar (yakin_telefon=2).
# Yeniden render f179–203 (f178 ve f204 ekran gücü eski kareyle aynı: 3,0). Ayarlar zincir-v23.sh R3/R4 + yeni
# argüman. Eski kareler render/ana/eski-telefon/. Devam edebilir (var olan kare atlanır). Tek Blender süreci.
set -e
PY=/home/user/skills/.venv-blender/bin/python
VP=/home/user/skills/plugins/sanal-reklam-ajansi/skills/video-produksiyon/scripts
R=/home/user/skills/ajans-hafiza/projeler/2026-12-07-pixel-led-gorselleri/gorseller/v5/reels
S=$R/sahne/sahne_reels_v2.py
K=$R/render/ana
C="--arg mod=son --arg tohum=3 --arg kontrol=0 --arg klasor=$K --arg sekme=4,2,2,2,1 --arg yakin_telefon=2"
pr() { python3 $VP/parca_render.py calistir --python $PY --sahne $S --kareler $K --parca 10 --nice 10 $C "$@"; }
echo "[zincir-v24] başla $(date '+%F %T')"
pr --aralik 179-186 --arg ornek=32 --arg esik=0.02 --arg sis=0 --arg bulanik=0                # R3
pr --aralik 187-203 --arg ornek=48 --arg esik=0.02 --arg sis=0.0030 --arg hacim_adim=2 --arg hacim_sekme=0 \
   --arg bulanik=0 --arg pus_y0=-11 --arg pus_bas=196                                        # R4
echo "[zincir-v24] bitti $(date '+%F %T')"
