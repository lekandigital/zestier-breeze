import math
import os
import struct
import sys
import zlib
import bpy
import bmesh
import numpy as np
from mathutils import Vector

OUT_ASSETS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src", "assets"))
OUT_BLENDER = os.path.abspath(os.path.dirname(__file__))
os.makedirs(OUT_ASSETS, exist_ok=True)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def setup_cycles(samples=64, res_x=512, res_y=512, raw=False):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for dev in prefs.devices:
        dev.use = (dev.type == "OPTIX")
    scene.cycles.device = "GPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 6
    scene.cycles.transmission_bounces = 8
    scene.cycles.transparent_max_bounces = 4
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "8"
    scene.display_settings.display_device = "sRGB"
    if raw:
        scene.render.image_settings.file_format = "OPEN_EXR"
        scene.render.image_settings.color_mode = "RGBA"
        scene.render.image_settings.color_depth = "32"
        scene.render.dither_intensity = 0.0
    else:
        scene.render.image_settings.file_format = "PNG"
        scene.render.image_settings.color_mode = "RGBA"
        scene.render.image_settings.color_depth = "8"
    return scene


def write_linear_png_from_exr(exr_path, png_path):
    img = bpy.data.images.load(exr_path, check_existing=False)
    w, h = img.size[0], img.size[1]
    arr = np.array(img.pixels[:], dtype=np.float32).reshape((h, w, 4))
    # Blender pixel buffer is bottom-up; flip vertically for standard top-down PNG
    arr = np.flipud(arr)
    arr_u8 = np.clip(np.rint(arr * 255.0), 0, 255).astype(np.uint8)
    bpy.data.images.remove(img)
    if os.path.exists(exr_path):
        os.remove(exr_path)

    def png_chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw_rows = b"".join(b"\x00" + arr_u8[y].tobytes() for y in range(h))
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    png_bytes = (
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", ihdr)
        + png_chunk(b"IDAT", zlib.compress(raw_rows, level=6))
        + png_chunk(b"IEND", b"")
    )
    with open(png_path, "wb") as f:
        f.write(png_bytes)


def make_ortho_camera(name="Cam", ortho_scale=4.0, loc=(0.0, 0.0, 5.0)):
    cam_data = bpy.data.cameras.new(name)
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = ortho_scale
    cam_obj = bpy.data.objects.new(name, cam_data)
    bpy.context.collection.objects.link(cam_obj)
    cam_obj.location = loc
    cam_obj.rotation_euler = (0.0, 0.0, 0.0)
    bpy.context.scene.camera = cam_obj
    return cam_obj


def create_droplet_mesh(name, center_xy, rx, ry, height, sag=0.0, asym=0.0, rings=56, segs=96):
    bm = bmesh.new()
    cx, cy = center_xy

    center_v = bm.verts.new((cx, cy + sag * 0.08, height))
    ring_verts = []

    for ir in range(1, rings + 1):
        t = ir / rings  # 0..1 radial
        # Smooth hemispherical profile with gentle meniscus skirt at outer rim
        if t < 0.90:
            u = t / 0.90
            z = height * math.sqrt(max(0.0, 1.0 - u * u * 0.94))
        else:
            # Smooth meniscus ease from u=1 down to z=0
            s = (t - 0.90) / 0.10
            z_edge = height * math.sqrt(0.06)
            z = z_edge * 0.5 * (1.0 + math.cos(math.pi * s))

        row = []
        for iseg in range(segs):
            ang = 2.0 * math.pi * iseg / segs
            ca, sa = math.cos(ang), math.sin(ang)
            # Organic distortion: slight gravity sag toward -Y + subtle lobe
            r_mod = 1.0 + asym * (0.05 * math.cos(2.0 * ang - 0.7) + 0.03 * math.sin(3.0 * ang))
            y_sag = sag * (0.14 * (t ** 1.5) * max(0.0, -sa) - 0.06 * (t ** 2))
            x = cx + t * rx * r_mod * ca
            y = cy + t * ry * r_mod * sa + y_sag * ry
            row.append(bm.verts.new((x, y, z)))
        ring_verts.append(row)

    # Connect center fan
    first_row = ring_verts[0]
    for iseg in range(segs):
        bm.faces.new((center_v, first_row[iseg], first_row[(iseg + 1) % segs]))

    # Connect concentric rings
    for ir in range(len(ring_verts) - 1):
        r0 = ring_verts[ir]
        r1 = ring_verts[ir + 1]
        for iseg in range(segs):
            nseg = (iseg + 1) % segs
            bm.faces.new((r0[iseg], r1[iseg], r1[nseg], r0[nseg]))

    # Flat bottom cap so Cycles Glass BSDF encloses a clean refractive volume
    outer = ring_verts[-1]
    bm.faces.new(list(reversed(outer)))

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    for poly in mesh.polygons:
        poly.use_smooth = True

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def set_world_color(rgba):
    scene = bpy.context.scene
    if not scene.world:
        scene.world = bpy.data.worlds.new("World")
    scene.world.use_nodes = True
    nt = scene.world.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = rgba
    bg.inputs["Strength"].default_value = 1.0
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def make_normal_material():
    mat = bpy.data.materials.new("NormalMat")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    vec_mul = nt.nodes.new("ShaderNodeVectorMath")
    vec_mul.operation = "SCALE"
    vec_mul.inputs["Scale"].default_value = 0.5
    vec_add = nt.nodes.new("ShaderNodeVectorMath")
    vec_add.operation = "ADD"
    vec_add.inputs[1].default_value = (0.5, 0.5, 0.5)
    emit = nt.nodes.new("ShaderNodeEmission")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(geom.outputs["Normal"], vec_mul.inputs[0])
    nt.links.new(vec_mul.outputs["Vector"], vec_add.inputs[0])
    nt.links.new(vec_add.outputs["Vector"], emit.inputs["Color"])
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return mat


