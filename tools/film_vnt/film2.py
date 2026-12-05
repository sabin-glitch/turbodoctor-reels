# -*- coding: utf-8 -*-
"""Filmul "Turbina cu geometrie variabila", varianta landscape (1920x1080; SCALE=2 pentru 4K). 82 de cadre, din script.py.
  python3 film2.py still <rand> <u> <out.png>     python3 film2.py seg <rand_a> <rand_b> <out.mp4>     python3 film2.py audio <out.wav>"""
import os, sys, json, math, subprocess
import numpy as np, skia
from eng2 import *
import sch
from sch2 import *
import script as SC

ROWS = []
for ci, ch in enumerate(SC.CAP):
    for r in ch['rows']: ROWS.append(dict(ch=ci, say=r[0], img=r[1], scr=r[2]))
VO = os.environ.get('VO', 'rows2'); DURF = os.path.join(HERE, 'vo', {'rows2': 'durs2.json', 'rows3': 'durs3.json'}.get(VO, 'durs.json'))
DUR = json.load(open(DURF))
GAP = 0.45; LEAD = 0.15; XF = 0.45
START = []; _t = 0.0
for i, r in enumerate(ROWS):
    START.append(_t); r['d'] = DUR[i] + GAP + (4.6 if i == len(ROWS) - 1 else 0.0); _t += r['d']
TOTAL = _t; TB = TOTAL - 2.0          # bara de progres se opreste cu 2 s inainte de final (cartonul de final ramane pe ecran)
CHST = [START[[r['ch'] for r in ROWS].index(ci)] / TB for ci in range(len(SC.CAP))]
TI = json.load(open(os.path.join(TL, 'info.json'))); AN = {k: (v[0] / 2160.0, v[1] / 2160.0) for k, v in TI['anch'].items()}
BW = (48.0, 208.0, 1872.0, 948.0)            # limitele etichetelor in scena lata


class clip:
    """scena: continutul este taiat pe un dreptunghi rotunjit; scena din stanga are si un chenar discret."""
    def __init__(s, c, rect): s.c = c; s.r = rect
    def __enter__(s):
        if s.r is ST_S: stage_frame(s.c, s.r)
        s.c.save(); s.c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(*s.r), 18, 18), True)
    def __exit__(s, *a): s.c.restore()


def tp(x, y): return (x / 2160.0, y / 2160.0)
def timg(n): return img(os.path.join(TL, n + '.png'))
def pt(V, inf, n): return V.P(*inf['pts'][n][:2])
def pts(V, inf, *names): return [V.P(*inf['pts'][n][:2]) for n in names]

# ------------------------------------------------------------------ turbina aprobata (sectiune, exterior, lagare) si motorul
TV = (0.47, 0.49, 0.69)
XV = (0.545, 0.575, 0.80)
def turbo(c, rect, t, v=TV, spin=1.0, B=False, oil=0.0, a=1.0, gas=0.0, air=0.0, oilp=0.0):
    V = View2(rect, 2160, 2160, v); V.draw(c, timg('T1_A'), a); C = TI['crops']
    def crop(name, bx, sc, al=1.0, tint=None): V.draw(c, timg(name), a * al, dst_n=tuple(q / sc / 2160.0 for q in bx), tint=tint)
    if B or V.k > 0.60: crop('T2_B' if B else 'T2_A', C['T2'], 2.0)
    if V.k > 1.05: crop('T3_B' if B else 'T3_A', C['T3'], 4.0)
    if oil > 0:
        if V.k > 0.60: crop('oilB_T2_rgb' if B else 'oilA_T2_rgb', C['T2'], 2.0, oil * 0.95, AMBER)
        else: V.draw(c, timg('oilB_T1_rgb' if B else 'oilA_T1_rgb'), a * oil * 0.95, tint=AMBER)
    if spin > 0:
        for nm, n in (('LC', 10), ('LT', 6)):
            f = t * 30.0 * min(1.0, spin); i0 = int(f) % n; fr = f - int(f)
            crop('%s_%02d' % (nm, i0), C[nm], 2.0)
            if fr > 0.03: crop('%s_%02d' % (nm, (i0 + 1) % n), C[nm], 2.0, fr)
    k2 = V.k * 2160.0 / 1000.0; sp = 300.0 * k2
    G1 = [V.P(*tp(*p)) for p in [(1532, 647), (1481, 797), (1490, 930), (1600, 1010), (1905, 995)]]
    G2 = [V.P(*tp(*p)) for p in [(1507, 1368), (1476, 1281), (1490, 1140), (1600, 1050), (1905, 1020)]]
    A1 = [V.P(*tp(*p)) for p in [(253, 1128), (560, 1105), (680, 1040), (767, 809), (748, 712)]]
    A2 = [V.P(*tp(*p)) for p in [(253, 1150), (560, 1128), (690, 1195), (735, 1400), (703, 1508)]]
    if gas > 0:
        glow(c, [G1, G2], HOT, 0.17 * a * min(1.0, gas), blur=6.0 * k2, widths=[34 * k2, 34 * k2], fade=0.45)
        stream(c, G1, t, n=18, speed=sp, color=ORANGE, w=3.2 * k2 + 1.5, jit=9 * k2, a=a, seed=31, tail=40 * k2, amount=gas)
        stream(c, G2, t, n=18, speed=sp, color=ORANGE, w=3.2 * k2 + 1.5, jit=9 * k2, a=a, seed=32, tail=40 * k2, amount=gas)
    if air > 0:
        glow(c, [A1[::-1], A2[::-1]], BLUE, 0.14 * a * min(1.0, air), blur=6.0 * k2, widths=[34 * k2, 34 * k2], fade=0.45)
        stream(c, A1, t, n=18, speed=sp, color=BLUE, w=3.2 * k2 + 1.5, jit=9 * k2, a=a, seed=33, tail=40 * k2, amount=air)
        stream(c, A2, t, n=18, speed=sp, color=BLUE, w=3.2 * k2 + 1.5, jit=9 * k2, a=a, seed=34, tail=40 * k2, amount=air)
    if oilp > 0:
        for k, key in enumerate(('oil_in', 'gal_c', 'gal_t')):
            P = [V.P(p[0] / 2160.0, p[1] / 2160.0) for p in TI['paths'][key]]
            stream(c, P, t, n=9, speed=sp * 0.4, color=AMBER, w=2.6 * k2 + 1.5, jit=1.5 * k2, a=a, seed=40 + k, tail=26 * k2, amount=oilp, sm=False)
    return V
def text_ext(c, rect, v=XV, a=1.0):
    V = View2(rect, 2160, 2160, v); V.draw(c, timg('T1_front'), a); return V
def trans(c, rect, kind, t, v=(0.5, 0.5, 0.40), oil=1.0, a=1.0, spin=1.0):
    V = View2(rect, 2592, 2592, v); cx, cy = V.P(0.5, 0.5)
    def rot(name, deg, al=1.0, tint=None):
        c.save(); c.rotate(deg, cx, cy); V.draw(c, timg(name), a * al, tint=tint); c.restore()
    rot('tr%s_shaft' % kind, t * 260.0 * spin); V.draw(c, timg('tr%s_static' % kind), a)
    V.draw(c, timg('tr%s_oil_feed' % kind), a * oil, tint=AMBER); V.draw(c, timg('tr%s_oil_outer' % kind), a * oil, tint=AMBER)
    if kind == 'A': rot('trA_bush', t * 110.0 * spin)
    rot('tr%s_oil_holes' % kind, t * 110.0 * spin if kind == 'A' else 0.0, oil, AMBER)
    V.draw(c, timg('tr%s_oil_inner' % kind), a * oil, tint=(255, 205, 70))
    # sensul de rotatie: liniute care alearga in peliculele de ulei
    for rr, sp, colr, n in ((0.1135, 110.0 if kind == 'A' else 0.0, (255, 236, 170), 9), (0.0795, 260.0, (255, 246, 200), 7)):
        if sp == 0.0: continue
        for k in range(n):
            a0 = math.radians(t * sp * spin * 0.5 + k * 360.0 / n); a1 = a0 + 0.16
            p0 = V.P(0.5 + rr * math.cos(a0), 0.5 + rr * math.sin(a0)); p1 = V.P(0.5 + rr * math.cos(a1), 0.5 + rr * math.sin(a1))
            c.drawLine(p0[0], p0[1], p1[0], p1[1], paint(colr, 0.7 * a * oil, 3.0))
    return V
_mot = {}
def motor(c, rect, t, a=1.0):
    i = int(t * 30) % 72 + 1; p = os.path.join(HERE, 'out', 'motor2', 'm%03d.png' % i)
    if p not in _mot: _mot[p] = skia.Image.open(p)
    im = _mot[p]; x, y, w, h = rect; k = min(w / 904.0, h / 1016.0)
    pp = skia.Paint(AntiAlias=True); pp.setAlphaf(clamp(a))
    dst = skia.Rect.MakeXYWH(x + w / 2 - 452 * k, y + h / 2 - 508 * k, 904 * k, 1016 * k)
    c.drawImageRect(im, skia.Rect.MakeXYWH(20, 36, 904, 1016), dst, SAMP, pp); return dst

# ------------------------------------------------------------------ modelele filmului
FVH = (0.50, 0.52, 0.87)
FVZ = (0.52, 0.47, 0.70)
def front(c, rect, kind, t, v=FVH, spin=1.0, gas=1.0, gspeed=1.0, a=1.0, crowd=0.0, body=0.14, n=64):
    """kind: 'fixS', 'fixL' sau pozitia paletelor (0 = inchise ... 1 = deschise)."""
    if isinstance(kind, str):
        V, inf = one(c, rect, 'front_' + kind, v, a); beta = 19.0 if kind == 'fixS' else 36.0; vn = False; ac = 1.6
    else:
        V, inf = fam(c, rect, 'fv', kind, v, a); beta = 10.0 + 42.0 * clamp(kind); vn = True; ac = lerp(3.0, 1.3, clamp(kind))
    if gas > 0: front_gas(c, V, inf, t, beta=beta, amount=gas, speed=gspeed, a=a, vanes=vn, crowd=crowd, body=body, n=n, acc=ac)
    wheel(c, V, 'fw', t, spin, a)
    return V, inf
def soot_front(c, V, inf, amt, seed=0):
    if amt <= 0: return
    mm = V.mm(inf)
    for i in range(52):
        th = rnd(i, seed) * 6.283; rr = 23.5 + rnd(i, seed + 1) * 12.0
        p = V.P(*P3(inf, 45.2, rr * math.cos(th), rr * math.sin(th))); s = (1.6 + 3.6 * rnd(i, seed + 2)) * mm
        c.drawOval(skia.Rect.MakeXYWH(p[0] - s, p[1] - s * 0.7, 2 * s, 1.4 * s), sch.blur_paint((22, 16, 12), 0.66 * amt, s * 0.35))
WGV = (0.50, 0.515, 0.95)
def wgp(c, rect, x, t, v=WGV, gas=1.0, blue=0.0, a=1.0, spin=1.0, grey=False):
    """sectiunea cu wastegate; x = deschiderea clapetei (0..1)."""
    V, inf = fam(c, rect, 'wgf', x, v, a); mm = V.mm(inf); op = clamp(x)
    T1 = pts(V, inf, 'vol_top', 'noz_t', 'wh_t', 'ex_t', 'out_t'); T2 = pts(V, inf, 'vol_bot', 'noz_b', 'wh_b', 'ex_b', 'out_m')
    BP = pts(V, inf, 'vol_bot', 'port0', 'port1', 'ch1', 'ch2', 'out_b')
    if gas > 0:
        thru = gas * (1.0 - 0.45 * op)
        glow(c, [T1, T2], HOT, 0.18 * a * min(1.0, gas), blur=1.8 * mm, widths=[9 * mm, 9 * mm], fade=0.5)
        stream(c, T1, t, n=16, speed=62 * mm, color=ORANGE, w=0.62 * mm + 1.6, jit=2.4 * mm, a=a, seed=1, tail=11 * mm, amount=thru)
        stream(c, T2, t, n=16, speed=62 * mm, color=ORANGE, w=0.62 * mm + 1.6, jit=2.4 * mm, a=a, seed=2, tail=11 * mm, amount=thru)
    wheel(c, V, 'ww', t, spin, a)
    if gas > 0 and op > 0.06:
        bc = (156, 162, 172) if grey else YEL
        glow(c, [BP[1:]], bc if grey else HOT, 0.18 * a * op, blur=1.4 * mm, widths=[6.5 * mm], fade=0.35)
        stream(c, BP, t, n=24, speed=78 * mm, color=bc, w=0.6 * mm + 1.6, jit=1.8 * mm, a=a, seed=3, tail=11 * mm, amount=gas * op)
    if blue > 0:
        stream(c, pts(V, inf, 'hose_top', 'nipple', 'can_in'), t, n=12, speed=52 * mm, color=BLUE, w=0.55 * mm + 1.4, jit=0.8 * mm, a=a, seed=4, tail=9 * mm, amount=blue, fout=0.1)
    return V, inf
