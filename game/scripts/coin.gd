extends Area3D
## Coin: oyuncu temas edince main.add_coin() cagirir ve kendini yok eder.

func _ready() -> void:
	body_entered.connect(_on_body_entered)

func _on_body_entered(body: Node3D) -> void:
	if body.is_in_group("player"):
		var main := get_tree().current_scene
		if main and main.has_method("add_coin"):
			main.add_coin()
		queue_free()
