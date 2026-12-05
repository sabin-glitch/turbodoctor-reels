# -*- coding: utf-8 -*-
"""Reel TikTok 9:16 „Lagăre sau rulmenți?”: montaj (skia) peste straturile Blender din ../blender_turbo_lagare/out
(variantele A = lagăre flotante, B = lagăr fix, C = cartuș cu rulmenți).

  python3 film.py --info
  python3 film.py --png 3.0,12.5            -> proof/t_<t>.png
  python3 film.py --row 7 0.5 out.png       -> un cadru din rândul 7, la progresul 0.5
  python3 film.py --out seg.mp4 [--frames a b]
  python3 film.py --audio vo.wav            -> vocea pe cronologia filmului
Vocea: vo/rNN.wav + vo/durs.json (ttsgen.py pentru test; vocea finală se pune în aceleași fișiere).
"""
import os, sys, json, math, subprocess, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
COMP = os.path.join(HERE, '..', 'blender_turbo_lagare', 'comp')
sys.path.insert(0, COMP); sys.path.insert(0, HERE)
import numpy as np, skia, cv2


def _load(var):
    os.environ.update(FMT='V', VAR=var, CLEAN='0')
    sp = importlib.util.spec_from_file_location('comp' + var, os.path.join(COMP, 'comp.py'))
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


KK = {v: _load(v) for v in 'ABC'}
K = KK['A']
from fk import *
from script import ROWS

W, H, FPS = 1080, 1920, 30
Y, WHT, BG = K.Y, K.WHT, K.BG
RED, HOT, BLU, GRN = '#ff3b30', '#ff8a1e', '#4a63e8', '#3ddc84'
SAMP = K.SAMP
INFO = K.INFO
XB, RPB, R_SQ, CAGE_K, BJ_Z = K.XB, K.RPB, K.R_SQ, K.CAGE_K, K.BJ_Z
FX = K.FX

# ------------------------------------------------------------------ cronologia (din duratele vocii)
DURS = json.load(open(os.path.join(HERE, 'vo', 'durs.json')))
N = len(ROWS); assert len(DURS) == N
GAP, LEAD, TAIL = 0.34, 0.20, 2.6
T0, VS = [], []
t = 0.0
for i in range(N):
    T0.append(t); VS.append(t + LEAD + (0.12 if i == 0 else 0.0)); t = VS[-1] + DURS[i] + GAP
DUR = t - GAP + TAIL
T1 = T0[1:] + [DUR]
NF = int(round(DUR * FPS))


def row_at(tf):
    for i in range(N):
        if tf < T1[i]: return i, cl((tf - T0[i]) / max(1e-6, T1[i] - T0[i]))
    return N - 1, 1.0


def ph(u, a, b): return cl((u - a) / max(1e-6, b - a))
def _val(v, u): return v(u) if callable(v) else v


# ------------------------------------------------------------------ starea scenei din Blender
ST = {}
DIRTY = skia.ColorFilters.Matrix([.42, 0, 0, 0, 0, 0, .30, 0, 0, 0, 0, 0, .20, 0, 0, 0, 0, 0, 1, 0])


def _patch(Kx):
    orig_oil = Kx.draw_oil; orig_fd = Kx.flow_dots

    def draw_oil(c, t, z):
        a = ST.get('oil_a', 1.0)
        if a <= 0.01: return
        p = skia.Paint(); p.setAlphaf(a)
        if ST.get('oil_cf') is not None: p.setColorFilter(ST['oil_cf'])
        c.saveLayer(None, p); orig_oil(c, t, z); c.restore()
    Kx.draw_oil = draw_oil
    Kx.oil_front = lambda t: ST.get('oil', 9999.0)
    Kx.rotor_angle = lambda t: ST.get('ang', 0.0)
    Kx.omega = lambda t: ST.get('om', 180.0)
    Kx.tr_angle = lambda t: ST.get('tra', 0.0)
    Kx.flow_dots = lambda c, key, t, *a, **k: orig_fd(c, key, t + ST.get('tf', 0.0), *a, **k)


for _k in KK.values(): _patch(_k)

# ------------------------------------------------------------------ vederi
R_SC = (40, 300, 1040, 1280)
RT = (50, 292, 1030, 772)          # jumătatea de sus (rândurile cu două casete)
RB = (50, 800, 1030, 1280)
VW = K.fit_px(K.BBX['sec'], R_SC)
VE = K.fit_px(K.BBX['ext'], (60, 300, 1020, 1280))
VC = K.fit_view(K.box3(-42, 40, -44, 46, 0, 12), (40, 280, 1040, 1290))
VB = K.fit_view(K.box3(-3.5, 25.5, -10, 12), (20, 360, 1060, 1240))
VBB = K.fit_view(K.box3(-3.5, 24.5, -12, 11), (20, 360, 1060, 1240))
VBC = K.fit_view(K.box3(-1.5, 26.5, -13, 13), (20, 360, 1060, 1240))
VB2 = K.fit_view(K.box3(-31.5, 25.5, -11, 12), (30, 420, 1050, 1220))
VB2C = K.fit_view(K.box3(-33.0, 26.0, -12.5, 13.5), (30, 400, 1050, 1230))
VTH = K.fit_view(K.box3(-38.0, -12.0, -15.0, 17.0), (40, 330, 1040, 1260))
TRG = (540.0, 790.0, 410.0)
for _k in KK.values(): _k.TR_GEOM['V'] = TRG


def vmix(a, b, f): return K.interp_view(a, b, f) if a != b else a
def inset(r, d): return (r[0] + d, r[1] + d, r[2] - d, r[3] - d)
def S(V, x, z, y=0.0): return K.to_screen(V, K.proj((x, y, z)))