CNV = (0.60, 0.53, 0.80)
def can(c, rect, kind, x, t, v=CNV, fl=1.0, a=1.0):
    """capsula in sectiune: kind 'p' (presiune), 'v' (vacuum), 's' (vacuum + senzor); x = cursa (0..1)."""
    V, inf = fam(c, rect, 'c' + kind, x, v, a); mm = V.mm(inf)
    if fl > 0:
        P = pts(V, inf, 'hose_end', 'hose', 'nipple', 'cap_ch')
        if kind == 'p': stream(c, P, t, n=12, speed=58 * mm, color=BLUE, w=0.55 * mm + 1.4, jit=0.9 * mm, a=a, seed=5, tail=9 * mm, amount=fl, fout=0.1)
        else: stream(c, P[::-1], t, n=12, speed=58 * mm, color=VAC, w=0.55 * mm + 1.4, jit=0.9 * mm, a=a, seed=6, tail=9 * mm, amount=fl, fout=0.1)
    return V, inf
AEV = (0.47, 0.55, 0.88)
def aep(c, rect, x, v=AEV, a=1.0): return fam(c, rect, 'e', x, v, a)
VCV = (0.50, 0.50, 0.70)
def vacp(c, rect, t, v=VCV, fl=1.0, a=1.0):
    V, inf = one(c, rect, 'vac', v, a); mm = V.mm(inf)
    if fl > 0:
        for k, h in enumerate(('h3', 'h2', 'h1')):
            P = [V.P(p[0], p[1]) for p in inf[h]][::-1]
            stream(c, P, t, n=10, speed=46 * mm, color=VAC, w=0.5 * mm + 1.5, jit=0.6 * mm, a=a, seed=20 + k, tail=9 * mm, amount=fl, fout=0.1, sm=False)
    return V, inf
MQV = (0.50, 0.455, 0.80)
def mech(c, rect, x, v=MQV, a=1.0): return fam(c, rect, 'mq', x, v, a)

# ------------------------------------------------------------------ cadrele
SH = {}
def shot(n, mode='S', flags=(), title=None):
    def deco(f): SH[n] = dict(f=f, mode=mode, flags=flags, title=title); return f
    return deco
def cyc(t, w=1.2, lo=0.0, hi=1.0):
    """miscare lina dus-intors intre lo si hi."""
    return lo + (hi - lo) * (0.5 - 0.5 * math.cos(t * w))
def rowtiles(n, y=232.0, h=600.0, x0=48.0, x1=1872.0, gap=28.0):
    w = (x1 - x0 - gap * (n - 1)) / n; return [(x0 + i * (w + gap), y, w, h) for i in range(n)]

BOX_FR = (1620, 1620, (0.218, 0.141, 0.821, 0.962)); BOX_CAN = (1200, 800, (0.28, 0.27, 0.97, 0.86)); BOX_CEXT = (1500, 1000, (0.20, 0.27, 0.95, 0.86)); BOX_AE = (1500, 1200, (0.182, 0.185, 0.805, 0.905))
def fit(rect, box, m=1.10, cap=52):
    """vederea (cx, cy, zh) cu care zona box = (latime plansa, inaltime plansa, (x0, y0, x1, y1)) incape intreaga in caseta, deasupra benzii cu titlul."""
    pw, ph, b = box; x, y, w, h = rect
    k = min(w / (m * (b[2] - b[0]) * pw), (h - cap) / (m * (b[3] - b[1]) * ph))
    return ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2 + cap / 2 / (k * ph), h / (k * ph))
def act_tiles(c, t, u, tiles, a=1.0, t0=0.05, dt=0.15):
    x = cyc(t, 1.4)
    fns = [(lambda r: can(c, r, 'p', x, t, v=fit(r, BOX_CAN), fl=0.6), '1 · CU PRESIUNE'), (lambda r: can(c, r, 'v', x, t, v=fit(r, BOX_CAN), fl=0.6), '2 · CU VACUUM'),
           (lambda r: one(c, r, 'cans_ext', fit(r, BOX_CEXT)), '3 · CU SENZOR DE POZIȚIE'), (lambda r: one(c, r, 'ae_ext', fit(r, BOX_AE)), '4 · ELECTRONIC')]
    for i, (fn, cap) in enumerate(fns): tile(c, tiles[i], fn, cap, a * fa(u, t0 + dt * i, t0 + dt * i + 0.1))

# --- capitolul 0
@shot(1, 'S', title='LE AUZI DES ÎN SERVICE')
def s1(c, t, u, d):
    with clip(c, ST_S):
        V = text_ext(c, ST_S, slow(XV, u, 0.08))
        ring(c, V.P(0.795, 0.335), 0.155 * 2160 * V.k, t, fa(u, 0.03, 0.10) * (1 - fa(u, 0.22, 0.30)), RED)
        ring(c, V.P(0.345, 0.56), 0.17 * 2160 * V.k, t, fa(u, 0.40, 0.47) * (1 - fa(u, 0.62, 0.70)), RED)
    y = facts(c, PAN, [('GEOMETRIE VARIABILĂ BLOCATĂ', '', RED), ('ACTUATOR DEFECT', '', RED), ('PRESIUNE DE SUPRAALIMENTARE PREA MICĂ', '', RED)], u, t0=0.03, dt=0.185, icon='x')
    sch.engine_lamp(c, 1555, y + 110, 70, fa(u, 0.55, 0.62), on=(int(t * 3) % 2 == 0) or u > 0.86)
    text(c, 'CE ROL AU ACESTE COMPONENTE?', 1555, y + 240, 'anton', 40, YEL, fa(u, 0.74, 0.82), 'c')
@shot(2, 'W', title='')
def s2(c, t, u, d):
    k = fa(u, 0.70, 0.82); T = rowtiles(4, y=232, h=620)
    fns = [(lambda r: front(c, r, 'fixS', t, v=fit(r, BOX_FR, 1.05), n=40), 'TURBINA SIMPLĂ'), (lambda r: wgp(c, r, cyc(t, 1.3), t, v=(0.56, 0.52, 0.92), blue=0.5), 'CU WASTEGATE'),
           (lambda r: front(c, r, cyc(t, 1.3), t, v=fit(r, BOX_FR, 1.05), n=40), 'CU GEOMETRIE VARIABILĂ'), (lambda r: one(c, r, 'ae_ext', fit(r, BOX_AE)), 'CU ACTUATOR ELECTRONIC')]
    for i, (fn, cap) in enumerate(fns):
        a = fa(u, 0.04 + 0.13 * i, 0.14 + 0.13 * i) * (1.0 - 0.72 * k); tile(c, T[i], fn, cap, a)
        if i < 3 and a > 0: arrow(c, (T[i][0] + T[i][2] + 4, 540), (T[i][0] + T[i][2] + 24, 540), YEL, a * fa(u, 0.14 + 0.13 * i, 0.2 + 0.13 * i), 5, 14)
    if k > 0:
        rrect(c, 0, 350, FW, 390, 0, (8, 10, 14), 0.90 * k); c.drawRect(skia.Rect.MakeXYWH(0, 350, FW, 6), paint(YEL, k))
        w1 = font('anton', 118).measureText('TURBINA CU '); w2 = font('anton', 118).measureText('GEOMETRIE VARIABILĂ'); x0 = 960 - (w1 + w2) / 2
        text(c, 'TURBINA CU ', x0, 550, 'anton', 118, WHITE, k); text(c, 'GEOMETRIE VARIABILĂ', x0 + w1, 550, 'anton', 118, YEL, k)
        text(c, 'de la turbina simplă la actuatorul electronic', 960, 640, 'sb', 40, WHITE, k, 'c')

# --- capitolul 1
@shot(3, 'S')
def s3(c, t, u, d):
    with clip(c, ST_S):
        r = motor(c, (140, 130, 950, 790), t)
        for i in range(4):
            x = r.left() + r.width() * (0.36 + 0.125 * i)
            stream(c, [(x - 70, r.top() - 30), (x - 20, r.top() + r.height() * 0.17), (x, r.top() + r.height() * 0.42)], t, n=7, speed=250, color=BLUE, seed=60 + i, jit=7, tail=40)
    v = 0.30 + 0.60 * fa(u, 0.25, 0.85)
    bars(c, (PAN[0], PAN[1] + 10, PAN[2], 390), [('AER ÎN CILINDRI', v, BLUE, ''), ('MOTORINĂ ARSĂ', v * 0.97, AMBER, ''), ('PUTERE', v * 0.95, GREEN, '')], fa(u, 0.12, 0.2), size=26)
    text(c, 'ACEEAȘI CILINDREE', 1555, 800, 'anton', 44, WHITE, fa(u, 0.78, 0.88), 'c'); text(c, 'mai mult aer → mai multă putere', 1555, 846, 'sb', 28, GREY, fa(u, 0.78, 0.88), 'c')
def motor_turbo(c, t, u, oil=0.0, g0=0.06, a0=0.30):
    r = motor(c, (150, 215, 700, 735), t); V = text_ext(c, (1000, 230, 760, 620), (0.545, 0.575, 0.82))
    a1 = fa(u, g0, g0 + 0.12); a2 = fa(u, a0, a0 + 0.12)
    # gazele de evacuare: din chiulasa, pe sub compresor, in flansa de intrare a carcasei turbinei
    P1 = [(742, 455), (850, 505), (935, 640), (1060, 765), (1260, 828), (1450, 812), (1585, 742)]
    glow(c, [P1], HOT, 0.20 * a1, blur=8, widths=[26]); stream(c, P1, t, n=30, speed=330, color=ORANGE, a=a1, jit=9, seed=71, tail=52, fout=0.08)
    # aerul comprimat: din refularea compresorului spre admisia motorului
    P2 = [(1055, 512), (950, 392), (845, 345), (742, 365)]
    glow(c, [P2], BLUE, 0.16 * a2, blur=8, widths=[26]); stream(c, P2, t, n=14, speed=300, color=BLUE, a=a2, jit=8, seed=72, tail=48, fout=0.10)
    if oil > 0:
        P3_ = [(735, 268), (880, 205), (1120, 188), (1294, 240)]
        stream(c, P3_, t, n=12, speed=190, color=AMBER, a=oil, jit=3, seed=73, w=5, tail=36)
    return a1, a2, P1, P2
@shot(4, 'W')
def s4(c, t, u, d):
    a1, a2, P1, P2 = motor_turbo(c, t, u)
    text(c, 'GAZE DE EVACUARE', 1075, 905, 'b', 26, ORANGE, a1, 'c'); text(c, 'AER COMPRIMAT', 905, 300, 'b', 26, BLUE, a2, 'c')
    text(c, 'TURBOSUFLANTĂ', 1420, 222, 'b', 22, GREY, fa(u, 0.02, 0.1), 'c')
@shot(5, 'S')
def s5(c, t, u, d):
    with clip(c, ST_S):
        V = turbo(c, ST_S, t, vz(TV, (0.70, 0.455, 0.36), fa(u, 0.0, 0.32)), gas=fa(u, 0.12, 0.3))
        label2(c, V.P(*AN['turb_wheel']), 'ROATA TURBINEI', -150, -230, fa(u, 0.36, 0.45), ORANGE, 26)
    minimap(c, (PAN[0], PAN[1], PAN[2], 300), timg('T1_A'), V, fa(u, 0.1, 0.2))
    facts(c, (PAN[0], PAN[1] + 324, PAN[2], 280), [('GAZELE DE EVACUARE antrenează roata turbinei', '', ORANGE), ('ACELAȘI AX duce mișcarea la roata compresorului', '', WHITE)], u, t0=0.45, dt=0.22, size=26)
@shot(6, 'S')
def s6(c, t, u, d):
    with clip(c, ST_S):
        V = turbo(c, ST_S, t, vz((0.70, 0.455, 0.36), (0.30, 0.47, 0.36), fa(u, 0.0, 0.26)), gas=1 - fa(u, 0, 0.25), air=fa(u, 0.16, 0.34))
        label2(c, V.P(*AN['comp_wheel']), 'ROATA COMPRESORULUI', 120, -250, fa(u, 0.3, 0.4), BLUE, 26)
    chain(c, (PAN[0] + 120, PAN[1] + 6, 410, 590), [('AER PROASPĂT',), ('ROATA COMPRESORULUI', BLUE), ('INTERCOOLER', BLUE), ('MOTOR',)], t, u * 1.15, BLUE, size=26)
@shot(7, 'W')
def s7(c, t, u, d):
    with clip(c, ST_W):
        V = turbo(c, ST_W, t, (0.47, 0.49, 0.665), air=0.5, gas=0.5)
    label2(c, V.P(*AN['turb_housing']), 'CARCASA DE EVACUARE · FONTĂ', 150, -150, fa(u, 0.14, 0.24), ORANGE, 26, BW)
    label2(c, V.P(*AN['comp_housing']), 'CARCASA COMPRESORULUI · ALUMINIU', -160, -190, fa(u, 0.34, 0.44), BLUE, 26, BW)
    label2(c, V.P(*AN['chra']), 'CARCASA CENTRALĂ · AX, LAGĂRE, ULEI', 220, 300, fa(u, 0.58, 0.68), AMBER, 26, BW)
