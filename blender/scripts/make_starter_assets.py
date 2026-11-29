"""Starter 3D asset'leri headless uretir ve glTF (.glb) olarak export eder.

Kullanim:
    blender --background --python blender/scripts/make_starter_assets.py

Cikti:
    blender/assets/player.glb
    blender/assets/platform.glb
    blender/assets/coin.glb
    (ayrica game/assets/ altina kopyalanir)

Bu script sahneyi sifirdan kurar: varsayilan sahneyi temizler,
basit low-poly modeller olusturur, materyal atar ve export eder.
Godot 4'te .glb dogrudan import edilir.
"""
import bpy
import os
import shutil
import sys


def repo_root():
    # blender/scripts/ -> repo kokune cik
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.dirname(os.path.dirname(here))


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    # Orphan data temizligi
    for block in bpy.data.meshes:
        if block.users == 0:
            bpy.data.meshes.remove(block)
    for block in bpy.data.materials:
        if block.users == 0:
            bpy.data.materials.remove(block)


def make_material(name, color, roughness=0.8):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
    return mat


def add_cube(name, location, scale, material):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material:
        obj.data.materials.append(material)
    return obj


def add_uv_sphere(name, location, radius, material):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=location)
    obj = bpy.context.active_object
    obj.name = name
    if material:
        obj.data.materials.append(material)
    return obj


def add_cylinder(name, location, radius, depth, material):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=location)
    obj = bpy.context.active_object
    obj.name = name
    if material:
        obj.data.materials.append(material)
    return obj


def export_glb(objects, filepath):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=filepath,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_yup=True,
    )
    print(f"[export] {filepath}")


def main():
    print(f"[make_starter_assets] Blender {bpy.app.version_string}")
    root = repo_root()
    out_dir = os.path.join(root, "blender", "assets")
    game_dir = os.path.join(root, "game", "assets")
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(game_dir, exist_ok=True)

    mat_player = make_material("PlayerMat", (0.2, 0.5, 1.0))
    mat_ground = make_material("GroundMat", (0.3, 0.7, 0.3))
    mat_coin = make_material("CoinMat", (1.0, 0.8, 0.1), roughness=0.3)
    mat_platform = make_material("PlatformMat", (0.6, 0.4, 0.2))

    # --- Player: govde (küp) + kafa (küre) ---
    clear_scene()
    body = add_cube("Body", (0, 0, 0.5), (0.5, 0.5, 0.5), mat_player)
    head = add_uv_sphere("Head", (0, 0, 1.2), 0.35, mat_player)
    export_glb([body, head], os.path.join(out_dir, "player.glb"))

    # --- Platform: genis kutu ---
    clear_scene()
    plat = add_cube("Platform", (0, 0, -0.5), (5, 5, 0.5), mat_platform)
    export_glb([plat], os.path.join(out_dir, "platform.glb"))

    # --- Coin: silindir (altin) ---
    clear_scene()
    coin = add_cylinder("Coin", (0, 0, 0.5), 0.4, 0.15, mat_coin)
    export_glb([coin], os.path.join(out_dir, "coin.glb"))

    # game/assets altina kopyala (Godot dogrudan okusun)
    for name in ("player.glb", "platform.glb", "coin.glb"):
        src = os.path.join(out_dir, name)
        dst = os.path.join(game_dir, name)
        if os.path.exists(src):
            shutil.copy2(src, dst)
            print(f"[copy] {src} -> {dst}")

    print("[make_starter_assets] TAMAM")


if __name__ == "__main__":
    main()
