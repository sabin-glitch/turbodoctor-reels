"""Schematic part of the reel "De ce cedează turbinele hibride?" (reply to a comment, 29.12.2026).
Every move is tied to a word of Sabin's own voice (out/timeline.json of the reel). Frames are written straight into frames_base/.

  python3 hyb_scene.py --png 16.5,18.9,...        -> proof/h_<t>.jpg
  python3 hyb_scene.py --frames <reel folder> [a b] -> frames_base/NNNNN.jpg for the schematic part (a, b = frame range)
"""
import os, sys, json, math
import hyb_core as HC
from hyb_core import *
import hyb_ui as U
from hyb_ui import *

REEL = os.environ.get('REEL', '/home/claude/reels/hibride')
TLJ = json.load(open(f'{REEL}/out/timeline.json'))
FPS = 30
SEND = TLJ['story_end']; TOTAL = TLJ['total']


def Wd(win, word, nth=0):
    c = [w for w in TLJ['words'] if w['win'] == win and norm(w['text']) == norm(word)]
    return c[nth]['os']


def We(win, word, nth=0):
    c = [w for w in TLJ['words'] if w['win'] == win and norm(w['text']) == norm(word)]
    return c[nth]['oe']


# ---------------------------------------------------------------- cues (seconds of the reel)
T0 = 15.55                                   # the footage ends here, the schematic starts
A = dict(
    trebuie=Wd(2, 'Trebuie'), restul=Wd(2, 'restul'), internelor=Wd(2, 'internelor'), turbinei=Wd(2, 'turbinei'), raman=Wd(2, 'rămân'), aceleasi=Wd(2, 'aceleași'),
    iar=Wd(2, 'Iar'), ax=Wd(2, 'ax'), gandit=Wd(2, 'gândit'), preia=Wd(2, 'preia'), forta=Wd(2, 'forță'), comprime=Wd(2, 'comprime'), aer=Wd(2, 'aer'),
    instaleaza=Wd(3, 'instalează'), roata=Wd(3, 'roată'), supra=Wd(3, 'supradimensionată'), care=Wd(3, 'care'), limitele=Wd(3, 'limitele'), maxime=Wd(3, 'maxime'), func=We(3, 'funcționare'),
    cam=Wd(3, 'Cam'), diferenta=Wd(3, 'diferența'), roata2=Wd(3, 'roată', 1), stock=Wd(3, 'stock'), hibrid=Wd(3, 'hibrid'), aceasta=Wd(3, 'aceasta'),
    mare=Wd(3, 'mare'), mai1=Wd(3, 'mai'), are=Wd(3, 'are'), multe=Wd(3, 'multe'), palete=Wd(3, 'palete'), palete_e=We(3, 'palete'),
    acest=Wd(4, 'Acest'), pentru=Wd(4, 'pentru'), moment=Wd(4, 'moment'), creeaza=Wd(4, 'creează'), boost=Wd(4, 'boost'), mare2=Wd(4, 'mare'), admisie=Wd(4, 'admisie'),
    dar=Wd(4, 'dar'), limitele2=Wd(4, 'limitele'), maxime2=Wd(4, 'maxime'), func2=Wd(4, 'funcționare'), automat=Wd(4, 'automat'), strica=Wd(4, 'strica'),
    mult=Wd(4, 'mult'), repede=Wd(4, 'repede'), e=Wd(4, 'E'), normal=Wd(4, 'normal'), tuning=Wd(4, 'tuning'),
)
S2T, S3T, S4T, S5T, S6T, S7T, S8T = A['iar'] - .16, A['instaleaza'] - .42, A['cam'] - .42, A['acest'] - .4, A['dar'] - .08, A['automat'] - .28, A['e'] - .1