@shot(8, 'W')
def s8(c, t, u, d):
    motor_turbo(c, t, u, oil=fa(u, 0.62, 0.74), g0=0.42, a0=0.52)
    k = fa(u, 0.0, 0.12) * (1 - fa(u, 0.34, 0.41))
    text(c, 'NICIO CUREA  ·  NICIUN LANȚ', 1380, 190, 'anton', 50, WHITE, k, 'c')
    legend(c, 1010, 888, [('GAZE DE EVACUARE', ORANGE), ('AER', BLUE), ('ULEI', AMBER)], (u - 0.42) / 0.5, size=24)

# --- capitolul 2
@shot(9, 'S')
def s9(c, t, u, d):
    with clip(c, ST_S): turbo(c, ST_S, t, slow(TV, u), spin=1.0)
    v = fa(u, 0.08, 0.75)
    sch.gauge(c, 1392, 560, 150, 0.2 + 0.5 * v, 'MOTOR DIESEL', '%d rot/min' % (round((800 + 3700 * v) / 100) * 100))
    sch.gauge(c, 1718, 560, 150, 0.15 + 0.8 * v, 'TURBINĂ', '%d.000 rot/min' % round(20 + 280 * v), redzone=1.1)
    text(c, 'DE APROXIMATIV 60 DE ORI MAI REPEDE', 1555, 800, 'anton', 38, YEL, fa(u, 0.25, 0.35), 'c')
@shot(10, 'S', flags=('DESEN SCHEMATIC ÎN DREAPTA',))
def s10(c, t, u, d):
    with clip(c, ST_S):
        V = turbo(c, ST_S, t, vz((0.524, 0.47, 0.44), (0.524, 0.485, 0.27), fa(u, 0.40, 0.75)), oil=fa(u, 0.08, 0.35), oilp=fa(u, 0.04, 0.2))
        label2(c, V.P(*AN['oil_in']), 'ULEI SUB PRESIUNE, DE LA MOTOR', 110, -20, fa(u, 0.1, 0.2) * (1 - fa(u, 0.42, 0.5)), AMBER, 24)
        label2(c, V.P(*AN['outer_t']), 'PELICULA DE ULEI', 90, -210, fa(u, 0.78, 0.86), AMBER, 24)
    hydro(c, (PAN[0], PAN[1], PAN[2], 560), t, (u - 0.3) / 0.6, fa(u, 0.28, 0.38))
def bearing(c, t, u, kind, labsA, labsB):
    B = kind == 'B'; k = fa(u, 0.40, 0.45)
    with clip(c, ST_S):
        if k < 1:
            V = turbo(c, ST_S, t, slow((0.524, 0.49, 0.25), u), B=B, oil=1.0)
            for i, (an, s, dx, dy, colr) in enumerate(labsA): label2(c, V.P(*AN[an]), s, dx, dy, fa(u, 0.06 + 0.1 * i, 0.14 + 0.1 * i) * (1 - k), colr, 24)
        if k > 0:
            c.saveLayerAlpha(skia.Rect.MakeXYWH(*ST_S), int(255 * k)); c.drawRect(skia.Rect.MakeXYWH(*ST_S), paint((13, 17, 24)))
            V = trans(c, ST_S, kind, t, slow((0.5, 0.49, 0.42), u)); c.restore()
            for i, (p, s, dx, dy, colr) in enumerate(labsB): label2(c, V.P(*p), s, dx, dy, k * fa(u, 0.56 + 0.12 * i, 0.64 + 0.12 * i), colr, 24)
            text(c, 'SECȚIUNE TRANSVERSALĂ PRIN LAGĂR', 64, 146, 'b', 20, (200, 206, 214), k, shadow=False)
@shot(11, 'S')
def s11(c, t, u, d):
    bearing(c, t, u, 'A', [('bush_t', 'BUCȘĂ FLOTANTĂ', 60, -230, AMBER), ('bush_c', 'BUCȘĂ FLOTANTĂ', -60, 250, AMBER)],
            [((0.585, 0.415), 'PELICULA EXTERIOARĂ', 220, -150, AMBER), ((0.448, 0.448), 'PELICULA INTERIOARĂ', -260, -190, YEL), ((0.5, 0.596), 'BUCȘA DIN BRONZ SE ROTEȘTE', -150, 250, WHITE)])
    facts(c, PAN, [('2 BUCȘE DIN BRONZ', 'câte una la fiecare capăt al axului'), ('SE ROTESC ȘI ELE', 'la aproximativ jumătate din turația axului'), ('2 PELICULE DE ULEI', 'una la exterior, una la interior', AMBER)], u, t0=0.12, dt=0.24)
@shot(12, 'S')
def s12(c, t, u, d):
    bearing(c, t, u, 'B', [('sf_mid', 'LAGĂR FIX · O SINGURĂ PIESĂ', -170, -250, AMBER), ('pin', 'ȘTIFT DE BLOCARE', 90, 220, YEL)],
            [((0.448, 0.448), 'PELICULA INTERIOARĂ SUSȚINE AXUL', -260, -200, YEL), ((0.585, 0.415), 'PELICULA EXTERIOARĂ AMORTIZEAZĂ', 230, -150, AMBER)])
    facts(c, PAN, [('O SINGURĂ PIESĂ DIN BRONZ', 'blocată cu un știft'), ('NU SE ROTEȘTE', 'se rotește doar axul'), ('2 PELICULE DE ULEI', 'una susține axul, cealaltă amortizează vibrațiile', AMBER)], u, t0=0.10, dt=0.24)
@shot(13, 'S')
def s13(c, t, u, d):
    with clip(c, ST_S): V = turbo(c, ST_S, t, vz((0.524, 0.49, 0.27), (0.524, 0.49, 0.46), u), B=True, oil=1.0)
    minimap(c, (PAN[0], PAN[1], PAN[2], 300), timg('T1_A'), V, 1.0)
    facts(c, (PAN[0], PAN[1] + 324, PAN[2], 280), [('TURBINE MICI, DE TURAȚIE MARE', 'montate pe autoturisme')], u, t0=0.15, size=28)
@shot(14, 'S')
def s14(c, t, u, d):
    with clip(c, ST_S):
        V = turbo(c, ST_S, t, vz((0.524, 0.49, 0.46), (0.50, 0.485, 0.34), fa(u, 0, 0.25)), oil=1.0)
        label2(c, V.P(*AN['thrust']), 'LAGĂR AXIAL', -60, -260, fa(u, 0.14, 0.22), AMBER, 26)
        label2(c, V.P(*AN['ring_c']), 'SEGMENT DE ETANȘARE', -110, 250, fa(u, 0.50, 0.58), YEL, 24); label2(c, V.P(*AN['ring_t']), 'SEGMENT DE ETANȘARE', 70, 290, fa(u, 0.56, 0.64), YEL, 24)
    facts(c, PAN, [('LAGĂRUL AXIAL', 'preia forțele din lungul axului', AMBER), ('SEGMENȚII DE ETANȘARE', 'separă uleiul de gazele de evacuare și de aerul comprimat', YEL)], u, t0=0.12, dt=0.38)
@shot(15, 'W')
def s15(c, t, u, d):
    with clip(c, ST_W):
        V = turbo(c, ST_W, t, vz((0.50, 0.485, 0.34), (0.47, 0.49, 0.665), fa(u, 0, 0.3)), gas=fa(u, 0.42, 0.6))
        ring(c, V.P(0.715, 0.47), 0.16 * 2160 * V.k, t, fa(u, 0.45, 0.58), YEL)
    label2(c, V.P(0.715, 0.32), 'PARTEA DE EVACUARE: AICI A EVOLUAT REGLAREA', 200, -90, fa(u, 0.55, 0.65), YEL, 26, BW)

# --- capitolul 3
@shot(16, 'W', flags=('DESEN SCHEMATIC',))
def s16(c, t, u, d):
    text(c, '1905', 420, 640, 'anton', 300, YEL, fa(u, 0.0, 0.1), 'c')
    text(c, 'ALFRED BÜCHI', 420, 730, 'anton', 56, WHITE, fa(u, 0.12, 0.22), 'c'); text(c, 'cererea de brevet pentru supraalimentarea', 420, 786, 'sb', 26, GREY, fa(u, 0.2, 0.3), 'c'); text(c, 'cu gaze de evacuare', 420, 820, 'sb', 26, GREY, fa(u, 0.2, 0.3), 'c')
    k = fa(u, 0.30, 0.44); x0 = 1010; y = 570
    sch.box(c, x0, y, 300, 170, 'MOTOR', k, size=34); sch.box(c, x0 + 480, y - 150, 300, 120, 'TURBINĂ', k, color=ORANGE, size=30); sch.box(c, x0 + 480, y + 150, 300, 120, 'COMPRESOR', k, color=BLUE, size=30)
    if k > 0:
        sch.pulse_line(c, [(x0 + 150, y - 50), (x0 + 330, y - 150)], t, ORANGE, k, 5); sch.pulse_line(c, [(x0 + 330, y + 150), (x0 + 150, y + 50)], t, BLUE, k, 5)
        c.drawLine(x0 + 480, y - 88, x0 + 480, y + 88, paint(GREY, k, 12)); text(c, 'AX COMUN', x0 + 506, y + 8, 'b', 22, GREY, k, shadow=False)
        sch.pulse_line(c, [(x0 + 630, y - 150), (x0 + 820, y - 150)], t, (150, 156, 166), k, 5); text(c, 'EVACUARE', x0 + 725, y - 172, 'b', 20, GREY, k, 'c', shadow=False)
        sch.pulse_line(c, [(x0 + 820, y + 150), (x0 + 630, y + 150)], t, BLUE, k, 5); text(c, 'AER', x0 + 725, y + 190, 'b', 20, GREY, k, 'c', shadow=False)
@shot(17, 'S')
def s17(c, t, u, d):
    with clip(c, ST_S):
        V, inf = front(c, ST_S, 'fixS', t, slow(FVH, u), gas=0.0, spin=0.5)
        label2(c, V.P(*P3(inf, 45.2, 51.0, 22.0)), 'CARCASA DE EVACUARE', 120, -150, fa(u, 0.18, 0.28), WHITE, 26)
        label2(c, pt(V, inf, 'c'), 'ROATA TURBINEI', -260, -250, fa(u, 0.32, 0.42), ORANGE, 26)
    facts(c, PAN, [('NICIO SUPAPĂ', '', RED), ('NICIO PALETĂ MOBILĂ', '', RED), ('NICIUN ELEMENT DE REGLARE', '', RED)], u, t0=0.50, dt=0.14, icon='x', size=30)
def volute_mark(c, V, inf, a, k0=0.0, k1=1.0):
    """conturul volutei (linia mediana), ca evidentiere."""
    if a <= 0: return
    vol = inf['vol']; n = len(vol); pa = skia.Path()
    for j in range(int(k0 * (n - 1)), int(k1 * (n - 1)) + 1):
        p = V.P(*vol[j][:2])
        if pa.isEmpty(): pa.moveTo(*p)
        else: pa.lineTo(*p)
    pp = paint(YEL, a, 5); pp.setPathEffect(skia.DashPathEffect.Make([16, 12], 0)); c.drawPath(pa, pp)
@shot(18, 'S')
def s18(c, t, u, d):
    with clip(c, ST_S):
        V, inf = front(c, ST_S, 'fixS', t, slow(FVH, u), gas=fa(u, 0.02, 0.2), spin=1.0, body=0.14 + 0.12 * fa(u, 0.3, 0.45))
        volute_mark(c, V, inf, fa(u, 0.30, 0.40), 0.0, fa(u, 0.30, 0.62))
        label2(c, V.P(*inf['vol'][22][:2]), 'VOLUTA', 150, -110, fa(u, 0.34, 0.44), YEL, 30)
    facts(c, PAN, [('COLECTEAZĂ', 'gazele de evacuare venite de la motor'), ('ACCELEREAZĂ', 'secțiunea canalului scade spre capăt'), ('DIRIJEAZĂ', 'gazele ajung pe roată de jur împrejur')], u, t0=0.50, dt=0.14, icon='n')
def ar_card(c, y, small, a):
    r = (PAN[0], y, PAN[2], 150)
    if a <= 0: return
    panel(c, r, a); text(c, 'A/R', r[0] + 30, y + 96, 'anton', 84, YEL, a, shadow=False)
    text(c, 'ARIA SECȚIUNII VOLUTEI', r[0] + 200, y + 52, 'b', 23, WHITE, a, shadow=False); c.drawLine(r[0] + 200, y + 68, r[0] + 560, y + 68, paint(WHITE, a, 3))
    text(c, 'RAZA PÂNĂ LA AXA ROȚII', r[0] + 200, y + 100, 'b', 23, WHITE, a, shadow=False)
    text(c, 'A/R MIC = VOLUTĂ ÎNGUSTĂ' if small else 'A/R MARE = VOLUTĂ LARGĂ', r[0] + 200, y + 134, 'b', 20, YEL, a, shadow=False)
