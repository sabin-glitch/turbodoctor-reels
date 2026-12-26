"""„Clapeta de evacuare: ce rol are și de ce se înlocuiește când se blochează” (cererea 36dac8f8, Iași).
Montaj pe voce. Traseul complet e compus din modele Blender: motorul (A_motor, D_cilindru, ramura claude/motor-4-cilindri, decodate în MOTOR4),
turbina în secțiune (tools/blender_turbo_lagare), filtrul de particule (tools/blender_dpf) și clapeta (flap_blender.py -> flap/).
Bordul, testerul, calculatorul, conductele și graficele sunt desenate 2D. Ajutoarele de desen vin din ../app_ulei_filtre/ulei.py.

  python3 clapeta.py --png 3,20 | --sheet 3,20,41 [nume] | --frames <dir> [a b]
"""
import os, sys, json, math, unicodedata, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'app_ulei_filtre'))
import numpy as np, skia, cv2
import ulei as U
from ulei import K, P, txt, tw, rrect, path_of, ramp, win, eio, eout, sm, mix, h01, lerp, lin, Poly, chip, stamp, ring, check, cross, darrow

W_, H_ = K.W, K.H; FPS = 30
Y, WHT, RED, GRN, CY, BLU = '#ffc21a', '#ffffff', '#ff4b3a', '#3ddc84', '#7fd4ff', '#4aa8ff'
HOT, GREY, DARK, GAS, GASC, EGR, SOOT = '#ff8a3a', '#8f9aaa', '#0d1830', '#a9a49c', '#d5dbe2', '#b4d982', '#1a120c'
CU = json.load(open(os.path.join(HERE, 'vo', 'cues.json')))
END = CU['end']


def _n(s):
    s = unicodedata.normalize('NFD', s.lower()); return ''.join(ch for ch in s if ch.isalnum() and unicodedata.category(ch) != 'Mn')


def L(i): return CU['lines'][i]['start']
def E(i): return CU['lines'][i]['end']


def W(i, word, k=0):
    ln = CU['lines'][i]; n = 0
    for w in CU['words']:
        if ln['start'] - 0.01 <= w['s'] <= ln['end'] + 0.01 and _n(w['text']).startswith(_n(word)):
            if n == k: return w['s']
            n += 1
    raise KeyError(f'{word} nu e în rândul {i}: {ln["text"]}')


def cl(x): return min(1.0, max(0.0, x))


SC = [('hook', 0.0), ('part', L(1) - 0.3), ('route', L(3) - 0.35), ('cyl', L(8) - 0.25), ('route', L(9) - 0.25), ('ecu', L(13) - 0.35),
      ('route', L(17) - 0.35), ('cyl', W(18, 'arderea') - 0.3), ('route', L(19) - 0.25), ('cons', L(20) - 0.25), ('route', L(21) - 0.35),
      ('ext', L(25) - 0.35), ('duo', L(28) - 0.3), ('route', L(29) - 0.3), ('end', END + 99)]


def alphas(t):
    out = collections.defaultdict(float)
    for (k, t0), (_, t1) in zip(SC, SC[1:]):
        a = (ramp(t, t0 - 0.2, 0.4) if t0 > 0 else 1.0) * (1 - ramp(t, t1 - 0.2, 0.4))
        out[k] = max(out[k], a)
    return out


def keyed(t, ks):
    """valoare pe chei (timp, valoare), cu trecere lină"""
    if t <= ks[0][0]: return ks[0][1]
    for (t0, a), (t1, b) in zip(ks, ks[1:]):
        if t <= t1: return lerp(a, b, sm((t - t0) / max(1e-6, t1 - t0)))
    return ks[-1][1]


# ------------------------------------------------------------------ clapeta: unghiul (0 = deschis, 84 = închis) și curgerea
A_KEYS = [(0, 0), (W(4, 'rotește') - 0.9, 0), (W(4, 'rotește') + 0.1, 62), (L(5) - 0.1, 62), (W(5, 'deschisă') + 0.2, 0), (W(5, 'închide') - 0.1, 0), (W(5, 'închide') + 1.0, 58),
          (L(6) + 0.6, 58), (L(6) + 2.0, 24), (L(9) - 1.5, 24), (L(9) - 1.0, 40), (L(9) + 4.5, 40), (L(10) + 0.7, 0), (W(11, 'închide') - 0.1, 0), (W(11, 'închide') + 1.2, 54), (L(12), 54),
          (L(12) + 0.9, 28), (L(12) + 1.7, 62), (L(12) + 2.6, 40), (L(12) + 3.5, 58), (L(12) + 4.6, 22), (L(28), 22), (L(29), 22), (L(29) + 1.4, 56), (L(29) + 2.9, 30), (L(29) + 4.4, 54), (L(29) + 6, 38)]
S5, S6, S7 = L(17) - 0.5, L(21) - 0.5, L(25) - 0.1      # S7: abia după ce traseul a dispărut din cadru


def ang(t):
    if S5 <= t < S6: return 7.0
    if S6 <= t < S7: return 77.0
    return keyed(t, A_KEYS)


def egr(t): return 0.03 if S5 <= t < S6 else 0.5 * ramp(ang(t), 8, 44) * (0.35 if S6 <= t < S7 else 1.0)


def speed(t): return 190.0 * (1 - 0.72 * ramp(t, W(21, 'închis') - 0.3, 0.8)) if S6 <= t < S7 else 190.0


_TT = np.arange(0, END + 12, 1 / FPS)
_PH = np.concatenate([[0], np.cumsum([speed(x) / FPS for x in _TT[:-1]])])
def omega(t): return 260.0 * (1 - 0.6 * ramp(t, L(24) - 1, 1.5)) if S6 <= t < S7 else 260.0
_ANG = np.concatenate([[0], np.cumsum([omega(x) / FPS for x in _TT[:-1]])])
def at(arr, t): return float(np.interp(t, _TT, arr))


# ------------------------------------------------------------------ traseul: coordonate „lume” = ecran la zoom 1
FX, FY, FS = 880.0, 1340.0, 0.2                       # centrul clapetei; 5 px randare / mm -> 1 px / mm
DS, DX, DY = 0.36, 490.0, 786.0                       # filtrul de particule: planșa T1 (780, 368) -> (DX, DY)
TS, TX, TY = 0.19, 474.0, 786.0                       # turbina: planșa T1 (1950, 1010) -> (TX, TY)
ES, EX, EY = 0.38, 130.0, 262.0                       # motorul: cadrul (80, 360) -> (EX, EY)
def dp(x, y): return DX + (x - 780) * DS, DY + (y - 368) * DS
def tp(x, y): return TX + (x - 1950) * TS, TY + (y - 1010) * TS


CEN = [(780, 370, 78), (900, 372, 78), (1000, 402, 78), (1056, 466, 74), (1074, 545, 74), (1077, 640, 130), (1077, 735, 186), (1077, 1000, 190), (1078, 1560, 190), (1080, 1640, 130), (1080, 1715, 62),
       (1096, 1790, 60), (1150, 1862, 60), (1240, 1897, 62), (1380, 1908, 62)]


