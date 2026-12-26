"""„Turbină recondiționată: de ce schimbăm uleiul, filtrele și curățăm admisia” (cererea 0d347f42, Piatra Neamț).
Montaj pe voce: straturile Blender ale turbinei (tools/blender_turbo_lagare), buclele Blender ale motorului în secțiune
(ramura claude/motor-4-cilindri, decodate în MOTOR4=/home/claude/work/motor4/<plan>/fNNNN.png) și scheme 2D desenate
(filtrul de ulei, filtrul de aer, traseul de admisie cu intercooler).

  python3 ulei.py --png 3,20,41.5 | --sheet 6 [nume] | --frames <dir> [a b]
"""
import os, sys, json, math, unicodedata, collections
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ['FMT'] = 'V'; os.environ['VAR'] = 'A'; os.environ['CLEAN'] = '0'
sys.path.insert(0, os.path.join(HERE, '..', 'blender_turbo_lagare', 'comp'))
import numpy as np, skia, cv2
import comp as K
from fk import *

MOTOR4 = os.environ.get('MOTOR4', '/home/claude/work/motor4')
W_, H_ = K.W, K.H; FPS = 30
Y, WHT, RED, GRN, CY = '#ffc21a', '#ffffff', '#ff4b3a', '#3ddc84', '#7fd4ff'
OILC, OILD, SOOT, STEEL = '#f0b43a', '#5a3814', '#170e08', '#cfd6de'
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


# ------------------------------------------------------------------ scenele (cu treceri de 0,4 s)
T_TRD = W(8, 'lagărele') - 0.4
SC = [('main', 0.0), ('eng', L(1) - 0.1), ('main', L(3) - 0.3), ('sump', L(7) - 0.25), ('main', L(8) - 0.25), ('tr', T_TRD),
      ('filt', L(9) - 0.35), ('main', L(12) - 0.35), ('route', L(15) - 0.35), ('cyl', L(18) - 0.3), ('cols', L(19) - 0.35),
      ('main', L(21) - 0.35), ('end', END + 99)]


def alphas(t):
    out = collections.defaultdict(float)
    for (k, t0), (_, t1) in zip(SC, SC[1:]):
        a = (ramp(t, t0 - 0.2, 0.4) if t0 > 0 else 1.0) * (1 - ramp(t, t1 - 0.2, 0.4))
        out[k] = max(out[k], a)
    return out


# ------------------------------------------------------------------ turbina în secțiune
T_SPIN = L(3) - 0.3
def omega(t): return 180.0 * ramp(t, T_SPIN, 1.2)


_TT = np.arange(0, END + 12, 1 / FPS)
_ANG = np.concatenate([[0], np.cumsum([omega(x) / FPS for x in _TT[:-1]])])
def rotor_angle(t): return float(_ANG[min(len(_TT) - 1, max(0, int(round(t * FPS))))])


K.omega = omega; K.rotor_angle = rotor_angle


def dirty(t):
    return ramp(t, W(6, 'ulei') - 0.3, 1.6) * (1 - ramp(t, L(10), 0.1))


V_EXT, V_WIDE, V_CHRA, V_BRG = K.V_EXT, K.V_WIDE, K.V_CHRA, K.V_BRG
V_WIDE = (V_WIDE[0], V_WIDE[1], V_WIDE[2] + 40 / V_WIDE[0])
V_C2 = K.fit_view(K.box3(-84, -22, -42, 42), (270, 420, 1050, 1380))
V_FIN = (V_WIDE[0] * 0.9, V_WIDE[1], V_WIDE[2] + 520)
KEYS = [(0.0, V_EXT), (L(1), (V_EXT[0] * 1.05, V_EXT[1], V_EXT[2])), (L(2), V_EXT), (L(2) + .01, V_WIDE), (L(3) + 0.2, V_WIDE),
        (L(3) + 1.6, V_CHRA), (L(4) - 0.1, V_CHRA), (L(4) + 1.2, V_BRG), (L(6) - 0.2, V_BRG), (L(6) + 1.3, V_CHRA), (L(9), V_CHRA),
        (L(9) + .01, V_C2), (L(15), V_C2), (L(15) + .01, V_FIN), (END + 20, V_FIN)]


def main_view(t):
    if t <= KEYS[0][0]: return KEYS[0][1]
    for (t0, a), (t1, b) in zip(KEYS, KEYS[1:]):
        if t <= t1: return K.interp_view(a, b, eio((t - t0) / max(1e-6, t1 - t0)))
    return KEYS[-1][1]


def draw_oil(c, z, alpha=1.0, dk=0.0):
    if alpha <= 0.01: return
    w2 = ramp(z, 0.55, 0.25); w3 = ramp(z, 1.25, 0.45)
    zones = [('feed', '#f6b23c', 0.84), ('thrust', '#f0a830', 0.9), ('outer', '#f0b43a', 0.95), ('inner', '#ffd060', 0.95)]
    for tier, a_t in (('T1', 1 - w2), ('T2', w2 * (1 - w3)), ('T3', w3)):
        if a_t <= 0.01: continue
        k, (x0, y0) = K.TIERS[tier]
        for zone, cc, op in zones:
            Lr = K.oil(tier, zone)
            if Lr is None: continue
            p = skia.Paint(); p.setAlphaf(op * a_t * alpha); p.setColorFilter(K.tint(mix(cc, OILD, dk * 0.9), 1.0))
            c.save(); c.translate(x0 / k, y0 / k); c.scale(1 / k, 1 / k); c.drawImage(Lr.at(9999.0), 0, 0, K.SAMP, p); c.restore()


def flows(c, t, z):
    sp = omega(t) / 180.0
    a_air = sp * (win(t, T_SPIN + 0.4, L(4) + 0.6, 0.8, 0.8) + win(t, L(12) - 0.4, L(15), 0.4, 0.4) * (1 - 0.72 * ramp(t, W(14, 'înfundat') - 0.2, 0.8)) + ramp(t, L(21), 0.8) * 0.8)
    a_gas = sp * (win(t, T_SPIN + 0.4, L(4) + 0.6, 0.8, 0.8) + ramp(t, L(21), 0.8) * 0.8)
    for k in K.PATHS:
        if k.startswith('air'): K.flow_dots(c, k, t + h01(sum(map(ord, k)) % 97) * 3, 300, 40, K.C_AIR, a_air * 0.9, 2.6, z)
        elif k.startswith('gas'): K.flow_dots(c, k, t + h01(sum(map(ord, k)) % 89) * 3, 340, 42, K.C_GAS, a_gas * 0.9, 2.6, z)
    if t < L(2): return
    dk = dirty(t); rr = 1.7 if z > 1.5 else 2.0
    col = mix('#fff0b0', '#8a6a3a', dk)
    for k in ('o_pipe', 'o_gal_t', 'o_gal_c', 'o_gal_th'): K.flow_dots(c, k, t, 90, 30, col, 1.0, rr, z, glow=True)
    for k in K.PATHS:
        if k.startswith('o_out') or k.startswith('o_in'):
            K.flow_dots(c, k, t + (0.13 if 'in' in k else 0), 26 if 'out' in k else 34, 9, col, 0.95, rr * 0.8, z, glow=False, streak=0.8)
    for i, k in enumerate([k for k in K.PATHS if k.startswith('o_drain')]):
        K.flow_dots(c, k, t + i * 0.37, 70, 34, mix(K.C_OIL, OILD, dk), 0.9, rr * 1.6, z, accel=True, streak=0.6)
    if dk > 0.02:                                   # funingine și metal, duse de ulei
        for k in ('o_pipe', 'o_gal_t', 'o_gal_c', 'o_gal_th'):
            K.flow_dots(c, k, t + 0.21, 90, 47, SOOT, dk, rr * 1.5, z, glow=False, streak=0.25)
            K.flow_dots(c, k, t + 0.43, 90, 83, STEEL, dk, rr * 0.9, z, glow=False, streak=0.2)
        for k in K.PATHS:
            if k.startswith('o_out') or k.startswith('o_in'):
                K.flow_dots(c, k, t + 0.3, 26, 23, SOOT, dk, rr * 0.9, z, glow=False, streak=0.3)


