"""ELUNA mattress hero shot — bedroom, window light + warm bedside lamp. Cycles CPU."""
import bpy, math, sys, os
from mathutils import Vector

D = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = args[0] if args else os.path.join(D, 'preview.png')
RES = float(args[1]) if len(args) > 1 else 0.5
SAMPLES = int(args[2]) if len(args) > 2 else 64
CAM = args[3] if len(args) > 3 else 'hero'

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def mat(name, **kw):
    m = bpy.data.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    return m

def bsdf_of(m):
    return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')

def basic(name, color, rough=0.6, sheen=0.0, spec=0.5):
    m = mat(name); b = bsdf_of(m)
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    if sheen:
        b.inputs['Sheen Weight'].default_value = sheen
        b.inputs['Sheen Roughness'].default_value = 0.45
    return m

def add_bump(m, height_socket, strength, distance, normal_in=None):
    nt = m.node_tree
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = strength
    bp.inputs['Distance'].default_value = distance
    nt.links.new(height_socket, bp.inputs['Height'])
    if normal_in is not None:
        nt.links.new(normal_in, bp.inputs['Normal'])
    return bp

def box(name, size, loc, bevel=0.0, segs=4, material=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        md = o.modifiers.new('bev', 'BEVEL'); md.width = bevel; md.segments = segs
        md.limit_method = 'ANGLE'
    bpy.ops.object.shade_smooth()
    if material: o.data.materials.append(material)
    return o

# ---------------- dimensions ----------------
W, L, H = 1.6, 2.0, 0.26          # ELUNA Prime ~ 280 mm incl. pillow top
BASE = 0.38                        # bed base height
ZT = BASE + H                      # top of mattress body

# ---------------- materials ----------------
# quilted top cotton
top_m = mat('quilt'); nt = top_m.node_tree; b = bsdf_of(top_m)
b.inputs['Base Color'].default_value = (0.84, 0.80, 0.74, 1)
b.inputs['Roughness'].default_value = 0.82
b.inputs['Sheen Weight'].default_value = 0.5
b.inputs['Sheen Roughness'].default_value = 0.4
img = bpy.data.images.load(os.path.join(D, 'quilt.png')); img.colorspace_settings.name = 'Non-Color'
it = nt.nodes.new('ShaderNodeTexImage'); it.image = img; it.interpolation = 'Cubic'
weave = nt.nodes.new('ShaderNodeTexNoise'); weave.inputs['Scale'].default_value = 900; weave.inputs['Detail'].default_value = 2
b1 = add_bump(top_m, it.outputs['Color'], 0.15, 0.02)
b2 = add_bump(top_m, weave.outputs['Fac'], 0.06, 0.001, b1.outputs['Normal'])
nt.links.new(b2.outputs['Normal'], b.inputs['Normal'])

# knit side panel with fine vertical ribs
side_m = mat('side'); nt = side_m.node_tree; b = bsdf_of(side_m)
b.inputs['Base Color'].default_value = (0.70, 0.68, 0.64, 1)
b.inputs['Roughness'].default_value = 0.9
b.inputs['Sheen Weight'].default_value = 0.6
tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
nt.links.new(tc.outputs['Object'], sep.inputs[0])
add = nt.nodes.new('ShaderNodeMath'); add.operation = 'ADD'
nt.links.new(sep.outputs['X'], add.inputs[0]); nt.links.new(sep.outputs['Y'], add.inputs[1])
mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 700
nt.links.new(add.outputs[0], mul.inputs[0])
sn = nt.nodes.new('ShaderNodeMath'); sn.operation = 'SINE'; nt.links.new(mul.outputs[0], sn.inputs[0])
bb = add_bump(side_m, sn.outputs[0], 0.25, 0.001)
nt.links.new(bb.outputs['Normal'], b.inputs['Normal'])

pipe_m = basic('piping', (0.78, 0.75, 0.70), 0.7, sheen=0.4)
fabric_dark = basic('bedfabric', (0.035, 0.032, 0.03), 0.92, sheen=0.25)
pillow_m = basic('pillow', (0.86, 0.85, 0.82), 0.85, sheen=0.6)
walnut = basic('walnut', (0.10, 0.055, 0.03), 0.45)
brass = basic('brass', (0.75, 0.55, 0.30), 0.3); bsdf_of(brass).inputs['Metallic'].default_value = 1

# oak floor: planks from brick texture + grain
floor_m = mat('floor'); nt = floor_m.node_tree; b = bsdf_of(floor_m)
tc = nt.nodes.new('ShaderNodeTexCoord')
mp0 = nt.nodes.new('ShaderNodeMapping'); mp0.inputs['Rotation'].default_value = (0, 0, 1.5708)
nt.links.new(tc.outputs['Object'], mp0.inputs['Vector'])
mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1/1.2, 1/0.6, 1)
nt.links.new(mp0.outputs['Vector'], mp.inputs['Vector'])
br = nt.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1.0
br.inputs['Mortar Size'].default_value = 0.004; br.offset = 0.37
br.inputs['Color1'].default_value = (0.11, 0.065, 0.035, 1); br.inputs['Color2'].default_value = (0.14, 0.085, 0.045, 1)
br.inputs['Mortar'].default_value = (0.05, 0.03, 0.02, 1)
br.inputs['Brick Width'].default_value = 1.0; br.inputs['Row Height'].default_value = 0.25
nt.links.new(mp.outputs['Vector'], br.inputs['Vector'])
grain = nt.nodes.new('ShaderNodeTexWave'); grain.wave_type = 'BANDS'; grain.bands_direction = 'Y'
grain.inputs['Scale'].default_value = 30; grain.inputs['Distortion'].default_value = 8; grain.inputs['Detail'].default_value = 4
nt.links.new(tc.outputs['Object'], grain.inputs['Vector'])
mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 0.25
nt.links.new(br.outputs['Color'], mix.inputs['A']); nt.links.new(grain.outputs['Color'], mix.inputs['B'])
nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
b.inputs['Roughness'].default_value = 0.42
bf = add_bump(floor_m, br.outputs['Fac'], 0.3, 0.002); nt.links.new(bf.outputs['Normal'], b.inputs['Normal'])

