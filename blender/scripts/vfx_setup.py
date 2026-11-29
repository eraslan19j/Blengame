"""VFX kurulumu - mevcut sahneye (or. luxury_car.py sonrasi) efekt ekler.

Blender 5.3.0'da fare/klavye kullanmadan calisir. Tum bolumler try/except ile
korunur: bir efekt basarisiz olursa digerleri yine kurulur.

Kullanim:
    # Once araci uret, sonra VFX ekle (ayni .blend icinde):
    blender --background --python blender/scripts/luxury_car.py \\
        --python blender/scripts/vfx_setup.py -- --render --samples 128

    # Veya hazir .blend acip sadece VFX ekle:
    blender --background blender/assets/luxury_gt.blend \\
        --python blender/scripts/vfx_setup.py

Efektler:
    1. Hiz cizgileri (Speed Lines): arkada emisyon parcaciklari
    2. Toz/duman (Dust): hacimsel parcaciklar
    3. Kivlcim (Sparks): kisa omurlu sicak parcaciklar
    4. Isik sizintisi (Compositor Glare): Cycles sonrasi parilti
    5. Motion blur (Cycles) acilir
"""
import bpy
import math
import os
import sys


def repo_root():
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.dirname(os.path.dirname(here))


def make_emission_mat(name, color, strength):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    out = nodes.get("Material Output")
    emis = nodes.new(type="ShaderNodeEmission")
    emis.inputs["Color"].default_value = (*color, 1.0)
    emis.inputs["Strength"].default_value = strength
    if out:
        links.new(emis.outputs["Emission"], out.inputs["Surface"])
    return mat


def make_smoke_mat(name):
    """Hacimsel duman materyali (Principled Volume)."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    out = nodes.get("Material Output")
    vol = nodes.new(type="ShaderNodeVolumeScatter")
    vol.inputs["Color"].default_value = (0.7, 0.7, 0.7, 1.0)
    vol.inputs["Density"].default_value = 0.05
    vol.inputs["Anisotropy"].default_value = 0.3
    if out:
        links.new(vol.outputs["Volume"], out.inputs["Volume"])
    return mat


def add_particle_emitter(name, location, scale, count, lifetime, size,
                         velocity, material, render_type="OBJECT"):
    """Parcacik yayici duzlemi olusturur, sistem ayarlarini yapar."""
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bpy.ops.object.particle_system_add()
    psys = obj.particle_systems.active
    settings = psys.settings
    settings.name = name + "_Settings"
    settings.count = count
    settings.frame_start = 1
    settings.frame_end = 60
    settings.lifetime = lifetime
    settings.particle_size = size
    settings.render_type = render_type
    # Baslangic durumu: EMIT
    try:
        settings.emit_from = "VOLUME"
    except Exception:
        pass
    # Fizik: NEWTON (hiz vektoruyle)
    try:
        settings.physics_type = "NEWTON"
        settings.particle_size = size
    except Exception:
        pass
    # Hiz: baslangic hizi + varyasyon
    try:
        settings.initial_velocity = velocity
        settings.velocity_random = 0.3
    except Exception:
        pass
    if material:
        obj.data.materials.append(material)
    print(f"[vfx] Emitter: {name} (count={count})")
    return obj


def add_speed_lines():
    """Arkada hiz cizgileri: ince, uzun, emisyon parcaciklar."""
    mat = make_emission_mat("SpeedLineMat", (0.6, 0.8, 1.0), 5.0)
    # Yayici: aracin arkasinda dikey duzlem
    add_particle_emitter(
        name="SpeedLines", location=(-4.0, 0, 0.8), scale=(0.2, 1.2, 0.6),
        count=300, lifetime=30, size=0.02, velocity=8.0, material=mat)


def add_dust():
    """Zemin tozu: hacimsel duman parcaciklari."""
    mat = make_smoke_mat("DustMat")
    add_particle_emitter(
        name="Dust", location=(0, 0, 0.15), scale=(2.5, 1.0, 0.1),
        count=150, lifetime=90, size=0.25, velocity=0.5, material=mat)


def add_sparks():
    """Kivlcim: kisa omurlu, sicak, hizli parcaciklar."""
    mat = make_emission_mat("SparkMat", (1.0, 0.6, 0.1), 10.0)
    add_particle_emitter(
        name="Sparks", location=(2.0, 0, 0.3), scale=(0.5, 0.8, 0.2),
        count=200, lifetime=20, size=0.01, velocity=3.0, material=mat)


def add_compositor_glare():
    """Compositor'a Glare (parilti) dugumu ekler. Blender 5.x uyumlu."""
    scene = bpy.context.scene
    scene.use_nodes = True
    # Blender 5.x: scene.compositing_node_group; eski: scene.node_tree
    tree = getattr(scene, "compositing_node_group", None) or getattr(scene, "node_tree", None)
    if tree is None:
        # Blender 5.x headless'te agac otomatik olusmaz, elle olustur
        try:
            tree = bpy.data.node_groups.new("CompositorTree", "CompositorNodeTree")
            scene.compositing_node_group = tree
        except Exception as exc:
            print(f"[vfx] compositor agaci olusturulamadi: {exc}")
            return
    nodes = tree.nodes
    links = tree.links
    # Mevcut Render Layers / Viewer baglantisini koru, araya Glare koy
    render_layers = nodes.get("Render Layers")
    viewer = nodes.get("Viewer")
    if render_layers is None:
        render_layers = nodes.new(type="CompositorNodeRLayers")
    if viewer is None:
        viewer = nodes.new(type="CompositorNodeViewer")
    glare = nodes.new(type="CompositorNodeGlare")
    # Blender 5.x: input soketleri; eski: ozellikler (glare_type vb.)
    try:
        glare.inputs["Type"].default_value = "FOG_GLOW"
        glare.inputs["Quality"].default_value = "HIGH"
        glare.inputs["Threshold"].default_value = 0.8
    except Exception:
        glare.glare_type = "FOG_GLOW"
        glare.quality = "HIGH"
        glare.threshold = 0.8
        glare.size = 7
    # Baglantilari yeniden kur
    try:
        links.new(render_layers.outputs["Image"], glare.inputs["Image"])
        links.new(glare.outputs["Image"], viewer.inputs["Image"])
    except Exception as exc:
        print(f"[vfx] compositor baglanti atlandi: {exc}")
    print("[vfx] Compositor Glare eklendi.")