def M(c, var, ts, V, oil=9999.0, oil_a=1.0, cf=None, rect=None):
    ST.update(oil=oil, oil_a=oil_a, oil_cf=cf)
    if rect: c.save(); c.clipRect(skia.Rect.MakeLTRB(*rect), doAntiAlias=True)
    KK[var].draw_main(c, ts, V, 1.0)
    if rect: c.restore()


def TRV(c, var, tt, a=1.0):
    KK[var].draw_tr(c, tt, a)


def P2(var, ymm, zmm):
    """vederea transversală: (y, z) în mm -> ecran"""
    Kx = KK[var]; inf = Kx.tr_info(Kx.TR[-1][0] if var == 'B' else Kx.TR[0][0]); ppm = abs(inf['px_per_mm']) / 10.0
    zoom = TRG[2] / (12.0 * ppm)
    return TRG[0] - ymm * ppm * zoom, TRG[1] - zmm * ppm * zoom


# ------------------------------------------------------------------ cartușul (randarea „cart”)
_CM = np.array(INFO['cart']['M']); _CK = INFO['cart']['lens'] / INFO['cart']['sensor']; CS = INFO['cart']['size']


def cproj(p):
    q = _CM @ np.array([p[0], p[1], p[2], 1.0])
    return (0.5 + _CK * q[0] / -q[2]) * CS, (0.5 - _CK * q[1] / -q[2]) * CS


def cart(c, cx, cy, s, a=1.0, ang=None, rect=None):
    """cartușul cu rulmenți, cu bilele pe orbită (bucla de 18 cadre a coliviei); întoarce funcția de proiecție pe ecran"""
    if a > 0.003:
        ang = ST.get('ang', 0.0) * CAGE_K if ang is None else ang
        k = int(math.floor((ang % 45.0) / 2.5 + 1e-6)) % 18
        if rect: c.save(); c.clipRect(skia.Rect.MakeLTRB(*rect), doAntiAlias=True)
        K.draw_img(c, 'cartC_static', s, cx - CS * s / 2, cy - CS * s / 2, alpha=a)
        K.draw_img(c, f'cartC_b{k:02d}', s, cx - CS * s / 2, cy - CS * s / 2, alpha=a)
        if rect: c.restore()
    def pr(p):
        x, y = cproj(p); return cx + (x - CS / 2) * s, cy + (y - CS / 2) * s
    return pr


# ------------------------------------------------------------------ elemente comune
def glow(c, x, y, r, col, a, core='#fff2c0'):
    if a <= 0.01: return
    p = skia.Paint(AntiAlias=True); p.setBlendMode(skia.BlendMode.kPlus)
    p.setShader(skia.GradientShader.MakeRadial(skia.Point(x, y), r, [C(core, a).toColor(), C(col, a * .75).toColor(), C(col, 0).toColor()], [0, .35, 1]))
    c.drawCircle(x, y, r, p)


def chip(c, s, x, y, a, size=34, col=Y, fg=BG, align='c'):
    if a <= 0.01: return
    w = tw(s, size, 'm9') + 44; x0 = x - w / 2 if align == 'c' else (x if align == 'l' else x - w)
    dy = 14 * (1 - a)
    rrect(c, x0, y - size * .95 + dy, x0 + w, y + size * .55 + dy, 14, P(col, a))
    txt(c, s, x0 + 22, y + dy, size, 'm9', fg, a)


def tag(c, s, x, y, a, size=24):
    if a <= 0.01: return
    w = tw(s, size, 'm8') + 28
    rrect(c, x - w / 2, y - size * .9, x + w / 2, y + size * .5, 10, P('#0b1424', a * .85)); rrect(c, x - w / 2, y - size * .9, x + w / 2, y + size * .5, 10, P(WHT, a * .35, stroke=1.5))
    txt(c, s, x, y, size, 'm8', WHT, a * .9, 'c')


def lab2(c, text, axy, lxy, a, side='r', dot=Y, size=28):
    """etichetă cu linie de legătură; linia pleacă din capătul casetei aflat mai aproape de punct"""
    if a <= 0.01: return
    ax, ay = axy; lx, ly = lxy; w_ = tw(text, size, 'm8') + 28
    x0 = lx if side == 'r' else lx - w_
    ex = x0 - 2 if ax < x0 + w_ / 2 else x0 + w_ + 2; ey = ly - size * 0.19
    c.drawCircle(ax, ay, 6, P(dot, a)); c.drawCircle(ax, ay, 12, P(dot, a * 0.35, stroke=2))
    c.drawPath(path_of([(ax, ay), (ex, ey)]), P(dot, a * 0.85, stroke=2.4))
    rrect(c, x0, ly - size * 0.86, x0 + w_, ly + size * 0.48, 12, P('#0b1424', a * 0.9))
    rrect(c, x0, ly - size * 0.86, x0 + w_, ly + size * 0.48, 12, P(dot, a * 0.55, stroke=2))
    txt(c, text, x0 + 14, ly, size, 'm8', WHT, a)


def lab(c, V, text, p3, lxy, a, side='r', dot=Y, size=28):
    lab2(c, text, K.to_screen(V, K.proj(p3)), lxy, a, side, dot, size)


def arrow(c, p0, p1, col, a, w=7.0, both=False):
    if a <= 0.01: return
    c.drawLine(p0[0], p0[1], p1[0], p1[1], P(col, a, stroke=w))
    for (a_, b_) in ([(p0, p1), (p1, p0)] if both else [(p0, p1)]):
        ang = math.atan2(b_[1] - a_[1], b_[0] - a_[0]); hd = w * 3.0
        c.drawPath(path_of([(b_[0] + math.cos(ang) * hd * .5, b_[1] + math.sin(ang) * hd * .5),
                            (b_[0] + math.cos(ang + 2.5) * hd, b_[1] + math.sin(ang + 2.5) * hd),
                            (b_[0] + math.cos(ang - 2.5) * hd, b_[1] + math.sin(ang - 2.5) * hd)], True), P(col, a))