# ---------------------------------------------------------------- views
V_WIDE = HC.view_px(K.BBX['sec'], (30, 520, 1050, 1250))
V_S1 = HC.view_rect(K.box3(-74, 66, -44, 44), (20, 560, 1060, 1230))
V_CHRA = HC.view_rect(K.box3(-60, 40, -32, 32), (20, 580, 1060, 1230))
V_CC = HC.view_rect(K.box3(-92, 34, -46, 46), (20, 560, 1060, 1240))
V_COMP = HC.view_rect(K.box3(-96, -22, -50, 50), (20, 560, 1060, 1250))
V_OUT = HC.view_rect(K.box3(-118, -20, -60, 62), (20, 540, 1060, 1250))
V_CHRA2 = HC.view_rect(K.box3(-70, 50, -40, 40), (20, 580, 1060, 1230))
CAM = [(T0, (V_WIDE[0] * .9, V_WIDE[1], V_WIDE[2])), (T0 + .55, V_WIDE), (A['restul'] - .5, V_WIDE), (A['internelor'] - .1, V_S1), (S2T, V_S1),
       (A['ax'] - .25, V_CHRA), (A['comprime'] - .55, V_CHRA), (A['comprime'] + .35, V_CC), (S3T + .1, V_CC),
       (A['roata'] - .15, V_COMP), (A['care'] - .1, V_COMP), (A['limitele'] - .35, V_CC), (S4T + .5, V_CC),
       (S5T - .3, V_OUT), (S6T, V_OUT), (A['limitele2'] - .25, V_CHRA2), (S8T, V_CHRA2), (A['normal'] + .1, V_WIDE), (TOTAL + 1, V_WIDE)]


def cam(t):
    if t <= CAM[0][0]: return CAM[0][1]
    for (t0, a), (t1, b) in zip(CAM, CAM[1:]):
        if t <= t1: return K.interp_view(a, b, eio((t - t0) / max(1e-6, t1 - t0)))
    return CAM[-1][1]


# ---------------------------------------------------------------- state curves
def hyb(t):
    return cl(U.eback((t - (A['supra'] - .12)) / .62, 2.4), 0, 1.12) if t >= A['supra'] - .12 else 0.0


def stress(t):
    """0 = as designed, 1 = at the limit (drives meters, arrows, heat, shake)"""
    a = ramp(t, A['care'] + .1, A['maxime'] + .15 - A['care'] - .1) * (1 - ramp(t, S4T, .4))
    b = ramp(t, A['dar'] + .1, A['maxime2'] + .15 - A['dar'] - .1)
    return max(a, b)


N_END = int(round(TOTAL * FPS)) + 2
_steps = np.zeros(N_END + 1)
for _n in range(N_END):
    _t = _n / FPS
    _steps[_n + 1] = _steps[_n] + (2 if (stress(_t) > .55 or (S5T <= _t < S8T)) else 1)


def rotor_angle(t):
    return float(_steps[min(N_END, max(0, int(round(t * FPS))))] * 6.0)


def shake(t):
    s = stress(t); k = 0.0
    if s > .5: k = 2.2 * (s - .5) / .5
    if t >= S7T: k = max(k, 2.2 + 3.2 * ramp(t, A['strica'] - .1, .3)) * (1 - ramp(t, S8T, .5))
    k += 9 * math.exp(-max(0, t - A['supra']) * 7) * (1 if t >= A['supra'] else 0)
    if k < .05: return (0, 0)
    n = int(round(t * FPS))
    return (k * math.sin(n * 2.399 + 1.3), k * math.cos(n * 1.731 + .4))


# ---------------------------------------------------------------- pieces
def world(c, V, sh=(0, 0)):
    z, cx, cy = V
    c.save(); c.translate(W / 2 + sh[0], H / 2 + sh[1]); c.scale(z, z); c.translate(-cx, -cy)


def shroud_lines(scale):
    """the housing contour next to the wheel (section plane, top and bottom), world px, scaled about the wheel back face"""
    out = []
    for sg in (1, -1):
        pts = []
        for k in range(0, 13):
            tt = k / 12
            x, r = -66.0 + 21.5 * math.sin(tt * math.pi / 2), 25.0 - 7.0 * math.cos(tt * math.pi / 2) + 1.0
            q = np.array(proj((x, 0.0, sg * r))); q = HC.PIV + (q - HC.PIV) * scale; pts.append((float(q[0]), float(q[1])))
        out.append(pts)
    return out


