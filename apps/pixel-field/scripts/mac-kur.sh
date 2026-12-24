#!/bin/bash
# PiXeL FIELD — kurulum ve güncelleme (macOS; Linux'ta da çalışır)
# Kod gizli GitHub deposundadır (fh6znyys5z-coder/PiXeL-Saha-Kontrol). İlk çalıştırmada yalnızca bu depoyu
# okuyabilen bir GitHub erişim anahtarı sorulur ve macOS Anahtar Zinciri'ne kaydedilir (Linux: ~/PiXeL-Field/.github-token, izin 600).
# Yönetici parolası istemez; her şey ~/PiXeL-Field klasörüne kurulur. Veriler (data/) güncellemelerde korunur.
set -euo pipefail

# Tüm betik önce okunur, sonra çalışır (curl | bash ile güvenli)
main() {

REPO="fh6znyys5z-coder/PiXeL-Saha-Kontrol"
# Önce ana dal denenir; ana dalda henüz uygulama yoksa taşıma dalı kullanılır.
BRANCHES="${PIXEL_BRANCH:-main claude/pixel-field-tasima}"
KC_SERVICE="pixel-field-github"
HOME_DIR="${PIXEL_HOME:-$HOME/PiXeL-Field}"
APP="$HOME_DIR/app"
DATA="$HOME_DIR/data"
NODE_DIR="$HOME_DIR/node"
DESK="${PIXEL_DESKTOP:-$HOME/Desktop}"

say() { printf '\n\033[1;34m▶ %s\033[0m\n' "$1"; }
fail() { printf '\n\033[1;31m✘ %s\033[0m\n' "$1"; exit 1; }

mkdir -p "$HOME_DIR" "$DATA"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP" ${PIXEL_CLEAN_TMP:+"$PIXEL_CLEAN_TMP"}' EXIT

# 0) GitHub erişim anahtarı (gizli depo için)
TOKEN_FILE="$HOME_DIR/.github-token"
read_token() {
  if [ -n "${PIXEL_GITHUB_TOKEN:-}" ]; then printf '%s' "$PIXEL_GITHUB_TOKEN"; return; fi
  if command -v security >/dev/null 2>&1; then security find-generic-password -a "$USER" -s "$KC_SERVICE" -w 2>/dev/null && return; fi
  [ -f "$TOKEN_FILE" ] && cat "$TOKEN_FILE"
}
save_token() {
  if command -v security >/dev/null 2>&1; then
    security add-generic-password -U -a "$USER" -s "$KC_SERVICE" -l "PiXeL FIELD GitHub" -w "$1" >/dev/null 2>&1 && return
  fi
  ( umask 077; printf '%s' "$1" > "$TOKEN_FILE" )
}
token_ok() { [ "$(curl -s -o /dev/null -w '%{http_code}' -H "Authorization: Bearer $1" -H 'Accept: application/vnd.github+json' "https://api.github.com/repos/$REPO")" = "200" ]; }
TOKEN=""
if [ -z "${PIXEL_SRC:-}" ]; then TOKEN="$(read_token || true)"; fi
unset PIXEL_GITHUB_TOKEN
if [ -z "${PIXEL_SRC:-}" ] && { [ -z "$TOKEN" ] || ! token_ok "$TOKEN"; }; then
  [ -n "$TOKEN" ] && echo "Kayıtlı GitHub anahtarı geçersiz veya süresi dolmuş."
  [ -r /dev/tty ] || fail "GitHub anahtarı gerekiyor ama soru sorulamıyor. Komutu Terminal'de çalıştırın."
  cat <<'TXT'

PiXeL FIELD kodu gizli bir GitHub deposunda. Bir kereye mahsus, yalnızca bu depoyu OKUYABİLEN bir anahtar gerekiyor:
  1) Tarayıcıda açın: https://github.com/settings/personal-access-tokens/new
  2) Token name: PiXeL FIELD Mac   ·   Expiration: 1 yıl (veya en uzun seçenek)
  3) Repository access: "Only select repositories" → PiXeL-Saha-Kontrol
  4) Permissions → Repository permissions → Contents: "Read-only"  (başka izin vermeyin)
  5) "Generate token" → çıkan github_pat_... ile başlayan anahtarı kopyalayın
