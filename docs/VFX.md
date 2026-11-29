# VFX Kurulumu ve Kullanımı

## Ne var?
| Efekt | Nerede | Nasıl çalışır |
|---|---|---|
| Hız çizgileri (Speed Lines) | Blender + Godot | Blender: emisyon parçacıklar · Godot: `GPUParticles3D` + `speed_lines.gdshader` |
| Toz / duman (Dust/Smoke) | Blender + Godot | Blender: hacimsel (Volume Scatter) parçacıklar · Godot: drift dumanı |
| Kıvılcım (Sparks) | Blender | Kısa ömürlü sıcak parçacıklar |
| Işık parıltısı (Glare) | Blender | Compositor `Glare` düğümü (Cycles sonrası) |
| Motion blur | Blender | Cycles `use_motion_blur` |
| Far ışıkları | Godot | `car.tscn` içinde 2× `SpotLight3D` |
| Kamera sarsıntısı | Godot | `vfx_manager.gd` (`trauma` sistemi) |

Ek binary indirmeye gerek yok — Blender ve Godot VFX'i yerleşik içerir.
Kurulum/doğrulama: `bash tools/install_vfx.sh`

## Blender'da VFX'li render
```bash
blender --background \
  --python blender/scripts/luxury_car.py \
  --python blender/scripts/vfx_setup.py \
  -- --render --samples 128 --render-output //render_/luxury_gt_
```
Sadece VFX (hazır .blend varsa):
```bash
blender --background blender/assets/luxury_gt.blend \
  --python blender/scripts/vfx_setup.py
```

## Godot'ta VFX
- `game/scenes/car.tscn` aç: drift (Space) → duman, boost (Shift) → hız çizgileri.
- `game/scripts/car_controller.gd` hız/drift durumuna göre parçacıkları açar/kapar.
- `game/shaders/speed_lines.gdshader`: ekran üstü radyal hız çizgileri (`intensity` uniformu).
- `game/scripts/vfx_manager.gd`: kamera sarsıntısı (`add_shake()`).

## Lüks GT aracı (kodla modelleme)
```bash
# Sadece .blend + .glb (hızlı)
blender --background --python blender/scripts/luxury_car.py

# Cycles render ile
blender --background --python blender/scripts/luxury_car.py -- \
  --render --samples 128 --render-output //render_/luxury_gt_
```
Çıktılar: `blender/assets/luxury_gt.blend`, `blender/assets/luxury_gt.glb`,
`game/assets/luxury_gt.glb` (Godot'a otomatik kopyalanır).

Tasarım: Boat Tail / Spectre tarzı uzun, düz, akıcı yüzeyler; bmesh loft +
Subdivision Surface; Pantheon ızgara, çok kollu krom jantlar, ahşap arka güverte,
vernikli metalik boya, cam kanopi, stüdyo 4-nokta ışık. Hepsi `for` döngüleri ve
matematiksel profillerle — fare/klavye sıfır.
