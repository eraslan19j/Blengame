#!/usr/bin/env bash
# Blender headless ile starter asset'leri uret -> game/assets altina .glb olarak koy
# Kullanim: bash tools/export_assets.sh
set -euo pipefail
cd "$(dirname "$0")/.."

BLENDER_BIN="${BLENDER_BIN:-blender}"
if ! command -v "$BLENDER_BIN" >/dev/null 2>&1; then
  echo "HATA: blender bulunamadi. Once: bash tools/install_blender.sh" >&2; exit 1
fi

mkdir -p blender/assets game/assets
echo "Blender headless asset uretimi (starter)..."
"$BLENDER_BIN" --background --python blender/scripts/make_starter_assets.py

echo "Luks GT araci uretiliyor (kodla, bpy)..."
"$BLENDER_BIN" --background --python blender/scripts/luxury_car.py

echo "Cikti kontrolu:"
ls -lh blender/assets/ game/assets/ 2>/dev/null || true
echo "Tamam. Godot'ta game/assets altindaki .glb dosyalari kullanilabilir."