# plaster wall
wall_m = mat('wall'); nt = wall_m.node_tree; b = bsdf_of(wall_m)
b.inputs['Base Color'].default_value = (0.075, 0.065, 0.055, 1); b.inputs['Roughness'].default_value = 0.95
nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 40; nz.inputs['Detail'].default_value = 8
bw = add_bump(wall_m, nz.outputs['Fac'], 0.08, 0.01); nt.links.new(bw.outputs['Normal'], b.inputs['Normal'])

# sheer curtain
cur_m = mat('curtain'); nt = cur_m.node_tree; b = bsdf_of(cur_m)
b.inputs['Base Color'].default_value = (0.85, 0.83, 0.80, 1); b.inputs['Roughness'].default_value = 0.9
b.inputs['Transmission Weight'].default_value = 0.6
b.inputs['Alpha'].default_value = 0.75

# lamp shade (translucent linen)
shade_m = mat('shade'); nt = shade_m.node_tree; b = bsdf_of(shade_m)
b.inputs['Base Color'].default_value = (0.85, 0.75, 0.6, 1); b.inputs['Roughness'].default_value = 0.9
b.inputs['Transmission Weight'].default_value = 0.5

# ---------------- geometry ----------------
# floor + walls
bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 0, 0)); fl = bpy.context.object; fl.data.materials.append(floor_m)
box('backwall', (12, 0.1, 4), (0, L / 2 + 0.35, 2), material=wall_m)
lw = box('leftwall', (0.1, 12, 4), (-2.4, 0, 2), material=wall_m)
cut = box('wincut', (0.6, 1.9, 2.1), (-2.4, -0.2, 1.65))
bo = lw.modifiers.new('win', 'BOOLEAN'); bo.object = cut; bo.operation = 'DIFFERENCE'; cut.hide_render = True; cut.display_type = 'WIRE'

