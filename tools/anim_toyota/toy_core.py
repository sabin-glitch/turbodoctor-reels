"""Core of the schematic explainer "Viitorul nu e electric, e electrificat" (Toyota, hibrid vs. electric), 01.01.2027.
Pure function of time: every frame is drawn with skia straight onto the words of the voice (vo/cues.json).
Text goes through skia.textlayout (shaping + kerning, Romanian diacritics), fonts are the repo's Montserrat + Anton."""
import os, math, json, re, unicodedata
import skia
from skia import textlayout as TLY

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, '..', '..', 'assets', 'fonts')

# ---------------------------------------------------------------- palette (the compositor's colours)
WH, Y, CY, RED, GRN, OR = '#FFFFFF', '#FFD21F', '#62D8FF', '#FF4B3E', '#3DDC84', '#FF8A3D'
GREY, DIM, INK, PANEL, LINE = '#9FB1C4', '#5C6C7E', '#0B0F14', '#111A26', '#2A3A4D'
EV, HEV, PHEV, GAS = CY, Y, GRN, OR


def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def lerp(a, b, p): return a + (b - a) * p
def ramp(t, t0, d): return clamp((t - t0) / d) if d > 0 else (1.0 if t >= t0 else 0.0)
def e_out(p): p = clamp(p); return 1 - (1 - p) ** 3
def e_in(p): p = clamp(p); return p ** 3
def e_io(p): p = clamp(p); return 4 * p ** 3 if p < .5 else 1 - (-2 * p + 2) ** 3 / 2
def e_back(p, s=1.70158):
    p = clamp(p); q = p - 1; return 1 + (s + 1) * q ** 3 + s * q ** 2
def pulse(t, f=1.0): return .5 + .5 * math.sin(2 * math.pi * f * t)


def col(h, a=1.0):
    h = h.lstrip('#'); r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return skia.Color(r, g, b, int(round(255 * clamp(a))))


def mix(h1, h2, p):
    a, b = h1.lstrip('#'), h2.lstrip('#'); p = clamp(p)
    return '#' + ''.join(f'{int(round(lerp(int(a[i:i + 2], 16), int(b[i:i + 2], 16), p))):02X}' for i in (0, 2, 4))


# ---------------------------------------------------------------- fonts / text
_prov = TLY.TypefaceFontProvider()
_FAM = {'M6': ('Montserrat_600SemiBold.ttf', 'TDM6'), 'M7': ('Montserrat_700Bold.ttf', 'TDM7'), 'M8': ('Montserrat_800ExtraBold.ttf', 'TDM8'),
        'M9': ('Montserrat_900Black.ttf', 'TDM9'), 'AN': ('Anton_400Regular.ttf', 'TDAN')}
_TF = {}
for k, (f, fam) in _FAM.items():
    _TF[k] = skia.Typeface.MakeFromFile(os.path.join(FONTS, f)); _prov.registerTypeface(_TF[k], fam)
_coll = TLY.FontCollection(); _coll.setDefaultFontManager(_prov); _UNI = skia.Unicode()
_PC = {}


def para(spans, size, font='M8', color=WH, align='c', track=0.0, lh=None, maxw=None):
    """spans: str or [(text, {color, font, size, track})]. Returns (paragraph, width, height). Cached: the same text is laid out once."""
    key = (repr(spans), size, font, color, align, track, lh, maxw)
    if key in _PC: return _PC[key]
    ps = TLY.ParagraphStyle(); ps.setTextAlign({'c': TLY.TextAlign.kCenter, 'l': TLY.TextAlign.kLeft, 'r': TLY.TextAlign.kRight}[align])
    b = TLY.ParagraphBuilder.make(ps, _coll, _UNI)
    if isinstance(spans, str): spans = [(spans, {})]
    for txt, o in spans:
        ts = TLY.TextStyle(); ts.setFontFamilies([_FAM[o.get('font', font)][1]]); ts.setFontSize(o.get('size', size))
        ts.setColor(col(o.get('color', color))); ts.setLetterSpacing(o.get('track', track))
        if lh or o.get('lh'): ts.setHeight(o.get('lh', lh)); ts.setHeightOverride(True)
        b.pushStyle(ts); b.addText(txt); b.pop()
    p = b.Build(); p.layout(maxw if maxw else 4000)
    w = math.ceil(p.MaxIntrinsicWidth if maxw is None else min(maxw, p.LongestLine)) + 2
    if maxw is None: p.layout(w)
    out = (p, w if maxw is None else maxw, p.Height)
    if len(_PC) > 4000: _PC.clear()
    _PC[key] = out
    return out