@shot(19, 'S', flags=('VALORI ILUSTRATIVE',))
def s19(c, t, u, d):
    with clip(c, ST_S): front(c, ST_S, 'fixS', t, slow(FVH, u), gas=1.0, gspeed=1.7, spin=lerp(1.0, 4.2, fa(u, 0.35, 0.8)))
    ar_card(c, PAN[1], True, fa(u, 0.10, 0.2))
    sch.graph(c, (PAN[0], PAN[1] + 174, PAN[2], 436), ['stramt'], reveal=fa(u, 0.45, 0.95) * 0.55, a=fa(u, 0.4, 0.5), mini=True)
@shot(20, 'S', flags=('STARE SIMULATĂ',))
def s20(c, t, u, d):
    with clip(c, ST_S):
        V, inf = front(c, ST_S, 'fixS', t, slow(FVH, u), gas=1.25, gspeed=2.3, spin=lerp(4.5, 9.0, fa(u, 0.1, 0.6)), crowd=fa(u, 0.12, 0.4), body=0.22)
        label2(c, pt(V, inf, 'inlet'), 'CURGERE STRANGULATĂ', 150, -110, fa(u, 0.14, 0.24), RED, 26)
    v = fa(u, 0.2, 0.7)
    sch.gauge(c, 1392, 540, 150, 0.45 + 0.5 * v, 'CONTRAPRESIUNE', 'CREȘTE', red=v > 0.6); sch.gauge(c, 1718, 540, 150, 0.55 + 0.43 * v, 'TURAȚIA TURBINEI', 'PESTE LIMITĂ' if v > 0.7 else '', red=v > 0.7)
    status(c, PAN[0], 760, PAN[2], 'CILINDRII SE GOLESC MAI GREU', '', RED, fa(u, 0.55, 0.65), 32)
@shot(21, 'S', flags=('VALORI ILUSTRATIVE',))
def s21(c, t, u, d):
    with clip(c, ST_S): front(c, ST_S, 'fixL', t, slow(FVH, u), gas=0.85, gspeed=0.55, spin=0.5)
    ar_card(c, PAN[1], False, fa(u, 0.06, 0.16))
    sch.graph(c, (PAN[0], PAN[1] + 174, PAN[2], 436), ['larg'], reveal=fa(u, 0.35, 0.9), a=fa(u, 0.3, 0.4), mini=True)
@shot(22, 'W', flags=('DESEN SCHEMATIC · VALORI ILUSTRATIVE',))
def s22(c, t, u, d):
    sch.graph(c, (48, 215, 1180, 730), ['stramt', 'larg'], reveal=fa(u, 0.05, 0.5), limit=True)
    tile(c, (1260, 215, 612, 352), lambda r: front(c, r, 'fixS', t, v=(0.50, 0.47, 0.84), n=40, gspeed=1.6, spin=3.0), 'VOLUTĂ ÎNGUSTĂ: PREA MICĂ LA TURAȚII ÎNALTE', 1.0, ORANGE)
    tile(c, (1260, 593, 612, 352), lambda r: front(c, r, 'fixL', t, v=(0.50, 0.47, 0.84), n=40, gspeed=0.6, spin=0.6), 'VOLUTĂ LARGĂ: ALEASĂ, CU PREȚUL EI', 1.0, (120, 170, 235))
@shot(23, 'W', flags=('DESEN SCHEMATIC',))
def s23(c, t, u, d):
    sch.gauge(c, 560, 560, 230, 0.55 + 0.008 * math.sin(t * 3), 'MOTOR STAȚIONAR', 'REGIM CONSTANT', redzone=1.1)
    k = fa(u, 0.36, 0.46); sch.gauge(c, 1360, 560, 230, 0.46 + 0.34 * math.sin(t * 1.9) * k, 'AUTOTURISM', 'REGIM VARIABIL', a=k, redzone=1.1)
    text(c, 'COMPROMIS ACCEPTABIL', 560, 870, 'anton', 40, GREEN, fa(u, 0.2, 0.3), 'c'); text(c, 'PLEACĂ DE PE LOC · ACCELEREAZĂ · ÎNCETINEȘTE', 1360, 870, 'anton', 40, RED, fa(u, 0.6, 0.7), 'c')

# --- capitolul 4
WI = pinfo('wg_0')['pts']
def wv(name, zh, dx=0.0, dy=0.0): return (WI[name][0] + dx, WI[name][1] + dy, zh)
WGH = wv('wheel', 0.74, 0.03, 0.12)
@shot(24, 'S')
def s24(c, t, u, d):
    with clip(c, ST_S):
        V, inf = wgp(c, ST_S, 0, t, vz(WGV, WGH, fa(u, 0, 0.45)), gas=0.8)
        ring(c, pt(V, inf, 'port1'), 9.0 * V.mm(inf), t, fa(u, 0.52, 0.64))
        label2(c, pt(V, inf, 'ch1'), 'CANAL DE OCOLIRE', 40, 190, fa(u, 0.58, 0.68), YEL, 26)
    facts(c, PAN, [('CARCASĂ MICĂ', 'răspuns bun la turații joase'), ('SURPLUSUL DE GAZE', 'ocolește roata turbinei la turații înalte')], u, t0=0.16, dt=0.36)
@shot(25, 'S')
def s25(c, t, u, d):
    with clip(c, ST_S):
        V, inf = wgp(c, ST_S, 0, t, vz(WGH, wv('flap', 0.40, -0.03, -0.04), fa(u, 0, 0.3)), gas=0.8)
        label2(c, pt(V, inf, 'flap'), 'CLAPETA', -250, 130, fa(u, 0.34, 0.42), YEL, 26); label2(c, pt(V, inf, 'shaft'), 'AXUL CLAPETEI', 110, -150, fa(u, 0.46, 0.54), WHITE, 24)
        label2(c, pt(V, inf, 'port0'), 'CANAL PE LÂNGĂ ROATĂ', -200, 210, fa(u, 0.62, 0.70), YEL, 24)
    facts(c, PAN, [('SUPAPA WASTEGATE', 'supapă de ocolire cu clapetă'), ('ÎN CARCASA DE EVACUARE', 'deschide un canal pe lângă roata turbinei')], u, t0=0.10, dt=0.34)
@shot(26, 'S')
def s26(c, t, u, d):
    with clip(c, ST_S):
        V, inf = wgp(c, ST_S, 0, t, vz(wv('flap', 0.40, -0.03, -0.04), wv('can', 0.62, 0.14, -0.06), fa(u, 0, 0.3)), gas=0.5, blue=fa(u, 0.5, 0.64))
        label2(c, pt(V, inf, 'can'), 'CAPSULĂ PNEUMATICĂ', -60, 230, fa(u, 0.28, 0.36), YEL, 26); label2(c, pt(V, inf, 'rod'), 'TIJĂ', 60, 150, fa(u, 0.40, 0.48), WHITE, 24)
        label2(c, pt(V, inf, 'hose_top'), 'FURTUN DE LA COMPRESOR', 90, -30, fa(u, 0.56, 0.66), BLUE, 24)
    facts(c, PAN, [('MEMBRANĂ ȘI ARC', 'în interiorul capsulei'), ('TIJA', 'leagă membrana de clapetă'), ('PRESIUNEA DIN COMPRESOR', 'ajunge la capsulă printr-un furtun', BLUE)], u, t0=0.22, dt=0.2)
@shot(27, 'S', flags=('VALORI ILUSTRATIVE',))
def s27(c, t, u, d):
    with clip(c, ST_S):
        V, inf = wgp(c, ST_S, 0, t, vz(wv('can', 0.62, 0.14, -0.06), WGH, fa(u, 0, 0.3)), gas=1.0, blue=0.3, spin=lerp(1.0, 2.2, u))
        label2(c, pt(V, inf, 'flap'), 'CLAPETA ÎNCHISĂ', -260, 150, fa(u, 0.3, 0.4), YEL, 26)
    sch.gauge(c, 1555, 520, 170, 0.18 + 0.30 * fa(u, 0.1, 0.9), 'PRESIUNE', 'MICĂ', redzone=1.1)
    status(c, PAN[0], 760, PAN[2], 'TOT DEBITUL DE GAZE TRECE PRIN ROATĂ', '', ORANGE, fa(u, 0.45, 0.55), 30)
@shot(28, 'S', flags=('VALORI ILUSTRATIVE',))
def s28(c, t, u, d):
    x = fa(u, 0.22, 0.62)
    with clip(c, ST_S):
        V, inf = wgp(c, ST_S, x, t, slow(WGH, u), gas=1.2, blue=1.0, spin=lerp(2.2, 3.2, x))
        label2(c, pt(V, inf, 'flap'), 'CLAPETA SE DESCHIDE', -280, 160, fa(u, 0.34, 0.44), YEL, 26)
    sch.gauge(c, 1392, 500, 150, 0.48 + 0.32 * fa(u, 0.0, 0.3), 'PRESIUNE', 'VALOAREA REGLATĂ' if u > 0.3 else '', redzone=0.84)
    sch.graph(c, (1560, 350, 320, 300), ['wg'], reveal=fa(u, 0.05, 0.85), mini=True, limit=True)
    status(c, PAN[0], 720, PAN[2], 'O PARTE DIN GAZE OCOLEȘTE ROATA', 'presiunea se stabilizează', YEL, fa(u, 0.5, 0.6), 30)
@shot(29, 'W', flags=('DESEN SCHEMATIC · VALORI ILUSTRATIVE',))
def s29(c, t, u, d):
    sch.graph(c, (48, 215, 1180, 730), ['stramt', 'larg', 'wg'], reveal=fa(u, 0.05, 0.55), limit=True, dim=('stramt', 'larg'))
    facts(c, (1260, 240, 612, 600), [('TURBINĂ MICĂ', 'răspuns rapid'), ('CUPLU DE LA TURAȚII JOASE', ''), ('PRESIUNE LIMITATĂ', 'la turații înalte')], u, t0=0.2, dt=0.22, size=30)
@shot(30, 'S', flags=('VALORI ILUSTRATIVE',))
def s30(c, t, u, d):
    with clip(c, ST_S):
        V, inf = wgp(c, ST_S, 1.0, t, slow(wv('flap', 0.62, -0.10, -0.12), u), gas=1.2, grey=True, spin=3.0)
        label2(c, pt(V, inf, 'ch2'), 'GAZE CARE OCOLESC ROATA', 60, 190, fa(u, 0.3, 0.4), (190, 196, 206), 24)
    split_energy(c, (PAN[0], PAN[1], PAN[2], 220), 0.38 * fa(u, 0.25, 0.55), fa(u, 0.2, 0.3))
    status(c, PAN[0], 590, PAN[2], 'NU MAI PRODUC LUCRU MECANIC', 'energia lor se pierde', (190, 196, 206), fa(u, 0.5, 0.6), 30)
@shot(31, 'W', flags=('DESEN SCHEMATIC · VALORI ILUSTRATIVE',))
def s31(c, t, u, d):
    sch.graph(c, (48, 215, 1180, 730), ['wg'], limit=True, mark_low=fa(u, 0.3, 0.5))
    facts(c, (1260, 240, 612, 600), [('GEOMETRIA CARCASEI RĂMÂNE FIXĂ', ''), ('LA TURAȚII ÎNALTE', 'supapa limitează presiunea', GREEN), ('LA TURAȚII JOASE', 'nu poate interveni', RED)], u, t0=0.06, dt=0.28, size=28)
@shot(32, 'S')
def s32(c, t, u, d):
    with clip(c, ST_S): wgp(c, ST_S, cyc(t, 1.2), t, slow(WGV, u), gas=0.9, blue=0.7, spin=2.0)
    facts(c, PAN, [('MOTOARE PE BENZINĂ', ''), ('UNELE MOTOARE DIESEL MICI', '')], u, t0=0.45, dt=0.2, icon='ok', size=30)

# --- capitolul 5
VNZ = (0.52, 0.443, 0.44)
@shot(33, 'W')
def s33(c, t, u, d):
    k = fa(u, 0.34, 0.50)
    tile(c, (48, 215, 890, 640), lambda r: wgp(c, r, 1.0, t, wv('flap', 0.80, -0.14, -0.14), gas=1.1, grey=True, spin=3.0), 'CU WASTEGATE: O PARTE DIN GAZE OCOLEȘTE ROATA', 1.0, (150, 156, 166))
    tile(c, (982, 215, 890, 640), lambda r: front(c, r, cyc(t, 1.1), t, (0.50, 0.50, 0.96), n=56, spin=3.0), 'CARCASĂ CU PALETE MOBILE: GEOMETRIA SE MODIFICĂ', k)
    if k < 1: text(c, '?', 1427, 620, 'anton', 300, (60, 70, 84), 1 - k, 'c', shadow=False)
