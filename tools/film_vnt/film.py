# -*- coding: utf-8 -*-
"""Filmul "Turbina cu geometrie variabila": cadrele (82 de randuri din script.py) si randarea pe segmente.
  python3 film.py still <rand> <u> <out.png>
  python3 film.py seg <rand_a> <rand_b> <out.mp4>
  python3 film.py audio <out.wav>"""
import os, sys, json, math, subprocess
import numpy as np, skia
from eng import *
import sch
import script as SC

ROWS = []
for ci, ch in enumerate(SC.CAP):
    for r in ch['rows']: ROWS.append(dict(ch=ci, say=r[0], img=r[1], scr=r[2]))
DUR = json.load(open(os.path.join(HERE, 'vo', 'durs.json')))
GAP = 0.45; LEAD = 0.15; XF = 0.45
START = []; _t = 0.0
for i, r in enumerate(ROWS):
    START.append(_t); r['d'] = DUR[i] + GAP + (2.4 if i == len(ROWS) - 1 else 0.0); _t += r['d']
TOTAL = _t
CHST = [START[[r['ch'] for r in ROWS].index(ci)] / TOTAL for ci in range(len(SC.CAP))]
ST = STAGE
TOP = (0.0, 330.0, 1080.0, 760.0); BOT = (40.0, 1100.0, 1000.0, 390.0)
TI = json.load(open(os.path.join(TL, 'info.json'))); AN = {k: (v[0] / 2160.0, v[1] / 2160.0) for k, v in TI['anch'].items()}
def tp(x, y): return (x / 2160.0, y / 2160.0)

# ------------------------------------------------------------------ plansele
def have(n): return os.path.exists(os.path.join(PL, n + '.png'))
def pn(prefix, i, n):
    for k in sorted(range(n), key=lambda j: abs(j - i)):
        if have('%s%d' % (prefix, k)): return '%s%d' % (prefix, k)
    raise RuntimeError('nu exista ' + prefix)
def VW(rect, name, v):
    im = plate(name); return View(rect, im.width(), im.height(), v)
def seq(c, rect, prefix, x, n, v, a=1.0):
    x = clamp(x, 0, n - 1); i0 = int(math.floor(x)); f = x - i0
    na = pn(prefix, i0, n); V = VW(rect, na, v); V.draw(c, plate(na), a)
    if f > 0.03 and i0 + 1 < n:
        nb = pn(prefix, i0 + 1, n)
        if nb != na: V.draw(c, plate(nb), a * f)
    return V
def one(c, rect, name, v, a=1.0):
    V = VW(rect, name, v); V.draw(c, plate(name), a); return V
def wheel(c, V, prefix, t, speed=1.0, a=1.0, rev=False):
    if not have(prefix + '0'): return
    i = int(t * speed * 15.0) % 6
    if rev: i = 5 - i
    V.draw(c, plate(pn(prefix, i, 6)), a)
def P3(inf, x, y, z):
    return (inf['o'][0] + inf['ex'][0] * x + inf['ey'][0] * y + inf['ez'][0] * z, inf['o'][1] + inf['ex'][1] * x + inf['ey'][1] * y + inf['ez'][1] * z)
def pts(V, inf, *names): return [V.P(*inf['pts'][n][:2]) for n in names]
def pt(V, inf, n): return V.P(*inf['pts'][n][:2])
def inset(c, rect, fn, a=1.0, title=None, round_=26):
    if a <= 0: return
    x, y, w, h = rect
    c.saveLayerAlpha(skia.Rect.MakeXYWH(x - 6, y - 6, w + 12, h + 12), int(255 * clamp(a)))
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), round_, round_)
    c.save(); c.clipRRect(rr, True); c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), paint((20, 26, 35)))
    fn(rect); c.restore(); c.drawRRect(rr, paint(YEL, 1.0, 3))
    if title:
        w2 = font('b', 20).measureText(title) + 24; rrect(c, x + 12, y + 12, w2, 34, 8, (10, 13, 18), 0.9); text(c, title, x + 24, y + 37, 'b', 20, YEL, shadow=False)
    c.restore()

# ------------------------------------------------------------------ vederea din fata (melcul)
FV = (0.50, 0.50, 0.96)
def front_gas(c, V, inf, t, n=70, speed=1.0, swirl=0.8, color=ORANGE, a=1.0, crowd=0.0, width=5.0):
    if a <= 0: return
    inl = [p[:2] for p in inf['inl']][::-1]; vol = [p[:2] for p in inf['vol']]; cx, cy = inf['pts']['c'][:2]
    path = inl + vol[1:]; L = poly_len(path); Li = poly_len(inl)[-1]
    sg = 1.0 if ((vol[0][0] - cx) * (vol[4][1] - cy) - (vol[0][1] - cy) * (vol[4][0] - cx)) > 0 else -1.0
    Lin = 0.20; p_ = paint(color, 1.0, width, blend=skia.BlendMode.kPlus)
    def pos(i, s, sl):
        if s <= sl:
            x, y, ang = poly_at(path, L, max(0.0, s)); j = (rnd(i, 2) - 0.5) * 0.030
            return x - math.sin(ang) * j, y + math.cos(ang) * j
        q = clamp((s - sl) / Lin); x, y, _ = poly_at(path, L, sl)
        dx, dy = x - cx, y - cy; r0 = math.hypot(dx, dy); a0 = math.atan2(dy, dx)
        r = lerp(r0, 0.085, q ** 0.85); aa = a0 + sg * swirl * q * 1.5
        return cx + r * math.cos(aa), cy + r * math.sin(aa)
    for i in range(n):
        sl = Li + (0.04 + 0.94 * rnd(i, 1)) * (L[-1] - Li); tot = sl + Lin
        v = 0.30 * speed * (0.8 + 0.4 * rnd(i, 4))
        s = (t * v + rnd(i, 3) * tot) % tot
        if s > sl: s = sl + (s - sl)  # in interior viteza creste odata cu inchiderea paletelor (prin swirl)
        x1, y1 = pos(i, s, sl); x0, y0 = pos(i, s - 0.022 * (0.6 + speed * 0.5), sl)
        al = a * min(1.0, s / 0.05) * min(1.0, (tot - s) / 0.05) * (0.55 + 0.45 * rnd(i, 5))
        p_.setAlphaf(clamp(al)); A = V.P(x0, y0); B = V.P(x1, y1); c.drawLine(A[0], A[1], B[0], B[1], p_)
    if crowd > 0:
        Lq = poly_len(inl); pc = paint(RED, 1.0, width + 1, blend=skia.BlendMode.kPlus)
        for i in range(int(90 * crowd)):
            s = (0.35 + 0.65 * ((t * 0.05 + rnd(i, 11)) % 1.0)) * Lq[-1]; x, y, ang = poly_at(inl, Lq, s)
            j = (rnd(i, 12) - 0.5) * 0.085; jx = math.sin(t * 9 + i) * 0.004
            A = V.P(x - math.sin(ang) * j + jx, y + math.cos(ang) * j); pc.setAlphaf(0.75 * crowd)
            c.drawLine(A[0] - 7, A[1], A[0] + 7, A[1], pc)
def front(c, rect, kind, t, v=FV, spin=1.0, gas=1.0, gspeed=1.0, a=1.0, crowd=0.0, color=ORANGE, n=70):
    """kind: 'fixS', 'fixL' sau starea paletelor (0 = inchis ... 8 = deschis)."""
    if isinstance(kind, str):
        name = 'front_' + kind; V = one(c, rect, name, v, a); sw = 0.9 if kind == 'fixS' else 0.5
    else:
        V = seq(c, rect, 'front_vnt', kind, 9, v, a); name = pn('front_vnt', int(round(clamp(kind, 0, 8))), 9); sw = lerp(1.25, 0.35, clamp(kind / 8.0))
    wheel(c, V, 'front_wheel', t, spin, a)
    if gas > 0: front_gas(c, V, pinfo(name), t, n=int(n * gas), speed=gspeed, swirl=sw, color=color, a=a, crowd=crowd)
    return V, pinfo(name)
def soot_front(c, V, inf, amt, seed=0):
    if amt <= 0: return
    for i in range(46):
        th = rnd(i, seed) * 6.283; rr = 24.0 + rnd(i, seed + 1) * 12.0
        p = V.P(*P3(inf, inf['xc'], rr * math.cos(th), rr * math.sin(th))); s = (10 + 26 * rnd(i, seed + 2)) * V.k * 1.5
        c.drawOval(skia.Rect.MakeXYWH(p[0] - s, p[1] - s * 0.7, 2 * s, 1.4 * s), sch.blur_paint((24, 18, 14), 0.62 * amt, s * 0.35))

# ------------------------------------------------------------------ sectiunea cu wastegate
WV = (0.50, 0.50, 1.0)
def wgp(c, rect, x, t, v=WV, gas=1.0, blue=0.0, a=1.0, spin=1.0, grey=False):
    V = seq(c, rect, 'wg_', x, 7, v, a); inf = pinfo(pn('wg_', 0, 7)); wheel(c, V, 'wg_wheel', t, spin, a)
    op = clamp(x / 6.0)
    if gas > 0:
        thru = gas * (1.0 - 0.45 * op)
        flow(c, pts(V, inf, 'vol_top', 'noz_t', 'wh_t', 'ex_t', 'out_t'), t, n=int(16 * thru), speed=240 * V.k * 1.5, color=ORANGE, a=a, jit=9 * V.k, seed=1)
        flow(c, pts(V, inf, 'vol_bot', 'noz_b', 'wh_b', 'ex_b', 'out_m'), t, n=int(16 * thru), speed=240 * V.k * 1.5, color=ORANGE, a=a, jit=9 * V.k, seed=2)
        if op > 0.08:
            flow(c, pts(V, inf, 'vol_bot', 'port0', 'port1', 'ch1', 'ch2', 'out_b'), t, n=int(26 * gas * op), speed=300 * V.k * 1.5, color=(150, 156, 166) if grey else YEL, a=a, jit=7 * V.k, seed=3)
    if blue > 0:
        flow(c, pts(V, inf, 'hose_top', 'nipple', 'can_in'), t, n=int(14 * blue), speed=200 * V.k * 1.5, color=BLUE, a=a, jit=3 * V.k, seed=4, fade_end=0.1)
    return V, inf