def draw_main(c, t, V, alpha):
    if alpha <= 0.003: return
    z, cx, cy = V
    c.saveLayerAlpha(None, int(alpha * 255))
    c.save(); c.translate(W_ / 2, H_ / 2); c.scale(z, z); c.translate(-cx, -cy)
    K.draw_img(c, 'T1_A', 1.0, 0, 0)
    x0, y0 = K.CROPS['T2'][:2]; K.draw_img(c, 'T2_A', 0.5, x0 / 2, y0 / 2, fe=40)
    ang = rotor_angle(t)
    if ang > 0.5:
        for key, n, per in (('LC', 10, 60.0), ('LT', 6, 36.0)):
            x0, y0 = K.CROPS[key][:2]; K.draw_img(c, K.loop_frame(key, n, per, ang), 0.5, x0 / 2, y0 / 2, fe=22, excl=K.bearing_excl)
    if z > 1.1:
        x0, y0 = K.CROPS['T3'][:2]; K.draw_img(c, 'T3_A', 0.25, x0 / 4, y0 / 4, alpha=ramp(z, 1.1, 0.6), fe=60)
    if t >= L(2):
        draw_oil(c, z, 1.0, dirty(t)); flows(c, t, z)
    else:
        K.draw_img(c, 'T1_front', 1.0, 0, 0)
    c.restore(); c.restore()


# ------------------------------------------------------------------ mici ajutoare de desen
def darrow(c, x0, y0, x1, y1, col, a, w=7.0, hd=22.0, both=False):
    if a <= 0.01: return
    c.drawLine(x0, y0, x1, y1, P(col, a, stroke=w))
    for (px, py, qx, qy) in (((x0, y0, x1, y1), (x1, y1, x0, y0)) if both else ((x1, y1, x0, y0),)):
        an = math.atan2(py - qy, px - qx)
        c.drawPath(path_of([(px + math.cos(an) * hd * 0.5, py + math.sin(an) * hd * 0.5), (px + math.cos(an + 2.5) * hd, py + math.sin(an + 2.5) * hd),
                            (px + math.cos(an - 2.5) * hd, py + math.sin(an - 2.5) * hd)], True), P(col, a))


def stamp(c, text, x, y, col, a, size=92, rot=-6.0):
    if a <= 0.01: return
    k = 1 + 0.35 * (1 - eout(a)); w = tw(text, size, 'anton')
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k)
    rrect(c, -w / 2 - 34, -size * 0.98, w / 2 + 34, size * 0.36, 18, P('#08101c', a * 0.9))
    rrect(c, -w / 2 - 34, -size * 0.98, w / 2 + 34, size * 0.36, 18, P(col, a, stroke=7))
    txt(c, text, 0, 0, size, 'anton', col, a, 'c'); c.restore()


def chip(c, text, a, y=1478, col=WHT, size=40, x=None):
    if a <= 0.01: return
    x = W_ / 2 if x is None else x; w = tw(text, size, 'm8')
    rrect(c, x - w / 2 - 30, y - size * 1.05, x + w / 2 + 30, y + size * 0.55, 20, P('#0b1424', a * 0.9))
    rrect(c, x - w / 2 - 30, y - size * 1.05, x + w / 2 + 30, y + size * 0.55, 20, P(col, a * 0.6, stroke=2.5))
    txt(c, text, x, y, size, 'm8', col, a, 'c')


def lab(c, s, ax, ay, lx, ly, a, side='r', col=WHT, dot=Y, size=29):
    K.label(c, s, ax, ay, lx, ly, a, side, col=col, size=size, dot=dot)


def ring(c, x, y, r, col, a, t):
    if a <= 0.01: return
    pu = 0.6 + 0.4 * math.sin(t * 6)
    c.drawCircle(x, y, r, P(col, a * 0.9, stroke=6)); c.drawCircle(x, y, r + 10, P(col, a * 0.35 * pu, stroke=12, blur=7))


class Poly:
    def __init__(self, pts):
        self.p = np.array(pts, float); d = np.hypot(*(self.p[1:] - self.p[:-1]).T); self.s = np.concatenate([[0], np.cumsum(d)]); self.L = float(self.s[-1])

    def at(self, s):
        s = min(max(s, 0.0), self.L)
        return float(np.interp(s, self.s, self.p[:, 0])), float(np.interp(s, self.s, self.p[:, 1]))


def pdots(c, poly, phase, spacing, col, a, r, tail=0.0, s0=0.0, s1=None, glow=False):
    """puncte care curg pe o polilinie; phase = drumul parcurs (px)"""
    if a <= 0.01: return
    s1 = poly.L if s1 is None else s1
    s = s0 + (phase % spacing)
    while s < s1:
        f = min(1.0, (s - s0) / (spacing * 0.8), (s1 - s) / (spacing * 0.8)); x, y = poly.at(s)
        if f > 0.03:
            if tail > 0:
                qx, qy = poly.at(s - tail); c.drawLine(qx, qy, x, y, P(col, a * f * 0.8, stroke=r * 1.6))
            if glow: c.drawCircle(x, y, r * 2.4, P(col, a * f * 0.18))
            c.drawCircle(x, y, r, P(col, a * f))
        s += spacing


def bit(c, x, y, r, rot, a, col=STEEL):
    """o așchie de metal"""
    if a <= 0.01: return
    pts = [(x + math.cos(rot + k * 2.1 + (0.5 if k == 1 else 0)) * r * (1.0 if k != 2 else 0.6), y + math.sin(rot + k * 2.1 + (0.5 if k == 1 else 0)) * r * (1.0 if k != 2 else 0.6)) for k in range(3)]
    c.drawPath(path_of(pts, True), P(col, a)); c.drawPath(path_of(pts, True), P('#5d6672', a, stroke=1.6))


def check(c, x, y, a, r=24, col=GRN):
    if a <= 0.01: return
    k = 1 + 0.5 * (1 - eout(a))
    c.drawCircle(x, y, r * k, P(col, a)); c.drawPath(path_of([(x - r * .5, y), (x - r * .12, y + r * .42), (x + r * .55, y - r * .45)]), P('#06210f', a, stroke=r * .26))


def cross(c, x, y, a, d=22, col=RED, w=10):
    if a <= 0.01: return
    c.drawLine(x - d, y - d, x + d, y + d, P(col, a, stroke=w)); c.drawLine(x - d, y + d, x + d, y - d, P(col, a, stroke=w))


# ------------------------------------------------------------------ buclele Blender ale motorului
_LRU = collections.OrderedDict()


def eng_img(plan, idx, dirt=False):
    key = (plan, idx, dirt)
    if key in _LRU: _LRU.move_to_end(key); return _LRU[key]
    a = cv2.imread(os.path.join(MOTOR4, plan, f'f{idx + 1:04d}.png'), cv2.IMREAD_UNCHANGED)
    a = cv2.cvtColor(a, cv2.COLOR_BGRA2RGBA)
    if dirt:                                               # uleiul din baie: din portocaliu în brun închis
        r, g, b = a[..., 0].astype(np.int16), a[..., 1].astype(np.int16), a[..., 2].astype(np.int16)
        m = ((r > 120) & (r - b > 70) & (g > 55) & (g < r - 15) & (b < 110)).astype(np.float32)
        m[:1000] = 0; m = cv2.GaussianBlur(m, (0, 0), 1.5)[..., None]
        lum = (0.5 * r + 0.4 * g + 0.1 * b)[..., None] / 255.0
        tgt = np.concatenate([lum * 120, lum * 74, lum * 30], 2)
        a[..., :3] = (a[..., :3] * (1 - m) + tgt * m).astype(np.uint8)
    a[..., :3] = (a[..., :3].astype(np.float32) * (a[..., 3:4].astype(np.float32) / 255.0)).astype(np.uint8)
    im = skia.Image.fromarray(np.ascontiguousarray(a), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)
    _LRU[key] = im
    while len(_LRU) > 6: _LRU.popitem(last=False)
    return im


N_LOOP = {'A_motor': 72, 'D_cilindru': 91, 'C_pompa_ulei': 60}


def draw_eng(c, plan, t, view, alpha=1.0, dirt=0.0, fps=15.0):
    """view = (scară, ix, iy): punctul (ix, iy) din cadru ajunge în (540, 860)"""
    s, ix, iy = view; idx = int(t * fps) % N_LOOP[plan]
    c.save(); c.translate(540, 860); c.scale(s, s); c.translate(-ix, -iy)
    p = skia.Paint(); p.setAlphaf(alpha)
    if dirt < 0.99: c.drawImage(eng_img(plan, idx), 0, 0, K.SAMP, p)
    if dirt > 0.01:
        p.setAlphaf(alpha * dirt); c.drawImage(eng_img(plan, idx, True), 0, 0, K.SAMP, p)
    c.restore()


