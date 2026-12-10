# Aero bubbles: a 6 s seamless loop for the moving-background demos.
# The Aero wallpaper on a backdrop, slowly drifting, with iridescent glass bubbles rising over it.
# Run: blender -b --factory-startup --python bubbles.py -- <wallpaper.png> <out_frames_dir>
import bpy, math, random, sys

argv = sys.argv[sys.argv.index("--") + 1:]
WALL, OUT = argv[0], argv[1].rstrip("/")
FRAMES, FPS = 144, 24
W, H = 3.0, 2.0  # backdrop size in scene units (3:2, like the 1535 x 1024 mockup)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, FRAMES
sc.render.fps = FPS
sc.render.resolution_x, sc.render.resolution_y = 1536, 1024
sc.render.engine = "CYCLES"
sc.cycles.samples = 64
sc.cycles.use_denoising = True
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = OUT + "/f_"

prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "OPTIX"
prefs.get_devices()
for d in prefs.devices:
    d.use = d.type == "OPTIX"
sc.cycles.device = "GPU"
sc.cycles.denoiser = "OPTIX"

# Camera: orthographic, looking straight at the backdrop
cam_data = bpy.data.cameras.new("cam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = W
cam = bpy.data.objects.new("cam", cam_data)
cam.location = (0, 0, 10)
sc.collection.objects.link(cam)
sc.camera = cam

# Backdrop: the wallpaper as an emitter, 12% larger than the frame so it can drift in a slow loop
bpy.ops.mesh.primitive_plane_add(size=1)
bd = bpy.context.active_object
bd.scale = (W * 1.12, H * 1.12, 1)
m = bpy.data.materials.new("wall")
m.use_nodes = True
nt = m.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
tex = nt.nodes.new("ShaderNodeTexImage")
tex.image = bpy.data.images.load(WALL)
tex.extension = "EXTEND"
em = nt.nodes.new("ShaderNodeEmission")
out = nt.nodes.new("ShaderNodeOutputMaterial")
nt.links.new(tex.outputs["Color"], em.inputs["Color"])
nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
bd.data.materials.append(m)
bd.visible_shadow = False

# World: soft sky light so the bubbles pick up blue and white reflections
world = bpy.data.worlds.new("w")
sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.55, 0.75, 1.0, 1)
bg.inputs["Strength"].default_value = 0.6

# Key light for the specular glints (top left, like the reference's highlights)
ld = bpy.data.lights.new("key", "AREA")
ld.energy = 900
ld.shape = "DISK"
ld.size = 2.5
key = bpy.data.objects.new("key", ld)
key.location = (-3, 3, 7)
key.rotation_euler = (math.radians(-25), math.radians(-25), 0)
sc.collection.objects.link(key)

# Bubble material: clear glass with a thin soap-film coat
bm = bpy.data.materials.new("bubble")
bm.use_nodes = True
p = bm.node_tree.nodes["Principled BSDF"]
p.inputs["Base Color"].default_value = (1, 1, 1, 1)
p.inputs["Roughness"].default_value = 0.02
p.inputs["IOR"].default_value = 1.12
p.inputs["Transmission Weight"].default_value = 1.0
if "Thin Film Thickness" in p.inputs:
    p.inputs["Thin Film Thickness"].default_value = 520.0
    p.inputs["Thin Film IOR"].default_value = 1.33

random.seed(7)
TOP, BOT = H / 2 + 0.35, -H / 2 - 0.35
SPAN = TOP - BOT
for i in range(34):
    r = random.choice([0.03, 0.045, 0.06, 0.08, 0.1, 0.13, 0.17])
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=48, ring_count=24, location=(0, 0, 0))
    b = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    b.data.materials.append(bm)
    x0 = random.uniform(-W / 2, W / 2)
    y0 = random.uniform(BOT, TOP)
    z = random.uniform(1.0, 3.0)
    laps = 1 if r > 0.09 else 2          # whole laps per loop, so the loop is seamless
    sway = random.uniform(0.02, 0.07)
    wob = random.choice([1, 2, 3])
    ph = random.uniform(0, 2 * math.pi)
    for f in range(1, FRAMES + 1):
        t = (f - 1) / FRAMES
        y = BOT + ((y0 - BOT + laps * SPAN * t) % SPAN)
        x = x0 + sway * math.sin(2 * math.pi * wob * t + ph)
        b.location = (x, y, z)
        b.keyframe_insert("location", frame=f)
    # every frame is keyed and motion blur is off, so interpolation between keys never shows

# Backdrop drift: a slow circle with the loop's period
for f in range(1, FRAMES + 1):
    a = 2 * math.pi * (f - 1) / FRAMES
    bd.location = (0.09 * math.cos(a), 0.06 * math.sin(a), 0)
    bd.keyframe_insert("location", frame=f)

bpy.ops.render.render(animation=True)
print("DONE", OUT)