# ------------------------------------------------------------------ capsulele si actuatorul electronic
CV_ = (0.50, 0.52, 1.0)
def can(c, rect, kind, x, t, v=CV_, fl=1.0, a=1.0):
    pre = 'can%s_' % kind; V = seq(c, rect, pre, x, 7, v, a); inf = pinfo(pn(pre, 0, 7))
    if fl > 0:
        P = pts(V, inf, 'hose_end', 'hose', 'nipple', 'cap_ch')
        if kind == 'p': flow(c, P, t, n=int(16 * fl), speed=230 * V.k * 1.4, color=BLUE, a=a, jit=4 * V.k, seed=5, fade_end=0.1)
        else: flow(c, P[::-1], t, n=int(16 * fl), speed=230 * V.k * 1.4, color=VAC, a=a, jit=4 * V.k, seed=6, fade_end=0.1)
    return V, inf
AV_ = (0.50, 0.50, 1.0)
def ae(c, rect, x, t, v=AV_, a=1.0):
    V = seq(c, rect, 'ae_', x, 7, v, a); return V, pinfo(pn('ae_', 0, 7))
def vacp(c, rect, t, v=(0.5, 0.5, 1.0), fl=1.0, a=1.0):
    V = one(c, rect, 'vac', v, a); inf = pinfo('vac')
    if fl > 0:
        for k, h in enumerate(('h3', 'h2', 'h1')):
            P = [V.P(p[0], p[1]) for p in inf[h]][::-1]
            flow(c, P, t, n=int(12 * fl), speed=170, color=VAC, a=a, jit=3, seed=20 + k, fade_end=0.1)
    return V, inf
MV_ = (0.50, 0.52, 1.0)
def mech(c, rect, pre, x, v=MV_, a=1.0):
    V = seq(c, rect, pre, x, 9, v, a); return V, pinfo(pn(pre, 0, 9))

# ------------------------------------------------------------------ turbina aprobata (sectiune + exterior)
TVF = (0.49, 0.475, 0.92)
def timg(n): return img(os.path.join(TL, n + '.png'))
def turbo(c, rect, t, v=TVF, spin=1.0, B=False, oil=0.0, a=1.0, gas=0.0, air=0.0, oilp=0.0):
    V = View(rect, 2160, 2160, v); V.draw(c, timg('T1_A'), a)
    def crop(name, box_, sc):
        im = timg(name); V.draw(c, im, a, dst_n=(box_[0] / sc / 2160.0, box_[1] / sc / 2160.0, box_[2] / sc / 2160.0, box_[3] / sc / 2160.0))
    C = TI['crops']
    if B or v[2] < 0.7: crop('T2_B' if B else 'T2_A', C['T2'], 2.0)
    if v[2] < 0.42: crop('T3_B' if B else 'T3_A', C['T3'], 4.0)
    if oil > 0:
        if v[2] < 0.7: V.draw(c, timg('oilB_T2_rgb' if B else 'oilA_T2_rgb'), a * oil * 0.95, dst_n=tuple(q / 2.0 / 2160.0 for q in C['T2']), tint=AMBER)
        else: V.draw(c, timg('oilB_T1_rgb' if B else 'oilA_T1_rgb'), a * oil * 0.95, tint=AMBER)
    if spin > 0:
        crop('LC_%02d' % (int(t * spin * 15) % 10), C['LC'], 2.0); crop('LT_%02d' % (int(t * spin * 15) % 6), C['LT'], 2.0)
    sp = 260 * V.k * 2.0
    if gas > 0:
        flow(c, [V.P(*tp(*p)) for p in [(1532, 647), (1481, 797), (1490, 930), (1600, 1010), (1905, 995)]], t, n=int(18 * gas), speed=sp, color=ORANGE, a=a, jit=10 * V.k * 2, seed=31)
        flow(c, [V.P(*tp(*p)) for p in [(1507, 1368), (1476, 1281), (1490, 1140), (1600, 1050), (1905, 1020)]], t, n=int(18 * gas), speed=sp, color=ORANGE, a=a, jit=10 * V.k * 2, seed=32)
    if air > 0:
        flow(c, [V.P(*tp(*p)) for p in [(253, 1128), (560, 1105), (680, 1040), (767, 809), (748, 712)]], t, n=int(18 * air), speed=sp, color=BLUE, a=a, jit=10 * V.k * 2, seed=33)
        flow(c, [V.P(*tp(*p)) for p in [(253, 1150), (560, 1128), (690, 1195), (735, 1400), (703, 1508)]], t, n=int(18 * air), speed=sp, color=BLUE, a=a, jit=10 * V.k * 2, seed=34)
    if oilp > 0:
        for k, key in enumerate(('oil_in', 'gal_c', 'gal_t')):
            P = [V.P(p[0] / 2160.0, p[1] / 2160.0) for p in TI['paths'][key]]
            flow(c, P, t, n=int(10 * oilp), speed=sp * 0.45, color=AMBER, a=a, jit=2 * V.k * 2, seed=40 + k, width=6, fade_end=0.1)
    return V
XVF = (0.555, 0.57, 0.86)
def text_ext(c, rect, v=XVF, a=1.0):
    V = View(rect, 2160, 2160, v); V.draw(c, timg('T1_front'), a); return V
def trans(c, rect, kind, t, v=(0.5, 0.5, 0.62), oil=1.0, a=1.0, spin=1.0):
    V = View(rect, 2592, 2592, v)
    def rot(name, deg, al=1.0):
        im = timg(name); cx, cy = V.P(0.5, 0.5); c.save(); c.rotate(deg, cx, cy); V.draw(c, im, a * al); c.restore()
    rot('tr%s_shaft' % kind, t * 300.0 * spin); V.draw(c, timg('tr%s_static' % kind), a)
    if kind in ('A', 'B'):
        V.draw(c, timg('tr%s_oil_feed' % kind), a * oil, tint=AMBER); V.draw(c, timg('tr%s_oil_outer' % kind), a * oil, tint=AMBER)
    else: V.draw(c, timg('trP_oil_outer'), a * oil, tint=AMBER)
    if kind == 'A': rot('trA_bush', t * 95.0 * spin)
    cx, cy = V.P(0.5, 0.5)
    if kind in ('A', 'B'):
        c.save(); c.rotate(t * 95.0 * spin if kind == 'A' else 0.0, cx, cy); V.draw(c, timg('tr%s_oil_holes' % kind), a * oil, tint=AMBER); c.restore()
    V.draw(c, timg('tr%s_oil_inner' % kind), a * oil, tint=(255, 205, 70))
    return V
_mot = {}
def motor(c, rect, t, a=1.0):
    i = int(t * 30) % 72 + 1; p = os.path.join(HERE, 'out', 'motor', 'm%03d.png' % i)
    if p not in _mot: _mot[p] = skia.Image.open(p)
    im = _mot[p]; x, y, w, h = rect; sw, sh = 480.0, 540.0; k = min(w / sw, h / sh)
    pp = skia.Paint(AntiAlias=True); pp.setAlphaf(clamp(a))
    dst = skia.Rect.MakeXYWH(x + w / 2 - sw * k / 2, y + h / 2 - sh * k / 2, sw * k, sh * k)
    c.drawImageRect(im, skia.Rect.MakeXYWH(30, 160, sw, sh), dst, SAMP, pp); return dst

# ------------------------------------------------------------------ cadrele
SH = {}
def shot(n, flags=(), title=None):
    def deco(f): SH[n] = dict(f=f, flags=flags, title=title); return f
    return deco
def zv(v0, v1, u): return vlerp(v0, v1, u)
def slow(v, u, k=0.06): return (v[0], v[1], v[2] * (1.0 - k * u))
def fa(u, a_, b_): return ease(seg(u, a_, b_))
def chips(c, items, u, y=1400, cols=None):
    n = len(items); w = 1000.0 / n
    for i, s in enumerate(items):
        al = fa(u, 0.12 + 0.25 * i, 0.22 + 0.25 * i); x = 40 + w * i
        rrect(c, x + 8, y, w - 16, 76, 14, (cols[i] if cols else RED), 0.92 * al)
        ls = wrap(s, 'b', 25, w - 36)
        for j, l in enumerate(ls): text(c, l, x + w / 2, y + 47 + (j - (len(ls) - 1) / 2) * 28, 'b', 25, WHITE, al, 'c', shadow=False)
def tile(c, rect, fn, cap, a=1.0):
    inset(c, rect, fn, a)
    if a > 0:
        x, y, w, h = rect; rrect(c, x, y + h - 54, w, 54, 0, (10, 13, 18), 0.85 * a); text(c, cap, x + w / 2, y + h - 18, 'b', 23, WHITE, a, 'c', shadow=False)
GRID = [(40, 350, 490, 540), (550, 350, 490, 540), (40, 920, 490, 540), (550, 920, 490, 540)]
ROW4 = [(30 + 258 * i, 380, 246, 330) for i in range(4)]
def t_simple(t): return lambda r: front(c_, r, 'fixS', t, v=(0.5, 0.47, 1.05), gas=0.6, n=40)
c_ = None
def four_turbos(c, t, u, tiles=GRID, a=1.0, t0=0.05, dt=0.2):
    fns = [(lambda r: front(c, r, 'fixS', t, v=(0.5, 0.47, 1.0), n=36), 'TURBINA SIMPLĂ'),
           (lambda r: wgp(c, r, 3.0, t, v=(0.62, 0.50, 0.85)), 'CU WASTEGATE'),
           (lambda r: front(c, r, 4 + 4 * math.sin(t * 1.3), t, v=(0.5, 0.47, 1.0), n=36), 'GEOMETRIE VARIABILĂ'),
           (lambda r: one(c, r, 'ae_ext', (0.5, 0.5, 1.0)), 'ACTUATOR ELECTRONIC')]
    for i, (fn, cap) in enumerate(fns): tile(c, tiles[i], fn, cap, a * fa(u, t0 + dt * i, t0 + dt * i + 0.12))