def text(c, s, x, y, size, color=WH, font='M8', align='c', a=1.0, track=0.0, lh=None, maxw=None, scale=1.0, shadow=0.0, glow=None, rot=0.0, vmid=True):
    """Draw text. (x, y) = horizontal anchor (by align) and vertical middle of the text block (vmid) or its top. Returns (w, h)."""
    if a <= 0.003: return (0, 0)
    p, w, h = para(s, size, font, color, align, track, lh, maxw)
    ox = {'c': -w / 2, 'l': 0, 'r': -w}[align]; oy = -h / 2 if vmid else 0
    c.save(); c.translate(x, y)
    if rot: c.rotate(rot)
    if scale != 1.0: c.scale(scale, scale)
    lay = a < .997 or shadow or glow
    if lay:
        pad = 60
        paint = skia.Paint(Alphaf=clamp(a))
        if glow:
            paint.setImageFilter(skia.ImageFilters.DropShadow(0, 0, glow[1], glow[1], col(glow[0], glow[2] if len(glow) > 2 else .8), None))
        elif shadow:
            paint.setImageFilter(skia.ImageFilters.DropShadow(0, 6, 10, 10, col('#000000', shadow), None))
        c.saveLayer(skia.Rect.MakeLTRB(ox - pad, oy - pad, ox + w + pad, oy + h + pad), paint)
    p.paint(c, ox, oy)
    if lay: c.restore()
    c.restore()
    return (w * scale, h * scale)


def tw(s, size, font='M8', track=0.0): return para(s, size, font, WH, 'l', track)[1]


# ---------------------------------------------------------------- shapes
def P(color, a=1.0, stroke=None, cap='round', aa=True):
    p = skia.Paint(AntiAlias=aa, Color=col(color, a))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke)
        p.setStrokeCap({'round': skia.Paint.kRound_Cap, 'butt': skia.Paint.kButt_Cap, 'square': skia.Paint.kSquare_Cap}[cap]); p.setStrokeJoin(skia.Paint.kRound_Join)
    return p


def rrect(c, x, y, w, h, r, fill=None, a=1.0, stroke=None, sw=4, sa=None, grad=None):
    if w <= 0 or h <= 0 or a <= 0.003: return
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), min(r, w / 2, h / 2), min(r, w / 2, h / 2))
    if grad:
        p = skia.Paint(AntiAlias=True, Alphaf=clamp(a))
        p.setShader(skia.GradientShader.MakeLinear([skia.Point(x, y), skia.Point(x + (w if grad[2] == 'h' else 0), y + (h if grad[2] == 'v' else 0))], [col(grad[0]), col(grad[1])]))
        c.drawRRect(rr, p)
    elif fill: c.drawRRect(rr, P(fill, a))
    if stroke: c.drawRRect(rr, P(stroke, a if sa is None else sa, sw))


def line(c, x0, y0, x1, y1, color=WH, w=4, a=1.0, cap='round', dash=None):
    if a <= 0.003: return
    p = P(color, a, w, cap)
    if dash: p.setPathEffect(skia.DashPathEffect.Make(list(dash), 0))
    c.drawLine(x0, y0, x1, y1, p)


