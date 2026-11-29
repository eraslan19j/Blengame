# Tek komutla her seyi kur (Windows): Blender 5.3.0 + Godot 4.7.2
# Kullanim: powershell -ExecutionPolicy Bypass -File tools\install_all.ps1
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root
& "$Root\tools\install_blender.ps1"
& "$Root\tools\install_godot.ps1"
Write-Host ""
Write-Host "Kurulum bitti. Sonraki adim: godot --path game"
