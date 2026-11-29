"""Mevcut .blend dosyasini headless glTF (.glb) olarak export eder.

Kullanim:
    blender --background <dosya.blend> --python blender/scripts/export_gltf.py -- <cikti.glb>

Ornek:
    blender --background blender/assets/karakter.blend \\
        --python blender/scripts/export_gltf.py -- game/assets/karakter.glb
"""
import bpy
import os
import sys


def main():
    argv = sys.argv
    if "--" in argv:
        args = argv[argv.index("--") + 1:]
    else:
        args = []
    if not args:
        print("Kullanim: ... --python export_gltf.py -- <cikti.glb>", file=sys.stderr)
        sys.exit(1)
    out = args[0]
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=out,
        export_format="GLB",
        use_selection=False,
        export_apply=True,
        export_yup=True,
    )
    print(f"[export_gltf] {out}")


if __name__ == "__main__":
    main()
