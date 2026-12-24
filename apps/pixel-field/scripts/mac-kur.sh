#!/bin/bash
# PiXeL FIELD — tek komutla kurulum (macOS; Linux'ta da çalışır)
# Kullanım (Terminal):
#   curl -fsSL https://raw.githubusercontent.com/fh6znyys5z-coder/skills/claude/gifted-fermat-4khgrq/apps/pixel-field/scripts/mac-kur.sh | bash
# Yönetici parolası istemez; her şey ~/PiXeL-Field klasörüne kurulur. Silmek için o klasörü çöpe atmanız yeterli.
set -euo pipefail

# Tüm betik önce okunur, sonra çalışır (curl | bash ile güvenli)
main() {

BRANCH="claude/gifted-fermat-4khgrq"
REPO="fh6znyys5z-coder/skills"
HOME_DIR="${PIXEL_HOME:-$HOME/PiXeL-Field}"
APP="$HOME_DIR/app"
DATA="$HOME_DIR/data"
NODE_DIR="$HOME_DIR/node"
DESK="${PIXEL_DESKTOP:-$HOME/Desktop}"

say() { printf '\n\033[1;34m▶ %s\033[0m\n' "$1"; }
fail() { printf '\n\033[1;31m✘ %s\033[0m\n' "$1"; exit 1; }

mkdir -p "$HOME_DIR" "$DATA"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT

# 1) Node.js (22.13+). Uygunu yoksa yalnızca bu klasöre indirilir.
node_ok() { "$1" -e 'const [a,b]=process.versions.node.split(".").map(Number);process.exit(a>22||(a===22&&b>=13)?0:1)' 2>/dev/null; }
NODE_BIN=""
if [ -z "${FORCE_NODE:-}" ] && command -v node >/dev/null 2>&1 && node_ok "$(command -v node)"; then
  NODE_BIN="$(dirname "$(command -v node)")"
elif [ -x "$NODE_DIR/bin/node" ] && node_ok "$NODE_DIR/bin/node"; then
  NODE_BIN="$NODE_DIR/bin"
else
  say "Node.js indiriliyor (yalnızca bu kurulum için)"
  case "$(uname -s)" in Darwin) OS=darwin;; Linux) OS=linux;; *) fail "Desteklenmeyen sistem: $(uname -s)";; esac
  case "$(uname -m)" in arm64|aarch64) ARCH=arm64;; x86_64) ARCH=x64;; *) fail "Desteklenmeyen işlemci: $(uname -m)";; esac
  BASE="https://nodejs.org/dist/latest-v22.x"
  curl -fsSL "$BASE/SHASUMS256.txt" -o "$TMP/sums" || fail "nodejs.org'a ulaşılamadı. İnternet bağlantısını kontrol edin."
  FILE="$(grep -E " node-v[0-9.]+-$OS-$ARCH\.tar\.gz$" "$TMP/sums" | awk '{print $2}')"
  SUM="$(grep -E " node-v[0-9.]+-$OS-$ARCH\.tar\.gz$" "$TMP/sums" | awk '{print $1}')"
  [ -n "$FILE" ] || fail "Uygun Node.js paketi bulunamadı."
  curl -fSL --progress-bar "$BASE/$FILE" -o "$TMP/node.tgz"
  if command -v shasum >/dev/null 2>&1; then GOT="$(shasum -a 256 "$TMP/node.tgz" | awk '{print $1}')"; else GOT="$(sha256sum "$TMP/node.tgz" | awk '{print $1}')"; fi
  [ "$GOT" = "$SUM" ] || fail "Node.js indirmesi doğrulanamadı (sağlama toplamı tutmadı)."
  rm -rf "$NODE_DIR"; mkdir -p "$NODE_DIR"
  tar -xzf "$TMP/node.tgz" -C "$NODE_DIR" --strip-components=1
  NODE_BIN="$NODE_DIR/bin"