@shot(34, 'S')
def s34(c, t, u, d):
    x = cyc(t, 1.05)
    with clip(c, ST_S): front(c, ST_S, x, t, slow(FVH, u), gas=1.0, gspeed=lerp(1.5, 0.9, x), spin=lerp(3.0, 1.6, x))
    lo = x < 0.5; G = (70, 82, 98)
    tile(c, (PAN[0], PAN[1], PAN[2], 292), lambda r: front(c, r, 'fixS', t, v=(0.50, 0.47, 0.84), n=36, gspeed=1.6, spin=3.0), 'PALETE ÎNCHISE: CA O TURBINĂ MICĂ', 1.0, YEL if lo else G)
    tile(c, (PAN[0], PAN[1] + 318, PAN[2], 292), lambda r: front(c, r, 'fixL', t, v=(0.50, 0.47, 0.84), n=36, gspeed=0.6, spin=1.0), 'PALETE DESCHISE: CA O TURBINĂ MARE', 1.0, G if lo else YEL)
@shot(35, 'W', flags=('DESEN SCHEMATIC',))
def s35(c, t, u, d):
    sch.hose_analogy(c, (360, 215, 1200, 730), t, u)
@shot(36, 'S')
def s36(c, t, u, d):
    with clip(c, ST_S):
        V, inf = front(c, ST_S, 0.5 + 0.12 * math.sin(t * 1.2), t, vz(FVH, VNZ, fa(u, 0, 0.4)), gas=0.5, spin=1.0)
        p = V.P(*P3(inf, 45.2, 28.6 * math.cos(2 * math.pi * 2.25 / 11), 28.6 * math.sin(2 * math.pi * 2.25 / 11)))
        ring(c, p, 9.5 * V.mm(inf), t, fa(u, 0.46, 0.56)); label2(c, p, 'PALETĂ DIRECTOARE', 150, -120, fa(u, 0.5, 0.6), YEL, 26)
    facts(c, PAN, [('COROANĂ DE PALETE DIRECTOARE', 'mici și mobile, în jurul roții turbinei'), ('MODIFICĂ SECȚIUNEA DE TRECERE', 'a gazelor de evacuare')], u, t0=0.14, dt=0.42)
@shot(37, 'S', flags=('VALORI ILUSTRATIVE',))
def s37(c, t, u, d):
    x = 0.45 * (1 - fa(u, 0.02, 0.26))
    with clip(c, ST_S): front(c, ST_S, x, t, slow(FVZ, u), gas=0.75, gspeed=1.25, spin=lerp(1.2, 5.5, fa(u, 0.3, 0.85)))
    facts(c, (PAN[0], PAN[1], PAN[2], 300), [('SECȚIUNE DE TRECERE MICĂ', ''), ('GAZE ACCELERATE', 'ajung pe roată aproape tangențial')], u, t0=0.2, dt=0.2, size=26)
    sch.graph(c, (PAN[0], PAN[1] + 252, PAN[2], 358), ['vnt'], reveal=fa(u, 0.5, 0.95) * 0.45, a=fa(u, 0.45, 0.55), mini=True)
@shot(38, 'S', flags=('VALORI ILUSTRATIVE',))
def s38(c, t, u, d):
    x = fa(u, 0.06, 0.5)
    with clip(c, ST_S): front(c, ST_S, x, t, slow(FVZ, u), gas=0.8 + 0.7 * x, gspeed=1.2, spin=lerp(5.5, 7.5, x))
    facts(c, (PAN[0], PAN[1], PAN[2], 300), [('SECȚIUNE DE TRECERE MARE', ''), ('ÎNTREGUL DEBIT TRECE PRIN ROATĂ', 'presiunea rămâne la valoarea cerută')], u, t0=0.18, dt=0.26, size=26)
    sch.graph(c, (PAN[0], PAN[1] + 252, PAN[2], 358), ['vnt'], reveal=0.45 + 0.55 * fa(u, 0.1, 0.8), mini=True, limit=True)
@shot(39, 'W')
def s39(c, t, u, d):
    tile(c, (48, 215, 890, 640), lambda r: front(c, r, cyc(t, 1.0, 0.5, 1.0), t, (0.50, 0.50, 0.96), n=56, spin=3.0), 'GEOMETRIE VARIABILĂ: TOATE GAZELE PRIN ROATĂ')
    def w(r):
        V, inf = wgp(c, r, 0, t, wv('flap', 0.62, -0.10, -0.12), gas=0.6); a_ = fa(u, 0.3, 0.45); p0 = pt(V, inf, 'port0'); p1 = pt(V, inf, 'out_b'); m = V.mm(inf)
        c.drawLine(p0[0], p0[1] - 9 * m, lerp(p0[0], p1[0], a_), lerp(p0[1] - 9 * m, p1[1] + 14 * m, a_), paint(RED, a_, 12))
        c.drawLine(p0[0], p0[1] + 9 * m, lerp(p0[0], p1[0], a_), lerp(p0[1] + 9 * m, p1[1] - 20 * m, a_), paint(RED, a_, 12))
    tile(c, (982, 215, 890, 640), w, 'CANALUL DE OCOLIRE NU MAI ESTE NECESAR', 1.0, (150, 156, 166))
@shot(40, 'W', flags=('DESEN SCHEMATIC · VALORI ILUSTRATIVE',))
def s40(c, t, u, d):
    sch.graph(c, (48, 215, 1180, 730), ['larg', 'stramt', 'wg', 'vnt'], reveal=fa(u, 0.04, 0.42), limit=True, dim=('larg', 'stramt'))
    facts(c, (1260, 240, 612, 600), [('CUPLU MARE', 'de la turații joase', GREEN), ('RĂSPUNS RAPID', 'la accelerare', GREEN), ('CONTRAPRESIUNE MAI MICĂ', 'la turații înalte, deci consum mai redus', GREEN)], u, t0=0.10, dt=0.22, size=30)
@shot(41, 'W', flags=('DESEN SCHEMATIC',))
def s41(c, t, u, d):
    T = rowtiles(4, y=418, h=432); ly = 322.0; xs = [r[0] + r[2] / 2 for r in T]; GR = (96, 106, 122)
    def t1(r):
        x, y, w, h = r; cy = y + (h - 52) / 2
        sch.box(c, x + 100, cy, 150, 96, 'MOTOR', 1.0, size=22); sch.box(c, x + 320, cy - 92, 180, 70, 'TURBINĂ', 1.0, color=ORANGE, size=20); sch.box(c, x + 320, cy + 92, 180, 70, 'COMPRESOR', 1.0, color=BLUE, size=20)
        c.drawLine(x + 320, cy - 55, x + 320, cy + 55, paint(GREY, 1.0, 9))
        sch.pulse_line(c, [(x + 150, cy - 34), (x + 232, cy - 92)], t, ORANGE, 1.0, 4); sch.pulse_line(c, [(x + 232, cy + 92), (x + 150, cy + 34)], t, BLUE, 1.0, 4)
    fns = [(t1, 'BREVETUL LUI ALFRED BÜCHI', '1905'), ((lambda r: front(c, r, 'fixS', t, v=(0.50, 0.555, 1.10), n=36)), 'TURBINA SIMPLĂ', ''),
           ((lambda r: wgp(c, r, cyc(t, 1.3), t, v=(0.47, 0.565, 1.26), blue=0.5)), 'SUPAPA WASTEGATE', ''), ((lambda r: front(c, r, cyc(t, 1.3), t, v=(0.50, 0.555, 1.10), n=36)), 'GEOMETRIA VARIABILĂ', "ANII '90")]
    c.drawLine(xs[0], ly, xs[-1], ly, paint((60, 70, 84), 1.0, 6)); c.drawLine(xs[0], ly, lerp(xs[0], xs[-1], ease(seg(u, 0.05, 0.46))), ly, paint(YEL, 1.0, 6))
    for i, (fn, cap, yr) in enumerate(fns):
        al = fa(u, 0.04 + 0.13 * i, 0.12 + 0.13 * i)
        if al <= 0: continue
        c.drawLine(xs[i], ly + 20, xs[i], T[i][1] - 4, paint((60, 70, 84), al, 3))
        c.drawCircle(xs[i], ly, 18, paint(YEL, al)); c.drawCircle(xs[i], ly, 9, paint((14, 18, 25), al))
        if yr: text(c, yr, xs[i], ly - 36, 'anton', 46, YEL, al, 'c', shadow=False)
        tile(c, T[i], fn, cap, al, YEL if i == 3 else GR)
@shot(42, 'W', flags=('DESEN SCHEMATIC',))
def s42(c, t, u, d):
    tile(c, (48, 215, 760, 730), lambda r: front(c, r, 0.12 + 0.10 * math.sin(t * 1.3), t, (0.50, 0.50, 0.96), n=56, gspeed=1.3, spin=3.5), 'POZIȚIA PALETELOR SCHIMBĂ CONTRAPRESIUNEA')
    k1 = fa(u, 0.3, 0.42); k2 = fa(u, 0.62, 0.74)
    sch.box(c, 1390, 400, 760, 230, 'RECIRCULAREA GAZELOR\nDE EVACUARE (EGR)', k1, color=ORANGE, size=34, sub='are nevoie de contrapresiune înainte de turbină')
    sch.box(c, 1390, 740, 760, 230, 'REGENERAREA FILTRULUI\nDE PARTICULE', k2, color=ORANGE, size=34, sub='susținută prin poziția paletelor')
    if k1 > 0: sch.pulse_line(c, [(820, 470), (1000, 420)], t, ORANGE, k1, 5)
    if k2 > 0: sch.pulse_line(c, [(820, 650), (1000, 720)], t, ORANGE, k2, 5)

# --- capitolul 6
MI = pinfo('mx')['pts']
@shot(43, 'W')
def s43(c, t, u, d):
    with clip(c, ST_W): V, inf = one(c, ST_W, 'mx', slow((0.5, 0.5, 0.82), u))
    label2(c, pt(V, inf, 'ring'), 'INELUL PORT-PALETE', 120, -210, fa(u, 0.22, 0.32), YEL, 26, BW); label2(c, pt(V, inf, 'vane2'), 'PALETE, FIECARE PE AXUL EI', 170, 190, fa(u, 0.48, 0.58), ORANGE, 26, BW)
    label2(c, pt(V, inf, 'arm'), 'PÂRGHII', -200, -230, fa(u, 0.72, 0.8), WHITE, 24, BW); label2(c, pt(V, inf, 'unison'), 'INEL DE COMANDĂ', -260, 170, fa(u, 0.78, 0.86), WHITE, 24, BW)
    label2(c, pt(V, inf, 'crank'), 'PÂRGHIA DE COMANDĂ', -200, 40, fa(u, 0.84, 0.92), WHITE, 24, BW)
def mq_inset(c, x, t, title, a=1.0, r=(PAN[0], PAN[1], PAN[2], 470), gs=1.0):
    inset(c, r, lambda rr: front(c, rr, x, t, (0.52, 0.45, 0.60), n=48, gspeed=gs, spin=2.0), a, title=title)
@shot(44, 'S')
def s44(c, t, u, d):
    with clip(c, ST_S):
        V, inf = mech(c, ST_S, 0.5, slow(MQV, u))
        label2(c, pt(V, inf, 'arm'), 'PÂRGHIA PALETEI', 260, 70, fa(u, 0.24, 0.34), ORANGE, 26); label2(c, pt(V, inf, 'unison'), 'INELUL DE COMANDĂ', -280, 130, fa(u, 0.62, 0.72), WHITE, 26)
        label2(c, pt(V, inf, 'ring'), 'INELUL PORT-PALETE', -330, -40, fa(u, 0.08, 0.18), GREY, 22)
    mq_inset(c, 0.5, t, 'ACEEAȘI POZIȚIE, VĂZUTĂ DIN FAȚĂ', fa(u, 0.1, 0.2))
    text(c, 'Mecanismul este văzut din spate, dinspre carcasa centrală.', PAN[0], 850, 'sb', 22, GREY, fa(u, 0.1, 0.2), shadow=False)
@shot(45, 'S')
def s45(c, t, u, d):
    x = cyc(t, 1.15)
    with clip(c, ST_S): mech(c, ST_S, x, slow(MQV, u))
    mq_inset(c, x, t, 'DIN FAȚĂ: TOATE PALETELE SE ROTESC SIMULTAN')
    status(c, PAN[0], 824, PAN[2], 'INELUL SE ROTEȘTE CU CÂTEVA GRADE', '', YEL, fa(u, 0.1, 0.2), 30)
