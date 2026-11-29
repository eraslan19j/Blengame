"""Luks Grand Tourer (Boat Tail / Spectre tarzi) - SADECE KODLA uretilen arac.

Blender 5.3.0'da fare/klavye kullanmadan, yalnizca bpy/Python ile calisir.
Matematiksel profiller + bmesh loft + Subdivision Surface + Cycles materyalleri.

Kullanim (render'siz, hizli - .blend + .glb uretir):
    blender --background --python blender/scripts/luxury_car.py

Render ile (Cycles):
    blender --background --python blender/scripts/luxury_car.py -- \\
        --render --render-output //render_/luxury_gt_ --samples 128 --render-frame 1

Secenekler (-- sonrasina yazilir):
    --render               Cycles render al
    --render-output PATH   Render cikti yolu (varsayilan: <repo>/render/luxury_gt_)
    --samples N            Cycles ornek sayisi (varsayilan 64)
    --output-dir DIR       .blend/.glb cikti klasoru (varsayilan: blender/assets)
    --no-export            .glb export atla
    --seed N               Rastgele tohum (su an kullanilmiyor, ileride varyasyon icin)

Tasarim notlari:
- Arac X ekseni boyunca (on = +X), Z yukari. Olcu: ~5.3m x 2.0m x 1.5m.
- Govde: X istasyonlarinda genislik/tavan/taban profilleri (smoothstep enterpolasyon),
  bmesh ile loft, Subdivision Surface (seviye 2), smooth shade.
- Detaylar (izgara cubuklari, jant kollari, bijonlar, krom seritler) for donguleriyle.
- Materyaller: metalik vernikli boya (Coat), krom, koyu titanyum, cam, far emisyonu.
"""
import argparse
import bpy
import bmesh
import math
import os
import shutil
import sys
from mathutils import Vector

# ---------------------------------------------------------------- sabitler
CAR_LENGTH = 5.3
CAR_WIDTH = 2.0
CAR_HEIGHT = 1.5
WHEELBASE = 3.2
WHEEL_RADIUS = 0.36
WHEEL_WIDTH = 0.28
WHEEL_X = WHEELBASE / 2.0          # 1.6
WHEEL_Y = 0.82

# Kontrol noktalari: (x, deger) - aralar smoothstep ile enterpole edilir
TOP_CTRL = [(-2.65, 1.02), (-2.2, 1.08), (-1.6, 1.18), (-0.8, 1.38),
            (0.0, 1.50), (0.8, 1.44), (1.6, 1.15), (2.2, 1.02), (2.65, 0.92)]
WIDTH_CTRL = [(-2.65, 0.78), (-2.2, 0.92), (-1.6, 0.98), (-0.8, 1.00),
              (0.0, 1.00), (0.8, 0.99), (1.6, 0.97), (2.2, 0.92), (2.65, 0.80)]
BOTTOM_CTRL = [(-2.65, 0.42), (-2.2, 0.36), (-1.6, 0.34), (0.0, 0.32),
               (1.6, 0.34), (2.2, 0.38), (2.65, 0.48)]


# ---------------------------------------------------------------- yardimcilar
def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def interp_ctrl(x, ctrl):
    """Kontrol noktalari arasinda smoothstep enterpolasyon."""
    if x <= ctrl[0][0]:
        return ctrl[0][1]
    if x >= ctrl[-1][0]:
        return ctrl[-1][1]
    for i in range(len(ctrl) - 1):
        x0, y0 = ctrl[i]
        x1, y1 = ctrl[i + 1]
        if x0 <= x <= x1:
            t = (x - x0) / (x1 - x0) if x1 != x0 else 0.0
            return y0 + (y1 - y0) * smoothstep(t)
    return ctrl[-1][1]


def repo_root():
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.dirname(os.path.dirname(here))


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.cameras,
                 bpy.data.lights, bpy.data.curves):
        for block in list(coll):
            if block.users == 0:
                coll.remove(block)


def set_input(node, name, value):
    """Principled BSDF girdisini guvenli ayarla (Blender surum farklarina dayanikli)."""
    if node is None:
        return
    sock = node.inputs.get(name)
    if sock is not None:
        try:
            sock.default_value = value
        except Exception:
            pass