def shaft_band(c, V, t, a, col, x0=-38.0, x1=40.0, r=4.3):
    """soft highlight along the shaft"""
    if a <= 0.01: return
    p0 = HC.S3(V, (x0, 0, 0)); p1 = HC.S3(V, (x1, 0, 0)); z = V[0]
    c.drawLine(p0[0], p0[1], p1[0], p1[1], P(col, a * .28, stroke=2 * r * 9.2 * z * 1.9, cap='round', blur=10 * z))
    c.drawLine(p0[0], p0[1], p1[0], p1[1], P(col, a * .34, stroke=2 * r * 9.2 * z * .9, cap='butt'))
    # running light
    f = (t * .9) % 1.0
    q = (p0[0] + (p1[0] - p0[0]) * f, p0[1] + (p1[1] - p0[1]) * f)
    U.glow(c, q[0], q[1], 70 * z, col, a * .55)


def loads(c, V, a, k, col):
    """beam picture: the wheel loads the shaft, the bearings carry it. k = size factor"""
    if a <= 0.01: return
    z = V[0]; L = 108 * z * k; w = 11 * z * (0.8 + .45 * k)
    x, y = HC.S3(V, (-47.0, 0, 5.6)); U.arrow(c, x, y - L - 6 * z, x, y, col, w, a)
    for bx in (-16.0, 16.0):
        x, y = HC.S3(V, (bx, 0, -8.2)); U.arrow(c, x, y + L * .8 + 6 * z, x, y, col, w * .85, a)


def heat(c, V, t, a):
    if a <= 0.01: return
    z = V[0]; pul = .8 + .2 * math.sin(t * 9)
    for key, r in (('bush_c', 120), ('bush_t', 120), ('thrust', 105), ('bush_c_bot', 110), ('bush_t_bot', 110), ('thrust_low', 95)):
        x, y = HC.SA(V, key); U.glow(c, x, y, r * z, '#ff5a1f', a * .62 * pul)
    shaft_band(c, V, t, a * .9, '#ff3b1f')


def turbo_layer(c, t, alpha, dim=0.0):
    if alpha <= 0.01: return None
    V = cam(t); sh = shake(t)
    c.saveLayerAlpha(None, int(cl(alpha) * 255))
    h = hyb(t)
    bore = win(t, A['supra'] + .2, S4T, .3, .3)
    HC.draw_turbo(c, V, rotor_angle(t), hyb=h, t=t, shake=sh, bore=bore, dim=dim)
    Vs = (V[0], V[1] - sh[0] / V[0], V[2] - sh[1] / V[0])
    st = stress(t); big = 1.0 if t >= A['supra'] else 0.0
    boost_on = ramp(t, S5T, .6)
    HC.draw_flows(c, Vs, t, air=1.0, gas=1 - .55 * ramp(V[0], .8, .3), v_air=1 + .35 * big + .35 * boost_on, v_gas=1 + .3 * st, n_air=1 + .5 * boost_on)
    c.restore()
    return Vs


# ---------------------------------------------------------------- scenes
def s1(c, t, V):
    a = win(t, T0 + .35, S2T + .1, .3, .3)
    if a <= 0.01: return
    # what gets modified: compressor wheel + its housing
    am = a * ramp(t, A['trebuie'] + .05, .35)
    if am > .01:
        pth, _ = HC.sil(1.0)
        world(c, V)
        c.drawPath(pth, P(CY, am * .16)); c.drawPath(pth, P(CY, am, stroke=3.4 / V[0], pe=skia.DashPathEffect.Make([12 / V[0], 8 / V[0]], t * 26 / V[0])))
        c.restore()
        ax, ay = HC.S3(V, (-58.0, 0, -17.0))
        U.label(c, 'ROATA COMPRESOR + CARCASA', ax, ay, 56, 1196, am, 'r', size=31, dot=CY, sub='SE MODIFICĂ', subcol=CY)
    # what stays: shaft, bearings, thrust bearing, turbine wheel
    items = [('LAGĂRUL AXIAL', A['internelor'] + .02, 'thrust', (56, 600), 'r', None),
             ('LAGĂRELE', A['internelor'] + .38, 'bush_c', (420, 520), 'r', 'bush_t'),
             ('AXUL', A['internelor'] + .74, (2.0, 0.0, -3.6), (470, 1120), 'r', None),
             ('ROATA TURBINEI', A['turbinei'] + .02, 'turb_wheel', (1024, 600), 'l', None)]
    for text, tt, key, (lx, ly), side, key2 in items:
        al = a * ramp(t, tt, .28)
        if al <= .01: continue
        ax, ay = HC.SA(V, key) if isinstance(key, str) else HC.S3(V, key)
        ba = cl((t - (A['raman'] + .05 + items.index((text, tt, key, (lx, ly), side, key2)) * .09)) / .3)
        if key2:
            bx, by = HC.SA(V, key2)
            x0 = lx + U.tw(text, 31, 'm8') * .7
            c.drawPath(path_of([(bx, by), (x0, ly + 10)]), P(Y, al * .9, stroke=2.8)); c.drawCircle(bx, by, 7, P(Y, al)); c.drawCircle(bx, by, 14, P(Y, al * .35, stroke=2.4))
        pulse = math.exp(-max(0, t - tt) * 5) * (1 if t >= tt else 0)
        if pulse > .02: c.drawCircle(ax, ay, 14 + 46 * (1 - pulse), P(Y, al * pulse, stroke=5))
        U.label(c, text, ax, ay, lx, ly, al, side, size=31, badge='= ACELAȘI' if text in ('LAGĂRUL AXIAL', 'AXUL') else ('= ACELEAȘI' if text == 'LAGĂRELE' else '= ACEEAȘI'), ba=ba)