def panel(c, r, a=1.0, title=None, col=WHT):
    rrect(c, r[0], r[1], r[2], r[3], 22, P('#060b14', .38 * a)); rrect(c, r[0], r[1], r[2], r[3], 22, P(col, .28 * a, stroke=2.0))
    if title: chip(c, title, r[0] + 22, r[1] + 52, a, 30, col=Y if col == WHT else col, align='l')


def big(c, s, x, y, size, col, a, align='c'):
    txt(c, s, x, y + 14 * (1 - a), size, 'anton', col, a, align, stroke=10, scol='#060b14', shadow=10)


SECT = [(0, 'INTRO'), (1, 'TURBINA CLASICĂ · LAGĂRE'), (6, 'BALL BEARING · RULMENȚI'), (10, 'AVANTAJE'), (11, 'DEZAVANTAJE'), (15, 'PE SCURT'), (16, '')]


def header(c, tf, i):
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, 260), P(shader=lin(0, 0, 0, 260, [skia.Color4f(.02, .04, .07, .85).toColor(), skia.Color4f(.02, .04, .07, 0).toColor()])))
    a = ramp(tf, T1[0] - 0.1, 0.4)
    txt(c, 'LAGĂRE SAU RULMENȚI?', 56, 150, 46, 'anton', WHT, a, shadow=8)
    s = [n for k, n in SECT if k <= i][-1]
    if s and i > 0:
        w = tw(s, 26, 'm9') + 32
        rrect(c, 56, 176, 56 + w, 220, 11, P(Y, a)); txt(c, s, 72, 208, 26, 'm9', BG, a)
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W * cl(tf / DUR), 7), P(Y, .9))


def onscreen(c, s, a, y=1395):
    if a <= 0.01 or not s: return
    size = 60
    lines = K.wrap_lines(s, size, 'anton', 960)
    if len(lines) > 1 and ' · ' in s: lines = s.split(' · ')
    wmax = max(tw(l, size, 'anton') for l in lines)
    if wmax > 980: size = 60 * 980 / wmax
    dy = 16 * (1 - a); y0 = y - (len(lines) - 1) * size * .58
    for k, ln in enumerate(lines):
        txt(c, ln, W / 2, y0 + k * size * 1.16 + dy, size, 'anton', Y, a, 'c', stroke=10, scol='#060b14', shadow=10)


def _chunks(i):
    """subtitrări: bucăți scurte, cu timpi proporționali cu numărul de litere (vocea de test nu are timpi pe cuvinte)"""
    ws = ROWS[i][1].split(); ch, cur, n = [], [], 0
    for w in ws:
        if cur and (n + len(w) > 25 or (cur[-1][-1:] in '.?!:;' and n >= 6) or (cur[-1][-1:] == ',' and n >= 14)):
            ch.append(cur); cur, n = [], 0
        cur.append(w); n += len(w) + 1
    if cur: ch.append(cur)
    wt = [sum(len(w) + 1.2 + (2.5 if w[-1:] in '.?!:' else 1.0 if w[-1:] == ',' else 0) for w in c_) for c_ in ch]
    tot = sum(wt); out = []; acc = 0.0
    for c_, w_ in zip(ch, wt):
        out.append((' '.join(c_), VS[i] + DURS[i] * acc / tot, VS[i] + DURS[i] * (acc + w_) / tot)); acc += w_
    return out


CH = [_chunks(i) for i in range(N)]


_WJ = os.path.join(HERE, 'vo', 'words.json')
WORDS = json.load(open(_WJ)) if os.path.exists(_WJ) else None      # timpii pe cuvinte ai vocii finale: [text, start, sfârșit] în rând
if WORDS is not None and len(WORDS) != N: WORDS = None


def _wchunks(i):
    ch, cur, n = [], [], 0
    for w in WORDS[i]:
        if cur and (n + len(w[0]) > 25 or (cur[-1][0][-1:] in '.?!:;' and n >= 6) or (cur[-1][0][-1:] == ',' and n >= 14)):
            ch.append(cur); cur, n = [], 0
        cur.append(w); n += len(w[0]) + 1
    if cur: ch.append(cur)
    return ch


WCH = [_wchunks(i) for i in range(N)] if WORDS else None


def subtitles(c, tf, i):
    if WCH is None:
        for s, a, b in CH[i]:
            if a - 0.05 <= tf < b + (0.25 if (s, a, b) == CH[i][-1] else -0.05):
                size = 54; f = font('m9', size); wd = f.measureText(s)
                if wd > 1000: size = 54 * 1000 / wd; f = font('m9', size); wd = f.measureText(s)
                c.drawString(s, W / 2 - wd / 2, 1525, f, P('#05080e', .95, stroke=12)); c.drawString(s, W / 2 - wd / 2, 1525, f, P(WHT, 1.0))
        return
    t = tf - VS[i]; chs = WCH[i]
    for k, ch in enumerate(chs):
        t_a = ch[0][1] - 0.06; t_b = chs[k + 1][0][1] - 0.06 if k + 1 < len(chs) else ch[-1][2] + 0.3
        if not (t_a <= t < t_b): continue
        size = 54; f = font('m9', size); sp = f.measureText(' ')
        ww = [f.measureText(w[0]) for w in ch]; tot = sum(ww) + sp * (len(ch) - 1)
        if tot > 1000: size = 54 * 1000 / tot; f = font('m9', size); sp = f.measureText(' '); ww = [f.measureText(w[0]) for w in ch]; tot = sum(ww) + sp * (len(ch) - 1)
        x = W / 2 - tot / 2
        for w, wd in zip(ch, ww):
            on = w[1] - 0.03 <= t < w[2] + 0.02
            c.drawString(w[0], x, 1525, f, P('#05080e', .95, stroke=12)); c.drawString(w[0], x, 1525, f, P(Y if on else WHT, 1.0)); x += wd + sp