Anahtar ekranda görünmez; Mac'in Anahtar Zinciri'nde saklanır, depoya veya kayıt dosyalarına yazılmaz.
TXT
  for try in 1 2 3; do
    printf '\nAnahtarı yapıştırıp Enter'"'"'a basın: ' > /dev/tty
    IFS= read -rs TOKEN < /dev/tty; echo > /dev/tty
    TOKEN="$(printf '%s' "$TOKEN" | tr -d '[:space:]')"
    if [ -n "$TOKEN" ] && token_ok "$TOKEN"; then save_token "$TOKEN"; echo "Anahtar doğrulandı ve kaydedildi."; break; fi
    echo "Anahtar çalışmadı (depoya erişimi yok veya hatalı kopyalandı)."; TOKEN=""
  done
  [ -n "$TOKEN" ] || fail "GitHub anahtarı doğrulanamadı. Adımları kontrol edip tekrar deneyin."
fi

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
if [ -n "${PIXEL_SRC:-}" ]; then
  SRC="$PIXEL_SRC"
else
  say "PiXeL FIELD indiriliyor"
  SRC=""
  for BR in $BRANCHES; do
    rm -rf "$TMP/src"; mkdir -p "$TMP/src"
    if curl -fsSL -H "Authorization: Bearer $TOKEN" -H 'Accept: application/vnd.github+json' \
         "https://api.github.com/repos/$REPO/tarball/$BR" -o "$TMP/src.tgz" 2>/dev/null \
       && tar -xzf "$TMP/src.tgz" -C "$TMP/src" 2>/dev/null; then
      CAND="$(find "$TMP/src" -mindepth 1 -maxdepth 1 -type d | head -1)"
      if [ -n "$CAND" ] && [ -f "$CAND/package.json" ] && [ -f "$CAND/server/index.js" ]; then SRC="$CAND"; echo "Dal: $BR"; break; fi
    fi
  done
  [ -n "$SRC" ] || fail "GitHub'dan indirilemedi. İnternet bağlantısını ve anahtarın depoya erişimini kontrol edin."
  # İndirilen sürümün kurulum betiği daha yeniyse kurulum onunla sürer
  if [ -f "$SRC/scripts/mac-kur.sh" ]; then
    PIXEL_SRC="$SRC" PIXEL_CLEAN_TMP="$TMP" exec bash "$SRC/scripts/mac-kur.sh"
  fi
fi
rm -rf "$APP"; cp -R "$SRC" "$APP"

say "Bağımlılıklar kuruluyor (1-2 dakika)"
( cd "$APP" && npm install --omit=dev --no-audit --no-fund --loglevel=error )
# Kolay yönetici hesabı (yoksa oluşturulur; parolası değiştirilmişse dokunulmaz)
PIXEL_DATA_DIR="$DATA" "$NODE_BIN/node" --disable-warning=ExperimentalWarning "$APP/scripts/yonetici.js" --if-missing >/dev/null || true

# 3) Başlatma: Mac'te oturum açılınca arka planda çalışır (Terminal penceresi gerekmez)
mkdir -p "$DESK" "$HOME_DIR/logs"
OS_NAME="$(uname -s)"
LABEL="com.pixel.field"


# Yedeklerin bir kopyası: iCloud Drive varsa oraya, yoksa Belgeler'e
ICLOUD="$HOME/Library/Mobile Documents/com~apple~CloudDocs"
if [ -n "${PIXEL_BACKUP_COPY_DIR:-}" ]; then BK="$PIXEL_BACKUP_COPY_DIR"
elif [ -d "$ICLOUD" ]; then BK="$ICLOUD/PiXeL FIELD Yedekler"
else BK="$HOME/Documents/PiXeL FIELD Yedekler"; fi
mkdir -p "$BK" 2>/dev/null || true

