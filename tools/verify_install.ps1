# Kurulum dogrulama (Windows)
$ErrorActionPreference = "Continue"
Write-Host "== Blender =="
try { blender --version } catch { Write-Host "HATA: blender bulunamadi" }
Write-Host ""
Write-Host "== Godot =="
try { godot --version } catch { Write-Host "HATA: godot bulunamadi" }
Write-Host ""
if (Test-Path "game\project.godot") { Write-Host "OK: game/project.godot mevcut" } else { Write-Host "HATA: game/project.godot yok" }