def endcard(c, a, tf):
    if a <= 0.01: return
    c.drawRect(skia.Rect.MakeWH(W, H), P('#060b14', a * .96))
    if a > .98: K.background(c, tf)
    cx = W / 2; cy = 520
    txt(c, 'TURBO', cx, cy, 190, 'anton', WHT, a, 'c'); txt(c, 'DOCTOR', cx, cy + 196, 190, 'anton', Y, a, 'c')
    txt(c, 'Nu schimbăm doar turbina. Căutăm cauza.', cx, cy + 290, 38, 'm7', WHT, a * .92, 'c')
    rrect(c, cx - 330, cy + 350, cx + 330, cy + 450, 28, P(Y, a)); txt(c, 'DIAGNOZĂ GRATUITĂ', cx, cy + 417, 46, 'm9', BG, a, 'c')
    txt(c, '0739 065 065', cx, cy + 590, 110, 'anton', WHT, a, 'c')
    txt(c, 'GALAȚI · BUCUREȘTI · IAȘI · PIATRA NEAMȚ', cx, cy + 670, 31, 'm8', WHT, a * .85, 'c')
    txt(c, 'TURBINE · INJECTOARE · FILTRE DE PARTICULE', cx, cy + 760, 27, 'm8', Y, a * .8, 'c')


# ================================================================== scenele (câte una pe rând)
def s_hook(c, u, tf):
    op = sm(ph(u, .50, .68)); zo = eio(ph(u, .60, .92))
    for var, r, name, price in (('A', RT, 'LAGĂRE', '€'), ('C', RB, 'RULMENȚI', '€ € €')):
        panel(c, r)
        Ve = K.fit_px(K.BBX['ext'], inset(r, 26)); Vb = K.fit_view(K.box3(-27.0, 27.0, -12.0, 12.0), inset(r, 30))
        M(c, var, 1.0 + 4.2 * op, vmix(Ve, Vb, zo), rect=inset(r, 2))
        a_p = win(u, .26, .56, .08, .08)
        if a_p > .01:
            col = WHT if var == 'A' else RED
            rrect(c, r[2] - 300, r[1] + 26, r[2] - 26, r[1] + 106, 16, P('#0b1424', .9 * a_p)); rrect(c, r[2] - 300, r[1] + 26, r[2] - 26, r[1] + 106, 16, P(col, .8 * a_p, stroke=3))
            txt(c, price, r[2] - 163, r[1] + 86, 54, 'm9', col, a_p, 'c')
        big(c, name, r[0] + 30, r[3] - 28, 76, Y if var == 'C' else WHT, ramp(u, .70, .1), 'l')
    a_q = win(u, .0, .24, .05, .06)
    big(c, 'ARATĂ LA FEL', W / 2, 800, 64, WHT, a_q)


def s_hidro(c, u, tf):
    V = vmix(vmix(VW, VC, eio(ph(u, .0, .22))), VB, eio(ph(u, .72, .95)))
    d = 175.0 * ph(u, .16, .62)
    M(c, 'A', 18.0, V, oil=9999.0 if d >= 174.9 else d)
    a = win(u, .22, .70, .06, .05)
    lab(c, V, 'Ulei sub presiune, de la motor', (-13.0, 0.0, BJ_Z), (600, 330), a * ramp(u, .22, .05), 'r')
    lab(c, V, 'Lagăr', (FX, 0.0, 5.3), (1010, 640), a * ramp(u, .46, .05), 'l')
    lab(c, V, 'Lagăr', (-FX, 0.0, 5.3), (70, 640), a * ramp(u, .50, .05), 'r')
    a2 = ramp(u, .88, .08)
    lab(c, V, 'Peliculă de ulei', (FX + 2.5, 0.0, -4.2), (1010, 1210), a2, 'l')
    lab(c, V, 'Axul', (FX - 6.0, 0.0, -1.0), (70, 1210), a2, 'r')


def s_flot(c, u, tf):
    f = sm(ph(u, .36, .46))
    if f < 1:
        c.saveLayerAlpha(None, int(255 * (1 - f)))
        M(c, 'A', 26.0, VB)
        K.axis_ring(c, VB, 23.0, 5.2, tf, 220.0, '#ffffff', 1.0); K.axis_ring(c, VB, FX, 7.8, tf, 110.0, Y, 1.0)
        lab(c, VB, 'Bucșă flotantă (bronz)', (FX, 0.0, 5.3), (70, 420), ramp(u, .06, .08), 'r')
        c.restore()
    if f > 0:
        c.saveLayerAlpha(None, int(255 * f)); TRV(c, 'A', 34.0 + tf % 6.0)
        a = ramp(u, .52, .08)
        lab2(c, 'Bucșa: ≈ ½ din turația axului', P2('A', 3.9, 3.9), (70, 330), a, 'r')
        lab2(c, 'Peliculă exterioară', P2('A', -4.75, 4.75), (1010, 410), a, 'l')
        lab2(c, 'Peliculă interioară', P2('A', -2.97, -2.97), (1010, 1250), a, 'l')
        lab2(c, 'Axul', P2('A', 0.0, -2.0), (70, 1250), a, 'r')
        c.restore()


