# -*- coding: utf-8 -*-
"""Actuatoarele: capsula pe presiune (p), pe vacuum (v), pe vacuum cu senzor de pozitie (s), actuatorul electronic (e)
si lantul de vacuum (vac).   python3 act.py p|v|s [i..] | sx | e [i..] | ex | vac | test <kind> <u> [ext]"""
from base import *

NS = 7
CANP = [(-26.0, 5.0), (-26.0, 21.0), (-22.0, 25.5), (-1.6, 27.6), (-1.6, 30.6), (1.6, 30.6), (1.6, 27.6), (20.0, 26.0),
        (25.0, 21.0), (27.0, 4.2), (25.6, 4.2), (23.8, 20.4), (19.4, 24.6), (0.0, 26.2), (-21.4, 24.2), (-24.6, 20.4), (-24.6, 5.0)]
VIEW_C = (0.26, 0.93, -0.25)


def curve(pts, n=10):
    out = []
    P = [Vector(p) for p in pts]
    for i in range(len(P) - 1):
        for k in range(n): out.append(tuple(P[i].lerp(P[i + 1], k / n)))
    out.append(tuple(P[-1]))
    # netezire simpla
    for _ in range(3):
        Q = [Vector(p) for p in out]
        for i in range(1, len(Q) - 1): out[i] = tuple((Q[i - 1] + Q[i] * 2 + Q[i + 1]) / 4)
    return out


