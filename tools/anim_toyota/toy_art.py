"""Drawn pieces of the explainer: a generic car in phantom view (electric <-> hybrid powertrain), batteries, the in-line four,
electric motor, turbo, plug, house / block of flats, fuel drop, CO2 cloud. Generic shapes only: no brand design, no logo."""
import math
import skia
from toy_core import *

STEEL, STEEL2, METAL = '#1A2633', '#24364A', '#C9D6E2'


# ---------------------------------------------------------------- battery
def battery(c, x, y, w, h, color=CY, level=1.0, cells=0, a=1.0, sw=None, glow=0.0, horiz=True, fillbg=PANEL):
    """battery block with terminal; (x, y) = top-left of the body. level 0..1 fills it; cells > 0 draws cell separators."""
    if a <= 0.003 or w <= 1 or h <= 1: return
    sw = sw or max(2.0, min(w, h) * .07); r = min(w, h) * .16
    if glow > 0: glow_rect(c, x, y, w, h, r, color, a * glow, blur=max(8, min(w, h) * .35))
    rrect(c, x, y, w, h, r, fill=fillbg, a=a)
    pad = sw * 1.25
    if level > 0:
        if horiz: rrect(c, x + pad, y + pad, (w - 2 * pad) * clamp(level), h - 2 * pad, r * .55, fill=color, a=a * .92)
        else:
            hh = (h - 2 * pad) * clamp(level); rrect(c, x + pad, y + h - pad - hh, w - 2 * pad, hh, r * .55, fill=color, a=a * .92)
    if cells > 1:
        for i in range(1, cells):
            if horiz: xx = x + pad + (w - 2 * pad) * i / cells; line(c, xx, y + pad, xx, y + h - pad, fillbg, max(1.5, sw * .7), a, 'butt')
            else: yy = y + pad + (h - 2 * pad) * i / cells; line(c, x + pad, yy, x + w - pad, yy, fillbg, max(1.5, sw * .7), a, 'butt')
    rrect(c, x, y, w, h, r, stroke=color, sw=sw, a=a)
    if horiz: rrect(c, x + w + sw * .2, y + h * .3, max(3, w * .045), h * .4, 3, fill=color, a=a)
    else: rrect(c, x + w * .3, y - max(3, h * .045) - sw * .2, w * .4, max(3, h * .045), 3, fill=color, a=a)


def bolt(c, x, y, s, color=Y, a=1.0, rot=0.0):
    if a <= 0.003: return
    pts = [(.12, -.5), (-.3, .06), (-.02, .06), (-.14, .5), (.3, -.1), (.02, -.1)]
    c.save(); c.translate(x, y); c.rotate(rot)
    poly(c, [(px * s, py * s) for px, py in pts], fill=color, a=a)
    c.restore()


