# -*- coding: utf-8 -*-
"""Mecanismul geometriei variabile, singur: inel port-palete, palete cu axe, parghii, inel de comanda, parghia de comanda, opritor.
   python3 mech.py mf [i..] | mb [i..] | mx | test <view> <alpha>"""
from base import *
import front as F

LA = 6.8                 # lungimea parghiei mici
A0 = 31.0                # unghiul la care parghia mica e radiala
AC = math.radians(250.0)  # pozitia axului parghiei de comanda
RS = 45.0
ALPHAS = F.ALPHAS


def kin(alpha):
    da = math.radians(alpha - A0)
    ph0 = 2 * PI * 0.25 / F.NV
    P = Vector((F.RP * math.cos(ph0), F.RP * math.sin(ph0)))
    tip = P + LA * Vector((math.cos(ph0 + da), math.sin(ph0 + da)))
    thu = math.atan2(tip.y, tip.x) - ph0
    S = Vector((RS * math.cos(AC), RS * math.sin(AC)))
    Q = Vector((39.6 * math.cos(AC + thu), 39.6 * math.sin(AC + thu)))
    d = (Q - S).normalized()
    a = math.atan2(d.y, d.x) + math.radians(118.0)
    E = S + 19.0 * Vector((math.cos(a), math.sin(a)))
    return dict(da=da, thu=thu, S=S, Q=Q, E=E, la=a)


def build_mech(alpha, dx=None, cut_none=True):
    """dx: decalaje pe X pentru vederea desfacuta: dict(vanes, ring, arms, unison, crank)."""
    dx = dx or {}
    K = kin(alpha); obs = {}
    def tag(ob, key, grp):
        setm(ob, key); ob['layer'] = grp
        if dx.get(grp): xf(ob, Matrix.Translation(Vector((dx[grp], 0, 0))))
        obs.setdefault(grp, []).append(ob); return ob
    nr = T.revolve_x('nozzle_ring', [(36.8, 22.8), (36.8, 35.9), (38.5, 35.9), (38.5, 22.8)], segs=160)
    holes = []
    for k in range(F.NV):
        P, poly, ph = F.vane_poly(k, alpha)
        holes.append(T.cyl(f'nh{k}', (36.0, P.x, P.y), (39.0, P.x, P.y), 1.75, segs=24))
    T.bool_many(nr, holes); tag(nr, 'vnt_ring', 'ring')
    v = F.build_vanes(alpha, pin0=30.4); tag(v, 'vnt_hi', 'vanes')
    arms = []
    for k in range(F.NV):
        P, poly, ph = F.vane_poly(k, alpha)
        a = ph + K['da']; tip = P + LA * Vector((math.cos(a), math.sin(a)))
        arms.append(T.extrude(f'arm{k}', T.stadium2((P.x, P.y), (tip.x, tip.y), 2.4), 'x', 33.5, 35.1))
        arms.append(T.cyl(f'tip{k}', (31.0, tip.x, tip.y), (35.1, tip.x, tip.y), 1.45, segs=20))
    tag(T.join(arms, 'arms'), 'steel', 'arms')
    un = T.revolve_x('unison', [(31.2, 32.7), (31.2, 40.6), (33.0, 40.6), (33.0, 32.7)], segs=160)
    cuts = []
    for k in range(F.NV):
        ph = 2 * PI * (k + 0.25) / F.NV + K['thu']
        rh = Vector((math.cos(ph), math.sin(ph))); th = Vector((-math.sin(ph), math.cos(ph)))
        c = [rh * 32.0 - th * 1.6, rh * 37.4 - th * 1.6, rh * 37.4 + th * 1.6, rh * 32.0 + th * 1.6]
        cuts.append(T.extrude(f'us{k}', [(p.x, p.y) for p in c], 'x', 30.8, 33.4))
    ph = AC + K['thu']; rh = Vector((math.cos(ph), math.sin(ph))); th = Vector((-math.sin(ph), math.cos(ph)))
    c = [rh * 37.9 - th * 1.75, rh * 41.6 - th * 1.75, rh * 41.6 + th * 1.75, rh * 37.9 + th * 1.75]
    cuts.append(T.extrude('usc', [(p.x, p.y) for p in c], 'x', 30.8, 33.4))
    T.bool_many(un, cuts); tag(un, 'vnt', 'unison')
    S, Q, E = K['S'], K['Q'], K['E']
    cr = [T.extrude('crank_in', T.stadium2((S.x, S.y), (Q.x, Q.y), 3.2), 'x', 28.8, 30.8),
          T.cyl('crank_pin', (28.8, Q.x, Q.y), (33.0, Q.x, Q.y), 1.55, segs=20),
          T.cyl('crank_shaft', (8.4, S.x, S.y), (30.8, S.x, S.y), 3.0, segs=32)]
    tag(T.join(cr, 'crank'), 'steel', 'crank')
    lv = [T.extrude('lever', T.stadium2((S.x, S.y), (E.x, E.y), 4.4), 'x', 10.0, 12.6),
          T.cyl('lever_pin', (7.0, E.x, E.y), (13.6, E.x, E.y), 2.0, segs=24)]
    tag(T.join(lv, 'lever'), 'zinc', 'crank')
    # opritorul de debit minim: surub + bloc fix, atins de parghie cand paletele sunt la deschiderea minima
    K0 = kin(ALPHAS[0]); K1 = kin(ALPHAS[1])
    t = (K0['E'] - K1['E']).normalized(); E0 = K0['E']
    p0 = E0 + t * 2.1; p1 = E0 + t * 13.0
    st = [T.cyl('stop_screw', (11.3, p0.x, p0.y), (11.3, p1.x, p1.y), 1.5, segs=20),
          T.cyl('stop_block', (11.3, (p0 + t * 4.0).x, (p0 + t * 4.0).y), (11.3, (p0 + t * 9.0).x, (p0 + t * 9.0).y), 4.2, segs=6),
          T.cyl('stop_nut', (11.3, (p0 + t * 9.4).x, (p0 + t * 9.4).y), (11.3, (p0 + t * 11.6).x, (p0 + t * 11.6).y), 3.0, segs=6)]
    tag(T.join(st, 'stop'), 'zinc', 'crank')
    K['stop'] = p0 + t * 6.5
    return K