def build_can(kind, u, cut=True, O=(0, 0, 0), hose=True, tag='static'):
    O = Vector(O); M = Matrix.Translation(O)
    def add(ob, key, c=True):
        xf(ob, M)
        if cut and c:
            cut_keep(ob, 'y', O.y, '+'); setm(ob, key, cut='y', side=-1, at=O.y)
        else:
            setm(ob, key)
        ob['layer'] = tag; return ob
    px = (-14.0 + 12.0 * u) if kind == 'p' else (-2.0 - 12.0 * u)
    add(T.revolve_x('can', CANP, segs=96), 'zinc_cut')
    if kind != 's':
        add(T.revolve_x('cap_plug', [(-26.0, 0.0), (-26.0, 5.4), (-24.6, 5.4), (-24.6, 0.0)], segs=48), 'zinc_cut')
    add(T.cyl('nipple', (-25.0, 0, -13.0), (-37.0, 0, -13.0), 2.6, segs=24), 'zinc', c=False)
    if hose:
        hp = curve([(-33.0, 0, -13.0), (-45.0, 0, -13.0), (-58.0, 0, -16.0), (-72.0, 0, -26.0), (-96.0, 0, -34.0), (-130.0, 0, -38.0)], 8)
        add(T.sweep('hose', hp, [3.7] * len(hp), segs=20), 'hose_bl' if kind == 'p' else 'hose', c=False)
    for s in (-1, 1):
        add(T.cyl(f'stud{s}', (24.0, 0, s * 13.5), (37.0, 0, s * 13.5), 2.4, segs=20), 'zinc', c=False)
        nut = T.prism_x(f'studn{s}', 6, 3.8, 30.0, 33.2); xf(nut, Matrix.Translation(Vector((0, 0, s * 13.5)))); add(nut, 'zinc', c=False)
    add(T.revolve_x('boot', [(27.0, 3.0), (27.0, 6.6), (30.0, 5.6), (34.0, 3.4), (34.0, 3.0)], segs=48), 'rubber')
    add(T.revolve_x('piston', [(px - 1.4, 0.0), (px - 1.4, 17.5), (px + 0.6, 18.5), (px + 0.6, 0.0)], segs=64), 'steel')
    mid = (px - 1.4 + (-1.0)) / 2
    add(T.revolve_x('diaphragm', [(px - 2.6, 0.0), (px - 2.6, 18.2), (mid - 2.2, 22.6), (-1.2, 25.4), (-1.2, 30.2), (0.0, 30.2), (0.0, 25.0),
                                  (mid - 1.0, 21.8), (px - 1.4, 17.4), (px - 1.4, 0.0)], segs=96), 'rubber')
    if kind == 'p':
        add(helix('spring', (px + 0.8, 0, 0), (1, 0, 0), 12.0, 1.25, 5.0, 24.4 - (px + 0.8)), 'spring')
    else:
        add(helix('spring', (-24.4, 0, 0), (1, 0, 0), 13.0, 1.25, 4.5, (px - 2.8) + 24.4), 'spring')
    add(T.cyl('rod', (px, 0, 0), (px + 66.0, 0, 0), 2.2, segs=24), 'steel', c=False)
    add(T.cyl('rod_end', (px + 62.0, 0, 0), (px + 74.0, 0, 0), 3.4, segs=24), 'zinc', c=False)
    add(T.cyl('rod_eye', (px + 76.0, -3.0, 0), (px + 76.0, 3.0, 0), 4.6, segs=32), 'zinc', c=False)
    for i, w in enumerate((56.0, 60.0)):
        add(T.prism_x(f'rnut{i}', 6, 3.9, px + w, px + w + 3.0, rot=0.2), 'zinc', c=False)
    if kind == 's':
        add(T.revolve_x('sens_body', [(-49.0, 0.0), (-49.0, 9.6), (-27.4, 9.6), (-27.4, 11.5), (-24.6, 11.5), (-24.6, 6.6), (-46.6, 6.6), (-46.6, 0.0)], segs=64), 'plastic_bk')
        add(T.cyl('sens_stem', (px - 20.0, 0, 0), (px - 1.4, 0, 0), 1.3, segs=16), 'plastic_wh')
        add(T.cyl('sens_magnet', (px - 29.0, 0, 0), (px - 20.0, 0, 0), 2.7, segs=24), 'magnet')
        add(T.box('sens_pcb', -45.5, -27.0, -3.6, 3.6, 4.9, 5.7), 'pcb')
        for xx in (-41.0, -33.0):
            add(T.box(f'sens_ic{xx}', xx - 2.0, xx + 2.0, -1.6, 1.6, 3.9, 4.9), 'chip')
        con = T.box('sens_con', -45.0, -31.0, -6.5, 6.5, 8.6, 23.0)
        T.bool_many(con, [T.box('sens_con_c', -43.0, -33.0, -4.5, 4.5, 13.0, 24.0)])
        add(con, 'plastic_bk')
        for xx in (-41.0, -38.0, -35.0):
            add(T.box(f'sens_pin{xx}', xx - 0.5, xx + 0.5, -0.5, 0.5, 5.7, 20.5), 'gold', c=False)
    return px


def can_pts(px):
    return {'can': (0, 0, 0), 'cap_ch': (-14.0, 0, -12.0), 'rod_ch': (12.0, 0, -12.0), 'nipple': (-36.0, 0, -13.0), 'hose': (-72.0, 0, -26.0),
            'hose_end': (-112.0, 0, -36.0), 'piston': (px, 0, 8.0), 'dia': (px - 2.0, 0, 21.0), 'spring_p': (12.0, 0, 12.5), 'spring_v': (-14.0, 0, 13.0),
            'rod': (px + 45.0, 0, 0), 'eye': (px + 76.0, 0, 0), 'sensor': (-38.0, 0, 5.3), 'magnet': (px - 24.5, 0, 0), 'conn': (-38.0, 0, 22.0),
            'c': (0, 0, 0)}


# ------------------------------------------------------------------ actuatorul electronic
WC = Vector((14.0, 1.1, 0.0)); SC = Vector((-11.5, 7.9, 0.0))


def zgear(name, z, m, z0, z1, c, rot, bore=0.0):
    g = gear(name, z, m, z0, z1, bore=bore, rot=rot)
    xf(g, Matrix.Rotation(math.radians(-90.0), 4, 'Y')); xf(g, Matrix.Translation(Vector((c.x, c.y, 0)))); return g


