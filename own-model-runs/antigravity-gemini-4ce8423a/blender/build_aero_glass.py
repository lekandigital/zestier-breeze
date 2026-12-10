#!/usr/bin/env python3
"""
Build the 3D beveled Aero liquid-glass scene in Blender 5.1.2, export aero-glass.glb,
and bake GPU-raytraced Cycles OPTIX optical maps (refraction UV offset + studio specular/gloss)
for live Three.js WebGL2 rendering.
"""

import math
import os
import struct
import zlib
from pathlib import Path
import bpy
import bmesh
import numpy as np

W, H = 1535, 1024
OUT_ASSETS = Path(__file__).resolve().parents[1] / "assets"
TMP_DIR = Path("/tmp/aero_blender_bake")
TMP_DIR.mkdir(parents=True, exist_ok=True)
OUT_ASSETS.mkdir(parents=True, exist_ok=True)

# (name, x, y, w, h, radius, bevel_w, thick, z_base, ior)
PANELS = [
    ("shell",        382.0,  24.0, 1104.0, 978.0, 35.0, 11.0, 6.0,  0.0, 1.48),
    ("nav",           26.0,  26.0,  337.0, 807.5, 38.0,  9.5, 6.0,  2.0, 1.48),
    ("profile",       30.0, 885.5,  332.0, 103.5, 30.0,  8.5, 5.5,  2.0, 1.48),
    ("search",      1046.0,  42.0,  349.0,  42.0, 21.0,  6.2, 6.5,  9.0, 1.52),
    ("gear",        1409.0,  40.0,   46.0,  46.0, 23.0,  6.0, 5.5,  9.0, 1.50),
    ("composer",     397.0,  96.0,  697.0, 162.0, 22.0,  7.5, 5.0,  8.0, 1.46),
    ("feed",         397.0, 271.0,  697.0, 729.0, 22.0,  7.5, 5.0,  8.0, 1.46),
    ("sidebar",     1108.0, 101.5,  358.0, 731.0, 20.0,  8.2, 5.0,  8.0, 1.46),
    ("footer",      1108.0, 847.0,  358.0, 132.0, 20.0,  7.5, 5.5,  8.0, 1.48),
    ("featureCard", 1128.0, 177.0,  317.0, 133.0, 21.0,  7.0, 4.5, 14.5, 1.48),
    ("featureThumb",1140.0, 189.0,  106.0, 108.0, 16.0,  5.0, 4.0, 20.0, 1.48),
    ("audienceBtn",  835.0, 194.0,  136.0,  42.0, 21.0,  5.5, 4.0, 14.5, 1.46),
    ("postBtn",      983.0, 194.0,   90.0,  43.0, 21.5,  6.0, 4.5, 14.5, 1.46),
    ("showMore",    1403.0, 774.5,   36.0,  36.0, 18.0,  5.0, 4.5, 14.5, 1.48),
    ("gelHome",       52.0, 119.0,  287.0,  50.0, 25.0,  7.0, 5.0, 10.0, 1.50),
    ("gelCompose",    52.0, 741.0,  279.0,  59.0, 29.5,  7.2, 5.0, 10.0, 1.50),
]

# (name, cx, cy, r, mode)
DROPLETS = [
    ("drop_nav_blue",    309.0, 257.5, 13.5, 1),
    ("drop_nav_mid",     278.5, 640.5, 15.5, 0),
    ("drop_nav_small",   329.5, 679.5,  7.0, 0),
    ("drop_grass_1",     141.5, 857.0, 14.5, 0),
    ("drop_grass_2",     235.0, 867.0, 11.5, 0),
    ("drop_top_left",     23.0,  34.0,  8.5, 0),
    ("drop_right_top",  1511.5, 217.0,  9.5, 0),
    ("drop_right_mid",  1506.5, 369.5, 18.0, 0),
    ("drop_right_tiny", 1503.0, 451.0,  5.5, 0),
    ("drop_right_low",  1510.5, 869.5, 17.5, 0),
    ("drop_side_1",     1431.0, 131.0,  8.0, 2),
    ("drop_side_2",     1454.0, 154.5, 10.0, 2),
    ("drop_nav_tiny",     85.5, 800.0,  4.0, 2),
    ("drop_bot_left",     24.0, 996.0,  6.0, 0),
]


