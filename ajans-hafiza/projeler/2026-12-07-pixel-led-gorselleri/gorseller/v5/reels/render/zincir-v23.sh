#!/bin/bash
# Reels PX-05 son render zinciri · v2.3 bütçe ayarı (render-plani.md §8). Yeniden çalıştırınca kaldığı yerden
# devam eder (parca_render: var olan kare atlanır, yarım PNG silinir; R5 var ise atlanır). Tek Blender süreci.
set -e
PY=/home/user/skills/.venv-blender/bin/python
VP=/home/user/skills/plugins/sanal-reklam-ajansi/skills/video-produksiyon/scripts
R=/home/user/skills/ajans-hafiza/projeler/2026-12-07-pixel-led-gorselleri/gorseller/v5/reels
S=$R/sahne/sahne_reels_v2.py
K=$R/render/ana
C="--arg mod=son --arg tohum=3 --arg kontrol=0 --arg klasor=$K --arg sekme=4,2,2,2,1"
pr() { python3 $VP/parca_render.py calistir --python $PY --sahne $S --kareler $K --parca 10 --nice 10 $C "$@"; }
echo "[zincir] başla $(date '+%F %T')"
pr --aralik 187-270 --arg ornek=48 --arg esik=0.02 --arg sis=0.0030 --arg hacim_adim=2 --arg hacim_sekme=0 \
   --arg bulanik=0 --arg pus_y0=-11 --arg pus_bas=196                                        # R4
pr --aralik 61-120  --arg ornek=32 --arg esik=0.02 --arg sis=0 --arg bulanik=1 --arg salon=0  # R2a
pr --aralik 121-155 --arg ornek=32 --arg esik=0.02 --arg sis=0 --arg bulanik=1                # R2b
pr --aralik 1-60    --arg ornek=48 --arg esik=0.03 --arg sis=0 --arg bulanik=0 --arg salon=0  # R1
pr --aralik 156-186 --arg ornek=32 --arg esik=0.02 --arg sis=0 --arg bulanik=0                # R3
if [ ! -s $K/tasma_f270.png ]; then                                                             # R5
  nice -n 10 $PY $S -- mod=son kare=270 tasma=1.15 logo=0 ornek=48 esik=0.02 sekme=4,2,2,2,1 sis=0.0030 \
    hacim_adim=2 hacim_sekme=0 bulanik=0 pus_y0=-11 tohum=3 kontrol=0 cikti=$K/tasma_f270.png.tmp.png \
    && mv $K/tasma_f270.png.tmp.png $K/tasma_f270.png
fi
echo "[zincir] bitti $(date '+%F %T')"