def four_act(c, t, u, tiles=ROW4, a=1.0, t0=0.05, dt=0.15, hi=-1):
    x = 3 + 3 * math.sin(t * 1.4)
    fns = [(lambda r: can(c, r, 'p', x, t, v=(0.55, 0.5, 0.62), fl=0), '1 · PRESIUNE'), (lambda r: can(c, r, 'v', x, t, v=(0.55, 0.5, 0.62), fl=0), '2 · VACUUM'),
           (lambda r: one(c, r, 'cans_ext', (0.5, 0.5, 0.66)), '3 · CU SENZOR'), (lambda r: one(c, r, 'ae_ext', (0.5, 0.5, 0.8)), '4 · ELECTRONIC')]
    for i, (fn, cap) in enumerate(fns): tile(c, tiles[i], fn, cap, a * fa(u, t0 + dt * i, t0 + dt * i + 0.1))

# --- capitolul 0
@shot(1)
def s1(c, t, u, d):
    V = text_ext(c, ST, slow(XVF, u, 0.10))
    ring(c, V.P(0.80, 0.33), 150 * V.k * 2.2, t, fa(u, 0.10, 0.2) * (1 - fa(u, 0.42, 0.5)), RED)
    ring(c, V.P(0.60, 0.42), 110 * V.k * 2.2, t, fa(u, 0.42, 0.52) * (1 - fa(u, 0.72, 0.8)), RED)
    sch.engine_lamp(c, 880, 480, 70, fa(u, 0.70, 0.8), on=(int(t * 3) % 2 == 0) or u > 0.9)
@shot(2, title='')
def s2(c, t, u, d):
    k = fa(u, 0.74, 0.86)
    four_turbos(c, t, u / 0.75, a=1.0 - 0.75 * k, dt=0.2)
    if k > 0:
        rrect(c, 0, 700, 1080, 420, 0, (8, 10, 14), 0.88 * k)
        text(c, 'TURBINA CU', 540, 830, 'anton', 104, WHITE, k, 'c'); text(c, 'GEOMETRIE VARIABILĂ', 540, 950, 'anton', 104, YEL, k, 'c')
        text(c, 'de la turbina simplă la actuatorul electronic', 540, 1040, 'sb', 36, WHITE, k, 'c')

# --- capitolul 1
@shot(3)
def s3(c, t, u, d):
    r = motor(c, (40, 350, 1000, 1000), t)
    for i in range(4):
        x = r.left() + r.width() * (0.36 + 0.125 * i)
        flow(c, [(x - 60, r.top() - 10), (x - 20, r.top() + r.height() * 0.16), (x, r.top() + r.height() * 0.42)], t, n=8, speed=260, color=BLUE, seed=60 + i, jit=8)
    v = 0.25 + 0.6 * fa(u, 0.15, 0.9); sch.panel(c, (300, 1370, 480, 110))
    text(c, 'AER ÎN CILINDRI', 325, 1412, 'b', 22, GREY, shadow=False); rrect(c, 325, 1432, 430, 22, 11, (40, 50, 62)); rrect(c, 325, 1432, 430 * v, 22, 11, BLUE)
def motor_turbo(c, t, u, oil=0.0):
    r = motor(c, (10, 420, 600, 700), t); V = text_ext(c, (560, 520, 520, 520), (0.56, 0.57, 0.80))
    A = (r.left() + r.width() * 0.80, r.top() + r.height() * 0.30); B = V.P(0.80, 0.40); Cc = V.P(0.42, 0.42)
    a1 = fa(u, 0.08, 0.2); a2 = fa(u, 0.3, 0.42)
    P1 = [A, (A[0] + 90, A[1] - 140), (B[0] - 40, B[1] - 200), B]; flow(c, P1, t, n=22, speed=330, color=ORANGE, a=a1, jit=9, seed=71)
    P2 = [Cc, (Cc[0] - 60, Cc[1] + 330), (r.left() + r.width() * 0.62, r.top() + r.height() + 60), (r.left() + r.width() * 0.50, r.top() + r.height() * 0.42)]
    flow(c, P2, t, n=22, speed=330, color=BLUE, a=a2, jit=9, seed=72)
    if oil > 0:
        P3_ = [(r.left() + r.width() * 0.55, r.top() + r.height() * 0.86), (700, 1160), V.P(0.57, 0.30)]; flow(c, P3_, t, n=14, speed=200, color=AMBER, a=oil, jit=4, seed=73, width=6)
    return a1, a2
@shot(4)
def s4(c, t, u, d):
    a1, a2 = motor_turbo(c, t, u)
    text(c, 'GAZE DE EVACUARE', 790, 420, 'b', 26, ORANGE, a1, 'c'); text(c, 'AER COMPRIMAT', 620, 1260, 'b', 26, BLUE, a2, 'c')
@shot(5)
def s5(c, t, u, d):
    V = turbo(c, ST, t, zv(TVF, (0.70, 0.46, 0.50), fa(u, 0.0, 0.35)), gas=fa(u, 0.2, 0.4))
    label(c, V.P(*AN['turb_wheel']), 'ROATA TURBINEI', -110, -330, fa(u, 0.35, 0.45), ORANGE)
@shot(6)
def s6(c, t, u, d):
    V = turbo(c, ST, t, zv((0.70, 0.46, 0.50), (0.30, 0.47, 0.50), fa(u, 0.0, 0.3)), gas=1 - fa(u, 0, 0.3), air=fa(u, 0.2, 0.4))
    label(c, V.P(*AN['comp_wheel']), 'ROATA COMPRESORULUI', 80, -330, fa(u, 0.3, 0.4), BLUE)
    k = fa(u, 0.6, 0.72); sch.box(c, 260, 1390, 300, 84, 'INTERCOOLER', k, color=BLUE); sch.box(c, 790, 1390, 300, 84, 'MOTOR', k)
    if k > 0: sch.pulse_line(c, [(410, 1390), (640, 1390)], t, BLUE, k)
@shot(7)
def s7(c, t, u, d):
    V = turbo(c, ST, t, zv((0.30, 0.47, 0.50), TVF, fa(u, 0.0, 0.2)), air=0.5, gas=0.5)
    label(c, V.P(*AN['turb_housing']), 'CARCASA DE EVACUARE', 20, -210, fa(u, 0.2, 0.3), ORANGE)
    label(c, V.P(*AN['chra']), 'CARCASA CENTRALĂ', -60, 330, fa(u, 0.45, 0.55), AMBER)
    label(c, V.P(*AN['comp_housing']), 'CARCASA COMPRESORULUI', -20, 250, fa(u, 0.68, 0.78), BLUE)
@shot(8)
def s8(c, t, u, d):
    motor_turbo(c, t, u * 3, oil=fa(u, 0.3, 0.45))
    for i, (s, col_) in enumerate((('GAZE', ORANGE), ('AER', BLUE), ('ULEI', AMBER))):
        al = fa(u, 0.1 + 0.2 * i, 0.2 + 0.2 * i); rrect(c, 130 + 290 * i, 1330, 240, 80, 14, col_, al); text(c, s, 250 + 290 * i, 1388, 'anton', 46, (12, 14, 18), al, 'c', shadow=False)

# --- capitolul 2
@shot(9)
def s9(c, t, u, d):
    turbo(c, (0, 330, 1080, 800), t, slow((0.49, 0.475, 0.80), u), spin=1.6)
    v = fa(u, 0.1, 0.8)
    sch.gauge(c, 290, 1320, 150, 0.2 + 0.5 * v, 'MOTOR', '%d rot/min' % (round((800 + 3200 * v) / 100) * 100))
    sch.gauge(c, 790, 1320, 150, 0.15 + 0.8 * v, 'TURBINĂ', '%d.000 rot/min' % round(20 + 280 * v), redzone=1.1)
@shot(10)
def s10(c, t, u, d):
    V = turbo(c, ST, t, zv((0.524, 0.44, 0.52), (0.524, 0.48, 0.30), fa(u, 0.45, 0.8)), oil=fa(u, 0.1, 0.4), oilp=fa(u, 0.05, 0.2))
    label(c, V.P(*AN['oil_in']), 'INTRAREA ULEIULUI', 90, -30, fa(u, 0.1, 0.2) * (1 - fa(u, 0.45, 0.55)), AMBER)
    label(c, V.P(*AN['outer_t']), 'PELICULA DE ULEI', 60, -220, fa(u, 0.8, 0.9), AMBER)
@shot(11)
def s11(c, t, u, d):
    k = fa(u, 0.42, 0.55)
    if k < 1:
        V = turbo(c, ST, t, slow((0.524, 0.49, 0.30), u), oil=1.0, a=1.0)
        label(c, V.P(*AN['bush_t']), 'BUCȘĂ FLOTANTĂ', 40, -230, fa(u, 0.1, 0.2) * (1 - k), AMBER); label(c, V.P(*AN['bush_c']), 'BUCȘĂ FLOTANTĂ', -40, 250, fa(u, 0.2, 0.3) * (1 - k), AMBER)
    if k > 0:
        c.saveLayerAlpha(skia.Rect.MakeXYWH(*ST), int(255 * k)); c.drawRect(skia.Rect.MakeXYWH(*ST), paint((13, 17, 24)))
        V = trans(c, ST, 'A', t, slow((0.5, 0.47, 0.50), u)); c.restore()
        label(c, V.P(0.585, 0.415), 'PELICULA EXTERIOARĂ', 120, -230, fa(u, 0.6, 0.7), AMBER); label(c, V.P(0.448, 0.448), 'PELICULA INTERIOARĂ', -120, -330, fa(u, 0.72, 0.82), YEL)
        text(c, 'BUCȘA SE ROTEȘTE MAI ÎNCET DECÂT AXUL', 540, 1440, 'b', 28, WHITE, fa(u, 0.8, 0.9), 'c')
@shot(12)
def s12(c, t, u, d):
    k = fa(u, 0.42, 0.55)
    if k < 1:
        V = turbo(c, ST, t, slow((0.524, 0.49, 0.30), u), B=True, oil=1.0)
        label(c, V.P(*AN['sf_mid']), 'LAGĂR FIX · O SINGURĂ PIESĂ', -150, -260, fa(u, 0.1, 0.2) * (1 - k), AMBER); label(c, V.P(*AN['pin']), 'ȘTIFT DE BLOCARE', 60, 220, fa(u, 0.25, 0.35) * (1 - k), YEL)
    if k > 0:
        c.saveLayerAlpha(skia.Rect.MakeXYWH(*ST), int(255 * k)); c.drawRect(skia.Rect.MakeXYWH(*ST), paint((13, 17, 24)))
        V = trans(c, ST, 'B', t, slow((0.5, 0.50, 0.50), u)); c.restore()
        label(c, V.P(0.5, 0.64), 'ȘTIFTUL ÎL ȚINE PE LOC', 110, 130, fa(u, 0.6, 0.7), YEL); label(c, V.P(0.448, 0.448), 'PELICULA DE LÂNGĂ AX', -120, -330, fa(u, 0.72, 0.82), AMBER)