@shot(46, 'S')
def s46(c, t, u, d):
    x = cyc(t, 1.15)
    with clip(c, ST_S):
        V, inf = mech(c, ST_S, x, vz(MQV, (MQI['crank'][0] - 0.06, MQI['crank'][1] - 0.08, 0.60), fa(u, 0, 0.3)))
        label2(c, pt(V, inf, 'crank'), 'PÂRGHIA DE COMANDĂ', -330, -40, fa(u, 0.3, 0.4), YEL, 26); label2(c, pt(V, inf, 'lever_end'), 'AICI SE ARTICULEAZĂ TIJA ACTUATORULUI', -140, 120, fa(u, 0.6, 0.7), WHITE, 24)
    facts(c, PAN, [('O SINGURĂ PÂRGHIE', 'rotește inelul de comandă'), ('AXUL EI IESE DIN CARCASĂ', 'spre actuator')], u, t0=0.12, dt=0.3)
@shot(47, 'S')
def s47(c, t, u, d):
    x = 0.5 * (1 - fa(u, 0.04, 0.3))
    with clip(c, ST_S):
        V, inf = mech(c, ST_S, x, vz((MQI['crank'][0] - 0.06, MQI['crank'][1] - 0.08, 0.60), (MQI['stop'][0] - 0.07, MQI['stop'][1] - 0.10, 0.46), fa(u, 0, 0.3)))
        ring(c, pt(V, inf, 'stop'), 7.5 * V.mm(inf), t, fa(u, 0.32, 0.42)); label2(c, pt(V, inf, 'stop'), 'OPRITOR REGLABIL (DEBIT MINIM)', -420, -170, fa(u, 0.36, 0.46), YEL, 26)
    mq_inset(c, x, t, 'DESCHIDEREA MINIMĂ', fa(u, 0.3, 0.4), gs=1.3)
    status(c, PAN[0], 824, PAN[2], 'REGLAT PE BANCUL DE DEBIT', 'pentru fiecare turbină în parte', YEL, fa(u, 0.55, 0.65), 30)
@shot(48, 'W', flags=('DESEN SCHEMATIC',))
def s48(c, t, u, d):
    sch.control_loop(c, (200, 215, 1520, 730), t, u * 1.3)
@shot(49, 'S', flags=('VALORI ILUSTRATIVE',))
def s49(c, t, u, d):
    req = 0.70; mea = req + 0.22 * math.sin(t * 1.1) * (1 - 0.35 * u); x = clamp(0.5 + (mea - req) * 2.6)
    with clip(c, ST_S): front(c, ST_S, x, t, slow(FVH, u), gas=1.0, spin=3.0)
    bars(c, (PAN[0], PAN[1], PAN[2], 300), [('PRESIUNE CERUTĂ', req, WHITE, ''), ('PRESIUNE MĂSURATĂ', mea, GREEN if abs(mea - req) < 0.05 else YEL, '')], 1.0, 26)
    s, colr = ('SUB CEA CERUTĂ → PALETELE SE ÎNCHID', YEL) if mea < req - 0.03 else (('PESTE CEA CERUTĂ → PALETELE SE DESCHID', YEL) if mea > req + 0.03 else ('PRESIUNEA ESTE CEA CERUTĂ', GREEN))
    status(c, PAN[0], 660, PAN[2], s, 'corecția este continuă', colr, 1.0, 27)
@shot(50, 'W', flags=('DESEN SCHEMATIC',))
def s50(c, t, u, d):
    sch.box(c, 960, 836, 700, 160, 'CALCULATORUL MOTORULUI', 1.0, color=YEL, size=36, sub='corectează presiunea cerută')
    k1 = fa(u, 0.12, 0.26); k2 = fa(u, 0.34, 0.48)
    pa = skia.Path(); pa.moveTo(270, 600); pa.lineTo(470, 290); pa.lineTo(540, 410); pa.lineTo(610, 330); pa.lineTo(760, 600); pa.close()
    c.drawPath(pa, paint((50, 62, 80), k1)); c.drawPath(pa, paint(GREY, k1, 4)); text(c, 'ALTITUDINE', 515, 660, 'anton', 40, WHITE, k1, 'c'); text(c, 'aer rarefiat', 515, 700, 'sb', 26, GREY, k1, 'c')
    rrect(c, 1378, 300, 44, 250, 22, (50, 62, 80), k2); rrect(c, 1378, 300, 44, 250, 22, GREY, k2, 4); c.drawCircle(1400, 580, 46, paint(RED, k2))
    hh = 110 + 80 * math.sin(t * 1.2); rrect(c, 1389, 550 - hh, 22, hh, 11, RED, k2); text(c, 'TEMPERATURA AERULUI', 1400, 680, 'anton', 40, WHITE, k2, 'c'); text(c, 'aer cald', 1400, 720, 'sb', 26, GREY, k2, 'c')
    if k1 > 0: sch.pulse_line(c, [(515, 728), (690, 780)], t, YEL, k1, 5)
    if k2 > 0: sch.pulse_line(c, [(1400, 748), (1230, 782)], t, YEL, k2, 5)
    text(c, 'DENSITATE MAI MICĂ', 960, 440, 'anton', 52, YEL, fa(u, 0.62, 0.74), 'c')
@shot(51, 'S', flags=('STARE SIMULATĂ',))
def s51(c, t, u, d):
    k = fa(u, 0.25, 0.75); x = 0.5 + (0.5 - 0.40 * k) * math.cos(t * 1.25)
    with clip(c, ST_S):
        V, inf = front(c, ST_S, x, t, slow(FVZ, u), gas=0.7, spin=2.0); soot_front(c, V, inf, k)
    facts(c, PAN, [('GAZE DE EVACUARE FIERBINȚI', 'paletele lucrează direct în ele', ORANGE), ('FĂRĂ LUBRIFIERE', 'mecanismul nu poate fi uns'), ('FUNINGINE ȘI CALAMINĂ', 'depunerile blochează paletele', RED)], u, t0=0.05, dt=0.24)
@shot(52, 'W', flags=('STARE SIMULATĂ',))
def s52(c, t, u, d):
    k = fa(u, 0.42, 0.52); vv = (0.69, 0.535, 1.0)
    def A(r):
        V, inf = front(c, r, 1.0, t, vv, gas=0.6, gspeed=0.6, spin=0.5, n=44); soot_front(c, V, inf, 1.0)
    def B(r):
        V, inf = front(c, r, 0.0, t, vv, gas=1.2, gspeed=1.6, spin=9.0, n=60); soot_front(c, V, inf, 1.0, seed=9)
    tile(c, (48, 215, 890, 640), A, 'BLOCATE ÎN POZIȚIA DESCHIS', 1.0, RED if k < 0.5 else (90, 60, 58))
    tile(c, (982, 215, 890, 640), B, 'BLOCATE ÎN POZIȚIA ÎNCHIS', k, RED)
    xa = 760; xb = 1694
    sch.gauge(c, xa, 372, 118, 0.20, 'PRESIUNE', 'PREA MICĂ', red=True, a=fa(u, 0.1, 0.2))
    al = fa(u, 0.14, 0.24); text(c, 'FĂRĂ PUTERE', xa, 566, 'anton', 38, WHITE, al, 'c'); text(c, 'LA TURAȚII JOASE', xa, 612, 'anton', 38, WHITE, al, 'c')
    sch.gauge(c, xb, 372, 118, 0.72 + 0.26 * fa(u, 0.55, 0.8), 'TURAȚIE', 'SUPRATURARE', red=True, a=k)
    al = k * fa(u, 0.55, 0.65); text(c, 'TURBINĂ', xb, 566, 'anton', 38, WHITE, al, 'c'); text(c, 'SUPRATURATĂ', xb, 612, 'anton', 38, WHITE, al, 'c')
    al = k * fa(u, 0.78, 0.86); sch.engine_lamp(c, xb, 696, 44, al); text(c, 'REGIM DE AVARIE', xb, 778, 'b', 22, AMBER, al, 'c')
@shot(53, 'W')
def s53(c, t, u, d):
    k = fa(u, 0.46, 0.58)
    if k < 1:
        with clip(c, (48, 215, 890, 730)): text_ext(c, (48, 215, 890, 730), slow((0.545, 0.575, 0.86), u), a=1 - k)
        def m(r):
            V, inf = mech(c, r, cyc(t, 1.2), (MQI['crank'][0] - 0.05, MQI['crank'][1] - 0.10, 0.62)); ring(c, pt(V, inf, 'lever_end'), 9 * V.mm(inf), t, fa(u, 0.2, 0.3))
        tile(c, (982, 215, 890, 640), m, 'PÂRGHIA DE COMANDĂ A GEOMETRIEI', (1 - k) * fa(u, 0.06, 0.16))
    if k > 0: act_tiles(c, t, (u - 0.5) / 0.42, rowtiles(4, y=290, h=450), a=k)

# --- capitolul 7
MQI = pinfo('mq_00')['pts'] if have('mq_00') else {'crank': (0.6, 0.8), 'stop': (0.62, 0.9)}
def lists(c, u, title, items, plus, r=PAN): sch.bullets(c, r, title, items, u, plus=plus, size=30)
@shot(54, 'S')
def s54(c, t, u, d):
    with clip(c, ST_S):
        V, inf = wgp(c, ST_S, cyc(t, 1.3), t, vz(WGV, wv('can', 0.70, 0.16, -0.06), fa(u, 0, 0.45)), gas=0.6, blue=1.0, spin=2.0)
        ring(c, pt(V, inf, 'can'), 33 * V.mm(inf), t, fa(u, 0.4, 0.52))
    facts(c, PAN, [('ACTUATOR PNEUMATIC CU PRESIUNE', 'tija iese și împinge'), ('ACELAȘI CA LA SUPAPA WASTEGATE', 'aici, pe o turbină cu wastegate')], u, t0=0.1, dt=0.4)
@shot(55, 'S')
def s55(c, t, u, d):
    x = fa(u, 0.42, 0.82)
    with clip(c, ST_S):
        V, inf = can(c, ST_S, 'p', x, t, slow(CNV, u), fl=fa(u, 0.3, 0.45))
        label2(c, pt(V, inf, 'dia'), 'MEMBRANĂ', -160, -200, fa(u, 0.08, 0.16), YEL, 26); label2(c, pt(V, inf, 'spring_p'), 'ARC', 80, -230, fa(u, 0.16, 0.24), WHITE, 26)
        label2(c, pt(V, inf, 'rod'), 'TIJĂ', 20, 200, fa(u, 0.24, 0.32), WHITE, 26); pn = pt(V, inf, 'nipple'); ph = pt(V, inf, 'hose'); label2(c, (0.55 * pn[0] + 0.45 * ph[0], 0.55 * pn[1] + 0.45 * ph[1] - 12), 'PRESIUNE DIN COMPRESOR', 30, 195, fa(u, 0.34, 0.44), BLUE, 24)
    facts(c, PAN, [('PRESIUNEA INTRĂ ÎN CAPSULĂ', '', BLUE), ('ACȚIONEAZĂ ASUPRA MEMBRANEI', ''), ('ÎNVINGE FORȚA ARCULUI', ''), ('TIJA IESE ȘI ÎMPINGE', '', YEL)], u, t0=0.34, dt=0.13, icon='n', size=26)
@shot(56, 'S', flags=('DESEN SCHEMATIC',))
def s56(c, t, u, d):
    duty = 0.5 + 0.35 * math.sin(t * 1.1)
    with clip(c, ST_S):
        V, inf = can(c, ST_S, 'p', 0.5 + 0.5 * math.sin(t * 1.1 - 0.5), t, slow((0.525, 0.53, 0.90), u), fl=0.35 + 0.65 * duty)
        p = pt(V, inf, 'hose'); k = fa(u, 0.1, 0.22); sch.box(c, max(p[0] - 30, ST_S[0] + 160), p[1] + 6, 270, 92, 'ELECTROVALVĂ', k, color=GREEN, size=24)
    sch.box(c, 1555, 420, 520, 130, 'CALCULATORUL MOTORULUI', fa(u, 0.3, 0.42), color=YEL, size=28)
    sch.signal(c, (PAN[0], 540, PAN[2], 190), t, duty, fa(u, 0.42, 0.52), label='SEMNAL DE COMANDĂ CĂTRE ELECTROVALVĂ')
    status(c, PAN[0], 770, PAN[2], 'DOZEAZĂ PRESIUNEA DIN CAPSULĂ', '', GREEN, fa(u, 0.55, 0.65), 30)
@shot(57, 'S', title='1 · PNEUMATIC, CU PRESIUNE · «PE ÎMPINS»')
def s57(c, t, u, d):
    with clip(c, ST_S): can(c, ST_S, 'p', cyc(t, 1.3), t, slow(CNV, u))
    lists(c, u, 'AVANTAJE', ['CONSTRUCȚIE SIMPLĂ', 'COST REDUS, FIABILITATE BUNĂ', 'FĂRĂ POMPĂ DE VACUUM', 'ÎN VARIANTA DE BAZĂ, FĂRĂ ALIMENTARE ELECTRICĂ'], True)
