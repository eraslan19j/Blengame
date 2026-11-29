extends Node
## Global oyun yoneticisi (autoload adayi).
## Kullanim: Project Settings > Autoload > GameManager = res://scripts/game_manager.gd
## Su an autoload kapali; main.gd ile birlikte calisir, ileride skor/kayit icin genislet.

var score: int = 0

func add_score(points: int) -> void:
	score += points
	print("[GameManager] Skor: %d (+%d)" % [score, points])

func reset() -> void:
	score = 0
	print("[GameManager] Skor sifirlandi.")