def make_paint_material(name, color, metallic=0.9, roughness=0.25,
                        coat_weight=1.0, coat_roughness=0.08):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    set_input(bsdf, "Base Color", (*color, 1.0))
    set_input(bsdf, "Metallic", metallic)
    set_input(bsdf, "Roughness", roughness)
    set_input(bsdf, "Coat Weight", coat_weight)
    set_input(bsdf, "Coat Roughness", coat_roughness)
    set_input(bsdf, "IOR", 1.45)
    set_input(bsdf, "Specular IOR Level", 0.5)
    return mat


def make_metal_material(name, color, metallic=1.0, roughness=0.1):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    set_input(bsdf, "Base Color", (*color, 1.0))
    set_input(bsdf, "Metallic", metallic)
    set_input(bsdf, "Roughness", roughness)
    set_input(bsdf, "IOR", 1.45)
    return mat


def make_glass_material(name):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    set_input(bsdf, "Base Color", (0.9, 0.95, 1.0, 1.0))
    set_input(bsdf, "Metallic", 0.0)
    set_input(bsdf, "Roughness", 0.05)
    set_input(bsdf, "IOR", 1.45)
    # Blender 4.x/5.x: Transmission Weight; eski: Transmission
    set_input(bsdf, "Transmission Weight", 0.95)
    set_input(bsdf, "Transmission", 0.95)
    set_input(bsdf, "Transmission Roughness", 0.05)
    set_input(bsdf, "Alpha", 1.0)
    return mat


