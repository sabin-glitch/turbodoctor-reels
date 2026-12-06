# -*- coding: utf-8 -*-
"""pk.py — motorul de montaj al filmelor „Avantajele recondiționării” (9:16, 1080x1920, 30 fps).
Un rând din script.py = o scenă (funcție din modulul filmului) + titlul de pe ecran + subtitrarea.
  python3 pk.py <film> sheet [u] [out.jpg]        planșă de control (un cadru pe rând, la progresul u)
  python3 pk.py <film> frame <rând> <u> out.png   un cadru
  python3 pk.py <film> seg <f0> <f1> out.mp4      cadrele f0..f1-1 (fără sunet)
  python3 pk.py <film> audio out.wav              pista de voce
"""
import os, sys, json, math, subprocess, importlib
import numpy as np, cv2, skia
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from fk import *            # noqa: F401,F403  (font, C, P, lin, rad, txt, tw, rrect, sm, eio, eout, ramp, win, lerp, cl, h01, path_of, Poly)
import script as SCR

W, H, FPS = 1080, 1920, 30
ST = (0, 250, 1080, 1180)                                   # scena 3D: x0, y0, x1, y1
Y, G, R, B, WH, MUT, INK = '#FFD21F', '#4ADE80', '#FF4D4D', '#6FB1F0', '#FFFFFF', '#9AA4B2', '#0B0E12'
PL = os.environ.get('PLATES', '/home/claude/work/pl')
VO = os.environ.get('VO', os.path.join(HERE, 'vo'))
SAMP = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
XF = 0.32                                                   # trecerea dintre rânduri (s)