@shot(13)
def s13(c, t, u, d):
    turbo(c, ST, t, zv((0.524, 0.49, 0.36), (0.524, 0.49, 0.56), u), B=True, oil=1.0)
@shot(14)
def s14(c, t, u, d):
    V = turbo(c, ST, t, zv((0.524, 0.49, 0.56), (0.47, 0.48, 0.40), fa(u, 0, 0.3)), oil=1.0)
    label(c, V.P(*AN['thrust']), 'LAGĂR AXIAL', -60, -280, fa(u, 0.15, 0.25), AMBER)
    label(c, V.P(*AN['ring_c']), 'SEGMENT', -90, 260, fa(u, 0.6, 0.7), YEL); label(c, V.P(*AN['ring_t']), 'SEGMENT', 60, 280, fa(u, 0.68, 0.78), YEL)
@shot(15)
def s15(c, t, u, d):
    V = turbo(c, ST, t, zv((0.47, 0.48, 0.40), TVF, fa(u, 0, 0.35)), gas=fa(u, 0.4, 0.6))
    ring(c, V.P(0.72, 0.47), 330 * V.k * 2.0, t, fa(u, 0.45, 0.6), YEL)

# --- capitolul 3
@shot(16, flags=('DESEN SCHEMATIC',))
def s16(c, t, u, d):
    text(c, '1905', 540, 640, 'anton', 260, YEL, fa(u, 0.0, 0.1), 'c')
    k = fa(u, 0.25, 0.4); y = 980
    sch.box(c, 200, y, 260, 150, 'MOTOR', k, size=30); sch.box(c, 560, y - 130, 260, 110, 'TURBINĂ', k, color=ORANGE, size=28); sch.box(c, 560, y + 130, 260, 110, 'COMPRESOR', k, color=BLUE, size=28)
    if k > 0:
        sch.pulse_line(c, [(330, y - 40), (430, y - 130)], t, ORANGE, k); sch.pulse_line(c, [(430, y + 130), (330, y + 40)], t, BLUE, k)
        c.drawLine(560, y - 75, 560, y + 75, paint(GREY, k, 10)); text(c, 'AX COMUN', 590, y + 10, 'b', 22, GREY, k, shadow=False)
        sch.pulse_line(c, [(690, y - 130), (930, y - 130)], t, (150, 156, 166), k); text(c, 'EVACUARE', 820, y - 150, 'b', 20, GREY, k, 'c', shadow=False)
        sch.pulse_line(c, [(930, y + 130), (690, y + 130)], t, BLUE, k); text(c, 'AER', 820, y + 170, 'b', 20, GREY, k, 'c', shadow=False)
    text(c, 'ALFRED BÜCHI · BREVETUL SUPRAALIMENTĂRII CU GAZE DE EVACUARE', 540, 1340, 'b', 24, WHITE, fa(u, 0.5, 0.6), 'c')
@shot(17)
def s17(c, t, u, d):
    V, inf = front(c, ST, 'fixS', t, slow(FV, u), gas=0.0, spin=0.6)
    label(c, V.P(*inf['vol'][20][:2]), 'MELCUL', 70, -90, fa(u, 0.2, 0.3)); label(c, pt(V, inf, 'c'), 'ROATA TURBINEI', -150, -330, fa(u, 0.4, 0.5), ORANGE)
    label(c, pt(V, inf, 'inlet'), 'INTRAREA GAZELOR', 80, 90, fa(u, 0.6, 0.7), ORANGE)
@shot(18)
def s18(c, t, u, d):
    front(c, ST, 'fixS', t, slow(FV, u), gas=fa(u, 0.05, 0.3), spin=1.0)
def mini_graph(c, curves, u, a=1.0, **kw): sch.graph(c, (40, 1150, 470, 340), curves, reveal=u, a=a, mini=True, **kw)
@shot(19, flags=('VALORI ILUSTRATIVE',))
def s19(c, t, u, d):
    front(c, ST, 'fixS', t, (0.5, 0.56, 0.96), gas=1.0, gspeed=1.7, spin=1.8); mini_graph(c, ['stramt'], fa(u, 0.25, 0.9) * 0.55, fa(u, 0.15, 0.25))
@shot(20, flags=('STARE SIMULATĂ',))
def s20(c, t, u, d):
    front(c, ST, 'fixS', t, (0.5, 0.56, 0.96), gas=1.3, gspeed=2.2, spin=2.6, crowd=fa(u, 0.1, 0.4))
    v = 0.6 + 0.4 * fa(u, 0.2, 0.7); sch.gauge(c, 850, 1320, 150, v, 'TURBINĂ', 'SUPRATURARE' if v > 0.84 else '', red=v > 0.84)
    V = VW(ST, 'front_fixS', (0.5, 0.56, 0.96)); label(c, pt(V, pinfo('front_fixS'), 'inlet'), 'CONTRAPRESIUNE', 60, -120, fa(u, 0.3, 0.4), RED)
@shot(21, flags=('VALORI ILUSTRATIVE',))
def s21(c, t, u, d):
    front(c, ST, 'fixL', t, (0.5, 0.56, 0.96), gas=0.8, gspeed=0.55, spin=0.5); mini_graph(c, ['larg'], fa(u, 0.25, 0.9), fa(u, 0.15, 0.25))
@shot(22, flags=('DESEN SCHEMATIC · VALORI ILUSTRATIVE',))
def s22(c, t, u, d):
    sch.graph(c, (40, 420, 1000, 900), ['stramt', 'larg'], reveal=fa(u, 0.05, 0.6), limit=True)
@shot(23, flags=('DESEN SCHEMATIC',))
def s23(c, t, u, d):
    sch.gauge(c, 290, 800, 200, 0.55 + 0.01 * math.sin(t * 3), 'MOTOR STAȚIONAR', 'TURAȚIE CONSTANTĂ', redzone=1.1)
    k = fa(u, 0.3, 0.4); sch.gauge(c, 790, 800, 200, 0.45 + 0.33 * math.sin(t * 1.9) * k, 'MAȘINĂ', 'URCĂ ȘI COBOARĂ', a=k, redzone=1.1)
    text(c, 'GENERATOARE · NAVE', 290, 1080, 'b', 26, GREY, 1, 'c'); text(c, 'ACCELERAȚII · DEPĂȘIRI · RAMPE', 790, 1080, 'b', 26, GREY, k, 'c')

# --- capitolul 4
WZ = (0.74, 0.50, 0.56)
@shot(24)
def s24(c, t, u, d):
    V, inf = wgp(c, ST, 0, t, zv(WV, (0.62, 0.50, 0.80), fa(u, 0, 0.5)), gas=0.7)
    ring(c, pt(V, inf, 'port1'), 70 * V.k * 1.5, t, fa(u, 0.35, 0.5))
    label(c, pt(V, inf, 'ch1'), 'CANAL DE OCOLIRE', -40, 220, fa(u, 0.45, 0.55))
@shot(25)
def s25(c, t, u, d):
    V, inf = wgp(c, ST, 0, t, zv((0.62, 0.50, 0.80), WZ, fa(u, 0, 0.3)), gas=0.7)
    label(c, pt(V, inf, 'flap'), 'CLAPETA', -200, 150, fa(u, 0.3, 0.4)); label(c, pt(V, inf, 'lever'), 'BRAȚUL CLAPETEI', -60, 190, fa(u, 0.45, 0.55), WHITE)
    label(c, pt(V, inf, 'ch2'), 'CANAL DE OCOLIRE', 20, -330, fa(u, 0.6, 0.7))
@shot(26)
def s26(c, t, u, d):
    V, inf = wgp(c, ST, 0, t, zv(WZ, (0.40, 0.56, 0.84), fa(u, 0, 0.3)), gas=0.5, blue=fa(u, 0.55, 0.7))
    label(c, pt(V, inf, 'can'), 'CAPSULĂ', -40, 190, fa(u, 0.25, 0.35)); label(c, pt(V, inf, 'rod'), 'TIJĂ', 30, 170, fa(u, 0.38, 0.48), WHITE)
    label(c, V.P(0.02, 0.50), 'DE LA COMPRESOR', 60, -60, fa(u, 0.6, 0.7), BLUE)
@shot(27)
def s27(c, t, u, d):
    V, inf = wgp(c, ST, 0, t, zv((0.40, 0.56, 0.84), (0.62, 0.50, 0.80), fa(u, 0, 0.3)), gas=1.0, blue=0.3)
    label(c, pt(V, inf, 'flap'), 'CLAPETA ÎNCHISĂ', -230, 170, fa(u, 0.3, 0.4))
@shot(28, flags=('VALORI ILUSTRATIVE',))
def s28(c, t, u, d):
    x = 6 * fa(u, 0.2, 0.6); V, inf = wgp(c, (0, 330, 1080, 900), x, t, (0.50, 0.50, 1.0), gas=1.2, blue=1.0, spin=1.5)
    label(c, pt(V, inf, 'flap'), 'CLAPETA SE DESCHIDE', -260, -170, fa(u, 0.5, 0.6))
    sch.graph(c, (560, 1160, 480, 330), ['wg'], reveal=fa(u, 0.1, 0.9), mini=True, limit=True)
@shot(29, flags=('DESEN SCHEMATIC · VALORI ILUSTRATIVE',))
def s29(c, t, u, d):
    sch.graph(c, (40, 420, 1000, 900), ['stramt', 'larg', 'wg'], reveal=fa(u, 0.05, 0.6), limit=True, dim=('stramt', 'larg'))
@shot(30)
def s30(c, t, u, d):
    V, inf = wgp(c, ST, 6, t, slow((0.66, 0.50, 0.72), u), gas=1.2, grey=True, spin=1.5)
    label(c, pt(V, inf, 'out_b'), 'ENERGIE NEFOLOSITĂ', -330, 200, fa(u, 0.3, 0.4), GREY)
@shot(31, flags=('DESEN SCHEMATIC · VALORI ILUSTRATIVE',))
def s31(c, t, u, d):
    sch.graph(c, (40, 420, 1000, 900), ['wg'], limit=True, mark_low=fa(u, 0.15, 0.35))