def lane_poly(f):
    pts = [(436.0, DY + f * 30), (474.0, DY + f * 27)]
    for i, (x, y, h) in enumerate(CEN):
        a, b = CEN[max(0, i - 1)], CEN[min(len(CEN) - 1, i + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; q = math.hypot(dx, dy)
        pts.append(dp(x + f * h * dy / q, y - f * h * dx / q))
    pts.append((735.0, FY - f * 24))
    return Poly(pts)


LANES = [-0.82, -0.5, -0.17, 0.17, 0.5, 0.82]
LP = [lane_poly(f) for f in LANES]
BX, CONY = FX - 85, FY + 92
def egr_lane(f):
    d = f * 8; return Poly([(735, FY - f * 24), (BX - 22 + d, FY - f * 24), (BX - 6 + d, FY - f * 24 + 10), (BX + d, FY + 34), (BX + d, CONY + d - 8), (BX + d - 8, CONY + d), (258 - d, CONY + d), (250 - d, CONY + d - 8), (250 - d, 913 + d), (242 - d, 905 + d), (75, 905 + d)])
EP = [egr_lane(f) for f in LANES]
P_AIR = Poly([(75, 985), (75, 808), (225, 808)])
P_CH = Poly([(227, 700), (227, 668), (60, 668), (60, 400), (170, 400)])
P_EXH = Poly([(430, 380), (530, 380), (530, 668), (385, 668), (385, 712)])


def hsh(n, j): return h01((n % 997) * 1.37 + j * 7.1, 3.3)


def dots(c, fn, s0, s1, ph, sp, j, col, a, r, keep=None, tail=9.0, soot=0.0):
    """particule cu identitate stabilă care curg pe fn(s); keep(h) = cât se vede particula cu numărul norocos h"""
    if a <= 0.01: return
    n = math.ceil((s0 - ph) / sp)
    while ph + n * sp < s1:
        s = ph + n * sp; h = hsh(n, j); f = min(1.0, (s - s0) / 14 + 0.05, (s1 - s) / 14 + 0.05) * (keep(h) if keep else 1.0)
        if f > 0.03:
            x, y = fn(s); qx, qy = fn(max(s0, s - tail)); cc = SOOT if h01(n * 0.77 + j, 9.9) < soot else col
            c.drawLine(qx, qy, x, y, P(cc, a * f * 0.75, stroke=r * 1.5)); c.drawCircle(x, y, r, P(cc, a * f))
            if cc == SOOT: c.drawCircle(x, y, r, P('#7d6a5a', a * f, stroke=r * 0.35))
        n += 1


def pipe(c, pts, w, a=1.0, col='#8f9aaa', r=24, inner='#1b2331'):
    ce = skia.CornerPathEffect.Make(r); p = path_of(pts)
    c.drawPath(p, P(mix(col, WHT, 0.45), a, stroke=w, pe=ce, cap='butt')); c.drawPath(p, P(inner, a, stroke=w - max(3.5, w * 0.12), pe=ce, cap='butt'))
    c.drawPath(p, P('#3b4657', a * 0.8, stroke=w * 0.42, pe=ce, cap='butt', blur=w * 0.09))


_FL = {}


def flap_im(name):
    if name not in _FL:
        a = cv2.cvtColor(cv2.imread(os.path.join(HERE, 'flap', name + '.png'), cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA)
        if name.startswith('s_') and name != 's_00':
            b = cv2.cvtColor(cv2.imread(os.path.join(HERE, 'flap', 's_00.png'), cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA); b[520:520 + a.shape[0], 540:540 + a.shape[1]] = a; a = b
        _FL[name] = K._sk(a)
    return _FL[name]


def flap_name(t):
    if S5 <= t < S6: return 'stuck_open'
    if S6 <= t < S7: return 'stuck_closed'
    return f's_{int(round(cl(ang(t) / 84) * 24)):02d}'


def im_at(c, im, x, y, s, a=1.0, red=0.0, clip=None):
    c.save(); c.translate(x, y); c.scale(s, s)
    p = skia.Paint(); p.setAlphaf(a); c.drawImage(im, 0, 0, K.SAMP, p)
    if red > 0.01:
        p = skia.Paint(); p.setAlphaf(0.34 * red * a); p.setColorFilter(skia.ColorFilters.Blend(P('#ff2a10').getColor(), skia.BlendMode.kSrcIn)); c.drawImage(im, 0, 0, K.SAMP, p)
    c.restore()


def heat(t):
    """căldura și presiunea care urcă înapoi pe evacuare: clapetă, filtru, turbină, galerie"""
    if not S6 <= t < S7: return 0, 0, 0, 0
    t0 = L(22) - 0.2; return ramp(t, W(21, 'închis') - 0.1, 0.8), ramp(t, t0 + 0.3, 0.9), ramp(t, t0 + 1.2, 0.9), ramp(t, t0 + 2.0, 0.9)


def gasmap(x, f, h):
    k = math.exp(-((x - FX) / 34.0) ** 2); o = abs(f); q = lerp(24 * o, h + (28.5 - h) * (0.25 + 0.7 * o), k)
    return FY - (q if f > 0 else -q)


def route(c, t, V, show_egr=1.0):
    z, cx, cy = V; rs = z ** -0.6
    c.save(); c.translate(540, 860); c.scale(z, z); c.translate(-cx, -cy)
    hf, hd, ht, he = heat(t); ph = at(_PH, t); eg = egr(t); th = math.radians(ang(t)); hh = 29.0 * math.sin(th)
    pipe(c, [(BX, FY + 70), (BX, CONY), (250, CONY), (250, 905), (75, 905)], 28, lerp(0.35, 1.0, show_egr))
    pipe(c, [(75, 1000), (75, 808), (140, 808)], 40, col=mix(GREY, BLU, 0.35)); pipe(c, [(227, 705), (227, 668), (60, 668), (60, 400), (190, 400)], 34, col=mix(GREY, BLU, 0.35))
    pipe(c, [(400, 380), (530, 380), (530, 668), (385, 668), (385, 715)], 34, col=mix(GREY, '#ff2a10', 0.75 * he))
    if he > 0.01: c.drawPath(path_of([(400, 380), (530, 380), (530, 668), (385, 668), (385, 715)]), P('#ff2a10', 0.35 * he, stroke=24, pe=skia.CornerPathEffect.Make(24)))
    # filtrul de aer
    rrect(c, 32, 990, 118, 1074, 10, P(mix(GREY, WHT, 0.4))); rrect(c, 37, 995, 113, 1069, 7, P(DARK)); c.drawPath(path_of([(44 + i * 9, 1002 if i % 2 else 1062) for i in range(8)]), P('#efe2b0', 0.95, stroke=4, join='miter'))
    # răcitorul gazelor recirculate
    ka = lerp(0.35, 1.0, show_egr); rrect(c, 202, 1070, 298, 1290, 12, P(mix(GREY, WHT, 0.35), ka)); rrect(c, 208, 1076, 292, 1284, 8, P('#12233f', ka))
    for i in range(5): c.drawLine(218 + i * 16, 1090, 218 + i * 16, 1270, P('#5c8fc4', ka, stroke=5))
    # aer, amestec
    dots(c, lambda s: P_AIR.at(s), 0, P_AIR.L, ph, 24, 1, BLU, 0.95, 4.2 * rs); dots(c, lambda s: (P_AIR.at(s)[0] + 9, P_AIR.at(s)[1]), 0, P_AIR.L - 10, ph + 11, 24, 2, BLU, 0.95, 4.2 * rs)
    dots(c, P_CH.at, 0, P_CH.L, ph, 22, 3, BLU, 0.95, 4.2 * rs, keep=lambda h: sm((h - eg * show_egr) / 0.1)); dots(c, P_CH.at, 0, P_CH.L, ph, 22, 3, EGR, 0.95, 4.2 * rs, keep=lambda h: 1 - sm((h - eg * show_egr) / 0.1))
    dots(c, P_EXH.at, 0, P_EXH.L, ph, 17, 4, GAS, 0.95, 4.4 * rs, soot=0.4)
    # motorul
    idx = int(t * 15) % 72
    if cy - 700 / z < 660: im_at(c, U.eng_img('A_motor', idx), EX - 80 * ES, EY - 360 * ES, ES)
    # turbina (planșele Blender, cu rotorul în rotație)
    c.save(); c.translate(TX - 1950 * TS, TY - 1010 * TS); c.scale(TS, TS)
    K.draw_img(c, 'T1_A', 1.0, 0, 0)
    a_ = at(_ANG, t)
    for key, n, per in (('LC', 10, 60.0), ('LT', 6, 36.0)):
        x0, y0 = K.CROPS[key][:2]; K.draw_img(c, K.loop_frame(key, n, per, a_), 0.5, x0 / 2, y0 / 2, fe=22, excl=K.bearing_excl)
    if ht > 0.01:
        c.save(); c.clipRect(skia.Rect.MakeLTRB(1160, 300, 2160, 1800)); p = skia.Paint(); p.setAlphaf(0.34 * ht); p.setColorFilter(skia.ColorFilters.Blend(P('#ff2a10').getColor(), skia.BlendMode.kSrcIn)); c.drawImage(K.img('T1_A'), 0, 0, K.SAMP, p); c.restore()
    c.restore()
    # filtrul de particule
    global _DPF
    if _DPF is None: _DPF = K._sk(cv2.cvtColor(cv2.imread(os.path.join(HERE, '..', 'blender_dpf', 'out', 'T2_sec.png'), cv2.IMREAD_UNCHANGED).astype(np.uint16).__floordiv__(_dv()).astype(np.uint8), cv2.COLOR_BGRA2RGBA))
    pipe(c, [(468, DY), (500, DY)], 58); pipe(c, [(698, FY), (745, FY)], 62); pipe(c, [(1020, FY), (1400, FY)], 63)
    ox, oy = dp(956 / 2, 39 / 2); im_at(c, _DPF, ox, oy, DS / 2, red=hd)
    ks = ramp(t, L(23) + 0.2, 3.4) if S6 <= t < S7 else 0.0
    if ks > 0.01:                                             # funinginea se adună în canale, de sus în jos
        x0, y0 = dp(868, 1032); x1, y1 = dp(1288, 1545); yy = lerp(y0, y1, 0.25 + 0.75 * ks)
        c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, yy), P(shader=lin(0, y0, 0, yy, [skia.Color4f(0.03, 0.02, 0.015, 0.92).toColor(), skia.Color4f(0.03, 0.02, 0.015, 0.0).toColor()], [0.55, 1.0]), a=0.55 + 0.45 * ks))
        for i in range(int(150 * ks)):
            c.drawCircle(lerp(x0 + 3, x1 - 3, h01(i, 1.7)), y0 + 2 + (yy - y0) * h01(i, 5.5) ** 2 * 0.9, 1.1 + 1.6 * h01(i, 8.1), P('#241810', 0.95))
    # clapeta
    if ks > 0.01 or z < 6: im_at(c, flap_im(flap_name(t)), FX - 750 * FS, FY - 686.4 * FS, FS)
    pr = max(ramp(t, W(11, 'presiune') - 0.4, 0.5) * (1 - ramp(t, L(12), 0.6)) * 0.8, hf)
    if pr > 0.01:
        cc = mix(Y, '#ff2a10', 1.0 if S6 <= t < S7 else 0.15); r_, g_, b_ = cc
        c.drawRect(skia.Rect.MakeLTRB(700, FY - 28, FX - 4, FY + 28), P(shader=lin(700, 0, FX - 4, 0, [skia.Color4f(r_, g_, b_, 0.25 if S6 <= t < S7 else 0.05).toColor(), skia.Color4f(r_, g_, b_, 0.72).toColor()]), a=pr * (0.8 + 0.2 * math.sin(t * 7))))
    # gazele: prin turbină și filtru, apoi pe țeavă sau pe conductă
    jam = 0.45 if S6 <= t < S7 else 0.0; sp = 21 - 8 * (hf if jam else 0)
    for j, (f, pl) in enumerate(zip(LANES, LP)):
        sd = pl.L * 0.56; o = j * 9.7; ph_ = ph + o; Lt = pl.L
        dots(c, pl.at, 0, sd, ph_, sp, j, GAS, 0.95, 3.3 * rs, soot=0.45); dots(c, pl.at, sd, Lt, ph_, sp, j, GASC, 0.95, 3.3 * rs)
        e = eg * show_egr
        dots(c, lambda s: (735 + s - Lt, gasmap(735 + s - Lt, f, hh)), Lt, Lt + 420, ph_, sp, j, GASC, 0.95, 3.3 * rs, keep=lambda h: sm((h - max(e, jam)) / 0.1))
        if show_egr > 0.01: dots(c, lambda s: EP[j].at(s - Lt), Lt, Lt + EP[j].L, ph_, sp, j, EGR, 0.95 * show_egr, 3.1 * rs, keep=lambda h: 1 - sm((h - e) / 0.1))
    c.restore()


_DPF = None
def _dv(): return 257 if cv2.imread(os.path.join(HERE, '..', 'blender_dpf', 'out', 'T2_sec.png'), cv2.IMREAD_UNCHANGED).dtype == np.uint16 else 1


def wp(V, x, y): z, cx, cy = V; return 540 + (x - cx) * z, 860 + (y - cy) * z


V0, VF, VF2 = (1.0, 540, 860), (3.5, 872, 1300), (2.75, 838, 1318)
VK = [(0, V0), (E(3) - 0.5, V0), (L(4) + 0.7, VF), (L(6) + 0.2, VF), (L(6) + 1.6, V0), (L(9) - 0.5, V0), (L(9) + 0.2, V0), (L(9) + 1.6, (1.75, 700, 1190)), (L(10) - 0.2, (1.75, 700, 1190)), (L(10) + 1.0, VF2),
      (W(11, 'împinge') - 0.2, VF2), (W(11, 'împinge') + 1.3, V0), (S5, V0), (S5 + .01, VF), (L(18) - 0.2, VF), (L(18) + 1.0, V0), (S6, V0), (S6 + .01, VF), (W(21, 'Motorul') - 0.2, VF), (W(21, 'Motorul') + 1.1, V0),
      (L(23) - 0.3, V0), (L(23) + 0.9, (2.7, 610, 1050)), (L(24) - 0.3, (2.7, 610, 1050)), (L(24) + 0.9, (2.65, 315, 778)), (S7, (2.65, 315, 778)), (S7 + .01, V0), (END + 20, V0)]


def view(t):
    if t <= VK[0][0]: return VK[0][1]
    for (t0, a), (t1, b) in zip(VK, VK[1:]):
        if t <= t1: return K.interp_view(a, b, eio((t - t0) / max(1e-6, t1 - t0)))
    return VK[-1][1]


def lab(c, s, ax, ay, lx, ly, a, side='r', col=WHT, dot=Y, size=29):
    """side='r': caseta începe la lx; 'l': se termină la lx. Linia pleacă mereu din marginea dinspre punct."""
    if a <= 0.01: return
    w = tw(s, size, 'm8') + 28; x0 = lx if side == 'r' else lx - w; x1 = x0 + w; ym = ly - size * 0.35
    ex = x0 if ax < x0 else x1 if ax > x1 else ax; ey = ym if ex in (x0, x1) else (ly + size * 0.45 if ay > ly else ly - size * 1.15)
    c.drawLine(ex, ey, ax, ay, P(dot, a, stroke=3)); c.drawCircle(ax, ay, 8, P(dot, a)); c.drawCircle(ax, ay, 14, P(dot, a * 0.8, stroke=2.5))
    rrect(c, x0, ly - size * 1.15, x1, ly + size * 0.45, 12, P('#0b1424', a * 0.92)); rrect(c, x0, ly - size * 1.15, x1, ly + size * 0.45, 12, P(dot, a * 0.8, stroke=2.5)); txt(c, s, x0 + 14, ly, size, 'm8', col, a)


# ------------------------------------------------------------------ piese de interfață
ENG_ICON = [(-46, -6), (-34, -6), (-34, -22), (-12, -22), (-12, -32), (-22, -32), (-22, -41), (14, -41), (14, -32), (4, -32), (4, -22), (20, -22), (30, -10), (38, -10), (38, -20), (48, -20), (48, 26), (38, 26), (38, 14), (30, 14), (30, 28), (-10, 28), (-22, 14), (-34, 14), (-34, 6), (-46, 6)]


def engine_lamp(c, x, y, s, on, t=0.0):
    pts = [(x + px * s, y + py * s) for px, py in ENG_ICON]; col = mix('#33405a', '#ffa51a', on)
    if on > 0.01: c.drawPath(path_of(pts, True), P('#ffa51a', 0.55 * on * (0.75 + 0.25 * math.sin(t * 5)), stroke=16 * s, blur=16 * s))
    c.drawPath(path_of(pts, True), P(col, 1.0, stroke=6 * s))


def panel(c, x0, y0, x1, y1, a=1.0, col=WHT, k=0.3, fill='#0b1424', r=26):
    rrect(c, x0, y0, x1, y1, r, P(fill, a * 0.95)); rrect(c, x0, y0, x1, y1, r, P(col, a * k, stroke=3))


def gauge(c, ox, oy, r, v, a, title, hi='MULT', lo='PUȚIN', box=True, col=None):
    """cadran: verde la valori mici, roșu la valori mari"""
    if a <= 0.01: return
    if box: panel(c, ox - r - 44, oy - r - 50, ox + r + 44, oy + 78, a)
    R_ = skia.Rect.MakeLTRB(ox - r, oy - r, ox + r, oy + r)
    for z0, z1, cc in ((0, .4, GRN), (.4, .68, Y), (.68, 1, RED)):
        p = skia.Path(); p.addArc(R_, 180 + 180 * z0 + 1, 180 * (z1 - z0) - 2); c.drawPath(p, P(cc, a, stroke=18, cap='butt'))
    an = math.radians(180 + 180 * cl(v)); cc = GRN if v < .4 else Y if v < .68 else RED
    c.drawLine(ox, oy, ox + math.cos(an) * (r - 26), oy + math.sin(an) * (r - 26), P(cc, a, stroke=10)); c.drawCircle(ox, oy, 15, P(WHT, a))
    txt(c, title, ox, oy + 54, 30, 'm8', WHT, a, 'c')


def cluster(c, y0, y1, a, t, lamp, rpm=0.13, spd=0.0, tag=None, tcol=GRN):
    if a <= 0.01: return
    panel(c, 60, y0, 1020, y1, a, fill='#070d18', r=60, k=0.45); m = (y0 + y1) / 2 + 6; r = min(178, (y1 - y0) * 0.40)
    for ox, v, nm, n, st in ((262, rpm, 'TURAȚIE × 1000', 6, 1), (818, spd, 'KM/H', 6, 40)):
        c.drawCircle(ox, m, r + 10, P('#121c2e', a)); arc = skia.Path(); arc.addArc(skia.Rect.MakeLTRB(ox - r, m - r, ox + r, m + r), 140, 260); c.drawPath(arc, P(WHT, 0.8 * a, stroke=5, cap='butt'))
        for k in range(n + 1):
            an = math.radians(140 + 260 * k / n); c.drawLine(ox + math.cos(an) * (r - 20), m + math.sin(an) * (r - 20), ox + math.cos(an) * r, m + math.sin(an) * r, P(WHT, a, stroke=5))
            txt(c, str(k * st), ox + math.cos(an) * (r - 46), m + math.sin(an) * (r - 46) + 9, 26, 'm8', WHT, a * 0.9, 'c')
        an = math.radians(140 + 260 * v); c.drawLine(ox, m, ox + math.cos(an) * (r - 34), m + math.sin(an) * (r - 34), P(RED, a, stroke=8)); c.drawCircle(ox, m, 18, P('#2a3550', a)); txt(c, nm, ox, m + r * 0.86, 20, 'm8', WHT, a * 0.7, 'c')
    if a > 0.5: engine_lamp(c, 540, m - 34, 1.15, lamp, t)
    # alți martori, stinși
    off = '#2b374e'
    c.drawCircle(500, m + 74, 20, P(off, a, stroke=5)); c.drawLine(500, m + 63, 500, m + 77, P(off, a, stroke=5)); c.drawCircle(500, m + 85, 2.5, P(off, a))
    c.drawPath(path_of([(556, m + 60), (556, m + 92), (606, m + 92), (606, m + 60)]), P(off, a, stroke=5)); c.drawPath(path_of([(566, m + 74), (596, m + 74)]), P(off, a, stroke=5))
    if tag: chip(c, tag[0], a * tag[1], y=y1 + 8, col=tcol, size=34)


def tester(c, x0, y0, x1, y1, a, rows, t):
    if a <= 0.01: return
    rrect(c, x0 - 26, y0 - 26, x1 + 26, y1 + 26, 40, P('#2a3346', a)); rrect(c, x0 - 26, y0 - 26, x1 + 26, y1 + 26, 40, P('#5b6a84', a, stroke=4)); rrect(c, x0, y0, x1, y1, 16, P('#0a1830', a))
    c.drawRect(skia.Rect.MakeLTRB(x0, y0 + 12, x1, y0 + 66), P('#16325e', a)); txt(c, 'TESTER DE DIAGNOZĂ', x0 + 28, y0 + 52, 30, 'm8', CY, a)
    for i, (s, ar, err) in enumerate(rows):
        yy = y0 + 130 + i * 78; ar *= a
        if ar <= 0.01: continue
        if err:
            pu = 0.75 + 0.25 * math.sin(t * 6); rrect(c, x0 + 16, yy - 46, x1 - 16, yy + 66, 14, P('#5a1510', ar * 0.95)); rrect(c, x0 + 16, yy - 46, x1 - 16, yy + 66, 14, P(RED, ar * pu, stroke=4))
            txt(c, 'Clapetă de evacuare', x0 + 40, yy + 2, 42, 'm9', WHT, ar); txt(c, 'eroare memorată', x0 + 40, yy + 46, 34, 'm8', '#ffb3a8', ar)
        else:
            txt(c, s, x0 + 40, yy, 34, 'm7', WHT, ar * 0.85); txt(c, 'fără erori', x1 - 40, yy, 30, 'm7', GRN, ar, 'r')


def ext(c, name, x, y, s, a):
    """piesa întreagă; (x, y) = centrul cadrului randat 1500 × 1300"""
    if a > 0.01: im_at(c, flap_im(name), x - 750 * s, y - 650 * s, s, a)


# ------------------------------------------------------------------ scenele
def draw_hook(c, t, a):
    if a <= 0.003: return
    c.saveLayerAlpha(None, int(a * 255))
    cluster(c, 300, 740, 1.0, t, 0.0, rpm=0.30 + 0.004 * math.sin(t * 9), spd=0.30, tag=('Niciun martor aprins', ramp(t, W(0, 'niciun') - 0.2, 0.3)))
    kt = 1.0
    c.save(); c.translate(0, 90 * (1 - eout(kt)))
    te = W(0, 'eroare') - 0.2
    tester(c, 120, 930, 960, 1400, kt, [('Frâne', ramp(t, te - 0.7, 0.2), 0), ('Airbag', ramp(t, te - 0.4, 0.2), 0), ('', ramp(t, te, 0.25), 1)], t); c.restore()
    ks = 1 - ramp(t, te - 0.85, 0.2)
    if ks > 0.01:
        txt(c, 'Se citesc erorile' + '.' * (int(t * 3) % 4), 160, 1130, 42, 'm8', WHT, ks); rrect(c, 160, 1180, 920, 1206, 13, P('#16325e', ks)); rrect(c, 160, 1180, 160 + 760 * max(0.04, cl(t / (te - 0.7))), 1206, 13, P(CY, ks))
    kq = ramp(t, te + 0.7, 0.4)
    if kq > 0.01: txt(c, '?', 540, 895 + 6 * math.sin(t * 4), 130 * (1 + 0.3 * (1 - eout(kq))), 'anton', Y, kq, 'c', shadow=12)
    c.restore()


def draw_part(c, t, a):
    if a <= 0.003: return
    c.saveLayerAlpha(None, int(a * 255))
    k = eio(cl((t - (L(2) - 0.4)) / 0.9)); s = lerp(0.70, 0.50, k) * (1 + 0.03 * ramp(t, L(1), 3)); x, y = lerp(540, 540, k), lerp(840, 640, k)
    c.drawCircle(x, y, 560 * s, P('#2c5a9a', 0.28, blur=90)); ext(c, 'ext_new', x + 40 * s, y, s, 1.0)
    chip(c, 'Clapeta de evacuare', ramp(t, L(1), 0.4) * (1 - k), y=1400, col=Y, size=52)
    for i, (q, t0) in enumerate((('Ce face?', W(2, 'ce') - 0.1), ('De ce nu vă anunță bordul?', W(2, 'anunță') - 0.6), ('De ce nu este bine să o lăsați așa?', W(2, 'bine') - 0.6))):
        ai = ramp(t, t0, 0.35); chip(c, q, ai, y=1110 + i * 118 + 24 * (1 - ai), col=(CY, Y, RED)[i], size=(46, 44, 42)[i])
    c.restore()


def ecu_panel(c, t, a, title, rows, x0=580, y0=270, x1=1040, y1=640):
    """panou în colțul din dreapta sus: rows = [(text, culoare, alpha)]"""
    if a <= 0.01: return
    panel(c, x0, y0, x1, y1, a, col=CY, k=0.5); txt(c, title, x0 + 26, y0 + 50, 25, 'm9', CY, a)
    for i, (s, col, ai) in enumerate(rows): txt(c, s, x0 + 26, y0 + 104 + i * 46, 30, 'm8', col, a * ai)


def posgraph(c, x0, y0, x1, y1, t, real, req, a, span=3.2, tmin=-1e9, bad=0.0):
    if a <= 0.01: return
    c.drawLine(x0, y1, x1, y1, P(WHT, 0.5 * a, stroke=3)); c.drawLine(x0, y0, x0, y1, P(WHT, 0.5 * a, stroke=3))
    N = 90; ts = [t - span + span * i / N for i in range(N + 1)]; ts = [q for q in ts if q >= tmin]
    X = lambda q: x1 - (t - q) / span * (x1 - x0) * 0.97; Yy = lambda v: y1 - 10 - (y1 - y0 - 20) * v
    if len(ts) < 2: return
    A = [(X(q), Yy(req(q))) for q in ts]; B = [(X(q), Yy(real(q))) for q in ts]
    if bad > 0.01: c.drawPath(path_of(A + B[::-1], True), P(RED, 0.38 * a * bad))
    c.drawPath(path_of(A), P(CY, a, stroke=7)); c.drawPath(path_of(B), P(Y, a, stroke=5)); c.drawCircle(*A[-1], 9, P(CY, a)); c.drawCircle(*B[-1], 8, P(Y, a))


def hbar(c, x0, x1, y, v, a, title, col, h=34):
    if a <= 0.01: return
    txt(c, title, x0, y - 14, 29, 'm8', WHT, a); rrect(c, x0, y, x1, y + h, h / 2, P('#1a2740', a)); rrect(c, x0, y, x0 + max(h, (x1 - x0) * cl(v)), y + h, h / 2, P(col, a)); rrect(c, x0, y, x1, y + h, h / 2, P(WHT, a * 0.35, stroke=2.5))


def draw_route(c, t, a):
    if a <= 0.003: return
    c.saveLayerAlpha(None, int(a * 255))
    V = view(t); kE = 0.0 if t < W(7, 'înapoi') - 1.2 else ramp(t, W(7, 'înapoi') - 1.0, 0.8); route(c, t, V, kE)
    q = lambda x, y: wp(V, x, y); FL = q(FX, FY)
    def l(s, x, y, lx, ly, al, side='r', col=WHT, dot=Y, size=30): lab(c, s, *q(x, y), lx, ly, al, side, col=col, dot=dot, size=size)
    # S2: unde se află
    if t < L(8):
        w = 1 - ramp(t, E(3) - 0.6, 0.5); t0 = L(3) - 0.2
        l('Motor', 440, 330, 600, 330, ramp(t, t0 + 0.1, 0.3) * w); l('Turbină', 400, 770, 640, 560, ramp(t, t0 + 0.5, 0.3) * w)
        l('Catalizator', 640, 960, 810, 860, ramp(t, t0 + 0.9, 0.3) * w); l('Filtru de particule', 640, 1090, 740, 1010, ramp(t, t0 + 1.3, 0.3) * w)
        kc = win(t, L(3) - 0.1, E(3) - 0.4, 0.3, 0.3); ring(c, FL[0], FL[1] - 30, 108, Y, kc, t); chip(c, 'Clapeta de evacuare', kc, y=1508, col=Y, size=42)
        k4 = win(t, L(4) + 0.6, L(6) + 0.1, 0.4, 0.3)
        l('Motor electric', FX - 10, FY - 88, 60, 560, k4); l('Discul', FX - 12, FY - 2, 60, 1330, k4, dot=Y); l('Axul', FX + 1, FY + 7, 1020, 1330, k4, 'l')
        kw = win(t, W(4, 'calculatorul') - 0.3, L(6), 0.4, 0.3)
        if kw > 0.01:                                         # calculatorul comandă motorul
            x1, y1 = q(FX + 90, FY - 120); panel(c, 620, 270, 1020, 400, kw, col=CY, k=0.7); txt(c, 'CALCULATORUL', 820, 326, 32, 'm9', CY, kw, 'c'); txt(c, 'MOTORULUI', 820, 368, 32, 'm9', CY, kw, 'c')
            c.drawLine(x1, 400, x1, y1, P(CY, 0.8 * kw, stroke=5))
            for i in range(4): u = (t * 1.3 + i / 4) % 1; c.drawCircle(x1, lerp(400, y1, u), 8, P(WHT, kw))
        chip(c, 'Deschisă: gazele ies liber', win(t, W(5, 'deschisă') - 0.2, W(5, 'închide') - 0.4, 0.3, 0.3), y=1500, col=GRN, size=42)
        chip(c, 'Închisă parțial: gazele sunt frânate', win(t, W(5, 'închide') - 0.2, L(6) + 0.1, 0.3, 0.3), y=1500, col=Y, size=40)
        k6 = win(t, L(6) + 0.3, L(7) - 0.1, 0.4, 0.3)
        if k6 > 0.01:
            panel(c, 570, 280, 1040, 500, k6); kx, ko = ramp(t, W(6, 'zgomotul') - 0.1, 0.3) * k6, ramp(t, W(6, 'poluare') - 0.3, 0.3) * k6
            cross(c, 622, 350, kx, d=16, w=8); txt(c, 'Zgomot', 664, 364, 42, 'm8', WHT, kx); check(c, 622, 440, ko, r=24); txt(c, 'Poluare', 664, 454, 42, 'm8', WHT, ko)
        k7 = ramp(t, W(7, 'înapoi') - 0.3, 0.4); chip(c, 'O parte din gaze se întoarce în admisie', win(t, W(7, 'înapoi') - 0.3, L(8), 0.4, 0.2), y=1508, col=EGR, size=38)
        l('Recirculare de gaze', 250, 1180, 330, 1010, k7 * 0, col=EGR)
        l('Răcitor', 298, 1180, 335, 1240, k7, col=EGR, dot=EGR, size=27); l('Aer proaspăt', 75, 1070, 14, 1130, k7, col=BLU, dot=BLU, size=22); l('Spre admisie', 60, 520, 575, 330, 0)
        return c.restore()
    # S3: rolul
    if t < S5:
        k9 = win(t, L(9) + 1.2, L(10) - 0.1, 0.4, 0.3); tk = q(BX, FY)
        l('Gaze cu funingine', 625, 938, 60, 420, k9, dot=HOT); l('Filtrul de particule', 640, 1090, 1020, 640, k9, 'l'); ring(c, tk[0], tk[1], 74, EGR, ramp(t, W(9, 'după') - 0.2, 0.3) * k9, t)
        l('Gaze curate', BX + 10, FY + 45, 1020, 1390, ramp(t, W(9, 'curate') - 0.3, 0.3) * k9, 'l', col=EGR, dot=EGR, size=34)
        chip(c, 'Luate de după filtrul de particule', k9, y=1500, col=EGR, size=40)
        chip(c, 'Clapeta deschisă: gazele ies pe țeavă', win(t, L(10) + 0.4, W(11, 'închide') - 0.2, 0.3, 0.3), y=1500, col=Y, size=38)
        k11 = win(t, W(11, 'închide') - 0.1, W(11, 'împinge') - 0.2, 0.3, 0.3)
        l('Ușoară presiune', 830, FY - 14, 60, 480, ramp(t, W(11, 'presiune') - 0.4, 0.3) * k11, col=Y, size=36); chip(c, 'Clapeta se închide puțin', k11, y=1500, col=Y, size=42)
        l('Conducta spre admisie', BX, FY + 66, 60, 1330, win(t, L(10) + 0.8, W(11, 'împinge') - 0.2, 0.3, 0.3), col=EGR, dot=EGR, size=32)
        kr = ramp(t, W(11, 'împinge') + 1.0, 0.4)
        chip(c, 'Recirculare de gaze, de joasă presiune', kr * (1 - ramp(t, L(12) - 0.1, 0.3)), y=1508, col=EGR, size=38)
        l('Răcitor', 298, 1180, 335, 1240, kr, col=EGR, dot=EGR, size=27); l('Aer proaspăt', 75, 1070, 14, 1130, kr, col=BLU, dot=BLU, size=22); l('Clapeta', FX + 20, FY - 70, 1040, 1170, kr, 'l', size=27)
        kg = ramp(t, L(12) - 0.1, 0.4)
        if kg > 0.01:
            panel(c, 575, 270, 1045, 620, kg, col=CY, k=0.5); txt(c, 'CALCULATORUL MOTORULUI', 600, 318, 27, 'm9', CY, kg); txt(c, 'poziția clapetei', 600, 356, 27, 'm7', WHT, kg)
            posgraph(c, 605, 380, 1020, 590, t, lambda x: ang(x) / 84, lambda x: ang(x) / 84, kg, tmin=L(11))
        chip(c, 'Poziția se schimbă tot timpul', win(t, L(12) + 0.3, L(13), 0.4, 0.2), y=1508, col=CY, size=40)
    # S5: blocată pe deschis
    elif t < S6:
        kz = win(t, L(17), L(18) + 0.1, 0.3, 0.3); l('Ax înțepenit de depuneri', FX + 1, FY + 6, 60, 560, 0); stamp(c, 'BLOCATĂ PE DESCHIS', 540, 420, RED, kz, size=84, rot=-3)
        l('Depuneri și rugină pe ax', FX + 2, FY - 6, 1020, 1330, ramp(t, L(17) + 0.7, 0.3) * kz, 'l', col=HOT, dot=HOT, size=34); chip(c, 'Mașina pare că merge normal', ramp(t, W(17, 'mașina') - 0.2, 0.3) * kz, y=1500, col=Y, size=42)
        ke = ramp(t, W(18, 'împinse') - 0.4, 0.4); ex = q(520, CONY); cross(c, ex[0], ex[1], ke, d=24); cross(c, *q(250, 985), ke, d=22)
        chip(c, 'Conducta de recirculare rămâne goală', ke * (1 - ramp(t, W(18, 'arderea') - 0.3, 0.2)), y=1508, col=RED, size=38)
        ecu_panel(c, t, ramp(t, L(19) - 0.1, 0.3), 'CALCULATORUL MOTORULUI', [('Recirculare cerută: DA', WHT, 1), ('Recirculare reală: NU', RED, ramp(t, W(19, 'recircularea') - 0.2, 0.3))], y1=450)
        chip(c, 'Recirculare insuficientă', ramp(t, W(19, 'nu') - 0.3, 0.3), y=1508, col=RED, size=42)
    # S6: blocată pe închis
    elif t < S7:
        kz = win(t, L(21), W(21, 'Motorul'), 0.3, 0.3); stamp(c, 'BLOCATĂ PE ÎNCHIS', 540, 420, RED, kz, size=84, rot=-3)
        l('Trecere aproape închisă', FX + 4, FY - 24, 1020, 1330, ramp(t, L(21) + 0.6, 0.3) * kz, 'l', col=RED, dot=RED, size=34); chip(c, 'Mai grav', ramp(t, W(21, 'grav') - 0.3, 0.3) * kz, y=1500, col=RED, size=48)
        chip(c, 'Evacuare strangulată', win(t, W(21, 'Motorul') + 0.6, W(22, 'Mașina') - 0.1, 0.4, 0.3), y=1508, col=RED, size=42)
        k2 = win(t, L(22) - 0.1, L(23) - 0.1, 0.4, 0.3); km = ramp(t, W(22, 'Mașina') - 0.2, 0.4)
        if k2 > 0.01:
            panel(c, 575, 260, 1045, 650, k2, col=RED, k=0.6); hbar(c, 605, 1015, 325, lerp(.25, .92, ramp(t, W(22, 'Presiunea') - 0.1, 2.2)), k2, 'Presiune în evacuare', RED)
            hbar(c, 605, 1015, 425, lerp(.35, .95, ramp(t, W(22, 'temperatura') - 0.1, 2.2)), k2, 'Temperatură', HOT)
            cross(c, 625, 520, km * k2, d=13, w=7); txt(c, 'Putere scăzută', 660, 532, 34, 'm8', WHT, km * k2); kc = ramp(t, W(22, 'consumă') - 0.2, 0.3) * k2; cross(c, 625, 592, kc, d=13, w=7); txt(c, 'Consum mai mare', 660, 604, 34, 'm8', WHT, kc)
        chip(c, 'Mașina trage greu și consumă mai mult', win(t, W(22, 'Mașina'), L(23) - 0.1, 0.4, 0.3), y=1508, col=RED, size=38)
        k3 = win(t, L(23) + 0.7, L(24) - 0.1, 0.3, 0.3); l('Funingine adunată', 590, 1060, 60, 1330, k3, col=RED, dot=RED, size=34); chip(c, 'Se încarcă repede, se regenerează prost', k3, y=1500, col=RED, size=38)
        panel(c, 600, 268, 1046, 390, k3, col=RED, k=0.6); hbar(c, 630, 1016, 330, lerp(.3, .96, ramp(t, L(23) + 0.2, 3.4)), k3, 'Încărcarea filtrului', RED)
        k4 = ramp(t, L(24) + 0.8, 0.4)
        if k4 > 0.01:                                         # contrapresiunea împinge înapoi în turbină
            for i in range(3):
                u = (t * 0.9 + i / 3) % 1; x, y = q(lerp(505, 440, u), 786); darrow(c, x + 60, y, x - 40, y, RED, k4 * math.sin(u * math.pi), w=20, hd=50)
        l('Roata de turbină', 418, 775, 1020, 420, k4, 'l', size=34); l('Contrapresiune', 470, 800, 1020, 1290, k4, 'l', col=RED, dot=RED, size=36); chip(c, 'Turbina se uzează', ramp(t, W(24, 'uzează') - 0.9, 0.3), y=1500, col=RED, size=48)
    # S7: clapeta nouă
    else:
        k = ramp(t, L(29) + 0.1, 0.4); l('Clapetă nouă', FX + 20, FY - 80, 1040, 1150, k, 'l', col=GRN, dot=GRN, size=34)
        gauge(c, 830, 470, 130, 0.22 + 0.02 * math.sin(t * 2), k, 'Oxizi de azot')
        chip(c, 'Schimbată cât este doar o eroare în diagnoză', win(t, W(29, 'eroare') - 0.5, W(29, 'protejați') - 0.1, 0.3, 0.3), y=1508, col=Y, size=34)
        chip(c, 'Filtrul, turbina și motorul sunt protejate', ramp(t, W(29, 'protejați') + 0.1, 0.4), y=1508, col=GRN, size=36)
        for (x, y, r), t0 in (((600, 1050, 118), W(29, 'filtrul')), ((310, 790, 128), W(29, 'turbina')), ((300, 460, 150), W(29, 'motorul'))):
            kk = ramp(t, t0 - 0.1, 0.3); ring(c, x, y, r, GRN, kk, t); check(c, x + r * 0.72, y - r * 0.72, kk, r=34)
    c.restore()


TH = U.A_AN['D_cilindru']['thetas']


def draw_cyl(c, t, a):
    if a <= 0.003: return
    c.saveLayerAlpha(None, int(a * 255))
    s5 = t > S5; v = (1.0, 540, 1010 + (18 * ramp(t, L(8), 7) if not s5 else 0))
    kc = ramp(t, W(8, 'temperează') - 0.4, 1.8) if not s5 else 1 - ramp(t, W(18, 'arderea') - 0.1, 1.8)      # 1 = arderea temperată
    tf = t - (W(18, 'arderea') + 0.3 if s5 else W(8, 'temperează') + 0.2) + 54 / 10 + 91 / 10     # arderea din randare (cadrul 54) cade pe cuvânt
    U.draw_eng(c, 'D_cilindru', tf, v, fps=10.0); hot = 1 - kc
    th = TH[int(tf * 10) % 91] % 720; fi = math.radians(th - 180); crown = 1140 + 250 * (1 - math.cos(fi)) + 38 * math.sin(fi) ** 2       # planul de sus al pistonului
    burn = ramp(th, 534, 10) * (1 - ramp(th, 640, 60))
    bx0, bx1 = U.epos(v, 318, 0)[0], U.epos(v, 756, 0)[0]; by0 = U.epos(v, 0, 1140)[1]; by1 = U.epos(v, 0, crown)[1]
    cv = skia.Path(); cv.addRect(skia.Rect.MakeLTRB(bx0, by0 - 6, bx1, by1 + 8)); cv.addRoundRect(skia.Rect.MakeLTRB((bx0 + bx1) / 2 - 122, by1 - 40, (bx0 + bx1) / 2 + 122, by1 + 78), 42, 42)
    c.save(); c.clipPath(cv, True); hh = by1 + 70 - by0; cx = (bx0 + bx1) / 2
    for j in range(16 if burn > 0.01 else 0):                 # flacăra
        fl = 0.55 + 0.45 * math.sin(t * (11 + j * 2.1) + j * 2); r = (60 + 80 * h01(j, 2.2)) * (0.75 + 0.35 * fl) * lerp(0.72, 1.35, hot)
        x = cx + (h01(j, 5.1) - 0.5) * 330; y = by0 + hh * h01(j, 7.7)
        c.drawCircle(x, y, r, P(mix('#ff9a4a', '#ff3a10', hot), burn * lerp(0.16, 0.42, hot) * fl, blur=30)); c.drawCircle(x, y, r * 0.45, P(mix('#ffc890', '#fff2c8', hot), burn * lerp(0.14, 0.6, hot) * fl, blur=14))
    ke = ramp(t, L(8) + 0.1, 0.8) if not s5 else 0.0
    for j in range(46 if ke > 0.01 else 0):                   # gazele recirculate din cilindru
        x = lerp(bx0 + 18, bx1 - 18, h01(j, 1.1)) + 12 * math.sin(t * 1.7 + j); y = by0 + 8 + (hh - 16) * h01(j, 3.7); c.drawCircle(x, y, 8, P('#4f8f2a', 0.95 * ke * ramp(ke, h01(j, 6.6) * 0.7, 0.3))); c.drawCircle(x, y, 6, P(EGR, 0.95 * ke * ramp(ke, h01(j, 6.6) * 0.7, 0.3)))
    c.restore()
    lab(c, 'Gaze recirculate: nu mai ard', bx0 + 110, by0 + hh * 0.5, 60, 860, ke * ramp(t, L(8) + 0.4, 0.3), 'r', col=EGR, dot=EGR, size=32)
    if not s5: chip(c, 'Ardere mai puțin fierbinte', win(t, W(8, 'temperează') - 0.1, W(8, 'oxizii') - 0.1, 0.3, 0.3), y=1500, col=Y, size=42); chip(c, 'Oxizii de azot scad', ramp(t, W(8, 'oxizii') - 0.1, 0.3), y=1500, col=GRN, size=46)
    else: chip(c, 'Ardere mai fierbinte', win(t, W(18, 'arderea') + 0.1, W(18, 'oxizii') - 0.1, 0.3, 0.2), y=1500, col=RED, size=46); chip(c, 'Emisii crescute', ramp(t, W(18, 'oxizii') - 0.1, 0.3), y=1500, col=RED, size=46)
    kn = ramp(t, W(18, 'oxizii') - 1.0, 1.6) if s5 else ramp(t, W(8, 'scad') - 0.3, 1.6)
    c.drawRect(skia.Rect.MakeLTRB(0, 1520, W_, H_), P(shader=lin(0, 1520, 0, 1720, [skia.Color4f(0.016, 0.03, 0.055, 0.0).toColor(), skia.Color4f(0.016, 0.03, 0.055, 1.0).toColor()])))
    gauge(c, 815, 1330, 150, lerp(.24, .9, kn) if s5 else lerp(.86, .24, kn), ramp(t, (L(8) if not s5 else W(18, 'arderea') - 0.2), 0.4), 'Oxizi de azot')
    c.restore()


T14 = W(14, 'nu') - 0.5
def req_(t): return 0.5 + 0.30 * math.sin(t * 2.1) + 0.12 * math.sin(t * 4.7 + 1)
def real_(t):
    if t < T14: return req_(t - 0.03)
    return lerp(req_(T14), req_(t), 0.12)


def draw_ecu(c, t, a):
    if a <= 0.003: return
    c.saveLayerAlpha(None, int(a * 255))
    # calculatorul
    rrect(c, 280, 262, 800, 400, 18, P('#6f7b8d')); rrect(c, 286, 268, 794, 394, 14, P(shader=lin(0, 268, 0, 394, ['#3a4557', '#1d2635'])))
    for i in range(9): c.drawLine(330 + i * 52, 278, 330 + i * 52, 304, P('#77849a', 1, stroke=6))
    txt(c, 'CALCULATORUL MOTORULUI', 540, 362, 27, 'm9', WHT, 1.0, 'c')
    kb = ramp(t, T14, 0.4)
    panel(c, 60, 440, 1020, 860, col=mix(CY, RED, kb), k=0.6)
    c.drawLine(96, 484, 146, 484, P(CY, stroke=8)); txt(c, 'poziția cerută', 162, 495, 32, 'm8', CY, ramp(t, W(13, 'cere') - 0.6, 0.3)); c.drawLine(520, 484, 570, 484, P(Y, stroke=8)); txt(c, 'poziția reală a clapetei', 586, 495, 32, 'm8', Y, ramp(t, W(13, 'reală') - 0.7, 0.3))
    posgraph(c, 100, 530, 985, 830, t, real_, req_, 1.0, span=4.0, bad=kb); stamp(c, 'NU SE POTRIVESC', 560, 790, RED, win(t, W(14, 'potrivesc') - 0.3, L(15) + 0.3, 0.3, 0.3), size=58, rot=-3)
    # memoria și bordul
    k1 = ramp(t, W(14, 'memorează') - 0.2, 0.3); back = ramp(t, L(16) - 0.2, 0.4)
    k2 = ramp(t, W(15, 'repetă') - 0.2, 0.3) * (1 - back); k3 = ramp(t, W(15, 'confirmă') - 0.2, 0.3) * (1 - back); hi = ramp(t, W(16, 'diagnoza') - 0.2, 0.3)
    panel(c, 60, 900, 540, 1300, col=mix(WHT, GRN, hi), k=0.35 + 0.5 * hi); txt(c, 'MEMORIA', 92, 956, 32, 'm9', CY); txt(c, 'CALCULATORULUI', 92, 992, 32, 'm9', CY)
    for i, (s, k) in enumerate((('Eroare memorată', k1), ('S-a repetat', k2), ('Confirmată', k3))):
        yy = 1070 + i * 78; c.drawCircle(114, yy - 12, 24, P('#33405a', 1, stroke=4)); check(c, 114, yy - 12, k, r=24, col=(Y, HOT, RED)[i]); txt(c, s, 154, yy, 34, 'm8', mix('#5a6780', WHT, k))
    panel(c, 560, 900, 1020, 1300, col=mix(WHT, Y, k3), k=0.35 + 0.5 * k3); txt(c, 'BORDUL MAȘINII', 790, 956, 32, 'm9', CY, 1, 'c'); engine_lamp(c, 790, 1112, 2.0, k3, t)
    txt(c, 'martor stins', 790, 1256, 36, 'm8', WHT, 0.85 * (1 - k3), 'c'); txt(c, 'martor aprins', 790, 1256, 36, 'm8', '#ffa51a', k3, 'c')
    chip(c, 'Cerut și real, comparate permanent', win(t, L(13) + 0.5, L(14) - 0.1, 0.4, 0.3), y=1420, col=CY, size=40)
    chip(c, 'Se aprinde abia după confirmare', win(t, W(15, 'aprinde') - 0.2, L(16) - 0.2, 0.3, 0.3), y=1420, col=Y, size=42)
    chip(c, 'Diagnoza vede deja problema', win(t, W(16, 'diagnoza') - 0.1, W(16, 'Eroarea') - 0.1, 0.3, 0.3), y=1420, col=GRN, size=42)
    chip(c, 'Un avertisment primit din timp', ramp(t, W(16, 'Eroarea'), 0.4), y=1420, col=Y, size=44)
    c.restore()


def draw_cons(c, t, a):
    if a <= 0.003: return
    c.saveLayerAlpha(None, int(a * 255))
    k0 = ramp(t, W(20, 'aprinde') - 0.1, 0.4); cluster(c, 300, 740, 1.0, t, k0, rpm=0.30 + 0.004 * math.sin(t * 9), spd=0.33)
    ring(c, 540, 492, 92, Y, k0, t)
    for i, (s, t0) in enumerate((('Martorul de motor se aprinde', W(20, 'martorul') - 0.2), ('Puterea poate fi limitată', W(20, 'limita') - 0.4), ('Probleme la inspecția tehnică', W(20, 'probleme') - 0.3))):
        k = ramp(t, t0, 0.35); yy = 880 + i * 150
        if k > 0.01: panel(c, 90 - 40 * (1 - k), yy - 62, 990 - 40 * (1 - k), yy + 56, k, col=RED, k=0.75); cross(c, 158, yy - 3, k, d=20, w=9); txt(c, s, 214, yy + 14, 46, 'm8', WHT, k)
    chip(c, 'Clapetă blocată pe deschis', ramp(t, L(20) + 0.2, 0.4), y=1400, col=Y, size=42)
    c.restore()


def draw_ext(c, t, a):
    if a <= 0.003: return
    c.saveLayerAlpha(None, int(a * 255))
    kn = eio(cl((t - (W(27, 'soluția') - 0.4)) / 0.9)); s = 0.66 * (1 + 0.03 * ramp(t, L(25), 10)); X, Y0 = 560, 830; dx = 1100 * kn
    c.drawCircle(530, Y0, 400, P(mix('#6a3a20', '#1f7a4a', kn), 0.30, blur=90))
    if kn < 0.999:
        ext(c, 'ext_old', X - dx, Y0, s, 1.0); p = lambda x, y: (X - dx + (x - 750) * s, Y0 + (y - 650) * s)
        k = ramp(t, L(25), 0.4) * (1 - ramp(t, L(26) - 0.1, 0.4))
        for j in range(26):                                   # gaze fierbinți, funingine, condens care intră în țeavă
            u = (t * 0.55 + h01(j, 1.9)) % 1; f = (h01(j, 4.2) - 0.5) * 2; x1, y1 = p(620, 900); x0, y0 = x1 - 420, y1 + 190
            x, y = lerp(x0, x1, u) + f * 26, lerp(y0, y1, u) + f * 78; kj = j % 3; aa = k * math.sin(u * math.pi) * (ramp(t, W(25, ('fierbinți', 'funingine', 'condens')[kj]) - 0.4, 0.4))
            c.drawCircle(x, y, (11, 9, 8)[kj], P((HOT, SOOT, CY)[kj], aa));
            if kj == 1: c.drawCircle(x, y, 9, P('#8a7a6a', aa, stroke=2.5))
        for i, (q, w, col) in enumerate((('Gaze fierbinți', 'fierbinți', HOT), ('Funingine', 'funingine', WHT), ('Condens', 'condens', CY))): chip(c, q, ramp(t, W(25, w) - 0.2, 0.3) * k, y=1390, x=(230, 560, 850)[i], col=col, size=38)
        k6 = 1 - ramp(t, W(27, 'singură') - 0.5, 0.3); xa, ya = p(1012, 890); ring(c, xa, ya, 62, RED, ramp(t, W(26, 'axul') - 0.2, 0.3) * k6, t); lab(c, 'Axul se înțepenește', xa, ya + 40, 1020, 1320, ramp(t, W(26, 'axul') - 0.1, 0.3) * k6, 'l', col=RED, dot=RED, size=38)
        lab(c, 'Motorul electric cedează', *p(700, 300), 1020, 380, ramp(t, W(26, 'motorul') - 0.2, 0.3) * k6, 'l', col=RED, dot=RED, size=38)
        k7 = ramp(t, W(27, 'singură') - 0.3, 0.4) * (1 - ramp(kn, 0, 0.2))
        if k7 > 0.01:
            x0, y0 = p(215, 40); x1, y1 = p(1190, 1260); rrect(c, x0, y0, x1, y1, 40, P(Y, k7, stroke=6, pe=skia.DashPathEffect.Make([26, 16], t * 30))); chip(c, 'Clapeta + motorul = o singură piesă', k7, y=1440, col=Y, size=42)
    if kn > 0.001:
        ext(c, 'ext_new', X + 1100 - dx, Y0, s, 1.0); chip(c, 'Clapetă nouă, completă', ramp(kn, 0.7, 0.3), y=330, col=GRN, size=42); stamp(c, 'SOLUȚIA: ÎNLOCUIREA', 540, 1420, GRN, ramp(t, W(27, 'înlocuirea') - 0.2, 0.3), size=76, rot=-2)
    c.restore()


def draw_duo(c, t, a):
    if a <= 0.003: return
    c.saveLayerAlpha(None, int(a * 255))
    for i, (nm, ti, w, its) in enumerate((('stuck_open', 'BLOCATĂ DESCHISĂ', 'deschisă', ('Emisii crescute', 'Martor aprins', 'Putere limitată')), ('stuck_closed', 'BLOCATĂ ÎNCHISĂ', 'închisă', ('Consum mai mare', 'Filtru încărcat', 'Turbină uzată')))):
        y0 = 275 + i * 575; hi = ramp(t, W(28, w) - 0.3, 0.3); panel(c, 50, y0, 1030, y0 + 540, 1.0, col=mix(WHT, RED, hi), k=0.3 + 0.6 * hi)
        txt(c, ti, 90, y0 + 74, 50, 'anton', mix(WHT, RED, hi)); c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(80, y0 + 105, 590, y0 + 510), 20, 20), True)
        s = 0.56; im_at(c, flap_im(nm), 335 - 750 * s, y0 + 395 - 686 * s, s); c.restore()
        for j, q in enumerate(its):
            k = ramp(t, L(28) + 0.5 + 0.9 * i + 0.35 * j, 0.3); yy = y0 + 200 + j * 110; cross(c, 640, yy - 12, k, d=15, w=8); txt(c, q, 676, yy, 34, 'm8', WHT, k)
    chip(c, 'Nu se repară singură', ramp(t, W(28, 'repară') - 0.2, 0.3), y=1500, col=Y, size=44)
    c.restore()


