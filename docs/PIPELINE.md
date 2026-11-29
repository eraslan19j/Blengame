# Blender → Godot Pipeline

```
.blend (Blender 5.3.0)
   │  blender --background --python blender/scripts/*.py
   ▼
.glb (glTF 2.0, Y-up)
   │  game/assets/ altına kopyalanır
   ▼
Godot 4.7.2 import (.import dosyaları otomatik oluşur)
   ▼
Sahneye sürükle-bırak ile kullan
```

## Komutlar
```bash
# Starter asset'ler (player/platform/coin)
bash tools/export_assets.sh

# Tek .blend dosyasını export et
blender --background blender/assets/karakter.blend \
  --python blender/scripts/export_gltf.py -- game/assets/karakter.glb

# Sürüm kontrolü
blender --background --python blender/scripts/check_blender.py
```

## Kurallar
- Ölçek: 1 Blender birimi = 1 metre. Godot'ta `export_yup=True` kullanılır.
- Materyaller: Principled BSDF → Godot StandardMaterial3D otomatik dönüşür.
- Büyük asset'ler Git LFS ile takip edilir (bkz. `.gitattributes`).
- `.glb` dosyaları `.gitignore`'da — kaynak `.blend` + script commit'lenir, `.glb` CI/yerelde üretilir.