def make_mask_material(max_height=0.45):
    mat = bpy.data.materials.new("MaskMat")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep_pos = nt.nodes.new("ShaderNodeSeparateXYZ")
    div_h = nt.nodes.new("ShaderNodeMath")
    div_h.operation = "DIVIDE"
    div_h.inputs[1].default_value = max_height
    clamp_h = nt.nodes.new("ShaderNodeClamp")

    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.38

    # R = mask (1.0), G = thickness (z/max_height), B = fresnel/edge rim
    comb = nt.nodes.new("ShaderNodeCombineColor")
    comb.inputs["Red"].default_value = 1.0
    emit = nt.nodes.new("ShaderNodeEmission")
    out = nt.nodes.new("ShaderNodeOutputMaterial")

    nt.links.new(geom.outputs["Position"], sep_pos.inputs["Vector"])
    nt.links.new(sep_pos.outputs["Z"], div_h.inputs[0])
    nt.links.new(div_h.outputs["Value"], clamp_h.inputs["Value"])
    nt.links.new(clamp_h.outputs["Result"], comb.inputs["Green"])
    nt.links.new(lw.outputs["Facing"], comb.inputs["Blue"])
    nt.links.new(comb.outputs["Color"], emit.inputs["Color"])
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return mat


def make_water_glass_material():
    mat = bpy.data.materials.new("WaterGlass")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    glass = nt.nodes.new("ShaderNodeBsdfGlass")
    glass.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    glass.inputs["Roughness"].default_value = 0.08
    glass.inputs["IOR"].default_value = 1.333
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(glass.outputs["BSDF"], out.inputs["Surface"])
    return mat


def add_soft_light(name, loc, target_xy, energy, size_x, size_y=None, soft_falloff=True):
    ldata = bpy.data.lights.new(name, type="AREA")
    ldata.energy = energy
    ldata.shape = "ELLIPSE" if size_y else "DISK"
    ldata.size = size_x
    if size_y:
        ldata.size_y = size_y
    ldata.color = (1.0, 1.0, 1.0)
    if soft_falloff:
        ldata.use_nodes = True
        nt = ldata.node_tree
        emit = nt.nodes.get("Emission")
        geom = nt.nodes.new("ShaderNodeNewGeometry")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        # Soft radial falloff on area light surface using Geometry -> Parametric or Incoming
        # Use Dot product with normal to soften grazing rays
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.5
        inv = nt.nodes.new("ShaderNodeMath")
        inv.operation = "SUBTRACT"
        inv.inputs[0].default_value = 1.0
        nt.links.new(lw.outputs["Fresnel"], inv.inputs[1])
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        mul.inputs[1].default_value = 1.0
        nt.links.new(inv.outputs["Value"], mul.inputs[0])
        if emit:
            nt.links.new(mul.outputs["Value"], emit.inputs["Strength"])

    lobj = bpy.data.objects.new(name, ldata)
    bpy.context.collection.objects.link(lobj)
    lobj.location = loc
    direction = Vector((target_xy[0] - loc[0], target_xy[1] - loc[1], -loc[2]))
    lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return lobj