# Elle başlatılmış eski PiXeL FIELD sunucusunu durdur (3000'de PiXeL FIELD cevap veriyorsa).
# Eski başlatıcı sunucuyu göreli yolla çalıştırdığından süreç adına değil, sağlık yanıtına bakılır.
stop_old() {
  command -v lsof >/dev/null 2>&1 || return 0
  curl -fs --max-time 3 http://localhost:3000/api/health 2>/dev/null | grep -q '"app":"PiXeL FIELD"' || return 0
  for pid in $(lsof -nP -tiTCP:3000 -sTCP:LISTEN 2>/dev/null || true); do
    if ps -o command= -p "$pid" 2>/dev/null | grep -q "node"; then echo "Eski PiXeL FIELD sunucusu kapatılıyor (süreç $pid)"; kill "$pid" 2>/dev/null || true; fi
  done
  for i in 1 2 3 4 5; do lsof -nP -tiTCP:3000 -sTCP:LISTEN >/dev/null 2>&1 || return 0; sleep 1; done
  for pid in $(lsof -nP -tiTCP:3000 -sTCP:LISTEN 2>/dev/null || true); do
    ps -o command= -p "$pid" 2>/dev/null | grep -q "node" && kill -9 "$pid" 2>/dev/null || true
  done
}

xml_esc() { printf '%s' "$1" | sed -e 's/&/\&amp;/g' -e 's/</\&lt;/g' -e 's/>/\&gt;/g'; }

if [ "$OS_NAME" = "Darwin" ]; then
  say "Arka plan hizmeti kuruluyor (oturum açılınca otomatik başlar)"
  PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
  mkdir -p "$HOME/Library/LaunchAgents"
  launchctl bootout "gui/$(id -u)/$LABEL" >/dev/null 2>&1 || true
  launchctl bootout "user/$(id -u)/$LABEL" >/dev/null 2>&1 || true
  launchctl unload "$PLIST" >/dev/null 2>&1 || true
  stop_old
  cat > "$PLIST" <<PL
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key><array>
    <string>$(xml_esc "$NODE_BIN/node")</string><string>--disable-warning=ExperimentalWarning</string><string>$(xml_esc "$APP/server/index.js")</string>
  </array>
  <key>WorkingDirectory</key><string>$(xml_esc "$APP")</string>
  <key>EnvironmentVariables</key><dict>
    <key>PIXEL_DATA_DIR</key><string>$(xml_esc "$DATA")</string>
    <key>PIXEL_BACKUP_COPY_DIR</key><string>$(xml_esc "$BK")</string>
    <key>PORT</key><string>3000</string>
    <key>PATH</key><string>$(xml_esc "$NODE_BIN"):/usr/bin:/bin:/usr/sbin:/sbin</string>
  </dict>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>ThrottleInterval</key><integer>10</integer>
  <key>StandardOutPath</key><string>$(xml_esc "$HOME_DIR/logs/sunucu.log")</string>
  <key>StandardErrorPath</key><string>$(xml_esc "$HOME_DIR/logs/hata.log")</string>
</dict></plist>
PL
  launchctl bootstrap "gui/$(id -u)" "$PLIST" 2>/dev/null || launchctl load -w "$PLIST"

  # Dock'a sürüklenebilen uygulama simgesi
  say "PiXeL FIELD uygulama simgesi oluşturuluyor"
  APPS="$HOME/Applications"; mkdir -p "$APPS"
  APPB="$APPS/PiXeL FIELD.app"
  cat > "$TMP/open.applescript" <<'AS'
try
  do shell script "for i in $(seq 1 20); do curl -fs http://localhost:3000/api/health >/dev/null && exit 0; launchctl kickstart gui/$(id -u)/com.pixel.field >/dev/null 2>&1 || launchctl kickstart user/$(id -u)/com.pixel.field >/dev/null 2>&1; sleep 1; done; exit 0"