def build_e(u, cover=False):
    ps = math.radians(-18.0 + 36.0 * u)
    def add(ob, key): setm(ob, key); return ob
    body = T.extrude('ebox', T.rrect(0, 0, 41.0, 31.0, 6.0), 'z', -3.0, 30.0)
    T.bool_many(body, [T.extrude('ebox_i', T.rrect(0, 0, 38.0, 28.0, 4.0), 'z', 0.0, 31.0)])
    for i, (x, y) in enumerate(((-34.0, -34.0), (34.0, -34.0), (38.0, 30.0))):
        lug = T.extrude(f'lug{i}', T.rrect(x, y, 7.0, 7.0, 3.0), 'z', -3.0, 6.0)
        T.bool_many(lug, [T.cyl(f'lugh{i}', (x, y, -4), (x, y, 7), 3.0, segs=24)])
        T.apply_bool(body, lug, 'UNION'); bpy.data.objects.remove(lug, do_unlink=True)
    add(body, 'alu_cast')
    con = T.box('econ', -57.0, -40.5, -11.0, 11.0, 5.0, 25.0)
    T.bool_many(con, [T.box('econ_c', -58.0, -46.0, -8.5, 8.5, 8.0, 22.0)]); add(con, 'plastic_bk')
    for i in range(5):
        add(T.box(f'epin{i}', -56.0, -44.0, -6.6 + i * 3.3 - 0.5, -6.6 + i * 3.3 + 0.5, 14.5, 15.5), 'gold')
    add(T.cyl('motor', (-35.0, -14.0, 13.0), (-3.0, -14.0, 13.0), 11.0, segs=64), 'steel_dk')
    add(T.cyl('motor_cap', (-3.0, -14.0, 13.0), (0.0, -14.0, 13.0), 9.0, segs=48), 'zinc')
    add(T.cyl('mshaft', (0.0, -14.0, 13.0), (30.0, -14.0, 13.0), 1.6, segs=20), 'steel')
    add(T.cyl('worm_core', (3.0, -14.0, 13.0), (25.0, -14.0, 13.0), 2.5, segs=24), 'steel')
    w = helix('worm', (3.5, -14.0, 13.0), (1, 0, 0), 3.3, 0.95, 6.5, 21.0, segs=18, seg2=8)
    xf(w, Matrix.Translation(Vector((0, -14.0, 13.0))) @ Matrix.Rotation(-ps * 9.0, 4, 'X') @ Matrix.Translation(Vector((0, 14.0, -13.0))))
    add(w, 'steel')
    add(T.box('wbear', 26.0, 31.0, -19.0, -9.0, 0.0, 18.0), 'alu_mach')
    ratio = 20.9 / 5.5
    add(zgear('wwheel', 28, 0.85, 10.6, 15.4, WC, -ps * ratio, bore=0.0), 'plastic_wh')
    add(zgear('pinion', 10, 1.1, 15.4, 22.0, WC, -ps * ratio + 0.3), 'steel')
    add(T.cyl('wpost', (WC.x, WC.y, 0.0), (WC.x, WC.y, 24.0), 2.2, segs=24), 'steel')
    sec = zgear('sector', 38, 1.1, 16.0, 21.0, SC, 0.0)
    a0, a1 = math.radians(-58.0), math.radians(52.0)
    wedge = [(SC.x, SC.y)] + [(SC.x + 40.0 * math.cos(a0 + (a1 - a0) * k / 16), SC.y + 40.0 * math.sin(a0 + (a1 - a0) * k / 16)) for k in range(17)]
    wd = T.extrude('wedge', wedge, 'z', 14.0, 23.0)
    hub = T.cyl('sec_hub', (SC.x, SC.y, 16.0), (SC.x, SC.y, 21.0), 8.0, segs=48)
    T.apply_bool(sec, wd, 'INTERSECT'); bpy.data.objects.remove(wd, do_unlink=True)
    T.apply_bool(sec, hub, 'UNION'); bpy.data.objects.remove(hub, do_unlink=True)
    Rz = Matrix.Translation(Vector((SC.x, SC.y, 0))) @ Matrix.Rotation(ps, 4, 'Z') @ Matrix.Translation(Vector((-SC.x, -SC.y, 0)))
    xf(sec, Rz); add(sec, 'plastic_wh')
    add(T.cyl('oshaft', (SC.x, SC.y, -14.0), (SC.x, SC.y, 24.0), 4.0, segs=32), 'steel')
    add(T.cyl('omagnet', (SC.x, SC.y, 24.0), (SC.x, SC.y, 26.2), 3.6, segs=32), 'magnet')
    E = Vector((SC.x - 36.0 * math.sin(ps), SC.y + 36.0 * math.cos(ps), 0))
    add(T.extrude('olever', T.stadium2((SC.x, SC.y), (E.x, E.y), 5.2), 'z', -12.5, -9.5), 'zinc')
    add(T.cyl('opin', (E.x, E.y, -15.0), (E.x, E.y, -6.0), 2.2, segs=24), 'steel')
    add(T.cyl('orod', (E.x, E.y, -7.4), (E.x + 78.0, E.y + 3.0, -7.4), 2.2, segs=24), 'steel')
    add(T.cyl('orod_end', (E.x - 4.5, E.y, -7.4), (E.x + 9.0, E.y + 0.4, -7.4), 3.5, segs=24), 'zinc')
    add(T.box('pcb', -36.5, -17.0, -1.0, 26.5, 4.0, 5.6), 'pcb')
    for i, (x, y, sx, sy) in enumerate(((-30.0, 18.0, 5.0, 5.0), (-23.0, 8.0, 3.0, 4.0), (-31.0, 4.0, 2.2, 3.0), (-22.5, 21.0, 2.5, 2.0))):
        add(T.box(f'ic{i}', x - sx, x + sx, y - sy, y + sy, 5.6, 7.4), 'chip')
    arm = T.box('sens_arm', -19.0, -8.0, 4.4, 11.4, 27.0, 28.4); add(arm, 'pcb')
    add(T.box('sens_ic', -14.0, -9.0, 5.4, 10.4, 26.2, 27.0), 'chip')
    add(T.cyl('sens_post', (-18.0, 8.0, 5.6), (-18.0, 8.0, 27.0), 1.4, segs=12), 'plastic_bk')
    if cover:
        cv = T.extrude('cover', T.rrect(0, 0, 41.0, 31.0, 6.0), 'z', 30.0, 33.0)
        for i in range(5):
            r = T.box(f'rib{i}', -30.0 + i * 15.0 - 1.2, -30.0 + i * 15.0 + 1.2, -24.0, 24.0, 33.0, 35.0)
            T.apply_bool(cv, r, 'UNION'); bpy.data.objects.remove(r, do_unlink=True)
        add(cv, 'alu_cast')
    return {'motor': (-19.0, -14.0, 24.0), 'worm': (14.0, -14.0, 16.0), 'wwheel': (WC.x + 6.0, WC.y + 6.0, 15.4), 'sector': (SC.x + 14.0, SC.y + 12.0, 21.0),
            'magnet': (SC.x, SC.y, 26.2), 'pcb': (-28.0, 14.0, 7.4), 'conn': (-50.0, 0.0, 25.0), 'lever': (E.x, E.y, -9.5), 'rod': (E.x + 50.0, E.y + 2.0, -7.4),
            'box': (36.0, -26.0, 30.0), 'c': (0, 0, 0), 'pinion': (WC.x, WC.y, 22.0)}


