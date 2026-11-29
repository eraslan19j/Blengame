# Diller

| Dil | Nerede | Amaç |
|---|---|---|
| **GDScript** | `game/scripts/*.gd` | Oyun mantığı (varsayılan, Godot 4.7) |
| **Python 3.11+** | `blender/scripts/*.py`, `tools/`, `tests/` | Blender otomasyonu + pipeline + testler |
| **C# (.NET 8)** | opsiyonel | Godot Mono sürümü gerekirse; şu an kapalı |

## GDScript hızlı başlangıç
```gdscript
extends CharacterBody3D

const SPEED := 5.0

func _physics_process(delta: float) -> void:
    var input_dir := Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
    # ... hareket
```

## Python (Blender)
Blender kendi Python'unu taşır (`bpy` modülü). Scriptler headless çalışır:
`blender --background --python blender/scripts/make_starter_assets.py`

## C# açmak istersen
1. Godot Mono sürümünü kur (`install_godot.sh` yerine mono zip).
2. `game/` altında `.csproj` oluştur, scriptleri `.cs`'ye çevir.
3. `.NET 8 SDK` kur. Şu an proje GDScript ile çalışıyor, C# zorunlu değil.
