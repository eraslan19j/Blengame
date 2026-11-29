#!/usr/bin/env bash
# Tek komutla her seyi kur: Blender 5.3.0 + Godot 4.7.2 + dogrulama
# Kullanim: bash tools/install_all.sh [--templates]
set -euo pipefail
cd "$(dirname "$0")/.."

EXTRA=()
if [[ "${1:-}" == "--templates" ]]; then EXTRA=(--templates); fi

echo "=========================================="
echo " Blengame - Tum araclar kuruluyor"
echo " Blender 5.3.0 + Godot 4.7.2-stable"
echo "=========================================="

bash tools/install_blender.sh
bash tools/install_godot.sh "${EXTRA[@]}"
bash tools/verify_install.sh

echo ""
echo "Kurulum bitti. Sonraki adimlar:"
echo "  1) bash tools/export_assets.sh   # Blender -> Godot asset uretimi"
echo "  2) godot --path game             # Oyunu ac"
echo "  Detay: docs/KURULUM.md"
