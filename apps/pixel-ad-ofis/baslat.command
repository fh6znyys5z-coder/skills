#!/bin/bash
# PiXeL Ad sanal ofis – Mac'te tek tıkla başlatma. Durdurmak için bu pencerede Ctrl+C.
# Ajansı çalıştırdığınız klasörü (içinde ajans-hafiza/ olan) AJANS_KLASORU ile verin, ya da
# ilk açılışta sorulduğunda klasörü bu pencereye sürükleyip bırakın.
cd "$(dirname "$0")" || exit 1
PORT="${PORT:-8010}"
PY=""
for c in python3.13 python3.12 python3.11 python3.10 python3; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' 2>/dev/null; then PY="$c"; break; fi
done
if [ -z "$PY" ]; then echo "Python 3.10+ bulunamadı: https://www.python.org/downloads/macos/"; read -r -p "Enter…"; exit 1; fi

AYAR="$HOME/.pixel-ad-ofis"
KLASOR="${AJANS_KLASORU:-$(cat "$AYAR" 2>/dev/null)}"
if [ -z "$KLASOR" ] || [ ! -d "$KLASOR" ]; then
  echo "Ajansı çalıştırdığınız proje klasörünü buraya sürükleyip Enter'a basın"
  read -r -p "(boş bırakırsanız demo açılır): " KLASOR
  KLASOR="${KLASOR%/}"; KLASOR="${KLASOR//\\ / }"; KLASOR="${KLASOR//\'/}"
  [ -n "$KLASOR" ] && echo "$KLASOR" > "$AYAR"
fi
(sleep 2; open "http://localhost:$PORT") &
if [ -n "$KLASOR" ]; then
  exec "$PY" server.py --hafiza "$KLASOR/ajans-hafiza" --port "$PORT"
else
  exec "$PY" server.py --demo --port "$PORT"
fi