def epos(view, x, y): s, ix, iy = view; return 540 + (x - ix) * s, 860 + (y - iy) * s


A_AN = json.load(open(os.path.join(MOTOR4, 'info.json')))


def ean(plan, view, key, dx=0, dy=0):
    p = A_AN[plan]['anch'][key]; return epos(view, p[0] + dx, p[1] + dy)


# ---- scena 1b: motorul e același
EV1 = (1.1, 530, 870)


def draw_engine_scene(c, t, a):
    if a <= 0.003: return
    c.saveLayerAlpha(None, int(a * 255))
    v = (EV1[0] * (1 + 0.04 * ramp(t, L(1), 9.0)), EV1[1], EV1[2])
    draw_eng(c, 'A_motor', t, v)
    chip(c, 'Motorul rămâne același', ramp(t, W(1, 'motorul') - 0.1, 0.4) * (1 - ramp(t, L(2) + 0.3, 0.4)), y=330, size=42)
    items = [('Ulei vechi, cu impurități', ean('A_motor', v, 'baie_ulei', 60, 10), (1020, 1385), 'l', W(2, 'rămas') - 0.2),
             ('Filtre încărcate', ean('A_motor', v, 'pompa_ulei', 20, -20), (60, 1385), 'r', W(2, 'rămas') + 0.5),
             ('Admisie murdară', ean('A_motor', v, 'chiulasa', 330, -70), (1020, 330), 'l', W(2, 'rămas') + 1.2)]
    for s, (x, y), (lx, ly), side, t0 in items:
        ai = ramp(t, t0, 0.35)
        ring(c, x, y, 54, RED, ai, t); lab(c, s, x, y - (54 if ly < y else -54), lx, ly, ai, side, col=RED, dot=RED, size=31)
    chip(c, 'Aceleași probleme care au stricat-o pe cea veche', ramp(t, W(2, 'aceleași') - 0.2, 0.4), col=RED, size=34)
    c.restore()


# ---- scena 3b: baia de ulei și canalele motorului
def draw_sump(c, t, a):
    if a <= 0.003: return
    c.saveLayerAlpha(None, int(a * 255))
    k = eio(ramp(t, L(7) - 0.2, 2.2)); v = (lerp(1.25, 1.75, k), lerp(530, 500, k), lerp(900, 1130, k))
    draw_eng(c, 'A_motor', t, v, dirt=1.0)
    # depuneri pe fundul băii
    rnd = np.random.RandomState(7)
    for i in range(46):
        fx = rnd.rand(); x, y = epos(v, 330 + fx * 510, 1338 - fx * 52 - rnd.rand() * 16); ai = ramp(t, L(7) - 0.2 + rnd.rand() * 1.2, 0.5)
        if i % 4 == 0: bit(c, x, y, 7 + rnd.rand() * 5, rnd.rand() * 6, ai)
        else: c.drawCircle(x, y, 4 + rnd.rand() * 5, P(SOOT, ai * 0.95))
    # particulele pleacă pe canale, trase de pompă
    pth = Poly([epos(v, *p) for p in ((420, 1335), (290, 1345), (276, 1270), (300, 1226), (300, 1060), (300, 720), (300, 560))])
    kc = ramp(t, W(7, 'canalele') - 0.5, 0.6)
    c.drawPath(path_of([pth.at(s) for s in np.linspace(pth.s[3], pth.L, 12)]), P(OILD, 0.75 * kc, stroke=20))
    pdots(c, pth, t * 150, 46, SOOT, kc, 7, tail=12); pdots(c, pth, t * 150 + 23, 92, STEEL, kc, 5, tail=8)
    lab(c, 'Baia de ulei', *ean('A_motor', v, 'baie_ulei', 120, 20), 1020, 1385, ramp(t, W(7, 'baia') - 0.2, 0.3), 'l')
    lab(c, 'Funingine și metal pe fund', *epos(v, 520, 1318), 60, 1385, ramp(t, W(7, 'baia') + 0.5, 0.3), col=RED, dot=RED)
    lab(c, 'Pompa de ulei', *ean('A_motor', v, 'pompa_ulei'), 60, 330, kc)
    lab(c, 'Canalele motorului', *pth.at(pth.s[4] + 60), 1020, 330, ramp(t, W(7, 'canalele'), 0.3), 'l', col=RED, dot=RED)
    c.restore()


# ---- scena 6b: uleiul arde, metalul lovește supapele și pistoanele
def draw_cyl(c, t, a):
    if a <= 0.003: return
    c.saveLayerAlpha(None, int(a * 255))
    v = (0.9, 540, 1010 + 30 * ramp(t, L(18), 6))
    draw_eng(c, 'D_cilindru', t, v, fps=18.0)
    kf = ramp(t, W(18, 'arde') - 0.3, 0.5)
    cx, cy = ean('D_cilindru', v, 'camera_ardere', 0, 40)
    if kf > 0.01:                                             # ardere necontrolată: flăcări care pâlpâie în cameră
        for j in range(9):
            fl = 0.5 + 0.5 * math.sin(t * (17 + j * 3.1) + j); r = (70 + 90 * h01(j, 2.2)) * (0.6 + 0.6 * fl)
            x = cx + (h01(j, 5.1) - 0.5) * 330 * v[0]; y = cy + h01(j, 7.7) * 150 * v[0]
            c.drawCircle(x, y, r, P('#ff5a1e', 0.30 * kf * fl, blur=30)); c.drawCircle(x, y, r * 0.45, P('#ffd27a', 0.42 * kf * fl, blur=14))
    km = ramp(t, W(18, 'metalul') - 0.3, 0.4)
    if km > 0.01:                                             # așchii care ricoșează între supape și piston
        for j in range(7):
            per = 0.42 + 0.2 * h01(j, 1.3); ph = ((t + h01(j, 9.1)) / per) % 2.0; u = ph if ph < 1 else 2 - ph
            x = cx + (h01(j, 4.4) - 0.5) * 360 * v[0] + math.sin(t * 3 + j) * 18; y = cy - 28 * v[0] + u * 190 * v[0]
            bit(c, x, y, 17, t * 9 + j, km)
            if u < 0.09 or u > 0.91:
                c.drawCircle(x, y, 26, P('#fff2c0', km * 0.8, blur=8))
                for q in range(5): an = q * 1.26 + j; c.drawLine(x, y, x + math.cos(an) * 34, y + math.sin(an) * 34, P('#ffe9a8', km * 0.8, stroke=3))
        xs, ys = ean('D_cilindru', v, 'supapa_admisie', 0, 290); ring(c, xs, ys, 62, RED, km, t)
    lab(c, 'Ulei care arde necontrolat', cx - 60, cy + 60, 60, 330, kf, col=RED, dot=RED, size=31)
    lab(c, 'Metalul lovește supapele', *ean('D_cilindru', v, 'supapa_admisie', 0, 290), 1020, 420, ramp(t, W(18, 'supapele') - 0.3, 0.3), 'l', col=RED, dot=RED, size=31)
    lab(c, '… și pistoanele', cx + 40, cy + 330, 1020, 1385, ramp(t, W(18, 'pistoanele') - 0.3, 0.3), 'l', col=RED, dot=RED, size=31)
    c.restore()


# ------------------------------------------------------------------ secțiunea transversală prin lagăr, cu ulei murdar
INF = K.INFO['trA']; PP = abs(INF['px_per_mm']) / 10.0; CCX, CCY = INF['center'][:2]
CX, CY_, R = 540.0, 880.0, 430.0
ZOOM = R / (10.6 * PP)
R_BORE, R_BO, R_BI, R_SH = 7.07, 6.27, 4.38, 3.99


def S(mm): return mm * PP * ZOOM
def P2(x, y): return CX + S(x), CY_ + S(y)


