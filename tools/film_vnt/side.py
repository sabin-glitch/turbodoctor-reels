# -*- coding: utf-8 -*-
"""Carcasa de evacuare cu wastegate, in sectiune prin ax (planul y = 0), cu capsula pe presiune, tija, parghia si clapeta.
   python3 side.py wg [stari...] | wheel | test u"""
from base import *
import front as F

K_VOL = 0.62
PORT_Z, PORT_R = -44.0, 5.2
SEAT_X = 78.0
SH = Vector((84.5, 0.0, -31.5))          # axul clapetei (de-a lungul lui Y)
LEV = 38.5                               # parghia de afara
YA = 20.0                                # planul tijei / capsulei
CAN = Vector((-28.0, YA, -70.0))
TH_MAX = math.radians(18.0)
VIEW = (0.305, 0.939, -0.156)
TGT = (14.0, 0.0, -16.0)
FIELD = 200.0
NS = 7


def roty(v, a, c):
    v = Vector(v) - c
    return Vector((v.x * math.cos(a) + v.z * math.sin(a), v.y, -v.x * math.sin(a) + v.z * math.cos(a))) + c


def build_static():
    F.set_volute(K_VOL)
    turb, tinfo = T.build_turbine_housing()
    T.bool_many(turb, [T.revolve_x('slot', [(38.5, 34.5), (45.5, 34.5), (45.5, 37.8), (38.5, 37.8)], segs=160)])
    boss = T.extrude('boss', T.rrect(75.0, -39.0, 26.2, 17.0, 6.0), 'y', -16.0, 16.0)      # (x, z) extrudat pe y
    T.apply_bool(turb, boss, 'UNION'); bpy.data.objects.remove(boss, do_unlink=True)
    cuts = [T.cyl('port', (49.0, 0, PORT_Z), (SEAT_X + 0.2, 0, PORT_Z), PORT_R, segs=48),
            T.extrude('chamber', T.rrect(90.0, -36.0, 12.0, 14.5, 4.0), 'y', -10.5, 10.5),
            T.cyl('shaft_h', (SH.x, -1, SH.z), (SH.x, 30, SH.z), 2.9, segs=32)]
    T.bool_many(turb, cuts)
    cut_keep(turb, 'y', 0.0, '+')
    setm(turb, 'th_steel', cut='y', side=-1, at=0.0, extra=('iron_mach', lambda c, n: T.pred_turb(c, n, tinfo)))
    bw = T.revolve_x('backwall', [(24.0, 6.0), (24.0, 34.8), (30.8, 34.8), (30.8, 35.9), (38.5, 35.9), (38.5, 22.6), (37.6, 21.6), (37.6, 6.0)], segs=160)
    cut_keep(bw, 'y', 0.0, '+'); setm(bw, 'sheet', cut='y', side=-1, at=0.0)
    st = T.revolve_x('stub', [(8.0, 0.0), (8.0, 4.0), (37.9, 4.0), (37.9, 0.0)], segs=64); setm(st, 'shaft')
    # suportul capsulei + capsula (taiata prin axa ei, la y = YA)
    brk = T.box('bracket', -8.0, 26.0, YA + 9.0, YA + 11.0, -98.0, -40.0); setm(brk, 'zinc')
    brk2 = T.box('bracket2', -7.0, -4.6, YA - 16.0, YA + 11.0, -98.0, -44.0); setm(brk2, 'zinc')
    can = T.revolve_x('can', [(-26.0, 5.0), (-26.0, 21.0), (-22.0, 25.5), (-1.6, 27.6), (-1.6, 30.6), (1.6, 30.6), (1.6, 27.6), (20.0, 26.0),
                              (25.0, 21.0), (27.0, 4.2), (25.6, 4.2), (23.8, 20.4), (19.4, 24.6), (0.0, 26.2), (-21.4, 24.2), (-24.6, 20.4), (-24.6, 5.0)], segs=96)
    xf(can, Matrix.Translation(CAN)); cut_keep(can, 'y', YA, '+'); setm(can, 'zinc_cut', cut='y', side=-1, at=YA)
    nip = T.cyl('nipple', tuple(CAN + Vector((-25.0, 0, 12.0))), tuple(CAN + Vector((-37.0, 0, 12.0))), 2.6, segs=24); setm(nip, 'zinc')
    hp = [CAN + Vector((-33.0, 0, 12.0)), CAN + Vector((-43.0, 0, 12.0)), CAN + Vector((-51.0, 0.5, 19.0)), CAN + Vector((-55.0, 1.0, 38.0)),
          CAN + Vector((-56.0, 2.0, 90.0)), CAN + Vector((-57.0, 3.0, 170.0))]
    hs = []
    for i in range(len(hp) - 1):
        for k in range(8): hs.append(tuple(hp[i].lerp(hp[i + 1], k / 8)))
    hs.append(tuple(hp[-1]))
    hose = T.sweep('hose', hs, [3.6] * len(hs), segs=20); setm(hose, 'hose_bl')
    tw = T.build_turbine_wheel(); setm(tw, 'wheel_t'); tw['layer'] = 'wheel'
    return tinfo, tw