@shot(32)
def s32(c, t, u, d):
    wgp(c, (0, 330, 1080, 800), 2 + 2 * math.sin(t * 1.2), t, (0.5, 0.52, 1.36), gas=0.9, blue=0.6)
    chips(c, ['MOTOARE PE BENZINĂ', 'DIESELURI MICI'], u, y=1250, cols=[(40, 52, 68), (40, 52, 68)])

# --- capitolul 5
@shot(33)
def s33(c, t, u, d):
    k = fa(u, 0.3, 0.6)
    if k < 1: wgp(c, ST, 0, t, (0.62, 0.50, 0.80), gas=0.6, a=1 - k)
    if k > 0:
        V, inf = front(c, ST, 4, t, FV, gas=0.8, a=k); ring(c, pt(V, inf, 'c'), 235 * V.k * 1.5, t, fa(u, 0.65, 0.8))
@shot(34)
def s34(c, t, u, d):
    x = 4 - 4 * math.cos(t * 1.1); front(c, (0, 330, 1080, 860), x, t, (0.5, 0.47, 1.26), gas=1.0, gspeed=lerp(1.7, 0.8, x / 8))
    al = 1 - x / 8.0
    tile(c, (60, 1160, 440, 330), lambda r: one(c, r, 'front_fixS', (0.5, 0.47, 1.0)), 'CA UN MELC STRÂMT', 0.35 + 0.65 * al)
    tile(c, (580, 1160, 440, 330), lambda r: one(c, r, 'front_fixL', (0.5, 0.47, 1.0)), 'CA UN MELC LARG', 0.35 + 0.65 * (1 - al))
@shot(35, flags=('DESEN SCHEMATIC',))
def s35(c, t, u, d):
    sch.hose_analogy(c, (40, 420, 1000, 900), t, u)
@shot(36)
def s36(c, t, u, d):
    V, inf = front(c, ST, 3, t, zv(FV, (0.52, 0.42, 0.52), fa(u, 0, 0.4)), gas=0.4)
    p = V.P(*P3(inf, inf['xc'], 28.6 * math.cos(1.2), 28.6 * math.sin(1.2)))
    ring(c, p, 44 * V.k * 1.5, t, fa(u, 0.5, 0.6)); label(c, p, 'PALETĂ MOBILĂ', 110, -150, fa(u, 0.55, 0.65))
@shot(37, flags=('VALORI ILUSTRATIVE',))
def s37(c, t, u, d):
    front(c, ST, 2 - 2 * fa(u, 0, 0.25), t, (0.5, 0.56, 0.96), gas=0.8, gspeed=1.9, spin=1.9); mini_graph(c, ['vnt'], fa(u, 0.2, 0.9) * 0.45, fa(u, 0.1, 0.2))
@shot(38, flags=('VALORI ILUSTRATIVE',))
def s38(c, t, u, d):
    front(c, ST, 8 * fa(u, 0.05, 0.45), t, (0.5, 0.56, 0.96), gas=1.4, gspeed=1.2, spin=2.0); mini_graph(c, ['vnt'], 0.45 + 0.55 * fa(u, 0.1, 0.8), 1.0, limit=True)
@shot(39)
def s39(c, t, u, d):
    tile(c, (40, 500, 490, 600), lambda r: front(c, r, 6, t, (0.5, 0.47, 1.0), n=40), 'GEOMETRIE VARIABILĂ')
    def w(r):
        V, inf = wgp(c, r, 0, t, (0.66, 0.50, 0.70), gas=0.6); a_ = fa(u, 0.35, 0.5); p0 = pt(V, inf, 'port0'); p1 = pt(V, inf, 'out_b')
        c.drawLine(p0[0] - 30, p0[1] + 50, p0[0] - 30 + (p1[0] - p0[0] + 60) * a_, p0[1] + 50 + (p1[1] - p0[1] - 100) * a_, paint(RED, a_, 12))
    tile(c, (550, 500, 490, 600), w, 'CANAL DE OCOLIRE')
    text(c, 'TOATE GAZELE TREC PRIN ROATĂ', 540, 1240, 'anton', 50, YEL, fa(u, 0.5, 0.6), 'c')
@shot(40, flags=('DESEN SCHEMATIC · VALORI ILUSTRATIVE',))
def s40(c, t, u, d):
    sch.graph(c, (40, 420, 1000, 900), ['larg', 'stramt', 'wg', 'vnt'], reveal=fa(u, 0.05, 0.55), limit=True, dim=('larg', 'stramt'))
@shot(41, flags=('DESEN SCHEMATIC',))
def s41(c, t, u, d):
    sch.timeline(c, (40, 420, 1000, 900), u * 1.25)
@shot(42, flags=('DESEN SCHEMATIC',))
def s42(c, t, u, d):
    tile(c, (290, 360, 500, 480), lambda r: front(c, r, 1 + math.sin(t * 1.3), t, (0.5, 0.47, 1.0), n=40, gspeed=1.6), 'PALETE ÎNCHISE')
    k1 = fa(u, 0.2, 0.32); k2 = fa(u, 0.55, 0.67)
    sch.box(c, 270, 1120, 420, 190, 'EGR', k1, color=ORANGE, size=44, sub='presiune mai mare înainte de turbină'); sch.box(c, 810, 1120, 420, 190, 'FILTRU DE\nPARTICULE', k2, color=ORANGE, size=34, sub='gaze mai calde la regenerare')
    if k1 > 0: sch.pulse_line(c, [(440, 840), (270, 1020)], t, ORANGE, k1)
    if k2 > 0: sch.pulse_line(c, [(640, 840), (810, 1020)], t, ORANGE, k2)

# --- capitolul 6
@shot(43)
def s43(c, t, u, d):
    V = one(c, ST, 'mx', slow((0.5, 0.5, 0.98), u)); inf = pinfo('mx')
    label(c, pt(V, inf, 'ring'), 'INEL PORT-PALETE', 40, -150, fa(u, 0.15, 0.25)); label(c, pt(V, inf, 'vane2'), 'PALETE', 30, 200, fa(u, 0.3, 0.4), ORANGE)
    label(c, pt(V, inf, 'arm'), 'PÂRGHII', -160, -190, fa(u, 0.5, 0.6), WHITE); label(c, pt(V, inf, 'unison'), 'INEL DE COMANDĂ', -60, 230, fa(u, 0.65, 0.75), WHITE)
@shot(44)
def s44(c, t, u, d):
    V, inf = mech(c, ST, 'mb_', 4, slow(MV_, u))
    label(c, pt(V, inf, 'arm'), 'PÂRGHIE', 150, -80, fa(u, 0.2, 0.3)); label(c, pt(V, inf, 'unison'), 'INEL DE COMANDĂ', -200, 150, fa(u, 0.5, 0.6), WHITE)
@shot(45)
def s45(c, t, u, d):
    x = 4 - 4 * math.cos(t * 1.25); V, inf = mech(c, (0, 330, 1080, 860), 'mb_', x, (0.5, 0.48, 1.26))
    inset(c, (350, 1140, 380, 350), lambda r: front(c, r, x, t, (0.5, 0.45, 0.80), n=40), title='DIN FAȚĂ')
@shot(46)
def s46(c, t, u, d):
    x = 4 - 4 * math.cos(t * 1.25); V, inf = mech(c, ST, 'mb_', x, zv(MV_, (0.60, 0.70, 0.62), fa(u, 0, 0.3)))
    label(c, pt(V, inf, 'crank'), 'PÂRGHIA DE COMANDĂ', -330, -60, fa(u, 0.3, 0.4)); label(c, pt(V, inf, 'lever_end'), 'AICI SE PRINDE TIJA', -60, -230, fa(u, 0.55, 0.65), WHITE)
@shot(47)
def s47(c, t, u, d):
    V, inf = mech(c, ST, 'mb_', 4 * (1 - fa(u, 0.05, 0.35)), zv((0.60, 0.70, 0.62), (0.63, 0.80, 0.46), fa(u, 0, 0.3)))
    ring(c, pt(V, inf, 'stop'), 60 * V.k * 1.5, t, fa(u, 0.35, 0.45)); label(c, pt(V, inf, 'stop'), 'ȘURUBUL DE DEBIT MINIM', -380, -200, fa(u, 0.4, 0.5))
    inset(c, (60, 1150, 360, 340), lambda r: front(c, r, 0, t, (0.5, 0.45, 0.80), n=40, gspeed=1.8), fa(u, 0.5, 0.6), title='DESCHIDEREA MINIMĂ')
@shot(48, flags=('DESEN SCHEMATIC',))
def s48(c, t, u, d):
    sch.control_loop(c, (40, 400, 1000, 1040), t, u * 1.3)
@shot(49, flags=('DESEN SCHEMATIC · VALORI ILUSTRATIVE',))
def s49(c, t, u, d):
    req = 0.70; mea = req + 0.24 * math.sin(t * 1.15) * (1 - 0.3 * u); x = clamp(4 + (mea - req) * 22, 0, 8)
    front(c, (0, 330, 1080, 760), x, t, (0.5, 0.47, 1.42), gas=1.0)
    sch.panel(c, BOT)
    for i, (s, v, col_) in enumerate((('PRESIUNE CERUTĂ', req, WHITE), ('PRESIUNE MĂSURATĂ', mea, GREEN if abs(mea - req) < 0.05 else YEL))):
        y = 1170 + 110 * i; text(c, s, 80, y, 'b', 26, col_, shadow=False); rrect(c, 80, y + 18, 760, 30, 15, (40, 50, 62)); rrect(c, 80, y + 18, 760 * v, 30, 15, col_)
    s = 'SUB CERERE → PALETELE SE ÎNCHID' if mea < req - 0.03 else ('PESTE CERERE → PALETELE SE DESCHID' if mea > req + 0.03 else 'PRESIUNEA ESTE CEA CERUTĂ')
    text(c, s, 540, 1440, 'anton', 40, YEL, 1, 'c', shadow=False)