def s_fix(c, u, tf):
    f = sm(ph(u, .40, .50))
    if f < 1:
        c.saveLayerAlpha(None, int(255 * (1 - f)))
        M(c, 'B', 26.0, VBB)
        K.axis_ring(c, VBB, 23.0, 5.2, tf, 220.0, '#ffffff', 1.0)
        lab(c, VBB, 'Lagăr dintr-o singură piesă', (FX, 0.0, 5.3), (70, 420), ramp(u, .06, .08), 'r')
        lab(c, VBB, 'Știft', (0.0, 0.0, -10.0), (70, 1210), ramp(u, .16, .08), 'r')
        c.restore()
    if f > 0:
        c.saveLayerAlpha(None, int(255 * f)); TRV(c, 'B', 38.2 + tf % 2.0)
        a = ramp(u, .56, .08)
        x0, y0 = P2('B', 1.22, -5.15); x1, y1 = P2('B', -1.22, -11.6); pulse = 0.65 + 0.35 * math.sin(tf * 5.0)
        rr = skia.Rect.MakeLTRB(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
        c.drawRect(rr, P(Y, a * 0.35 * pulse, stroke=12.0, blur=6.0)); c.drawRect(rr, P(Y, a * 0.95, stroke=3.0))
        lab2(c, 'Știftul ține lagărul pe loc', P2('B', 0.0, -9.5), (70, 1250), a, 'r')
        lab2(c, 'Lagărul nu se rotește', P2('B', 3.8, 3.8), (70, 330), a, 'r')
        lab2(c, 'Axul se rotește', P2('B', 0.0, 1.5), (1010, 410), a, 'l')
        c.restore()


def s_axial(c, u, tf):
    V = vmix(VB2, VTH, eio(ph(u, .0, .28)))
    M(c, 'A', 26.0, V)
    a = ramp(u, .22, .1); pulse = .6 + .4 * math.sin(tf * 5.5)
    for z in (9.3, -9.3):
        x, y = S(V, -27.4, z); glow(c, x, y, 95, HOT, a * .55 * pulse)
    p0 = S(V, -22.0, 0.0); p1 = S(V, -33.0, 0.0); sh = 26 * math.sin(tf * 4.0)
    arrow(c, (p0[0] + 150 + sh, p0[1] - 150), (p0[0] - 60 + sh, p0[1] - 150), WHT, a * .95, 9, both=True)
    tag(c, 'forțe axiale', p0[0] + 45, p0[1] - 185, a, 26)
    lab(c, V, 'Lagăr axial (bronz)', (-27.4, 0.0, -9.5), (70, 1200), ramp(u, .30, .08), 'r')
    lab(c, V, 'Guler axial, pe ax', (-24.9, 0.0, 7.0), (1010, 420), ramp(u, .42, .08), 'l')


def s_frec(c, u, tf):
    V = vmix(VW, VB2, eio(ph(u, .30, .62)))
    M(c, 'A', 9.0, V)
    a = ramp(u, .42, .12); pulse = .55 + .45 * math.sin(tf * 6.0)
    for sx in (-1, 1):
        for z in (5.3, -5.3):
            x, y = S(V, sx * FX, z); glow(c, x, y, 130, HOT, a * .8 * pulse)
    for z in (9.3, -9.3):
        x, y = S(V, -27.4, z); glow(c, x, y, 110, HOT, a * .7 * pulse)
    lab(c, V, 'Frecare în pelicula de ulei', (FX, 0.0, -5.3), (1010, 1210), ramp(u, .52, .08), 'l', dot=HOT)
    lab(c, V, 'Frecare în lagărul axial', (-27.4, 0.0, 9.3), (70, 430), ramp(u, .62, .08), 'r', dot=HOT)


def s_cartus(c, u, tf):
    f = sm(ph(u, .56, .66))
    if f < 1:
        c.saveLayerAlpha(None, int(255 * (1 - f)))
        z = 0.58 + 0.04 * eio(ph(u, 0, .6))
        pr = cart(c, 510, 800, z)
        for k, (s, p3, lxy, side) in enumerate((('Inel exterior', (2.0, -6.0, -6.2), (70, 1150), 'r'), ('Bile', (-XB, -4.2, 4.2), (70, 500), 'r'),
                                              ('Colivie', (XB - 1.9, -1.6, 6.0), (1010, 470), 'l'), ('Inel interior', (4.0, -3.5, 3.5), (1010, 1130), 'l'))):
            lab2(c, s, pr(p3), lxy, ramp(u, .10 + .08 * k, .06), side)
        c.restore()
    if f > 0:
        c.saveLayerAlpha(None, int(255 * f)); M(c, 'C', 26.0, VB2C)
        lab(c, VB2C, 'Cartușul, în carcasa centrală', (3.0, 0.0, 7.6), (1010, 440), ramp(u, .70, .06), 'l')
        lab(c, VB2C, 'Bile', (-XB, 0.0, -RPB), (70, 1200), ramp(u, .76, .06), 'r')
        c.restore()


def s_rost(c, u, tf):
    TRV(c, 'C', 34.0 + tf % 6.0)
    lab2(c, 'Bilele se rostogolesc', P2('C', 4.24, 4.24), (70, 330), ramp(u, .08, .08), 'r')
    lab2(c, 'Inel exterior: stă pe loc', P2('C', -5.75, 5.75), (1010, 410), ramp(u, .20, .08), 'l')
    lab2(c, 'Ax + inel interior: se rotesc', P2('C', 0.0, -2.0), (70, 1250), ramp(u, .32, .08), 'r')
    lab2(c, 'Colivie', P2('C', -2.3, -5.5), (1010, 1250), ramp(u, .44, .08), 'l')


def s_faraax(c, u, tf):
    V = VB2C
    M(c, 'C', 26.0, V)
    a = ramp(u, .08, .1)
    dx, dz = 2.9 * math.sin(math.radians(24)), 2.9 * math.cos(math.radians(24))
    for sx in (-1, 1):
        for zs in (-1, 1):
            p0 = S(V, sx * (XB + dx), zs * (RPB - dz)); p1 = S(V, sx * (XB - dx), zs * (RPB + dz))
            c.drawLine(*p0, *p1, P(Y, a * .95, stroke=5.0)); c.drawCircle(*p0, 7, P(Y, a)); c.drawCircle(*p1, 7, P(Y, a))
    lab(c, V, 'Contact unghiular', (XB - dx, 0.0, RPB + dz), (1010, 440), ramp(u, .16, .08), 'l')
    a2 = ramp(u, .34, .1); p0 = S(V, 0.0, 0.0); sh = 30 * math.sin(tf * 4.0)
    arrow(c, (p0[0] - 130 + sh, p0[1] - 8), (p0[0] + 130 + sh, p0[1] - 8), WHT, a2 * .95, 9, both=True)
    tag(c, 'forțe axiale, în ambele sensuri', p0[0], p0[1] + 44, a2, 26)
    a3 = ramp(u, .58, .1); x, y = S(V, -27.4, -9.5)
    c.drawCircle(x, y, 54, P(Y, a3 * (.6 + .4 * math.sin(tf * 5)), stroke=4.0))
    lab(c, V, 'Fără lagăr axial: doar un capac', (-27.4, 0.0, -9.5), (70, 1215), a3, 'r')


def s_amort(c, u, tf):
    V = vmix(VC, VBC, eio(ph(u, .50, .78)))
    d = 175.0 * ph(u, .04, .46)
    M(c, 'C', 18.0, V, oil=9999.0 if d >= 174.9 else d)
    a = win(u, .10, .56, .06, .05)
    lab(c, V, 'Restrictor: debit mic de ulei', (0.0, 0.0, 16.5), (1010, 560), a * ramp(u, .12, .05), 'l')
    lab(c, V, 'Cartuș', (-6.0, 0.0, 7.6), (70, 650), a * ramp(u, .30, .05), 'r')
    a2 = ramp(u, .80, .08)
    lab(c, V, 'Peliculă de amortizare', (XB + 2.0, 0.0, R_SQ), (1010, 430), a2, 'l')
    lab(c, V, 'Jet de ulei spre bile', (14.0, 0.0, -7.1), (70, 1215), a2, 'r')


def s_castig(c, u, tf):
    panel(c, RT); M(c, 'C', 9.0, K.fit_px(K.BBX['sec'], inset(RT, 14)), rect=inset(RT, 2))
    r = RB; panel(c, r)
    x0, y0, x1, y1 = r[0] + 110, r[1] + 40, r[2] - 60, r[3] - 170
    c.drawLine(x0, y1, x1, y1, P(WHT, .7, stroke=3)); c.drawLine(x0, y1, x0, y0, P(WHT, .7, stroke=3))
    txt(c, 'timp', x1, y1 + 34, 24, 'm8', WHT, .8, 'r')
    c.save(); c.rotate(-90, x0 - 40, (y0 + y1) / 2); txt(c, 'presiune de supraalimentare', x0 - 40, (y0 + y1) / 2, 22, 'm8', WHT, .8, 'c'); c.restore()
    yt = y0 + 40; c.drawLine(x0, yt, x1, yt, P(WHT, .35, stroke=2, pe=skia.DashPathEffect.Make([12, 10], 0)))
    txt(c, 'presiunea cerută', x1, yt - 12, 22, 'm8', WHT, .6, 'r')
    g = ph(u, .10, .62)

    def curve(k):
        pts = []
        for j in range(0, 101):
            s = j / 100.0
            if s > g: break
            v = 1 / (1 + math.exp(-(s * k - 0.46) / 0.085)); pts.append((x0 + (x1 - x0) * s, y1 - (y1 - yt) * v))
        return pts
    for k, col, wd in ((1.0, WHT, 6.0), (1.15, Y, 7.0)):
        pts = curve(k)
        if len(pts) > 1: c.drawPath(path_of(pts), P(col, 1.0, stroke=wd))
    a = ramp(u, .18, .08)
    txt(c, 'RULMENȚI', x0 + 40, y0 + 130, 32, 'm9', Y, a, 'l'); txt(c, 'LAGĂRE', x0 + 560, y1 - 50, 32, 'm9', WHT, a, 'l')
    a2 = ramp(u, .66, .08)
    big(c, 'RULMENȚI: ≈ 15% MAI REPEDE', W / 2, r[3] - 70, 54, Y, a2)
    txt(c, 'Garrett, turbine cu rulmenți față de cele cu lagăre', W / 2, r[3] - 24, 23, 'm7', WHT, .75 * a2, 'c')


def s_cost(c, u, tf):
    panel(c, RT); Vb = K.fit_view(K.box3(-25.0, 25.0, -10.5, 10.5), inset(RT, 40)); M(c, 'A', 26.0, Vb, rect=inset(RT, 2))
    panel(c, RB); cart(c, 505, 1030, 0.54, rect=inset(RB, 2))
    for r, s, n, col, t0 in ((RT, 'BUCȘE DIN BRONZ', 1, WHT, .06), (RB, 'CARTUȘ: OȚEL DE RULMENT, BILE CERAMICE', 4, RED, .30)):
        a = ramp(u, t0, .08)
        chip(c, s, r[0] + 22, r[1] + 52, a, 28, col=Y, align='l')
        txt(c, 'COST', r[0] + 30, r[3] - 34, 30, 'm9', WHT, a, 'l')
        g = eout(ph(u, t0 + .06, t0 + .30)); bw = 170 * n * g
        rrect(c, r[0] + 140, r[3] - 64, r[0] + 140 + 700, r[3] - 26, 10, P('#0b1424', .8 * a))
        if bw > 4: rrect(c, r[0] + 140, r[3] - 64, r[0] + 140 + bw, r[3] - 26, 10, P(col, a))
    tag(c, 'bare ilustrative, nu prețuri', W / 2, 786, ramp(u, .40, .1), 22)


def s_schimb(c, u, tf):
    out = eio(ph(u, .14, .40)); inn = eio(ph(u, .40, .68))
    cart(c, 510 - 900 * out, 780, 0.60, a=1 - out)
    if inn > 0:
        cart(c, 510 + 900 * (1 - inn), 780, 0.60, a=inn)
        glow(c, 510 + 900 * (1 - inn), 780, 420, Y, .10 * inn * (1 - ph(u, .7, .9)))
    a = ramp(u, .46, .1)
    if a > .01:
        c.save(); c.rotate(-7, 540, 1130)
        rrect(c, 150, 1076, 930, 1178, 16, P('#0b1424', .85 * a)); rrect(c, 150, 1076, 930, 1178, 16, P(Y, a, stroke=5))
        txt(c, 'CARTUȘ NOU, COMPLET', 540, 1150, 60, 'anton', Y, a, 'c'); c.restore()


def s_murdar(c, u, tf):
    TRV(c, 'C', 34.0 + tf % 6.0)
    ang = ST.get('tra', 0.0) * CAGE_K
    # marca rămâne pe calea de rulare a inelului exterior, în dreapta-sus (unghi fix pe ecran)
    th = math.radians(-45.0); rm = RPB + 1.5
    mx, my = P2('C', -rm * math.cos(th), -rm * math.sin(th))
    hit = ph(u, .22, .26)
    # particula vine pe calea de rulare
    if u < .26:
        k = ph(u, .04, .24); th2 = th - math.radians(70 * (1 - k)); px, py = P2('C', -rm * math.cos(th2), -rm * math.sin(th2))
        c.drawCircle(px, py, 9, P(RED, 1.0)); c.drawCircle(px, py, 18, P(RED, .35))
    if hit > 0:
        d = ((ang + 22.5) % 45.0) - 22.5; fl = math.exp(-(d / 5.0) ** 2)
        glow(c, mx, my, 70 + 60 * fl, RED, .35 + .6 * fl)
        c.drawCircle(mx, my, 10, P('#1a0505', .95)); c.drawCircle(mx, my, 13, P(RED, .9, stroke=3))
        lab2(c, 'Urmă pe calea de rulare', (mx, my), (1010, 400), ramp(u, .32, .08), 'l', dot=RED)
    lab2(c, 'Particulă dură din ulei', P2('C', -5.2, 6.4), (70, 330), win(u, .04, .30, .05, .05), 'r', dot=RED)


def s_cald(c, u, tf):
    V = VBC
    hot = ph(u, .10, .60)
    M(c, 'C', 16.0, V, cf=DIRTY if hot > .45 else None)
    # căldura vine dinspre turbină
    hx, hy = S(V, 30.0, 0.0)
    p = skia.Paint(AntiAlias=True); p.setBlendMode(skia.BlendMode.kPlus)
    p.setShader(skia.GradientShader.MakeRadial(skia.Point(hx + 120, hy), 900, [C(RED, .60 * hot).toColor(), C(HOT, .25 * hot).toColor(), C(HOT, 0).toColor()], [0, .45, 1]))
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), p)
    # depuneri de ulei ars pe bile și pe căile de rulare (stare simulată)
    g = ph(u, .34, .92)
    for zs in (1, -1):
        for j in range(150):
            if h01(j, 3 + zs) > g * 1.1: continue
            an = h01(j, 1 + zs) * 6.283; rr = (0.75 + 0.75 * h01(j, 7 + zs)) * 1.5
            ax = XB + math.cos(an) * rr * 1.25; rz = RPB + math.sin(an) * rr
            x, y = S(V, ax, zs * rz); r = 3.5 + 6.5 * h01(j, 11)
            c.drawCircle(x, y, r, P('#1c1109', .88)); c.drawCircle(x - r * .25, y - r * .25, r * .4, P('#4a2e16', .7))
    lab(c, V, 'Ulei ars pe rulment', (XB + 1.3, 0.0, RPB + 1.6), (70, 430), ramp(u, .46, .08), 'r', dot=RED)
    lab(c, V, 'Căldura vine dinspre turbină', (25.5, 0.0, -9.0), (1010, 1215), ramp(u, .16, .08), 'l', dot=HOT)