VIEW_E = (0.20, 0.50, -0.84)


# ------------------------------------------------------------------ lantul de vacuum
def build_vac():
    def add(ob, key): setm(ob, key); return ob
    PP = Vector((-128.0, 0.0, 24.0)); RV = Vector((-52.0, 0.0, -30.0)); EV = Vector((30.0, 0.0, 22.0)); CV = Vector((124.0, 0.0, -30.0))
    add(T.extrude('pump_fl', T.rrect(PP.x, PP.z, 30.0, 27.0, 8.0), 'y', 14.0, 19.0), 'alu_cast')
    add(T.cyl('pump_body', (PP.x, 14.0, PP.z), (PP.x, -12.0, PP.z), 24.0, segs=64), 'alu_mach')
    add(T.cyl('pump_cap', (PP.x, -12.0, PP.z), (PP.x, -15.0, PP.z), 20.0, segs=64), 'alu_cast')
    for a in (30, 150, 270):
        x = PP.x + 15.0 * math.cos(math.radians(a)); z = PP.z + 15.0 * math.sin(math.radians(a))
        add(T.cyl(f'pb{a}', (x, -15.0, z), (x, -17.4, z), 3.0, segs=6), 'zinc')
    add(T.cyl('pump_nip', (PP.x + 20.0, 0.0, PP.z + 8.0), (PP.x + 38.0, 0.0, PP.z + 8.0), 3.0, segs=24), 'zinc')
    res = T.revolve_x('reservoir', [(22.0 * math.cos(PI * k / 24), 22.0 * math.sin(PI * k / 24)) for k in range(25)], segs=64)
    xf(res, Matrix.Translation(RV)); add(res, 'plastic_bk')
    add(T.revolve_x('res_seam', [(-1.2, 21.6), (-1.2, 23.4), (1.2, 23.4), (1.2, 21.6)], segs=64), 'plastic_bk').data.transform(Matrix.Translation(RV))
    for s in (-1, 1):
        add(T.cyl(f'res_nip{s}', (RV.x + s * 9.0, 0, RV.z + 19.0), (RV.x + s * 9.0, 0, RV.z + 33.0), 2.8, segs=24), 'plastic_bk')
    add(T.box('ev_body', EV.x - 13.0, EV.x + 13.0, -13.0, 13.0, EV.z - 22.0, EV.z + 10.0), 'plastic_bk')
    add(T.cyl('ev_coil', (EV.x, 0, EV.z - 22.0), (EV.x, 0, EV.z - 36.0), 11.5, segs=48), 'plastic_bk')
    add(T.cyl('ev_ring', (EV.x, 0, EV.z - 27.0), (EV.x, 0, EV.z - 30.0), 12.2, segs=48), 'zinc')
    add(T.cyl('ev_vac', (EV.x - 12.0, 0, EV.z), (EV.x - 27.0, 0, EV.z), 2.8, segs=24), 'plastic_wh')
    add(T.cyl('ev_out', (EV.x + 12.0, 0, EV.z), (EV.x + 27.0, 0, EV.z), 2.8, segs=24), 'plastic_wh')
    add(T.cyl('ev_atm', (EV.x, 0, EV.z + 10.0), (EV.x, 0, EV.z + 19.0), 2.8, segs=24), 'plastic_wh')
    add(T.cyl('ev_filter', (EV.x, 0, EV.z + 17.0), (EV.x, 0, EV.z + 27.0), 6.5, segs=32), 'sheet')
    con = T.box('ev_con', EV.x - 7.0, EV.x + 7.0, -27.0, -12.0, EV.z - 19.0, EV.z - 5.0)
    T.bool_many(con, [T.box('ev_con_c', EV.x - 5.0, EV.x + 5.0, -28.0, -17.0, EV.z - 17.0, EV.z - 7.0)]); add(con, 'plastic_bk')
    px = build_can('v', 0.45, cut=False, O=CV, hose=False)
    h1 = curve([(PP.x + 34.0, 0, PP.z + 8.0), (PP.x + 50.0, 0, PP.z + 8.0), (RV.x - 14.0, 0, PP.z + 2.0), (RV.x - 9.0, 0, RV.z + 44.0), (RV.x - 9.0, 0, RV.z + 30.0)], 10)
    h2 = curve([(RV.x + 9.0, 0, RV.z + 30.0), (RV.x + 9.0, 0, RV.z + 46.0), (RV.x + 22.0, 0, EV.z + 2.0), (EV.x - 40.0, 0, EV.z), (EV.x - 24.0, 0, EV.z)], 10)
    h3 = curve([(EV.x + 24.0, 0, EV.z), (EV.x + 40.0, 0, EV.z), (EV.x + 50.0, 0, EV.z - 14.0), (EV.x + 50.0, 0, CV.z - 4.0), (CV.x - 44.0, 0, CV.z - 13.0), (CV.x - 34.0, 0, CV.z - 13.0)], 10)
    for i, h in enumerate((h1, h2, h3)):
        add(T.sweep(f'vhose{i}', h, [3.6] * len(h), segs=20), 'hose')
    pts = {'pump': tuple(PP + Vector((0, -15, 0))), 'res': tuple(RV), 'ev': tuple(EV + Vector((0, -13, -6))), 'ev_atm': tuple(EV + Vector((0, 0, 27.0))),
           'ev_con': tuple(EV + Vector((0, -27, -12))), 'can': tuple(CV), 'dia': tuple(CV + Vector((0, 0, 30.0))), 'rod': tuple(CV + Vector((px + 50.0, 0, 0))),
           'c': (0, 0, 0)}
    return pts, {'h1': h1, 'h2': h2, 'h3': h3}


