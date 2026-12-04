# -*- coding: utf-8 -*-
"""Baza comuna pentru modelele noi ale filmului "Turbina cu geometrie variabila" (Blender, bpy).
Refoloseste primitivele si materialele din tools/blender_turbo_lagare/turbo.py. 1 unitate = 1 mm."""
import sys, os, math, json, time
TURBO_DIR = os.environ.get('TURBO_DIR', '/home/claude/turbodoctor-reels/tools/blender_turbo_lagare')
sys.path.insert(0, TURBO_DIR)
import bpy, bmesh
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
import turbo as T

PI = math.pi
HERE = os.path.dirname(os.path.abspath(__file__))
PL = os.environ.get('PLATES', os.path.join(HERE, 'plates'))
RES = int(os.environ.get('RES', '1620'))          # latura mare a plansei, in pixeli
SPP = int(os.environ.get('SPP', '40'))


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    T.MATS.clear()
    sc = bpy.context.scene; sc.unit_settings.system = 'NONE'
    T.mats()
    extra_mats()
    r = sc.render; r.engine = 'CYCLES'; r.resolution_percentage = 100; r.film_transparent = True
    cy = sc.cycles; cy.device = 'CPU'; cy.samples = SPP; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.03
    cy.max_bounces = 8; cy.glossy_bounces = 4; cy.diffuse_bounces = 2; cy.transmission_bounces = 4; cy.transparent_max_bounces = 6
    cy.use_denoising = True
    sc.view_settings.view_transform = 'AgX'
    try: sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception: pass
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '8'
    r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('THREADS', '2'))
    return sc


def mat_plain(name, col, rough=0.5, metal=0.0, alpha=1.0, emit=0.0, bevel=0.15):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.use_fake_user = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if alpha < 1.0:
        b.inputs['Alpha'].default_value = alpha
    if emit:
        b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit
    if bevel: T.add_bevel(m, bevel)
    return m


def extra_mats():
    M = T.MATS
    def reg(key, surf, sec=None):
        s2 = T.mat_section('s_' + key, *sec) if sec else None
        s3 = T.mat_section('t_' + key, *sec, axes='YZ') if sec else None
        M[key] = (surf, s2, s3)
    reg('rubber', mat_plain('m_rubber', (0.025, 0.025, 0.028), 0.55), ((0.06, 0.06, 0.065), (0.015, 0.015, 0.015), 45, 0.5))
    reg('plastic_bk', mat_plain('m_plastic_bk', (0.03, 0.03, 0.033), 0.42), ((0.085, 0.085, 0.09), (0.03, 0.03, 0.03), -45, 1.2))
    reg('plastic_wh', mat_plain('m_plastic_wh', (0.78, 0.74, 0.62), 0.45), ((0.55, 0.52, 0.42), (0.28, 0.26, 0.2), 45, 0.8))
    reg('pcb', mat_plain('m_pcb', (0.02, 0.22, 0.09), 0.35), ((0.03, 0.16, 0.07), (0.01, 0.07, 0.03), 45, 0.6))
    reg('chip', mat_plain('m_chip', (0.02, 0.02, 0.02), 0.3))
    reg('gold', mat_plain('m_gold', (0.9, 0.68, 0.25), 0.25, metal=1.0))
    reg('copper_w', mat_plain('m_copper_w', (0.85, 0.42, 0.22), 0.33, metal=1.0), ((0.6, 0.3, 0.15), (0.3, 0.14, 0.07), 45, 0.35))
    reg('spring', T.mat_metal('m_spring', (0.55, 0.58, 0.62), 0.28, bevel=0.0), ((0.34, 0.36, 0.40), (0.14, 0.15, 0.17), 45, 0.4))
    reg('magnet', mat_plain('m_magnet', (0.45, 0.06, 0.05), 0.4), ((0.5, 0.1, 0.08), (0.22, 0.04, 0.03), 45, 0.4))
    reg('hose', mat_plain('m_hose', (0.035, 0.035, 0.04), 0.5, bevel=0.0))
    reg('hose_bl', mat_plain('m_hose_bl', (0.05, 0.16, 0.42), 0.45, bevel=0.0))
    reg('vnt_hi', T.mat_metal('m_vnt_hi', (0.52, 0.42, 0.30), 0.38, noise=0.12), ((0.42, 0.33, 0.22), (0.18, 0.13, 0.08), 45, 1.0))
    reg('vnt_ring', T.mat_metal('m_vnt_ring', (0.36, 0.37, 0.39), 0.36, noise=0.10), ((0.26, 0.27, 0.29), (0.10, 0.10, 0.12), -45, 1.0))


def setm(ob, key, cut=None, side=-1, at=0.0, extra=None):
    T.set_mats(ob, key, cut=cut or '', side=side, at=at, extra=extra)
    return ob


def cut_keep(ob, axis, at, keep):
    """keep '+' or '-' side of plane axis=at."""
    B = 900.0
    lo = {'x': (-B, B), 'y': (-B, B), 'z': (-B, B)}
    rng = dict(lo)
    rng[axis] = (-B, at) if keep == '+' else (at, B)
    c = T.box('cutter', rng['x'][0], rng['x'][1], rng['y'][0], rng['y'][1], rng['z'][0], rng['z'][1])
    T.apply_bool(ob, c); bpy.data.objects.remove(c, do_unlink=True)
    return ob