def make_emission_material(name, color, strength=3.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    out = nodes.get("Material Output")
    emis = nodes.new(type="ShaderNodeEmission")
    emis.inputs["Color"].default_value = (*color, 1.0)
    emis.inputs["Strength"].default_value = strength
    if bsdf and out:
        links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    if out:
        links.new(emis.outputs["Emission"], out.inputs["Surface"])
    return mat


def make_simple_material(name, color, roughness=0.8, metallic=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    set_input(bsdf, "Base Color", (*color, 1.0))
    set_input(bsdf, "Metallic", metallic)
    set_input(bsdf, "Roughness", roughness)
    return mat


def smooth_shade(obj):
    try:
        for poly in obj.data.polygons:
            poly.use_smooth = True
    except Exception:
        pass


def add_subdiv(obj, levels=2):
    mod = obj.modifiers.new(name="Subdiv", type="SUBSURF")
    mod.levels = 1
    mod.render_levels = levels
    mod.subdivision_type = "CATMULL_CLARK"
    return mod


def finish_object(obj, material=None, smooth=True, subdiv=0):
    if material:
        obj.data.materials.append(material)
    if smooth:
        smooth_shade(obj)
    if subdiv:
        add_subdiv(obj, levels=subdiv)
    return obj


def link_object(obj):
    bpy.context.collection.objects.link(obj)
    return obj


# ---------------------------------------------------------------- govde (bmesh loft)
def bay_depression(x):
    """Motor yuvasi girintisi: x 1.25..2.45 arasi tavani alcaltir (kaput acikken motor gorunur)."""
    if x < 1.25 or x > 2.45:
        return 0.0
    t_in = smoothstep((x - 1.25) / 0.25)
    t_out = smoothstep((2.45 - x) / 0.25)
    return 0.20 * min(t_in, t_out)


def ring_points(x):
    """Bir X istasyonundaki kesit halkasi (y, z) noktalari - tam halka, 12 nokta.
    Duz ve keskin yuzeyler icin yanlar dikey, omuz cizgisi belirgin."""
    w = interp_ctrl(x, WIDTH_CTRL)
    top = interp_ctrl(x, TOP_CTRL) - bay_depression(x)
    bottom = interp_ctrl(x, BOTTOM_CTRL)
    mid = bottom + (top - bottom) * 0.55
    right = [
        (0.0, bottom),
        (0.80 * w, bottom + 0.05),
        (0.99 * w, bottom + 0.22),
        (1.00 * w, mid),
        (0.97 * w, top - 0.06),
        (0.62 * w, top),
        (0.0, top + 0.01),
    ]
    left = [(-y, z) for (y, z) in reversed(right[1:-1])]
    return right + left


def loft_mesh(stations, ring_fn):
    """Istasyonlar boyunca bmesh loft. stations: x listesi, ring_fn(x)->[(y,z),...]"""
    bm = bmesh.new()
    rings = []
    for x in stations:
        pts = ring_fn(x)
        ring = [bm.verts.new((x, y, z)) for (y, z) in pts]
        rings.append(ring)
    n = len(rings[0])
    for r in range(len(rings) - 1):
        for j in range(n):
            j2 = (j + 1) % n
            try:
                bm.faces.new((rings[r][j], rings[r][j2],
                              rings[r + 1][j2], rings[r + 1][j]))
            except ValueError:
                pass
    # On/arka kapaklar (ngon)
    try:
        bm.faces.new(tuple(rings[0]))
    except ValueError:
        pass
    try:
        bm.faces.new(tuple(rings[-1]))
    except ValueError:
        pass
    bm.normal_update()
    mesh = bpy.data.meshes.new("LoftMesh")
    bm.to_mesh(mesh)
    bm.free()
    return mesh


def build_body(paint_mat):
    stations = []
    count = 28
    for i in range(count):
        t = i / (count - 1)
        stations.append(-2.65 + t * 5.3)
    mesh = loft_mesh(stations, ring_points)
    obj = bpy.data.objects.new("Body", mesh)
    link_object(obj)
    finish_object(obj, paint_mat, smooth=True, subdiv=2)
    # Normalleri disari dogru duzelt (winding ters ise)
    try:
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.normals_make_consistent(inside=False)
        bpy.ops.object.mode_set(mode="OBJECT")
        obj.select_set(False)
    except Exception as exc:
        print(f"[luxury_car] normal duzeltme atlandi: {exc}")
    return obj


def canopy_ring(x):
    """Kabin cam kanopisi halkasi (ust kisim). Govdeden hafif disari tasacak
    sekilde genis tutulur ki cam gorunur olsun (serahane)."""
    w = interp_ctrl(x, WIDTH_CTRL) * 1.01
    top = interp_ctrl(x, TOP_CTRL)
    bottom = interp_ctrl(x, BOTTOM_CTRL)
    base = bottom + (top - bottom) * 0.58
    right = [
        (0.0, base),
        (0.88 * w, base + 0.03),
        (0.84 * w, top - 0.05),
        (0.45 * w, top + 0.01),
        (0.0, top + 0.04),
    ]
    left = [(-y, z) for (y, z) in reversed(right[1:-1])]
    return right + left


def build_glass(glass_mat):
    stations = []
    count = 14
    for i in range(count):
        t = i / (count - 1)
        stations.append(-1.5 + t * 2.8)  # -1.5 .. 1.3 (kabin)
    mesh = loft_mesh(stations, canopy_ring)
    obj = bpy.data.objects.new("GlassCanopy", mesh)
    link_object(obj)
    finish_object(obj, glass_mat, smooth=True, subdiv=2)
    return obj


def hood_ring(x):
    """Kaput paneli halkasi: motor yuvasini orten ince panel (x 1.25..2.50)."""
    w = interp_ctrl(x, WIDTH_CTRL)
    top = interp_ctrl(x, TOP_CTRL)
    right = [
        (0.0, top - 0.16),
        (0.80 * w, top - 0.13),
        (0.88 * w, top - 0.02),
        (0.0, top + 0.01),
    ]
    left = [(-y, z) for (y, z) in reversed(right[1:-1])]
    return right + left


def build_hood(paint_mat):
    """Kaputu ayri obje olarak uretir ve menteşeden acik birakir (motor gorunsun)."""
    stations = []
    count = 10
    for i in range(count):
        t = i / (count - 1)
        stations.append(1.25 + t * 1.25)  # 1.25 .. 2.50
    mesh = loft_mesh(stations, hood_ring)
    obj = bpy.data.objects.new("Hood", mesh)
    link_object(obj)
    finish_object(obj, paint_mat, smooth=True, subdiv=1)
    # Menteşe: orijini kaputun arka kenarina alip ac
    try:
        hinge_z = interp_ctrl(1.25, TOP_CTRL)
        bpy.context.scene.cursor.location = (1.25, 0, hinge_z)
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
        obj.rotation_euler = (0, -0.45, 0)  # ~26 derece acik
        obj.select_set(False)
        print("[luxury_car] Kaput acik (mentese).")
    except Exception as exc:
        print(f"[luxury_car] kaput mentese atlandi: {exc}")
    return obj


def build_engine(block_mat, dark_mat, chrome_mat):
    """Detayli motor blogu: blok, emme manifoldu, turbo, egzoz, radyator, aku."""
    parts = []
    cx, cz = 1.85, 0.78
    parts.append(add_box("EngineBlock", (cx, 0, cz), (0.65, 0.55, 0.30), block_mat))
    parts.append(add_box("EngineCover", (cx, 0, cz + 0.20), (0.60, 0.45, 0.08), dark_mat))
    # Emme borulari (8 adet, for)
    for i in range(8):
        x = cx - 0.25 + i * 0.07
        y = 0.15 if i % 2 == 0 else -0.15
        parts.append(add_cylinder(f"Intake{i}", (x, y, cz + 0.28), 0.03, 0.14, chrome_mat))
    # Turbo (torus + merkez)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.09, minor_radius=0.035, major_segments=20, minor_segments=10,
        location=(2.15, 0.25, 0.85), rotation=(0, math.pi / 2, 0))
    turbo = bpy.context.active_object
    turbo.name = "Turbo"
    finish_object(turbo, chrome_mat, smooth=True)
    parts.append(turbo)
    parts.append(add_cylinder("TurboCenter", (2.15, 0.25, 0.85), 0.05, 0.10,
                              dark_mat, rotation=(0, math.pi / 2, 0)))
    # Egzoz manifoldu (iki yan boru)
    for sy in (0.30, -0.30):
        parts.append(add_cylinder(f"ExhaustManifold{sy}", (1.85, sy, 0.68),
                                  0.045, 0.55, chrome_mat, rotation=(0, math.pi / 2, 0)))
    # Hava filtresi, aku, radyator, amortisor kuleleri
    parts.append(add_box("AirFilter", (1.55, 0, 0.92), (0.25, 0.30, 0.12), dark_mat))
    parts.append(add_box("Battery", (2.30, -0.35, 0.80), (0.20, 0.15, 0.15), dark_mat))
    parts.append(add_box("Radiator", (2.40, 0, 0.70), (0.08, 0.70, 0.35), block_mat))
    for sy in (0.45, -0.45):
        parts.append(add_cylinder(f"StrutTower{sy}", (1.45, sy, 0.85), 0.07, 0.20, dark_mat))
    parts.append(add_cylinder("OilCap", (1.70, 0.20, 1.00), 0.03, 0.05, chrome_mat))
    print(f"[luxury_car] Motor kuruldu ({len(parts)} parca).")
    return parts


# ---------------------------------------------------------------- tekerlek
def build_wheel(name, location, tire_mat, chrome_mat, dark_mat):
    parts = []
    # Lastik: torus (eksen Y olacak sekilde X etrafinda 90 derece)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=WHEEL_RADIUS - 0.10, minor_radius=0.10,
        major_segments=32, minor_segments=16,
        location=location, rotation=(math.pi / 2, 0, 0))
    tire = bpy.context.active_object
    tire.name = name + "_Tire"
    finish_object(tire, tire_mat, smooth=True)
    parts.append(tire)
    # Jant dis halka: silindir
    bpy.ops.mesh.primitive_cylinder_add(
        radius=0.23, depth=0.16, vertices=32,
        location=location, rotation=(math.pi / 2, 0, 0))
    rim = bpy.context.active_object
    rim.name = name + "_Rim"
    finish_object(rim, chrome_mat, smooth=True)
    parts.append(rim)
    # Fren diski
    bpy.ops.mesh.primitive_cylinder_add(
        radius=0.14, depth=0.03, vertices=24,
        location=location, rotation=(math.pi / 2, 0, 0))
    disc = bpy.context.active_object
    disc.name = name + "_BrakeDisc"
    finish_object(disc, dark_mat, smooth=True)
    parts.append(disc)
    # Jant kollari (for dongusu, 10 kol)
    for i in range(10):
        ang = 2.0 * math.pi * i / 10.0
        bpy.ops.mesh.primitive_cube_add(
            size=1.0,
            location=(location[0] + math.sin(ang) * 0.11,
                      location[1], location[2] + math.cos(ang) * 0.11),
            rotation=(0, ang, 0))
        spoke = bpy.context.active_object
        spoke.name = f"{name}_Spoke{i}"
        spoke.scale = (0.045, 0.05, 0.20)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        finish_object(spoke, chrome_mat, smooth=False)
        parts.append(spoke)
    # Gobek + bijonlar (5 adet, for dongusu)
    bpy.ops.mesh.primitive_cylinder_add(
        radius=0.05, depth=0.20, vertices=16,
        location=location, rotation=(math.pi / 2, 0, 0))
    hub = bpy.context.active_object
    hub.name = name + "_Hub"
    finish_object(hub, chrome_mat, smooth=True)
    parts.append(hub)
    for i in range(5):
        ang = 2.0 * math.pi * i / 5.0
        bpy.ops.mesh.primitive_cylinder_add(
            radius=0.015, depth=0.22, vertices=8,
            location=(location[0] + math.sin(ang) * 0.035,
                      location[1], location[2] + math.cos(ang) * 0.035),
            rotation=(math.pi / 2, 0, 0))
        lug = bpy.context.active_object
        lug.name = f"{name}_Lug{i}"
        finish_object(lug, dark_mat, smooth=False)
        parts.append(lug)
    return parts


