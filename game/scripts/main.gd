extends Node3D
## Ana sahne: kamera oyuncuyu takip eder, coin toplama sayaci.

@onready var player: CharacterBody3D = $Player
@onready var camera: Camera3D = $Camera3D
@onready var coin_label: Label = $UI/CoinLabel

var coins_collected: int = 0
var camera_offset := Vector3(0, 6, 8)

func _ready() -> void:
	_update_coin_label()

func _process(_delta: float) -> void:
	if player:
		camera.global_position = player.global_position + camera_offset
		camera.look_at(player.global_position, Vector3.UP)

func add_coin() -> void:
	coins_collected += 1
	_update_coin_label()

func _update_coin_label() -> void:
	if coin_label:
		coin_label.text = "Coin: %d" % coins_collected