end try
open location "http://localhost:3000/yonetim"
AS
  rm -rf "$APPB"
  if osacompile -o "$APPB" "$TMP/open.applescript" >/dev/null 2>&1; then
    ICON_SRC="$APP/public/icons/icon-512.png"
    if [ -f "$ICON_SRC" ] && command -v sips >/dev/null && command -v iconutil >/dev/null; then
      IS="$TMP/PiXeL.iconset"; mkdir -p "$IS"
      for sz in 16 32 64 128 256 512; do
        sips -z $sz $sz "$ICON_SRC" --out "$IS/icon_${sz}x${sz}.png" >/dev/null 2>&1 || true
        d=$((sz*2)); [ $d -le 512 ] && sips -z $d $d "$ICON_SRC" --out "$IS/icon_${sz}x${sz}@2x.png" >/dev/null 2>&1 || true
      done
      iconutil -c icns "$IS" -o "$APPB/Contents/Resources/applet.icns" >/dev/null 2>&1 || true
      touch "$APPB"
    fi
    rm -f "$DESK/PiXeL FIELD.app"; ln -s "$APPB" "$DESK/PiXeL FIELD.app" 2>/dev/null || true
  else
    echo "Uygulama simgesi oluşturulamadı; tarayıcıdan http://localhost:3000/yonetim adresini kullanın."
  fi
  rm -f "$DESK/PiXeL FIELD Başlat.command"
  START_MSG="Masaüstündeki / Uygulamalar klasöründeki 'PiXeL FIELD' simgesi"
else
  # Linux vb.: arka plan hizmeti yok, çift tıklanan başlatıcı
  cat > "$DESK/PiXeL FIELD Başlat.command" <<SH
#!/bin/bash
export PATH="$NODE_BIN:\$PATH"
export PIXEL_DATA_DIR="$DATA"
export PIXEL_BACKUP_COPY_DIR="$BK"
cd "$APP"
if curl -fs http://localhost:3000/api/health >/dev/null 2>&1; then echo "PiXeL FIELD zaten çalışıyor."; exit 0; fi
echo "Kapatmak için bu pencereyi kapatın (veya Ctrl+C)."
exec npm start
SH
  chmod +x "$DESK/PiXeL FIELD Başlat.command"
  START_MSG="Masaüstündeki 'PiXeL FIELD Başlat' simgesi"
fi

# Güncelleme: verilere dokunmadan uygulamayı yeniler
cat > "$DESK/PiXeL FIELD Güncelle.command" <<SH
#!/bin/bash
echo "PiXeL FIELD güncelleniyor. Verileriniz (personel, kayıtlar, yedekler) korunur."
echo "Güncellemeden önce otomatik yedek alınır."
launchctl bootout "gui/\$(id -u)/$LABEL" >/dev/null 2>&1 || launchctl bootout "user/\$(id -u)/$LABEL" >/dev/null 2>&1 || launchctl unload "\$HOME/Library/LaunchAgents/$LABEL.plist" >/dev/null 2>&1 || true
if [ -f "$DATA/pixel-field.db" ]; then
  mkdir -p "$DATA/backups"
  "$NODE_BIN/node" --disable-warning=ExperimentalWarning -e 'const {DatabaseSync}=require("node:sqlite");const d=new DatabaseSync(process.argv[1]);d.exec("VACUUM INTO \x27"+process.argv[2].replace(/\x27/g,"\x27\x27")+"\x27");d.close()' \
    "$DATA/pixel-field.db" "$DATA/backups/pixel-field-\$(date +%Y%m%d-%H%M%S)-preupdate.db" && echo "Yedek alındı." || echo "Uyarı: güncelleme öncesi yedek alınamadı."
fi
cp "$APP/scripts/mac-kur.sh" "\${TMPDIR:-/tmp}/pixel-field-kur.sh" && PIXEL_UPDATE=1 bash "\${TMPDIR:-/tmp}/pixel-field-kur.sh"
echo; read -r -p "Bitti. Kapatmak için Enter'a basın"
SH
chmod +x "$DESK/PiXeL FIELD Güncelle.command"