fi
export PATH="$NODE_BIN:$PATH"; export NPM_CONFIG_UPDATE_NOTIFIER=false
echo "Node.js $(node -v)"

# 2) Uygulama kodu (veriler data/ klasöründe korunur)
say "PiXeL FIELD indiriliyor"
curl -fsSL "https://codeload.github.com/$REPO/tar.gz/refs/heads/$BRANCH" -o "$TMP/src.tgz" || fail "GitHub'dan indirilemedi."
mkdir -p "$TMP/src"; tar -xzf "$TMP/src.tgz" -C "$TMP/src"
SRC="$(find "$TMP/src" -maxdepth 3 -type d -path '*/apps/pixel-field' | head -1)"
[ -n "$SRC" ] || fail "İndirilen pakette uygulama bulunamadı."
rm -rf "$APP"; mv "$SRC" "$APP"

say "Bağımlılıklar kuruluyor (1-2 dakika)"
( cd "$APP" && npm install --omit=dev --no-audit --no-fund --loglevel=error )

# 3) Çift tıklanabilir başlatıcılar
mkdir -p "$DESK"
cat > "$DESK/PiXeL FIELD Başlat.command" <<SH
#!/bin/bash
export PATH="$NODE_BIN:\$PATH"
export PIXEL_DATA_DIR="$DATA"
cd "$APP"
if curl -fs http://localhost:3000/api/health >/dev/null 2>&1; then
  echo "PiXeL FIELD zaten çalışıyor."
else
  ( for i in \$(seq 1 30); do curl -fs http://localhost:3000/api/health >/dev/null 2>&1 && break; sleep 1; done
    command -v open >/dev/null && open http://localhost:3000/yonetim ) &
  echo "Kapatmak için bu pencereyi kapatın (veya Ctrl+C)."
  exec npm start
fi
command -v open >/dev/null && open http://localhost:3000/yonetim
SH
cat > "$DESK/PiXeL FIELD iPad Bağlantısı.command" <<SH
#!/bin/bash
export PATH="$NODE_BIN:\$PATH"
if ! curl -fs http://localhost:3000/api/health >/dev/null 2>&1; then
  echo "Önce masaüstündeki 'PiXeL FIELD Başlat' simgesine çift tıklayın, sonra bunu tekrar açın."; read -r -p "Kapatmak için Enter'a basın"; exit 1
fi
echo "Güvenli (HTTPS) tünel açılıyor... Bu pencere açık kaldıkça adres çalışır. Kapatınca adres kapanır."
echo "UYARI: Adres internette herkese açıktır; demo parolaları bilinir. Yalnızca deneme için kullanın."
npx -y cloudflared tunnel --url http://localhost:3000 2>&1 | while IFS= read -r line; do
  url="\$(printf '%s' "\$line" | grep -oE 'https://[a-z0-9-]+\.trycloudflare\.com' | grep -v '://api\.' || true)"
  if [ -n "\$url" ]; then
    printf '\n\033[1;32m================ iPad adresleri ================\033[0m\n'
    printf '  Personel : %s/personel\n  Yönetim  : %s/yonetim\n' "\$url" "\$url"
    printf '\033[1;32m================================================\033[0m\n\n'
  fi
  case "\$line" in *ERR*|*failed*) echo "\$line";; esac
done
SH
chmod +x "$DESK/PiXeL FIELD Başlat.command" "$DESK/PiXeL FIELD iPad Bağlantısı.command"

say "Kurulum tamam"
echo "Masaüstünde iki simge oluştu:"
echo "  • PiXeL FIELD Başlat         → uygulamayı açar (http://localhost:3000)"
echo "  • PiXeL FIELD iPad Bağlantısı → iPad için https adresi verir"
echo "Giriş: ADM001 / Admin2026!   Personel: PW001 / Saha2026!"
if [ -z "${PIXEL_NO_START:-}" ]; then
  say "Uygulama başlatılıyor"
  rm -rf "$TMP"; exec "$DESK/PiXeL FIELD Başlat.command"
fi
}
main "$@"
