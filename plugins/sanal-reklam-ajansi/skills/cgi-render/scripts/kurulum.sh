#!/usr/bin/env bash
# cgi-render kurulumu: Blender'ın Python modülü (bpy) için ayrı venv.
# Kullanım: bash kurulum.sh [venv_yolu]   (varsayılan: deponun kökünde .venv-blender)
set -euo pipefail
KOK="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../.." && pwd)"
VENV="${1:-$KOK/.venv-blender}"
if [ ! -x "$VENV/bin/python" ]; then
  echo "venv oluşturuluyor: $VENV"
  python3 -m venv "$VENV"
fi
if ! "$VENV/bin/python" -c "import bpy" 2>/dev/null; then
  echo "bpy kuruluyor (yaklaşık 1 GB indirme; ağ gerekir)..."
  "$VENV/bin/pip" install --upgrade pip >/dev/null
  "$VENV/bin/pip" install bpy
fi
"$VENV/bin/python" - <<'PY'
import bpy, addon_utils
addon_utils.enable("cycles")
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.view_settings.view_transform = "AgX"
print("bpy", bpy.app.version_string, "| Cycles + AgX hazır")
PY
command -v convert >/dev/null || echo "UYARI: ImageMagick (convert/montage) yok — karşılaştırma sayfaları için gerekli."
python3 -c "import PIL, numpy" 2>/dev/null || echo "UYARI: sistem python3'te Pillow/numpy yok — post.py için gerekli."
echo "Not: .venv-blender git'e girmez (.gitignore)."