def render_droplet_atlas():
    # 4 droplet cells in ortho_scale=4.0 covering [-2,2]x[-2,2]
    # Top-left: (-1, +1), Top-right: (+1, +1), Bottom-left: (-1, -1), Bottom-right: (+1, -1)
    specs = [
        ("Drop0_Round", (-1.0, 1.0), 0.78, 0.78, 0.38, 0.0, 0.0),
        ("Drop1_Organic", (1.0, 1.0), 0.72, 0.80, 0.40, 0.16, 0.8),
        ("Drop2_SideBead", (-1.0, -1.0), 0.65, 0.82, 0.42, 0.12, 0.5),
        ("Drop3_Micro", (1.0, -1.0), 0.68, 0.68, 0.45, 0.04, 0.2),
    ]

    # 1. Normal map (RAW linear)
    clear_scene()
    scene = setup_cycles(samples=32, res_x=512, res_y=512, raw=True)
    make_ortho_camera("Cam", ortho_scale=4.0, loc=(0.0, 0.0, 5.0))
    set_world_color((0.5, 0.5, 1.0, 1.0))
    nmat = make_normal_material()
    for s in specs:
        obj = create_droplet_mesh(*s)
        obj.data.materials.append(nmat)
    exr_norm = os.path.join(OUT_BLENDER, "_tmp_norm.exr")
    scene.render.filepath = exr_norm
    bpy.ops.render.render(write_still=True)
    write_linear_png_from_exr(exr_norm, os.path.join(OUT_ASSETS, "droplet_normal.png"))

    # 2. Mask + thickness map (RAW linear)
    clear_scene()
    scene = setup_cycles(samples=32, res_x=512, res_y=512, raw=True)
    make_ortho_camera("Cam", ortho_scale=4.0, loc=(0.0, 0.0, 5.0))
    set_world_color((0.0, 0.0, 0.0, 1.0))
    mmat = make_mask_material(max_height=0.45)
    for s in specs:
        obj = create_droplet_mesh(*s)
        obj.data.materials.append(mmat)
    exr_mask = os.path.join(OUT_BLENDER, "_tmp_mask.exr")
    scene.render.filepath = exr_mask
    bpy.ops.render.render(write_still=True)
    write_linear_png_from_exr(exr_mask, os.path.join(OUT_ASSETS, "droplet_mask.png"))

    # 3. Neutral white-on-black specular + internal caustic glint map (sRGB)
    clear_scene()
    scene = setup_cycles(samples=96, res_x=512, res_y=512, raw=False)
    make_ortho_camera("Cam", ortho_scale=4.0, loc=(0.0, 0.0, 5.0))
    set_world_color((0.0, 0.0, 0.0, 1.0))

    # Pure black matte ground plane below droplets to catch internal bounce cleanly
    bpy.ops.mesh.primitive_plane_add(size=10.0, location=(0.0, 0.0, -0.002))
    gnd = bpy.context.active_object
    bmat = bpy.data.materials.new("BlackGround")
    bmat.use_nodes = True
    bsdf = bmat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.0, 0.0, 0.0, 1.0)
        bsdf.inputs["Roughness"].default_value = 1.0
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.0
    gnd.data.materials.append(bmat)

    wmat = make_water_glass_material()
    for s in specs:
        obj = create_droplet_mesh(*s)
        obj.data.materials.append(wmat)
    # Use clean uniform distant SUN + large soft studio dome lights (no cross-cell dot reflections!)
    sun_key = bpy.data.lights.new("SunKey", type="SUN")
    sun_key.energy = 3.2
    sun_key.angle = math.radians(16.0)
    sun_key.color = (1.0, 1.0, 1.0)
    sun_obj = bpy.data.objects.new("SunKey", sun_key)
    bpy.context.collection.objects.link(sun_obj)
    sun_obj.rotation_euler = (math.radians(38.0), math.radians(-32.0), 0.0)

    add_soft_light("TopRim", (0.0, 6.0, 3.5), (0.0, 0.0), energy=120.0, size_x=10.0, size_y=2.0)
    add_soft_light("LowerCaustic", (2.5, -5.0, 2.0), (0.0, 0.0), energy=85.0, size_x=9.0, size_y=2.5)

    scene.render.filepath = os.path.join(OUT_ASSETS, "droplet_glint.png")
    bpy.ops.render.render(write_still=True)