@shot(50, flags=('DESEN SCHEMATIC',))
def s50(c, t, u, d):
    sch.box(c, 540, 1240, 520, 150, 'CALCULATORUL MOTORULUI', 1.0, color=YEL, size=30, sub='corectează presiunea cerută')
    k1 = fa(u, 0.3, 0.42); k2 = fa(u, 0.55, 0.67)
    pa = skia.Path(); pa.moveTo(90, 900); pa.lineTo(270, 560); pa.lineTo(340, 690); pa.lineTo(400, 610); pa.lineTo(520, 900); pa.close()
    c.drawPath(pa, paint((50, 62, 80), k1)); c.drawPath(pa, paint(GREY, k1, 4)); text(c, 'ALTITUDINE', 300, 960, 'b', 30, WHITE, k1, 'c'); text(c, 'aer mai rar', 300, 1000, 'sb', 24, GREY, k1, 'c')
    rrect(c, 760, 560, 44, 280, 22, (50, 62, 80), k2); rrect(c, 760, 560, 44, 280, 22, GREY, k2, 4); c.drawCircle(782, 870, 46, paint(RED, k2))
    hh = 120 + 90 * math.sin(t * 1.2); rrect(c, 771, 840 - hh, 22, hh, 11, RED, k2); text(c, 'TEMPERATURA AERULUI', 782, 960, 'b', 30, WHITE, k2, 'c')
    if k1 > 0: sch.pulse_line(c, [(300, 1030), (420, 1160)], t, YEL, k1)
    if k2 > 0: sch.pulse_line(c, [(782, 990), (660, 1160)], t, YEL, k2)
@shot(51, flags=('STARE SIMULATĂ',))
def s51(c, t, u, d):
    k = fa(u, 0.1, 0.6); x = 4 - (4 - 2.6 * k) * math.cos(t * 1.25) * 1.0
    V, inf = front(c, ST, x, t, slow(FV, u), gas=0.7); soot_front(c, V, inf, k)
    chips(c, ['FĂRĂ UNGERE', 'FUNINGINE', 'CALAMINĂ'], u, cols=[(60, 44, 30)] * 3)
@shot(52, flags=('STARE SIMULATĂ',))
def s52(c, t, u, d):
    k = fa(u, 0.48, 0.58)
    if k < 1:
        V, inf = front(c, (0, 330, 1080, 860), 8, t, (0.5, 0.47, 1.26), gas=0.6, gspeed=0.6, spin=0.5, a=1 - k); soot_front(c, V, inf, 1 - k)
        sch.gauge(c, 290, 1320, 150, 0.22, 'PRESIUNE', 'PREA MICĂ', red=True, a=1 - k); text(c, 'BLOCAT PE DESCHIS', 760, 1300, 'anton', 44, WHITE, 1 - k, 'c'); text(c, 'MAȘINA NU TRAGE', 760, 1360, 'b', 28, GREY, 1 - k, 'c')
    if k > 0:
        V, inf = front(c, (0, 330, 1080, 860), 0, t, (0.5, 0.47, 1.26), gas=1.2, gspeed=2.3, spin=2.8, a=k); soot_front(c, V, inf, k, seed=9)
        sch.gauge(c, 290, 1320, 150, 0.7 + 0.28 * fa(u, 0.6, 0.85), 'TURBINĂ', 'SUPRATURARE', red=True, a=k); text(c, 'BLOCAT PE ÎNCHIS', 700, 1290, 'anton', 44, WHITE, k, 'c')
        sch.engine_lamp(c, 700, 1400, 50, k * fa(u, 0.8, 0.88))
@shot(53)
def s53(c, t, u, d):
    k = fa(u, 0.42, 0.55)
    if k < 1: V = text_ext(c, ST, slow(XVF, u), a=1 - k); ring(c, V.P(0.60, 0.42), 120 * V.k * 2.2, t, fa(u, 0.1, 0.2) * (1 - k))
    if k > 0: four_act(c, t, (u - 0.5) / 0.4, tiles=GRID)

# --- capitolul 7
def can_top(c, kind, x, t, fl=1.0, v=(0.52, 0.52, 0.8)): return can(c, (0, 330, 1080, 720), kind, x, t, v, fl)
def lists(c, u, title, items, plus): sch.bullets(c, (40, 1060, 1000, 430), title, items, u, plus=plus)
@shot(54)
def s54(c, t, u, d):
    V, inf = wgp(c, ST, 2 + 2 * math.sin(t * 1.3), t, zv(WV, (0.36, 0.60, 0.74), fa(u, 0, 0.45)), gas=0.6, blue=1.0)
    ring(c, pt(V, inf, 'can'), 170 * V.k * 1.5, t, fa(u, 0.3, 0.45))
@shot(55)
def s55(c, t, u, d):
    x = 6 * fa(u, 0.3, 0.7); V, inf = can(c, ST, 'p', x, t, slow((0.5, 0.52, 0.92), u), fl=fa(u, 0.1, 0.3))
    label(c, pt(V, inf, 'dia'), 'MEMBRANĂ', -150, -220, fa(u, 0.15, 0.25)); label(c, pt(V, inf, 'spring_p'), 'ARC', 60, -250, fa(u, 0.3, 0.4), WHITE)
    label(c, pt(V, inf, 'rod'), 'TIJA IESE', 20, 230, fa(u, 0.6, 0.7)); label(c, pt(V, inf, 'hose'), 'PRESIUNE', -20, 170, fa(u, 0.1, 0.2), BLUE)
@shot(56, flags=('DESEN SCHEMATIC',))
def s56(c, t, u, d):
    duty = 0.5 + 0.35 * math.sin(t * 1.1); V, inf = can_top(c, 'p', 3 + 3 * math.sin(t * 1.1), t, fl=0.4 + 0.6 * duty)
    p = pt(V, inf, 'hose'); k = fa(u, 0.1, 0.25); sch.box(c, p[0] - 20, p[1] + 10, 250, 96, 'ELECTROVALVĂ', k, color=GREEN, size=24)
    sch.box(c, 240, 1300, 380, 130, 'CALCULATORUL\nMOTORULUI', fa(u, 0.3, 0.42), color=YEL, size=26); sch.signal(c, (500, 1180, 520, 150), t, duty, fa(u, 0.4, 0.5))
    if u > 0.42: sch.pulse_line(c, [(240, 1235), (p[0] - 20, p[1] + 60)], t, GREEN, fa(u, 0.42, 0.5))
@shot(57, title='1 · PE PRESIUNE («PE ÎMPINS»)')
def s57(c, t, u, d):
    can_top(c, 'p', 3 + 3 * math.sin(t * 1.3), t); lists(c, u, 'AVANTAJE', ['SIMPLU', 'IEFTIN', 'REZISTENT'], True)
@shot(58, title='1 · PE PRESIUNE («PE ÎMPINS»)')
def s58(c, t, u, d):
    can_top(c, 'p', 3 + 3 * math.sin(t * 1.3), t); lists(c, u, 'DEZAVANTAJE', ['ARE NEVOIE DE PRESIUNE ÎN ADMISIE', 'REGLAJ GROSIER', 'CALCULATORUL NU ȘTIE POZIȚIA'], False)
@shot(59)
def s59(c, t, u, d):
    V, inf = can(c, ST, 'v', 3 + 3 * math.sin(t * 1.2), t, slow((0.52, 0.52, 0.8), u), fl=1.0)
    inset(c, (60, 360, 330, 330), lambda r: text_ext(c, r, (0.56, 0.57, 0.84)), fa(u, 0.1, 0.25), title='PE TURBINĂ')
@shot(60)
def s60(c, t, u, d):
    x = 6 * fa(u, 0.25, 0.65); V, inf = can(c, ST, 'v', x, t, (0.5, 0.60, 0.95), fl=fa(u, 0.1, 0.3))
    label(c, pt(V, inf, 'hose'), 'VACUUM', -20, 170, fa(u, 0.1, 0.2), VAC); label(c, pt(V, inf, 'dia'), 'MEMBRANA ESTE TRASĂ', -330, -160, fa(u, 0.3, 0.4))
    label(c, pt(V, inf, 'rod'), 'TIJA INTRĂ', 20, 220, fa(u, 0.55, 0.65))
    inset(c, (690, 360, 340, 340), lambda r: front(c, r, 8 - 8 * x / 6.0, t, (0.5, 0.45, 0.80), n=40), fa(u, 0.3, 0.4), title='PALETELE SE ÎNCHID')
@shot(61)
def s61(c, t, u, d):
    V, inf = vacp(c, (0, 330, 1080, 860), t, slow((0.5, 0.5, 0.94), u), fl=fa(u, 0.1, 0.3))
    label(c, pt(V, inf, 'pump'), 'POMPĂ DE VACUUM', 20, -190, fa(u, 0.08, 0.18), VAC); label(c, pt(V, inf, 'res'), 'REZERVOR', -40, 170, fa(u, 0.25, 0.35), WHITE)
    label(c, pt(V, inf, 'ev'), 'ELECTROVALVĂ', -60, -250, fa(u, 0.45, 0.55), GREEN); label(c, pt(V, inf, 'can'), 'CAPSULĂ', -40, 200, fa(u, 0.65, 0.75))
    sch.signal(c, (280, 1250, 520, 150), t, 0.5 + 0.35 * math.sin(t * 1.1), fa(u, 0.5, 0.6))
@shot(62)
def s62(c, t, u, d):
    k = fa(u, 0.45, 0.6); x = 6 * (1 - k); can(c, (0, 330, 1080, 720), 'v', x, t, (0.52, 0.52, 0.8), fl=1 - k)
    inset(c, (60, 1070, 420, 420), lambda r: front(c, r, 8 - 8 * x / 6.0, t, (0.5, 0.45, 0.80), n=40, gspeed=lerp(1.8, 0.8, k)), title='PALETELE')
    text(c, 'VACUUM MAXIM' if k < 0.5 else 'FĂRĂ VACUUM', 770, 1220, 'anton', 50, VAC if k < 0.5 else GREY, 1, 'c'); text(c, 'PALETE ÎNCHISE' if k < 0.5 else 'PALETE DESCHISE', 770, 1290, 'anton', 50, WHITE, 1, 'c')
    text(c, 'presiune de jos' if k < 0.5 else 'poziția de avarie', 770, 1345, 'sb', 28, GREY, 1, 'c')
@shot(63, title='2 · PE VACUUM («VACUUMATIC»)')
def s63(c, t, u, d):
    can_top(c, 'v', 3 + 3 * math.sin(t * 1.3), t); lists(c, u, 'AVANTAJE', ['COMANDĂ ORICÂND, ȘI FĂRĂ PRESIUNE', 'SIMPLU', 'FORȚĂ MARE'], True)
