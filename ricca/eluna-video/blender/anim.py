"""ELUNA ad animation: 4 shots in the bedroom scene, night -> morning. 24 fps, 360 frames."""
import os, sys, math
os.environ['NORENDER'] = '1'
D = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
F0 = int(args[0]) if args else 1
F1 = int(args[1]) if len(args) > 1 else 360
RES = float(args[2]) if len(args) > 2 else 0.6667
SAMPLES = int(args[3]) if len(args) > 3 else 32
OUTDIR = args[4] if len(args) > 4 else os.path.join(D, 'frames')
STEP = int(args[5]) if len(args) > 5 else 1

sys.argv = [sys.argv[0], '--', os.path.join(D, 'unused.png'), str(RES), str(SAMPLES), 'hero']
exec(open(os.path.join(D, 'scene.py')).read())
import bpy
from mathutils import Vector

sc = bpy.context.scene
sc.render.fps = 24
sc.frame_start, sc.frame_end = 1, 480

def ease_all(obj):
    ad = obj.animation_data
    if ad and ad.action:
        try:
            fcs = ad.action.fcurves
        except AttributeError:  # Blender 5 layered actions
            fcs = [fc for l in ad.action.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
        for fc in fcs:
            for kp in fc.keyframe_points:
                kp.interpolation = 'BEZIER'; kp.easing = 'AUTO'

def key(obj, path, frames_vals):
    for f, v in frames_vals:
        setattr(obj, path, v) if not isinstance(v, tuple) else setattr(obj, path, v)
        obj.keyframe_insert(path, frame=f)

def shot(name, f_in, path, tgt_path, lens, fstop):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = 36
    cam = bpy.data.objects.new(name, cd); sc.collection.objects.link(cam)
    tg = bpy.data.objects.new(name + '_tgt', None); sc.collection.objects.link(tg)
    c = cam.constraints.new('TRACK_TO'); c.target = tg; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    cd.dof.use_dof = True; cd.dof.focus_object = tg; cd.dof.aperture_fstop = fstop
    key(cam, 'location', path); key(tg, 'location', tgt_path)
    ease_all(cam); ease_all(tg)
    m = sc.timeline_markers.new(name, frame=f_in); m.camera = cam
    return cam

# A: macro glide over the quilting (night, lamp on)
shot('A', 1, [(1, (0.95, -1.35, ZT + 0.17)), (84, (0.45, -0.95, ZT + 0.13))],
             [(1, (0.55, -0.85, ZT + 0.03)), (84, (0.05, -0.45, ZT + 0.03))], 50, 3.2)
# B: low along the side panel, crane up to reveal pillows
shot('B', 85, [(85, (1.10, -1.75, BASE + 0.14)), (168, (1.45, -2.35, ZT + 0.60))],
              [(85, (0.80, -0.55, BASE + 0.16)), (168, (0.05, 0.55, ZT + 0.18))], 40, 2.8)
# C: hero wide, slow push-in while night turns into morning
shot('C', 169, [(169, (2.55, -3.45, 1.35)), (276, (2.30, -3.10, 1.28))],
               [(169, (0.15, 0.45, 0.66)), (276, (0.10, 0.40, 0.66))], 35, 2.8)
# D: slow pull-back, room for the end card on top
shot('D', 277, [(277, (2.30, -3.10, 1.28)), (360, (3.00, -4.30, 1.62))],
               [(277, (0.10, 0.40, 0.66)), (360, (0.0, 0.35, 0.80))], 35, 3.5)

# E: top-down over the bed in morning light, slow rotation
cdE = bpy.data.cameras.new('E'); cdE.lens = 26; cdE.sensor_width = 36
camE = bpy.data.objects.new('E', cdE); sc.collection.objects.link(camE)
cdE.dof.use_dof = False
camE.location = (0, 0.15, 3.35)
camE.rotation_euler = (0, 0, math.radians(-12)); camE.keyframe_insert('rotation_euler', frame=361)
camE.location = (0, 0.15, 3.15); camE.keyframe_insert('location', frame=420)
camE.rotation_euler = (0, 0, math.radians(4)); camE.keyframe_insert('rotation_euler', frame=420)
camE.location = (0, 0.15, 3.35); camE.keyframe_insert('location', frame=361)
m = sc.timeline_markers.new('E', frame=361); m.camera = camE
# F: symmetrical low front view from the foot of the bed, slow push-in
shot('F', 421, [(421, (0.0, -3.35, 1.12)), (480, (0.0, -2.75, 1.02))],
               [(421, (0.0, 0.15, 0.62)), (480, (0.0, 0.20, 0.64))], 40, 3.5)

# --- lighting timeline ---
win = bpy.data.objects['window']; lamp = bpy.data.objects['lamp']; fill = bpy.data.objects['fill']
def lkey(o, f, energy, color=None):
    o.data.energy = energy; o.data.keyframe_insert('energy', frame=f)
    if color is not None:
        o.data.color = color; o.data.keyframe_insert('color', frame=f)
lkey(win, 1, 320, (0.70, 0.80, 1.0)); lkey(win, 190, 320, (0.70, 0.80, 1.0)); lkey(win, 262, 1500, (1.0, 0.82, 0.62))
lkey(lamp, 1, 35); lkey(lamp, 200, 35); lkey(lamp, 236, 0)
# low morning sun through the window: hard window-shaped patch on the bed
sd = bpy.data.lights.new('sun', 'SUN'); sd.angle = math.radians(1.2); sd.color = (1.0, 0.74, 0.5)
sun = bpy.data.objects.new('sun', sd); sc.collection.objects.link(sun)
dvec = Vector((1.0, 0.12, -0.62)).normalized()
sun.rotation_euler = dvec.to_track_quat('-Z', 'Y').to_euler()
sd.energy = 0; sd.keyframe_insert('energy', frame=200); sd.energy = 3.2; sd.keyframe_insert('energy', frame=268)

camA = bpy.data.objects['A']; sc.camera = camA
sc.render.use_persistent_data = True
sc.cycles.adaptive_threshold = 0.04
sc.frame_step = STEP
sc.render.filepath = os.path.join(OUTDIR, '')
sc.render.image_settings.file_format = 'PNG'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D, 'eluna_anim.blend'))
if os.environ.get('NOANIM') != '1':
    sc.frame_start, sc.frame_end = F0, F1
    bpy.ops.render.render(animation=True)
    print('DONE', F0, F1)