def render_starburst_flare():
    # Neutral monochrome optical starburst flare map (512x512)
    # Built as a smooth procedural optical emission plane in Cycles so rays & glow are silky-clean
    clear_scene()
    scene = setup_cycles(samples=32, res_x=512, res_y=512, raw=False)
    make_ortho_camera("Cam", ortho_scale=2.0, loc=(0.0, 0.0, 3.0))
    set_world_color((0.0, 0.0, 0.0, 1.0))

    bpy.ops.mesh.primitive_plane_add(size=2.0, location=(0.0, 0.0, 0.0))
    plane = bpy.context.active_object

    mat = bpy.data.materials.new("FlareMat")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    texcoord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(texcoord.outputs["Object"], sep.inputs["Vector"])

    # Compute x, y in [-1, 1]; r^2 = x^2 + y^2
    # Build via clean math nodes: core glow + horizontal spike + vertical spike + subtle 45-deg spikes
    def sq(sock):
        m = nt.nodes.new("ShaderNodeMath")
        m.operation = "MULTIPLY"
        nt.links.new(sock, m.inputs[0])
        nt.links.new(sock, m.inputs[1])
        return m.outputs["Value"]

    def absv(sock):
        m = nt.nodes.new("ShaderNodeMath")
        m.operation = "ABSOLUTE"
        nt.links.new(sock, m.inputs[0])
        return m.outputs["Value"]

    def addn(a, b):
        m = nt.nodes.new("ShaderNodeMath")
        m.operation = "ADD"
        nt.links.new(a, m.inputs[0])
        nt.links.new(b, m.inputs[1])
        return m.outputs["Value"]

    def mulc(a, c):
        m = nt.nodes.new("ShaderNodeMath")
        m.operation = "MULTIPLY"
        nt.links.new(a, m.inputs[0])
        m.inputs[1].default_value = c
        return m.outputs["Value"]

    def exp_decay(sock, k):
        m = nt.nodes.new("ShaderNodeMath")
        m.operation = "MULTIPLY"
        nt.links.new(sock, m.inputs[0])
        m.inputs[1].default_value = -k
        e = nt.nodes.new("ShaderNodeMath")
        e.operation = "EXPONENT"
        nt.links.new(m.outputs["Value"], e.inputs[0])
        return e.outputs["Value"]

    x = sep.outputs["X"]
    y = sep.outputs["Y"]
    x2 = sq(x)
    y2 = sq(y)
    r2 = addn(x2, y2)
    r = nt.nodes.new("ShaderNodeMath")
    r.operation = "SQRT"
    nt.links.new(r2, r.inputs[0])
    r_out = r.outputs["Value"]

    ax = absv(x)
    ay = absv(y)

    # Core + soft halo
    core = exp_decay(r_out, 14.0)
    halo = mulc(exp_decay(r_out, 4.5), 0.42)

    # Horizontal & vertical diffraction rays: exp(-|y|*38) * exp(-|x|*3.0)
    h_ray = nt.nodes.new("ShaderNodeMath")
    h_ray.operation = "MULTIPLY"
    nt.links.new(exp_decay(ay, 42.0), h_ray.inputs[0])
    nt.links.new(exp_decay(ax, 2.6), h_ray.inputs[1])

    v_ray = nt.nodes.new("ShaderNodeMath")
    v_ray.operation = "MULTIPLY"
    nt.links.new(exp_decay(ax, 42.0), v_ray.inputs[0])
    nt.links.new(exp_decay(ay, 3.8), v_ray.inputs[1])

    # Diagonal subtle micro-rays (|x-y| and |x+y|)
    d1 = nt.nodes.new("ShaderNodeMath")
    d1.operation = "SUBTRACT"
    nt.links.new(x, d1.inputs[0])
    nt.links.new(y, d1.inputs[1])
    d2 = addn(x, y)
    diag1 = nt.nodes.new("ShaderNodeMath")
    diag1.operation = "MULTIPLY"
    nt.links.new(exp_decay(absv(d1.outputs["Value"]), 48.0), diag1.inputs[0])
    nt.links.new(exp_decay(r_out, 6.0), diag1.inputs[1])
    diag2 = nt.nodes.new("ShaderNodeMath")
    diag2.operation = "MULTIPLY"
    nt.links.new(exp_decay(absv(d2), 48.0), diag2.inputs[0])
    nt.links.new(exp_decay(r_out, 6.0), diag2.inputs[1])

    total = addn(core, halo)
    total = addn(total, mulc(h_ray.outputs["Value"], 0.95))
    total = addn(total, mulc(v_ray.outputs["Value"], 0.72))
    total = addn(total, mulc(addn(diag1.outputs["Value"], diag2.outputs["Value"]), 0.35))

    # Smooth edge fade near plane border r -> 1.0
    fade = nt.nodes.new("ShaderNodeMapRange")
    fade.inputs["From Min"].default_value = 0.65
    fade.inputs["From Max"].default_value = 0.98
    fade.inputs["To Min"].default_value = 1.0
    fade.inputs["To Max"].default_value = 0.0
    nt.links.new(r_out, fade.inputs["Value"])

    final_val = nt.nodes.new("ShaderNodeMath")
    final_val.operation = "MULTIPLY"
    nt.links.new(total, final_val.inputs[0])
    nt.links.new(fade.outputs["Result"], final_val.inputs[1])

    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(final_val.outputs["Value"], emit.inputs["Strength"])

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    plane.data.materials.append(mat)

    scene.render.filepath = os.path.join(OUT_ASSETS, "flare_starburst.png")
    bpy.ops.render.render(write_still=True)