def rounded_rect_loop(cx, cy, w, h, r, inset=0.0, segs_corner=24):
    """Return 2D CCW points (x, y, nx, ny) around a rounded rect centered at (cx, cy) in Blender XY."""
    hw = max(0.5, w * 0.5 - inset)
    hh = max(0.5, h * 0.5 - inset)
    rad = max(0.2, min(r - inset, hw, hh))
    ix = hw - rad
    iy = hh - rad
    # 4 corner centers in CCW order: TR, TL, BL, BR
    corners = [
        (cx + ix, cy + iy, 0.0, math.pi * 0.5),
        (cx - ix, cy + iy, math.pi * 0.5, math.pi),
        (cx - ix, cy - iy, math.pi, math.pi * 1.5),
        (cx + ix, cy - iy, math.pi * 1.5, math.pi * 2.0),
    ]
    pts = []
    for ox, oy, a0, a1 in corners:
        for i in range(segs_corner + 1):
            a = a0 + (a1 - a0) * (i / segs_corner)
            nx, ny = math.cos(a), math.sin(a)
            pts.append((ox + rad * nx, oy + rad * ny, nx, ny))
    return pts


def create_beveled_slab(name, x, y, w, h, r, bevel_w, thick, z_base):
    """Create a 3D rounded beveled glass lens slab with smooth analytical normals."""
    cx = x + w * 0.5
    cy = H - (y + h * 0.5)
    half_t = thick * 0.5
    z_mid = z_base + half_t

    # Build shallow convex optical lens profile (max edge tilt ~36 deg to stay inside glass critical angle)
    steps = 7
    rings = []
    for i in range(steps + 1):
        t = i / steps  # 0 (inner top) -> 1 (outer rim)
        theta = t * (math.pi * 0.5)
        inset = bevel_w * (1.0 - math.sin(theta))
        dz = half_t * math.cos(theta)
        slope = 0.62 * math.sin(theta)
        nz = math.sqrt(max(1.0 - slope * slope, 0.05))
        rings.append((inset, dz, slope, nz))
    for i in range(1, steps + 1):
        t = i / steps
        theta = t * (math.pi * 0.5)
        inset = bevel_w * (1.0 - math.cos(theta))
        dz = -half_t * math.sin(theta)
        slope = 0.62 * math.cos(theta)
        nz = -math.sqrt(max(1.0 - slope * slope, 0.05))
        rings.append((inset, dz, slope, nz))

    bm = bmesh.new()
    ring_verts = []
    ring_normals = []
    for inset, dz, nxy, nz in rings:
        loop = rounded_rect_loop(cx, cy, w, h, r, inset=inset, segs_corner=20)
        verts = []
        norms = []
        for px, py, nx, ny in loop:
            v = bm.verts.new((px, py, z_mid + dz))
            verts.append(v)
            norms.append((nx * nxy, ny * nxy, nz))
        ring_verts.append(verts)
        ring_normals.append(norms)

    bm.verts.ensure_lookup_table()
    n_pts = len(ring_verts[0])
    n_rings = len(ring_verts)

    # Side & bevel quads
    for ri in range(n_rings - 1):
        r0 = ring_verts[ri]
        r1 = ring_verts[ri + 1]
        for pi in range(n_pts):
            pn = (pi + 1) % n_pts
            f = bm.faces.new((r0[pi], r1[pi], r1[pn], r0[pn]))
            f.smooth = True

    # Top & bottom flat cap faces (top ring 0, bottom ring -1)
    top_cap = bm.faces.new(ring_verts[0])
    top_cap.smooth = False
    bot_cap = bm.faces.new(list(reversed(ring_verts[-1])))
    bot_cap.smooth = False

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    # Apply exact analytical normals per loop for zero bevel creasing
    loop_normals = []
    all_norms = []
    for ri in range(n_rings):
        all_norms.extend(ring_normals[ri])
    for poly in mesh.polygons:
        if len(poly.vertices) > 4 and poly.normal.z > 0.9:
            for _ in poly.loop_indices:
                loop_normals.append((0.0, 0.0, 1.0))
        elif len(poly.vertices) > 4 and poly.normal.z < -0.9:
            for _ in poly.loop_indices:
                loop_normals.append((0.0, 0.0, -1.0))
        else:
            for li in poly.loop_indices:
                vi = mesh.loops[li].vertex_index
                loop_normals.append(all_norms[vi])

    mesh.normals_split_custom_set(loop_normals)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def create_droplet(name, cx, cy, r):
    """Create a flattened smooth 3D sessile droplet dome."""
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=32, ring_count=18, radius=r,
        location=(cx, H - cy, 24.0)
    )
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (1.0, 1.0, 0.36)
    bpy.ops.object.shade_smooth()
    return obj