# ---------------------------------------------------------------- detaylar
def add_box(name, location, scale, material, rotation=(0, 0, 0), smooth=False):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location, rotation=rotation)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    finish_object(obj, material, smooth=smooth)
    return obj


def add_cylinder(name, location, radius, depth, material, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(
        radius=radius, depth=depth, vertices=24, location=location, rotation=rotation)
    obj = bpy.context.active_object
    obj.name = name
    finish_object(obj, material, smooth=True)
    return obj


def add_sphere(name, location, radius, material, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=radius, segments=32, ring_count=16, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    finish_object(obj, material, smooth=True)
    return obj


def build_grille(chrome_mat, dark_mat):
    parts = []
    parts.append(add_box("GrilleFrame", (2.60, 0, 0.68), (0.10, 0.95, 0.50), dark_mat))
    # Pantheon dikey cubuklar (for)
    for i in range(17):
        y = -0.40 + i * 0.05
        parts.append(add_box(f"GrilleSlat{i}", (2.66, y, 0.68),
                             (0.03, 0.018, 0.42), chrome_mat))
    parts.append(add_box("GrilleTopBar", (2.66, 0, 0.92), (0.03, 0.90, 0.03), chrome_mat))
    parts.append(add_box("GrilleBottomBar", (2.66, 0, 0.44), (0.03, 0.90, 0.03), chrome_mat))
    return parts


def build_headlights(chrome_mat, lens_mat):
    parts = []
    for side, sy in (("L", 0.58), ("R", -0.58)):
        parts.append(add_sphere(f"HeadlightHousing{side}", (2.52, sy, 0.82),
                                0.14, chrome_mat, scale=(1.3, 1.0, 0.5)))
        parts.append(add_sphere(f"HeadlightLens{side}", (2.60, sy, 0.82),
                                0.11, lens_mat, scale=(1.1, 0.9, 0.45)))
        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.09, minor_radius=0.012, major_segments=24, minor_segments=8,
            location=(2.62, sy, 0.82), rotation=(0, math.pi / 2, 0))
        ring = bpy.context.active_object
        ring.name = f"HeadlightRing{side}"
        finish_object(ring, chrome_mat, smooth=True)
        parts.append(ring)
    return parts


def build_taillights(chrome_mat, tail_mat):
    parts = [add_box("TaillightBar", (-2.62, 0, 0.94), (0.05, 1.45, 0.06), tail_mat)]
    parts.append(add_box("TaillightChrome", (-2.64, 0, 0.88), (0.03, 1.45, 0.02), chrome_mat))
    return parts


def build_trim(chrome_mat):
    parts = []
    for sy in (0.99, -0.99):
        parts.append(add_box(f"SideTrim{sy}", (0, sy, 0.95), (3.6, 0.02, 0.03), chrome_mat))
        parts.append(add_box(f"WindowTrim{sy}", (-0.1, sy * 0.92, 1.08), (2.4, 0.02, 0.03), chrome_mat))
        parts.append(add_box(f"DoorHandle{sy}", (0.3, sy, 1.02), (0.22, 0.02, 0.03), chrome_mat))
    return parts


def build_exhausts(chrome_mat, dark_mat):
    parts = []
    for sy in (0.55, -0.55):
        parts.append(add_cylinder(f"Exhaust{sy}", (-2.58, sy, 0.45), 0.055, 0.28,
                                  chrome_mat, rotation=(0, math.pi / 2, 0)))
        parts.append(add_cylinder(f"ExhaustInner{sy}", (-2.70, sy, 0.45), 0.04, 0.05,
                                  dark_mat, rotation=(0, math.pi / 2, 0)))
    return parts


def build_mirrors(chrome_mat, paint_mat):
    parts = []
    for sy in (1.02, -1.02):
        parts.append(add_cylinder(f"MirrorStalk{sy}", (1.15, sy * 0.95, 1.12),
                                  0.02, 0.12, chrome_mat))
        parts.append(add_box(f"Mirror{sy}", (1.15, sy, 1.16), (0.10, 0.16, 0.08), paint_mat))
    return parts


def build_wood_deck(wood_mat, chrome_mat):
    parts = [add_box("WoodDeck", (-1.95, 0, 1.10), (1.15, 1.25, 0.02), wood_mat)]
    for i in range(5):
        y = -0.48 + i * 0.24
        parts.append(add_box(f"WoodStrip{i}", (-1.95, y, 1.12), (1.15, 0.02, 0.005), chrome_mat))
    return parts


def build_interior(leather_mat, dark_mat, screen_mat=None):
    parts = []
    for sy in (0.38, -0.38):
        parts.append(add_box(f"SeatBase{sy}", (0.15, sy, 0.62), (0.55, 0.50, 0.12), leather_mat))
        parts.append(add_box(f"SeatBack{sy}", (-0.25, sy, 0.92), (0.12, 0.50, 0.55),
                             leather_mat, rotation=(0, -0.25, 0)))
        parts.append(add_box(f"Headrest{sy}", (-0.30, sy, 1.28), (0.10, 0.28, 0.14), leather_mat))
    parts.append(add_box("CenterConsole", (0.45, 0, 0.75), (0.70, 0.22, 0.18), dark_mat))
    parts.append(add_box("Dashboard", (1.05, 0, 1.02), (0.25, 1.30, 0.18), dark_mat))
    if screen_mat:
        parts.append(add_box("Infotainment", (0.95, 0, 1.12), (0.04, 0.55, 0.20), screen_mat))
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.19, minor_radius=0.02, major_segments=24, minor_segments=8,
        location=(0.85, 0.38, 1.02), rotation=(0.4, 0, 0))
    wheel = bpy.context.active_object
    wheel.name = "SteeringWheel"
    finish_object(wheel, dark_mat, smooth=True)
    parts.append(wheel)
    return parts