def render_pill_bevel_validation():
    # Look-dev validation render (1024x162) matching e7-glass-pill-search-bar.png proportions
    clear_scene()
    scene = setup_cycles(samples=64, res_x=1024, res_y=162, raw=False)
    make_ortho_camera("Cam", ortho_scale=10.24, loc=(0.0, 0.0, 5.0))
    set_world_color((0.02, 0.38, 0.80, 1.0))

    # Backdrop gradient plane behind the pill
    bpy.ops.mesh.primitive_plane_add(size=16.0, location=(0.0, 0.0, -1.0))
    bg_plane = bpy.context.active_object
    bg_mat = bpy.data.materials.new("BlueGrad")
    bg_mat.use_nodes = True
    nt = bg_mat.node_tree
    nt.nodes.clear()
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.04, 0.42, 0.82, 1.0)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (0.01, 0.30, 0.72, 1.0)
    emit = nt.nodes.new("ShaderNodeEmission")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Y"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], emit.inputs["Color"])
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    bg_plane.data.materials.append(bg_mat)

    # Create true semicircular capsule pill via bmesh (9.6 x 1.24, R=0.62)
    bm = bmesh.new()
    half_len = 4.8 - 0.62
    r_cap = 0.62
    profile_rings = [
        # (inset, z_off) forming dual-bevel profile: flat bottom -> outer bevel -> groove -> convex lens face
        (0.00, -0.14),
        (0.00, -0.05),
        (0.04, 0.04),
        (0.09, 0.11),
        (0.14, 0.095),
        (0.19, 0.125),
        (0.32, 0.145),
    ]
    n_arc = 28
    ring_loops = []
    for inset, z in profile_rings:
        rr = max(0.05, r_cap - inset)
        pts = []
        # Right semicircle (-pi/2 .. +pi/2)
        for i in range(n_arc + 1):
            a = -math.pi * 0.5 + math.pi * i / n_arc
            pts.append((half_len + rr * math.cos(a), rr * math.sin(a), z))
        # Left semicircle (+pi/2 .. 3pi/2)
        for i in range(n_arc + 1):
            a = math.pi * 0.5 + math.pi * i / n_arc
            pts.append((-half_len + rr * math.cos(a), rr * math.sin(a), z))
        ring_loops.append([bm.verts.new(p) for p in pts])

    m = len(ring_loops[0])
    for ir in range(len(ring_loops) - 1):
        r0, r1 = ring_loops[ir], ring_loops[ir + 1]
        for i in range(m):
            ni = (i + 1) % m
            bm.faces.new((r0[i], r0[ni], r1[ni], r1[i]))
    bm.faces.new(list(reversed(ring_loops[0])))
    bm.faces.new(ring_loops[-1])

    mesh = bpy.data.meshes.new("PillMesh")
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    pill = bpy.data.objects.new("Pill", mesh)
    bpy.context.collection.objects.link(pill)

    gmat = bpy.data.materials.new("PillGlass")
    gmat.use_nodes = True
    nt = gmat.node_tree
    nt.nodes.clear()
    glass = nt.nodes.new("ShaderNodeBsdfGlass")
    glass.inputs["Color"].default_value = (0.95, 0.98, 1.0, 1.0)
    glass.inputs["Roughness"].default_value = 0.025
    glass.inputs["IOR"].default_value = 1.48
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(glass.outputs["BSDF"], out.inputs["Surface"])
    pill.data.materials.append(gmat)

    add_soft_light("TopStrip", (0.0, 2.3, 1.6), (0.0, 0.0), energy=260.0, size_x=11.0, size_y=0.4)
    add_soft_light("BottomBounce", (0.0, -2.2, 1.3), (0.0, 0.0), energy=220.0, size_x=11.0, size_y=0.5)

    scene.render.filepath = os.path.join(OUT_BLENDER, "pill_bevel_validation.png")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    render_droplet_atlas()
    render_starburst_flare()
    render_pill_bevel_validation()
    print("Blender neutral optical maps generated successfully.")