def draw_trd(c, t, alpha):
    if alpha <= 0.003: return
    ang_s = 150.0 * t; ang_b = ang_s * 0.5; ksc = ramp(t, W(8, 'zgârie') - 0.3, 1.2)
    oc = mix(K.C_OIL, OILD, 0.8)
    c.saveLayerAlpha(None, int(alpha * 255))
    c.drawCircle(CX, CY_, R + 14, P('#05080e', 0.94))
    pa = skia.Path(); pa.addCircle(CX, CY_, R)
    c.save(); c.clipPath(pa, doAntiAlias=True)
    c.translate(CX, CY_); c.scale(ZOOM, ZOOM); c.translate(-CCX, -CCY)
    K.draw_img(c, 'trA_static', 1.0, 0, 0)
    K.draw_img(c, 'trA_oil_feed', 1.0, 0, 0, alpha=0.93, cf=K.tint(oc))
    c.drawCircle(CCX, CCY, R_BORE * PP, P(oc, 0.97))
    c.drawCircle(CCX, CCY, (R_BI + 0.02) * PP, P(mix('#ffcf55', OILD, 0.7), 0.97))
    c.save(); c.translate(CCX, CCY); c.rotate(ang_b); c.translate(-CCX, -CCY)
    rg = skia.Path(); rg.addCircle(CCX, CCY, R_BO * PP); rg.addCircle(CCX, CCY, R_BI * PP); rg.setFillType(skia.PathFillType.kEvenOdd)
    c.save(); c.clipPath(rg, doAntiAlias=True)
    K.draw_img(c, 'trA_bush', 1.0, 0, 0); K.draw_img(c, 'trA_oil_holes', 1.0, 0, 0, alpha=0.95, cf=K.tint(oc)); c.restore()
    # zgârieturi pe bucșă (se rotesc cu ea)
    for j in range(7):
        a0 = j * 51.0 + 13; sw = 18 + 22 * h01(j, 3.3); rr = (R_BO - 0.05) if j % 2 else (R_BI + 0.05)
        ar = skia.Path(); ar.addArc(skia.Rect.MakeLTRB(CCX - rr * PP, CCY - rr * PP, CCX + rr * PP, CCY + rr * PP), a0, sw)
        kj = ksc * ramp(ksc, j / 9.0, 0.3)
        c.drawPath(ar, P('#ff3b1e', 0.5 * kj, stroke=0.42 * PP, blur=0.2 * PP)); c.drawPath(ar, P('#ffb09a', 0.95 * kj, stroke=0.1 * PP))
    c.restore()
    c.save(); c.translate(CCX, CCY); c.rotate(ang_s); c.translate(-CCX, -CCY)
    disc = skia.Path(); disc.addCircle(CCX, CCY, R_SH * PP); c.save(); c.clipPath(disc, doAntiAlias=True)
    K.draw_img(c, 'trA_shaft', 1.0, 0, 0); c.restore()
    for j in range(5):                                       # zgârieturi pe ax
        a0 = j * 72.0 + 30; sw = 20 + 25 * h01(j, 6.3); rr = R_SH - 0.06
        ar = skia.Path(); ar.addArc(skia.Rect.MakeLTRB(CCX - rr * PP, CCY - rr * PP, CCX + rr * PP, CCY + rr * PP), a0, sw)
        kj = ksc * ramp(ksc, j / 7.0, 0.3)
        c.drawPath(ar, P('#ff3b1e', 0.5 * kj, stroke=0.4 * PP, blur=0.2 * PP)); c.drawPath(ar, P('#ffb09a', 0.95 * kj, stroke=0.1 * PP))
    c.restore()
    # particule duse de ulei prin cele două pelicule
    for j in range(40):
        outer = j % 3 != 0
        rr = (R_BO + 0.14 + 0.52 * h01(j, 1.1)) if outer else (R_SH + 0.1 + 0.2 * h01(j, 1.1))
        an = math.radians(ang_s * (0.25 if outer else 0.75) * (0.8 + 0.4 * h01(j, 2.7)) + 360 * h01(j, 4.9))
        x = CCX + rr * PP * math.cos(an); y = CCY + rr * PP * math.sin(an)
        if j % 4 == 0:
            c.drawCircle(x, y, (0.13 if outer else 0.08) * PP, P(STEEL, 1.0)); c.drawCircle(x, y, (0.13 if outer else 0.08) * PP, P('#404752', 1.0, stroke=0.03 * PP))
        else: c.drawCircle(x, y, (0.16 if outer else 0.09) * PP, P(SOOT, 0.95))
    c.restore()
    c.drawCircle(CX, CY_, R, P('#ffffff', 0.55, stroke=3.0)); c.drawCircle(CX, CY_, R + 7, P(RED, 0.4, stroke=2.0))
    l2 = lambda s, p, lx, ly, a, side='r', col=WHT, dot=Y: lab(c, s, *P2(*p), lx, ly, a, side, col, dot)
    chip(c, 'Lagărul turbinei noi · ulei vechi', ramp(t, T_TRD + 0.3, 0.4), y=330, size=38)
    l2('Particule în pelicula de ulei', (-4.72, 4.72), 60, 1385, ramp(t, T_TRD + 0.6, 0.3), col=RED, dot=RED)
    l2('Axul', (0.0, 1.5), 60, 1300, ramp(t, T_TRD + 0.8, 0.3))
    l2('Zgârieturi pe lagăr și pe ax', (3.1, 3.1), 1020, 1385, ksc, 'l', col=RED, dot=RED)
    chip(c, 'Zgâriată din primele minute', ramp(t, W(8, 'primele') - 0.3, 0.4), col=RED, size=40)
    c.restore()


# ------------------------------------------------------------------ filtrul de ulei, în secțiune (2D)
FX0, FX1, FY0, FY1 = 250, 830, 410, 1300; FK = 0.93
F_IN_L = Poly([(296, 1440), (296, 470)]); F_IN_R = Poly([(784, 1440), (784, 470)])
F_BYP_L = Poly([(296, 600), (296, 448), (500, 448), (540, 470), (540, 560)]); F_BYP_R = Poly([(784, 600), (784, 448), (580, 448), (540, 470), (540, 560)])
F_TUBE = Poly([(540, 540), (540, 1440)])


