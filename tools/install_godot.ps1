# Godot 4.7.2-stable kurulumu (Windows PowerShell)
# Kullanim: powershell -ExecutionPolicy Bypass -File tools\install_godot.ps1 [-Templates]
param([switch]$Templates)
$ErrorActionPreference = "Stop"
$GodotTag = if ($env:GODOT_TAG) { $env:GODOT_TAG } else { "4.7.2-stable" }
$InstallDir = "$env:LOCALAPPDATA\Godot\godot-$GodotTag"
$File = "Godot_v${GodotTag}_win64.exe.zip"
$Url = "https://github.com/godotengine/godot/releases/download/$GodotTag/$File"

Write-Host "== Godot $GodotTag kurulumu =="
Write-Host "Hedef: $InstallDir"
Write-Host "URL: $Url"

$Tmp = Join-Path $env:TEMP "godot-dl"
New-Item -ItemType Directory -Force -Path $Tmp | Out-Null
$Zip = Join-Path $Tmp $File
Invoke-WebRequest -Uri $Url -OutFile $Zip

New-Item -ItemType Directory -Force -Path $InstallDir | Out-Null
Expand-Archive -Path $Zip -DestinationPath $InstallDir -Force

$Bin = (Get-ChildItem -Path $InstallDir -Recurse -Filter "Godot*.exe" | Select-Object -First 1).FullName
& $Bin --version
Write-Host "Tamam. Binary: $Bin"

if ($Templates) {
  $TplFile = "Godot_v${GodotTag}_export_templates.tpz"
  $TplUrl = "https://github.com/godotengine/godot/releases/download/$GodotTag/$TplFile"
  $TplZip = Join-Path $Tmp $TplFile
  Invoke-WebRequest -Uri $TplUrl -OutFile $TplZip
  $TplDir = "$env:APPDATA\Godot\export_templates\$GodotTag"
  New-Item -ItemType Directory -Force -Path $TplDir | Out-Null
  Expand-Archive -Path $TplZip -DestinationPath $TplDir -Force
  Write-Host "Template'ler: $TplDir"
}
