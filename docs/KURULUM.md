# Kurulum (Türkçe)

## Sürümler (doğrulanmış — 2026-11-29)

| Araç | Sürüm | Kaynak |
|---|---|---|
| Blender | **5.3.0** (`v5.3.0`) | `git ls-remote --tags https://github.com/blender/blender.git v5.3.0` → `02f0899…` |
| Godot | **4.7.2-stable** | `GET api.github.com/repos/godotengine/godot/releases/latest` → `4.7.2-stable` (2026-08-18) |
| Python | 3.11+ | Blender iç Python + pipeline |
| GDScript | Godot 4.7 | `game/scripts/*.gd` |

Detay: `versions.json`

## Tek komutla kurulum

### Linux / macOS
```bash
bash tools/install_all.sh            # Blender + Godot
bash tools/install_all.sh --templates # + export template'leri (oyun dışa aktarımı için)
bash tools/verify_install.sh          # sürüm + headless doğrulama
```

### Windows (PowerShell)
```powershell
powershell -ExecutionPolicy Bypass -File tools\install_all.ps1
```

Scriptler ne yapar?
- Blender 5.3.0'ı `~/.local/blender-5.3.0` (Linux) / `%LOCALAPPDATA%\Blender` (Windows) altına indirir, checksum doğrular, `blender` komutunu PATH'e ekler.
- Godot 4.7.2-stable'ı `~/.local/godot-4.7.2-stable` altına indirir, SHA512 doğrular, `godot` komutunu PATH'e ekler.
- `verify_install.sh` her ikisini de `--version` ile ve Godot projesiyle headless test eder.

## Oyunu çalıştırma
```bash
bash tools/export_assets.sh   # Blender -> .glb asset üretimi (ilk sefer)
godot --path game             # Editörde aç
godot --path game --headless --import  # Headless import testi
```

Kontroller: WASD / ok tuşları hareket, Space zıplama.

## Sandbox notu (önemli)
Bu repo, internet kısıtlı bir sandbox'ta hazırlandı: `download.blender.org` ve
`objects.githubusercontent.com` (GitHub release yönlendirmesi) bu ortamda engelli,
bu yüzden binary'ler **burada çalıştırılamadı**. Bunun yerine:
- Sürümler GitHub API + `git ls-remote` ile doğrulandı (yukarıda).
- Kurulum scriptleri CI'da (`.github/workflows/ci.yml`) gerçek binary'lerle test ediliyor.
- Kendi PC'inde tek komutla (`install_all.sh`) her şey kurulur.

## Sorun giderme
- `blender: command not found` → `export PATH="$HOME/.local/bin:$PATH"`
- Checksum hatası → dosyayı sil, scripti tekrar çalıştır (bozuk indirme).
- Godot "project.godot not found" → `--path game` ile çalıştır.
