# -*- coding: utf-8 -*-
"""Stari fine pentru animatii line (fara "fantome" la trecerea dintre stari) si buclele rotii cu neclaritate de miscare.
   python3 anim.py fv | fw | ww | wg | mq [test alpha] | can p|v|s | ae
Decupajele (fv, fw, ww, wg) se randeaza doar in zona care se misca si se aseaza peste plansa de baza."""
from base import *
import front as F
import side as S
import mech as M
import act as A

NFV = 29                                   # palete: 10..52 grade, din 1,5 in 1,5 grade
NWG = 21
NMQ = 29
NCAN = 19
NAE = 31


def extra2():
    def reg(key, surf, sec=None):
        s2 = T.mat_section('s_' + key, *sec) if sec else None
        s3 = T.mat_section('t_' + key, *sec, axes='YZ') if sec else None
        T.MATS[key] = (surf, s2, s3)
    reg('vnt_ring2', T.mat_metal('m_vnt_ring2', (0.115, 0.12, 0.135), 0.42, noise=0.08), ((0.20, 0.21, 0.23), (0.08, 0.08, 0.10), -45, 1.0))
    reg('vnt_hi2', T.mat_metal('m_vnt_hi2', (0.78, 0.50, 0.20), 0.34, noise=0.10), ((0.90, 0.50, 0.13), (0.50, 0.25, 0.05), 45, 1.0))
    reg('unison2', T.mat_metal('m_unison2', (0.46, 0.50, 0.56), 0.30, noise=0.08), ((0.40, 0.44, 0.50), (0.18, 0.20, 0.24), 45, 1.0))
    reg('crank2', T.mat_metal('m_crank2', (0.74, 0.76, 0.80), 0.26, noise=0.05))


def cam_px(v):
    sc = bpy.context.scene
    c = world_to_camera_view(sc, sc.camera, Vector(v))
    return c.x * sc.render.resolution_x, (1.0 - c.y) * sc.render.resolution_y


def set_border(pts, pad=10):
    """decupaj pe dreptunghiul (in pixeli, cu originea sus-stanga) care cuprinde punctele date."""
    sc = bpy.context.scene; r = sc.render; W, H = r.resolution_x, r.resolution_y
    bpy.context.view_layer.update()
    P = [cam_px(p) for p in pts]
    x0 = max(0, int(min(p[0] for p in P)) - pad); x1 = min(W, int(max(p[0] for p in P)) + pad)
    y0 = max(0, int(min(p[1] for p in P)) - pad); y1 = min(H, int(max(p[1] for p in P)) + pad)
    r.use_border = True; r.use_crop_to_border = True
    e = 0.01
    r.border_min_x = (x0 + e) / W; r.border_max_x = (x1 + e) / W
    r.border_min_y = (H - y1 + e) / H; r.border_max_y = (H - y0 + e) / H
    return dict(x0=x0, y0=y0, x1=x1, y1=y1, w=W, h=H)


def ring_pts(xs, r, n=24):
    return [(x, r * math.cos(2 * PI * k / n), r * math.sin(2 * PI * k / n)) for x in xs for k in range(n)]


def front_static(with_ring=True):
    sc = reset(); extra2()
    F.set_volute(1.0)
    turb, tinfo = T.build_turbine_housing()
    T.bool_many(turb, [T.revolve_x('slot', [(38.5, 34.5), (45.5, 34.5), (45.5, 37.8), (38.5, 37.8)], segs=160)])
    cut_keep(turb, 'x', F.XC, '-')
    setm(turb, 'th_steel', cut='x', side=1, at=F.XC, extra=('iron_mach', lambda c, n: T.pred_turb(c, n, tinfo)))
    bp = T.revolve_x('backwall', [(24.0, 6.0), (24.0, 34.8), (30.8, 34.8), (30.8, 35.9), (36.8, 35.9), (36.8, 22.6), (37.6, 21.6), (37.6, 6.0)], segs=160)
    setm(bp, 'vnt_ring2')
    nr = T.revolve_x('nozzle_ring', [(36.8, 22.8), (36.8, 35.9), (38.5, 35.9), (38.5, 22.8)], segs=160); setm(nr, 'vnt_ring2')
    studio(F.VIEW, field=F.FIELD, tgt=F.TGT)
    return tinfo


def job_fv(a):
    front_static()
    box = set_border(ring_pts((30.0, 46.0), 37.2))
    idx = [int(v) for v in a] or range(NFV)
    bpy.context.scene.render.use_persistent_data = True
    for i in idx:
        al = 10.0 + 42.0 * i / (NFV - 1)
        obs = []
        for k in range(F.NV):
            P, poly, ph = F.vane_poly(k, al)
            obs.append(T.extrude(f'vane{k}', poly, 'x', 38.5, 45.45))
            obs.append(T.cyl(f'vpin{k}', (33.4, P.x, P.y), (38.6, P.x, P.y), 1.0, segs=20))
        v = T.join(obs, 'vanes'); cut_keep(v, 'x', F.XC, '-'); setm(v, 'vnt_hi2', cut='x', side=1, at=F.XC)
        render('fv_%02d' % i, None)
        bpy.data.objects.remove(v, do_unlink=True)
    json.dump(dict(box=box, n=NFV, a0=10.0, a1=52.0), open(os.path.join(PL, 'fv.json'), 'w'))