@shot(64, flags=('STARE SIMULATĂ',), title='2 · PE VACUUM · PUNCTE SLABE')
def s64(c, t, u, d):
    V, inf = vacp(c, (0, 330, 1080, 860), t, (0.5, 0.5, 1.0), fl=0.5)
    P = [(V.P(*inf['h3'][30][:2]), 'FURTUNAȘ CRĂPAT', -60, -230), (pt(V, inf, 'pump'), 'POMPĂ SLABĂ', 20, 200), (pt(V, inf, 'can'), 'MEMBRANĂ SPARTĂ', -60, 210), (pt(V, inf, 'ev'), 'ELECTROVALVĂ ÎMBÂCSITĂ', -120, -260)]
    for i, (p, s, dx, dy) in enumerate(P):
        al = fa(u, 0.06 + 0.2 * i, 0.16 + 0.2 * i); ring(c, p, 46, t, al, RED); label(c, p, s, dx, dy, al, RED)
    text(c, 'SIMPTOMUL: MAȘINA NU MAI TRAGE', 540, 1340, 'anton', 46, WHITE, fa(u, 0.85, 0.93), 'c')
@shot(65, flags=('DESEN SCHEMATIC',))
def s65(c, t, u, d):
    sch.control_loop(c, (40, 400, 1000, 1040), t, 1.0 + u, pos='?')
@shot(66)
def s66(c, t, u, d):
    V = one(c, ST, 'cans_ext', slow((0.5, 0.5, 1.0), u)); inf = pinfo('cans_ext')
    label(c, pt(V, inf, 'conn'), 'MUFA SENZORULUI', -60, -220, fa(u, 0.3, 0.4), GREEN)
@shot(67, flags=('VALORI ILUSTRATIVE',))
def s67(c, t, u, d):
    x = 3 - 3 * math.cos(t * 1.2); V, inf = can(c, (0, 330, 1080, 800), 's', x, t, (0.52, 0.52, 0.8), fl=x / 6.0)
    label(c, pt(V, inf, 'sensor'), 'SENZOR DE POZIȚIE', -60, -250, fa(u, 0.1, 0.2), GREEN); label(c, pt(V, inf, 'magnet'), 'URMĂREȘTE TIJA', -80, 230, fa(u, 0.3, 0.4), WHITE)
    sch.panel(c, (140, 1210, 800, 250)); text(c, 'SEMNALUL SENZORULUI', 170, 1262, 'b', 24, GREY, shadow=False)
    v = x / 6.0; rrect(c, 170, 1290, 740, 34, 17, (40, 50, 62)); rrect(c, 170, 1290, 740 * (0.1 + 0.8 * v), 34, 17, GREEN)
    text(c, '%.1f V' % (0.5 + 4.0 * v), 910, 1420, 'anton', 70, GREEN, 1, 'r', shadow=False); text(c, 'POZIȚIA REALĂ → CALCULATOR', 170, 1410, 'b', 26, WHITE, shadow=False)
@shot(68, flags=('DESEN SCHEMATIC',))
def s68(c, t, u, d):
    sch.control_loop(c, (40, 400, 1000, 1040), t, 1.0 + u, pos=True)
@shot(69)
def s69(c, t, u, d):
    V = one(c, ST, 'cans_ext', zv((0.5, 0.5, 1.0), (0.42, 0.42, 0.62), fa(u, 0, 0.4))); inf = pinfo('cans_ext')
    label(c, pt(V, inf, 'conn'), 'MUFĂ ȘI CABLAJ, LÂNGĂ EVACUARE', -200, -230, fa(u, 0.35, 0.45), RED)
    chips(c, ['VACUUMUL RĂMÂNE', 'O PIESĂ ELECTRICĂ ÎN PLUS'], u, cols=[(120, 40, 34)] * 2)
@shot(70, flags=('VALORI ILUSTRATIVE',))
def s70(c, t, u, d):
    x = 3 - 3 * math.cos(t * 0.9); V, inf = can(c, (0, 330, 1080, 760), 's', x, t, (0.52, 0.52, 0.8), fl=x / 6.0)
    label(c, pt(V, inf, 'eye'), 'PIULIȚA DE REGLAJ', -330, -160, fa(u, 0.15, 0.25)); sch.tester(c, (190, 1120, 700, 370), t, x / 6.0, fa(u, 0.3, 0.42))
@shot(71)
def s71(c, t, u, d):
    V = one(c, ST, 'ae_ext', slow((0.5, 0.5, 1.0), u))
    inset(c, (60, 360, 330, 330), lambda r: text_ext(c, r, (0.56, 0.57, 0.84)), fa(u, 0.15, 0.3), title='PE TURBINĂ')
@shot(72)
def s72(c, t, u, d):
    V, inf = ae(c, ST, 3 - 3 * math.cos(t * 1.0), t, slow((0.5, 0.52, 0.80), u)); P = inf['pts']; L = [('motor', 'MOTOR ELECTRIC', -200, 300, YEL), ('worm', 'MELC', 170, 260, WHITE), ('wwheel', 'ROATĂ MELCATĂ', 200, -250, WHITE), ('sector', 'SECTOR DINȚAT', 20, -330, WHITE), ('magnet', 'SENZOR DE POZIȚIE', -300, -250, GREEN), ('pcb', 'PLACA ELECTRONICĂ', -200, 150, GREEN)]
    i = 0
    for k, s, dx, dy, col_ in L:
        if k in P: label(c, V.P(*P[k][:2]), s, dx, dy, fa(u, 0.08 + 0.14 * i, 0.16 + 0.14 * i), col_); i += 1
@shot(73, flags=('DESEN SCHEMATIC',))
def s73(c, t, u, d):
    ae(c, (0, 330, 1080, 720), 3 - 3 * math.cos(t * 1.3), t, (0.5, 0.5, 1.0))
    sch.box(c, 250, 1280, 400, 150, 'CALCULATORUL\nMOTORULUI', 1.0, color=YEL, size=28); sch.box(c, 830, 1280, 400, 150, 'ACTUATOR', 1.0, color=GREEN, size=28)
    k1 = fa(u, 0.15, 0.25); k2 = fa(u, 0.5, 0.6)
    sch.pulse_line(c, [(450, 1250), (630, 1250)], t, YEL, k1); text(c, 'COMANDĂ', 540, 1232, 'b', 20, YEL, k1, 'c', shadow=False)
    sch.pulse_line(c, [(630, 1320), (450, 1320)], t, GREEN, k2); text(c, 'POZIȚIE · DIAGNOZĂ', 540, 1358, 'b', 20, GREEN, k2, 'c', shadow=False)
    text(c, 'MAGISTRALA DE DATE', 540, 1440, 'b', 24, GREY, k1, 'c')
@shot(74, title='4 · ELECTRONIC')
def s74(c, t, u, d):
    x = 3 - 3 * math.cos(t * 1.6); ae(c, (0, 330, 1080, 720), x, t, (0.5, 0.5, 1.0))
    inset(c, (720, 350, 320, 320), lambda r: front(c, r, 8 - 8 * x / 6.0, t, (0.5, 0.45, 0.80), n=40), title='PALETELE')
    lists(c, u, 'AVANTAJE', ['RAPID', 'EXACT', 'FĂRĂ VACUUM, FĂRĂ FURTUNAȘE'], True)
@shot(75, flags=('STARE SIMULATĂ',), title='4 · ELECTRONIC')
def s75(c, t, u, d):
    V = one(c, (0, 330, 1080, 720), 'ae_ext', (0.5, 0.5, 1.0)); inf = pinfo('ae_ext'); P = inf['pts']
    p = V.P(*P['conn'][:2]) if 'conn' in P else V.P(0.3, 0.4); k = fa(u, 0.4, 0.55)
    for i in range(9):
        ph = (t * 0.5 + rnd(i, 80)) % 1.0; xx = p[0] + (rnd(i, 81) - 0.5) * 120; yy = p[1] - 150 + ph * 170
        c.drawOval(skia.Rect.MakeXYWH(xx - 6, yy - 10, 12, 20), paint(BLUE, k * (1 - ph) * 0.9))
    ring(c, p, 70, t, k, RED); label(c, p, 'APĂ LA MUFĂ', 90, -170, k, RED)
    lists(c, u, 'DEZAVANTAJE', ['SCUMP', 'SENSIBIL LA CĂLDURĂ ȘI VIBRAȚII', 'SENSIBIL LA APĂ'], False)
@shot(76, flags=('STARE SIMULATĂ',))
def s76(c, t, u, d):
    k = fa(u, 0.25, 0.5); x = 3 - 3 * math.cos(t * 1.6) * (1 - 0.92 * k); V, inf = ae(c, (0, 330, 1080, 800), x, t, (0.5, 0.5, 1.0)); P = inf['pts']
    def f(r):
        V2, i2 = front(c, r, 4 + (x - 3) * 1.3, t, (0.5, 0.45, 0.80), n=30); soot_front(c, V2, i2, 0.4 + 0.6 * k)
    inset(c, (60, 1110, 380, 380), f, title='GEOMETRIA ÎNCLEIATĂ')
    if 'worm' in P: ring(c, V.P(*P['worm'][:2]), 80, t, fa(u, 0.55, 0.7), RED); label(c, V.P(*P['worm'][:2]), 'ANGRENAJUL CEDEAZĂ', 60, -260, fa(u, 0.6, 0.72), RED)
    text(c, 'MOTORUL TRAGE', 760, 1270, 'anton', 46, WHITE, fa(u, 0.3, 0.4), 'c'); text(c, 'DE O GEOMETRIE BLOCATĂ', 760, 1330, 'anton', 46, RED, fa(u, 0.3, 0.4), 'c')
@shot(77, flags=('VALORI ILUSTRATIVE',))
def s77(c, t, u, d):
    x = 3 - 3 * math.cos(t * 0.9); ae(c, (0, 330, 1080, 720), x, t, (0.5, 0.5, 1.0))
    sch.tester(c, (190, 1100, 700, 390), t, x / 6.0, 1.0, lines=['CAPETE DE CURSĂ: ÎNVĂȚATE', 'PROGRAMARE: OK'])
