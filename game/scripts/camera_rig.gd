extends Node3D
## Orbit around the car by dragging on empty screen space; buttons remain available.

const MODES := [
	{"offset": Vector3(0, 2.5, 6.0), "look": Vector3(0, 1.0, -1.0), "fov": 60.0},
	{"offset": Vector3(0, 4.0, 10.0), "look": Vector3(0, 1.0, -1.0), "fov": 55.0},
	{"offset": Vector3(0, 1.25, -1.2), "look": Vector3(0, 1.1, -10.0), "fov": 70.0},
	{"offset": Vector3(0, 12.0, 0.5), "look": Vector3(0, 0.5, 0.0), "fov": 50.0},
]
const LOOK_SENSITIVITY := 0.006
var mode: int = 0
var follow_speed: float = 8.0
var orbit_yaw: float = 0.0
var orbit_pitch: float = 0.0
var base_fov: float = 60.0
var touch_id: int = -1
var mouse_looking := false

@onready var camera: Camera3D = $Camera3D
@onready var hud: CanvasLayer = get_parent().get_node("HUD")

func set_mode(m: int) -> void:
	mode = clampi(m, 0, MODES.size() - 1)
	orbit_yaw = 0.0
	orbit_pitch = 0.0

func reset_look() -> void:
	orbit_yaw = 0.0
	orbit_pitch = 0.0

func _input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		if event.pressed and touch_id == -1 and not hud.is_control_at(event.position):
			touch_id = event.index
		elif not event.pressed and event.index == touch_id:
			touch_id = -1
	elif event is InputEventScreenDrag and event.index == touch_id:
		_orbit(event.relative)
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		# Touch emulation uses the same mouse events; ignore those to avoid double motion.
		if event.device != InputEvent.DEVICE_ID_EMULATION:
			mouse_looking = event.pressed and not hud.is_control_at(event.position)
	elif event is InputEventMouseMotion and mouse_looking and event.device != InputEvent.DEVICE_ID_EMULATION:
		_orbit(event.relative)

func _orbit(relative: Vector2) -> void:
	orbit_yaw = wrapf(orbit_yaw - relative.x * LOOK_SENSITIVITY, -PI, PI)
	orbit_pitch = clampf(orbit_pitch + relative.y * LOOK_SENSITIVITY, -1.0, 1.0)

func _process(delta: float) -> void:
	var car := get_parent() as Node3D
	var cfg: Dictionary = MODES[mode]
	var offset: Vector3 = cfg["offset"]
	var look: Vector3 = cfg["look"]
	# Rotate about the car's own axes, so a full horizontal swipe permits 360 degrees.
	if mode == 2:
		look = offset + Basis(Vector3.UP, orbit_yaw) * Basis(Vector3.RIGHT, orbit_pitch) * Vector3(0, 0, -10)
	else:
		var center := Vector3(0, 1, 0)
		offset = center + Basis(Vector3.UP, orbit_yaw) * Basis(Vector3.RIGHT, orbit_pitch) * (offset - center)
	var target_pos: Vector3 = car.global_transform * offset
	var target_look: Vector3 = car.global_transform * look
	camera.global_position = camera.global_position.lerp(target_pos, 1.0 - exp(-follow_speed * delta))
	if camera.global_position.distance_squared_to(target_look) > 0.0001:
		camera.look_at(target_look, Vector3.UP)
	var speed_factor := clampf(car.get_speed_kmh() / 120.0, 0.0, 1.0)
	var target_fov: float = base_fov + (float(cfg["fov"]) - 60.0) + speed_factor * 8.0
	camera.fov = lerpf(camera.fov, target_fov, 1.0 - exp(-3.0 * delta))