TAB = [('Frecare', 'mai mare', 'mică', 2), ('Răspuns', 'bun', 'mai rapid', 2), ('Lagăr axial', 'separat', 'nu are', 2),
       ('Ulei', 'debit mare', 'debit mic', 2), ('Cost', 'mic', 'mare', 1), ('Reparație', 'bucșe noi', 'cartuș nou', 1)]


def s_scurt(c, u, tf):
    r = (50, 300, 1030, 1280); panel(c, r)
    xc = (330, 610, 880); y = 400
    big(c, 'LAGĂRE', xc[1], y, 50, WHT, ramp(u, .02, .06)); big(c, 'RULMENȚI', xc[2], y, 50, Y, ramp(u, .06, .06))
    c.drawLine(80, y + 34, 1000, y + 34, P(WHT, .4, stroke=2))
    for k, (nm, a_, b_, best) in enumerate(TAB):
        a = ramp(u, .10 + .085 * k, .07); yy = y + 140 + k * 128; dy = 12 * (1 - a)
        txt(c, nm, 86, yy + dy, 36, 'm8', WHT, a * .9, 'l')
        for j, s in ((1, a_), (2, b_)):
            on = best == j
            wd = tw(s, 34, 'm9') + 40
            if on: rrect(c, xc[j] - wd / 2, yy - 44 + dy, xc[j] + wd / 2, yy + 20 + dy, 14, P(Y, a))
            else: rrect(c, xc[j] - wd / 2, yy - 44 + dy, xc[j] + wd / 2, yy + 20 + dy, 14, P(WHT, a * .35, stroke=2))
            txt(c, s, xc[j], yy + dy, 34, 'm9', BG if on else WHT, a, 'c')
        c.drawLine(80, yy + 54, 1000, yy + 54, P(WHT, .14 * a, stroke=1.5))
    txt(c, 'galben = avantajul', 1000, r[3] - 26, 22, 'm7', WHT, .6 * ramp(u, .6, .1), 'r')