def enable_motion_blur():
    scene = bpy.context.scene
    # Blender 5.x: scene.render.use_motion_blur; eski: scene.cycles.use_motion_blur
    try:
        if hasattr(scene.render, "use_motion_blur"):
            scene.render.use_motion_blur = True
        elif hasattr(scene.cycles, "use_motion_blur"):
            scene.cycles.use_motion_blur = True
        else:
            print("[vfx] motion blur destegi yok, atlaniyor.")
            return
        print("[vfx] Motion blur acildi.")
    except Exception as exc:
        print(f"[vfx] motion blur atlandi: {exc}")


def main():
    print(f"[vfx_setup] Blender {bpy.app.version_string}")
    # Sahne bossa uyar (arac yoksa bile VFX kurulur)
    if not bpy.context.scene.objects:
        print("[vfx_setup] UYARI: sahne bos, once luxury_car.py calistir.")
    for fn in (add_speed_lines, add_dust, add_sparks,
               add_compositor_glare, enable_motion_blur):
        try:
            fn()
        except Exception as exc:
            print(f"[vfx_setup] {fn.__name__} basarisiz: {exc}")
    # Kaydet (cikti klasoru varsa)
    try:
        root = repo_root()
        out = os.path.join(root, "blender", "assets", "luxury_gt_vfx.blend")
        bpy.ops.wm.save_as_mainfile(filepath=out)
        print(f"[vfx_setup] Kaydedildi: {out}")
    except Exception as exc:
        print(f"[vfx_setup] kayit atlandi: {exc}")
    print("[vfx_setup] TAMAM")


if __name__ == "__main__":
    main()
