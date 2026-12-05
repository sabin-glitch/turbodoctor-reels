# -*- coding: utf-8 -*-
"""Motorul de montaj al filmului "Turbina cu geometrie variabila" (skia-python).
Totul se deseneaza in unitati 1080x1920 si se scaleaza cu SCALE (1 = previzualizare, 2 = 4K)."""
import os, sys, json, math, hashlib, collections
import numpy as np
import skia

HERE = os.path.dirname(os.path.abspath(__file__))
SCALE = float(os.environ.get('SCALE', '1'))
LAND = os.environ.get('ORIENT', 'P') == 'L'
W, H = (int(1920 * SCALE), int(1080 * SCALE)) if LAND else (int(1080 * SCALE), int(1920 * SCALE))
FPS = 30
PL = os.environ.get('PLATES', os.path.join(HERE, 'plates'))
TL = os.environ.get('TLAYERS', '/home/claude/L/out')
FONTS = os.environ.get('FONTS', '/home/claude/turbodoctor-reels/assets/fonts')
STAGE = (0.0, 330.0, 1080.0, 1170.0)          # x, y, w, h (zona imaginii)

YEL = (255, 212, 0); WHITE = (245, 247, 250); GREY = (150, 160, 172); ORANGE = (255, 138, 36); BLUE = (70, 160, 255)
AMBER = (232, 160, 28); RED = (235, 64, 52); GREEN = (72, 200, 110); DARK = (13, 17, 23); VAC = (150, 120, 255)

_tf = {}
def tface(name):
    if name not in _tf:
        _tf[name] = skia.Typeface.MakeFromFile(os.path.join(FONTS, name))
    return _tf[name]
def font(kind, size):
    f = {'anton': 'Anton_400Regular.ttf', 'b': 'Montserrat_700Bold.ttf', 'sb': 'Montserrat_600SemiBold.ttf', 'xb': 'Montserrat_800ExtraBold.ttf'}[kind]
    ft = skia.Font(tface(f), size); ft.setSubpixel(True); ft.setEdging(skia.Font.Edging.kAntiAlias); return ft
def col(c, a=1.0):
    return skia.Color(int(c[0]), int(c[1]), int(c[2]), int(max(0, min(1, a)) * 255))
def paint(c=WHITE, a=1.0, stroke=None, blend=None, cap=True):
    p = skia.Paint(AntiAlias=True); p.setColor(col(c, a))
    if stroke is not None:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke)
        if cap: p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if blend: p.setBlendMode(blend)
    return p
SAMP = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def seg(u, a, b): return clamp((u - a) / max(1e-6, b - a))
def lerp(a, b, t): return a + (b - a) * t
def rnd(i, k=0):
    h = hashlib.md5(('%d_%d' % (i, k)).encode()).digest()
    return int.from_bytes(h[:4], 'little') / 4294967296.0

# ------------------------------------------------------------------ imagini
_img = collections.OrderedDict(); _inf = {}
def img(path):
    if path in _img:
        _img.move_to_end(path); return _img[path]
    im = skia.Image.open(path)
    if im is None: raise RuntimeError('lipseste ' + path)
    im = im.makeRasterImage() if hasattr(im, 'makeRasterImage') else im
    _img[path] = im
    while len(_img) > int(os.environ.get('IMGCACHE', '26')): _img.popitem(last=False)
    return im
def plate(name): return img(os.path.join(PL, name + '.png'))
def pinfo(name):
    if name not in _inf: _inf[name] = json.load(open(os.path.join(PL, name + '.json')))
    return _inf[name]

class View:
    """transformarea plansei in zona de imagine. v = (cx, cy, zw): centrul (normalizat) si latimea vizibila (fractiune din plansa)."""
    def __init__(s, rect, pw, ph, v):
        s.rect = rect; s.pw = pw; s.ph = ph
        x, y, w, h = rect; cx, cy, zw = v
        s.k = w / (zw * pw); s.ox = x + w / 2 - cx * pw * s.k; s.oy = y + h / 2 - cy * ph * s.k
    def P(s, nx, ny): return (s.ox + nx * s.pw * s.k, s.oy + ny * s.ph * s.k)
    def draw(s, c, im, a=1.0, src=None, dst_n=None, tint=None):
        p = skia.Paint(AntiAlias=True)
        if tint is not None: p.setColorFilter(skia.ColorFilters.Blend(col(tint), skia.BlendMode.kSrcIn))
        if a < 1.0: p.setAlphaf(clamp(a))
        if dst_n is None: dst = skia.Rect.MakeXYWH(s.ox, s.oy, s.pw * s.k, s.ph * s.k)
        else:
            x0, y0 = s.P(dst_n[0], dst_n[1]); x1, y1 = s.P(dst_n[2], dst_n[3]); dst = skia.Rect.MakeLTRB(x0, y0, x1, y1)
        c.drawImageRect(im, src or skia.Rect.MakeWH(im.width(), im.height()), dst, SAMP, p)