@shot(58, 'S', title='1 · PNEUMATIC, CU PRESIUNE · «PE ÎMPINS»')
def s58(c, t, u, d):
    with clip(c, ST_S): can(c, ST_S, 'p', cyc(t, 1.3), t, slow(CNV, u))
    lists(c, u, 'DEZAVANTAJE', ['LUCREAZĂ DOAR CU PRESIUNEA PRODUSĂ DE TURBINĂ', 'REGLAJ APROXIMATIV', 'CALCULATORUL NU CUNOAȘTE POZIȚIA TIJEI'], False)
@shot(59, 'S')
def s59(c, t, u, d):
    with clip(c, ST_S): V, inf = can(c, ST_S, 'v', cyc(t, 1.2), t, slow(CNV, u), fl=1.0)
    facts(c, PAN, [('ACTUATOR PNEUMATIC CU VACUUM', 'tija se retrage și trage'), ('ÎN SERVICE: «VACUUMATIC»', '')], u, t0=0.08, dt=0.4)
@shot(60, 'S')
def s60(c, t, u, d):
    x = fa(u, 0.34, 0.74)
    with clip(c, ST_S):
        V, inf = can(c, ST_S, 'v', x, t, slow(CNV, u), fl=fa(u, 0.2, 0.36))
        pn = pt(V, inf, 'nipple'); ph = pt(V, inf, 'hose'); label2(c, (0.55 * pn[0] + 0.45 * ph[0], 0.55 * pn[1] + 0.45 * ph[1] - 12), 'VACUUM (DEPRESIUNE)', 30, 195, fa(u, 0.22, 0.32), VAC, 24); label2(c, pt(V, inf, 'dia'), 'MEMBRANA ESTE TRASĂ', -330, -190, fa(u, 0.40, 0.5), YEL, 24)
        label2(c, pt(V, inf, 'rod'), 'TIJA SE RETRAGE', 20, 200, fa(u, 0.56, 0.66), WHITE, 24)
    mq_inset(c, 1.0 - x, t, 'PALETELE SE ÎNCHID', fa(u, 0.5, 0.6), gs=lerp(0.9, 1.3, x))
@shot(61, 'W')
def s61(c, t, u, d):
    with clip(c, ST_W): V, inf = vacp(c, ST_W, t, slow(VCV, u), fl=fa(u, 0.1, 0.3))
    label2(c, pt(V, inf, 'pump'), 'POMPĂ DE VACUUM', 20, -210, fa(u, 0.04, 0.12), VAC, 26, BW); label2(c, pt(V, inf, 'res'), 'REZERVOR DE VACUUM', 150, 60, fa(u, 0.16, 0.24), WHITE, 24, BW)
    label2(c, pt(V, inf, 'ev'), 'ELECTROVALVĂ', -90, -240, fa(u, 0.24, 0.34), GREEN, 26, BW); label2(c, pt(V, inf, 'ev_atm'), 'PRESIUNE ATMOSFERICĂ', 150, -90, fa(u, 0.40, 0.5), WHITE, 22, BW)
    label2(c, pt(V, inf, 'can'), 'CAPSULĂ', -40, 220, fa(u, 0.56, 0.66), YEL, 26, BW)
    sch.signal(c, (48, 770, 560, 170), t, 0.5 + 0.35 * math.sin(t * 1.1), fa(u, 0.66, 0.76), label='IMPULSURI CU LĂȚIME VARIABILĂ (PWM)')
@shot(62, 'S')
def s62(c, t, u, d):
    k = fa(u, 0.46, 0.62); x = 1.0 - k
    with clip(c, ST_S): can(c, ST_S, 'v', x, t, slow(CNV, u), fl=1 - k)
    mq_inset(c, 1.0 - x, t, 'PALETELE', 1.0, r=(PAN[0], PAN[1], PAN[2], 400), gs=lerp(1.3, 0.8, k))
    status(c, PAN[0], 750, PAN[2], 'VACUUM MAXIM → PALETE ÎNCHISE' if k < 0.5 else 'FĂRĂ VACUUM → PALETE DESCHISE', 'presiunea crește cel mai repede' if k < 0.5 else 'poziția de siguranță, cu putere redusă', VAC if k < 0.5 else GREY, 1.0, 30)
@shot(63, 'S', title='2 · PNEUMATIC, CU VACUUM · «VACUUMATIC»')
def s63(c, t, u, d):
    with clip(c, ST_S): can(c, ST_S, 'v', cyc(t, 1.3), t, slow(CNV, u))
    lists(c, u, 'AVANTAJE', ['POZIȚIONEAZĂ PALETELE ÎN ORICE MOMENT, CHIAR DE LA RALANTI', 'CAPSULĂ SIMPLĂ ȘI IEFTINĂ', 'FORȚĂ MARE PENTRU DIMENSIUNEA EI'], True)
@shot(64, 'W', flags=('STARE SIMULATĂ',), title='2 · CU VACUUM · PUNCTELE SLABE ALE CIRCUITULUI')
def s64(c, t, u, d):
    with clip(c, ST_W): V, inf = vacp(c, ST_W, t, VCV, fl=0.5)
    P = [(V.P(*inf['h3'][30][:2]), 'FURTUN FISURAT SAU STRANGULAT', 80, -200), (pt(V, inf, 'pump'), 'POMPĂ UZATĂ', 20, 230), (pt(V, inf, 'can'), 'MEMBRANĂ PERFORATĂ', -80, 230), (pt(V, inf, 'ev'), 'ELECTROVALVĂ DEFECTĂ', -160, -250)]
    for i, (p, s, dx, dy) in enumerate(P):
        al = fa(u, 0.10 + 0.16 * i, 0.18 + 0.16 * i); ring(c, p, 44, t, al, RED); label2(c, p, s, dx, dy, al, RED, 24, BW)
@shot(65, 'W', flags=('DESEN SCHEMATIC',))
def s65(c, t, u, d):
    sch.control_loop(c, (200, 215, 1520, 730), t, 1.0 + u, pos='?')
CSI = pinfo('cans_ext')['pts']
@shot(66, 'S')
def s66(c, t, u, d):
    with clip(c, ST_S):
        V, inf = one(c, ST_S, 'cans_ext', slow((0.615, 0.50, 0.86), u))
        label2(c, pt(V, inf, 'conn'), 'CONECTORUL SENZORULUI DE POZIȚIE', -120, -210, fa(u, 0.4, 0.5), GREEN, 26)
    facts(c, PAN, [('ACEEAȘI CAPSULĂ CU VACUUM', ''), ('SENZOR DE POZIȚIE INTEGRAT', 'măsoară cursa tijei', GREEN)], u, t0=0.22, dt=0.3)
@shot(67, 'S', flags=('VALORI ILUSTRATIVE',))
def s67(c, t, u, d):
    x = cyc(t, 1.2)
    with clip(c, ST_S):
        V, inf = can(c, ST_S, 's', x, t, slow((0.60, 0.53, 0.82), u), fl=x)
        label2(c, pt(V, inf, 'sensor'), 'SENZOR DE POZIȚIE', -40, -230, fa(u, 0.08, 0.18), GREEN, 26); label2(c, pt(V, inf, 'magnet'), 'MAGNET PRINS DE TIJĂ', 30, 230, fa(u, 0.24, 0.34), WHITE, 24)
    panel(c, (PAN[0], PAN[1], PAN[2], 300)); text(c, 'SEMNALUL SENZORULUI', PAN[0] + 28, PAN[1] + 50, 'b', 24, GREY, shadow=False)
    rrect(c, PAN[0] + 28, PAN[1] + 78, PAN[2] - 56, 34, 17, (40, 50, 62)); rrect(c, PAN[0] + 28, PAN[1] + 78, (PAN[2] - 56) * (0.1 + 0.8 * x), 34, 17, GREEN)
    text(c, '%.1f V' % (0.5 + 4.0 * x), PAN[0] + PAN[2] - 28, PAN[1] + 230, 'anton', 96, GREEN, 1, 'r', shadow=False); text(c, 'CURSA TIJEI', PAN[0] + 28, PAN[1] + 180, 'b', 24, WHITE, shadow=False)
    text(c, '= POZIȚIA PALETELOR', PAN[0] + 28, PAN[1] + 218, 'b', 24, WHITE, shadow=False)
    status(c, PAN[0], 680, PAN[2], 'TRANSMISĂ CONTINUU CALCULATORULUI', '', GREEN, fa(u, 0.5, 0.6), 30)
@shot(68, 'W', flags=('DESEN SCHEMATIC',))
def s68(c, t, u, d):
    sch.control_loop(c, (200, 215, 1520, 730), t, 1.0 + u, pos=True)
@shot(69, 'S', title='3 · CU VACUUM · ȘI SENZOR DE POZIȚIE')
def s69(c, t, u, d):
    with clip(c, ST_S):
        V, inf = one(c, ST_S, 'cans_ext', vz((0.615, 0.50, 0.86), (CSI['conn'][0] + 0.06, CSI['conn'][1] + 0.10, 0.56), fa(u, 0, 0.4)))
        label2(c, pt(V, inf, 'conn'), 'CONECTOR ȘI CABLAJ, LÂNGĂ CARCASA FIERBINTE', -160, -210, fa(u, 0.42, 0.52), RED, 24)
    lists(c, u, 'DEZAVANTAJE', ['CIRCUITUL DE VACUUM RĂMÂNE, CU PUNCTELE LUI SLABE', 'O COMPONENTĂ ELECTRICĂ ÎN PLUS'], False)
@shot(70, 'S', flags=('VALORI ILUSTRATIVE',))
def s70(c, t, u, d):
    x = cyc(t, 0.9)
    with clip(c, ST_S):
        V, inf = can(c, ST_S, 's', x, t, slow((0.60, 0.53, 0.80), u), fl=x)
        pr = pt(V, inf, 'rod'); pe = pt(V, inf, 'eye'); label2(c, (0.36 * pr[0] + 0.64 * pe[0], 0.36 * pr[1] + 0.64 * pe[1]), 'TIJA SE REGLEAZĂ DIN PIULIȚE', -330, -170, fa(u, 0.3, 0.4), YEL, 24)
    sch.tester(c, (PAN[0], PAN[1], PAN[2], 400), t, x, fa(u, 0.2, 0.32), lines=['CAPĂT 1: VALOARE PRESCRISĂ', 'CAPĂT 2: VALOARE PRESCRISĂ'])
    status(c, PAN[0], 770, PAN[2], 'POMPĂ DE VACUUM + TESTER DE DIAGNOZĂ', '', YEL, fa(u, 0.5, 0.6), 28)
@shot(71, 'S')
def s71(c, t, u, d):
    with clip(c, ST_S): one(c, ST_S, 'ae_ext', slow(AEV, u))
    facts(c, PAN, [('FĂRĂ VACUUM', '', GREEN), ('FĂRĂ FURTUNURI', '', GREEN), ('COMANDAT DIRECT DE CALCULATORUL MOTORULUI', '')], u, t0=0.3, dt=0.2, icon='ok', size=30)
@shot(72, 'S')
def s72(c, t, u, d):
    with clip(c, ST_S):
        V, inf = aep(c, ST_S, cyc(t, 1.0), slow(AEV, u)); P = inf['pts']
        L = [('motor', 'MOTOR ELECTRIC', -230, 270, YEL), ('worm', 'ȘURUB FĂRĂ SFÂRȘIT', 190, 250, WHITE), ('wwheel', 'ROȚI DINȚATE', 230, -230, WHITE), ('magnet', 'SENZOR DE POZIȚIE FĂRĂ CONTACT', -330, -250, GREEN), ('pcb', 'PLACĂ ELECTRONICĂ', -260, 130, GREEN)]
        for i, (k, s, dx, dy, colr) in enumerate(L): label2(c, V.P(*P[k][:2]), s, dx, dy, fa(u, 0.10 + 0.16 * i, 0.18 + 0.16 * i), colr, 24)
    facts(c, PAN, [('MOTOR ELECTRIC', ''), ('REDUCTOR', 'șurub fără sfârșit și roți dințate'), ('SENZOR DE POZIȚIE', 'fără contact', GREEN), ('PLACĂ ELECTRONICĂ', '', GREEN)], u, t0=0.10, dt=0.17, icon='n', size=26)
@shot(73, 'S', flags=('DESEN SCHEMATIC ÎN DREAPTA',))
def s73(c, t, u, d):
    with clip(c, ST_S): aep(c, ST_S, cyc(t, 1.3), slow(AEV, u))
    sch.box(c, 1555, 400, 560, 130, 'CALCULATORUL MOTORULUI', 1.0, color=YEL, size=28); sch.box(c, 1555, 800, 560, 130, 'ACTUATORUL ELECTRONIC', 1.0, color=GREEN, size=28)
    k1 = fa(u, 0.12, 0.22); k2 = fa(u, 0.42, 0.52)
    sch.pulse_line(c, [(1440, 470), (1440, 730)], t, YEL, k1, 5); text(c, 'POZIȚIA CERUTĂ', 1420, 610, 'b', 22, YEL, k1, 'r', shadow=False)
    sch.pulse_line(c, [(1670, 730), (1670, 470)], t, GREEN, k2, 5); text(c, 'POZIȚIA REALĂ', 1690, 596, 'b', 22, GREEN, k2, shadow=False); text(c, 'DIAGNOZĂ', 1690, 626, 'b', 22, GREEN, k2, shadow=False)