# ---------------------------------------------------------------- engine: in-line four, cutaway
def engine(c, x, y, w, h, t, a=1.0, rpm=1.0, hl=0.0, fire=True, label_n=0.0, ncyl=4, col_main=OR, ghost=False, simple=False):
    """(x, y) = top-left, w x h = overall box. Pistons run with t; hl 0..1 highlights the cylinders; label_n 0..1 shows 1-4."""
    if a <= 0.003: return
    if simple:  # small engine inside the car: block, orange cover, four pistons going up and down
        rrect(c, x, y + h * .2, w, h * .8, 8, fill=STEEL, a=a, stroke=METAL, sw=4)
        rrect(c, x + w * .06, y, w * .88, h * .26, 8, fill=mix(col_main, '#000000', .2), a=a, stroke=col_main, sw=4)
        cw = w * .8 / ncyl; gap = w * .2 / (ncyl + 1); ang = 2 * math.pi * rpm * t
        for i in range(ncyl):
            cx0 = x + gap + i * (cw + gap); pos = (1 - math.cos(ang + (math.pi if i in (1, 2) else 0))) / 2
            rrect(c, cx0, y + h * .34, cw, h * .56, 4, fill='#0C121A', a=a)
            rrect(c, cx0 + 2, y + h * .37 + pos * h * .26, cw - 4, h * .2, 3, fill=METAL, a=a)
        return
    if ghost:   # dashed outline of the engine it replaces
        p = P(GREY, a * .8, 4); p.setPathEffect(skia.DashPathEffect.Make([14, 10], 0))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), 18, 18), p); return
    cover_h, head_h, pan_h = h * .11, h * .2, h * .15
    blk_y = y + cover_h + head_h; blk_h = h - cover_h - head_h - pan_h
    # oil pan
    poly(c, [(x + w * .08, blk_y + blk_h), (x + w * .92, blk_y + blk_h), (x + w * .84, y + h), (x + w * .16, y + h)], fill='#141D28', a=a, stroke=GREY, sw=4)
    # block
    rrect(c, x, blk_y, w, blk_h, 14, fill=STEEL, a=a, stroke=METAL, sw=5)
    # head + valve cover
    rrect(c, x + w * .02, y + cover_h, w * .96, head_h, 10, fill=STEEL2, a=a, stroke=METAL, sw=5)
    rrect(c, x + w * .07, y, w * .86, cover_h + 6, 16, fill=mix(col_main, '#000000', .25), a=a, stroke=col_main, sw=5)
    # cylinders
    cw = w * .82 / ncyl; gap = w * .18 / (ncyl + 1); crank_y = blk_y + blk_h - 6
    ang = 2 * math.pi * rpm * t
    phases = [0, math.pi, math.pi, 0] if ncyl == 4 else [0, 2 * math.pi / 3, 4 * math.pi / 3]
    stroke_len = blk_h * .34; bore_top = blk_y + 10; ph = blk_h * .2
    for i in range(ncyl):
        cx0 = x + gap + i * (cw + gap)
        # bore
        rrect(c, cx0, bore_top, cw, blk_h * .62, 8, fill='#0C121A', a=a, stroke=mix(METAL, col_main, hl), sw=3 + 2 * hl)
        pos = (1 - math.cos(ang + phases[i])) / 2          # 0 top .. 1 bottom
        py = bore_top + 6 + pos * stroke_len
        # combustion glow near top dead centre on alternate revolutions
        if fire:
            k = ((ang + phases[i]) / (4 * math.pi) + (.5 if i in (1, 3) else 0)) % 1.0
            g = max(0.0, 1 - k * 9)
            if g > 0: rrect(c, cx0 + 5, bore_top + 4, cw - 10, max(4, py - bore_top - 2), 6, fill=mix(Y, OR, .5), a=a * g * .85)
        # rod + crank journal
        jx = cx0 + cw / 2 + math.sin(ang + phases[i]) * cw * .2; jy = crank_y + math.cos(ang + phases[i]) * -blk_h * .09 + blk_h * .04
        line(c, cx0 + cw / 2, py + ph * .7, jx, jy, METAL, 7, a)
        circle(c, jx, jy, 9, fill=METAL, a=a)
        # piston
        rrect(c, cx0 + 4, py, cw - 8, ph, 6, fill=METAL, a=a)
        line(c, cx0 + 8, py + ph * .3, cx0 + cw - 8, py + ph * .3, STEEL, 3, a, 'butt')
        if label_n > 0:
            text(c, str(i + 1), cx0 + cw / 2, y + cover_h + head_h / 2, head_h * .72, Y, 'AN', a=a * label_n)
    # crank line
    line(c, x + gap * .5, crank_y + blk_h * .04, x + w - gap * .5, crank_y + blk_h * .04, GREY, 5, a * .8)


def emotor(c, x, y, r, t, a=1.0, color=CY, spin=1.0):
    """electric motor / generator seen from the end: stator ring with windings, rotor turning"""
    if a <= 0.003: return
    circle(c, x, y, r, fill='#0E1722', a=a, stroke=color, sw=max(3, r * .1))
    n = 12
    for i in range(n):
        an = 2 * math.pi * i / n
        line(c, x + math.cos(an) * r * .68, y + math.sin(an) * r * .68, x + math.cos(an) * r * .88, y + math.sin(an) * r * .88, color, max(3, r * .13), a * .9, 'butt')
    ro = 2 * math.pi * spin * t
    circle(c, x, y, r * .5, fill=mix(color, '#0E1722', .55), a=a)
    for i in range(4):
        an = ro + math.pi / 2 * i
        line(c, x, y, x + math.cos(an) * r * .46, y + math.sin(an) * r * .46, '#0E1722', max(3, r * .1), a, 'butt')
    circle(c, x, y, r * .14, fill=METAL, a=a)


