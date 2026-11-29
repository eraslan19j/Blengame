extends Node3D
## Luks GT arac kontrolu (CarX Street tarzi):
## - Klavye + dokunmatik butonlar (HUD'dan beslenir)
## - Hareketli tekerlekler: donus (hiza) + on direksiyon acisi
## - Kamera modlari: yakin/uzak/kaput/ust (C veya HUD butonu)
## - Boost (Shift), el freni/drift (Space), reset (R)
## Godot 4.7 GDScript. Arac ileri = -Z (Godot standardi).

const MAX_SPEED := 22.0
const BOOST_SPEED := 32.0
const ACCEL := 14.0
const BRAKE := 24.0
const TURN_SPEED := 1.9
const MAX_STEER := 0.55  # radyan, on tekerlek max aci
const WHEEL_RADIUS := 0.36
const GRAVITY := 20.0

var speed: float = 0.0
var velocity_y: float = 0.0
var drifting: bool = false
var steer_angle: float = 0.0
var horizontal_velocity := Vector3.ZERO
var camera_mode: int = 0  # 0 yakin, 1 uzak, 2 kaput, 3 ust
var steer_sensitivity: float = 1.0

# HUD dokunmatik girdileri (hud.gd tarafindan yazilir)
var touch_gas: bool = false
var touch_brake: bool = false
var touch_left: bool = false
var touch_right: bool = false
var touch_handbrake: bool = false
var touch_boost: bool = false

@onready var wheel_fl_pivot: Node3D = $WheelFL_Pivot
@onready var wheel_fr_pivot: Node3D = $WheelFR_Pivot
@onready var wheel_fl_spin: Node3D = $WheelFL_Pivot/Spinner
@onready var wheel_fr_spin: Node3D = $WheelFR_Pivot/Spinner
@onready var wheel_rl_spin: Node3D = $WheelRL_Pivot/Spinner
@onready var wheel_rr_spin: Node3D = $WheelRR_Pivot/Spinner
@onready var drift_smoke: GPUParticles3D = $VFX/DriftSmoke
@onready var speed_lines: GPUParticles3D = $VFX/SpeedLines

func _ready() -> void:
	drift_smoke.emitting = false
	speed_lines.emitting = false

func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		pass
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode == KEY_C:
			cycle_camera()
		elif event.keycode == KEY_R:
			reset_car()

func cycle_camera() -> void:
	camera_mode = (camera_mode + 1) % 4
	var rig := get_node_or_null("CameraRig")
	if rig and rig.has_method("set_mode"):
		rig.set_mode(camera_mode)

func reset_car() -> void:
	speed = 0.0
	velocity_y = 0.0
	horizontal_velocity = Vector3.ZERO
	steer_angle = 0.0
	global_position = Vector3(0, 0, 0)
	rotation = Vector3.ZERO

func _physics_process(delta: float) -> void:
	# --- Girdi: klavye + dokunmatik ---
	var gas := Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP) or touch_gas
	var brake := Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN) or touch_brake
	var left := Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT) or touch_left
	var right := Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT) or touch_right
	var boosting := Input.is_key_pressed(KEY_SHIFT) or touch_boost
	var handbrake := Input.is_key_pressed(KEY_SPACE) or touch_handbrake

	var throttle := (1.0 if gas else 0.0) - (1.0 if brake else 0.0)
	var steer := (1.0 if left else 0.0) - (1.0 if right else 0.0)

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

	# --- Direksiyon: govde + on tekerlek acisi ---
	var speed_factor := clampf(absf(speed) / MAX_SPEED, 0.0, 1.0)
	var turn := TURN_SPEED * (1.6 if drifting else 1.0) * steer_sensitivity
	rotation.y += steer * turn * delta * speed_factor * signf(speed if speed != 0.0 else 1.0)
	steer_angle = lerpf(steer_angle, steer * MAX_STEER * clampf(steer_sensitivity, 0.3, 2.0), 1.0 - exp(-10.0 * delta))
	wheel_fl_pivot.rotation.y = steer_angle
	wheel_fr_pivot.rotation.y = steer_angle

	# --- Tekerlek donusu (hiz / yaricap) ---
	var spin := speed * delta / WHEEL_RADIUS
	wheel_fl_spin.rotation.x += spin
	wheel_fr_spin.rotation.x += spin
	wheel_rl_spin.rotation.x += spin
	wheel_rr_spin.rotation.x += spin

	# --- Ileri hareket + yer cekimi ---
	var forward := -global_transform.basis.z
	var target_velocity := forward * speed
	# Handbrake reduces lateral grip: the body turns faster than its travel direction.
	var grip := 2.0 if drifting else 12.0
	horizontal_velocity = horizontal_velocity.lerp(target_velocity, 1.0 - exp(-grip * delta))
	global_position += horizontal_velocity * delta
	if global_position.y > 0.01:
		velocity_y -= GRAVITY * delta
		global_position.y = maxf(global_position.y + velocity_y * delta, 0.0)
	else:
		velocity_y = 0.0
		global_position.y = 0.0

	_update_vfx(boosting)

func _update_vfx(boosting: bool) -> void:
	drift_smoke.emitting = drifting
	speed_lines.emitting = boosting and absf(speed) > MAX_SPEED * 0.7
	if speed_lines.emitting:
		speed_lines.amount_ratio = clampf(absf(speed) / BOOST_SPEED, 0.3, 1.0)

func get_speed_kmh() -> float:
	return absf(speed) * 3.6
