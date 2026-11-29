# Blengame — 3D Oyun (Blender 5.3.0 + Godot 4.7.2)

Blender ile 3D asset üretip Godot ile oyun yaptığımız repo.
Her şey tek komutla kurulur; PC'n olmasa bile altyapı burada hazır, CI'da doğrulanıyor.

## Hızlı başlangıç
```bash
# 1) Her şeyi kur (Blender 5.3.0 + Godot 4.7.2-stable + VFX)
bash tools/install_all.sh
bash tools/install_vfx.sh

# 2) Blender'dan asset üret (starter + lüks GT aracı, kodla)
bash tools/export_assets.sh

# 3) Oyunu aç
godot --path game
```
Windows: `powershell -ExecutionPolicy Bypass -File tools\install_all.ps1`

## Lüks GT aracı (sadece kodla, fare/klavye yok)
Boat Tail / Spectre tarzı, bmesh loft + Subdivision + Cycles ile üretilen
parametrik lüks coupe. Detay: `docs/VFX.md`
```bash
# .blend + .glb (hızlı)
blender --background --python blender/scripts/luxury_car.py

# Cycles render + VFX (hız çizgileri, toz, kıvılcım, glare, motion blur)
blender --background --python blender/scripts/luxury_car.py \
  --python blender/scripts/vfx_setup.py -- --render --samples 128
```

## Sürümler (doğrulanmış, 2026-11-29)
- **Blender 5.3.0** — `v5.3.0` etiketi doğrulandı
- **Godot 4.7.2-stable** — GitHub latest release doğrulandı
- Detay: `versions.json` · Kurulum: `docs/KURULUM.md`

## Repo yapısı
```
tools/            Kurulum + doğrulama scriptleri (sh + ps1)
blender/scripts/  Headless Blender Python (asset üretimi, glTF export)
blender/assets/   .blend kaynakları (.glb üretilir, commit'lenmez)
game/             Godot 4.7 projesi (sahne, script, asset)
game/scripts/     GDScript oyun mantığı
docs/             Kurulum / pipeline / diller (Türkçe)
tests/            Binary'siz altyapı testleri (pytest)
.github/workflows/ CI: script kontrolü + gerçek Blender/Godot doğrulaması
```

## Kontroller
WASD / ok tuşları: hareket · Space: zıplama (oyuncu) / el freni-drift (araç) ·
Shift: boost (araç) · Coin'e değ: puan

## Not
Sandbox ortamında binary indirme engelli olduğundan Blender/Godot binary'leri
burada çalıştırılamadı; sürümler API/git ile doğrulandı, gerçek kurulum+test
CI'da yapılıyor. Kendi makinede `install_all.sh` ile tek komutta kurulur.