def build_moving(u):
    th = TH_MAX * u
    obs = []
    def add(ob, key, cut=None, at=0.0):
        setm(ob, key, cut=cut, side=-1, at=at); ob['layer'] = 'mov'; obs.append(ob); return ob
    R = Matrix.Translation(SH) @ Matrix.Rotation(-th, 4, 'Y') @ Matrix.Translation(-SH)
    flap = T.revolve_x('flap', [(SEAT_X, 0.0), (SEAT_X, 7.6), (SEAT_X + 0.8, 8.0), (SEAT_X + 2.6, 8.0), (SEAT_X + 2.6, 2.4), (SEAT_X + 4.6, 2.4), (SEAT_X + 4.6, 0.0)], segs=64)
    xf(flap, Matrix.Translation(Vector((0, 0, PORT_Z)))); xf(flap, R); add(flap, 'steel_dk')
    arm = T.extrude('arm', T.stadium2((SEAT_X + 3.6, PORT_Z), (SH.x, SH.z), 3.0), 'y', -2.2, 2.2); xf(arm, R); add(arm, 'steel_dk')
    sh = T.cyl('wg_shaft', (SH.x, -3.0, SH.z), (SH.x, YA + 3.5, SH.z), 2.6, segs=32); add(sh, 'steel')
    pin0 = SH + Vector((0, 0, -LEV))
    lev = T.extrude('lever', T.stadium2((SH.x, SH.z), (pin0.x, pin0.z), 4.6), 'y', YA - 1.4, YA + 1.4); xf(lev, R); add(lev, 'zinc')
    pin = Vector((SH.x + LEV * math.sin(th), YA, SH.z - LEV * math.cos(th)))
    add(T.cyl('lev_pin', (pin.x, YA - 3.4, pin.z), (pin.x, YA + 3.4, pin.z), 2.0, segs=24), 'steel')
    px = -14.0 + 12.0 * u          # pistonul fata de centrul capsulei
    P0 = CAN + Vector((px + 1.0, 0, 0))
    add(T.cyl('rod', tuple(P0), tuple(pin + Vector((-4.0, 0, 0))), 2.2, segs=24), 'steel')
    add(T.cyl('rod_end', tuple(pin + Vector((-7.0, 0, 0))), tuple(pin + Vector((4.6, 0, 0))), 3.6, segs=24), 'zinc')
    pist = T.revolve_x('piston', [(px - 1.4, 0.0), (px - 1.4, 17.5), (px + 0.6, 18.5), (px + 0.6, 0.0)], segs=64)
    xf(pist, Matrix.Translation(CAN)); cut_keep(pist, 'y', YA, '+'); add(pist, 'steel', cut='y', at=YA)
    mid = (px - 1.4 + (-1.0)) / 2
    dia = T.revolve_x('diaphragm', [(px - 2.6, 0.0), (px - 2.6, 18.2), (mid - 2.2, 22.6), (-1.2, 25.4), (-1.2, 30.2), (0.0, 30.2), (0.0, 25.0),
                                    (mid - 1.0, 21.8), (px - 1.4, 17.4), (px - 1.4, 0.0)], segs=96)
    xf(dia, Matrix.Translation(CAN)); cut_keep(dia, 'y', YA, '+'); add(dia, 'rubber', cut='y', at=YA)
    L = 24.6 - (px + 0.6)
    spr = helix('spring', tuple(CAN + Vector((px + 0.8, 0, 0))), (1, 0, 0), 12.0, 1.25, 5.0, L - 0.4)
    cut_keep(spr, 'y', YA, '+'); add(spr, 'spring', cut='y', at=YA)
    return obs, pin


