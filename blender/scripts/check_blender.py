"""Blender surum kontrolu - headless calisir.

Kullanim:
    blender --background --python blender/scripts/check_blender.py
Beklenen: Blender 5.3.0
"""
import bpy
import sys

EXPECTED = "5.3.0"
actual = ".".join(str(x) for x in bpy.app.version[:3])
print(f"[check_blender] Blender surumu: {actual} (beklenen: {EXPECTED})")
print(f"[check_blender] Python surumu: {sys.version}")
if actual != EXPECTED:
    print(f"[check_blender] UYARI: surum {EXPECTED} degil, {actual} bulundu.")
    # CI'da katı kontrol icin exit code 1 yap:
    # sys.exit(1)
else:
    print("[check_blender] OK")