LOOPS = (('s', 12, 3.0, 1.5), ('m', 6, 6.0, 7.5), ('f', 1, 0.0, 18.0))


def wheel_loops(pre, tw, box, a):
    sc = bpy.context.scene; sc.render.motion_blur_shutter = 1.0
    try: sc.render.motion_blur_position = 'CENTER'
    except Exception: pass
    bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
    try: tw.cycles.use_motion_blur = True; tw.cycles.motion_steps = 5
    except Exception: pass
    want = a or ['s', 'm', 'f']
    for key, n, step, hb in LOOPS:
        if key not in want: continue
        for j in range(n):
            ang = step * j; tw.animation_data_clear()
            for f, an in ((9, ang - 2 * hb), (11, ang + 2 * hb)):
                tw.rotation_euler = (math.radians(an), 0, 0); tw.keyframe_insert('rotation_euler', index=0, frame=f)
            sc.frame_set(10)
            render('%s_%s%02d' % (pre, key, j), None, only=('wheel',), mblur=True)
    json.dump(dict(box=box, loops={k: n for k, n, s, h in LOOPS}), open(os.path.join(PL, pre + '.json'), 'w'))


def job_fw(a):
    sc = reset(); extra2()
    tw = T.build_turbine_wheel(); setm(tw, 'wheel_t'); tw['layer'] = 'wheel'
    studio(F.VIEW, field=F.FIELD, tgt=F.TGT)
    box = set_border(ring_pts((37.0, 69.5), 22.6))
    wheel_loops('fw', tw, box, a)


def job_ww(a):
    sc = reset(); extra2()
    tw = T.build_turbine_wheel(); setm(tw, 'wheel_t'); tw['layer'] = 'wheel'
    studio(S.VIEW, field=S.FIELD, tgt=S.TGT)
    box = set_border(ring_pts((37.0, 69.5), 22.6))
    wheel_loops('ww', tw, box, a)


def job_wg(a):
    reset(); extra2(); tinfo, tw = S.build_static(); studio(S.VIEW, field=S.FIELD, tgt=S.TGT)
    tw.hide_render = True; tw['layer'] = 'wheel'
    pts = [(x, y, z) for x in (-56.0, 102.0) for y in (-4.0, 26.0) for z in (-104.0, -20.0)]
    box = set_border(pts, pad=6)
    idx = [int(v) for v in a] or range(NWG)
    for i in idx:
        obs, pin = S.build_moving(i / (NWG - 1))
        render('wgf_%02d' % i, None, hide=('wheel',))
        for ob in obs: bpy.data.objects.remove(ob, do_unlink=True)
    json.dump(dict(box=box, n=NWG), open(os.path.join(PL, 'wgf.json'), 'w'))


VIEW_MQ = dict(view=(0.80, 0.44, -0.41), field=132.0, tgt=(24.0, -5.0, -9.0))


def build_mq(alpha):
    reset(); extra2(); K = M.build_mech(alpha)
    for ob in bpy.data.objects:
        if ob.type != 'MESH': continue
        n = ob.name
        if n == 'nozzle_ring': setm(ob, 'vnt_ring2')
        elif n in ('vanes', 'arms'): setm(ob, 'vnt_hi2')
        elif n == 'unison': setm(ob, 'unison2')
        elif n == 'crank': setm(ob, 'crank2')
    studio(**VIEW_MQ)
    return K


def job_mq(a):
    if a and a[0] == 'test':
        K = build_mq(float(a[1])); render('test_mq', proj_info(M.anchors(K))); return
    idx = [int(v) for v in a] or range(NMQ)
    for i in idx:
        al = 10.0 + 42.0 * i / (NMQ - 1)
        K = build_mq(al); inf = proj_info(M.anchors(K)); inf['alpha'] = al
        render('mq_%02d' % i, inf)


def job_can(a):
    k = a[0]; idx = [int(v) for v in a[1:]] or range(NCAN)
    for i in idx:
        reset(); extra2(); px = A.build_can(k, i / (NCAN - 1))
        studio(A.VIEW_C, field=196.0, tgt=(-14.0, 0, 4.0), aspect=1.5)
        inf = proj_info(A.can_pts(px)); inf['field'] = 196.0
        render('c%s_%02d' % (k, i), inf)


def job_ae(a):
    idx = [int(v) for v in a] or range(NAE)
    for i in idx:
        reset(); extra2(); pts = A.build_e(i / (NAE - 1), cover=False)
        studio(A.VIEW_E, field=176.0, tgt=(2.0, 8.0, 8.0), aspect=1.25)
        inf = proj_info(pts); inf['field'] = 176.0
        render('e_%02d' % i, inf)


if __name__ == '__main__':
    a = sys.argv[1:]
    {'fv': job_fv, 'fw': job_fw, 'ww': job_ww, 'wg': job_wg, 'mq': job_mq, 'can': job_can, 'ae': job_ae}[a[0]](a[1:])