def s2(c, t, V):
    a = win(t, S2T + .5, S3T + .25, .35, .3)
    if a <= 0.01: return
    sa = a * ramp(t, A['ax'] - .06, .3)
    shaft_band(c, V, t, sa * (1 - .5 * ramp(t, A['forta'] + .4, .6)), Y)
    ax, ay = HC.S3(V, (2.0, 0, -3.8))
    U.label(c, 'AXUL', ax, ay, 480, 1150, sa, 'r', size=34)
    la = a * ramp(t, A['preia'] + .1, .4)
    loads(c, V, la, .55 + .45 * U.pop(t, A['forta'] - .05, .4), GRN)


def meters(c, t):
    """FORȚĂ + AER: filled to the design mark in S2, pushed to the limit in S3"""
    a = win(t, A['gandit'] - .08, S4T + .12, .35, .3)
    if a <= 0.01: return
    U.panel(c, 40, 372, 1040, 544, a)
    st = stress(t); M = .58
    vf = M * eout((t - A['preia']) / (A['forta'] + .35 - A['preia'])) if t >= A['preia'] else 0
    va = M * eout((t - A['comprime']) / (A['aer'] + .3 - A['comprime'])) if t >= A['comprime'] else 0
    # oversized wheel: both go past the design mark, then to the limit
    over = ramp(t, A['supra'] + .05, .7) * .13
    vf = vf + over + (0.97 - M - .13) * st if t >= A['supra'] else vf
    va = va + over * 1.15 + (0.95 - M - .15) * st if t >= A['supra'] else va
    bl = (.5 + .5 * math.sin(t * 14)) * (1 if st > .9 else 0)
    U.meter(c, 76, 424, 430, 'FORȚĂ PE AX', vf, a, M, blink=bl)
    U.meter(c, 574, 424, 430, 'AER COMPRIMAT', va, a, M, blink=bl)


def s3(c, t, V):
    a = win(t, S3T + .3, S4T + .1, .3, .3)
    if a <= 0.01: return
    h = hyb(t)
    # stock contour stays as a ghost
    ga = a * ramp(t, A['instaleaza'], .4)
    world(c, V)
    pe = skia.DashPathEffect.Make([10 / V[0], 8 / V[0]], 0)
    for pts in shroud_lines(1.0):
        c.drawPath(path_of(pts), P(WHT, ga * (.85 if h < .05 else .6), stroke=3.0 / V[0], pe=pe))
    c.restore()
    if h > .02:
        s = 1 + (HC.HK - 1) * min(h, 1.0)
        ba = a * ramp(t, A['supra'] + .18, .3)
        world(c, V)
        for pts in shroud_lines(s * 1.012):
            c.drawPath(path_of(pts), P(RED, ba, stroke=5.0 / V[0]))
        c.restore()
        # labels
        p_st = HC.S3(V, (-58.0, 0, 24.6)); q = np.array(proj((-52.0, 0, 26.6))); q = HC.PIV + (q - HC.PIV) * s; p_hy = HC.to_screen(V, q)
        zoomed = 1 - ramp(t, A['care'] + .1, .8)
        U.label(c, 'CARCASĂ ALEZATĂ', p_hy[0], p_hy[1], 56, 640, ba * zoomed, 'r', size=31, dot=RED)
    la = a * ramp(t, A['care'], .5); st = stress(t)
    if la > .01:
        heat(c, V, t, la * st * .75)
        loads(c, V, la, 1.0 + .75 * st, mix(Y, RED, st))