def draw_filter(c, t, a):
    if a <= 0.003: return
    c.saveLayerAlpha(None, int(a * 255))
    knew = ramp(t, W(11, 'schimbă') - 0.5, 0.9)
    kload = ramp(t, L(9) + 0.5, 2.2) * (1 - knew)
    kbyp = ramp(t, W(10, 'trece') - 0.4, 0.6) * (1 - knew)
    kthru = 1 - ramp(t, W(10, 'nu') - 0.3, 0.8) * (1 - knew)
    dk = 1 - knew
    oil_in = mix(OILC, OILD, dk); oil_out = mix('#ffcf55', OILD, dk * (0.25 + 0.75 * kbyp))
    # carcasa
    c.save(); c.translate(540, 900); c.scale(FK, FK); c.translate(-540, -900)
    rrect(c, FX0, FY0, FX1, FY1, 74, P('#0a1220', 1.0))
    c.save(); rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(FX0 + 16, FY0 + 16, FX1 - 16, FY1), 60, 60); c.clipRRect(rr, True)
    c.drawRect(skia.Rect.MakeLTRB(FX0, FY0, FX1, FY1), P(oil_in, 0.96))
    # tubul central
    c.drawRect(skia.Rect.MakeLTRB(478, 500, 602, FY1), P(oil_out, 1.0))
    # hârtia filtrantă (plisată)
    pc = mix('#efe2b0', '#4a3622', kload)
    for x0, x1 in ((340, 478), (602, 740)):
        c.drawRect(skia.Rect.MakeLTRB(x0, 500, x1, 1212), P(pc, 1.0))
        for y in range(506, 1212, 24):
            pts = [(x0 + i * (x1 - x0) / 6.0, y + (10 if i % 2 else -2)) for i in range(7)]
            c.drawPath(path_of(pts), P(mix('#b9a56a', '#241a10', kload), 0.9, stroke=3))
    # capacele elementului + placa de bază
    for (x0, y0, x1, y1) in ((330, 478, 750, 502), (330, 1210, 478, 1234), (602, 1210, 750, 1234)):
        c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), P('#9aa5b4', 1.0))
    for (x0, x1) in ((FX0, 270), (322, 478), (602, 758), (810, FX1)):
        c.drawRect(skia.Rect.MakeLTRB(x0, 1262, x1, FY1), P('#7d8898', 1.0))
    c.drawRect(skia.Rect.MakeLTRB(500, 478, 580, 502), P(oil_out, 1.0))         # orificiul supapei de ocolire
    for x in (478, 602):
        for y in range(520, 1200, 34): c.drawLine(x, y, x, y + 18, P('#9aa5b4', 1.0, stroke=6, cap='butt'))
    # impurități prinse pe fața exterioară a hârtiei
    rnd = np.random.RandomState(3)
    for i in range(150):
        left = i % 2 == 0; d = rnd.rand() * 26; y = 506 + rnd.rand() * 700; th = rnd.rand()
        x = (340 - d + 8) if left else (740 + d - 8); ai = ramp(kload, th * 0.85, 0.15)
        if i % 5 == 0: bit(c, x, y, 5 + rnd.rand() * 3, rnd.rand() * 6, ai)
        else: c.drawCircle(x, y, 3.5 + rnd.rand() * 4.5, P(SOOT, ai * 0.95))
    # curgerea
    ph = t * 170
    for pl in (F_IN_L, F_IN_R):
        pdots(c, pl, ph, 52, mix('#fff0b0', '#a07a40', dk), 0.95, 6, tail=14)
        pdots(c, pl, ph + 20, 78, SOOT, dk, 6.5, tail=8); pdots(c, pl, ph + 47, 156, STEEL, dk, 4.5, tail=6)
    for i, y in enumerate(range(580, 1200, 104)):                                # prin hârtie: intră murdar, iese curat
        for sgn, x0, x1 in ((1, 300, 520), (-1, 780, 560)):
            pl = Poly([(x0, y), (x1, y), (x1 + sgn * 20, y + 70)])
            pdots(c, pl, ph * 0.5 + i * 13, 44, '#fff0b0', kthru * 0.95, 5, tail=10)
    pdots(c, F_TUBE, ph, 52, mix('#fff0b0', '#a07a40', dk * kbyp), 0.95, 6, tail=14)
    if kbyp > 0.01:
        for pl in (F_BYP_L, F_BYP_R):
            pdots(c, pl, ph, 40, '#a07a40', kbyp, 6, tail=12); pdots(c, pl, ph + 20, 60, SOOT, kbyp, 7, tail=8)
        pdots(c, F_TUBE, ph + 20, 64, SOOT, kbyp, 7, tail=8); pdots(c, F_TUBE, ph + 45, 128, STEEL, kbyp, 5, tail=6)
    # supapa de ocolire: disc + arc
    yd = 490 + 56 * kbyp
    zz = [(540 + (16 if i % 2 else -16), yd + 10 + (640 - yd - 10) * i / 8.0) for i in range(9)]
    c.drawPath(path_of(zz), P('#cfd6de', 1.0, stroke=5)); c.drawRect(skia.Rect.MakeLTRB(512, 636, 568, 648), P('#9aa5b4', 1.0))
    rrect(c, 494, yd - 11, 586, yd + 11, 8, P(mix('#dfe5ec', RED, kbyp * 0.6), 1.0))
    c.restore()
    rrect(c, FX0, FY0, FX1, FY1, 74, P('#8f9aaa', 1.0, stroke=16))
    c.drawRect(skia.Rect.MakeLTRB(FX0 - 30, FY1 - 6, FX1 + 30, FY1 + 22), P('#56606e', 1.0))            # flanșa motorului
    for (x0, x1) in ((272, 320), (480, 600), (760, 808)): c.drawRect(skia.Rect.MakeLTRB(x0, FY1 - 8, x1, FY1 + 24), P(oil_in if x0 != 480 else oil_out, 1.0))
    c.restore()
    fp = lambda x, y: (540 + (x - 540) * FK, 900 + (y - 900) * FK)
    chip(c, 'Filtrul de ulei, în secțiune', ramp(t, L(9) - 0.1, 0.3), y=318, size=36)
    lab(c, 'Hârtia filtrantă', *fp(400, 760), 60, 392, ramp(t, L(9) + 0.4, 0.3) * (1 - ramp(t, W(9, 'adunat') - 0.2, 0.3)))
    lab(c, 'Hârtie încărcată cu impurități', *fp(400, 760), 60, 392, win(t, W(9, 'adunat') - 0.2, W(11, 'schimbă') - 0.5, 0.3, 0.3), col=RED, dot=RED)
    lab(c, 'Ulei de la pompă', *fp(296, 1340), 60, 1392, ramp(t, L(9) + 0.8, 0.3), size=27)
    lab(c, 'Spre motor și turbină', *fp(540, 1340), 1020, 1392, ramp(t, L(9) + 1.1, 0.3), 'l', size=27)
    lab(c, 'Supapa de ocolire: deschisă', *fp(560, yd), 1020, 392, kbyp, 'l', col=RED, dot=RED)
    cross(c, *fp(409, 860), (1 - kthru), d=30); cross(c, *fp(671, 860), (1 - kthru), d=30)
    stamp(c, 'ULEI NEFILTRAT', 540, 1010, RED, win(t, W(10, 'nefiltrat') - 0.2, L(11) + 0.2, 0.35, 0.3), size=84)
    chip(c, 'Uleiul murdar ocolește filtrul', win(t, W(10, 'trece') - 0.1, L(11) + 0.2, 0.4, 0.3), col=RED, size=38)
    lab(c, 'Filtru nou', *fp(400, 760), 60, 392, knew, col=GRN, dot=GRN)
    lab(c, 'Ulei nou', *fp(784, 620), 1020, 392, knew * ramp(t, W(11, 'schimbă') + 0.2, 0.3), 'l', col=GRN, dot=GRN)
    chip(c, 'Ulei + filtru: odată cu turbina', ramp(t, W(11, 'împreună') - 0.2, 0.4), col=GRN, size=40)
    c.restore()


# ------------------------------------------------------------------ filtrul de aer (2D), peste secțiunea compresorului
AFX0, AFX1, AFY0, AFY1 = 44, 180, 610, 1190


def draw_airfilter(c, t, a, V):
    if a <= 0.01: return
    c.saveLayerAlpha(None, int(a * 255))
    kold = ramp(t, L(13) - 0.2, 0.8); kclog = ramp(t, W(14, 'înfundat') - 0.3, 0.9)
    pc = mix(mix('#f1e7c2', '#a89264', kold), '#6a5638', kclog)
    rrect(c, AFX0 - 12, AFY0 - 14, AFX1 + 12, AFY1 + 14, 16, P('#0a1220', 0.95)); rrect(c, AFX0 - 12, AFY0 - 14, AFX1 + 12, AFY1 + 14, 16, P('#8f9aaa', 1.0, stroke=6))
    n = 15; h = (AFY1 - AFY0) / n
    for i in range(n):
        y0 = AFY0 + i * h
        c.drawPath(path_of([(AFX0, y0), (AFX1, y0 + h / 2), (AFX0, y0 + h)], False), P(pc, 1.0, stroke=11, join='miter'))
    rnd = np.random.RandomState(11)
    for i in range(90):
        x = AFX0 + rnd.rand() * (AFX1 - AFX0); y = AFY0 + rnd.rand() * (AFY1 - AFY0); th = rnd.rand()
        c.drawCircle(x, y, 3 + rnd.rand() * 4, P('#3a2c1c', ramp(max(kold * 0.45, kclog), th * 0.9, 0.1) * 0.95))
    # aerul și praful: de la filtru la gura compresorului
    ax, ay = K.anchor(V, p3=(-84.0, 0.0, 0.0))
    kair = 1 - 0.78 * kclog
    for j, dy in enumerate((-230, -115, 0, 115, 230)):
        pl = Poly([(0, 900 + dy), (AFX1 + 20, 900 + dy), (ax + 10, ay + dy * 0.16), (ax + 150, ay + dy * 0.12)])
        pdots(c, pl, t * 330 * (0.35 + 0.65 * kair) + j * 17, 58, K.C_AIR, 0.9 * kair, 5, tail=18)
        kd = win(t, W(13, 'praful') - 0.5, W(14, 'înfundat') + 0.3, 0.5, 0.6)
        pdots(c, pl, t * 330 + j * 31, 87, '#c79a5a', kd, 5.5, tail=6, s0=AFX0)
    c.restore()


