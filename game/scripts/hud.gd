extends CanvasLayer
## CarX Street tarzi HUD: hiz gostergesi, dokunmatik surus butonlari,
## kamera/ayarlar butonlari, ayar paneli (FOV, direksiyon hassasiyeti, ses).
## Ayarlar user://settings.cfg altina kaydedilir.

const SETTINGS_PATH := "user://settings.cfg"

@onready var speed_label: Label = $TopLeft/SpeedLabel
@onready var gear_label: Label = $TopLeft/GearLabel
@onready var settings_panel: PanelContainer = $SettingsPanel
@onready var fov_slider: HSlider = $SettingsPanel/VBox/FOVRow/FOVSlider
@onready var sens_slider: HSlider = $SettingsPanel/VBox/SensRow/SensSlider
@onready var sound_check: CheckBox = $SettingsPanel/VBox/SoundRow/SoundCheck
@onready var camera: Camera3D = null

var car: Node3D = null

func _ready() -> void:
	car = get_parent()
	# Buton baglantilari (dokunmatik: basili tut)
	$BottomRight/GasButton.button_down.connect(func() -> void: car.touch_gas = true)
	$BottomRight/GasButton.button_up.connect(func() -> void: car.touch_gas = false)
	$BottomRight/BrakeButton.button_down.connect(func() -> void: car.touch_brake = true)
	$BottomRight/BrakeButton.button_up.connect(func() -> void: car.touch_brake = false)
	$BottomLeft/LeftButton.button_down.connect(func() -> void: car.touch_left = true)
	$BottomLeft/LeftButton.button_up.connect(func() -> void: car.touch_left = false)
	$BottomLeft/RightButton.button_down.connect(func() -> void: car.touch_right = true)
	$BottomLeft/RightButton.button_up.connect(func() -> void: car.touch_right = false)
	$TopRight/CameraButton.pressed.connect(func() -> void: car.cycle_camera())
	$TopRight/ResetButton.pressed.connect(func() -> void: car.reset_car())
	$TopRight/SettingsButton.pressed.connect(func() -> void: settings_panel.visible = not settings_panel.visible)
	$SettingsPanel/VBox/CloseButton.pressed.connect(func() -> void: settings_panel.visible = false)
	fov_slider.value_changed.connect(_on_fov_changed)
	sens_slider.value_changed.connect(_on_sens_changed)
	sound_check.toggled.connect(_on_sound_toggled)
	settings_panel.visible = false
	_load_settings()

func _process(_delta: float) -> void:
	if car and car.has_method("get_speed_kmh"):
		var kmh := int(car.get_speed_kmh())
		speed_label.text = "%d km/h" % kmh
		gear_label.text = "D" if car.speed >= 0.0 else "R"

func _on_fov_changed(value: float) -> void:
	var rig := car.get_node_or_null("CameraRig/Camera3D") if car else null
	if rig:
		rig.fov = value
	_save_settings()

func _on_sens_changed(value: float) -> void:
	if car:
		car.steer_sensitivity = value
	_save_settings()

func _on_sound_toggled(_pressed: bool) -> void:
	_save_settings()

func _save_settings() -> void:
	var cfg := ConfigFile.new()
	cfg.set_value("video", "fov", fov_slider.value)
	cfg.set_value("gameplay", "sensitivity", sens_slider.value)
	cfg.set_value("audio", "sound", sound_check.button_pressed)
	cfg.set_value("camera", "mode", car.camera_mode if car else 0)
	cfg.save(SETTINGS_PATH)

func _load_settings() -> void:
	var cfg := ConfigFile.new()
	if cfg.load(SETTINGS_PATH) != OK:
		return
	fov_slider.value = float(cfg.get_value("video", "fov", 60.0))
	sens_slider.value = float(cfg.get_value("gameplay", "sensitivity", 1.0))
	sound_check.button_pressed = bool(cfg.get_value("audio", "sound", true))
	if car:
		car.steer_sensitivity = sens_slider.value
		car.camera_mode = int(cfg.get_value("camera", "mode", 0))
		var rig := car.get_node_or_null("CameraRig")
		if rig and rig.has_method("set_mode"):
			rig.set_mode(car.camera_mode)