def circle(c, x, y, r, fill=None, a=1.0, stroke=None, sw=4):
    if r <= 0 or a <= 0.003: return
    if fill: c.drawCircle(x, y, r, P(fill, a))
    if stroke: c.drawCircle(x, y, r, P(stroke, a, sw))


def path_of(pts, close=False):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    if close: p.close()
    return p


def poly(c, pts, fill=None, a=1.0, stroke=None, sw=4, close=True):
    if a <= 0.003: return
    p = path_of(pts, close)
    if fill: c.drawPath(p, P(fill, a))
    if stroke: c.drawPath(p, P(stroke, a, sw))


def glow_rect(c, x, y, w, h, r, color, a=.5, blur=28):
    if a <= 0.003: return
    p = skia.Paint(AntiAlias=True, Color=col(color, a)); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r), p)


def glow_circle(c, x, y, r, color, a=.5, blur=30):
    if a <= 0.003: return
    p = skia.Paint(AntiAlias=True, Color=col(color, a)); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    c.drawCircle(x, y, r, p)


def arc(c, cx, cy, r, a0, sweep, color, w=20, a=1.0, cap='butt'):
    if abs(sweep) < .01 or a <= 0.003: return
    c.drawArc(skia.Rect.MakeLTRB(cx - r, cy - r, cx + r, cy + r), a0, sweep, False, P(color, a, w, cap))


def check(c, x, y, s, color=GRN, a=1.0, p=1.0, w=None):
    """tick drawn progressively (p 0..1), s = size"""
    if a <= 0.003 or p <= 0: return
    pts = [(x - .42 * s, y + .02 * s), (x - .12 * s, y + .32 * s), (x + .46 * s, y - .34 * s)]
    l1 = math.dist(pts[0], pts[1]); l2 = math.dist(pts[1], pts[2]); d = p * (l1 + l2)
    pa = skia.Path(); pa.moveTo(*pts[0])
    if d <= l1: q = d / l1; pa.lineTo(lerp(pts[0][0], pts[1][0], q), lerp(pts[0][1], pts[1][1], q))
    else:
        pa.lineTo(*pts[1]); q = (d - l1) / l2; pa.lineTo(lerp(pts[1][0], pts[2][0], q), lerp(pts[1][1], pts[2][1], q))
    c.drawPath(pa, P(color, a, w or s * .17))


def cross(c, x, y, s, color=RED, a=1.0, p=1.0, w=None):
    if a <= 0.003 or p <= 0: return
    w = w or s * .16; q1 = clamp(p * 2); q2 = clamp(p * 2 - 1)
    c.drawLine(x - .36 * s, y - .36 * s, lerp(x - .36 * s, x + .36 * s, q1), lerp(y - .36 * s, y + .36 * s, q1), P(color, a, w))
    if q2 > 0: c.drawLine(x + .36 * s, y - .36 * s, lerp(x + .36 * s, x - .36 * s, q2), lerp(y - .36 * s, y + .36 * s, q2), P(color, a, w))


def arrow(c, x0, y0, x1, y1, color=WH, w=6, a=1.0, head=22, p=1.0):
    if a <= 0.003 or p <= 0: return
    xe, ye = lerp(x0, x1, p), lerp(y0, y1, p); c.drawLine(x0, y0, xe, ye, P(color, a, w))
    ang = math.atan2(y1 - y0, x1 - x0)
    for s in (-1, 1):
        c.drawLine(xe, ye, xe - head * math.cos(ang + s * .5), ye - head * math.sin(ang + s * .5), P(color, a, w))


