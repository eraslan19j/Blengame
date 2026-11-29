#!/usr/bin/env bash
# VFX kurulumu/dogrulamasi (Blender + Godot yerlesik VFX, ek binary gerekmez)
# Kullanim: bash tools/install_vfx.sh
# Bu script: Blender/Godot varligini kontrol eder, VFX scriptlerini derler,
# Python bagimliliklarini kurar (numpy Blender icinde yerlesik, host icin pip).
set -euo pipefail
cd "$(dirname "$0")/.."

echo "== VFX kurulumu =="
echo "Blender VFX: parcaciklar, hacimsel duman, compositor glare, motion blur (yerlesik)"
echo "Godot VFX: GPUParticles3D (drift/speed), speed_lines shader, kamera sarsintisi (yerlesik)"

FAIL=0

# 1) Blender kontrolu
if command -v blender >/dev/null 2>&1; then
  echo "OK: blender bulundu: $(blender --version 2>&1 | head -n1)"
else
  echo "UYARI: blender bulunamadi - once: bash tools/install_blender.sh"
  FAIL=1
fi

# 2) Godot kontrolu
if command -v godot >/dev/null 2>&1; then
  echo "OK: godot bulundu: $(godot --version 2>&1 | head -n1)"
else
  echo "UYARI: godot bulunamadi - once: bash tools/install_godot.sh"
  FAIL=1
fi

# 3) VFX Python scriptleri derleme kontrolu
echo "VFX scriptleri derleniyor..."
python3 -m py_compile blender/scripts/vfx_setup.py blender/scripts/luxury_car.py \
  && echo "OK: VFX Python scriptleri gecerli" || { echo "HATA: VFX script derleme basarisiz"; FAIL=1; }

# 4) Host Python bagimliliklari (opsiyonel, pipeline araclari icin)
if command -v pip3 >/dev/null 2>&1; then
  echo "Python bagimliliklari kuruluyor (opsiyonel)..."
  pip3 install -q --break-system-packages -r requirements.txt 2>/dev/null \
    && echo "OK: requirements kuruldu" \
    || echo "UYARI: pip kurulumu atlandi (ag yoksa normal)"
fi

# 5) Godot VFX dosyalari kontrolu
for f in game/scripts/car_controller.gd game/scripts/vfx_manager.gd \
         game/shaders/speed_lines.gdshader game/scenes/car.tscn; do
  if [[ -f "$f" ]]; then echo "OK: $f"; else echo "HATA: eksik $f"; FAIL=1; fi
done

echo ""
if [[ "$FAIL" -eq 0 ]]; then
  echo "VFX TAMAM: Blender + Godot VFX hazir."
  echo "Kullanim:"
  echo "  blender --background --python blender/scripts/luxury_car.py --python blender/scripts/vfx_setup.py -- --render --samples 128"
  echo "  godot --path game  # car.tscn sahnesinde drift/boost VFX'leri calisir"
else
  echo "VFX EKSIK: yukaridaki uyarilari duzelt (Blender/Godot kur)."
  exit 1
fi
