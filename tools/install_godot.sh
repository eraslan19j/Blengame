#!/usr/bin/env bash
# Godot 4.7.2-stable kurulumu (Linux / macOS) + export template'leri (opsiyonel)
# Kullanim: bash tools/install_godot.sh [--dir <hedef>] [--templates] [--force]
# Ortam degiskenleri: GODOT_VERSION (or: 4.7.2), GODOT_TAG (or: 4.7.2-stable)
set -euo pipefail

GODOT_VERSION="${GODOT_VERSION:-4.7.2}"
GODOT_TAG="${GODOT_TAG:-${GODOT_VERSION}-stable}"
INSTALL_DIR="${HOME}/.local/godot-${GODOT_TAG}"
INSTALL_TEMPLATES=0
FORCE=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dir) INSTALL_DIR="$2"; shift 2 ;;
    --templates) INSTALL_TEMPLATES=1; shift ;;
    --force) FORCE=1; shift ;;
    *) echo "Bilinmeyen arguman: $1" >&2; exit 1 ;;
  esac
done

OS="$(uname -s)"
ARCH="$(uname -m)"
BASE="https://github.com/godotengine/godot/releases/download/${GODOT_TAG}"

case "$OS" in
  Linux)
    case "$ARCH" in
      x86_64|amd64) FILE="Godot_v${GODOT_TAG}_linux.x86_64.zip" ;;
      aarch64|arm64) FILE="Godot_v${GODOT_TAG}_linux.arm64.zip" ;;
      *) echo "Desteklenmeyen Linux mimarisi: $ARCH" >&2; exit 1 ;;
    esac
    ;;
  Darwin)
    FILE="Godot_v${GODOT_TAG}_macos.universal.zip"
    ;;
  *) echo "Bu script Linux/macOS icindir. Windows icin tools/install_godot.ps1 kullan." >&2; exit 1 ;;
esac

URL="${BASE}/${FILE}"
echo "== Godot ${GODOT_TAG} kurulumu =="
echo "OS: $OS  ARCH: $ARCH"
echo "Hedef: $INSTALL_DIR"
echo "URL: $URL"

TMPDIR_DL="$(mktemp -d)"
trap 'rm -rf "$TMPDIR_DL"' EXIT

echo "Indiriliyor..."
curl -fL --retry 3 -o "${TMPDIR_DL}/${FILE}" "$URL" || {
  echo "HATA: Godot indirilemedi." >&2; exit 1;
}

# SHA512 dogrulama (release'te SHA512-SUMS.txt var)
if curl -fsSL -o "${TMPDIR_DL}/SHA512-SUMS.txt" "${BASE}/SHA512-SUMS.txt" 2>/dev/null; then
  echo "Checksum dogrulaniyor..."
  (cd "$TMPDIR_DL" && grep " ${FILE}$" SHA512-SUMS.txt | sha512sum -c -) || {
    echo "HATA: checksum uyusmadi!" >&2; exit 1;
  }
else
  echo "UYARI: SHA512-SUMS.txt alinamadi, dogrulama atlandi."
fi

mkdir -p "$INSTALL_DIR"
echo "Aciliyor..."
if command -v unzip >/dev/null 2>&1; then
  unzip -o "${TMPDIR_DL}/${FILE}" -d "$INSTALL_DIR"
elif command -v python3 >/dev/null 2>&1; then
  python3 -c "import zipfile,sys; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])" "${TMPDIR_DL}/${FILE}" "$INSTALL_DIR"
else
  echo "HATA: unzip veya python3 gerekli." >&2; exit 1
fi

# Binary'yi bul (zip icinde Godot_v..._linux.x86_64 gibi tek dosya olur)
BIN="$(find "$INSTALL_DIR" -maxdepth 2 -type f -name 'Godot*' | head -n 1 || true)"
if [[ -z "$BIN" ]]; then
  echo "HATA: Godot binary'si bulunamadi: $INSTALL_DIR" >&2; ls -R "$INSTALL_DIR"; exit 1
fi
chmod +x "$BIN" || true
# macOS'ta quarantine temizligi
if [[ "$OS" == "Darwin" ]]; then xattr -dr com.apple.quarantine "$BIN" 2>/dev/null || true; fi

echo "Dogrulama: $BIN --version"
"$BIN" --version || { echo "HATA: Godot calismadi." >&2; exit 1; }

mkdir -p "${HOME}/.local/bin"
ln -sf "$BIN" "${HOME}/.local/bin/godot"
echo "Tamam. Kullanim: godot --version"

if [[ "$INSTALL_TEMPLATES" -eq 1 ]]; then
  echo "== Export template'leri kuruluyor =="
  TPL_FILE="Godot_v${GODOT_TAG}_export_templates.tpz"
  curl -fL --retry 3 -o "${TMPDIR_DL}/${TPL_FILE}" "${BASE}/${TPL_FILE}"
  TPL_DIR="${HOME}/.local/share/godot/export_templates/${GODOT_TAG/-/.}"
  mkdir -p "$TPL_DIR"
  python3 - "${TMPDIR_DL}/${TPL_FILE}" "$TPL_DIR" <<'PYCODE'
import pathlib, shutil, sys, zipfile
archive, target = map(pathlib.Path, sys.argv[1:])
with zipfile.ZipFile(archive) as z:
    for info in z.infolist():
        parts = pathlib.PurePosixPath(info.filename).parts
        if len(parts) == 2 and parts[0] == "templates" and not info.is_dir():
            with z.open(info) as source, (target / parts[1]).open("wb") as dest:
                shutil.copyfileobj(source, dest)
for name in ("android_debug.apk", "android_release.apk", "version.txt"):
    if not (target / name).is_file():
        raise SystemExit(f"Eksik export template: {name}")
PYCODE
  echo "Template'ler: $TPL_DIR"
fi