@shot(78, title='4 ACTUATOARE')
def s78(c, t, u, d):
    four_act(c, t, u * 2.2, tiles=[(30 + 258 * i, 340, 246, 300) for i in range(4)]); sch.table4(c, (40, 670, 1000, 830), u * 1.15)

# --- capitolul 8
@shot(79)
def s79(c, t, u, d):
    fns = [(lambda r: text_ext(c, r, (0.56, 0.57, 0.84)), 'TURBINA'), (lambda r: front(c, r, 4 + 4 * math.sin(t * 1.3), t, (0.5, 0.47, 1.0), n=36), 'GEOMETRIA'),
           (lambda r: one(c, r, 'cans_ext', (0.5, 0.5, 0.9)), 'ACTUATORUL'), (lambda r: vacp(c, r, t, (0.5, 0.5, 1.0), fl=0.6), 'COMANDA')]
    for i, (fn, cap) in enumerate(fns): tile(c, GRID[i], fn, cap, fa(u, 0.04 + 0.2 * i, 0.14 + 0.2 * i))
@shot(80, flags=('STARE SIMULATĂ',))
def s80(c, t, u, d):
    def a_(r):
        V, inf = front(c, r, 4 + 1.2 * math.sin(t * 1.3), t, (0.5, 0.45, 0.86), n=30); soot_front(c, V, inf, 1.0)
    tile(c, (40, 400, 490, 620), a_, 'ÎNAINTE'); tile(c, (550, 400, 490, 620), lambda r: front(c, r, 4 + 4 * math.sin(t * 1.3), t, (0.5, 0.45, 0.86), n=40), 'DUPĂ', fa(u, 0.2, 0.32))
    chips(c, ['CURĂȚARE', 'REGLAJ PE BANCUL DE DEBIT', 'ACTUATOR VERIFICAT'], u, y=1150, cols=[(30, 110, 60)] * 3)
@shot(81)
def s81(c, t, u, d):
    V, inf = vacp(c, (0, 330, 1080, 860), t, (0.5, 0.5, 1.0), fl=1.0)
    P = [(pt(V, inf, 'pump'), 'VACUUMUL', 20, -190), (V.P(*inf['h3'][30][:2]), 'FURTUNAȘELE', -60, -230), (pt(V, inf, 'ev'), 'ELECTROVALVA', -100, 260), (pt(V, inf, 'ev_con'), 'MUFELE', 120, 170)]
    for i, (p, s, dx, dy) in enumerate(P):
        al = fa(u, 0.05 + 0.15 * i, 0.13 + 0.15 * i); label(c, p, s, dx, dy, al, GREEN)
        c.drawCircle(p[0], p[1], 20, paint(GREEN, al)); c.drawLine(p[0] - 9, p[1], p[0] - 2, p[1] + 8, paint((10, 13, 18), al, 5)); c.drawLine(p[0] - 2, p[1] + 8, p[0] + 10, p[1] - 8, paint((10, 13, 18), al, 5))
    chips(c, ['DE UNDE VINE FUNINGINEA?', 'DE UNDE VINE ULEIUL?'], (u - 0.55) * 2.2, y=1280, cols=[(60, 44, 30)] * 2)
@shot(82, title='')
def s82(c, t, u, d):
    sch.end_card(c, t / 3.0)

# ------------------------------------------------------------------ cadrul complet
def stage(c, i, t):
    r = ROWS[i]; sh = SH[i + 1]; c.save(); c.clipRect(skia.Rect.MakeXYWH(0, 318, 1080, 1190)); sh['f'](c, t, clamp(t / r['d']), r['d']); c.restore()
def title_of(i):
    sh = SH[i + 1]; return sh['title'] if sh['title'] is not None else ROWS[i]['scr']
def frame(c, T):
    i = max(k for k in range(len(ROWS)) if START[k] <= T + 1e-6); t = T - START[i]; r = ROWS[i]; last = i == len(ROWS) - 1
    background(c)
    k = clamp(t / XF) if i > 0 else 1.0
    if k < 1.0:
        stage(c, i - 1, ROWS[i - 1]['d'] + t); title_text(c, title_of(i - 1), 1 - k)
        c.saveLayerAlpha(skia.Rect.MakeXYWH(0, 318, 1080, 1190), int(255 * ease(k))); c.drawRect(skia.Rect.MakeXYWH(0, 318, 1080, 1190), paint((0, 0, 0), 0)); background(c); stage(c, i, t); c.restore()
    else: stage(c, i, t)
    title_text(c, title_of(i), ease(k))
    ch = SC.CAP[r['ch']]; chrome(c, '%d / 8 · %s' % (r['ch'], ch['titlu'].upper()) if r['ch'] else 'TURBO DOCTOR EXPLICĂ', T / TOTAL, CHST, flags=SH[i + 1]['flags'], wm=not last)
    first = (i == 0) or ROWS[i - 1]['ch'] != r['ch']
    if first and r['ch'] > 0 and t < 2.6:
        a = fa(t, 0.0, 0.3) * (1 - fa(t, 2.1, 2.6)); rrect(c, 0, 760, 1080, 300, 0, (8, 10, 14), 0.9 * a); c.drawRect(skia.Rect.MakeXYWH(0, 760, 14, 300), paint(YEL, a))
        text(c, 'CAPITOLUL %d' % r['ch'], 60, 850, 'anton', 64, YEL, a)
        for j, l in enumerate(wrap(ch['titlu'].upper(), 'anton', 50, 980)[:3]): text(c, l, 60, 920 + j * 58, 'anton', 50, WHITE, a)
    if not (last and t > DUR[i] + 0.3):
        us = (t - LEAD) / DUR[i]
        if -0.02 <= us <= 1.03: subtitle(c, r['say'], clamp(us, 0, 0.999))

SL = 1012.0 / 1190.0
def frame_l(c, T):
    i = max(k for k in range(len(ROWS)) if START[k] <= T + 1e-6); t = T - START[i]; r = ROWS[i]; last = i == len(ROWS) - 1
    def st_(j, tt):
        x0 = (1920 - 1080 * SL) / 2 if j == len(ROWS) - 1 else 40.0
        c.save(); c.translate(x0, 62 - 318 * SL); c.scale(SL, SL); stage(c, j, tt); c.restore()
    def ti_(j, a):
        s_ = title_of(j)
        if s_ and j != 1: c.save(); c.translate(1470 - 540 * 0.8, 60); c.scale(0.8, 0.8); title_text(c, s_, a); c.restore()
    background_l(c)
    k = clamp(t / XF) if i > 0 else 1.0
    if k < 1.0:
        st_(i - 1, ROWS[i - 1]['d'] + t); ti_(i - 1, 1 - k)
        c.saveLayerAlpha(skia.Rect.MakeXYWH(0, 0, 1040 if not last else 1920, 1080), int(255 * ease(k))); background_l(c); st_(i, t); c.restore()
    else: st_(i, t)
    ti_(i, ease(k))
    ch = SC.CAP[r['ch']]; chrome_l(c, '%d / 8 · %s' % (r['ch'], ch['titlu'].upper()) if r['ch'] else 'TURBO DOCTOR EXPLICĂ', T / TOTAL, CHST, flags=SH[i + 1]['flags'], wm=not last)
    first = (i == 0) or ROWS[i - 1]['ch'] != r['ch']
    if first and r['ch'] > 0 and t < 2.6:
        a = fa(t, 0.0, 0.3) * (1 - fa(t, 2.1, 2.6)); rrect(c, 1040, 330, 880, 250, 0, (8, 10, 14), 0.92 * a); c.drawRect(skia.Rect.MakeXYWH(1040, 330, 12, 250), paint(YEL, a))
        text(c, 'CAPITOLUL %d' % r['ch'], 1080, 405, 'anton', 56, YEL, a)
        for j, l in enumerate(wrap(ch['titlu'].upper(), 'anton', 42, 780)[:3]): text(c, l, 1080, 462 + j * 50, 'anton', 42, WHITE, a)
    if not (last and t > DUR[i] + 0.3):
        us = (t - LEAD) / DUR[i]
        if -0.02 <= us <= 1.03:
            if last: subtitle_l(c, r['say'], clamp(us, 0, 0.999), cx=960.0, cy=1000.0, maxw=1400.0)
            elif i == 1: subtitle_l(c, r['say'], clamp(us, 0, 0.999), cy=560.0)
            else: subtitle_l(c, r['say'], clamp(us, 0, 0.999))
if LAND: frame = frame_l

def render_still(i, u, out):
    arr = np.zeros((H, W, 4), np.uint8); s = skia.Surface(arr); c = s.getCanvas(); c.scale(SCALE, SCALE)
    frame(c, START[i] + u * ROWS[i]['d']); s.flushAndSubmit()
    skia.Image.fromarray(arr).save(out, skia.kPNG)
def render_seg(a, b, out):
    f0 = int(round(START[a] * FPS)); f1 = int(round((START[b] + ROWS[b]['d']) * FPS)) if b < len(ROWS) - 1 else int(round(TOTAL * FPS))
    tmp = out.replace('.mp4', '.part.mp4')
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', os.environ.get('PRESET', 'veryfast'), '-crf', os.environ.get('CRF', '23'), '-pix_fmt', 'yuv420p', '-g', '60', tmp], stdin=subprocess.PIPE)
    arr = np.zeros((H, W, 4), np.uint8); s = skia.Surface(arr); c = s.getCanvas()
    for f in range(f0, f1):
        c.save(); c.scale(SCALE, SCALE); frame(c, f / FPS); c.restore(); s.flushAndSubmit(); p.stdin.write(arr.tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out); print('SEG', a + 1, b + 1, f1 - f0, flush=True)
def audio(out):
    import soundfile as sf
    sr = 48000; buf = np.zeros(int((TOTAL + 0.5) * sr), np.float32)
    for i in range(len(ROWS)):
        x, _ = sf.read(os.path.join(HERE, 'vo', 'rows', 'r%02d.wav' % (i + 1)), dtype='float32'); o = int((START[i] + LEAD) * sr); buf[o:o + len(x)] += x
    sf.write(out, buf, sr)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'still': render_still(int(a[1]) - 1, float(a[2]), a[3])
    elif a[0] == 'seg': render_seg(int(a[1]) - 1, int(a[2]) - 1, a[3])
    elif a[0] == 'audio': audio(a[1])
    elif a[0] == 'info': print(TOTAL, [round(s, 1) for s in START])
