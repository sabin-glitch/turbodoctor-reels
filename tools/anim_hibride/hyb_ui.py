"""UI kit for the "turbine hibride" schematic: titles, labels with leaders, meters, dial, arrows, glows, front-view wheels."""
import math
import numpy as np, skia
from fk import *

W, H = 1080, 1920
Y, WHT = '#ffc21a', '#ffffff'
RED, GRN, CY, ORG = '#ff4b4b', '#3ddc84', '#5ad1ff', '#ff8a2a'
INK = '#0b1424'


def hx(col):
    if isinstance(col, str): return col
    return '#%02x%02x%02x' % tuple(int(round(max(0, min(1, v)) * 255)) for v in col)


def eback(x, s=1.9):
    x = cl(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2


def pop(t, t0, d=.32):
    """0 -> 1 with a small overshoot"""
    return eback((t - t0) / d) if t >= t0 else 0.0


def seg_text(c, parts, x, y, size, name='anton', a=1.0, align='l', shadow=10, track=0.0):
    """parts = [(text, colour), ...] on one line"""
    f = font(name, size); wtot = sum(f.measureText(s) for s, _ in parts)
    if align == 'c': x -= wtot / 2
    elif align == 'r': x -= wtot
    for s, col in parts:
        txt(c, s, x, y, size, name, col, a, shadow=shadow, stroke=size * .09, scol='#050a12', sa=a * .9)
        x += f.measureText(s)
    return wtot


def title(c, tag, parts, a, dy=0.0, size=78):
    if a <= 0.01: return
    y0 = 236 + dy
    f = font('m8', 25); tw_ = f.measureText(tag)
    rrect(c, 56, y0 - 30, 56 + tw_ + 44, y0 + 12, 8, P(Y, a))
    txt(c, tag, 78, y0, 25, 'm8', INK, a)
    f2 = font('anton', size); wtot = sum(f2.measureText(s) for s, _ in parts)
    sz = size if wtot <= 968 else size * 968 / wtot
    seg_text(c, parts, 56, y0 + 26 + sz * .92, sz, 'anton', a)


def label(c, text, ax, ay, lx, ly, a, side='r', col=WHT, size=30, dot=Y, sub=None, subcol=None, badge=None, ba=0.0, bcol=Y):
    """anchor (ax, ay) -> label box starting (side 'r') or ending (side 'l') at lx, baseline ly"""
    if a <= 0.01: return
    tw_ = tw(text, size, 'm8'); sw = tw(sub, size * .72, 'm8') if sub else 0
    bw = (tw(badge, size * .8, 'm9') + 26) if badge else 0
    wbox = max(tw_, sw) + 28
    c.drawCircle(ax, ay, 7, P(dot, a)); c.drawCircle(ax, ay, 14, P(dot, a * 0.35, stroke=2.4))
    ex = lx - 6 if side == 'r' else lx + 6
    my = ly - size * .25 + (size * .45 if sub else 0)
    c.drawPath(path_of([(ax, ay), (ex, my)]), P(dot, a * 0.9, stroke=2.8))
    x0 = lx if side == 'r' else lx - wbox
    y0 = ly - size * 0.92; y1 = ly + size * 0.46 + (size * .92 if sub else 0)
    rrect(c, x0, y0, x0 + wbox, y1, 12, P('#0b1424', a * 0.92))
    rrect(c, x0, y0, x0 + wbox, y1, 12, P(dot, a * 0.7, stroke=2.4))
    txt(c, text, x0 + 14, ly, size, 'm8', col, a)
    if sub: txt(c, sub, x0 + 14, ly + size * .92, size * .72, 'm8', subcol or dot, a)
    if badge and ba > 0.01:
        s = pop(ba, 0, 1) if ba < 1 else 1.0
        fs = size * .8
        bx = x0 + wbox + 8 if side == 'r' else x0 - bw - 8
        by = (y0 + y1) / 2 - fs * .66
        c.save(); c.translate(bx + bw / 2, by + fs * .66); c.scale(s, s); c.translate(-(bx + bw / 2), -(by + fs * .66))
        rrect(c, bx, by, bx + bw, by + fs * 1.32, fs * .66, P(bcol, min(1, ba)))
        txt(c, badge, bx + 13, by + fs * 1.0, fs, 'm9', INK, min(1, ba))
        c.restore()


def arrow(c, x0, y0, x1, y1, col, w, a, head=None):
    if a <= 0.01: return
    L = math.hypot(x1 - x0, y1 - y0)
    if L < 2: return
    ux, uy = (x1 - x0) / L, (y1 - y0) / L; hd = head or w * 2.6; hd = min(hd, L * .8)
    bx, by = x1 - ux * hd, y1 - uy * hd
    c.drawLine(x0, y0, bx, by, P(col, a, stroke=w, cap='round'))
    c.drawPath(path_of([(x1, y1), (bx - uy * hd * .62, by + ux * hd * .62), (bx + uy * hd * .62, by - ux * hd * .62)], close=True), P(col, a))


def glow(c, x, y, r, col, a):
    if a <= 0.01: return
    p = skia.Paint(AntiAlias=True)
    rr, gg, bb = hexc(col)
    p.setShader(skia.GradientShader.MakeRadial(skia.Point(x, y), r, [skia.Color4f(rr, gg, bb, min(1, a)).toColor(), skia.Color4f(rr, gg, bb, 0).toColor()]))
    p.setBlendMode(skia.BlendMode.kPlus)
    c.drawCircle(x, y, r, p)


def panel(c, x0, y0, x1, y1, a, col='#e8edf3'):
    if a <= 0.01: return
    rrect(c, x0, y0, x1, y1, 18, P('#08101c', a * 0.86))
    rrect(c, x0, y0, x1, y1, 18, P(col, a * 0.22, stroke=2))


def zone_col(v, mark):
    if v <= mark + .01: return GRN
    if v < .86: return mix(Y, ORG, (v - mark) / max(.01, .86 - mark))
    return RED


def meter(c, x, y, w, name, val, a, mark=.58, h=30, mark_lbl='PROIECTAT', lim_lbl='LIMITĂ', blink=0.0, icon=None):
    """horizontal bar: green up to the design mark, red zone at the end. val 0..1"""
    if a <= 0.01: return
    txt(c, name, x, y - 14, 30, 'm9', WHT, a)
    rrect(c, x, y, x + w, y + h, h / 2, P('#1a2740', a))
    # red end zone
    c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x, y, x + w, y + h), h / 2, h / 2), True)
    c.drawRect(skia.Rect.MakeLTRB(x + w * .86, y, x + w, y + h), P(RED, a * (.30 + .25 * blink)))
    col = zone_col(val, mark)
    if val > 0.004:
        c.drawRect(skia.Rect.MakeLTRB(x, y, x + w * cl(val), y + h), P(shader=lin(x, 0, x + w * max(.05, val), 0, [hx(mix(col, '#000000', .25)), hx(col)]), a=a))
        c.drawRect(skia.Rect.MakeLTRB(x, y, x + w * cl(val), y + h * .42), P('#ffffff', a * .16))
    c.restore()
    mx = x + w * mark
    c.drawLine(mx, y - 8, mx, y + h + 8, P(WHT, a, stroke=4, cap='butt'))
    txt(c, mark_lbl, mx, y + h + 34, 21, 'm8', WHT, a * .9, 'c')
    txt(c, lim_lbl, x + w, y + h + 34, 21, 'm8', RED, a * (.75 + .25 * blink), 'r')


