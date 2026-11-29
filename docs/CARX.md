# CarX Street Tarzı Sürüş — Kontroller, Kamera, Ayarlar, APK

## Araç
- Lüks GT (kodla üretilen, `blender/scripts/luxury_car.py`): açık kaput + detaylı motor bloğu (emme, turbo, egzoz, radyatör, akü), cam kanopi, deri iç mekan, ahşap güverte.
- Tekerlekler Godot'ta ayrı objeler: hızla dönerler, ön tekerlekler direksiyon açısıyla döner.

## Kontroller
| İş | Klavye | Dokunmatik (HUD) |
|---|---|---|
| Gaz | W / ↑ | GAZ butonu (basılı tut) |
| Fren/Geri | S / ↓ | FREN butonu |
| Sol/Sağ | A-D / ←-→ | ◀ ▶ butonları |
| Boost | Shift | — (hız çizgileri otomatik) |
| El freni (drift) | Space | — |
| Kamera değiştir | C | Kamera butonu |
| Sıfırla | R | Sıfırla butonu |
| Ayarlar | — | Ayarlar butonu |

## Kamera modları (C / Kamera butonu)
0. Yakın takip · 1. Uzak takip · 2. Kaput (hood) · 3. Üstten
Hız arttıkça FOV hafif genişler (hız hissi).

## Ayarlar (Ayarlar butonu)
- Kamera FOV (40–90)
- Direksiyon hassasiyeti (0.3–2.0)
- Ses aç/kapa
Ayarlar `user://settings.cfg` altına kaydedilir.

## APK
- Android preset: `game/export_presets.cfg` (paket `com.blengame.game`, yatay ekran, arm64).
- CI: `.github/workflows/android.yml` — her main push'unda APK üretir, artifact + GitHub Release (prerelease) olarak yayınlar.
- İmza: CI'da debug keystore kullanılır. Play Store için gerçek keystore gerekir (sonra eklenecek).

## Kamera ve sürüş

Boş ekran alanında parmağınızı sürükleyerek kamerayı aracın etrafında 360°
döndürebilirsiniz; masaüstünde boş alanda sol fare tuşuyla sürükleyin. Kamera
modunu değiştirmek bakış açısını sıfırlar. Gaz ve direksiyon aynı anda farklı
parmaklarla kullanılabilir. EL FRENİ ve BOOST butonları mobilde de kullanılabilir.
FOV ayarı kamera modlarına uygulanır.

Tekerlekler Blender'da üretilen jant, lastik ve bijon geometrisini kullanır.
Blender dosyasında dönüş önizlemesi vardır; oyunda dönüş hıza ve yönü direksiyon
girdisine göre gerçek zamanlı hesaplanır. Sürüş, CarX Street'ten esinlenmiş basit
bir arcade prototipidir; aynı fizik motoru veya tam araç simülasyonu değildir.