# curtain: subdivided plane with folds, in the window
bpy.ops.mesh.primitive_plane_add(size=1, location=(-2.30, -0.2, 1.65))
c = bpy.context.object; c.scale = (1, 1.9, 2.2); c.rotation_euler = (0, math.radians(90), 0)
bpy.ops.object.transform_apply(scale=True, rotation=True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=80); bpy.ops.object.mode_set(mode='OBJECT')
for v in c.data.vertices:
    v.co.x += 0.035 * math.sin(v.co.y * 2 * math.pi / 0.16) + 0.01 * math.sin(v.co.y * 2 * math.pi / 0.05)
bpy.ops.object.shade_smooth(); c.data.materials.append(cur_m)

# bed base + headboard (channel tufted via bump)
box('bedbase', (W + 0.16, L + 0.10, BASE - 0.06), (0, 0.0, (BASE - 0.06) / 2 + 0.06), bevel=0.02, material=fabric_dark)
box('plinth', (W, L - 0.1, 0.06), (0, 0, 0.03), material=walnut)
NCH = 9; HBW = W + 0.5
for i in range(NCH):
    cw = HBW / NCH
    box('hb%d' % i, (cw - 0.004, 0.12, 1.25), (-HBW / 2 + cw * (i + 0.5), L / 2 + 0.12, 0.82), bevel=0.045, segs=8, material=fabric_dark)

# mattress body (side panel)
box('mattress_body', (W, L, H), (0, 0, BASE + H / 2), bevel=0.03, segs=6, material=side_m)

# quilted top: dense grid + displace from height map
bpy.ops.mesh.primitive_grid_add(x_subdivisions=480, y_subdivisions=600, size=1, location=(0, 0, ZT - 0.006))
tp = bpy.context.object; tp.name = 'quilt_top'; tp.scale = (W - 0.012, L - 0.012, 1)
bpy.ops.object.transform_apply(scale=True)
tex = bpy.data.textures.new('quilt', 'IMAGE'); tex.image = img; tex.extension = 'EXTEND'
dm = tp.modifiers.new('disp', 'DISPLACE'); dm.texture = tex; dm.texture_coords = 'UV'; dm.strength = 0.022; dm.mid_level = 0
bpy.ops.object.shade_smooth(); tp.data.materials.append(top_m)

# piping around top and bottom edges
def rounded_rect(hw, hl, r, z, n=10):
    pts = []
    for cx, cy, a0 in ((hw - r, hl - r, 0), (-hw + r, hl - r, 90), (-hw + r, -hl + r, 180), (hw - r, -hl + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
    return pts
def piping(name, z):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('POLY'); pts = rounded_rect(W / 2 - 0.003, L / 2 - 0.003, 0.035, z)
    sp.points.add(len(pts) - 1)
    for p, co in zip(sp.points, pts): p.co = (*co, 1)
    sp.use_cyclic_u = True
    cu.bevel_depth = 0.008; cu.bevel_resolution = 4
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o); o.data.materials.append(pipe_m)
piping('pipe_top', ZT + 0.004); piping('pipe_bot', BASE + 0.008)

# pillows: subdivided boxes, leaning on headboard
def pillow(x):
    p = box('pillow', (0.68, 0.44, 0.15), (x, L / 2 - 0.13, ZT + 0.23), material=pillow_m)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=6); bpy.ops.object.mode_set(mode='OBJECT')
    for v in p.data.vertices:  # puff the middle, thin the edges like a real pillow
        u, w = v.co.x / 0.34, v.co.y / 0.22
        k = max(0.0, 1 - u * u) * max(0.0, 1 - w * w)
        v.co.z *= 0.35 + 0.65 * k ** 0.6
    p.rotation_euler = (math.radians(72), 0, math.radians(3 if x > 0 else -4))
    ss = p.modifiers.new('ss', 'SUBSURF'); ss.levels = 2; ss.render_levels = 2
    nz = bpy.data.textures.new('wr', 'CLOUDS'); nz.noise_scale = 0.12
    dd = p.modifiers.new('wr', 'DISPLACE'); dd.texture = nz; dd.strength = 0.012
