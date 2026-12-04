# -*- coding: utf-8 -*-
"""Carcasa de evacuare vazuta din fata, in sectiune (plan perpendicular pe ax): turbina simpla (melc stramt / larg)
si geometria variabila in carcasa (9 pozitii ale paletelor) + bucla rotii turbinei.
   python3 front.py fixS | fixL | vnt 0..8 | wheel | all"""
from base import *

XC = 45.2                     # planul sectiunii
VIEW = (-1.0, 0.10, -0.085)
TGT = (45.0, -5.0, -11.0)
FIELD = 204.0
ALPHAS = [10, 15, 20, 26, 31, 36, 42, 47, 52]
RP, CH, TCK, PIV = 28.6, 15.0, 0.17, 0.42
NV = 11


def set_volute(k):
    def tv(phi):
        r = (13.0 - 10.0 * (max(phi, 0.0) / 340.0) ** 0.85) * k; a = math.radians(phi)
        Rc = 36.0 + 0.9 * r; xv = 43.0 + 0.6 * r
        return (xv, Rc * math.cos(a), Rc * math.sin(a)), r
    T.tvol = tv


def vane_poly(k, alpha_deg, rp=RP, c=CH):
    ph = 2 * PI * (k + 0.25) / NV; al = math.radians(alpha_deg)
    rh = Vector((math.cos(ph), math.sin(ph))); th = Vector((-math.sin(ph), math.cos(ph)))
    d = th * math.cos(al) - rh * math.sin(al); n = Vector((-d.y, d.x))
    P = rh * rp; top, bot = [], []
    for i in range(25):
        xi = (1 - math.cos(PI * i / 24)) / 2
        yt = 5 * TCK * c * (0.2969 * math.sqrt(xi) - 0.126 * xi - 0.3516 * xi ** 2 + 0.2843 * xi ** 3 - 0.1036 * xi ** 4)
        camber = 0.03 * c * 4 * xi * (1 - xi)
        q = P + d * (c * (xi - PIV))
        top.append(q + n * (camber + yt)); bot.append(q + n * (camber - yt))
    poly = [(p.x, p.y) for p in top] + [(p.x, p.y) for p in reversed(bot[1:-1])]
    return P, poly, ph


def build_vanes(alpha, x0=38.5, x1=45.45, pin0=33.4):
    obs = []
    for k in range(NV):
        P, poly, ph = vane_poly(k, alpha)
        obs.append(T.extrude(f'vane{k}', poly, 'x', x0, x1))
        obs.append(T.cyl(f'vpin{k}', (pin0, P.x, P.y), (x0 + 0.1, P.x, P.y), 1.5, segs=24))
    return T.join(obs, 'vanes')


def build_front(kind, alpha=None):
    sc = reset()
    set_volute({'fixS': 0.62, 'fixL': 1.22}.get(kind, 1.0))
    turb, tinfo = T.build_turbine_housing()
    # legatura libera dintre melc si canalul dinspre roata, de jur imprejur
    T.bool_many(turb, [T.revolve_x('slot', [(38.5, 34.5), (45.5, 34.5), (45.5, 37.8), (38.5, 37.8)], segs=160)])
    cut_keep(turb, 'x', XC, '-')
    setm(turb, 'th_steel', cut='x', side=1, at=XC, extra=('iron_mach', lambda c, n: T.pred_turb(c, n, tinfo)))
    # peretele din spate (flansa carcasei centrale + ecranul termic), simplificat
    bp = T.revolve_x('backwall', [(24.0, 6.0), (24.0, 34.8), (30.8, 34.8), (30.8, 35.9), (36.8, 35.9), (36.8, 22.6), (37.6, 21.6), (37.6, 6.0)], segs=160)
    setm(bp, 'sheet')
    if alpha is None:
        fl = T.revolve_x('floor', [(36.8, 22.6), (36.8, 35.9), (38.5, 35.9), (38.5, 22.6)], segs=160); setm(fl, 'iron')
    else:
        nr = T.revolve_x('nozzle_ring', [(36.8, 22.8), (36.8, 35.9), (38.5, 35.9), (38.5, 22.8)], segs=160); setm(nr, 'vnt_ring')
        v = build_vanes(alpha); cut_keep(v, 'x', XC, '-'); setm(v, 'vnt_hi', cut='x', side=1, at=XC)
    tw = T.build_turbine_wheel(); setm(tw, 'wheel_t'); tw['layer'] = 'wheel'
    studio(VIEW, field=FIELD, tgt=TGT)
    return tw, tinfo


def info_front(tinfo):
    pts = {'c': (XC, 0, 0), 'inlet': tuple(tinfo['flange_c'])}
    # axa melcului (dupa rotirea carcasei) si intrarea
    vol = []
    for ph in range(0, 346, 5):
        p, r = T.tvol(ph); q = T.rotx_pt(p, T.T_ROT); vol.append((XC, q[1], q[2]))
    ip, ir = T.turb_inlet()
    inl = [(XC,) + tuple(T.rotx_pt(p, T.T_ROT))[1:] for p in ip]
    inf = proj_info(pts)
    sc = bpy.context.scene; cam = sc.camera
    def P(v):
        c = world_to_camera_view(sc, cam, Vector(v)); return (c.x, 1.0 - c.y)
    inf['vol'] = [P(v) for v in vol]; inf['inl'] = [P(v) for v in inl]
    inf['vol_r'] = [T.tvol(ph)[1] for ph in range(0, 346, 5)]
    inf['xc'] = XC; inf['field'] = FIELD; inf['t_rot'] = T.T_ROT
    return inf


def job(a):
    if a[0] in ('fixS', 'fixL'):
        tw, ti = build_front(a[0]); render('front_' + a[0], info_front(ti), hide=('wheel',))
    elif a[0] == 'vnt':
        for i in ([int(v) for v in a[1:]] or range(len(ALPHAS))):
            tw, ti = build_front('vnt', ALPHAS[i]); inf = info_front(ti); inf['alpha'] = ALPHAS[i]
            render('front_vnt%d' % i, inf, hide=('wheel',))
    elif a[0] == 'wheel':
        tw, ti = build_front('vnt', 30)
        sc = bpy.context.scene; sc.render.motion_blur_shutter = 0.5
        bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
        for j in ([int(v) for v in a[1:]] or range(6)):
            ang = 6.0 * j
            tw.animation_data_clear()
            for f, an in ((9, ang - 6.0), (10, ang), (11, ang + 6.0)):
                tw.rotation_euler = (math.radians(an), 0, 0); tw.keyframe_insert('rotation_euler', index=0, frame=f)
            sc.frame_set(10)
            render('front_wheel%d' % j, None, only=('wheel',), mblur=True)
    elif a[0] == 'test':
        tw, ti = build_front(a[1], float(a[2]) if len(a) > 2 else None)
        render('test_front', info_front(ti))


if __name__ == '__main__':
    job(sys.argv[1:])