def s_td(c, u, tf):
    M(c, 'C', 44.0, VW)


OM = 180.0
SHOTS = [
    dict(draw=s_hook, om=lambda u: OM * ramp(u, .66, .14), corner='MODEL 3D RECONSTRUIT'),
    dict(draw=s_hidro), dict(draw=s_flot), dict(draw=s_fix), dict(draw=s_axial), dict(draw=s_frec),
    dict(draw=s_cartus), dict(draw=s_rost), dict(draw=s_faraax), dict(draw=s_amort),
    dict(draw=s_castig, om=lambda u: 40 + 320 * ph(u, .05, .6), corner='MODEL 3D RECONSTRUIT · GRAFIC SCHEMATIC, CURBE ILUSTRATIVE'),
    dict(draw=s_cost), dict(draw=s_schimb),
    dict(draw=s_murdar, corner='MODEL 3D RECONSTRUIT · STARE SIMULATĂ'),
    dict(draw=s_cald, om=lambda u: OM * (1 - ph(u, .0, .25)), corner='MODEL 3D RECONSTRUIT · STARE SIMULATĂ'),
    dict(draw=s_scurt, corner=''), dict(draw=s_td, end=True, corner=''),
]
assert len(SHOTS) == N, (len(SHOTS), N)

_ANG = np.zeros(NF + 3); _TRA = np.zeros(NF + 3)
for f in range(1, NF + 3):
    i, u = row_at((f - 1) / FPS); om = _val(SHOTS[i].get('om', OM), u)
    _ANG[f] = _ANG[f - 1] + om / FPS; _TRA[f] = _TRA[f - 1] + om / 180.0 * 110.0 / FPS