# ---------------------------------------------------------------- studio / kamera
def look_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def build_studio():
    # Zemin
    bpy.ops.mesh.primitive_plane_add(size=24, location=(0, 0, 0))
    ground = bpy.context.active_object
    ground.name = "StudioGround"
    finish_object(ground, make_simple_material("GroundMat", (0.05, 0.05, 0.06), roughness=0.5))
    # Dunya (koyu studio)
    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.02, 0.02, 0.025, 1.0)
        bg.inputs["Strength"].default_value = 1.0
    # Hedef empty (isik/kamera icin)
    target = bpy.data.objects.new("AimTarget", None)
    bpy.context.collection.objects.link(target)
    target.location = (0, 0, 0.7)
    # Isiklar: Key / Fill / Rim / Top softbox
    lights = [
        ("KeyLight", (4.5, -4.0, 5.0), 900, 4.0),
        ("FillLight", (-4.0, 4.0, 3.0), 350, 5.0),
        ("RimLight", (-5.0, 0.0, 4.0), 700, 3.0),
        ("TopSoftbox", (0.0, 0.0, 6.0), 600, 6.0),
    ]
    for name, loc, energy, size in lights:
        data = bpy.data.lights.new(name=name, type="AREA")
        data.energy = energy
        data.shape = "DISK"
        data.size = size
        obj = bpy.data.objects.new(name=name, object_data=data)
        bpy.context.collection.objects.link(obj)
        obj.location = loc
        look_at(obj, (0, 0, 0.7))
    # Kamera: 3/4 on gorunum
    cam_data = bpy.data.cameras.new(name="CarCamera")
    cam_data.lens = 50
    cam = bpy.data.objects.new(name="CarCamera", object_data=cam_data)
    bpy.context.collection.objects.link(cam)
    cam.location = (5.8, -4.6, 2.3)
    look_at(cam, (0, 0, 0.7))
    bpy.context.scene.camera = cam
    return cam