def board(c, t):
    """STOCK vs HIBRID: front view of the two compressor wheels"""
    a = win(t, S4T + .25, S5T + .18, .4, .35)
    if a <= 0.01: return
    c.saveLayerAlpha(None, int(cl(a) * 255))
    cy = 792; x1, R1 = 286, 188; x2, R2 = 762, 188 * 1.24
    rot = t * 14
    d1 = cl((t - (A['cam'] + .05)) / .5) * .44 + .56 * ramp(t, A['stock'] - .25, .4)
    d2 = cl((t - (A['cam'] + .3)) / .5) * .44 + .56 * ramp(t, A['hibrid'] - .2, .4)
    # stand line
    c.drawLine(70, cy + R2 + 34, 1010, cy + R2 + 34, P(WHT, .16, stroke=3))
    hi1 = (t - (A['multe'] - .25)) / .05 if t >= A['multe'] - .25 else -1
    hi2 = (t - (A['multe'] - .25)) / .05 if t >= A['multe'] - .25 else -1
    U.wheel_front(c, x1, cy + (R2 - R1), R1, 6, 6, rot, 1.0, d1, hi=hi1, hi_col=WHT, tone=1.0)
    U.wheel_front(c, x2, cy, R2, 11, 0, rot * .9 + 8, 1.0, d2, hi=hi2, hi_col=Y, tone=0.0)
    cy1 = cy + (R2 - R1)
    # names
    n1 = U.pop(t, A['stock'] - .06, .3); n2 = U.pop(t, A['hibrid'] - .06, .3)
    if n1 > 0: txt(c, 'STOCK', x1, cy - R2 - 62, 84 * (.7 + .3 * n1), 'anton', WHT, min(1, n1), 'c', shadow=10)
    if n2 > 0: txt(c, 'HIBRID', x2, cy - R2 - 62, 96 * (.7 + .3 * n2), 'anton', Y, min(1, n2), 'c', shadow=10)
    # "aceasta": ring on the hybrid one
    ra = win(t, A['aceasta'] - .05, A['mare'] + .2, .2, .4)
    if ra > .01:
        k = eout((t - A['aceasta'] + .05) / .45)
        c.drawCircle(x2, cy, R2 + 26 - 10 * k, P(Y, ra, stroke=7))
    # "mai mare": the stock size laid over the hybrid wheel + the two diameters
    ma = ramp(t, A['mai1'] - .08, .3)
    if ma > .01:
        c.drawCircle(x2, cy, R1, P(WHT, ma * .95, stroke=4, pe=skia.DashPathEffect.Make([12, 9], t * 22)))
        ring = skia.Path(); ring.addCircle(x2, cy, R2); ring.addCircle(x2, cy, R1); ring.setFillType(skia.PathFillType.kEvenOdd)
        c.drawPath(ring, P(Y, ma * (.30 + .12 * math.sin(t * 8))))
        yd = cy + R2 + 78
        U.dim_h(c, x1 - R1, x1 + R1, yd, ma, WHT)
        U.dim_h(c, x2 - R2, x2 + R2, yd, ma, Y)
        g = U.pop(t, A['mare'] - .06, .3)
        if g > 0: txt(c, 'MAI MARE', x2, yd + 70, 60 * (.7 + .3 * g), 'anton', Y, min(1, g), 'c', shadow=10)
    pa = U.pop(t, A['palete'] - .3, .3)
    if pa > 0:
        yd = cy + R2 + 78
        txt(c, 'MAI MULTE PALETE', x2, yd + 134, 60 * (.7 + .3 * pa), 'anton', Y, min(1, pa), 'c', shadow=10)
    c.restore()