def comp_over(c, t, V, al):
    lab2 = lambda s, p3, lx, ly, a, side='r', col=WHT, dot=Y: lab(c, s, *K.anchor(V, p3=p3), lx, ly, a * al, side, col, dot)
    a1 = win(t, L(12), L(13) + 0.2, 0.4, 0.4)
    lab2('Roata compresorului', (-52.0, 0.0, 12.0), 1020, 330, a1 * ramp(t, L(12) + 0.2, 0.3), 'l')
    lab(c, 'Filtrul de aer', AFX1 - 20, AFY0 + 30, 60, 420, al * ramp(t, L(12) + 0.9, 0.3) * (1 - ramp(t, L(13) - 0.1, 0.3)))
    chip(c, 'Tot aerul motorului trece pe aici', a1 * al * ramp(t, W(12, 'trage') - 0.1, 0.4), size=38, col=CY)
    a2 = win(t, L(13) - 0.1, L(14) - 0.1, 0.4, 0.4)
    lab(c, 'Filtru vechi: praful trece', AFX1 - 20, AFY0 + 30, 60, 420, al * a2, col=RED, dot=RED)
    kt = a2 * ramp(t, W(13, 'tocește') - 0.4, 0.5)
    for zz in (1, -1):
        x, y = K.anchor(V, p3=(-62.0, 0.0, zz * 20.0)); ring(c, x, y, 48, RED, kt * al, t)
        for j in range(6):
            ph = (t * 2.6 + h01(j, zz + 2.0)) % 1.0; an = h01(j, 3.3 + zz) * 6.28
            c.drawCircle(x + math.cos(an) * 50 * ph, y + math.sin(an) * 50 * ph, 4, P('#c79a5a', kt * al * (1 - ph)))
    lab2('Praful tocește paletele', (-62.0, 0.0, -20.0), 1020, 330, kt, 'l', col=RED, dot=RED)
    chip(c, 'Palete tocite: turbina suflă mai puțin', kt * al, col=RED, size=36)
    a3 = ramp(t, L(14) - 0.1, 0.4)
    lab(c, 'Filtru înfundat', AFX1 - 20, AFY0 + 30, 60, 420, al * a3 * ramp(t, W(14, 'înfundat') - 0.2, 0.3), col=RED, dot=RED)
    chip(c, 'Turbina trage în gol', al * a3 * win(t, W(14, 'gol') - 0.5, W(14, 'ulei') - 0.1, 0.35, 0.3), y=330, col=RED, size=40)
    ko = a3 * ramp(t, W(14, 'începe') - 0.1, 0.7)
    if ko > 0.01:                                             # uleiul tras din ansamblul central, pe lângă ax, în compresor
        for zz in (1, -1):
            pl = Poly([K.anchor(V, p3=p) for p in ((-17.0, 0.0, zz * 5.2), (-26.0, 0.0, zz * 7.0), (-33.0, 0.0, zz * 15.0), (-40.0, 0.0, zz * 27.0), (-34.0, 0.0, zz * 40.0))])
            c.drawPath(path_of([pl.at(s) for s in np.linspace(0, pl.L, 14)]), P(K.C_OIL, 0.45 * ko * al, stroke=13, blur=3))
            pdots(c, pl, t * 120 + (30 if zz > 0 else 0), 40, '#ffd060', ko * al, 7, tail=14, glow=True)
        lab2('Ulei tras pe admisie', (-33.0, 0.0, 15.0), 1020, 330, ko * ramp(t, W(14, 'ulei') - 0.2, 0.3), 'l', col=Y, dot=Y)
        chip(c, 'Uleiul ajunge în aerul de admisie', al * ko * ramp(t, W(14, 'admisie') - 0.4, 0.4), col=Y, size=38)


# ------------------------------------------------------------------ traseul de admisie (2D)
R_A = [(190, 575), (190, 1140), (300, 1140)]
R_IC = [(300, 1140), (800, 1140)]
R_B = [(800, 1140), (930, 1140), (930, 480), (830, 480)]
CYLX = [450, 560, 670, 780]
P_ALL = Poly(R_A + R_IC[1:] + R_B[1:] + [(450, 480)])
T_ACC = W(17, 'accelerare')


def hose(c, pts, w=54):
    ce = skia.CornerPathEffect.Make(46)
    c.drawPath(path_of(pts), P('#8f9aaa', 1.0, stroke=w, pe=ce, cap='butt')); c.drawPath(path_of(pts), P('#0d1830', 1.0, stroke=w - 14, pe=ce, cap='butt'))


def draw_route(c, t, a):
    if a <= 0.003: return
    c.saveLayerAlpha(None, int(a * 255))
    kacc = ramp(t, T_ACC, 0.5); kred = ramp(t, W(17, 'motor') - 0.4, 0.8)
    # motorul: bloc + patru cilindri
    rrect(c, 385, 585, 845, 930, 22, P('#141e30', 1.0)); rrect(c, 385, 585, 845, 930, 22, P('#8f9aaa', 1.0, stroke=6))
    for i, cx in enumerate(CYLX):
        c.drawRect(skia.Rect.MakeLTRB(cx - 44, 600, cx + 44, 860), P(mix('#0d1830', '#5a1410', kred * (0.7 + 0.3 * math.sin(t * 9 + i))), 1.0))
        c.drawRect(skia.Rect.MakeLTRB(cx - 44, 600, cx + 44, 860), P('#8f9aaa', 1.0, stroke=4))
        yp = 720 + 70 * math.sin(t * (5 + 6 * kacc) + i * math.pi / 2 * (1 if i < 2 else -1))
        rrect(c, cx - 40, yp, cx + 40, yp + 70, 6, P('#9aa5b4', 1.0)); c.drawLine(cx, yp + 70, cx, 905, P('#77818f', 1.0, stroke=12))
        c.drawRect(skia.Rect.MakeLTRB(cx - 22, 520, cx + 22, 602), P('#0d1830', 1.0)); c.drawRect(skia.Rect.MakeLTRB(cx - 22, 520, cx + 22, 602), P('#8f9aaa', 1.0, stroke=5))
    hose(c, R_A); hose(c, R_B)
    rrect(c, 400, 440, 840, 524, 30, P('#8f9aaa', 1.0)); rrect(c, 407, 447, 833, 517, 24, P('#0d1830', 1.0))
    for cx in CYLX: c.drawRect(skia.Rect.MakeLTRB(cx - 19, 500, cx + 19, 600), P('#0d1830', 1.0))
    # intercoolerul
    rrect(c, 290, 1010, 810, 1270, 20, P('#8f9aaa', 1.0)); rrect(c, 298, 1018, 802, 1262, 14, P('#0d1830', 1.0))
    for x in range(352, 760, 22): c.drawLine(x, 1026, x, 1254, P('#56606e', 1.0, stroke=5, cap='butt'))
    for x in (350, 750): c.drawLine(x, 1018, x, 1262, P('#8f9aaa', 1.0, stroke=5))
    # compresorul turbinei
    c.drawCircle(190, 480, 104, P('#8f9aaa', 1.0)); c.drawCircle(190, 480, 90, P('#101a2e', 1.0))
    for k in range(9):
        an = math.radians(k * 40 + t * (260 + 500 * kacc))
        c.drawPath(path_of([(190 + math.cos(an) * 18, 480 + math.sin(an) * 18), (190 + math.cos(an + 0.5) * 55, 480 + math.sin(an + 0.5) * 55), (190 + math.cos(an + 0.8) * 82, 480 + math.sin(an + 0.8) * 82)]), P('#c9d2dd', 1.0, stroke=7))
    c.drawCircle(190, 480, 20, P('#c9d2dd', 1.0))
    # aerul
    dist = t * 240 + 620 * max(0.0, t - T_ACC)
    pdots(c, P_ALL, dist, 62, K.C_AIR, 0.55 + 0.45 * kacc, 5 + 2 * kacc, tail=16 + 30 * kacc, glow=kacc > 0.5)
    for i, cx in enumerate(CYLX): pdots(c, Poly([(cx, 484), (cx, 640)]), dist + i * 15, 62, K.C_AIR, 0.55 + 0.45 * kacc, 5, tail=14)
    # uleiul și metalul aruncate de turbina veche
    kth = win(t, W(15, 'aruncat') - 0.3, L(16) + 1.6, 0.4, 0.8)
    pa = Poly(R_A + [(420, 1160), (560, 1240)])
    pdots(c, pa, t * 200, 54, '#c98f22', kth, 8, tail=10)
    kb = win(t, W(15, 'bucăți') - 0.3, L(16) + 1.2, 0.3, 0.5)
    for j in range(5):
        s = ((t - W(15, 'bucăți') + 0.3) * 330 - j * 150)
        if 0 < s < pa.L: x, y = pa.at(s); bit(c, x, y, 11, t * 7 + j, kb)
    kp = ramp(t, W(15, 'ulei') + 0.6, 3.2) * (1 - ramp(t, T_ACC + 0.4, 2.4))
    if kp > 0.01:
        hh = 46 * kp
        c.save(); c.clipRect(skia.Rect.MakeLTRB(298, 1018, 802, 1262))
        rrect(c, 300, 1262 - hh, 800, 1280, 10, P('#b07a18', 0.96)); c.drawLine(304, 1262 - hh, 796, 1262 - hh, P('#e8b44a', 0.9, stroke=3)); c.restore()
        c.drawPath(path_of([(196, 1100), (204, 1150), (250, 1158), (300, 1160)]), P('#b07a18', 0.9 * kp, stroke=12))
    rnd = np.random.RandomState(5); kbits = ramp(t, W(15, 'bucăți') + 1.2, 1.2)
    for j in range(9):                                        # așchiile din intercooler, apoi luate de aer
        x0 = 380 + rnd.rand() * 340; y0 = 1248 - rnd.rand() * 10; dly = 0.25 + rnd.rand() * 1.6; cyl = CYLX[j % 4]
        pj = Poly([(x0, y0), (x0 + 60, 1150), (800, 1140), (930, 1140), (930, 480), (830, 480), (cyl, 480), (cyl, 700)])
        s = (t - T_ACC - dly) * 720
        if s <= 0: bit(c, x0, y0, 10, rnd.rand() * 6, kbits)
        elif s < pj.L: x, y = pj.at(s); bit(c, x, y, 10, t * 11 + j, 1.0)
    for j in range(22):                                       # picăturile de ulei luate de aer
        x0 = 330 + rnd.rand() * 440; dly = 0.15 + rnd.rand() * 2.3; cyl = CYLX[j % 4]
        pj = Poly([(x0, 1240), (x0 + 50, 1150), (800, 1140), (930, 1140), (930, 480), (830, 480), (cyl, 480), (cyl, 700)])
        s = (t - T_ACC - dly) * 720
        if 0 < s < pj.L:
            x, y = pj.at(s); qx, qy = pj.at(s - 22); c.drawLine(qx, qy, x, y, P('#c98f22', 0.85, stroke=9)); c.drawCircle(x, y, 8, P('#e8b44a', 1.0))
    # etichete
    lab(c, 'Turbina', 190, 400, 60, 330, ramp(t, L(15), 0.3))
    lab(c, 'Furtun de admisie', 190, 860, 60, 980, ramp(t, L(15) + 0.3, 0.3), size=27)
    lab(c, 'Intercooler', 700, 1030, 1020, 980, ramp(t, L(15) + 0.6, 0.3), 'l')
    lab(c, 'Galeria de admisie', 700, 446, 1020, 330, ramp(t, L(15) + 0.9, 0.3), 'l')
    txt(c, 'MOTOR', 615, 912, 26, 'm9', WHT, 0.6, 'c')
    a1 = (1 - ramp(t, T_ACC - 0.3, 0.4))
    lab(c, 'Ulei adunat în intercooler', 480, 1250, 60, 1385, a1 * ramp(t, W(16, 'adună') - 0.2, 0.3), col=Y, dot=Y)
    lab(c, 'Bucăți de metal', 640, 1244, 1020, 1385, a1 * ramp(t, W(16, 'intercooler') - 0.4, 0.3), 'l', col=RED, dot=RED)
    chip(c, 'Rămân pe traseu și după ce schimbăm turbina', a1 * ramp(t, L(16) + 0.2, 0.4), size=34)
    stamp(c, 'ACCELERARE', 560, 990, Y, win(t, T_ACC - 0.1, W(17, 'motor') + 0.2, 0.3, 0.3), size=70)
    chip(c, 'Aerul le împinge în motor', ramp(t, W(17, 'aerul') - 0.2, 0.4), col=RED, size=42)
    c.restore()