def setup_render(samples, output_path):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    try:
        scene.cycles.use_denoising = True
    except Exception:
        pass
    try:
        scene.cycles.use_motion_blur = False
    except Exception:
        pass
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = output_path


# ---------------------------------------------------------------- ana akis
def build_car():
    clear_scene()
    paint = make_paint_material("BodyPaint", (0.02, 0.05, 0.18))  # metalik lacivert
    paint2 = make_paint_material("BodyPaintSatin", (0.08, 0.08, 0.10),
                                 metallic=0.6, roughness=0.35, coat_weight=0.5)
    chrome = make_metal_material("Chrome", (0.95, 0.95, 0.97), roughness=0.06)
    titanium = make_metal_material("DarkTitanium", (0.15, 0.15, 0.17), roughness=0.35)
    glass = make_glass_material("Glass")
    tire = make_simple_material("Tire", (0.02, 0.02, 0.02), roughness=0.9)
    leather = make_simple_material("Leather", (0.08, 0.05, 0.04), roughness=0.7)
    wood = make_paint_material("WoodDeckMat", (0.35, 0.18, 0.08),
                               metallic=0.0, roughness=0.35, coat_weight=0.8, coat_roughness=0.15)
    headlight = make_emission_material("HeadlightLens", (1.0, 0.95, 0.85), strength=4.0)
    tail = make_emission_material("Taillight", (1.0, 0.05, 0.05), strength=3.0)
    engine_mat = make_metal_material("EngineBlock", (0.12, 0.12, 0.13), roughness=0.5)
    screen = make_emission_material("InfotainmentScreen", (0.2, 0.5, 0.8), strength=1.5)

    build_body(paint)
    build_glass(glass)
    build_hood(paint)
    build_engine(engine_mat, titanium, chrome)
    for (sx, sy), wname in (((WHEEL_X, WHEEL_Y), "WheelFL"), ((WHEEL_X, -WHEEL_Y), "WheelFR"),
                            ((-WHEEL_X, WHEEL_Y), "WheelRL"), ((-WHEEL_X, -WHEEL_Y), "WheelRR")):
        location = (sx, sy, WHEEL_RADIUS)
        parts = build_wheel(wname, location, tire, chrome, titanium)
        # Preview loop in Blender; Godot drives the same axes from actual speed.
        pivot = bpy.data.objects.new(wname + "_SpinPivot", None)
        bpy.context.collection.objects.link(pivot)
        pivot.location = location
        # Resolve the pivot's world matrix before preserving each part's transform.
        bpy.context.view_layer.update()
        for part in parts:
            world = part.matrix_world.copy()
            part.parent = pivot
            part.matrix_world = world
        pivot.rotation_mode = "XYZ"
        pivot.rotation_euler.y = 0.0
        pivot.keyframe_insert(data_path="rotation_euler", index=1, frame=1)
        pivot.rotation_euler.y = 2.0 * math.pi
        pivot.keyframe_insert(data_path="rotation_euler", index=1, frame=25)
        pivot.rotation_euler.y = 0.0
    build_grille(chrome, titanium)
    build_headlights(chrome, headlight)
    build_taillights(chrome, tail)
    build_trim(chrome)
    build_exhausts(chrome, titanium)
    build_mirrors(chrome, paint2)
    build_wood_deck(wood, chrome)
    build_interior(leather, titanium, screen)
    build_studio()
    print("[luxury_car] Arac insa edildi.")