def header(c, t):
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W_, 280), P(shader=lin(0, 0, 0, 280, [skia.Color4f(0.02, 0.04, 0.07, 0.94).toColor(), skia.Color4f(0.02, 0.04, 0.07, 0.86).toColor(), skia.Color4f(0.02, 0.04, 0.07, 0.0).toColor()], [0, 0.72, 1])))
    txt(c, 'CLAPETA DE EVACUARE', 60, 150, 58, 'anton', WHT, 1.0, shadow=8)
    txt(c, 'ce rol are și de ce se înlocuiește când se blochează', 62, 196, 29, 'm7', Y, 0.95)
    txt(c, 'MODEL 3D RECONSTRUIT · SCHEME EXPLICATIVE', 1020, 64, 20, 'm8', WHT, 0.45, 'r')
    c.drawRect(skia.Rect.MakeLTRB(0, 1530, W_, H_), P(shader=lin(0, 1530, 0, 1660, [skia.Color4f(0.02, 0.04, 0.07, 0.0).toColor(), skia.Color4f(0.02, 0.04, 0.07, 0.9).toColor()])))


def frame(t):
    surf = skia.Surface(W_, H_); c = surf.getCanvas(); K.background(c, t); A = alphas(t)
    draw_hook(c, t, A['hook']); draw_part(c, t, A['part']); draw_route(c, t, A['route']); draw_cyl(c, t, A['cyl']); draw_ecu(c, t, A['ecu'])
    draw_cons(c, t, A['cons']); draw_ext(c, t, A['ext']); draw_duo(c, t, A['duo']); header(c, t)
    return surf.makeImageSnapshot()


