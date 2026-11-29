extends Node
## Global VFX yoneticisi: kamera sarsintisi, hiz efektleri, parcacik yogunlugu.
## Kullanim: ana sahneye ekle, car_controller ile bagla (opsiyonel).

var trauma: float = 0.0  # kamera sarsinti miktari (0..1)

func add_shake(amount: float) -> void:
	trauma = clampf(trauma + amount, 0.0, 1.0)

func _process(delta: float) -> void:
	trauma = maxf(trauma - delta * 1.5, 0.0)
	# Kamera sarsintisi burada uygulanir (ornek):
	# var cam := get_viewport().get_camera_3d()
	# if cam:
	# 	cam.h_offset = randf_range(-trauma, trauma) * 0.05
	# 	cam.v_offset = randf_range(-trauma, trauma) * 0.05
