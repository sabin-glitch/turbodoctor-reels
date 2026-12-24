"""Extra camera on the Turbo Doctor turbo section scene (tools/blender_turbo_lagare/out/turbo.blend): compressor close-up for the
foreign-object explanation.  venv/bin/python shot.py <mode> <json params>
modes: still (one frame), loop (wheel rotation loop), berry (the berry alone, transparent), proj (projections only)"""
import sys, os, math, json, time
TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender_turbo_lagare')
sys.path.insert(0, TOOL)
import bpy
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
import turbo as T

P = dict(yaw=50.0, pitch=14.0, tgt=[-70.0, 0.0, 0.0], dist=600.0, field=105.0, W=1080, H=1920, pct=100, spp=32,
         vis='shared,chra_A,int_A,rotor,rotor_c,rotor_t,rotor_cut', rot=0.0, mblur=0, step=3.0, n=20, out='/home/claude/b3d/out/x.png',
         berry=None, berry_r=2.6, threads=4)
mode = sys.argv[1]; P.update(json.loads(sys.argv[2]) if len(sys.argv) > 2 else {})


def setup():
    T.open_blend()
    sc = bpy.context.scene
    d = T.cam_dir(P['yaw'], P['pitch']); t = Vector(P['tgt'])
    cd = bpy.data.cameras.new('cam_x'); cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36.0; cd.clip_start = 1.0; cd.clip_end = 9000.0
    co = bpy.data.objects.new('cam_x', cd); sc.collection.objects.link(co)
    co.location = t - d * P['dist']; co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cd.lens = 36.0 * P['dist'] / P['field']
    sc.camera = co
    T.setup_layer(P['vis'].split(','), (), 'AgX')
    try: sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception: pass
    r = sc.render; r.resolution_x = P['W']; r.resolution_y = P['H']; r.use_border = False; r.resolution_percentage = P['pct']
    r.film_transparent = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.compression = 15
    sc.cycles.samples = P['spp']; sc.cycles.use_denoising = True
    r.threads_mode = 'FIXED'; r.threads = P['threads']
    bpy.context.view_layer.update()
    return sc, co


def spin(sc, ang):
    cw = bpy.data.objects['compressor_wheel']; nut = bpy.data.objects['nut']; tw = bpy.data.objects['turbine_wheel']
    for ob in (cw, nut, tw):
        ob.animation_data_clear(); ob.rotation_euler = (0, 0, 0); ob.cycles.use_motion_blur = True; ob.cycles.motion_steps = int(P.get('msteps', 1))
    sc.render.use_motion_blur = bool(P['mblur'])
    if P['mblur']:
        sc.render.motion_blur_shutter = float(P['mblur'])
        bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
        for ob in (cw, nut, tw):
            for f, a in ((9, ang - P['step']), (10, ang), (11, ang + P['step'])):
                ob.rotation_euler = (math.radians(a), 0, 0); ob.keyframe_insert('rotation_euler', index=0, frame=f)
        sc.frame_set(10)
    else:
        for ob in (cw, nut, tw): ob.rotation_euler = (math.radians(ang), 0, 0)


def mk_berry(sc, pos, r):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r, location=pos)
    ob = bpy.context.active_object; ob.name = 'berry'; ob.scale = (1.0, 0.94, 0.90); bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new('berry'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.16, 0.012, 0.035, 1); b.inputs['Roughness'].default_value = 0.22
    for k, v in (('Subsurface Weight', 0.15), ('Coat Weight', 0.4), ('Coat Roughness', 0.1)):
        if k in b.inputs: b.inputs[k].default_value = v
    ob.data.materials.append(m)
    return ob


def proj(sc, co, pts):
    out = []
    for p in pts:
        v = world_to_camera_view(sc, co, Vector(p)); out.append([round(v.x * P['W'], 2), round((1 - v.y) * P['H'], 2), round(v.z, 2)])
    return out


def keypts(sc, co):
    K = {}
    K['axis'] = proj(sc, co, [(x, 0, 0) for x in range(-200, -60, 5)])            # inlet axis, x = -200 .. -65
    K['axis_x'] = list(range(-200, -60, 5))
    K['nut'] = proj(sc, co, [(-72.6, 0, 0)])[0]
    K['wheel_c'] = proj(sc, co, [(-66.0, 0, 0)])[0]
    # leading edges of the 6 main blades at wheel angle 0: x = -66, r = 6 .. 18, theta = phi - 0.05 s
    le = []
    for k in range(6):
        ph = 2 * math.pi * k / 6
        le.append(proj(sc, co, [(-66.0, r * math.cos(ph - 0.05 * s), r * math.sin(ph - 0.05 * s)) for s, r in ((0.0, 6.0), (0.5, 12.0), (1.0, 18.0))]))
    K['le0'] = le
    K['ring18'] = proj(sc, co, [(-66.0, 18 * math.cos(a), 18 * math.sin(a)) for a in [math.radians(q) for q in range(0, 360, 10)]])
    K['ring_in'] = proj(sc, co, [(-112.0, 21 * math.cos(a), 21 * math.sin(a)) for a in [math.radians(q) for q in range(0, 360, 10)]])
    K['mm_px'] = P['W'] / P['field']
    M = co.matrix_world; R = M.to_3x3()
    K['cam'] = dict(c=list(M.translation), r=list(R @ Vector((1, 0, 0))), u=list(R @ Vector((0, 1, 0))), d=list(R @ Vector((0, 0, -1))),
                    f_px=co.data.lens / 36.0 * P['W'], W=P['W'], H=P['H'])
    return K


sc, co = setup()
t0 = time.time()
if mode == 'proj':
    json.dump(keypts(sc, co), open(P['out'], 'w')); print('proj ok')
elif mode == 'still':
    spin(sc, P['rot'])
    if P['berry']: mk_berry(sc, P['berry'], P['berry_r'])
    sc.render.filepath = P['out']; bpy.ops.render.render(write_still=True)
    json.dump(keypts(sc, co), open(P['out'].rsplit('.', 1)[0] + '.json', 'w'))
elif mode == 'loop':
    json.dump(keypts(sc, co), open(P['out'] + 'proj.json', 'w'))
    for k in range(P['n']):
        fp = f"{P['out']}{k:03d}.png"
        if os.path.exists(fp): continue
        spin(sc, k * P['step']); sc.render.filepath = fp; t1 = time.time(); bpy.ops.render.render(write_still=True); print(f'frame {k} {time.time() - t1:.0f}s', flush=True)
elif mode == 'berry':
    for c in bpy.data.collections: c.hide_render = True
    ob = mk_berry(sc, P['berry'], P['berry_r']); sc.render.use_motion_blur = False
    sc.render.filepath = P['out']; bpy.ops.render.render(write_still=True)
    json.dump(dict(c=proj(sc, co, [P['berry']])[0], mm_px=P['W'] / P['field']), open(P['out'].rsplit('.', 1)[0] + '.json', 'w'))
print('done %.0fs' % (time.time() - t0))