def turbo(c, x, y, r, t, a=1.0, color=Y, spin=2.0):
    """turbocharger: round housing with a tangential outlet on top, wheel spinning inside"""
    if a <= 0.003: return
    h = skia.Path(); h.addCircle(x, y, r)
    o = skia.Path(); o.addRect(skia.Rect.MakeLTRB(x, y - r, x + r * 1.5, y - r * .42))
    u = skia.Op(h, o, skia.PathOp.kUnion_PathOp)
    c.drawPath(u, P(STEEL2, a)); c.drawPath(u, P(color, a, max(3, r * .09)))
    rrect(c, x + r * 1.42, y - r * 1.08, r * .16, r * .74, 4, fill=color, a=a)      # outlet flange
    circle(c, x, y, r * .62, fill='#0C121A', a=a, stroke=METAL, sw=max(2, r * .05))
    ro = 2 * math.pi * spin * t
    for i in range(9):
        an = ro + 2 * math.pi * i / 9
        q = skia.Path(); q.moveTo(x + math.cos(an) * r * .12, y + math.sin(an) * r * .12)
        q.quadTo(x + math.cos(an + .55) * r * .36, y + math.sin(an + .55) * r * .36, x + math.cos(an + .9) * r * .56, y + math.sin(an + .9) * r * .56)
        c.drawPath(q, P(METAL, a, max(2.5, r * .07)))
    circle(c, x, y, r * .13, fill=color, a=a)


# ---------------------------------------------------------------- small icons
def plug(c, x, y, s, color=CY, a=1.0, cable=True):
    """charging plug, pointing right; (x, y) = centre of the plug body"""
    if a <= 0.003: return
    rrect(c, x - s * .32, y - s * .3, s * .56, s * .6, s * .12, fill=PANEL, a=a, stroke=color, sw=max(3, s * .08))
    for d in (-.13, .13): line(c, x + s * .24, y + d * s, x + s * .46, y + d * s, color, max(3, s * .09), a, 'butt')
    if cable:
        p = skia.Path(); p.moveTo(x - s * .32, y); p.cubicTo(x - s * .7, y, x - s * .6, y + s * .55, x - s * 1.0, y + s * .55)
        c.drawPath(p, P(color, a, max(3, s * .08)))


def house(c, x, y, s, color=GRN, a=1.0):
    """(x, y) = centre of the base line; s = width"""
    if a <= 0.003: return
    w = s; h = s * .62
    poly(c, [(x - w * .42, y), (x - w * .42, y - h * .62), (x, y - h * 1.12), (x + w * .42, y - h * .62), (x + w * .42, y)], fill=PANEL, a=a, stroke=color, sw=max(4, s * .045))
    poly(c, [(x - w * .54, y - h * .56), (x, y - h * 1.24), (x + w * .54, y - h * .56)], stroke=color, a=a, sw=max(4, s * .05), close=False)
    rrect(c, x - w * .1, y - h * .42, w * .2, h * .42, 4, fill=mix(color, PANEL, .4), a=a)


def flats(c, x, y, s, color=GREY, a=1.0, lit=0.0):
    """block of flats; (x, y) = centre of the base line; s = width"""
    if a <= 0.003: return
    w = s * .62; h = s * 1.05
    rrect(c, x - w / 2, y - h, w, h, 8, fill=PANEL, a=a, stroke=color, sw=max(4, s * .045))
    for r in range(5):
        for k in range(3):
            wx = x - w / 2 + w * (.16 + k * .27); wy = y - h + h * (.08 + r * .17)
            on = ((r * 3 + k) * 7 % 5) < 2
            rrect(c, wx, wy, w * .16, h * .1, 3, fill=Y if on else mix(color, PANEL, .6), a=a * (lerp(.5, .95, lit) if on else .8))