def anchors(K, dx=None):
    dx = dx or {}
    ph0 = 2 * PI * 0.25 / F.NV
    def V(p, x, g): return (x + dx.get(g, 0.0), p[0], p[1])
    P3 = Vector((F.RP * math.cos(ph0 + 2 * PI * 3 / F.NV), F.RP * math.sin(ph0 + 2 * PI * 3 / F.NV)))
    P8 = Vector((F.RP * math.cos(ph0 + 2 * PI * 8 / F.NV), F.RP * math.sin(ph0 + 2 * PI * 8 / F.NV)))
    return {'c': (38.0, 0, 0), 'vane': V(P3, 42.0, 'vanes'), 'vane2': V(P8, 42.0, 'vanes'), 'ring': V((0.0, 33.5), 38.0, 'ring'),
            'ring_c': V((0.0, 0.0), 37.6, 'ring'), 'vanes_c': V((0.0, 0.0), 42.0, 'vanes'), 'arms_c': V((0.0, 0.0), 34.3, 'arms'),
            'unison_c': V((0.0, 0.0), 32.1, 'unison'), 'crank_c': V(K['S'], 20.0, 'crank'),
            'arm': V(P3 * 1.12, 34.3, 'arms'), 'unison': V((0.0, -38.5), 32.1, 'unison'), 'unison_t': V((0.0, 38.5), 32.1, 'unison'),
            'crank': V(K['S'], 11.0, 'crank'), 'lever_end': V(K['E'], 9.0, 'crank'), 'stop': V(K['stop'], 11.3, 'crank'),
            'qpin': V(K['Q'], 30.0, 'crank')}


VIEWS = {'mf': dict(view=(-1.0, 0.12, -0.10), field=126.0, tgt=(30.0, -3.0, -10.0)),
         'mb': dict(view=(1.0, 0.12, -0.10), field=126.0, tgt=(30.0, -3.0, -10.0)),
         'mx': dict(view=(-0.52, 0.80, -0.30), field=168.0, tgt=(30.0, 0.0, -3.0))}
DX = dict(vanes=34.0, ring=14.0, arms=-6.0, unison=-24.0, crank=-40.0)


def job(a):
    if a[0] in ('mf', 'mb'):
        for i in ([int(v) for v in a[1:]] or range(len(ALPHAS))):
            reset(); K = build_mech(ALPHAS[i]); studio(**VIEWS[a[0]])
            inf = proj_info(anchors(K)); inf['alpha'] = ALPHAS[i]; inf['field'] = VIEWS[a[0]]['field']
            render('%s_%d' % (a[0], i), inf)
    elif a[0] == 'mx':
        reset(); K = build_mech(31, dx=DX); studio(aspect=1.25, **VIEWS['mx'])
        inf = proj_info(anchors(K, DX)); inf['field'] = VIEWS['mx']['field']
        render('mx', inf)
    elif a[0] == 'test':
        reset(); dx = DX if a[1] == 'mx' else None
        K = build_mech(float(a[2]), dx=dx); studio(aspect=1.25 if a[1] == 'mx' else 1.0, **VIEWS[a[1]])
        render('test_mech', proj_info(anchors(K, dx)))


if __name__ == '__main__':
    job(sys.argv[1:])