def vlerp(v0, v1, t):
    t = ease(t); return (lerp(v0[0], v1[0], t), lerp(v0[1], v1[1], t), v0[2] * (v1[2] / v0[2]) ** t)

def clip_rect(c, rect):
    c.save(); c.clipRect(skia.Rect.MakeXYWH(*rect))

# ------------------------------------------------------------------ text
def text(c, s, x, y, kind='b', size=30, color=WHITE, a=1.0, align='l', shadow=True):
    ft = font(kind, size); w = ft.measureText(s)
    if align == 'c': x -= w / 2
    elif align == 'r': x -= w
    if shadow: c.drawString(s, x + 2, y + 2, ft, paint((0, 0, 0), 0.55 * a))
    c.drawString(s, x, y, ft, paint(color, a)); return w
def wrap(s, kind, size, maxw):
    ft = font(kind, size); out = []; cur = ''
    for w in s.split(' '):
        t = (cur + ' ' + w).strip()
        if ft.measureText(t) <= maxw or not cur: cur = t
        else: out.append(cur); cur = w
    if cur: out.append(cur)
    return out
def rrect(c, x, y, w, h, r, color, a=1.0, stroke=None):
    c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, paint(color, a, stroke))
def label(c, p, s, dx=60, dy=-50, a=1.0, color=YEL, size=27):
    """eticheta cu linie de la punctul p (coordonate ecran)."""
    if a <= 0: return
    x, y = p; ft = font('b', size); w = ft.measureText(s) + 26; h = size + 20
    bx = x + dx - (w if dx < 0 else 0); by = y + dy - h / 2
    bx = clamp(bx, 16, 1080 - w - 16)
    ax = bx if dx >= 0 else bx + w
    c.drawLine(x, y, ax, by + h / 2, paint(color, 0.9 * a, 2.5))
    c.drawCircle(x, y, 6, paint(color, a)); c.drawCircle(x, y, 11, paint(color, 0.5 * a, 2.5))
    rrect(c, bx, by, w, h, 8, (10, 13, 18), 0.86 * a); rrect(c, bx, by, w, h, 8, color, 0.9 * a, 2)
    c.drawString(s, bx + 13, by + h - 13, ft, paint(WHITE, a))
def ring(c, p, r, t, a=1.0, color=YEL):
    k = 0.5 + 0.5 * math.sin(t * 5.0)
    c.drawCircle(p[0], p[1], r * (1 + 0.05 * k), paint(color, a * (0.65 + 0.35 * k), 4.5))
    c.drawCircle(p[0], p[1], r * (1.12 + 0.05 * k), paint(color, a * 0.25, 2.5))
def arrow(c, p0, p1, color=YEL, a=1.0, w=6.0, head=20.0):
    c.drawLine(p0[0], p0[1], p1[0], p1[1], paint(color, a, w))
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0]); pa = skia.Path()
    pa.moveTo(p1[0] + head * 0.6 * math.cos(ang), p1[1] + head * 0.6 * math.sin(ang))
    pa.lineTo(p1[0] + head * math.cos(ang + 2.5), p1[1] + head * math.sin(ang + 2.5))
    pa.lineTo(p1[0] + head * math.cos(ang - 2.5), p1[1] + head * math.sin(ang - 2.5)); pa.close()
    c.drawPath(pa, paint(color, a))

