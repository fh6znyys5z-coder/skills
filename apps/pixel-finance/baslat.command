#!/bin/bash
# PiXeL FINANCE – Mac'te tek tıkla başlatma.
# İlk çalıştırmada: Python ortamını kurar, yönetici şifresini sorar. Sonraki seferlerde doğrudan açar.
# Durdurmak için bu pencerede Ctrl+C.
cd "$(dirname "$0")" || exit 1
PORT="${PORT:-8000}"

say() { printf '\n\033[1;34m▸ %s\033[0m\n' "$1"; }
fail() { printf '\n\033[1;31m✖ %s\033[0m\n\n' "$1"; read -r -p "Kapatmak için Enter'a basın…"; exit 1; }

# 1) Python 3.10+ (python.org'dan kurulan sürüm tercih edilir)
PY=""
for c in python3.13 python3.12 python3.11 python3.10 python3; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' 2>/dev/null; then
    PY="$c"; break
  fi
done
[ -n "$PY" ] || fail "Python 3.10 veya üstü bulunamadı. https://www.python.org/downloads/macos/ adresinden kurup bu dosyayı tekrar açın."

# 2) Uygulamaya özel sanal ortam ve paketler (yalnızca gerektiğinde)
if [ ! -x .venv/bin/python ]; then
  say "Python ortamı hazırlanıyor (ilk sefer, 1-2 dakika)…"
  "$PY" -m venv .venv || fail "Sanal ortam oluşturulamadı."
fi
REQ_SUM="$(shasum requirements.txt | cut -d' ' -f1)"
if [ "$(cat .venv/.req 2>/dev/null)" != "$REQ_SUM" ]; then
  say "Gerekli paketler kuruluyor…"
  .venv/bin/python -m pip install -q --upgrade pip >/dev/null 2>&1
  .venv/bin/python -m pip install -q -r requirements.txt || fail "Paketler kurulamadı. İnternet bağlantınızı kontrol edin."
  echo "$REQ_SUM" > .venv/.req
fi

# 3) Veri klasörü: uygulama klasöründen ayrı, Belgeler'de sabit bir yer.
#    Uygulama klasörü silinse veya yeni sürümle değiştirilse de kayıtlar korunur.
DATA_DIR="${PIXEL_DATA_DIR:-$HOME/Documents/PiXeL FINANCE Veri}"
mkdir -p "$DATA_DIR" || fail "Veri klasörü oluşturulamadı: $DATA_DIR"
if [ ! -f "$DATA_DIR/pixel_finance.db" ] && [ -f data/pixel_finance.db ]; then
  say "Kayıtlarınız kalıcı veri klasörüne kopyalanıyor…"
  cp -R data/. "$DATA_DIR/" || fail "Veriler kopyalanamadı."
  echo "  Eski kopya yerinde bırakıldı: $(pwd)/data"
fi
export PIXEL_DATA_DIR="$DATA_DIR"

# 4) İlk kurulumda yönetici şifresi
if [ ! -f "$DATA_DIR/pixel_finance.db" ]; then
  say "İlk kurulum: 'admin' kullanıcısı için bir şifre belirleyin (en az 10 karakter)."
  while true; do
    read -r -s -p "Şifre: " P1; echo
    read -r -s -p "Şifre (tekrar): " P2; echo
    if [ "$P1" != "$P2" ]; then echo "Şifreler aynı değil, tekrar deneyin."
    elif [ "${#P1}" -lt 10 ]; then echo "Şifre en az 10 karakter olmalı."
    else break; fi
  done
  export PIXEL_ADMIN_PASSWORD="$P1"
fi

# 5) Adresler
IP="$(ipconfig getifaddr en0 2>/dev/null || ipconfig getifaddr en1 2>/dev/null)"
say "PiXeL FINANCE açılıyor"
echo "  Bu Mac'te : http://localhost:$PORT"
[ -n "$IP" ] && echo "  iPad/iPhone (aynı Wi-Fi): http://$IP:$PORT"
echo "  Kullanıcı : admin"
echo "  Verileriniz: $DATA_DIR (yedekler: backups alt klasörü)"
echo "  Durdurmak için bu pencerede Ctrl+C"
(sleep 3; open "http://localhost:$PORT") &

exec .venv/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port "$PORT"