def dial(c, cx, cy, R, val, a, name, mark=.5, mark_lbl='STOCK', blink=0.0, w=24):
    """half dial, val 0..1 over 200 deg; green to the mark, amber, red in the last 14 %"""
    if a <= 0.01: return
    A0, SW = 170.0, 200.0
    rect = skia.Rect.MakeLTRB(cx - R, cy - R, cx + R, cy + R)

    def arc(f0, f1, col, al, ww=w):
        p = skia.Path(); p.addArc(rect, A0 + SW * f0, SW * (f1 - f0)); c.drawPath(p, P(col, al, stroke=ww, cap='butt'))
    arc(0, 1, '#1a2740', a)
    arc(0, mark, GRN, a * .85); arc(mark + .008, .86, Y, a * .8); arc(.868, 1, RED, a * (.8 + .2 * blink))
    for k in range(11):
        f = k / 10; ang = math.radians(A0 + SW * f)
        r0, r1 = R - w / 2 - 16, R - w / 2 - 4
        c.drawLine(cx + r0 * math.cos(ang), cy + r0 * math.sin(ang), cx + r1 * math.cos(ang), cy + r1 * math.sin(ang), P(WHT, a * .55, stroke=3, cap='butt'))
    ang = math.radians(A0 + SW * mark)
    c.drawLine(cx + (R - w) * math.cos(ang), cy + (R - w) * math.sin(ang), cx + (R + w * .9) * math.cos(ang), cy + (R + w * .9) * math.sin(ang), P(WHT, a, stroke=5, cap='butt'))
    txt(c, mark_lbl, cx + (R + w * .9 + 4) * math.cos(ang), cy + (R + w * .9 + 4) * math.sin(ang) - 4, 19, 'm8', WHT, a * .9, 'c')
    col = zone_col(val, mark)
    ang = math.radians(A0 + SW * cl(val))
    nx, ny = cx + (R - w / 2 - 22) * math.cos(ang), cy + (R - w / 2 - 22) * math.sin(ang)
    c.drawLine(cx, cy, nx, ny, P('#000000', a * .5, stroke=13))
    c.drawLine(cx, cy, nx, ny, P(col, a, stroke=9))
    c.drawCircle(cx, cy, 17, P(WHT, a)); c.drawCircle(cx, cy, 8, P(INK, a))
    txt(c, name, cx, cy + 52, 30, 'm9', WHT, a, 'c')