XF = 0.36


def draw_row(c, i, u, tf, alpha):
    if alpha <= 0.003: return
    c.saveLayerAlpha(None, int(alpha * 255))
    SHOTS[i]['draw'](c, u, tf)
    c.restore()


def frame(tf):
    surf = skia.Surface(W, H); c = surf.getCanvas()
    K.background(c, tf)
    i, u = row_at(tf); sp = SHOTS[i]
    f = min(NF + 2, int(round(tf * FPS)))
    ST.clear(); ST.update(tf=tf, ang=float(_ANG[f]), tra=float(_TRA[f]), om=_val(sp.get('om', OM), u))
    d = tf - T0[i]
    if i > 0 and d < XF:
        draw_row(c, i - 1, 1.0, tf, 1.0)
        ST.update(om=_val(sp.get('om', OM), u)); draw_row(c, i, u, tf, sm(d / XF))
    else:
        draw_row(c, i, u, tf, 1.0)
    c.drawRect(skia.Rect.MakeLTRB(0, 1250, W, H), P(shader=lin(0, 1250, 0, 1480, [skia.Color4f(.02, .04, .07, 0).toColor(), skia.Color4f(.02, .04, .07, .9).toColor()])))
    header(c, tf, i)
    txt(c, sp.get('corner', 'MODEL 3D RECONSTRUIT · JOCURI MĂRITE'), W - 56, 208, 19, 'm8', WHT, .45, 'r')
    if not sp.get('end'):
        onscreen(c, ROWS[i][2], win(tf, T0[i] + 0.25, T1[i] - 0.05, 0.3, 0.25))
    subtitles(c, tf, i)
    if sp.get('end'): endcard(c, ramp(tf, T0[i] + 0.15, 0.7), tf)
    return surf.makeImageSnapshot()


def render(out, f0=0, f1=None):
    f1 = NF if f1 is None else min(f1, NF)
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', os.environ.get('PRESET', 'medium'), '-crf', os.environ.get('CRF', '18'),
                          '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for fi in range(f0, f1):
        p.stdin.write(frame(fi / FPS).toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
    p.stdin.close(); p.wait()


def audio(out):
    import soundfile as sf
    sr = None; buf = None
    for i in range(N):
        x, r = sf.read(os.path.join(HERE, 'vo', 'r%02d.wav' % (i + 1)), dtype='float32')
        if x.ndim > 1: x = x.mean(1)
        if sr is None: sr = r; buf = np.zeros(int((DUR + 0.5) * sr), np.float32)
        a = int(VS[i] * sr); buf[a:a + len(x)] += x[:len(buf) - a]
    sf.write(out, buf[:int(DUR * sr)], sr)


if __name__ == '__main__':
    a = sys.argv[1:]
    if '--info' in a:
        for i in range(N): print(i + 1, ROWS[i][0], round(T0[i], 2), round(VS[i], 2), round(T1[i], 2), '|', ROWS[i][2])
        print('DUR', round(DUR, 2), NF)
    elif '--png' in a:
        os.makedirs(os.path.join(HERE, 'proof'), exist_ok=True)
        for ts in a[a.index('--png') + 1].split(','):
            frame(float(ts)).save(os.path.join(HERE, 'proof', 't_%06.2f.png' % float(ts)), skia.kPNG)
    elif '--row' in a:
        k = a.index('--row'); i = int(a[k + 1]) - 1; u = float(a[k + 2])
        frame(T0[i] + u * (T1[i] - T0[i]) - 1e-4).save(a[k + 3], skia.kPNG)
    elif '--audio' in a:
        audio(a[a.index('--audio') + 1])
    elif '--out' in a:
        o = a[a.index('--out') + 1]
        if '--frames' in a:
            k = a.index('--frames'); render(o, int(a[k + 1]), int(a[k + 2]))
        else: render(o)