def arr(t): return cv2.cvtColor(frame(t).toarray(colorType=skia.kRGBA_8888_ColorType), cv2.COLOR_RGBA2BGR)


if __name__ == '__main__':
    a = sys.argv[1:]; os.makedirs(os.path.join(HERE, 'proof'), exist_ok=True)
    if '--png' in a:
        for ts in a[a.index('--png') + 1].split(','): cv2.imwrite(os.path.join(HERE, 'proof', f't_{float(ts):06.2f}.jpg'), arr(float(ts)))
    elif '--sheet' in a:
        ts = [float(x) for x in a[a.index('--sheet') + 1].split(',')]; ims = []
        for x in ts:
            im = cv2.resize(arr(x), (480, 853), interpolation=cv2.INTER_AREA); cv2.putText(im, f'{x:.1f}', (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2); ims.append(im)
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(os.path.join(HERE, 'proof', a[a.index('--sheet') + 2] if len(a) > a.index('--sheet') + 2 else 'sheet.jpg'), np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)]), [cv2.IMWRITE_JPEG_QUALITY, 90])
    elif '--frames' in a:
        i = a.index('--frames'); out = a[i + 1]; os.makedirs(out, exist_ok=True)
        n = int(round((END + 1.0) * FPS)); f0 = int(a[i + 2]) if len(a) > i + 2 else 0; f1 = int(a[i + 3]) if len(a) > i + 3 else n
        for fi in range(f0, min(f1, n)):
            p = os.path.join(out, f'{fi:05d}.jpg')
            if os.path.exists(p): continue
            cv2.imwrite(p + '.tmp.jpg', arr(fi / FPS), [cv2.IMWRITE_JPEG_QUALITY, 93]); os.replace(p + '.tmp.jpg', p)
        print('FRAMES_DONE', f0, min(f1, n))
    print('end', END)