def info_side(tinfo):
    F.set_volute(K_VOL)
    pb, rb = T.tvol(0.0); pb = T.rotx_pt(pb, T.T_ROT)
    pt, rt = T.tvol(180.0); pt = T.rotx_pt(pt, T.T_ROT)
    pts = {'vol_bot': (pb[0], 0, pb[2]), 'vol_top': (pt[0], 0, pt[2]), 'port0': (50.0, 0, PORT_Z), 'port1': (SEAT_X, 0, PORT_Z),
           'ch1': (86.0, 0, -42.0), 'ch2': (92.0, 0, -28.0), 'out_b': (104.0, 0, -14.0), 'noz_b': (42.0, 0, -30.0), 'noz_t': (42.0, 0, 30.0),
           'wh_b': (46.0, 0, -15.0), 'wh_t': (46.0, 0, 15.0), 'ex_b': (72.0, 0, -9.0), 'ex_t': (72.0, 0, 9.0), 'out_t': (106.0, 0, 8.0),
           'out_m': (106.0, 0, -4.0), 'wheel': (52.0, 0, 0.0), 'flap': (SEAT_X + 2.0, 0, PORT_Z), 'can': tuple(CAN), 'can_in': tuple(CAN + Vector((-14.0, 0, 0))),
           'nipple': tuple(CAN + Vector((-36.0, 0, 12.0))), 'hose_top': tuple(CAN + Vector((-56.0, 2.0, 90.0))), 'lever': (SH.x, YA, SH.z - LEV),
           'shaft': tuple(SH), 'spring': tuple(CAN + Vector((10.0, 0, 9.0))), 'rod': (30.0, YA, -70.0), 'c': (0, 0, 0)}
    inf = proj_info(pts); inf['field'] = FIELD
    return inf


def job(a):
    if a[0] == 'wg':
        for i in ([int(v) for v in a[1:]] or range(NS)):
            reset(); tinfo, tw = build_static(); build_moving(i / (NS - 1))
            studio(VIEW, field=FIELD, tgt=TGT)
            render('wg_%d' % i, info_side(tinfo), hide=('wheel',))
    elif a[0] == 'wheel':
        reset(); tinfo, tw = build_static(); studio(VIEW, field=FIELD, tgt=TGT)
        sc = bpy.context.scene; sc.render.motion_blur_shutter = 0.5
        bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
        for j in ([int(v) for v in a[1:]] or range(6)):
            ang = 6.0 * j; tw.animation_data_clear()
            for f, an in ((9, ang - 6.0), (10, ang), (11, ang + 6.0)):
                tw.rotation_euler = (math.radians(an), 0, 0); tw.keyframe_insert('rotation_euler', index=0, frame=f)
            sc.frame_set(10)
            render('wg_wheel%d' % j, None, only=('wheel',), mblur=True)
    elif a[0] == 'test':
        reset(); tinfo, tw = build_static(); build_moving(float(a[1]))
        studio(VIEW, field=FIELD, tgt=TGT)
        render('test_side', info_side(tinfo))


if __name__ == '__main__':
    job(sys.argv[1:])
