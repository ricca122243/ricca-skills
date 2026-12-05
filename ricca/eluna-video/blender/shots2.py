"""Extra dynamic shots: G = fast night orbit around the foot of the bed, H = slow-motion throw falling onto the mattress."""
import os, sys, math
D = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[sys.argv.index('--') + 1:]
G0, G1 = int(args[0]), int(args[1])
RES2 = float(args[2]); SAMP2 = int(args[3]); OUT2 = args[4]; STEP2 = int(args[5])
os.environ['NOANIM'] = '1'
sys.argv = [sys.argv[0], '--', '1', '480', str(RES2), str(SAMP2), OUT2, '1']
exec(open(os.path.join(D, 'anim.py')).read())
import bpy
from mathutils import Vector
sc = bpy.context.scene
sc.frame_end = 600

# ---- lighting: night for G (481-528), morning for H (529+) ----
NIGHT = dict(win=(320, (0.70, 0.80, 1.0)), lamp=35, sun=0.0)
MORN = dict(win=(1500, (1.0, 0.82, 0.62)), lamp=0, sun=3.2)
sunL = bpy.data.lights['sun']
def setl(f, v):
    lkey(win, f, v['win'][0], v['win'][1]); lkey(lamp, f, v['lamp'])
    sunL.energy = v['sun']; sunL.keyframe_insert('energy', frame=f)
setl(480, MORN); setl(481, NIGHT); setl(528, NIGHT); setl(529, MORN); setl(600, MORN)

# ---- G: orbit across the foot of the bed ----
cdG = bpy.data.cameras.new('G'); cdG.lens = 40; cdG.sensor_width = 36
camG = bpy.data.objects.new('G', cdG); sc.collection.objects.link(camG)
tgG = bpy.data.objects.new('G_tgt', None); sc.collection.objects.link(tgG)
c = camG.constraints.new('TRACK_TO'); c.target = tgG; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
cdG.dof.use_dof = True; cdG.dof.focus_object = tgG; cdG.dof.aperture_fstop = 4.0
cen = Vector((0.0, -0.25, 0.0)); R = 2.95
for k in range(0, 13):
    f = 481 + k * 4; t = k / 12.0
    a = math.radians(-48 + 96 * t)
    camG.location = (cen.x + R * math.sin(a), cen.y - R * math.cos(a), 1.12 - 0.12 * t)
    camG.keyframe_insert('location', frame=f)
tgG.location = (0.0, -0.35, 0.60); tgG.keyframe_insert('location', frame=481)
tgG.location = (0.0, -0.15, 0.64); tgG.keyframe_insert('location', frame=529)
m = sc.timeline_markers.new('G', frame=481); m.camera = camG

# ---- H: throw blanket falls in slow motion ----
bpy.ops.mesh.primitive_grid_add(x_subdivisions=64, y_subdivisions=20, size=1, location=(0.0, -0.62, ZT + 0.48))
th = bpy.context.object; th.name = 'throw'
th.scale = (2.05, 0.62, 1); th.rotation_euler = (math.radians(9), math.radians(-4), math.radians(7))
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
tm = bpy.data.materials.new('throw_m')
bs = tm.node_tree.nodes.get('Principled BSDF')
bs.inputs['Base Color'].default_value = (0.62, 0.52, 0.40, 1)
bs.inputs['Roughness'].default_value = 0.85
try:
    bs.inputs['Sheen Weight'].default_value = 0.7; bs.inputs['Sheen Roughness'].default_value = 0.4
except KeyError:
    pass
nt = tm.node_tree; tc = nt.nodes.new('ShaderNodeTexCoord'); wv = nt.nodes.new('ShaderNodeTexWave')
wv.inputs['Scale'].default_value = 260; wv.bands_direction = 'X'
bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25; bp.inputs['Distance'].default_value = 0.002
nt.links.new(tc.outputs['UV'], wv.inputs['Vector']); nt.links.new(wv.outputs['Fac'], bp.inputs['Height'])
nt.links.new(bp.outputs['Normal'], bs.inputs['Normal'])
th.data.materials.append(tm)
cl = th.modifiers.new('cloth', 'CLOTH'); cs = cl.settings
cs.quality = 12; cs.mass = 0.08; cs.air_damping = 0.05; cs.time_scale = 0.4
cs.tension_stiffness = 40; cs.compression_stiffness = 40; cs.shear_stiffness = 20; cs.bending_stiffness = 6
cl.collision_settings.use_self_collision = True; cl.collision_settings.distance_min = 0.008
cl.point_cache.frame_start = 529; cl.point_cache.frame_end = 600
sol = th.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.007
sub = th.modifiers.new('sub', 'SUBSURF'); sub.levels = 1; sub.render_levels = 2
for o in bpy.context.selected_objects: o.select_set(False)
# hidden collision proxy for the mattress + base
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, (ZT + 0.012) / 2))
px = bpy.context.object; px.name = 'proxy'; px.scale = (W + 0.03, L + 0.03, ZT + 0.012)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
px.modifiers.new('col', 'COLLISION'); px.collision.thickness_outer = 0.008; px.collision.cloth_friction = 8
px.hide_render = True; px.visible_camera = False
th.hide_render = True; th.keyframe_insert('hide_render', frame=480)
th.hide_render = False; th.keyframe_insert('hide_render', frame=529)

cdH = bpy.data.cameras.new('H'); cdH.lens = 35; cdH.sensor_width = 36
camH = bpy.data.objects.new('H', cdH); sc.collection.objects.link(camH)
tgH = bpy.data.objects.new('H_tgt', None); sc.collection.objects.link(tgH)
c = camH.constraints.new('TRACK_TO'); c.target = tgH; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
cdH.dof.use_dof = True; cdH.dof.focus_object = tgH; cdH.dof.aperture_fstop = 3.2
camH.location = (1.45, -2.25, 1.02); camH.keyframe_insert('location', frame=529)
camH.location = (1.25, -1.95, 0.96); camH.keyframe_insert('location', frame=578)
tgH.location = (0.05, -0.45, 0.78); tgH.keyframe_insert('location', frame=529)
tgH.location = (0.05, -0.50, 0.70); tgH.keyframe_insert('location', frame=578)
m = sc.timeline_markers.new('H', frame=529); m.camera = camH

sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
# bake cloth
sc.frame_set(529)
with bpy.context.temp_override(scene=sc):
    bpy.ops.ptcache.bake_all(bake=True)
print('BAKED')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D, 'eluna_anim2.blend'))
sc.frame_start, sc.frame_end, sc.frame_step = G0, G1, STEP2
sc.render.filepath = os.path.join(OUT2, '')
bpy.ops.render.render(animation=True)
print('DONE2', G0, G1)
