extends SceneTree

var failed := false

func _initialize() -> void:
	call_deferred("run_tests")

func check(condition: bool, message: String) -> void:
	if not condition:
		failed = true
		push_error("TEST: " + message)

func run_tests() -> void:
	var scene := load("res://scenes/main.tscn") as PackedScene
	check(scene != null, "scene failed to load")
	if scene == null:
		quit(1)
		return
	var main := scene.instantiate()
	root.add_child(main)
	await process_frame
	var car = main.get_node("Car")
	var rig = car.get_node("CameraRig")
	var hud = car.get_node("HUD")
	check(car.has_method("get_speed_kmh"), "controller missing")
	check(rig.has_method("_orbit"), "camera controller missing")
	check(hud.has_method("is_control_at"), "HUD controller missing")
	if not car.has_method("get_speed_kmh") or not rig.has_method("_orbit") or not hud.has_method("is_control_at"):
		quit(1)
		return
	car.set_physics_process(false)
	car.speed = 10.0
	car.touch_left = true
	car._physics_process(0.1)
	check(car.rotation.y > 0.0 and car.position.x < 0.0, "forward left steering must turn left")
	check(car.wheel_fl_pivot.rotation.y > 0.0, "front wheels must steer left")
	check(car.wheel_fl_spin.rotation.x > 0.0, "wheels must roll forward")
	car.reset_car()
	car.speed = -10.0
	car.touch_left = true
	car._physics_process(0.1)
	check(car.rotation.y < 0.0, "reverse steering must reverse yaw")
	check(car.wheel_fl_spin.rotation.x < 10.0, "reverse wheel rotation")
	var before: float = rig.orbit_yaw
	rig._orbit(Vector2(300, 0))
	check(not is_equal_approx(before, rig.orbit_yaw), "camera orbit must respond")
	var turn: float = rig.orbit_yaw
	rig._orbit(Vector2(TAU / rig.LOOK_SENSITIVITY, 0))
	check(absf(wrapf(rig.orbit_yaw - turn, -PI, PI)) < 0.001, "camera must orbit 360 degrees")
	hud._on_fov_changed(75.0)
	check(is_equal_approx(rig.base_fov, 75.0), "FOV setting must affect camera rig")
	var left_touch := InputEventScreenTouch.new()
	left_touch.index = 1
	left_touch.pressed = true
	left_touch.position = hud.get_node("BottomLeft/LeftButton").get_global_rect().get_center()
	var gas_touch := InputEventScreenTouch.new()
	gas_touch.index = 2
	gas_touch.pressed = true
	gas_touch.position = hud.get_node("BottomRight/GasButton").get_global_rect().get_center()
	hud._input(left_touch)
	hud._input(gas_touch)
	check(car.touch_left and car.touch_gas, "multitouch steering and gas")
	left_touch.pressed = false
	hud._input(left_touch)
	check(not car.touch_left and car.touch_gas, "releasing one finger keeps the other")
	gas_touch.pressed = false
	hud._input(gas_touch)
	check(not car.touch_gas, "gas release")
	if failed:
		quit(1)
	else:
		print("Driving smoke tests passed")
		quit(0)