def export_glb(filepath):
    """Govde-only .glb export eder (tekerlekler haric - Godot'ta ayri animasyonlu)."""
    os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    count = 0
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH" and not obj.name.startswith("Wheel") and obj.name != "StudioGround":
            obj.select_set(True)
            count += 1
    print(f"[luxury_car] Export secimi: {count} obje (tekerlekler haric)")
    bpy.ops.export_scene.gltf(
        filepath=filepath, export_format="GLB",
        use_selection=True, export_apply=True, export_yup=True)
    print(f"[luxury_car] glTF export: {filepath}")



def export_wheel_glb(filepath):
    """Export a reusable detailed wheel centred on its axle (Blender Y)."""
    parts = build_wheel("WheelAsset", (0, 0, 0),
                        bpy.data.materials["Tire"], bpy.data.materials["Chrome"],
                        bpy.data.materials["DarkTitanium"])
    bpy.ops.object.select_all(action="DESELECT")
    for obj in parts:
        obj.select_set(True)
    bpy.ops.export_scene.gltf(filepath=filepath, export_format="GLB",
                              use_selection=True, export_apply=True, export_yup=True,
                              export_animations=False)
    for obj in parts:
        bpy.data.objects.remove(obj, do_unlink=True)


def main():
    argv = sys.argv
    args = argv[argv.index("--") + 1:] if "--" in argv else []
    parser = argparse.ArgumentParser(description="Luks GT arac ureteci (kodla)")
    parser.add_argument("--render", action="store_true")
    parser.add_argument("--render-output", default=None)
    parser.add_argument("--samples", type=int, default=64)
    parser.add_argument("--output-dir", default=None)
    parser.add_argument("--no-export", action="store_true")
    parser.add_argument("--seed", type=int, default=42)
    opts = parser.parse_args(args)

    root = repo_root()
    out_dir = opts.output_dir or os.path.join(root, "blender", "assets")
    os.makedirs(out_dir, exist_ok=True)

    print(f"[luxury_car] Blender {bpy.app.version_string}")
    build_car()

    blend_path = os.path.join(out_dir, "luxury_gt.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"[luxury_car] Kaydedildi: {blend_path}")

    if not opts.no_export:
        glb_path = os.path.join(out_dir, "luxury_gt.glb")
        export_glb(glb_path)
        wheel_path = os.path.join(out_dir, "luxury_wheel.glb")
        export_wheel_glb(wheel_path)
        # Godot tarafina kopyala
        game_dir = os.path.join(root, "game", "assets")
        os.makedirs(game_dir, exist_ok=True)
        shutil.copy2(glb_path, os.path.join(game_dir, "luxury_gt.glb"))
        shutil.copy2(wheel_path, os.path.join(game_dir, "luxury_wheel.glb"))
        print("[luxury_car] Godot assets kopyalandi.")

    if opts.render:
        render_out = opts.render_output or os.path.join(root, "render", "luxury_gt_")
        os.makedirs(os.path.dirname(os.path.abspath(render_out)), exist_ok=True)
        setup_render(opts.samples, render_out)
        bpy.ops.render.render(write_still=True)
        print(f"[luxury_car] Render tamam: {render_out}")

    print("[luxury_car] TAMAM")


if __name__ == "__main__":
    main()
