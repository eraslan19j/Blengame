extends Node3D
## Luks GT arac kontrolu: WASD surus, Shift boost, Space el freni (drift).
## VFX: drift dumanı + hız çizgileri + far ışıkları otomatik yönetilir.
## Godot 4.7 GDScript.

const MAX_SPEED := 18.0
const BOOST_SPEED := 28.0
const ACCEL := 12.0
const BRAKE := 20.0
const TURN_SPEED := 1.8
const GRAVITY := 20.0

var speed: float = 0.0
var velocity_y: float = 0.0
var drifting: bool = false

@onready var drift_smoke: GPUParticles3D = $VFX/DriftSmoke
@onready var speed_lines: GPUParticles3D = $VFX/SpeedLines
@onready var headlights: Array[SpotLight3D] = [$HeadlightL, $HeadlightR]

func _ready() -> void:
	drift_smoke.emitting = false
	speed_lines.emitting = false

func _physics_process(delta: float) -> void:
	var throttle := Input.get_axis("ui_down", "ui_up")  # W ileri, S geri
	var steer := Input.get_axis("ui_left", "ui_right")
	var boosting := Input.is_key_pressed(KEY_SHIFT)
	var handbrake := Input.is_key_pressed(KEY_SPACE)

	drifting = handbrake and absf(speed) > 4.0

	var target_max := BOOST_SPEED if boosting else MAX_SPEED
	if throttle > 0.0:
		speed = minf(speed + ACCEL * throttle * delta, target_max)
	elif throttle < 0.0:
		speed = maxf(speed - BRAKE * -throttle * delta, -MAX_SPEED * 0.4)
	else:
		speed = move_toward(speed, 0.0, 6.0 * delta)

	if handbrake:
		speed = move_toward(speed, 0.0, 14.0 * delta)

	# Direksiyon (hizla orantili, drift'te daha keskin)
	var turn := TURN_SPEED * (1.6 if drifting else 1.0)
	rotation.y -= steer * turn * delta * clampf(absf(speed) / MAX_SPEED, 0.0, 1.0) * signf(speed if speed != 0.0 else 1.0)

	# Ileri hareket + yer cekimi
	var forward := -global_transform.basis.z
	global_position += forward * speed * delta
	if not is_on_floor():
		velocity_y -= GRAVITY * delta
		global_position.y = maxf(global_position.y + velocity_y * delta, 0.0)
	else:
		velocity_y = 0.0
		global_position.y = 0.0

	_update_vfx(boosting)

func _update_vfx(boosting: bool) -> void:
	drift_smoke.emitting = drifting
	speed_lines.emitting = boosting and absf(speed) > MAX_SPEED * 0.7
	# Hiz arttikca hiz cizgisi yogunlugu
	if speed_lines.emitting:
		speed_lines.amount_ratio = clampf(absf(speed) / BOOST_SPEED, 0.3, 1.0)

func is_on_floor() -> bool:
	return global_position.y <= 0.01