# Giriş kurtarma: PIXEL / pixel2026 hesabını geri getirir, kilidi kaldırır
cat > "$DESK/PiXeL FIELD Giriş Sıfırla.command" <<SH
#!/bin/bash
PIXEL_DATA_DIR="$DATA" "$NODE_BIN/node" --disable-warning=ExperimentalWarning "$APP/scripts/yonetici.js" || { read -r -p "Hata. Kapatmak için Enter'a basın"; exit 1; }
launchctl kickstart -k "gui/\$(id -u)/$LABEL" >/dev/null 2>&1 || launchctl kickstart -k "user/\$(id -u)/$LABEL" >/dev/null 2>&1 || true
echo "Giriş sıfırlandı. Kullanıcı adı: PIXEL   Parola: pixel2026"
sleep 4; open "http://localhost:3000/yonetim"
echo; read -r -p "Kapatmak için Enter'a basın"
SH
chmod +x "$DESK/PiXeL FIELD Giriş Sıfırla.command"

# iPad için geçici HTTPS adresi
cat > "$DESK/PiXeL FIELD iPad Bağlantısı.command" <<SH
#!/bin/bash
export PATH="$NODE_BIN:\$PATH"
if ! curl -fs http://localhost:3000/api/health >/dev/null 2>&1; then
  echo "PiXeL FIELD çalışmıyor. Önce PiXeL FIELD simgesine tıklayın, sonra bunu tekrar açın."; read -r -p "Kapatmak için Enter'a basın"; exit 1
fi
echo "Güvenli (HTTPS) tünel açılıyor... Bu pencere açık kaldıkça adres çalışır. Kapatınca adres kapanır."
echo "UYARI: Adres internette herkese açıktır. Gerçek veriye geçtiyseniz güçlü parolalar kullanın; işiniz bitince pencereyi kapatın."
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
chmod +x "$DESK/PiXeL FIELD iPad Bağlantısı.command"

if [ -n "${PIXEL_UPDATE:-}" ]; then say "Güncelleme tamam"; else say "Kurulum tamam"; fi
echo "Açmak için: $START_MSG."
[ "$OS_NAME" = "Darwin" ] && echo "İpucu: Uygulamalar klasöründeki simgeyi Dock'a sürükleyin; Mac her açıldığında sunucu kendiliğinden başlar."
echo "Adres: http://localhost:3000/yonetim"
echo "Diğer simgeler: 'PiXeL FIELD Güncelle' (verileri koruyarak günceller), 'PiXeL FIELD iPad Bağlantısı'."
echo "Yedeklerin kopyası: $BK"
[ -n "${PIXEL_UPDATE:-}" ] || echo "Demo girişi: ADM001 / Admin2026!   (Gerçek kullanıma geçince Ayarlar → 'Demo verilerini temizle')"

if [ "$OS_NAME" = "Darwin" ]; then
  for i in $(seq 1 30); do curl -fs http://localhost:3000/api/health >/dev/null 2>&1 && break; sleep 1; done
  WANT="$(grep -m1 '"version"' "$APP/package.json" | sed -E 's/.*"([0-9.]+)".*/\1/')"
  if curl -fs http://localhost:3000/api/health 2>/dev/null | grep -q "\"version\":\"$WANT\""; then
    echo "Çalışan sürüm: $WANT"
    [ -n "${PIXEL_NO_OPEN:-}" ] || open "http://localhost:3000/yonetim"
  elif curl -fs http://localhost:3000/api/health >/dev/null 2>&1; then
    echo "UYARI: 3000 adresinde başka bir sürüm çalışıyor. Mac'i yeniden başlatın ya da 'PiXeL FIELD Güncelle'yi tekrar çalıştırın."
  else
    echo "Sunucu başlamadı. Hata kaydı: $HOME_DIR/logs/hata.log"; tail -n 20 "$HOME_DIR/logs/hata.log" 2>/dev/null || true
  fi
elif [ -z "${PIXEL_NO_START:-}" ]; then
  say "Uygulama başlatılıyor"
  rm -rf "$TMP"; exec "$DESK/PiXeL FIELD Başlat.command"
fi
}
main "$@"