def pill(c, s, x, y, size=30, color=Y, a=1.0, fill=PANEL, font='M8', track=3.0, padx=26, pady=13, border=True, tcol=None, align='c', scale=1.0):
    """kicker label: rounded pill with tracked caps. (x, y) = centre (align c) / left-middle (l). Returns (w, h)."""
    if a <= 0.003: return (0, 0)
    _, w, h = para(s, size, font, tcol or color, 'l', track)
    bw, bh = w + 2 * padx - track, h + 2 * pady
    c.save(); c.translate(x, y); c.scale(scale, scale)
    x0 = -bw / 2 if align == 'c' else 0
    rrect(c, x0, -bh / 2, bw, bh, bh / 2, fill=fill, a=a * .94, stroke=color if border else None, sw=3, sa=a * .9)
    text(c, s, x0 + padx, 0, size, tcol or color, font, 'l', a, track)
    c.restore()
    return (bw * scale, bh * scale)


def num_ro(v, dec=0):
    """Romanian number format: 32.993 / 11,3"""
    s = f'{v:,.{dec}f}'; return s.replace(',', 'X').replace('.', ',').replace('X', '.')


# ---------------------------------------------------------------- voice cues
_cues = None


def cues():
    global _cues
    if _cues is None:
        for p in (os.path.join(HERE, 'vo', 'cues.json'), os.path.join(HERE, 'map', 'cues.json')):
            if os.path.exists(p): _cues = json.load(open(p)); break
    return _cues


def _norm(s):
    s = unicodedata.normalize('NFD', s.lower()); s = ''.join(ch for ch in s if unicodedata.category(ch) != 'Mn')
    return ''.join(ch for ch in s if ch.isalnum())


def Wd(line, word, occ=0):
    """start (s) of a word of a voice line; diacritics, case and punctuation ignored"""
    c = [w for w in cues()['words'] if w['win'] == line and _norm(w['text']) == _norm(word)]
    if len(c) <= occ: raise KeyError(f'no word {word!r} #{occ} in line {line}')
    return c[occ]['s']


def We(line, word, occ=0):
    c = [w for w in cues()['words'] if w['win'] == line and _norm(w['text']) == _norm(word)]
    return c[occ]['e']


def L0(i): return cues()['lines'][i]['start']
def L1(i): return cues()['lines'][i]['end']
def END(): return cues()['end']


# ---------------------------------------------------------------- background
_bg = None


def background(c, t):
    """deep blue-black with a faint engineering grid; drawn once and reused (only a slow light sweep moves)"""
    global _bg
    if _bg is None:
        s = skia.Surface(W, H); k = s.getCanvas()
        p = skia.Paint(); p.setShader(skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, H)], [col('#101A28'), col('#0A1019'), col('#05080C')], [0, .55, 1]))
        k.drawPaint(p)
        for x in range(0, W + 1, 60): k.drawLine(x, 0, x, H, P('#6FA8D6', .045 if x % 240 else .085, 1, aa=False))
        for y in range(0, H + 1, 60): k.drawLine(0, y, W, y, P('#6FA8D6', .045 if y % 240 else .085, 1, aa=False))
        v = skia.Paint(); v.setShader(skia.GradientShader.MakeRadial(skia.Point(W / 2, H * .45), H * .72, [col('#000000', 0), col('#000000', .62)], [.45, 1]))
        k.drawPaint(v)
        _bg = s.makeImageSnapshot()
    c.drawImage(_bg, 0, 0)
    # slow diagonal light sweep, barely visible: keeps the picture alive without moving the drawing
    ph = (t * .035) % 1.0; cx = lerp(-300, W + 300, ph)
    g = skia.Paint(); g.setShader(skia.GradientShader.MakeLinear([skia.Point(cx - 260, 0), skia.Point(cx + 260, 400)], [col('#62D8FF', 0), col('#62D8FF', .05), col('#62D8FF', 0)], [0, .5, 1]))
    c.drawPaint(g)


def layer(c, a):
    """saveLayer with alpha for a whole scene; returns False if nothing should be drawn"""
    if a <= 0.003: return False
    if a >= .997: c.save()
    else: c.saveLayerAlpha(None, int(round(255 * clamp(a))))
    return True