def boost_panel(c, t):
    a = win(t, A['pentru'] - .1, S7T + .1, .35, .3)
    if a <= 0.01: return
    U.panel(c, 40, 372, 1040, 578, a)
    # boost dial: from the stock mark upwards
    vb = .5 + .36 * eout((t - A['boost']) / (A['mare2'] + .35 - A['boost'])) if t >= A['boost'] else .5 * ramp(t, A['pentru'], .6)
    vb += .012 * math.sin(t * 11) * (1 if t >= A['mare2'] else 0)
    U.dial(c, 226, 516, 100, vb, a, 'BOOST', .5)
    ta = U.pop(t, A['mare2'] - .08, .3)
    if ta > 0:
        U.arrow(c, 386, 500, 386, 430, GRN, 12, min(1, ta) * a, head=26)
    # the turbo itself: to the limit
    a2 = a * ramp(t, A['dar'] - .05, .35)
    st = stress(t) if t >= A['dar'] else 0
    vs = .5 + .47 * st
    bl = (.5 + .5 * math.sin(t * 14)) * (1 if st > .9 else 0)
    U.dial(c, 854, 516, 100, vs, a2, 'TURBINA', .5, mark_lbl='STOCK', blink=bl)
    la = a2 * U.pop(t, A['maxime2'] - .1, .3)
    if la > 0.01:
        rr = (.75 + .25 * math.sin(t * 14))
        rrect(c, 420, 404, 716, 470, 14, P(RED, min(1, la) * rr))
        txt(c, 'LIMITĂ MAXIMĂ', 568, 449, 30, 'm9', WHT, min(1, la), 'c')
    pm = a * win(t, A['pentru'] - .05, A['dar'] - .1, .25, .3)
    if pm > .01:
        rrect(c, 444, 496, 692, 552, 28, P('#12203a', pm)); rrect(c, 444, 496, 692, 552, 28, P(Y, pm * .8, stroke=2.4))
        # small stopwatch
        c.drawCircle(480, 524, 15, P(Y, pm, stroke=4)); c.drawLine(480, 524, 480, 514, P(Y, pm, stroke=3.4)); c.drawLine(480, 524, 487, 528, P(Y, pm, stroke=3.4)); c.drawLine(476, 505, 484, 505, P(Y, pm, stroke=3.4))
        txt(c, 'PE MOMENT', 506, 535, 28, 'm9', Y, pm)


def s5(c, t, V):
    a = win(t, S5T + .3, S6T + .25, .35, .3)
    if a <= 0.01: return
    la = a * ramp(t, A['admisie'] - .35, .3)
    px, py = HC.S3(V, (-53.0, -3.0, 50.5))
    U.label(c, 'SPRE ADMISIA MOTORULUI', px, py, 1024, 650, la, 'l', size=30, dot=CY)
    # more air: glow on the volute outlet
    U.glow(c, px, py, 130 * V[0] * 1.6, '#6ec6ff', a * ramp(t, A['boost'], .5) * (.35 + .12 * math.sin(t * 7)))


def s6(c, t, V):
    a = win(t, S6T + .1, S8T + .3, .35, .4)
    if a <= 0.01: return
    st = stress(t)
    heat(c, V, t, a * st * (1 + .25 * ramp(t, S7T, .5)))
    loads(c, V, a * ramp(t, A['dar'] + .5, .5), 1.0 + .75 * st, mix(Y, RED, st))
    # the parts that take it
    la = a * ramp(t, A['limitele2'] + .05, .3) * (1 - ramp(t, S7T + .2, .3))
    x, y = HC.SA(V, 'bush_t'); U.label(c, 'LAGĂRE', x, y, 1024, 640, la, 'l', size=30, dot=RED)
    x, y = HC.S3(V, (2.0, 0, -3.8)); U.label(c, 'AX', x, y, 610, 1130, la, 'r', size=30, dot=RED)
    # wear: sparks at the bearings when it "breaks sooner"
    sa = a * ramp(t, A['strica'] - .12, .2) * (1 - ramp(t, S8T, .3))
    if sa > .01:
        for i, key in enumerate(('thrust', 'bush_c', 'bush_t', 'bush_t_bot', 'bush_c_bot')):
            x, y = HC.SA(V, key); U.sparks(c, x, y, t, sa, 8, 110 * V[0] * 1.3, seed=i * 3.1)