# ------------------------------------------------------------------ fără / cu
def mini_turbo(c, cx, cy, s, t, redk, spin):
    c.saveLayerAlpha(skia.Rect.MakeLTRB(cx - 250, cy - 250, cx + 250, cy + 250), 255)
    c.save(); c.translate(cx, cy); c.scale(s, s); c.translate(-1110, -1265)
    K.draw_img(c, 'T1_A', 1.0, 0, 0); K.draw_img(c, 'T1_front', 1.0, 0, 0); c.restore()
    if redk > 0.01:
        p = P('#ff2a12', 0.62 * redk * (0.8 + 0.2 * math.sin(t * 8))); p.setBlendMode(skia.BlendMode.kSrcATop); c.drawPaint(p)
    c.restore()


def draw_cols(c, t, a):
    if a <= 0.003: return
    c.saveLayerAlpha(None, int(a * 255))
    for x0, x1, col, title in ((36, 528, RED, 'FĂRĂ aceste lucrări'), (552, 1044, GRN, 'CU aceste lucrări')):
        ap = ramp(t, L(19) - 0.2 if col == RED else L(20) - 0.2, 0.4)
        rrect(c, x0, 300, x1, 1420, 30, P('#0b1424', 0.86 * ap)); rrect(c, x0, 300, x1, 1420, 30, P(col, 0.7 * ap, stroke=4))
        rrect(c, x0, 300, x1, 384, 30, P(col, 0.92 * ap)); txt(c, title, (x0 + x1) / 2, 356, 36, 'm9', '#08101c', ap, 'c')
    aL = ramp(t, L(19) - 0.2, 0.4); aR = ramp(t, L(20) - 0.2, 0.4)
    # stânga: turbina, apoi motorul
    k1 = ramp(t, W(19, 'pierdeți') - 0.2, 0.8); k2 = ramp(t, W(19, 'motorul') - 0.5, 0.8)
    c.saveLayerAlpha(None, int(aL * 255))
    mini_turbo(c, 282, 640, 0.235, t, k1, 0)
    txt(c, 'Turbina abia montată', 282, 880, 31, 'm8', mix(WHT, RED, k1), 1.0, 'c')
    cross(c, 282, 640, k1, d=70, w=18)
    c.save(); c.clipRect(skia.Rect.MakeLTRB(40, 900, 524, 1340))
    c.saveLayerAlpha(skia.Rect.MakeLTRB(40, 900, 524, 1340), int(255 * ramp(t, W(19, 'cazurile') - 0.6, 0.5)))
    c.save(); c.translate(282, 1120); c.scale(0.40, 0.40); c.translate(-530, -860); c.drawImage(eng_img('A_motor', 0), 0, 0, K.SAMP); c.restore()
    if k2 > 0.01:
        p = P('#ff2a12', 0.6 * k2 * (0.8 + 0.2 * math.sin(t * 8))); p.setBlendMode(skia.BlendMode.kSrcATop); c.drawPaint(p)
    c.restore(); c.restore()
    cross(c, 282, 1120, k2, d=70, w=18)
    txt(c, 'În cazurile grave: motorul', 282, 1385, 31, 'm8', RED, ramp(t, W(19, 'cazurile') - 0.3, 0.4), 'c')
    c.restore()
    # dreapta: turbina lucrează în condițiile ei
    c.saveLayerAlpha(None, int(aR * 255))
    mini_turbo(c, 798, 640, 0.235, t, 0, 1)
    for j in range(3):
        ph = (t * 0.9 + j / 3.0) % 1.0; c.drawCircle(798, 640, 150 + 40 * ph, P(GRN, 0.35 * (1 - ph), stroke=5))
    txt(c, 'Turbina lucrează corect', 798, 880, 31, 'm8', GRN, 1.0, 'c')
    for i, s in enumerate(('Ulei curat', 'Filtru de ulei nou', 'Filtru de aer nou', 'Admisie curată')):
        ai = ramp(t, L(20) + 0.5 + i * 0.55, 0.3); yy = 990 + i * 96
        check(c, 610, yy - 12, ai, r=26); txt(c, s, 656, yy, 35, 'm8', WHT, ai)
    c.restore()
    c.restore()


# ------------------------------------------------------------------ peste secțiunea mare a turbinei
def anc(V, p3=None, key=None): return K.anchor(V, key=key, p3=p3)


