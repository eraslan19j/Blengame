#!/usr/bin/env bash
# Blender 5.3.0 kurulumu (Linux / macOS)
# Kullanim: bash tools/install_blender.sh [--dir <hedef>] [--force]
# Ortam degiskenleri: BLENDER_VERSION, BLENDER_URL (ozel URL override)
set -euo pipefail

BLENDER_VERSION="${BLENDER_VERSION:-5.3.0}"
INSTALL_DIR="${HOME}/.local/blender-${BLENDER_VERSION}"
FORCE=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dir) INSTALL_DIR="$2"; shift 2 ;;
    --force) FORCE=1; shift ;;
    *) echo "Bilinmeyen arguman: $1" >&2; exit 1 ;;
  esac
done

OS="$(uname -s)"
ARCH="$(uname -m)"

case "$OS" in
  Linux)
    case "$ARCH" in
      x86_64|amd64) FILE="blender-${BLENDER_VERSION}-linux-x64.tar.xz" ;;
      *) echo "Desteklenmeyen Linux mimarisi: $ARCH (sadece x86_64)" >&2; exit 1 ;;
    esac
    ;;
  Darwin)
    case "$ARCH" in
      arm64) FILE="blender-${BLENDER_VERSION}-macos-arm64.dmg" ;;
      x86_64) FILE="blender-${BLENDER_VERSION}-macos-x64.dmg" ;;
      *) echo "Desteklenmeyen macOS mimarisi: $ARCH" >&2; exit 1 ;;
    esac
    ;;
  *) echo "Bu script Linux/macOS icindir. Windows icin tools/install_blender.ps1 kullan." >&2; exit 1 ;;
esac

BASE_URL="https://download.blender.org/release/Blender${BLENDER_VERSION%.*}"
URL="${BLENDER_URL:-${BASE_URL}/${FILE}}"
MIRRORS=(
  "$URL"
  "https://mirrors.ocf.berkeley.edu/blender/release/Blender${BLENDER_VERSION%.*}/${FILE}"
  "https://ftp.nluug.nl/pub/graphics/blender/release/Blender${BLENDER_VERSION%.*}/${FILE}"
)

echo "== Blender ${BLENDER_VERSION} kurulumu =="
echo "OS: $OS  ARCH: $ARCH"
echo "Hedef: $INSTALL_DIR"
echo "URL: $URL"

if [[ -x "${INSTALL_DIR}/blender" || -x "${INSTALL_DIR}/Blender.app/Contents/MacOS/Blender" ]]; then
  echo "Blender zaten kurulu gorunuyor: $INSTALL_DIR"
  [[ "$FORCE" -eq 1 ]] || { echo "Uzerine yazmak icin --force kullan."; exit 0; }
fi

TMPDIR_DL="$(mktemp -d)"
trap 'rm -rf "$TMPDIR_DL"' EXIT
DL_FILE="${TMPDIR_DL}/${FILE}"

echo "Indiriliyor..."
DOWNLOADED=0
for u in "${MIRRORS[@]}"; do
  echo " -> $u"
  if curl -fL --retry 3 -o "$DL_FILE" "$u"; then DOWNLOADED=1; break; fi
done
if [[ "$DOWNLOADED" -ne 1 ]]; then
  echo "HATA: Blender indirilemedi. Internet baglantini ve URL'yi kontrol et." >&2
  echo "Manuel indirme: https://download.blender.org/release/Blender${BLENDER_VERSION%.*}/" >&2
  exit 1
fi

# Checksum dogrulama (dosya varsa; Blender .sha256 yayinlar, yoksa uyari ile devam)
if curl -fsSL -o "${DL_FILE}.sha256" "${URL}.sha256" 2>/dev/null; then
  echo "Checksum dogrulaniyor..."
  (cd "$TMPDIR_DL" && sha256sum -c "${FILE}.sha256") || { echo "HATA: checksum uyusmadi!" >&2; exit 1; }
else
  echo "UYARI: checksum dosyasi bulunamadi, dogrulama atlandi."
fi

mkdir -p "$INSTALL_DIR"
if [[ "$FILE" == *.tar.xz ]]; then
  echo "Aciliyor..."
  tar -xJf "$DL_FILE" -C "$INSTALL_DIR" --strip-components=1
elif [[ "$FILE" == *.dmg ]]; then
  echo "DMG mount ediliyor..."
  MOUNT="$(mktemp -d)"
  hdiutil attach "$DL_FILE" -mountpoint "$MOUNT" -nobrowse -readonly >/dev/null
  cp -R "$MOUNT/Blender.app" "$INSTALL_DIR/"
  hdiutil detach "$MOUNT" >/dev/null 2>&1 || true
  rmdir "$MOUNT" 2>/dev/null || true
else
  echo "HATA: bilinmeyen dosya formati: $FILE" >&2; exit 1
fi

# Calistirilabilir kontrolu
if [[ "$OS" == "Linux" ]]; then
  BIN="${INSTALL_DIR}/blender"
  chmod +x "$BIN" || true
  # Linux bagimliliklari (varsa apt ile kur; yoksa atla)
  if command -v apt-get >/dev/null 2>&1 && [[ "$(id -u)" -eq 0 ]]; then
    apt-get update -qq && apt-get install -y -qq libxi6 libxrender1 libgl1 libxxf86vm1 libxfixes3 libxkbcommon0 || true
  fi
else
  BIN="${INSTALL_DIR}/Blender.app/Contents/MacOS/Blender"
fi

echo "Dogrulama: $BIN --version"
"$BIN" --version || { echo "HATA: Blender calismadi." >&2; exit 1; }

# PATH icin symlink (kullanicinin ~/.local/bin'i PATH'te olmali)
mkdir -p "${HOME}/.local/bin"
ln -sf "$BIN" "${HOME}/.local/bin/blender"
echo "Tamam. Kullanim: blender --version"
echo "Eger 'blender: command not found' dersen: export PATH=\"\$HOME/.local/bin:\$PATH\""