def life_panel(c, t):
    a = win(t, S7T + .05, S8T + .2, .3, .3)
    if a <= 0.01: return
    U.panel(c, 40, 372, 1040, 560, a)
    txt(c, 'DURATA DE VIAȚĂ', 76, 418, 30, 'm9', WHT, a)
    x0, w, h = 250, 750, 34
    d = eio((t - (A['strica'] - .35)) / (A['repede'] + .4 - A['strica'] + .35))
    for i, (nm, v, col) in enumerate((('STOCK', 1.0, GRN), ('HIBRID', 1.0 - .66 * d, mix(GRN, RED, cl(d * 1.6))))):
        y = 440 + i * 54
        txt(c, nm, 76, y + 27, 30, 'm9', WHT if i == 0 else Y, a)
        rrect(c, x0, y, x0 + w, y + h, h / 2, P('#1a2740', a))
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, y, x0 + w, y + h), h / 2, h / 2), True)
        c.drawRect(skia.Rect.MakeLTRB(x0, y, x0 + w * v, y + h), P(shader=lin(x0, 0, x0 + w * v, 0, [U.hx(mix(col, '#000000', .25)), U.hx(col)]), a=a))
        c.drawRect(skia.Rect.MakeLTRB(x0, y, x0 + w * v, y + h * .42), P('#ffffff', a * .16))
        c.restore()


def s7_stamp(c, t):
    a = win(t, A['mult'] - .1, S8T + .1, .12, .25)
    if a <= 0.01: return
    s = 1 + 1.2 * (1 - eout((t - (A['mult'] - .1)) / .22))
    U.stamp(c, 'SE STRICĂ MULT MAI REPEDE', 540, 1180, 66, RED, a, -4.0, s)


def s8(c, t):
    a = ramp(t, A['normal'] - .25, .4)
    if a <= 0.01: return
    # see-saw: more boost against a shorter life
    cx, cy = 540, 520; tilt = 9.0 * eio((t - A['normal'] + .2) / .9) + .8 * math.sin(t * 3.0)
    U.panel(c, 40, 372, 1040, 592, a)
    c.save(); c.translate(cx, cy); c.rotate(tilt)
    c.drawLine(-300, 0, 300, 0, P(WHT, a, stroke=9))
    c.restore()
    c.drawPath(path_of([(cx, cy), (cx - 34, cy + 40), (cx + 34, cy + 40)], close=True), P(WHT, a))
    rad_ = math.radians(tilt)
    for sg, text, col, up in ((-1, 'MAI MULT BOOST', GRN, True), (1, 'VIAȚĂ MAI SCURTĂ', RED, False)):
        ex, ey = cx + sg * 300 * math.cos(rad_), cy + sg * 300 * math.sin(rad_)
        f = font('m9', 30); w = f.measureText(text) + 78
        bx0 = min(max(60, ex - w / 2), 1020 - w); by0 = ey - 74
        rrect(c, bx0, by0, bx0 + w, by0 + 58, 29, P('#0b1424', a)); rrect(c, bx0, by0, bx0 + w, by0 + 58, 29, P(col, a, stroke=3))
        if up: U.arrow(c, bx0 + 34, by0 + 46, bx0 + 34, by0 + 12, col, 8, a, head=18)
        else: U.arrow(c, bx0 + 34, by0 + 12, bx0 + 34, by0 + 46, col, 8, a, head=18)
        txt(c, text, bx0 + 60, by0 + 40, 30, 'm9', WHT, a)


TITLES = [
    (A['restul'] - .08, S2T, [[('RESTUL INTERNELOR', WHT)], [(A['raman'] - .05, ' = ACELEAȘI', Y)]]),
    (A['ax'] + .25, S3T, [[('AXUL E GÂNDIT ', WHT), ('PENTRU ATÂT', GRN)], []]),
    (A['supra'] - .08, A['limitele'] - .15, [[('ROATĂ ', WHT), ('SUPRADIMENSIONATĂ', ORG)], []]),
    (A['limitele'] - .05, S4T, [[('TURBINA, ÎN ', WHT), ('LIMITELE MAXIME', RED)], []]),
    (A['cam'] - .05, S5T, [[('ROATA COMPRESOR: ', WHT)], [(A['diferenta'] - .08, 'DIFERENȚA', Y)]]),
    (A['boost'] - .08, S6T, [[('BOOST ', WHT)], [(A['mare2'] - .08, 'MAI MARE', GRN)]]),
    (A['dar'] + .02, S7T, [[('DAR TURBINA E ', WHT)], [(A['limitele2'] - .05, 'LA LIMITĂ', RED)]]),
    (A['automat'] + .1, S8T, [[('TURBINA ', WHT)], [(A['strica'] - .08, 'SE STRICĂ MAI REPEDE', RED)]]),
    (A['normal'] - .08, TOTAL + 1, [[('E NORMAL, ', WHT)], [(A['tuning'] - .1, 'LA TUNING', Y)]]),
]
TAG = 'TURBINĂ HIBRID · SCHEMĂ'