pillow(-0.36); pillow(0.36)

# bedside table + lamp (right)
tx, ty = W / 2 + 0.45, L / 2 - 0.15
box('nightstand', (0.5, 0.42, 0.52), (tx, ty, 0.26), bevel=0.01, material=walnut)
bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=0.38, location=(tx, ty, 0.52 + 0.19)); bpy.context.object.data.materials.append(brass)
bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=0.015, location=(tx, ty, 0.53)); bpy.context.object.data.materials.append(brass)
bpy.ops.mesh.primitive_cone_add(radius1=0.18, radius2=0.12, depth=0.22, end_fill_type='NOTHING', location=(tx, ty, 0.98))
sh = bpy.context.object; sh.data.materials.append(shade_m)
so = sh.modifiers.new('sol', 'SOLIDIFY'); so.thickness = 0.004

# ---------------- lights ----------------
def light(name, kind, loc, energy, color, size=None, rot=None):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = color
    if size is not None and not isinstance(size, tuple):
        if kind == "POINT": ld.shadow_soft_size = size
        else: ld.size = size
    if kind == 'AREA' and isinstance(size, tuple):
        ld.shape = 'RECTANGLE'; ld.size, ld.size_y = size
    o = bpy.data.objects.new(name, ld); sc.collection.objects.link(o); o.location = loc
    if rot: o.rotation_euler = rot
    return o
# window: big soft cool daylight from outside the window, aimed into room
light('window', 'AREA', (-3.4, -0.2, 1.7), 900, (0.86, 0.9, 1.0), size=(2.2, 2.4), rot=(0, math.radians(-90), 0))
# bedside lamp
light('lamp', 'POINT', (tx, ty, 0.97), 35, (1.0, 0.72, 0.45), size=0.05)
# faint warm bounce from camera side
light('fill', 'AREA', (1.5, -3.5, 2.2), 15, (1.0, 0.9, 0.8), size=(3, 3), rot=(math.radians(60), 0, math.radians(25)))

world = bpy.data.worlds.new('w'); sc.world = world
try: world.use_nodes = True
except Exception: pass
bg = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs['Color'].default_value = (0.02, 0.025, 0.035, 1); bg.inputs['Strength'].default_value = 0.4

# ---------------- camera ----------------
camd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', camd); sc.collection.objects.link(cam); sc.camera = cam
CAMS = {
    'hero':  ((2.55, -3.45, 1.35), (0.15, 0.45, 0.66), 35, (0.7, -0.9, ZT), 2.8),
    'macro': ((0.95, -1.25, ZT + 0.22), (0.35, -0.55, ZT), 50, (0.6, -0.85, ZT), 2.0),
}
cpos, ctgt, lens, focus, fst = CAMS[CAM]
cam.location = cpos
direction = Vector(ctgt) - Vector(cpos)
cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
camd.lens = lens; camd.sensor_width = 36
camd.dof.use_dof = True; camd.dof.focus_distance = (Vector(focus) - Vector(cpos)).length; camd.dof.aperture_fstop = fst

# ---------------- render ----------------
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
sc.cycles.max_bounces = 8
sc.render.resolution_x = 1080; sc.render.resolution_y = 1920; sc.render.resolution_percentage = int(RES * 100)
try:
    sc.view_settings.view_transform = 'AgX'
    for lk in ('AgX - Medium High Contrast', 'Medium High Contrast'):
        try: sc.view_settings.look = lk; break
        except Exception: pass
except Exception: pass
sc.view_settings.exposure = -0.3
sc.render.filepath = OUT
sc.render.image_settings.file_format = 'PNG'
if os.environ.get('NORENDER') != '1':
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D, 'eluna.blend'))
    bpy.ops.render.render(write_still=True)
    print('DONE', OUT)
