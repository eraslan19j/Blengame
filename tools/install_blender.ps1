# Blender 5.3.0 kurulumu (Windows PowerShell)
# Kullanim: powershell -ExecutionPolicy Bypass -File tools\install_blender.ps1
$ErrorActionPreference = "Stop"
$BlenderVersion = if ($env:BLENDER_VERSION) { $env:BLENDER_VERSION } else { "5.3.0" }
$InstallDir = "$env:LOCALAPPDATA\Blender\blender-$BlenderVersion"
$File = "blender-$BlenderVersion-windows-x64.zip"
$Url = "https://download.blender.org/release/Blender$($BlenderVersion.Split('.')[0]).$($BlenderVersion.Split('.')[1])/$File"

Write-Host "== Blender $BlenderVersion kurulumu =="
Write-Host "Hedef: $InstallDir"
Write-Host "URL: $Url"

$Tmp = Join-Path $env:TEMP "blender-dl"
New-Item -ItemType Directory -Force -Path $Tmp | Out-Null
$Zip = Join-Path $Tmp $File
Invoke-WebRequest -Uri $Url -OutFile $Zip

New-Item -ItemType Directory -Force -Path $InstallDir | Out-Null
Expand-Archive -Path $Zip -DestinationPath $InstallDir -Force

$Bin = Join-Path $InstallDir "blender.exe"
if (-not (Test-Path $Bin)) {
  $Bin = (Get-ChildItem -Path $InstallDir -Recurse -Filter "blender.exe" | Select-Object -First 1).FullName
}
& $Bin --version
Write-Host "Tamam. Binary: $Bin"
Write-Host "PATH'e ekle: $env:Path += ';$([System.IO.Path]::GetDirectoryName($Bin))'"