def sparks(c, x, y, t, a, n=9, R=70, seed=0.0, col='#ffd98a'):
    if a <= 0.01: return
    for i in range(n):
        ph = (t * (2.2 + h01(i, seed) * 1.6) + h01(i, seed + 3)) % 1.0
        ang = h01(i, seed + 7) * 2 * math.pi + math.floor(t * 2.2 + h01(i, seed + 3)) * 1.7
        r0 = R * ph * .55; r1 = R * ph
        al = a * (1 - ph) ** 1.3
        c.drawLine(x + r0 * math.cos(ang), y + r0 * math.sin(ang) + 30 * ph * ph, x + r1 * math.cos(ang), y + r1 * math.sin(ang) + 30 * ph * ph, P(col, al, stroke=3.2))


# ---------------------------------------------------------------- front-view compressor wheel (schematic)
def wheel_front(c, cx, cy, R, n_full, n_split, rot, a=1.0, draw=1.0, hi=-1.0, hi_col=Y, tone=0.0):
    """rot in degrees; draw 0..1 = blueprint outline -> filled metal; hi = 0..n_full progress of the blade highlight sweep."""
    if a <= 0.01: return
    c.save(); c.translate(cx, cy)
    fill = cl((draw - .35) / .65); line = cl(draw / .45)
    base1, base2 = ('#cfd6de', '#6c7785') if tone < .5 else ('#aeb5bd', '#4b535e')
    # back disc
    if fill > 0:
        c.drawCircle(0, 0, R, P(shader=rad(-R * .25, -R * .3, R * 1.5, [base1, base2, '#2b323c']), a=a * fill))
        c.drawCircle(0, 0, R, P('#0a0f16', a * fill * .9, stroke=max(2, R * .018)))
    if line > 0 and fill < 1:
        pe = skia.DashPathEffect.Make([10, 8], 0)
        c.drawCircle(0, 0, R, P(CY, a * line * (1 - fill), stroke=3, pe=pe))
    rh = R * .2; ri = R * .70                 # hub radius, inducer radius
    sweep = math.radians(52)

    def blade(th, r_end, wd, f0=0.0):
        # centreline: from the hub (or from f0 of the way out, for a splitter) to r_end, backswept; polygon with thickness + the tip point
        L, Rr = [], []
        for k in range(15):
            f = f0 + (1 - f0) * k / 14; r = rh + (r_end - rh) * f; ang = th + sweep * f ** 1.25
            g = (f - f0) / (1 - f0)
            wdt = wd * (0.55 + .9 * math.sin(math.pi * min(1, g * 1.05)) ** .8) * (1 - .55 * f) * (1 if f0 == 0 else min(1, .25 + g * 3))
            nx, ny = -math.sin(ang), math.cos(ang)
            px, py = r * math.cos(ang), r * math.sin(ang)
            L.append((px + nx * wdt, py + ny * wdt)); Rr.append((px - nx * wdt * .35, py - ny * wdt * .35))
        return L + Rr[::-1], (r_end * math.cos(th + sweep), r_end * math.sin(th + sweep))
    tips = []
    order = []
    for i in range(n_full): order.append((math.radians(rot) + 2 * math.pi * i / n_full, R * .985, R * .30, True, i))
    for i in range(n_split): order.append((math.radians(rot) + 2 * math.pi * (i + .5) / n_split, R * .985, R * .26, False, i))
    for th, r_end, wd, full, i in order:
        poly, tip = blade(th, r_end, wd, 0.0 if full else 0.46)
        pth = path_of(poly, close=True)
        if fill > 0:
            g = lin(poly[0][0], poly[0][1], tip[0], tip[1], ['#f4f7fa', '#b9c2cc', '#7d8896'] if tone < .5 else ['#dfe4e9', '#9aa3ad', '#5f6873'])
            c.drawPath(pth, P(shader=g, a=a * fill * (1.0 if full else .92)))
            c.drawPath(pth, P('#0a0f16', a * fill * .75, stroke=max(1.6, R * .011)))
        if line > 0 and fill < 1:
            c.drawPath(pth, P(CY, a * line * (1 - fill), stroke=2.4))
        if full: tips.append((i, poly, tip))
    # highlight sweep over the full blades
    if hi > 0:
        for i, poly, tip in tips:
            k = cl(hi - i)
            if k <= 0: continue
            pth = path_of(poly, close=True)
            c.drawPath(pth, P(hi_col, a * .38 * k)); c.drawPath(pth, P(hi_col, a * k, stroke=max(3, R * .02)))
            tx, ty = tip[0] * 1.09, tip[1] * 1.09
            c.drawCircle(tx, ty, max(6, R * .035) * (1 + .6 * (1 - k)), P(hi_col, a * k))
    # hub + nut
    if fill > 0:
        c.drawCircle(0, 0, rh * 1.25, P(shader=rad(-rh * .3, -rh * .4, rh * 2, ['#eef2f6', '#8f99a6', '#3a424d']), a=a * fill))
        c.drawCircle(0, 0, rh * 1.25, P('#0a0f16', a * fill * .8, stroke=2))
        c.drawCircle(0, 0, rh * .52, P('#10161f', a * fill))
        c.drawCircle(0, 0, rh * .52, P('#c9d1da', a * fill * .7, stroke=2))
    elif line > 0:
        c.drawCircle(0, 0, rh * 1.25, P(CY, a * line, stroke=2.4))
    c.restore()