def main_over(c, t, V, a_main):
    if a_main < 0.5: return
    al = (a_main - 0.5) * 2
    lb = lambda s, where, lx, ly, a, side='r', col=WHT, dot=Y: lab(
        c, s, *(anc(V, key=where) if isinstance(where, str) else anc(V, p3=where)), lx, ly, a * al, side, col, dot)
    FX = K.FX
    if t < L(2):                                              # cârligul
        stamp(c, 'CA NOUĂ', 540, 1300, GRN, al * ramp(t, W(0, 'nouă') - 0.25, 0.3), size=110)
        chip(c, 'Turbină recondiționată', al * ramp(t, W(0, 'recondiționată') - 0.2, 0.4), y=330, size=42)
        return
    if t < L(9):
        a1 = win(t, L(3) + 0.3, L(4) + 0.2, 0.4, 0.4)
        lb('Axul turbinei', (6.0, 0.0, -2.0), 1020, 1250, a1 * ramp(t, L(3) + 0.3, 0.3), 'l')
        lb('Lagăr', 'bush_c', 60, 640, a1 * ramp(t, W(3, 'nu') - 0.3, 0.3)); lb('Lagăr', 'bush_t', 1020, 640, a1 * ramp(t, W(3, 'nu') - 0.1, 0.3), 'l')
        stamp(c, 'PESTE 100.000 ROT/MIN', 540, 1330, Y, al * win(t, W(3, 'peste') - 0.1, L(4) + 0.3, 0.3, 0.3), size=74, rot=-4)
        a2 = win(t, L(4) + 1.0, L(6) - 0.3, 0.4, 0.4)
        lb('Peliculă de ulei: ax – lagăr', (FX + 2.5, 0.0, -4.2), 1020, 1385, a2 * ramp(t, W(4, 'peliculă') - 0.1, 0.3), 'l', col=Y)
        lb('Peliculă de ulei: lagăr – carcasă', (FX + 2.5, 0.0, 6.65), 1020, 430, a2 * ramp(t, W(4, 'peliculă') + 0.4, 0.3), 'l', col=Y)
        lb('Axul', (FX - 6.0, 0.0, -2.0), 60, 1385, a2 * ramp(t, L(4) + 1.2, 0.3))
        lb('Lagărul', (FX, 0.0, 5.3), 60, 430, a2 * ramp(t, L(4) + 1.4, 0.3))
        chip(c, 'Mai subțire decât un fir de păr', a2 * al * win(t, W(4, 'subțire') - 0.2, L(5) - 0.1, 0.35, 0.3), y=330, col=Y, size=40)
        chip(c, 'Uleiul: singurul lucru care ține axul în viață', a2 * al * ramp(t, W(5, 'singurul') - 0.3, 0.4), col=Y, size=34)
        a3 = win(t, L(6) + 0.2, L(7) - 0.2, 0.4, 0.3)
        lb('Funingine', (-13.0, 0.0, K.BJ_Z - 4), 60, 330, a3 * ramp(t, W(6, 'funingine') - 0.2, 0.3), col=RED, dot=RED)
        lb('Particule fine de metal', (-4.0, 0.0, 14.0), 1020, 330, a3 * ramp(t, W(6, 'particule') - 0.2, 0.3), 'l', col=RED, dot=RED)
        chip(c, 'Uleiul rămas după o turbină cedată', a3 * al * ramp(t, L(6) + 0.6, 0.4), col=RED, size=36)
        a4 = win(t, L(8), T_TRD + 0.2, 0.4, 0.4)
        chip(c, 'Ulei vechi + turbină nouă', a4 * al, y=330, col=RED, size=40)
        lb('Uleiul intră în turbină', (-13.0, 0.0, K.BJ_Z + 10), 60, 430, a4 * ramp(t, W(8, 'particulele') - 0.3, 0.3), col=RED, dot=RED)
        return
    if t < L(15) + 0.2:
        draw_airfilter(c, t, al, V); comp_over(c, t, V, al); return
    # concluzia: lista
    a7 = ramp(t, L(21) - 0.1, 0.5)
    x, y0 = 110, 1010
    rrect(c, 60, y0 - 110, 1020, y0 + 400, 30, P('#0b1424', a7 * al * 0.93)); rrect(c, 60, y0 - 110, 1020, y0 + 400, 30, P(Y, a7 * al * 0.55, stroke=3))
    txt(c, 'LA ORICE RECONDIȚIONARE DE TURBINĂ', x, y0 - 44, 37, 'm9', Y, a7 * al)
    its = [('Ulei nou', W(21, 'uleiul')), ('Filtru de ulei nou', W(21, 'filtrul')), ('Filtru de aer nou', W(21, 'filtrul', 1)), ('Admisie verificată și curățată', W(21, 'verificăm'))]
    for i, (s, t0) in enumerate(its):
        ai = al * ramp(t, t0 - 0.15, 0.3); yy = y0 + 50 + i * 92
        check(c, x + 26, yy - 14, ai, r=28); txt(c, s, x + 78, yy, 44, 'm8', WHT, ai)
    stamp(c, 'PARTE DIN REPARAȚIE', 540, 640, Y, al * ramp(t, W(22, 'parte') - 0.15, 0.3), size=86, rot=-4)
    chip(c, 'Nu sunt lucrări în plus', al * win(t, L(22) - 0.1, W(22, 'parte') + 0.1, 0.3, 0.3), y=640, size=44)


def header(c, t):
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W_, 250), P(shader=lin(0, 0, 0, 250, [skia.Color4f(0.02, 0.04, 0.07, 0.8).toColor(), skia.Color4f(0.02, 0.04, 0.07, 0.0).toColor()])))
    txt(c, 'ULEI, FILTRE, ADMISIE', 60, 150, 60, 'anton', WHT, 1.0, shadow=8)
    txt(c, 'de ce le facem la orice recondiționare de turbină', 62, 196, 29, 'm7', Y, 0.95)
    txt(c, 'MODEL 3D RECONSTRUIT · SCHEME EXPLICATIVE', 1020, 64, 20, 'm8', WHT, 0.45, 'r')
    c.drawRect(skia.Rect.MakeLTRB(0, 1440, W_, H_), P(shader=lin(0, 1440, 0, 1640, [skia.Color4f(0.02, 0.04, 0.07, 0.0).toColor(), skia.Color4f(0.02, 0.04, 0.07, 0.88).toColor()])))


def frame(t):
    surf = skia.Surface(W_, H_); c = surf.getCanvas()
    K.background(c, t)
    A = alphas(t); V = main_view(t)
    am = A['main'] * (1 - 0.45 * ramp(t, L(21) - 0.1, 0.6))
    draw_main(c, t, V, am)
    draw_engine_scene(c, t, A['eng']); draw_sump(c, t, A['sump']); draw_trd(c, t, A['tr']); draw_filter(c, t, A['filt'])
    draw_route(c, t, A['route']); draw_cyl(c, t, A['cyl']); draw_cols(c, t, A['cols'])
    header(c, t)
    main_over(c, t, V, A['main'])
    return surf.makeImageSnapshot()


def arr(t): return cv2.cvtColor(frame(t).toarray(colorType=skia.kRGBA_8888_ColorType), cv2.COLOR_RGBA2BGR)


if __name__ == '__main__':
    a = sys.argv[1:]; os.makedirs(os.path.join(HERE, 'proof'), exist_ok=True)
    if '--png' in a:
        for ts in a[a.index('--png') + 1].split(','): cv2.imwrite(os.path.join(HERE, 'proof', f't_{float(ts):06.2f}.jpg'), arr(float(ts)))
    elif '--sheet' in a:
        v = a[a.index('--sheet') + 1]
        ts = [float(x) for x in v.split(',')] if ',' in v else list(np.arange(1.0, END, float(v)))
        ims = []
        for x in ts:
            im = cv2.resize(arr(x), (360, 640), interpolation=cv2.INTER_AREA); cv2.putText(im, f'{x:.1f}', (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2); ims.append(im)
        while len(ims) % 5: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(os.path.join(HERE, 'proof', a[a.index('--sheet') + 2] if len(a) > a.index('--sheet') + 2 else 'sheet.jpg'),
                    np.vstack([np.hstack(ims[i:i + 5]) for i in range(0, len(ims), 5)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
    elif '--frames' in a:
        i = a.index('--frames'); out = a[i + 1]; os.makedirs(out, exist_ok=True)
        n = int(round((END + 1.0) * FPS)); f0 = int(a[i + 2]) if len(a) > i + 2 else 0; f1 = int(a[i + 3]) if len(a) > i + 3 else n
        for fi in range(f0, min(f1, n)):
            p = os.path.join(out, f'{fi:05d}.jpg')
            if os.path.exists(p): continue
            cv2.imwrite(p + '.tmp.jpg', arr(fi / FPS), [cv2.IMWRITE_JPEG_QUALITY, 93]); os.replace(p + '.tmp.jpg', p)
        print('FRAMES_DONE', f0, min(f1, n))
    print('end', END)