def drop(c, x, y, s, color=OR, a=1.0, level=1.0):
    """fuel drop; (x, y) = centre"""
    if a <= 0.003: return
    p = skia.Path(); p.moveTo(x, y - s * .55)
    p.cubicTo(x + s * .12, y - s * .3, x + s * .4, y - s * .02, x + s * .4, y + s * .18)
    p.cubicTo(x + s * .4, y + s * .42, x + s * .2, y + s * .55, x, y + s * .55)
    p.cubicTo(x - s * .2, y + s * .55, x - s * .4, y + s * .42, x - s * .4, y + s * .18)
    p.cubicTo(x - s * .4, y - s * .02, x - s * .12, y - s * .3, x, y - s * .55); p.close()
    c.drawPath(p, P(color, a * .95))
    q = skia.Path(); q.moveTo(x - s * .2, y + s * .2); q.quadTo(x - s * .2, y + s * .38, x - s * .04, y + s * .4)
    c.drawPath(q, P(WH, a * .55, max(2.5, s * .06)))


def cloud(c, x, y, s, color=GREY, a=1.0, fill=PANEL):
    """CO2 cloud; (x, y) = centre, s = width"""
    if a <= 0.003: return
    p = skia.Path()
    for (dx, dy, r) in [(-.26, .08, .2), (-.06, -.1, .27), (.2, -.02, .22), (.34, .1, .16), (0, .12, .22)]:
        p.addCircle(x + dx * s, y + dy * s, r * s)
    p.addRect(skia.Rect.MakeLTRB(x - .28 * s, y + .06 * s, x + .36 * s, y + .27 * s))
    b = skia.Paint(AntiAlias=True, Color=col(color, a)); b.setStyle(skia.Paint.kStroke_Style); b.setStrokeWidth(max(8, s * .07)); b.setStrokeJoin(skia.Paint.kRound_Join)
    c.drawPath(p, b); c.drawPath(p, P(fill, a))


def euro_coin(c, x, y, r, a=1.0, color=Y):
    if a <= 0.003: return
    circle(c, x, y, r, fill=mix(color, '#7A5A00', .25), a=a, stroke=color, sw=max(3, r * .12))
    text(c, '€', x, y, r * 1.25, INK, 'M9', a=a)


# ---------------------------------------------------------------- car, phantom side view (local box 1000 x 400, ground at y 368)
def _car_body():
    p = skia.Path()
    p.moveTo(70, 300); p.lineTo(58, 252)
    p.cubicTo(52, 205, 66, 172, 96, 150)
    p.cubicTo(130, 110, 176, 80, 244, 66)
    p.cubicTo(340, 48, 476, 46, 562, 62)
    p.cubicTo(612, 90, 662, 122, 702, 150)
    p.cubicTo(792, 158, 884, 174, 922, 206)
    p.cubicTo(946, 228, 950, 262, 944, 300)
    p.lineTo(862, 300); p.arcTo(skia.Rect.MakeLTRB(698, 218, 862, 382), 0, -180, False)
    p.lineTo(317, 300); p.arcTo(skia.Rect.MakeLTRB(153, 218, 317, 382), 0, -180, False)
    p.close()
    return p


def _car_glass():
    p = skia.Path()
    p.moveTo(150, 146); p.cubicTo(178, 112, 214, 90, 258, 82)
    p.cubicTo(350, 66, 470, 64, 548, 76)
    p.cubicTo(592, 100, 632, 124, 664, 146); p.close()
    return p


_BODY = _car_body(); _GLASS = _car_glass()


