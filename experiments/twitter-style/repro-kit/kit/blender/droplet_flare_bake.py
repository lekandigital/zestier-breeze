"""Arm B recipe: bake LIGHTING SPRITES for the Aero glass page with Blender, headless. Tested on Blender 5.1.0 (Mac).

  blender -b --factory-startup -noaudio --python blender/droplet_flare_bake.py -- --out assets [--size 256] [--samples 48]

Writes additive sprites on black (black = no light). Draw them with additive (or screen) blending over your own live
three.js glass, scaled to each bubble or flare in inputs/layout.json:

  bubble-highlight.png   a water droplet's specular reflection: Fresnel rim (bright where the sky is) + a top-left highlight
  bubble-caustic.png     the light a droplet refracts and focuses inside itself: the bright lower crescent + a bottom-right spot
  flare-streak.png       a star flare from the compositor's Glare node (Streaks, then Fog Glow)
  sparkle.png            a small four-point sparkle (Glare: Simple Star)
  bake-report.json       Blender version, engine, settings and timings

Lighting only. Never bake panes, pills, icons, the photo or reference pixels: the scorer's copy checks flag it and the
run is marked NOT VALID. Change the look freely (light positions, IOR, glare settings, sizes): that is the point of arm B.

API notes for Blender 5.x: the compositor is a node group in scene.compositing_node_group whose Group Output takes the
image (the Composite node is gone), and the Glare node's options are input sockets ("Type", "Streaks", "Fade", ...).
Blender 4.x used scene.node_tree with a Composite node and Glare properties; the fallback for that is best effort.
"""
import argparse
import json
import math
import os
import sys
import time

import bpy
import mathutils

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('--out', default='assets')
ap.add_argument('--size', type=int, default=256)
ap.add_argument('--samples', type=int, default=48)
A = ap.parse_args(argv)
OUT = os.path.abspath(A.out)
os.makedirs(OUT, exist_ok=True)
REPORT = {'blender': bpy.app.version_string, 'size': A.size, 'samples': A.samples, 'sprites': {}}


def fresh_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = A.samples
    sc.cycles.use_denoising = False
    sc.cycles.seed = 7
    sc.render.resolution_x = sc.render.resolution_y = A.size
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.image_settings.color_depth = '8'
    # camera: orthographic, looking down -Y at a unit sphere at the origin (+X right, +Z up in the image)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = 2.3
    cam.location = (0, -10, 0)
    cam.rotation_euler = (math.pi / 2, 0, 0)
    sc.collection.objects.link(cam)
    sc.camera = cam
    return sc


def sky_world(sc, top=(1.0, 1.0, 1.0), bottom=(0.05, 0.25, 0.6), strength=1.0):
    """Black to the camera, a vertical sky gradient to everything else (reflections and refractions see it)."""
    w = bpy.data.worlds.new('sky')
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    rng = nt.nodes.new('ShaderNodeMapRange')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    sky = nt.nodes.new('ShaderNodeBackground')
    black = nt.nodes.new('ShaderNodeBackground')
    lp = nt.nodes.new('ShaderNodeLightPath')
    mix = nt.nodes.new('ShaderNodeMixShader')
    out = nt.nodes.new('ShaderNodeOutputWorld')
    rng.inputs['From Min'].default_value = -1.0
    rng.inputs['From Max'].default_value = 1.0
    ramp.color_ramp.elements[0].color = (*bottom, 1)
    ramp.color_ramp.elements[1].color = (*top, 1)
    ramp.color_ramp.elements[0].position = 0.35
    sky.inputs['Strength'].default_value = strength
    black.inputs['Color'].default_value = (0, 0, 0, 1)
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    nt.links.new(sep.outputs['Z'], rng.inputs['Value'])
    nt.links.new(rng.outputs['Result'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], sky.inputs['Color'])
    nt.links.new(lp.outputs['Is Camera Ray'], mix.inputs['Fac'])
    nt.links.new(sky.outputs['Background'], mix.inputs[1])
    nt.links.new(black.outputs['Background'], mix.inputs[2])
    nt.links.new(mix.outputs['Shader'], out.inputs['Surface'])
    sc.world = w


def area_light(sc, loc, power, size=0.6):
    li = bpy.data.objects.new('key', bpy.data.lights.new('key', 'AREA'))
    li.data.energy = power
    li.data.shape = 'DISK'
    li.data.size = size
    li.location = loc
    li.rotation_euler = (-mathutils.Vector(loc)).to_track_quat('-Z', 'Y').to_euler()   # aim at the origin
    sc.collection.objects.link(li)


def sphere(material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=1.0)
    ob = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    ob.data.materials.append(material)
    return ob


def material(name, build):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(build(nt), out.inputs['Surface'])
    return m


def render(sc, name):
    t0 = time.time()
    sc.render.filepath = os.path.join(OUT, name)
    bpy.ops.render.render(write_still=True)
    REPORT['sprites'][name] = {'seconds': round(time.time() - t0, 1)}
    print(f'baked {name} in {time.time() - t0:.1f}s')