def job(a):
    k = a[0]
    if k in ('p', 'v', 's'):
        for i in ([int(v) for v in a[1:]] or range(NS)):
            reset(); px = build_can(k, i / (NS - 1))
            studio(VIEW_C, field=196.0, tgt=(-14.0, 0, 4.0), aspect=1.5)
            inf = proj_info(can_pts(px)); inf['field'] = 196.0
            render('can%s_%d' % (k, i), inf)
    elif k == 'sx':
        reset(); px = build_can('s', 0.3, cut=False)
        studio(VIEW_C, field=196.0, tgt=(-14.0, 0, 4.0), aspect=1.5)
        render('cans_ext', proj_info(can_pts(px)))
    elif k in ('e', 'ex'):
        idx = [3] if k == 'ex' else ([int(v) for v in a[1:]] or range(NS))
        for i in idx:
            reset(); pts = build_e(i / (NS - 1), cover=(k == 'ex'))
            studio(VIEW_E, field=176.0, tgt=(2.0, 8.0, 8.0), aspect=1.25)
            inf = proj_info(pts); inf['field'] = 176.0
            render('ae_ext' if k == 'ex' else 'ae_%d' % i, inf)
    elif k == 'vac':
        reset(); pts, hs = build_vac()
        studio((0.16, 0.95, -0.26), field=356.0, tgt=(4.0, 0, -2.0), aspect=1.7)
        inf = proj_info(pts); inf['field'] = 356.0
        sc = bpy.context.scene; cam = sc.camera
        for n, h in hs.items():
            inf[n] = [(c.x, 1.0 - c.y) for c in (world_to_camera_view(sc, cam, Vector(p)) for p in h)]
        render('vac', inf)
    elif k == 'test':
        reset(); kind = a[1]
        if kind in ('p', 'v', 's'):
            px = build_can(kind, float(a[2]), cut=(len(a) < 4)); studio(VIEW_C, field=196.0, tgt=(-14.0, 0, 4.0), aspect=1.5)
        elif kind == 'e':
            build_e(float(a[2]), cover=(len(a) > 3)); studio(VIEW_E, field=176.0, tgt=(2.0, 8.0, 8.0), aspect=1.25)
        else:
            build_vac(); studio((0.16, 0.95, -0.26), field=356.0, tgt=(4.0, 0, -2.0), aspect=1.7)
        render('test_act', None)


if __name__ == '__main__':
    job(sys.argv[1:])