# ------------------------------------------------------------------ particule pe trasee
def poly_len(pts):
    L = [0.0]
    for i in range(1, len(pts)): L.append(L[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
    return L
def poly_at(pts, L, s):
    s = clamp(s, 0, L[-1])
    for i in range(1, len(pts)):
        if s <= L[i] or i == len(pts) - 1:
            f = (s - L[i - 1]) / max(1e-6, L[i] - L[i - 1])
            x = lerp(pts[i - 1][0], pts[i][0], f); y = lerp(pts[i - 1][1], pts[i][1], f)
            return x, y, math.atan2(pts[i][1] - pts[i - 1][1], pts[i][0] - pts[i - 1][0])
def flow(c, pts, t, n=24, speed=220.0, color=ORANGE, width=5.0, jit=10.0, a=1.0, seed=0, tail=0.07, fade_end=0.2, amount=1.0):
    """particule (linii scurte) care curg pe o polilinie, in coordonate ecran."""
    if a <= 0 or amount <= 0 or len(pts) < 2: return
    L = poly_len(pts); T = L[-1] / speed
    p = paint(color, 1.0, width, blend=skia.BlendMode.kPlus)
    for i in range(int(n * amount + 0.5)):
        ph = (t / T + rnd(i, seed)) % 1.0; s = ph * L[-1]
        x, y, ang = poly_at(pts, L, s); x0, y0, _ = poly_at(pts, L, s - speed * tail)
        j = (rnd(i, seed + 7) - 0.5) * 2 * jit; nx, ny = -math.sin(ang), math.cos(ang)
        al = a * min(1.0, ph / 0.08) * min(1.0, (1 - ph) / max(1e-3, fade_end)) * (0.55 + 0.45 * rnd(i, seed + 3))
        p.setAlphaf(clamp(al))
        c.drawLine(x0 + nx * j, y0 + ny * j, x + nx * j, y + ny * j, p)

# ------------------------------------------------------------------ cadrul filmului
def background(c):
    sh = skia.GradientShader.MakeLinear([(0, 0), (0, 1920)], [col((16, 21, 29)), col((9, 12, 17))])
    p = skia.Paint(); p.setShader(sh); c.drawRect(skia.Rect.MakeWH(1080, 1920), p)
    sh = skia.GradientShader.MakeRadial((540, 900), 1100, [col((30, 40, 56), 0.55), col((9, 12, 17), 0.0)])
    p = skia.Paint(); p.setShader(sh); c.drawRect(skia.Rect.MakeWH(1080, 1920), p)

def title_text(c, s, a=1.0, y0=178.0):
    """textul de pe ecran (sus), pe una-doua linii, potrivit pe latime."""
    if not s or a <= 0: return
    parts = [p.strip() for p in s.split(' · ')]
    lines = []; cur = ''
    size = 62
    ft = font('anton', size)
    for p_ in parts:
        t = (cur + '  ·  ' + p_) if cur else p_
        if ft.measureText(t) <= 1000 or not cur: cur = t
        else: lines.append(cur); cur = p_
    if cur: lines.append(cur)
    fin = []
    for ln in lines:
        if ft.measureText(ln) > 1000: fin += wrap(ln, 'anton', size, 1000)
        else: fin.append(ln)
    lines = fin[:3]
    mx = max(ft.measureText(ln) for ln in lines)
    if len(lines) == 3: size = 52
    elif mx > 1000: size = int(size * 1000 / mx)
    lh = size * 1.16; y = y0 + (2 - min(2, len(lines))) * lh * 0.5
    for i, ln in enumerate(lines):
        text(c, ln, 540, y + i * lh + size * 0.35 - (lh * 0.5 if len(lines) == 3 else 0), 'anton', size, YEL if i == 0 else WHITE, a, 'c')

def chunks(s, maxc=78):
    """imparte textul rostit in bucati de subtitrare, la semne de punctuatie."""
    import re
    parts = re.split(r'(?<=[\.\?\!:;,])\s+', s); out = []; cur = ''
    for p_ in parts:
        t = (cur + ' ' + p_).strip()
        if len(t) <= maxc or not cur: cur = t
        else: out.append(cur); cur = p_
    if cur: out.append(cur)
    fin = []
    for o in out:
        while len(o) > maxc + 14:
            k = o.rfind(' ', 0, maxc); fin.append(o[:k]); o = o[k + 1:]
        fin.append(o)
    return fin

def subtitle(c, s, u):
    ch = chunks(s); tot = sum(len(x) for x in ch); acc = 0.0; cur = ch[-1]
    for x in ch:
        f = len(x) / tot
        if u < acc + f: cur = x; break
        acc += f
    lines = wrap(cur, 'sb', 40, 960)
    lh = 52; y = 1590 - (len(lines) - 2) * lh / 2
    wmax = max(font('sb', 40).measureText(l) for l in lines)
    rrect(c, 540 - wmax / 2 - 26, y - 44, wmax + 52, lh * len(lines) + 26, 16, (6, 8, 12), 0.62)
    for i, l in enumerate(lines): text(c, l, 540, y + i * lh, 'sb', 40, WHITE, 1.0, 'c')

def chrome(c, chap_label, prog, chaps, flags=(), wm=True):
    """antet, bara de progres pe capitole, marcaje."""
    x0, x1, y = 40.0, 1040.0, 56.0
    c.drawLine(x0, y, x1, y, paint((60, 70, 84), 1.0, 5))
    c.drawLine(x0, y, x0 + (x1 - x0) * clamp(prog), y, paint(YEL, 1.0, 5))
    for f in chaps[1:]:
        xx = x0 + (x1 - x0) * f; c.drawLine(xx, y - 7, xx, y + 7, paint((16, 21, 29), 1.0, 4, cap=False))
    cs = min(26.0, 26.0 * 1000.0 / max(1.0, font('xb', 26).measureText(chap_label)))
    text(c, chap_label, 40, 104, 'xb', cs, GREY, 1.0)
    fx = 40
    for f in flags:
        w = font('b', 21).measureText(f) + 22
        rrect(c, fx, 1512, w, 34, 6, (20, 24, 31), 0.85); rrect(c, fx, 1512, w, 34, 6, GREY, 0.7, 1.5)
        text(c, f, fx + 11, 1537, 'b', 21, (200, 206, 214), 1.0, shadow=False); fx += w + 12
    if wm:
        w1 = font('anton', 44).measureText('TURBO ')
        text(c, 'TURBO ', 1040 - w1 - font('anton', 44).measureText('DOCTOR'), 1860, 'anton', 44, WHITE, 0.92)
        text(c, 'DOCTOR', 1040 - font('anton', 44).measureText('DOCTOR'), 1860, 'anton', 44, YEL, 0.92)
    text(c, 'MODEL 3D RECONSTRUIT', 40, 1856, 'b', 20, (120, 128, 140), 0.9, shadow=False)

def new_surface():
    s = skia.Surface(W, H); c = s.getCanvas(); c.scale(SCALE, SCALE); return s, c

def background_l(c):
    sh = skia.GradientShader.MakeLinear([(0, 0), (0, 1080)], [col((16, 21, 29)), col((9, 12, 17))])
    p = skia.Paint(); p.setShader(sh); c.drawRect(skia.Rect.MakeWH(1920, 1080), p)
    sh = skia.GradientShader.MakeRadial((540, 540), 900, [col((30, 40, 56), 0.55), col((9, 12, 17), 0.0)])
    p = skia.Paint(); p.setShader(sh); c.drawRect(skia.Rect.MakeWH(1920, 1080), p)
def subtitle_l(c, s, u, cx=1470.0, cy=680.0, maxw=800.0, size=42):
    ch = chunks(s); tot = sum(len(x) for x in ch); acc = 0.0; cur = ch[-1]
    for x in ch:
        f = len(x) / tot
        if u < acc + f: cur = x; break
        acc += f
    lines = wrap(cur, 'sb', size, maxw); lh = size * 1.32; y = cy - (len(lines) - 1) * lh / 2
    wmax = max(font('sb', size).measureText(l) for l in lines)
    rrect(c, cx - wmax / 2 - 26, y - size - 6, wmax + 52, lh * len(lines) + 26, 16, (6, 8, 12), 0.62)
    for i, l in enumerate(lines): text(c, l, cx, y + i * lh, 'sb', size, WHITE, 1.0, 'c')
def chrome_l(c, chap_label, prog, chaps, flags=(), wm=True):
    x0, x1, y = 40.0, 1880.0, 40.0
    c.drawLine(x0, y, x1, y, paint((60, 70, 84), 1.0, 5)); c.drawLine(x0, y, x0 + (x1 - x0) * clamp(prog), y, paint(YEL, 1.0, 5))
    for f in chaps[1:]:
        xx = x0 + (x1 - x0) * f; c.drawLine(xx, y - 7, xx, y + 7, paint((16, 21, 29), 1.0, 4, cap=False))
    cs = min(24.0, 24.0 * 820.0 / max(1.0, font('xb', 24).measureText(chap_label)))
    text(c, chap_label, 1060, 96, 'xb', cs, GREY, 1.0)
    fx = 1060
    for f in flags:
        w = font('b', 21).measureText(f) + 22
        rrect(c, fx, 930, w, 34, 6, (20, 24, 31), 0.85); rrect(c, fx, 930, w, 34, 6, GREY, 0.7, 1.5)
        text(c, f, fx + 11, 955, 'b', 21, (200, 206, 214), 1.0, shadow=False); fx += w + 12
    if wm:
        w2 = font('anton', 44).measureText('DOCTOR'); w1 = font('anton', 44).measureText('TURBO ')
        text(c, 'TURBO ', 1880 - w1 - w2, 1040, 'anton', 44, WHITE, 0.92); text(c, 'DOCTOR', 1880 - w2, 1040, 'anton', 44, YEL, 0.92)
        text(c, 'MODEL 3D RECONSTRUIT', 1060, 1036, 'b', 20, (120, 128, 140), 0.9, shadow=False)