# ------------------------------------------------------------------ imagini
class Lay:
    """Un strat randat (RGBA). Coordonatele sunt ale planșei din care face parte."""
    def __init__(self, path, scale=1.0, ox=0.0, oy=0.0, den=1.0, arr=None):
        a = cv2.imread(path, cv2.IMREAD_UNCHANGED) if arr is None else arr
        if a is None: raise FileNotFoundError(path)
        if a.dtype == np.uint16: a = (a // 257).astype(np.uint8)
        if a.shape[2] == 3: a = np.dstack([a, np.full(a.shape[:2], 255, np.uint8)])
        if scale != 1.0:
            a = cv2.resize(a, (int(round(a.shape[1] * scale)), int(round(a.shape[0] * scale))), interpolation=cv2.INTER_AREA)
        a = cv2.cvtColor(a, cv2.COLOR_BGRA2RGBA)
        self.arr = a; self.h, self.w = a.shape[:2]; self.ox, self.oy, self.den = ox, oy, den
        al = a[..., 3]; ys, xs = np.where(al > 12)
        self.bb = (ox + xs.min() / den, oy + ys.min() / den, ox + xs.max() / den, oy + ys.max() / den) if len(xs) else (ox, oy, ox + self.w / den, oy + self.h / den)
        pm = a.astype(np.float32); pm[..., :3] *= pm[..., 3:4] / 255.0
        self.im = skia.Image.fromarray(np.ascontiguousarray(pm.astype(np.uint8)), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType).withDefaultMipmaps()
        self._aura = {}

    @property
    def c(self): return ((self.bb[0] + self.bb[2]) / 2, (self.bb[1] + self.bb[3]) / 2)

    def aura(self, col):
        """Halou + contur colorat în jurul piesei (calculat o dată)."""
        if col not in self._aura:
            pad = 28; al = cv2.copyMakeBorder(self.arr[..., 3], pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
            sm_ = cv2.resize(al, (al.shape[1] // 2, al.shape[0] // 2), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
            ring = cv2.dilate(sm_, np.ones((5, 5), np.uint8)); glow = np.clip(cv2.GaussianBlur(ring, (0, 0), 7) * 1.5, 0, 1)
            m = np.maximum(ring, glow * 0.85); r, g, b = hexc(col)
            out = np.dstack([m * r, m * g, m * b, m]) * 255
            im = skia.Image.fromarray(np.ascontiguousarray(out.astype(np.uint8)), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)
            self._aura[col] = (im, pad)
        return self._aura[col]


def tintf(col, k, gain=1.25):
    """Filtru de culoare: amestecă piesa cu luminanța ei colorată (k = tăria)."""
    r, g, b = hexc(col); L = (0.299, 0.587, 0.114); m = []
    for ch, c in enumerate((r, g, b)):
        row = [k * c * gain * L[j] + ((1 - k) if j == ch else 0.0) for j in range(3)] + [0.0, 0.0]; m += row
    m += [0, 0, 0, 1, 0]
    return skia.ColorFilters.Matrix(m)


class View:
    """Transformarea planșă -> ecran: centrul (cx, cy) al planșei ajunge în centrul dreptunghiului, la scara s."""
    def __init__(self, cx, cy, s, rect=ST): self.cx, self.cy, self.s, self.rect = cx, cy, s, rect

    @staticmethod
    def fit(bb, pad=40, rect=ST, top=0.5):
        x0, y0, x1, y1 = bb; rw, rh = rect[2] - rect[0] - 2 * pad, rect[3] - rect[1] - 2 * pad
        return View((x0 + x1) / 2, (y0 + y1) / 2, min(rw / max(1, x1 - x0), rh / max(1, y1 - y0)), rect)

    def mix(self, o, f): return View(lerp(self.cx, o.cx, f), lerp(self.cy, o.cy, f), lerp(self.s, o.s, f), self.rect)
    def zoom(self, k, dx=0, dy=0): return View(self.cx + dx, self.cy + dy, self.s * k, self.rect)

    def to(self, x, y):
        r = self.rect; return ((r[0] + r[2]) / 2 + (x - self.cx) * self.s, (r[1] + r[3]) / 2 + (y - self.cy) * self.s)


def bbu(*ls):
    bs = [l.bb if isinstance(l, Lay) else l for l in ls]
    return (min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs))


def put(cv, lay, v, dx=0.0, dy=0.0, a=1.0, tint=None, k=0.6, aura=None, aa=1.0, sc=1.0):
    """Desenează un strat; dx, dy în pixeli de planșă; tint = culoare (piesă uzată), aura = culoarea haloului."""
    if a <= 0.004: return
    X, Yy = v.to(lay.ox + dx, lay.oy + dy)
    if sc != 1.0:                                           # scalare în jurul centrului piesei
        cx, cy = v.to(lay.c[0] + dx, lay.c[1] + dy); X = cx + (X - cx) * sc; Yy = cy + (Yy - cy) * sc
    s = v.s * sc / lay.den
    if aura and aa > 0.004:
        im, pad = lay.aura(aura); cv.save(); cv.translate(X - pad * s, Yy - pad * s); cv.scale(s * 2, s * 2)
        cv.drawImage(im, 0, 0, SAMP, skia.Paint(Alphaf=cl(a * aa))); cv.restore()
    p = skia.Paint(Alphaf=cl(a))
    if tint: p.setColorFilter(tintf(tint, k))
    cv.save(); cv.translate(X, Yy); cv.scale(s, s); cv.drawImage(lay.im, 0, 0, SAMP, p); cv.restore()


# ------------------------------------------------------------------ text și panouri
def fit_size(s, size, maxw, name):
    w = tw(s, size, name); return size if w <= maxw else size * maxw / w


def wrap(s, size, maxw, name='m7'):
    out, cur = [], ''
    for wd in s.split():
        t = (cur + ' ' + wd).strip()
        if tw(t, size, name) <= maxw or not cur: cur = t
        else: out.append(cur); cur = wd
    if cur: out.append(cur)
    return out


def label(cv, v, pt, text, side='r', col=WH, a=1.0, dist=120, dy=0, sub=None, size=30, screen=False):
    """Etichetă cu linie de legătură; pt în coordonate de planșă (sau de ecran, cu screen=True)."""
    if a <= 0.004: return
    x, y = pt if screen else v.to(*pt)
    sx = {'r': 1, 'l': -1}.get(side, 0); sy = {'t': -1, 'b': 1}.get(side, 0)
    tx, ty = x + sx * dist, y + sy * dist + dy
    cv.drawLine(x, y, tx, ty, P(col, a * .9, stroke=2.5)); cv.drawCircle(x, y, 6, P(col, a)); cv.drawCircle(x, y, 11, P(col, a * .35, stroke=2))
    w = max(tw(text, size, 'm8'), tw(sub, size * .72, 'm6') if sub else 0) + 28; h = size + 22 + (size * .8 if sub else 0)
    bx = tx if sx > 0 else tx - w if sx < 0 else tx - w / 2
    bx = cl(bx, 14, W - w - 14); by = ty - h / 2 if sy == 0 else (ty - h if sy < 0 else ty)
    rrect(cv, bx, by, bx + w, by + h, 10, P('#0B0E12', a * .88)); rrect(cv, bx, by, bx + w, by + h, 10, P(col, a * .9, stroke=2))
    txt(cv, text, bx + 14, by + size + 6, size, 'm8', col, a)
    if sub: txt(cv, sub, bx + 14, by + size + 6 + size * .82, size * .72, 'm6', WH, a * .85)


def chip(cv, cx, cy, text, col=WH, a=1.0, size=30, fill=None, pad=20):
    if a <= 0.004: return 0
    w = tw(text, size, 'm8') + 2 * pad; h = size + 26
    rrect(cv, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, h / 2, P(fill or '#0B0E12', a * (.95 if fill else .88)))
    if not fill: rrect(cv, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, h / 2, P(col, a, stroke=2.5))
    txt(cv, text, cx, cy + size * .36, size, 'm8', INK if fill else col, a, 'c'); return w


def chips(cv, items, y, e, col=WH, size=28, gap=14, maxw=1000, rowh=74):
    """Rând(uri) de etichete care apar pe rând; e = progresul 0..1."""
    rows, cur, cw = [], [], 0
    for it in items:
        w = tw(it, size, 'm8') + 40
        if cur and cw + w + gap > maxw: rows.append((cur, cw)); cur, cw = [], 0
        cur.append((it, w)); cw += w + (gap if len(cur) > 1 else 0)
    if cur: rows.append((cur, cw))
    n = len(items); k = 0
    for ri, (row, rw) in enumerate(rows):
        x = W / 2 - rw / 2
        for it, w in row:
            a = sm((e * (n + 1) - k) * 1.6); c = col[k % len(col)] if isinstance(col, (list, tuple)) else col
            chip(cv, x + w / 2, y + ri * rowh - (1 - a) * 14, it, c, a, size); x += w + gap; k += 1


def bars(cv, x, y, w, items, e, h=64, gap=38):
    """Bare de preț: items = [(etichetă, fracție, culoare, text valoare)]."""
    for i, (lab, fr, col, val) in enumerate(items):
        yy = y + i * (h + gap + 34); a = sm(e * 3 - i * .6); f = eout(cl(e * 2.2 - i * .5)) * fr
        txt(cv, lab, x, yy - 12, 28, 'm8', WH, a)
        rrect(cv, x, yy, x + w, yy + h, 12, P('#1B2028', a)); rrect(cv, x, yy, x + max(18, w * f), yy + h, 12, P(col, a))
        txt(cv, val, x + max(18, w * f) + 16 if f < .6 else x + w * f - 18, yy + h * .7, 40, 'anton', col if f < .6 else INK, a, 'l' if f < .6 else 'r')


def stamp(cv, cx, cy, l1, l2, col, e, rot=-7, size=74):
    """Ștampilă care cade pe imagine."""
    if e <= 0: return
    k = 1 + (1 - eout(cl(e * 2.2))) * 1.1; a = cl(e * 4)
    w = max(tw(l1, size, 'anton'), tw(l2, size * .5, 'm8')) + 70; h = size + (size * .62 if l2 else 0) + 50
    cv.save(); cv.translate(cx, cy); cv.rotate(rot); cv.scale(k, k)
    rrect(cv, -w / 2, -h / 2, w / 2, h / 2, 16, P('#0B0E12', a * .82)); rrect(cv, -w / 2, -h / 2, w / 2, h / 2, 16, P(col, a, stroke=7))
    rrect(cv, -w / 2 + 12, -h / 2 + 12, w / 2 - 12, h / 2 - 12, 9, P(col, a * .8, stroke=2.5))
    txt(cv, l1, 0, -h / 2 + 34 + size * .82, size, 'anton', col, a, 'c')
    if l2: txt(cv, l2, 0, h / 2 - 30, size * .5, 'm8', col, a, 'c')
    cv.restore()


def xmark(cv, cx, cy, r, e, col=R, wdt=16):
    for i, (dx, dy) in enumerate(((1, 1), (-1, 1))):
        f = eout(cl(e * 2.4 - i * .5))
        if f > 0: cv.drawLine(cx - dx * r, cy - dy * r, cx - dx * r + 2 * dx * r * f, cy - dy * r + 2 * dy * r * f, P(col, 1, stroke=wdt))


def tick(cv, cx, cy, r, e, col=G, wdt=10):
    f = eout(cl(e))
    if f <= 0: return
    pts = [(cx - r * .55, cy + r * .05), (cx - r * .12, cy + r * .5), (cx + r * .62, cy - r * .45)]; pl = Poly(pts)
    q, _ = pl.at(np.linspace(0, pl.L * f, 16)); cv.drawPath(path_of([tuple(p) for p in q]), P(col, 1, stroke=wdt))


def crack(cv, pts, e, col=R):
    """Fisură desenată progresiv (stare simulată); pts în coordonate de ecran."""
    pl = Poly(pts); q, _ = pl.at(np.linspace(0, pl.L * eout(cl(e)), 60)); pa = path_of([tuple(p) for p in q])
    cv.drawPath(pa, P(col, .55, stroke=14, blur=8)); cv.drawPath(pa, P('#050505', 1, stroke=5)); cv.drawPath(pa, P(col, .9, stroke=1.6))


def jag(p0, p1, n=9, amp=16, salt=1.0):
    pts = []
    for i in range(n + 1):
        f = i / n; x = lerp(p0[0], p1[0], f); y = lerp(p0[1], p1[1], f); nx, ny = -(p1[1] - p0[1]), (p1[0] - p0[0]); L = math.hypot(nx, ny) or 1
        o = (h01(i, salt) - .5) * 2 * amp * (0 if i in (0, n) else 1); pts.append((x + nx / L * o, y + ny / L * o))
    return pts


def arrow(cv, p0, p1, col, a=1.0, wdt=6, head=22):
    if a <= 0.004: return
    cv.drawLine(p0[0], p0[1], p1[0], p1[1], P(col, a, stroke=wdt)); ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    pa = skia.Path(); pa.moveTo(p1[0] + head * .5 * math.cos(ang), p1[1] + head * .5 * math.sin(ang))
    for s in (1, -1): pa.lineTo(p1[0] - head * math.cos(ang) + s * head * .55 * math.sin(ang), p1[1] - head * math.sin(ang) - s * head * .55 * math.cos(ang))
    pa.close(); cv.drawPath(pa, P(col, a))


def gauge(cv, cx, cy, r, val, a=1.0, lab='', zone=(.62, .82), zc=G):
    """Cadran schematic: val 0..1; zona verde = intervalul bun."""
    if a <= 0.004: return
    a0, a1 = 150, 390
    rc = skia.Rect.MakeLTRB(cx - r, cy - r, cx + r, cy + r)
    cv.drawArc(rc, a0, a1 - a0, False, P('#2A313C', a, stroke=18, cap='butt'))
    cv.drawArc(rc, a0 + (a1 - a0) * zone[0], (a1 - a0) * (zone[1] - zone[0]), False, P(zc, a, stroke=18, cap='butt'))
    for i in range(11):
        an = math.radians(a0 + (a1 - a0) * i / 10); cv.drawLine(cx + (r - 22) * math.cos(an), cy + (r - 22) * math.sin(an), cx + (r - 36) * math.cos(an), cy + (r - 36) * math.sin(an), P(MUT, a, stroke=3))
    an = math.radians(a0 + (a1 - a0) * cl(val)); cv.drawLine(cx, cy, cx + (r - 30) * math.cos(an), cy + (r - 30) * math.sin(an), P(WH, a, stroke=7)); cv.drawCircle(cx, cy, 13, P(WH, a))
    if lab: txt(cv, lab, cx, cy + r * .62, 24, 'm8', MUT, a, 'c')


def checklist(cv, x, y, items, e, size=34, gap=78, col=G):
    n = len(items)
    for i, it in enumerate(items):
        a = sm(e * (n + .6) * 1.25 - i); yy = y + i * gap
        if a <= 0: continue
        cv.drawCircle(x + 26, yy, 26, P('#0B0E12', a)); cv.drawCircle(x + 26, yy, 26, P(col, a, stroke=4)); tick(cv, x + 26, yy, 22, a * 1.4, col, 7)
        txt(cv, it, x + 72, yy + size * .36, size, 'm8', WH, a)


def panel(cv, x0, y0, x1, y1, a=1.0, col='#11151B', bord='#2A313C'):
    rrect(cv, x0, y0, x1, y1, 22, P(col, a * .92)); rrect(cv, x0, y0, x1, y1, 22, P(bord, a, stroke=2))


def grid10(cv, lay, e, good=9, y=360, cell=204, rect=ST, cellh=None):
    """Zece piese; cele bune primesc bifă verde, pe rând; ultima, X (piesă nouă)."""
    ch = cellh or cell; v0 = View.fit(lay.bb, 0, (0, 0, cell - 24, ch - 24)); x0 = W / 2 - 2.5 * cell
    for i in range(10):
        cx = x0 + (i % 5 + .5) * cell; cy = y + (i // 5 + .5) * (ch + 50); a = sm(e * 5 - i * .12)
        v = View(lay.c[0], lay.c[1], v0.s, (cx - cell / 2, cy - ch / 2, cx + cell / 2, cy + ch / 2))
        f = sm(e * 14 - 2.2 - i * 1.0)
        put(cv, lay, v, a=a, tint=(R if i >= good else None), k=.55 * f)
        if i < good:
            cv.drawCircle(cx + cell * .28, cy + cell * .3, 24, P('#0B0E12', f)); cv.drawCircle(cx + cell * .28, cy + cell * .3, 24, P(G if i < good - 1 else Y, f, stroke=4)); tick(cv, cx + cell * .28, cy + cell * .3, 20, f * 1.3, G if i < good - 1 else Y, 6)
        else:
            xmark(cv, cx, cy, 44, f, R, 10)



def colorize(path, col, scale=1.0):
    """Mască (alb pe transparent) -> imagine colorată, de dat lui Lay(arr=...). Pentru motorina desenată «grafic»."""
    a = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if a.dtype == np.uint16: a = (a // 257).astype(np.uint8)
    al = (a[..., 3].astype(np.float32) / 255) * (a[..., :3].max(axis=2) > 24); r, g, b = hexc(col)
    return np.dstack([np.full(al.shape, b * 255), np.full(al.shape, g * 255), np.full(al.shape, r * 255), al * 255]).astype(np.uint8)


def PA(col, a=1.0, shader=None):
    """Vopsea care desenează doar peste ce e deja în strat (pentru stări simulate pe o piesă)."""
    p = P(col, a, shader=shader); p.setBlendMode(skia.BlendMode.kSrcATop); return p


def masked(cv, lay, v, over, dx=0.0, dy=0.0, a=1.0, **kw):
    """Desenează stratul, apoi over(cv) doar peste pixelii lui."""
    cv.saveLayer(None, skia.Paint(Alphaf=cl(a))); put(cv, lay, v, dx, dy, 1.0, **kw); over(cv); cv.restore()


def flow(cv, pts, t, n=8, col=B, size=7, speed=.5, a=1.0, tail=30, ph=0.0):
    """Particule cu coadă care merg pe o polilinie (coordonate de ecran)."""
    if a <= 0.004: return
    pl = Poly(pts)
    for j in range(n):
        f = (t * speed + j / n + ph) % 1.0; s0 = f * pl.L; q, _ = pl.at(np.array([max(0, s0 - tail), s0]))
        al = a * math.sin(f * math.pi) ** .6
        cv.drawLine(q[0][0], q[0][1], q[1][0], q[1][1], P(col, al * .55, stroke=size)); cv.drawCircle(q[1][0], q[1][1], size * .62, P(col, al))


def ico(cv, kind, cx, cy, s=1.0, col=WH, a=1.0, t=0.0):
    """Pictograme schematice, desenate din linii (într-un pătrat de ~200 px la s = 1)."""
    if a <= 0.004: return
    q = lambda w=6: P(col, a, stroke=w * s); R_ = lambda x0, y0, x1, y1, r=10, w=6: rrect(cv, cx + x0 * s, cy + y0 * s, cx + x1 * s, cy + y1 * s, r * s, q(w))
    Ln = lambda x0, y0, x1, y1, w=6: cv.drawLine(cx + x0 * s, cy + y0 * s, cx + x1 * s, cy + y1 * s, q(w))
    if kind == 'gauge': gauge(cv, cx, cy + 14 * s, 78 * s, .72 + .2 * math.exp(-t) * math.cos(t * 6), a)
    elif kind == 'bath':                                         # baia cu ultrasunete
        R_(-80, -6, 80, 70); R_(-26, 22, 26, 48, 5, 4)
        for j in range(3):
            o = ((t * .9 + j / 3) % 1); cv.drawArc(skia.Rect.MakeLTRB(cx - (30 + 46 * o) * s, cy - (40 + 46 * o) * s, cx + (30 + 46 * o) * s, cy + (20 + 46 * o) * s), 215, 110, False, P(col, a * (1 - o), stroke=5 * s))
    elif kind == 'micro':                                        # microscopul (lupă cu reper)
        cv.drawCircle(cx - 12 * s, cy - 12 * s, 54 * s, q()); Ln(28, 28, 76, 76, 12); Ln(-12, -40, -12, 16, 3); Ln(-40, -12, 16, -12, 3)
    elif kind == 'phone':
        R_(-40, -74, 40, 74, 14); Ln(-12, -56, 12, -56, 5); cv.drawCircle(cx, cy + 54 * s, 6 * s, P(col, a))
        for j in range(2): cv.drawArc(skia.Rect.MakeLTRB(cx + (30 + 22 * j) * s, cy - (50 + 22 * j) * s, cx + (74 + 44 * j) * s, cy - (6 - 22 * j) * s), -60, 80, False, P(col, a * (.5 + .5 * math.sin(t * 6 - j)), stroke=5 * s))
    elif kind == 'doc':                                          # fișa de testare
        R_(-56, -74, 56, 74, 8)
        for j in range(3): Ln(-36, -46 + j * 22, 36 - 16 * (j == 2), -46 + j * 22, 4)
        cv.drawPath(path_of([(cx + x * s, cy + y * s) for x, y in ((-36, 50), (-14, 30), (4, 42), (34, 14))]), q(5))
    elif kind == 'cert':                                         # certificatul de garanție
        R_(-56, -74, 56, 74, 8); Ln(-34, -44, 34, -44, 4); Ln(-34, -22, 20, -22, 4); cv.drawCircle(cx + 18 * s, cy + 34 * s, 24 * s, q(6)); tick(cv, cx + 18 * s, cy + 34 * s, 20 * s, 1, col, 5 * s)
    elif kind == 'box':                                          # piesele vechi, înapoi la client
        R_(-64, -30, 64, 66, 8); Ln(-64, -30, -40, -66); Ln(64, -30, 40, -66); Ln(-40, -66, 40, -66); Ln(-18, -30, -18, 0, 4); Ln(18, -30, 18, 0, 4); Ln(-18, 0, 18, 0, 4)
    elif kind == 'cam':                                          # camera care filmează
        R_(-70, -40, 30, 44, 10); cv.drawPath(path_of([(cx + 30 * s, cy - 10 * s), (cx + 74 * s, cy - 36 * s), (cx + 74 * s, cy + 40 * s), (cx + 30 * s, cy + 14 * s)], True), q())
        cv.drawCircle(cx - 44 * s, cy - 66 * s, 10 * s, P(R, a * (.4 + .6 * (math.sin(t * 5) > 0))))
    elif kind == 'mail':
        R_(-72, -46, 72, 46, 8); cv.drawPath(path_of([(cx - 72 * s, cy - 40 * s), (cx, cy + 8 * s), (cx + 72 * s, cy - 40 * s)]), q())
    elif kind == 'engine':                                       # martorul de motor
        cv.drawPath(path_of([(cx + x * s, cy + y * s) for x, y in ((-60, -20), (-36, -20), (-24, -40), (30, -40), (30, -20), (56, -20), (56, -6), (76, -6), (76, 40), (56, 40), (56, 30), (40, 50), (-30, 50), (-44, 30), (-60, 30))], True), q(7)); Ln(-10, -40, -10, -58, 7); Ln(-30, -58, 10, -58, 7)
    elif kind == 'drop':                                         # picătură (soluție / apă)
        pa = skia.Path(); pa.moveTo(cx, cy - 70 * s); pa.cubicTo(cx + 70 * s, cy + 10 * s, cx + 46 * s, cy + 70 * s, cx, cy + 70 * s); pa.cubicTo(cx - 46 * s, cy + 70 * s, cx - 70 * s, cy + 10 * s, cx, cy - 70 * s); cv.drawPath(pa, q())
    elif kind == 'air':                                          # aer cald
        for j in range(3):
            pts = [(cx + (-50 + j * 50 + 12 * math.sin(k * .9 + t * 4 + j)) * s, cy + (70 - k * 20) * s) for k in range(8)]; cv.drawPath(path_of(pts), q(6))


def cards(cv, items, e, t=0.0, y=ST[1] + 250, col=WH, size=26, arrows=True, w=300, h=330):
    """Carduri cu pictogramă și titlu, care se aprind pe rând: items = [(pictogramă, titlu, subtitlu)]."""
    n = len(items); gap = (W - 60 - n * w) / max(1, n - 1) if n > 1 else 0; x0 = 30
    for i, (ic, l1, l2) in enumerate(items):
        a = sm(e * (n + .8) * 1.2 - i); cx = x0 + w / 2 + i * (w + gap)
        if a <= 0: continue
        on = cl(e * (n + .8) * 1.2 - i - .2); c = col if on < 1 else G
        panel(cv, cx - w / 2, y, cx + w / 2, y + h, a, bord=c if on >= 1 else '#2A313C'); ico(cv, ic, cx, y + 120, 1.0, c, a, t)
        for j, ln in enumerate(wrap(l1, size, w - 30, 'm8')[:2]): txt(cv, ln, cx, y + 240 + j * (size + 6), size, 'm8', WH, a, 'c')
        if l2: txt(cv, l2, cx, y + h - 22, 20, 'm6', MUT, a, 'c')
        if arrows and i < n - 1 and gap > 20: arrow(cv, (cx + w / 2 + 4, y + h / 2), (cx + w / 2 + gap - 4, y + h / 2), MUT, a, 4, 14)


def bridge(cv, K, lay, v):
    """Trecerea de la «Pe scurt» la «Pe lung»: cuprinsul filmului."""
    put(cv, lay, v, a=.20); a = K.ts(0, .3); panel(cv, 110, 330, 970, 1120, a)
    txt(cv, 'CE URMEAZĂ', 540, 455, 96, 'anton', Y, a, 'c')
    caps = [c[1] for c in K.film.F['caps'] if c[1][:1].isdigit()]
    for i, c in enumerate(caps):
        ai = sm(K.u * (len(caps) + 2) * 1.3 - i); txt(cv, c, 190, 570 + i * (520 / max(5, len(caps))), 36 if len(caps) > 5 else 40, 'm8', WH, ai)


DASH = skia.DashPathEffect.Make([12, 9], 0)
def callout(cv, v, lay, tgt, sc, e, line=WH, **kw):
    """Piesa «scoasă» din ansamblu: pleacă din locul ei spre tgt (coordonate de ecran) și se mărește de sc ori; e = 0..1."""
    cx0, cy0 = v.to(*lay.c); tx, ty = lerp(cx0, tgt[0], e), lerp(cy0, tgt[1], e)
    if e > .03:
        cv.drawLine(cx0, cy0, tx, ty, P(line, .55 * e, stroke=2.5, pe=DASH)); cv.drawCircle(cx0, cy0, 7, P(line, .85 * e))
    put(cv, lay, v, (tx - cx0) / v.s, (ty - cy0) / v.s, sc=lerp(1.0, sc, e), **kw); return tx, ty


def no_scene(cv, K, lay, l1, p=(.30, .05, .60, .55), pad=110, tag_='STARE SIMULATĂ'):
    """Piesa distrusă cu adevărat: fisură + ștampila «piesă nouă»."""
    v = View.fit(lay.bb, pad); e = K.seg(.08, .5); put(cv, lay, v, tint=R, k=.3 * sm(e)); b = lay.bb
    p0 = v.to(b[0] + (b[2] - b[0]) * p[0], b[1] + (b[3] - b[1]) * p[1]); p1 = v.to(b[0] + (b[2] - b[0]) * p[2], b[1] + (b[3] - b[1]) * p[3])
    crack(cv, jag(p0, p1, 10, 20, 3), e); p2 = (lerp(p0[0], p1[0], .55), lerp(p0[1], p1[1], .55)); crack(cv, jag(p2, (p2[0] + 130, p2[1] + 70), 6, 14, 7), K.seg(.3, .6))
    stamp(cv, 540, ST[3] - 150, l1, '', R, K.seg(.55, .75), -5, 84); return dict(tag=tag_)


def price_scene(cv, K, draw_part, items, x=380, w=640, y=560, st=None):
    """Piesa în stânga, barele de preț în dreapta."""
    draw_part(); bars(cv, x, y, w, items, K.seg(.04, .5))
    if st: stamp(cv, x + w / 2, y - 170, st[0], st[1], G, K.seg(.62, .82), -6, 70)


# ------------------------------------------------------------------ cadrul comun
_BG = None
def background(cv):
    global _BG
    if _BG is None:
        s = skia.Surface(W, H); c = s.getCanvas()
        c.drawRect(skia.Rect.MakeWH(W, H), P(shader=lin(0, 0, 0, H, ['#161A21', '#0A0C10', '#07080B'], [0, .6, 1])))
        c.drawRect(skia.Rect.MakeWH(W, H), P(shader=rad(W / 2, 700, 900, ['#26303C', '#0A0C1000']), a=.55))
        for i in range(0, W + 1, 60): c.drawLine(i, ST[1], i, ST[3], P('#FFFFFF', .022, stroke=1))
        for j in range(ST[1], ST[3] + 1, 60): c.drawLine(0, j, W, j, P('#FFFFFF', .022, stroke=1))
        txt(c, 'TURBO DOCTOR', W / 2, 1150, 150, 'anton', '#FFFFFF', .035, 'c')      # marcajul discret de pe fundal
        _BG = s.makeImageSnapshot()
    cv.drawImage(_BG, 0, 0)


def header(cv, F, cap, prog, scurt):
    txt(cv, 'TURBO', 44, 196, 50, 'anton', WH); txt(cv, 'DOCTOR', 44 + tw('TURBO ', 50, 'anton'), 196, 50, 'anton', Y)
    txt(cv, 'RECONDIȚIONARE · ' + F['piesa'], 46, 232, 20, 'm8', MUT)
    if cap:
        col = Y if scurt else WH; size = 26; w = tw(cap, size, 'm8') + 36
        rrect(cv, W - 44 - w, 160, W - 44, 212, 26, P(col if scurt else '#0B0E12', 1));
        if not scurt: rrect(cv, W - 44 - w, 160, W - 44, 212, 26, P(WH, .9, stroke=2))
        txt(cv, cap, W - 44 - w / 2, 195, size, 'm8', INK if scurt else WH, 1, 'c')
    cv.drawLine(44, 246, W - 44, 246, P('#FFFFFF', .12, stroke=3)); cv.drawLine(44, 246, 44 + (W - 88) * cl(prog), 246, P(Y if scurt else WH, .9, stroke=3))


def headline(cv, ecr, t, d, vd=0.0):
    """Titlul de pe ecran (sub scenă): rândul 1 mare, rândul 2 mic; cifrele și cârligul „bubuie” (intrare mare, blitz, undă)."""
    if not ecr or t < 0: return
    ls = ecr.split('|'); l1 = ls[0]; l2 = ls[1] if len(ls) > 1 else ''
    out = 1 - ramp(t, d - .22, .2); a = cl(t / .12) * out; big = l1[:1].isdigit() or l1.startswith('PESTE 2'); hook = l1.endswith('?')
    size = fit_size(l1, 150 if big else 96 if hook else 84, 1000, 'anton'); k = 1 + (1 - eout(cl(t / .30))) * (1.5 if (big or hook) else .22)
    y1 = 1335 if big else 1305; sh = math.sin(t * 95) * 9 * (1 - cl(t / .36)) if (big or hook) else 0
    if (big or hook) and t < .14: cv.drawRect(skia.Rect.MakeWH(W, H), P(WH, .30 * (1 - t / .14)))          # blitz
    cv.save(); cv.translate(W / 2 + sh, y1 - size * .36); cv.scale(k, k)
    if (big or hook) and t < .6:
        for j in range(2): cv.drawCircle(0, 0, (300 + 160 * j) * eout(cl(t / .6)), P(Y if big else WH, .26 * (1 - cl(t / .6)), stroke=10 - 4 * j))
    txt(cv, l1, 0, size * .36, size, 'anton', Y if big else WH, a, 'c', shadow=10)
    cv.restore()
    if l2 and hook:                                                  # răspunsul la întrebarea din cârlig: apare odată cu a doua frază, mare, galben
        t2 = .46 * vd; a2 = cl((t - t2) / .12) * out; sz = fit_size(l2, 64, 1000, 'anton'); k2 = 1 + (1 - eout(cl((t - t2) / .3))) * 1.1
        if 0 <= t - t2 < .14: cv.drawRect(skia.Rect.MakeWH(W, H), P(Y, .22 * (1 - (t - t2) / .14)))
        cv.save(); cv.translate(W / 2, 1400); cv.scale(k2, k2); txt(cv, l2, 0, 0, sz, 'anton', Y, a2, 'c', shadow=8); cv.restore()
    elif l2:
        a2 = ramp(t, .22, .25) * out; sz = 34; lines = wrap(l2, sz, 1000, 'm8')
        if len(lines) > 2: sz = 29; lines = wrap(l2, sz, 1000, 'm8')
        for i, ln in enumerate(lines[:2]):
            txt(cv, ln, W / 2, (1392 if big else 1368) + i * (sz + 10), sz, 'm8', Y if not big else WH, a2, 'c', shadow=6)


def sub_chunks(text, maxc=30):
    """Împarte rândul rostit în bucăți scurte de subtitrare, cu ponderi după numărul de litere."""
    words = text.split(); ch, cur = [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if len(t) <= maxc or not cur: cur = t
        else: ch.append(cur); cur = w
        if cur and cur[-1] in '.?!:' and len(cur) > 10: ch.append(cur); cur = ''
    if cur: ch.append(cur)
    wts = [len(SCR.say(c)) + 3 for c in ch]; tot = float(sum(wts)); acc, out = 0.0, []
    for c, w in zip(ch, wts): out.append((acc / tot, (acc + w) / tot, c)); acc += w
    return out


def subtitle(cv, text, t, vd):
    if t < 0: return
    f = cl(t / max(.1, vd)) if t < vd + .25 else 2
    for a0, a1, c in sub_chunks(text):
        if a0 <= f < a1 or (f >= 1 and a1 >= .999 and f < 2):
            sz = fit_size(c, 46, 960, 'm8'); w = tw(c, sz, 'm8') + 44
            rrect(cv, W / 2 - w / 2, 1478, W / 2 + w / 2, 1478 + sz + 34, 14, P('#000000', .62))
            txt(cv, c, W / 2, 1478 + sz + 8, sz, 'm8', WH, 1, 'c'); break


def tag(cv, s, a=1.0):
    if s: txt(cv, s, W - 44, ST[1] + 34, 19, 'm8', MUT, .75 * a, 'r')


def endcard(cv, e, F):
    """Cartonul de final (reclamă plătită: cu telefon și site)."""
    a = sm(e * 3)
    if a <= 0: return
    cv.drawRect(skia.Rect.MakeWH(W, H), P('#07090C', a * .96))
    k = 1 + (1 - eout(cl(e * 2.5))) * .25
    cv.save(); cv.translate(W / 2, 640); cv.scale(k, k)
    txt(cv, 'TURBO', -tw('DOCTOR', 170, 'anton') / 2 - 14, 0, 170, 'anton', WH, a, 'c'); txt(cv, 'DOCTOR', tw('TURBO', 170, 'anton') / 2 + 14, 0, 170, 'anton', Y, a, 'c'); cv.restore()
    a2 = sm(e * 3 - .5)
    for i, ln in enumerate(F.get('final', ['CALITATEA UNEI PIESE NOI', 'LA 30–40% DIN PREȚ'])):
        txt(cv, ln, W / 2, 790 + i * 96, 80 if i else 56, 'anton', Y if i else WH, a2, 'c')
    a3 = sm(e * 3 - .9); chip(cv, W / 2, 1040, 'DIAGNOZĂ GRATUITĂ', G, a3, 44, fill=G, pad=34)
    txt(cv, 'Galați · București · Iași · Piatra Neamț', W / 2, 1150, 36, 'm8', WH, a3, 'c')
    a4 = sm(e * 3 - 1.3); txt(cv, '0739 065 065', W / 2, 1320, 120, 'anton', WH, a4, 'c'); txt(cv, 'turbodoctor.ro', W / 2, 1400, 44, 'm8', Y, a4, 'c')


# ------------------------------------------------------------------ cronologia
class Film:
    def __init__(self, fid):
        self.F = SCR.BY[fid]; self.id = fid; self.rows = self.F['rows']; self.n = len(self.rows)
        self.durs = json.load(open(os.path.join(VO, fid, 'durs.json')))
        cap0 = [c[0] for c in self.F['caps']]; t = 0.12; self.t0 = []
        for i in range(self.n):
            if (i + 1) in cap0 and i > 0: t += 0.30
            self.t0.append(t); t += self.durs[i] + (0.26 if i < 5 else 0.40)
        self.tend = t + 3.4; self.nf = int(round(self.tend * FPS)); self.t0.append(self.tend)
        self.mod = importlib.import_module('f_' + fid); self.prev = (None, None)

    def cap(self, i):
        c = ''
        for r, name in self.F['caps']:
            if r <= i + 1: c = name
        return c

    def row_at(self, t):
        i = 0
        while i + 1 < self.n and t >= self.t0[i + 1]: i += 1
        return i

    def scene(self, cv, i, t):
        d = self.t0[i + 1] - self.t0[i]; K = Ctx(i + 1, t, d, self.durs[i], self)
        fn = self.mod.SC.get(i + 1)
        if not fn: return None
        rc = skia.Rect.MakeLTRB(0, ST[1] - 2, W, ST[3] + 14); cv.saveLayer(rc, None); info = fn(cv, K)          # scena rămâne în dreptunghiul ei, cu margini estompate
        m = P(shader=lin(0, rc.top(), 0, rc.bottom(), [skia.ColorSetARGB(0, 0, 0, 0), skia.ColorSetARGB(255, 0, 0, 0), skia.ColorSetARGB(255, 0, 0, 0), skia.ColorSetARGB(0, 0, 0, 0)], [0, .028, .975, 1]))
        m.setBlendMode(skia.BlendMode.kDstIn); cv.drawRect(rc, m); cv.restore(); return info

    def frame(self, cv, T):
        i = self.row_at(T); t = T - self.t0[i]; d = self.t0[i + 1] - self.t0[i]; text, ecr, _ = self.rows[i]
        background(cv)
        if t < XF and i > 0:                                     # trecerea: scena dinainte, în starea ei finală
            if self.prev[0] != i - 1:
                s = skia.Surface(W, H); self.scene(s.getCanvas(), i - 1, self.t0[i] - self.t0[i - 1] - 1e-3); self.prev = (i - 1, s.makeImageSnapshot())
            cv.drawImage(self.prev[1], 0, 0, skia.SamplingOptions(), skia.Paint(Alphaf=1 - sm(t / XF)))
            cv.saveLayer(None, skia.Paint(Alphaf=sm(t / XF))); info = self.scene(cv, i, t); cv.restore()
        else:
            info = self.scene(cv, i, t)
        last = (i == self.n - 1)
        scurt = i < 5; prog = (T / self.t0[5]) if scurt else (T - self.t0[5]) / (self.t0[self.n - 1] - self.t0[5])
        header(cv, self.F, self.cap(i), prog, scurt)
        if info and info.get('tag'): tag(cv, info['tag'])
        if not last:
            headline(cv, ecr, t, d, self.durs[i]); subtitle(cv, text, t, self.durs[i])
        else:
            endcard(cv, cl((t - .15) / 2.2), self.F); subtitle(cv, text, t, self.durs[i])


class Ctx:
    def __init__(self, row, t, d, vd, film): self.row, self.t, self.d, self.vd, self.film = row, t, d, vd, film; self.u = cl(t / d)
    def seg(self, a, b): return cl((self.u - a) / max(1e-6, b - a))          # progresul într-o parte a rândului
    def ts(self, t0, dur=.5): return sm((self.t - t0) / dur)                 # apariție la t0 secunde


def new_surface():
    buf = np.zeros((H, W, 4), np.uint8); return buf, skia.Surface(buf)


def main():
    fid, cmd = sys.argv[1], sys.argv[2]; F = Film(fid)
    if cmd == 'sheet':
        u = float(sys.argv[3]) if len(sys.argv) > 3 else .8; out = sys.argv[4] if len(sys.argv) > 4 else f'/tmp/sheet_{fid}.jpg'
        rows = [int(x) for x in sys.argv[5].split(',')] if len(sys.argv) > 5 else list(range(1, F.n + 1)); ims = []
        for r in rows:
            buf, s = new_surface(); T = F.t0[r - 1] + u * (F.t0[r] - F.t0[r - 1]); F.frame(s.getCanvas(), T)
            ims.append(cv2.resize(cv2.cvtColor(buf, cv2.COLOR_RGBA2BGR), (360, 640), interpolation=cv2.INTER_AREA))
        cols = 6; ims += [np.zeros_like(ims[0])] * ((-len(ims)) % cols)
        cv2.imwrite(out, np.vstack([np.hstack(ims[k:k + cols]) for k in range(0, len(ims), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 84]); print(out)
    elif cmd == 'frame':
        r, u, out = int(sys.argv[3]), float(sys.argv[4]), sys.argv[5]; buf, s = new_surface()
        F.frame(s.getCanvas(), F.t0[r - 1] + u * (F.t0[r] - F.t0[r - 1])); cv2.imwrite(out, cv2.cvtColor(buf, cv2.COLOR_RGBA2BGR))
    elif cmd == 'seg':
        f0, f1, out = int(sys.argv[3]), min(int(sys.argv[4]), F.nf), sys.argv[5]
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                               '-c:v', 'libx264', '-preset', os.environ.get('PRESET', 'medium'), '-crf', os.environ.get('CRF', '19'), '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        buf, s = new_surface(); cv = s.getCanvas()
        for f in range(f0, f1):
            cv.clear(0xFF000000); F.frame(cv, f / FPS); ff.stdin.write(buf.tobytes())
        ff.stdin.close(); ff.wait(); print('SEG', f0, f1, out, flush=True)
    elif cmd == 'audio':
        import soundfile as sf
        sr = 22050; x = np.zeros(int(F.tend * sr) + sr, np.float32)
        for i in range(F.n):
            w, r = sf.read(os.path.join(VO, fid, 'r%02d.wav' % (i + 1)), dtype='float32'); assert r == sr
            k = int(F.t0[i] * sr); x[k:k + len(w)] += w
        sf.write(sys.argv[3], x[:int(F.tend * sr)], sr); print('AUDIO', round(F.tend, 2), 's')
    elif cmd == 'info':
        print(fid, 'rânduri', F.n, 'durată', round(F.tend, 1), 's', 'cadre', F.nf, 'pe scurt până la', round(F.t0[5], 1), 's')


if __name__ == '__main__':
    main()