def xf(ob, M):
    ob.data.transform(M); return ob


def helix(name, p0, axis, R, r, turns, length, segs=20, seg2=10):
    """arc elicoidal (sarma rotunda) de la p0 de-a lungul axei."""
    u, v, d = T.frame_of(axis); p0 = Vector(p0)
    n = max(8, int(turns * segs)); pts = []
    for i in range(n + 1):
        a = 2 * PI * turns * i / n
        pts.append(tuple(p0 + d * (length * i / n) + (u * math.cos(a) + v * math.sin(a)) * R))
    return T.sweep(name, pts, [r] * (n + 1), segs=seg2)


def gear(name, z, m, x0, x1, bore=0.0, axis_pt=(0, 0, 0), rot=0.0):
    """roata dintata dreapta simplificata (dinti trapezoidali), axa pe X, in planul YZ."""
    Rp = m * z / 2; Ra = Rp + m; Rf = Rp - 1.2 * m
    pts = []
    for k in range(z):
        a0 = 2 * PI * k / z + rot; da = 2 * PI / z
        for (f, R) in ((0.00, Rf), (0.18, Rf), (0.32, Ra), (0.50, Ra), (0.64, Rf)):
            a = a0 + f * da; pts.append((R * math.cos(a), R * math.sin(a)))
    ob = T.extrude(name, pts, 'x', x0, x1)
    if bore:
        T.bool_many(ob, [T.cyl(name + '_b', (x0 - 1, 0, 0), (x1 + 1, 0, 0), bore, segs=32)])
    ob.data.transform(Matrix.Translation(Vector(axis_pt)))
    return ob


def studio(view, up=(0, 0, 1), field=200.0, tgt=(0, 0, 0), aspect=1.0, res=None, key=2.3):
    """camera ortografica + lumini asezate fata de camera. view = directia in care priveste camera."""
    sc = bpy.context.scene
    d = Vector(view).normalized(); u = Vector(up).normalized()
    yaw = math.degrees(math.atan2(d.x, d.y))
    T.world_and_lights(yaw)
    for o in list(bpy.data.objects):
        if o.type == 'LIGHT': bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new('cam'); cd.type = 'ORTHO'; cd.ortho_scale = field; cd.clip_start = 1.0; cd.clip_end = 5000.0
    co = bpy.data.objects.new('cam', cd); sc.collection.objects.link(co)
    t = Vector(tgt); co.location = t - d * 900.0
    zc = -d; xc = u.cross(zc).normalized(); yc = zc.cross(xc)
    co.rotation_euler = Matrix((xc, yc, zc)).transposed().to_euler()
    sc.camera = co
    res = res or RES
    if aspect >= 1.0:
        sc.render.resolution_x = res; sc.render.resolution_y = int(round(res / aspect / 2) * 2)
    else:
        sc.render.resolution_y = res; sc.render.resolution_x = int(round(res * aspect / 2) * 2)
        cd.sensor_fit = 'HORIZONTAL'
    for name, vec, en, ang in (('key', d * 0.55 + xc * 0.45 - yc * 0.70, key, 10),
                               ('fill', d * 0.60 - xc * 0.75 - yc * 0.15, 0.8, 30),
                               ('rim', -d * 0.55 - yc * 0.70 - xc * 0.35, 1.5, 6),
                               ('front', d * 0.95 - yc * 0.25, 0.55, 40)):
        ld = bpy.data.lights.new(name, 'SUN'); ld.energy = en; ld.angle = math.radians(ang)
        lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo)
        lo.rotation_euler = Vector(vec).normalized().to_track_quat('-Z', 'Y').to_euler()
    return co


def proj_info(pts=None):
    """proiectia afina (camera ortografica): pixel normalizat = o + ex*x + ey*y + ez*z ; plus ancorele cerute."""
    sc = bpy.context.scene; cam = sc.camera
    bpy.context.view_layer.update()
    def P(v):
        c = world_to_camera_view(sc, cam, Vector(v)); return (c.x, 1.0 - c.y)
    o = P((0, 0, 0)); ex = P((1, 0, 0)); ey = P((0, 1, 0)); ez = P((0, 0, 1))
    inf = {'o': o, 'ex': (ex[0] - o[0], ex[1] - o[1]), 'ey': (ey[0] - o[0], ey[1] - o[1]), 'ez': (ez[0] - o[0], ez[1] - o[1]),
           'w': sc.render.resolution_x, 'h': sc.render.resolution_y}
    if pts:
        inf['pts'] = {k: P(v) for k, v in pts.items()}
    return inf


def render(name, info=None, hide=(), only=None, mblur=None):
    sc = bpy.context.scene
    for ob in bpy.data.objects:
        if ob.type != 'MESH': continue
        tag = ob.get('layer', 'static')
        ob.hide_render = (tag in hide) or (only is not None and tag not in only)
    sc.render.use_motion_blur = bool(mblur)
    out = os.path.join(PL, name + '.png')
    sc.render.filepath = out
    t0 = time.time(); bpy.ops.render.render(write_still=True)
    if info is not None:
        json.dump(info, open(os.path.join(PL, name + '.json'), 'w'), indent=1)
    print('PLATE %s %.0fs %dx%d' % (name, time.time() - t0, sc.render.resolution_x, sc.render.resolution_y), flush=True)