def dim_h(c, x0, x1, y, a, col=WHT, text=None, size=30, tick=18, name='m9', tcol=None):
    """horizontal dimension line with end ticks"""
    if a <= 0.01: return
    c.drawLine(x0, y, x1, y, P(col, a, stroke=3.4, cap='butt'))
    for x in (x0, x1): c.drawLine(x, y - tick, x, y + tick, P(col, a, stroke=3.4, cap='butt'))
    arrow(c, (x0 + x1) / 2, y, x0 + 2, y, col, 3.4, a, head=14); arrow(c, (x0 + x1) / 2, y, x1 - 2, y, col, 3.4, a, head=14)
    if text: txt(c, text, (x0 + x1) / 2, y + size * 1.25, size, name, tcol or col, a, 'c', shadow=6)


def stamp(c, text, cx, cy, size, col, a, rot=-5.0, s=1.0):
    if a <= 0.01: return
    f = font('anton', size); w = f.measureText(text)
    c.save(); c.translate(cx, cy); c.rotate(rot); c.scale(s, s)
    rrect(c, -w / 2 - 30, -size * .82, w / 2 + 30, size * .34, 14, P('#0a0f16', a * .82))
    rrect(c, -w / 2 - 30, -size * .82, w / 2 + 30, size * .34, 14, P(col, a, stroke=7))
    txt(c, text, 0, 0, size, 'anton', col, a, 'c')
    c.restore()
