#!/usr/bin/env bash
# Kurulum dogrulama: Blender + Godot surum ve headless smoke test
# Kullanim: bash tools/verify_install.sh
set -uo pipefail

FAIL=0
BLENDER_BIN="${BLENDER_BIN:-blender}"
GODOT_BIN="${GODOT_BIN:-godot}"

echo "== Blender =="
if command -v "$BLENDER_BIN" >/dev/null 2>&1; then
  "$BLENDER_BIN" --version 2>&1 | head -n 3
  "$BLENDER_BIN" --version 2>&1 | grep -q "5.3.0" && echo "OK: Blender 5.3.0" || { echo "UYARI: Blender surumu 5.3.0 degil"; }
else
  echo "HATA: blender bulunamadi (PATH'e ekle veya tools/install_blender.sh calistir)"; FAIL=1
fi

echo ""
echo "== Godot =="
if command -v "$GODOT_BIN" >/dev/null 2>&1; then
  "$GODOT_BIN" --version 2>&1 | head -n 3
  "$GODOT_BIN" --version 2>&1 | grep -q "4.7.2" && echo "OK: Godot 4.7.2" || { echo "UYARI: Godot surumu 4.7.2 degil"; }
else
  echo "HATA: godot bulunamadi (PATH'e ekle veya tools/install_godot.sh calistir)"; FAIL=1
fi

echo ""
echo "== Proje kontrolu =="
if [[ -f game/project.godot ]]; then
  echo "OK: game/project.godot mevcut"
  if command -v "$GODOT_BIN" >/dev/null 2>&1; then
    echo "Godot proje import testi (headless)..."
    "$GODOT_BIN" --headless --path game --import 2>&1 | tail -n 5 || true
  fi
else
  echo "HATA: game/project.godot yok"; FAIL=1
fi

echo ""
if [[ "$FAIL" -eq 0 ]]; then echo "DOGRULAMA TAMAM: tum araclar hazir."; else echo "DOGRULAMA BASARISIZ: yukaridaki hatalari duzelt."; exit 1; fi