def car(c, x, y, s, t, ev=1.0, a=1.0, body=WH, show=1.0, charge=0.0, roll=0.0, labels=None):
    """generic crossover in phantom view. (x, y) = where the local origin goes, s = scale (1 -> 1000 px long).
    ev 1 = battery-electric layout (big floor battery + motor), ev 0 = hybrid layout (engine + small battery + motor + tank).
    show 0..1 = how much of the powertrain is revealed; charge 0..1 = cable plugged in and current flowing."""
    if a <= 0.003: return
    c.save(); c.translate(x, y); c.scale(s, s)
    # ground shadow
    sh = skia.Paint(AntiAlias=True, Color=col('#000000', a * .55)); sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 16))
    c.drawOval(skia.Rect.MakeLTRB(90, 352, 930, 392), sh)
    # body: dark glass-like fill so the powertrain reads through
    f = skia.Paint(AntiAlias=True, Alphaf=a); f.setShader(skia.GradientShader.MakeLinear([skia.Point(0, 40), skia.Point(0, 310)], [col('#22344A', .92), col('#0F1823', .92)]))
    c.drawPath(_BODY, f)
    c.drawPath(_GLASS, P('#3A5875', a * .55))
    line(c, 412, 70, 408, 146, body, 3, a * .5, 'butt')
    e = clamp(ev); hy = 1 - e; sh_a = a * clamp(show)
    # ---- electric layout: floor battery between the axles, motor just behind the front axle
    if e > 0.01 and sh_a > 0.003:
        ae = sh_a * e
        lvl = lerp(.45, 1.0, clamp(charge)) if charge > 0 else 1.0
        battery(c, 330, 236, 286, 52, CY, lvl, 8, ae, 5, glow=.55)
        emotor(c, 662, 262, 30, t, ae, CY, 1.4 * roll)
        rrect(c, 634, 186, 58, 30, 8, fill=PANEL, a=ae, stroke=CY, sw=4)          # inverter
        line(c, 662, 216, 662, 232, CY, 5, ae, 'butt')
    # ---- hybrid layout: engine under the bonnet, motor-generator next to it, small battery + fuel tank under the rear seat
    if hy > 0.01 and sh_a > 0.003:
        ah = sh_a * hy
        engine(c, 712, 162, 150, 82, t, ah, rpm=1.6 * max(.5, roll), simple=True)
        emotor(c, 684, 250, 24, t, ah, CY, 1.4 * roll)
        battery(c, 452, 242, 92, 42, CY, 1.0, 3, ah, 4, glow=.5)
        rrect(c, 330, 238, 96, 46, 12, fill=PANEL, a=ah, stroke=OR, sw=4)         # fuel tank
        rrect(c, 336, 258, 84, 20, 8, fill=OR, a=ah * .85)
        line(c, 544, 262, 660, 262, CY, 6, ah, 'butt')
    # body outline + wheels on top
    c.drawPath(_BODY, P(body, a, 6))
    for wx in (235, 780):
        circle(c, wx, 300, 68, fill='#0A0E13', a=a, stroke=body, sw=6)
        circle(c, wx, 300, 38, fill='#1B2735', a=a, stroke=GREY, sw=4)
        ro = roll * t * 5
        for i in range(5):
            an = ro + 2 * math.pi * i / 5
            line(c, wx + math.cos(an) * 10, 300 + math.sin(an) * 10, wx + math.cos(an) * 34, 300 + math.sin(an) * 34, GREY, 5, a, 'butt')
    # head / tail lamps
    rrect(c, 892, 208, 34, 13, 6, fill=WH, a=a * .92); rrect(c, 62, 196, 13, 34, 6, fill=RED, a=a * .9)
    # charging cable into the rear quarter
    if charge > 0 and e > 0.3:
        ac = a * e * clamp(charge * 3)
        circle(c, 150, 210, 13, fill=PANEL, a=ac, stroke=CY, sw=4)
        p = skia.Path(); p.moveTo(150, 210); p.cubicTo(60, 215, 40, 330, -40, 340); p.lineTo(-120, 340)
        c.drawPath(p, P(CY, ac, 8))
        k = (t * 1.6) % 1.0
        for j in range(3):
            q = (k + j / 3) % 1.0
            px = lerp(-120, 150, q); py = 340 if q < .3 else lerp(340, 210, (q - .3) / .7)
            circle(c, px, py, 7, fill=WH, a=ac * (1 - abs(q - .5)))
    c.restore()


def car_pt(x, y, s, lx, ly):
    """screen position of a local car point"""
    return (x + lx * s, y + ly * s)