def glare_comp(sc, stages):
    """Render Layers -> Glare stages -> output, on Blender 5.x (node group) or 4.x (scene.node_tree)."""
    sc.render.use_compositing = True
    if hasattr(sc, 'compositing_node_group'):
        ng = bpy.data.node_groups.new('flare', 'CompositorNodeTree')
        ng.interface.new_socket(name='Image', in_out='OUTPUT', socket_type='NodeSocketColor')
        out = ng.nodes.new('NodeGroupOutput')
        out_socket = out.inputs[0]
        sc.compositing_node_group = ng
        api = '5.x node group'
    else:  # Blender 4.x
        sc.use_nodes = True
        ng = sc.node_tree
        ng.nodes.clear()
        out = ng.nodes.new('CompositorNodeComposite')
        out_socket = out.inputs['Image']
        api = '4.x scene.node_tree'
    rl = ng.nodes.new('CompositorNodeRLayers')
    prev = rl.outputs['Image']
    for st in stages:
        g = ng.nodes.new('CompositorNodeGlare')
        for k, v in st.items():
            if k in g.inputs:
                g.inputs[k].default_value = v
            else:  # 4.x properties
                prop = {'Type': 'glare_type', 'Streaks': 'streaks', 'Streaks Angle': 'angle_offset', 'Fade': 'fade',
                        'Threshold': 'threshold', 'Quality': 'quality', 'Iterations': 'iterations', 'Size': 'size'}.get(k)
                if prop and hasattr(g, prop):
                    val = v.upper().replace(' ', '_') if isinstance(v, str) else v
                    setattr(g, prop, val)
        ng.links.new(prev, g.inputs['Image'])
        prev = g.outputs['Image']
    ng.links.new(prev, out_socket)
    return api


def emitter(sc, radius, strength, color=(1.0, 0.97, 0.9)):
    def build(nt):
        e = nt.nodes.new('ShaderNodeEmission')
        e.inputs['Color'].default_value = (*color, 1)
        e.inputs['Strength'].default_value = strength
        return e.outputs['Emission']
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=radius)
    bpy.context.active_object.data.materials.append(material('emit', build))


# 1) droplet highlight: Fresnel-weighted mirror reflection of the sky, plus the key light's highlight (top left)
sc = fresh_scene()
sky_world(sc, strength=1.6)
area_light(sc, (-3.0, -4.0, 3.2), 700, size=1.0)


def highlight(nt):
    fr = nt.nodes.new('ShaderNodeFresnel')
    fr.inputs['IOR'].default_value = 1.33
    gl = nt.nodes.new('ShaderNodeBsdfGlossy')
    gl.inputs['Roughness'].default_value = 0.04
    black = nt.nodes.new('ShaderNodeEmission')
    black.inputs['Strength'].default_value = 0.0
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(fr.outputs['Fac'], mix.inputs['Fac'])
    nt.links.new(black.outputs['Emission'], mix.inputs[1])
    nt.links.new(gl.outputs['BSDF'], mix.inputs[2])
    return mix.outputs['Shader']


sphere(material('droplet-reflect', highlight))
render(sc, 'bubble-highlight.png')

# 2) droplet caustic: a broad light above and BEHIND the droplet (camera rays leave through its back), focused by the
#    droplet into a bright crescent low on the near side. Black world: only the focused light remains, so the sprite
#    adds light without washing the bubble out.
sc = fresh_scene()
sky_world(sc, top=(0, 0, 0), bottom=(0, 0, 0), strength=0.0)
area_light(sc, (-1.2, 3.0, 3.6), 2500, size=4.0)


def caustic(nt):
    rf = nt.nodes.new('ShaderNodeBsdfRefraction')
    rf.inputs['IOR'].default_value = 1.33
    rf.inputs['Roughness'].default_value = 0.02   # raise to ~0.1 for a softer crescent
    return rf.outputs['BSDF']


sphere(material('droplet-refract', caustic))
render(sc, 'bubble-caustic.png')

# 3) star flare: a tiny hot emitter through Glare (Streaks) then Glare (Fog Glow)
sc = fresh_scene()
sc.cycles.samples = 16
emitter(sc, 0.035, 400.0)
api = glare_comp(sc, [
    {'Type': 'Streaks', 'Quality': 'High', 'Streaks': 6, 'Streaks Angle': math.radians(15), 'Fade': 0.93, 'Iterations': 5, 'Threshold': 0.5},
    {'Type': 'Fog Glow', 'Quality': 'High', 'Threshold': 0.8, 'Size': 0.22},   # 5.x: Size = fraction of the image
])
render(sc, 'flare-streak.png')
REPORT['compositor'] = api

# 4) sparkle: smaller, four points (Simple Star, diagonal off = a plus shape)
sc = fresh_scene()
sc.cycles.samples = 16
emitter(sc, 0.02, 250.0, color=(1.0, 1.0, 1.0))
glare_comp(sc, [{'Type': 'Simple Star', 'Quality': 'High', 'Fade': 0.9, 'Iterations': 4, 'Threshold': 0.5, 'Diagonal': False}])
render(sc, 'sparkle.png')

json.dump(REPORT, open(os.path.join(OUT, 'bake-report.json'), 'w'), indent=1)
print('bake report:', json.dumps(REPORT))