def setup_cycles_gpu():
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'OPTIX'
    prefs.get_devices()
    for dev in prefs.devices:
        dev.use = (dev.type == 'OPTIX')
    scene.cycles.device = 'GPU'
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.use_denoising = True
    scene.render.resolution_x = W
    scene.render.resolution_y = H
    scene.render.resolution_percentage = 100
    scene.render.pixel_aspect_x = 1.0
    scene.render.pixel_aspect_y = 1.0


def build_uv_material():
    mat = bpy.data.materials.new("UVPlaneMat")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    div_x = nt.nodes.new("ShaderNodeMath")
    div_x.operation = 'DIVIDE'
    div_x.inputs[1].default_value = float(W)
    div_y = nt.nodes.new("ShaderNodeMath")
    div_y.operation = 'DIVIDE'
    div_y.inputs[1].default_value = float(H)
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(geom.outputs["Position"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], div_x.inputs[0])
    nt.links.new(sep.outputs["Y"], div_y.inputs[0])
    nt.links.new(div_x.outputs["Value"], comb.inputs["X"])
    nt.links.new(div_y.outputs["Value"], comb.inputs["Y"])
    nt.links.new(comb.outputs["Vector"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def build_pure_refract_material(ior):
    mat = bpy.data.materials.new(f"Refract_{ior}")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    refr = nt.nodes.new("ShaderNodeBsdfRefraction")
    refr.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    refr.inputs["Roughness"].default_value = 0.0
    refr.inputs["IOR"].default_value = ior
    # Front-face single optical lens refraction so backfaces never trigger TIR blackout
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geom.outputs["Backfacing"], mix.inputs["Fac"])
    nt.links.new(refr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(transp.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def build_studio_gloss_material(ior, roughness=0.04, strength=1.0):
    mat = bpy.data.materials.new(f"StudioGloss_{ior}_{roughness}")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    glossy = nt.nodes.new("ShaderNodeBsdfGlossy")
    glossy.inputs["Color"].default_value = (0.86 * strength, 0.96 * strength, 1.0 * strength, 1.0)
    glossy.inputs["Roughness"].default_value = roughness

    # Mask reflection strictly to curved 3D bevels & grazing angles (flat Z caps = 0.0 zero haze)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.48
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.05
    mr.inputs["From Max"].default_value = 0.42
    mr.inputs["To Min"].default_value = 0.0
    mr.inputs["To Max"].default_value = 0.92
    mr.clamp = True
    nt.links.new(lw.outputs["Facing"], mr.inputs["Value"])

    mix_front = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mr.outputs["Result"], mix_front.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix_front.inputs[1])
    nt.links.new(glossy.outputs["BSDF"], mix_front.inputs[2])

    mix_back = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geom.outputs["Backfacing"], mix_back.inputs["Fac"])
    nt.links.new(mix_front.outputs["Shader"], mix_back.inputs[1])
    nt.links.new(transp.outputs["BSDF"], mix_back.inputs[2])
    nt.links.new(mix_back.outputs["Shader"], out.inputs["Surface"])
    return mat


def add_area_light(name, x, y, z, rx_deg, ry_deg, rz_deg, size_x, size_y, energy, color=(0.88, 0.96, 1.0)):
    ldata = bpy.data.lights.new(name=name, type='AREA')
    ldata.shape = 'RECTANGLE'
    ldata.size = size_x
    ldata.size_y = size_y
    ldata.energy = energy
    ldata.color = color
    lobj = bpy.data.objects.new(name, ldata)
    lobj.location = (x, H - y, z)
    lobj.rotation_euler = (math.radians(rx_deg), math.radians(ry_deg), math.radians(rz_deg))
    bpy.context.collection.objects.link(lobj)
    return lobj


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    setup_cycles_gpu()

    # Orthographic camera framing [0..1535, 0..1024]
    cam_data = bpy.data.cameras.new("AeroCam")
    cam_data.type = 'ORTHO'
    cam_data.ortho_scale = float(W)
    cam_data.sensor_fit = 'HORIZONTAL'
    cam_data.clip_start = 1.0
    cam_data.clip_end = 2000.0
    cam_obj = bpy.data.objects.new("AeroCam", cam_data)
    cam_obj.location = (W * 0.5, H * 0.5, 500.0)
    cam_obj.rotation_euler = (0.0, 0.0, 0.0)
    bpy.context.collection.objects.link(cam_obj)
    bpy.context.scene.camera = cam_obj

    # Create 3D beveled glass slabs
    slab_objs = []
    for name, x, y, w, h, r, bevel_w, thick, z_base, ior in PANELS:
        obj = create_beveled_slab(name, x, y, w, h, r, bevel_w, thick, z_base)
        slab_objs.append((obj, name, ior))

    # Create 3D water droplets
    drop_objs = []
    for name, cx, cy, r, mode in DROPLETS:
        obj = create_droplet(name, cx, cy, r)
        drop_objs.append((obj, name, mode))

    # Oversized UV emission backdrop plane so even steep refracted rays hit valid UV coordinates
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(W * 0.5, H * 0.5, -24.0))
    uv_plane = bpy.context.active_object
    uv_plane.name = "UVBackdrop"
    uv_plane.scale = (float(W * 2.5), float(H * 2.5), 1.0)
    bpy.ops.object.transform_apply(scale=True)
    uv_plane.data.materials.append(build_uv_material())

    # Assign initial refraction materials & export GLB of the real 3D glass scene
    refract_cache = {}
    for obj, name, ior in slab_objs:
        if ior not in refract_cache:
            refract_cache[ior] = build_pure_refract_material(ior)
        obj.data.materials.append(refract_cache[ior])
    drop_mat = build_pure_refract_material(1.333)
    for obj, _, _ in drop_objs:
        obj.data.materials.append(drop_mat)

    uv_plane.hide_render = True
    bpy.ops.export_scene.gltf(
        filepath=str(OUT_ASSETS / "aero-glass.glb"),
        export_format='GLB',
        use_selection=False,
    )
    uv_plane.hide_render = False

    # === PASS 1: Cycles OPTIX 32-bit Float Refraction Offset Map ===
    scene = bpy.context.scene
    scene.view_settings.view_transform = 'Raw'
    scene.render.image_settings.file_format = 'OPEN_EXR'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.render.image_settings.color_depth = '32'
    scene.cycles.samples = 48
    scene.cycles.max_bounces = 10
    scene.cycles.transmission_bounces = 10
    scene.cycles.transparent_max_bounces = 10
    scene.cycles.use_denoising = False
    scene.render.film_transparent = False

    raw_refract_path = TMP_DIR / "refract32.exr"
    scene.render.filepath = str(raw_refract_path)
    bpy.ops.render.render(write_still=True)

    # Read 32-bit float refracted UV coordinates directly via Blender's image buffer
    img = bpy.data.images.load(str(raw_refract_path))
    arr = np.array(img.pixels[:], dtype=np.float32).reshape(H, W, 4)
    # Blender image buffer row 0 is bottom (v=0), flip to top-down PNG orientation
    arr = arr[::-1, :, :]
    xs = (np.arange(W, dtype=np.float32) + 0.5) / W
    ys = 1.0 - (np.arange(H, dtype=np.float32) + 0.5) / H
    u0, v0 = np.meshgrid(xs, ys)
    dx = (arr[:, :, 0] - u0) * W
    dy = -(arr[:, :, 1] - v0) * H
    mag = np.hypot(dx, dy)

    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgba[:, :, 0] = np.clip(np.round(128.0 + dx * 5.0), 0, 255).astype(np.uint8)
    rgba[:, :, 1] = np.clip(np.round(128.0 + dy * 5.0), 0, 255).astype(np.uint8)
    rgba[:, :, 2] = np.clip(np.round(mag * 12.0), 0, 255).astype(np.uint8)
    rgba[:, :, 3] = 255

    def png_chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))

    raw_rows = b"".join(b"\x00" + rgba[row].tobytes() for row in range(H))
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 6, 0, 0, 0)
    (OUT_ASSETS / "aero-refract.png").write_bytes(
        b"\x89PNG\r\n\x1a\n" + png_chunk(b"IHDR", ihdr) + png_chunk(b"IDAT", zlib.compress(raw_rows, 6)) + png_chunk(b"IEND", b"")
    )
    bpy.data.images.remove(img)

    # === PASS 2: Cycles OPTIX Studio Specular / Gloss / Rim Reflection Map ===
    uv_plane.hide_render = True
    world = bpy.data.worlds.new("AeroStudioDome")
    scene.world = world
    world.use_nodes = True
    w_nt = world.node_tree
    w_nt.nodes.clear()
    w_out = w_nt.nodes.new("ShaderNodeOutputWorld")
    w_bg = w_nt.nodes.new("ShaderNodeBackground")
    w_tc = w_nt.nodes.new("ShaderNodeTexCoord")
    w_sep = w_nt.nodes.new("ShaderNodeSeparateXYZ")
    # Studio horizon + upper sky softbox band in reflection space so oblique 3D bevel rays catch bright light
    w_ramp = w_nt.nodes.new("ShaderNodeValToRGB")
    elems = w_ramp.color_ramp.elements
    elems[0].position = 0.00
    elems[0].color = (0.18, 0.56, 0.92, 1.0)
    elems[1].position = 0.50
    elems[1].color = (0.85, 0.97, 1.00, 1.0)
    e2 = w_ramp.color_ramp.elements.new(0.82)
    e2.color = (0.45, 0.80, 1.00, 1.0)
    # Map Y component of world ray dir (-1..1 -> 0..1) so top & bottom studio arcs glow
    w_map = w_nt.nodes.new("ShaderNodeMapRange")
    w_map.inputs["From Min"].default_value = -0.8
    w_map.inputs["From Max"].default_value = 0.9
    w_map.inputs["To Min"].default_value = 0.0
    w_map.inputs["To Max"].default_value = 1.0
    w_nt.links.new(w_tc.outputs["Generated"], w_sep.inputs["Vector"])
    nt_w_link = w_nt.links
    nt_w_link.new(w_sep.outputs["Y"], w_map.inputs["Value"])
    nt_w_link.new(w_map.outputs["Result"], w_ramp.inputs["Fac"])
    nt_w_link.new(w_ramp.outputs["Color"], w_bg.inputs["Color"])
    w_bg.inputs["Strength"].default_value = 1.15
    nt_w_link.new(w_bg.outputs["Background"], w_out.inputs["Surface"])
    # Camera sees transparent black; glossy glass bevels reflect the luminous sky studio dome!
    world.cycles_visibility.camera = False
    world.cycles_visibility.transmission = True
    world.cycles_visibility.diffuse = False
    world.cycles_visibility.glossy = True

    # Swap slab materials to Fresnel studio gloss (clean additive reflection over transparent)
    gloss_clear = build_studio_gloss_material(1.55, roughness=0.04, strength=1.0)
    gloss_frost = build_studio_gloss_material(1.48, roughness=0.16, strength=0.65)
    gloss_drop = build_studio_gloss_material(1.38, roughness=0.02, strength=1.15)
    for obj, name, _ in slab_objs:
        obj.data.materials.clear()
        if name in ("composer", "feed", "sidebar"):
            obj.data.materials.append(gloss_frost)
        else:
            obj.data.materials.append(gloss_clear)
    for obj, _, _ in drop_objs:
        obj.data.materials.clear()
        obj.data.materials.append(gloss_drop)

    # Studio softboxes positioned to match reference.png specular shoulders & crown glow
    add_area_light("SunCrown",        900.0,   10.0, 220.0,  58.0,  0.0,   0.0, 420.0, 120.0, 2.2e5, (0.88, 0.97, 1.0))
    add_area_light("NavTopSoftbox",   220.0,   40.0, 240.0,  50.0, -8.0,   0.0, 340.0, 140.0, 1.4e5, (0.90, 0.98, 1.0))
    add_area_light("PillLeftRim",    1010.0,   28.0, 180.0,  54.0, 20.0,   0.0, 200.0,  80.0, 1.0e5, (0.92, 0.98, 1.0))
    add_area_light("PillRightRim",   1430.0,  110.0, 160.0, -48.0, 24.0,  15.0, 180.0,  90.0, 9.0e4, (0.88, 0.97, 1.0))
    add_area_light("FeatureDiag",    1460.0,  150.0, 180.0,  40.0, 35.0, -35.0, 190.0,  90.0, 1.1e5, (0.94, 0.99, 1.0))
    add_area_light("ProfileEdge",     280.0,  995.0, 190.0, -52.0, 12.0,   0.0, 360.0, 110.0, 1.1e5, (0.90, 0.98, 1.0))

    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.view_settings.view_transform = 'Standard'
    scene.render.image_settings.color_depth = '8'
    scene.cycles.samples = 64
    scene.cycles.use_denoising = True
    scene.render.film_transparent = True
    scene.render.filepath = str(OUT_ASSETS / "aero-cycles-gloss.png")
    bpy.ops.render.render(write_still=True)
    print("Blender Cycles OPTIX renders complete:", OUT_ASSETS / "aero-refract.png", OUT_ASSETS / "aero-cycles-gloss.png")


if __name__ == "__main__":
    main()
