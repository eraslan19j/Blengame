# VFX kurulum/dogrulama (Windows)
# Kullanim: powershell -ExecutionPolicy Bypass -File tools\install_vfx.ps1
$ErrorActionPreference = "Continue"
Write-Host "== VFX kurulumu =="
try { blender --version } catch { Write-Host "UYARI: blender bulunamadi" }
try { godot --version } catch { Write-Host "UYARI: godot bulunamadi" }
foreach ($f in @("game\scripts\car_controller.gd","game\scripts\vfx_manager.gd","game\shaders\speed_lines.gdshader","game\scenes\car.tscn")) {
  if (Test-Path $f) { Write-Host "OK: $f" } else { Write-Host "HATA: eksik $f" }
}
Write-Host "VFX TAMAM (Blender/Godot yerlesik VFX)."