@shot(74, 'S', title='4 · ELECTRONIC')
def s74(c, t, u, d):
    x = cyc(t, 1.6)
    with clip(c, ST_S): aep(c, ST_S, x, slow(AEV, u))
    lists(c, u, 'AVANTAJE', ['RĂSPUNS RAPID, CHIAR DE LA TURAȚII JOASE', 'POZIȚIONARE PRECISĂ, ÎN ORICE REGIM', 'EMISII MAI REDUSE', 'NU DEPINDE DE CIRCUITUL DE VACUUM'], True)
@shot(75, 'S', flags=('STARE SIMULATĂ',), title='4 · ELECTRONIC')
def s75(c, t, u, d):
    with clip(c, ST_S):
        V, inf = one(c, ST_S, 'ae_ext', slow(AEV, u)); p = pt(V, inf, 'conn'); k = fa(u, 0.55, 0.68)
        for i in range(9):
            ph = (t * 0.5 + rnd(i, 80)) % 1.0; xx = p[0] + (rnd(i, 81) - 0.5) * 130; yy = p[1] - 170 + ph * 190
            c.drawOval(skia.Rect.MakeXYWH(xx - 6, yy - 10, 12, 20), paint(BLUE, k * (1 - ph) * 0.9))
        ring(c, p, 70, t, k, RED); label2(c, p, 'UMEZEALĂ LA CONECTOR', 60, -230, k, RED, 24)
    lists(c, u, 'DEZAVANTAJE', ['CEL MAI SCUMP ȘI CEL MAI SENSIBIL', 'ELECTRONICĂ ȘI ROȚI DINȚATE DIN PLASTIC LÂNGĂ CARCASA FIERBINTE', 'VIBRAȚII ȘI UMEZEALĂ'], False)
@shot(76, 'S', flags=('STARE SIMULATĂ',))
def s76(c, t, u, d):
    k = fa(u, 0.22, 0.45); x = 0.5 + 0.5 * math.sin(t * 1.6) * (1 - 0.93 * k)
    with clip(c, ST_S):
        V, inf = aep(c, ST_S, x, slow(AEV, u)); P = inf['pts']
        ring(c, V.P(*P['worm'][:2]), 80, t, fa(u, 0.66, 0.78), RED); label2(c, V.P(*P['worm'][:2]), 'ANGRENAJUL CEDEAZĂ', 100, 230, fa(u, 0.7, 0.8), RED, 24)
        label2(c, V.P(*P['motor'][:2]), 'MOTOR ÎN SUPRASARCINĂ', -260, 270, fa(u, 0.46, 0.56), AMBER, 24)
    def f(r):
        V2, i2 = front(c, r, 0.45 + (x - 0.5) * 0.9, t, (0.52, 0.45, 0.60), n=30, spin=1.0); soot_front(c, V2, i2, 0.4 + 0.6 * k)
    inset(c, (PAN[0], PAN[1], PAN[2], 400), f, 1.0, title='GEOMETRIA BLOCATĂ DE DEPUNERI', border=RED)
    status(c, PAN[0], 760, PAN[2], 'CURENT ABSORBIT PREA MARE', 'motorul electric lucrează în suprasarcină', RED, fa(u, 0.5, 0.6), 30)
@shot(77, 'S', flags=('VALORI ILUSTRATIVE',))
def s77(c, t, u, d):
    x = cyc(t, 0.9)
    with clip(c, ST_S): aep(c, ST_S, x, slow(AEV, u))
    sch.tester(c, (PAN[0], PAN[1], PAN[2], 400), t, x, 1.0, lines=['CAPETE DE CURSĂ: ÎNVĂȚATE', 'PROGRAMARE: EFECTUATĂ'])
    status(c, PAN[0], 770, PAN[2], 'CALIBRAT PE BANC, CU TURBINA LUI', 'nu se mută de pe o turbină pe alta', YEL, fa(u, 0.1, 0.2), 28)
@shot(78, 'W')
def s78(c, t, u, d):
    act_tiles(c, t, u * 2.4, rowtiles(4, y=215, h=250), t0=0.02, dt=0.1); table4w(c, (48, 490, 1824, 456), u * 1.1)

# --- capitolul 8
@shot(79, 'W')
def s79(c, t, u, d):
    T = rowtiles(4, y=290, h=450)
    fns = [(lambda r: text_ext(c, r, (0.545, 0.60, 0.96)), 'TURBINA?'), (lambda r: front(c, r, cyc(t, 1.3), t, fit(r, BOX_FR, 1.05), n=40), 'GEOMETRIA BLOCATĂ?'),
           (lambda r: can(c, r, 's', cyc(t, 1.2), t, v=fit(r, BOX_CAN), fl=0.6), 'ACTUATORUL?'), (lambda r: vacp(c, r, t, (0.5, 0.535, 1.02), fl=0.6), 'CIRCUITUL DE COMANDĂ?')]
    for i, (fn, cap) in enumerate(fns): tile(c, T[i], fn, cap, fa(u, 0.22 + 0.17 * i, 0.30 + 0.17 * i))
@shot(80, 'W', flags=('STARE SIMULATĂ',))
def s80(c, t, u, d):
    def a_(r):
        V, inf = front(c, r, 0.5 + 0.14 * math.sin(t * 1.3), t, (0.52, 0.45, 0.66), n=30, spin=1.0); soot_front(c, V, inf, 1.0)
    tile(c, (48, 215, 580, 730), a_, 'ÎNAINTE: GEOMETRIE CU DEPUNERI', 1.0, RED)
    tile(c, (656, 215, 580, 730), lambda r: front(c, r, cyc(t, 1.3), t, (0.52, 0.45, 0.66), n=40, spin=2.5), 'DUPĂ: CURĂȚATĂ ȘI REGLATĂ', fa(u, 0.14, 0.24), GREEN)
    facts(c, (1268, 240, 604, 600), [('GEOMETRIA', 'demontată și curățată', GREEN), ('TURBINA', 'reglată pe bancul de debit', GREEN), ('ACTUATORUL', 'verificat, cu vacuum sau electronic', GREEN)], u, t0=0.12, dt=0.2, icon='ok', size=30)
@shot(81, 'W')
def s81(c, t, u, d):
    with clip(c, ST_W): V, inf = vacp(c, ST_W, t, VCV, fl=1.0)
    P = [(pt(V, inf, 'pump'), 'CIRCUITUL DE VACUUM', 20, -210), (V.P(*inf['h3'][30][:2]), 'FURTUNURILE', 80, -200), (pt(V, inf, 'ev'), 'ELECTROVALVA', -160, -250), (pt(V, inf, 'ev_con'), 'CONECTORII', 150, 200)]
    for i, (p, s, dx, dy) in enumerate(P):
        al = fa(u, 0.12 + 0.11 * i, 0.19 + 0.11 * i); label2(c, p, s, dx, dy, al, GREEN, 24, BW)
        c.drawCircle(p[0], p[1], 20, paint(GREEN, al)); c.drawLine(p[0] - 9, p[1], p[0] - 2, p[1] + 8, paint((10, 13, 18), al, 5)); c.drawLine(p[0] - 2, p[1] + 8, p[0] + 10, p[1] - 8, paint((10, 13, 18), al, 5))
    text(c, 'ȘI SURSA DEPUNERILOR DE FUNINGINE ȘI DE ULEI', 960, 904, 'anton', 44, YEL, fa(u, 0.56, 0.66), 'c')
@shot(82, 'F', title='')
def s82(c, t, u, d):
    end_card2(c, t / 3.0)

# ------------------------------------------------------------------ cadrul complet
def title_of(i):
    sh = SH[i + 1]; return sh['title'] if sh['title'] is not None else ROWS[i]['scr']
def content(c, j, tt):
    sh = SH[j + 1]; r = ROWS[j]
    c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 100, FW, 956)); sh['f'](c, tt, clamp(tt / r['d']), r['d']); c.restore()
    if sh['mode'] == 'S': title_col(c, title_of(j))
    elif sh['mode'] == 'W': title_wide(c, title_of(j))
def frame(c, T):
    i = max(k for k in range(len(ROWS)) if START[k] <= T + 1e-6); t = T - START[i]; r = ROWS[i]; last = i == len(ROWS) - 1
    background2(c)
    k = clamp(t / XF) if i > 0 else 1.0
    if k < 1.0:
        content(c, i - 1, ROWS[i - 1]['d'] + t)
        c.saveLayerAlpha(skia.Rect.MakeLTRB(0, 96, FW, 960), int(255 * ease(k))); background2(c); content(c, i, t); c.restore()
    else: content(c, i, t)
    ch = SC.CAP[r['ch']]; chrome2(c, ('%d / 8 · %s' % (r['ch'], ch['titlu'].upper())) if r['ch'] else 'TURBO DOCTOR EXPLICĂ', min(1.0, T / TB), CHST, flags=SH[i + 1]['flags'], wm=not last)
    first = (i == 0) or ROWS[i - 1]['ch'] != r['ch']
    if first and r['ch'] > 0 and t < 2.5:                               # cartonul de capitol: continutul este estompat, banda este opaca
        a = fa(t, 0.0, 0.3) * (1 - fa(t, 2.0, 2.5)); c.drawRect(skia.Rect.MakeLTRB(0, 96, FW, 960), paint((8, 10, 14), 0.72 * a))
        rrect(c, 0, 410, FW, 230, 0, (10, 13, 18), a); c.drawRect(skia.Rect.MakeXYWH(0, 410, FW, 3), paint((52, 60, 74), a)); c.drawRect(skia.Rect.MakeXYWH(0, 637, FW, 3), paint((52, 60, 74), a))
        c.drawRect(skia.Rect.MakeXYWH(0, 410, 14, 230), paint(YEL, a))
        text(c, 'CAPITOLUL %d' % r['ch'], 80, 500, 'anton', 64, YEL, a)
        s_ = ch['titlu'].upper(); sz = min(56.0, 56.0 * 1760.0 / max(1.0, font('anton', 56).measureText(s_))); text(c, s_, 80, 580, 'anton', sz, WHITE, a)
    if not (last and t > DUR[i] + 0.3):
        us = (t - LEAD) / DUR[i]
        if -0.02 <= us <= 1.03: subtitle2(c, r['say'], clamp(us, 0, 0.999))
    fb = max(1.0 - T / 0.5, (T - (TOTAL - 0.5)) / 0.5)                 # intrare din negru si iesire in negru
    if fb > 0: c.drawRect(skia.Rect.MakeWH(FW, FH), paint((0, 0, 0), clamp(fb)))

def render_still(i, u, out):
    arr = np.zeros((H, W, 4), np.uint8); s = skia.Surface(arr); c = s.getCanvas(); c.scale(SCALE, SCALE)
    frame(c, START[i] + u * ROWS[i]['d']); s.flushAndSubmit()
    skia.Image.fromarray(arr).save(out, skia.kPNG)
def render_seg(a, b, out):
    f0 = int(round(START[a] * FPS)); f1 = int(round((START[b] + ROWS[b]['d']) * FPS)) if b < len(ROWS) - 1 else int(round(TOTAL * FPS))
    tmp = out.replace('.mp4', '.part.mp4')
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', os.environ.get('PRESET', 'veryfast'), '-crf', os.environ.get('CRF', '24'), '-pix_fmt', 'yuv420p', '-g', '60', tmp], stdin=subprocess.PIPE)
    arr = np.zeros((H, W, 4), np.uint8); s = skia.Surface(arr); c = s.getCanvas()
    for f in range(f0, f1):
        c.save(); c.scale(SCALE, SCALE); frame(c, f / FPS); c.restore(); s.flushAndSubmit(); p.stdin.write(arr.tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out); print('SEG', a + 1, b + 1, f1 - f0, flush=True)
def audio(out):
    import soundfile as sf
    sr = None; buf = None
    for i in range(len(ROWS)):
        x, r_ = sf.read(os.path.join(HERE, 'vo', VO, 'r%02d.wav' % (i + 1)), dtype='float32')
        if buf is None: sr = r_; buf = np.zeros(int((TOTAL + 0.5) * sr), np.float32)
        o = int((START[i] + LEAD) * sr); buf[o:o + len(x)] += x[:max(0, len(buf) - o)]
    sf.write(out, buf, sr)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'still': render_still(int(a[1]) - 1, float(a[2]), a[3])
    elif a[0] == 'seg': render_seg(int(a[1]) - 1, int(a[2]) - 1, a[3])
    elif a[0] == 'audio': audio(a[1])
    elif a[0] == 'info': print(round(TOTAL, 1), [round(s, 1) for s in START])