def titles(c, t):
    ta = ramp(t, T0 + .3, .3)
    for t0, t1, (base, extra) in TITLES:
        a = win(t, t0, t1, .22, .2)
        if a <= 0.01: continue
        parts = list(base) + [(s, col) for (te, s, col) in extra if t >= te]
        allp = list(base) + [(s, col) for (te, s, col) in extra]
        # keep the size fixed for the full line, so nothing jumps when the second part lands
        f2 = font('anton', 78); wtot = sum(f2.measureText(s) for s, _ in allp); sz = 78 if wtot <= 968 else 78 * 968 / wtot
        U.title(c, TAG, parts, a, dy=10 * (1 - eout((t - t0) / .3)), size=sz)
        return
    # tag alone
    if ta > .01:
        f = font('m8', 25); tw_ = f.measureText(TAG)
        rrect(c, 56, 206, 56 + tw_ + 44, 248, 8, P(Y, ta)); txt(c, TAG, 78, 236, 25, 'm8', U.INK, ta)


def frame(t):
    surf = skia.Surface(W, H); c = surf.getCanvas()
    HC.background(c, t)
    intro = eout((t - T0) / .5)
    ta = intro * (1 - win(t, S4T + .15, S5T + .1, .35, .35))
    dim = .5 * ramp(t, A['normal'] - .1, .5)
    V = turbo_layer(c, t, ta, dim)
    if V is not None and ta > .5:
        s1(c, t, V); s2(c, t, V); s3(c, t, V); s5(c, t, V); s6(c, t, V)
    board(c, t)
    meters(c, t); boost_panel(c, t); life_panel(c, t); s8(c, t)
    titles(c, t)
    # reveal: scan line
    if t < T0 + .6:
        k = (t - T0) / .6; y = 200 + 1300 * k
        c.drawRect(skia.Rect.MakeLTRB(0, y - 4, W, y + 4), P(CY, (1 - k) * .9))
        sh = skia.GradientShader.MakeLinear([skia.Point(0, y - 90), skia.Point(0, y)], [skia.Color4f(.35, .82, 1, 0).toColor(), skia.Color4f(.35, .82, 1, .35 * (1 - k)).toColor()])
        pp = skia.Paint(); pp.setShader(sh); c.drawRect(skia.Rect.MakeLTRB(0, y - 90, W, y), pp)
    txt(c, 'MODEL 3D RECONSTRUIT · ILUSTRATIV', 1024, 176, 19, 'm8', WHT, 0.4 * ramp(t, T0 + .3, .3), 'r')
    return surf.makeImageSnapshot()


def save(im, path, q=93):
    a = im.toarray(colorType=skia.kRGBA_8888_ColorType)
    cv2.imwrite(path, cv2.cvtColor(a, cv2.COLOR_RGBA2BGR), [cv2.IMWRITE_JPEG_QUALITY, q])


if __name__ == '__main__':
    a = sys.argv[1:]
    if '--png' in a:
        os.makedirs(os.path.join(HC.HERE, 'proof'), exist_ok=True)
        for ts in a[a.index('--png') + 1].split(','):
            save(frame(float(ts)), os.path.join(HC.HERE, 'proof', f'h_{float(ts):06.2f}.jpg'), 90)
    elif '--frames' in a:
        i = a.index('--frames'); R = a[i + 1]
        n0 = int(math.ceil(T0 * FPS)); n1 = int(round(TOTAL * FPS))
        if len(a) > i + 3: n0, n1 = int(a[i + 2]), int(a[i + 3])
        for n in range(n0, n1):
            save(frame(n / FPS), f'{R}/frames_base/{n:05d}.jpg')
            if n % 150 == 0: print('frame', n, flush=True)
        print('SCHEM_DONE', n0, n1, flush=True)
    elif '--cues' in a:
        print(json.dumps(dict(T0=T0, S2T=S2T, S3T=S3T, S4T=S4T, S5T=S5T, S6T=S6T, S7T=S7T, S8T=S8T, **A), indent=1))
