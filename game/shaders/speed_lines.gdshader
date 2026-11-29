shader_type canvas_item;
// Hiz cizgileri: ekran merkezinden radyal cizgiler, hizla yogunlasir.
// Uniform "intensity" 0..1 arasi (car_controller'dan beslenir).

uniform float intensity : hint_range(0.0, 1.0) = 0.0;
uniform float line_count = 24.0;
uniform vec4 line_color : source_color = vec4(0.7, 0.85, 1.0, 1.0);

void fragment() {
	vec2 uv = UV - vec2(0.5);
	float dist = length(uv);
	float angle = atan(uv.y, uv.x);
	// Radyal cizgi deseni
	float lines = smoothstep(0.02, 0.0, abs(fract(angle / 6.28318 * line_count) - 0.5) * 0.15);
	// Merkezde yok, kenara dogru artar
	float mask = smoothstep(0.15, 0.45, dist) * intensity;
	float alpha = lines * mask * 0.6;
	COLOR = vec4(line_color.rgb, alpha);
}
