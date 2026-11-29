extends Node3D
## Kamera rigi: 4 mod (yakin takip, uzak takip, kaput, ust).
## CarX Street tarzi: yumusak takip (lerp), hizla hafif FOV artisi.

const MODES := [
	{"offset": Vector3(0, 2.5, 6.0), "look": Vector3(0, 1.0, -2.0), "fov": 60.0},
	{"offset": Vector3(0, 4.0, 10.0), "look": Vector3(0, 1.0, -2.0), "fov": 55.0},
	{"offset": Vector3(0, 1.25, -1.2), "look": Vector3(0, 1.0, -10.0), "fov": 70.0},
	{"offset": Vector3(0, 12.0, 0.5), "look": Vector3(0, 0.0, 0.0), "fov": 50.0},
]

var mode: int = 0
var follow_speed: float = 6.0

@onready var camera: Camera3D = $Camera3D

func set_mode(m: int) -> void:
	mode = clampi(m, 0, MODES.size() - 1)

func _process(delta: float) -> void:
	if camera == null:
		return
	var car := get_parent()
	if car == null:
		return
	var cfg: Dictionary = MODES[mode]
	var target_pos: Vector3 = car.global_transform * (cfg["offset"] as Vector3)
	var target_look: Vector3 = car.global_transform * (cfg["look"] as Vector3)
	camera.global_position = camera.global_position.lerp(target_pos, follow_speed * delta)
	camera.look_at(target_look, Vector3.UP)
	# Hizla FOV: boost'ta genisler
	var speed_factor := 0.0
	if car.has_method("get_speed_kmh"):
		speed_factor = clampf(car.get_speed_kmh() / 120.0, 0.0, 1.0)
	camera.fov = lerpf(camera.fov, (cfg["fov"] as float) + speed_factor * 8.0, 3.0 * delta)
