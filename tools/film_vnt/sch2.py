# -*- coding: utf-8 -*-
"""Panourile din coloana dreapta si desenele schematice pentru varianta landscape. Valorile sunt ilustrative."""
import math, skia
from eng2 import *
import sch
from sch import panel, blur_paint, box, pulse_line


def label2(c, p, s, dx=60, dy=-50, a=1.0, color=YEL, size=24, bounds=(48.0, 112.0, 1188.0, 948.0)):
    """eticheta cu linie de la punctul p (ecran), tinuta in interiorul zonei date."""
    if a <= 0: return
    x, y = p; ft = font('b', size); w = ft.measureText(s) + 26; h = size + 20
    bx = x + dx - (w if dx < 0 else 0); by = y + dy - h / 2
    bx = clamp(bx, bounds[0], bounds[2] - w); by = clamp(by, bounds[1], bounds[3] - h)
    ax = bx if (bx > x) else (bx + w if bx + w < x else clamp(x, bx + 12, bx + w - 12)); ay = by + h / 2 if not (bx <= x <= bx + w) else (by + h if by + h < y else by)
    c.drawLine(x, y, ax, ay, paint(color, 0.9 * a, 2.5))
    c.drawCircle(x, y, 6, paint(color, a)); c.drawCircle(x, y, 11, paint(color, 0.5 * a, 2.5))
    rrect(c, bx, by, w, h, 8, (10, 13, 18), 0.88 * a); rrect(c, bx, by, w, h, 8, color, 0.9 * a, 2)
    c.drawString(s, bx + 13, by + h - 13, ft, paint(WHITE, a))


def facts(c, r, items, u, t0=0.10, dt=0.20, size=28, gap=16, icon=None):
    """carduri cu ideile-cheie: (titlu, subtitlu, culoare). icon: 'x' = taiat (lipseste), 'ok' = bifa."""
    x, y, w, h = r; yy = y
    for i, it in enumerate(items):
        ttl = it[0]; sub = it[1] if len(it) > 1 else ''; colr = it[2] if len(it) > 2 else YEL
        al = fa(u, t0 + dt * i, t0 + dt * i + 0.10); s2 = size * 0.80; tx = x + (70 if icon else 30)
        tl = wrap(ttl, 'b', size, w - (tx - x) - 20); sl = wrap(sub, 'sb', s2, w - (tx - x) - 20) if sub else []
        hh = 22 + len(tl) * size * 1.2 + len(sl) * s2 * 1.28 + 14
        if al > 0:
            rrect(c, x, yy, w, hh, 12, (16, 21, 29), 0.94 * al); rrect(c, x, yy, 8, hh, 4, colr, al)
            if icon:
                cx, cy = x + 40, yy + hh / 2; c.drawCircle(cx, cy, 17, paint(colr, al)); k = paint((10, 13, 18), al, 5)
                if icon == 'x': c.drawLine(cx - 8, cy - 8, cx + 8, cy + 8, k); c.drawLine(cx - 8, cy + 8, cx + 8, cy - 8, k)
                elif icon == 'ok': c.drawLine(cx - 9, cy, cx - 2, cy + 8, k); c.drawLine(cx - 2, cy + 8, cx + 10, cy - 8, k)
                else: text(c, str(i + 1), cx, cy + 9, 'xb', 24, (10, 13, 18), al, 'c', shadow=False)
            ty = yy + 18 + size * 0.78
            for l in tl: text(c, l, tx, ty, 'b', size, WHITE, al, shadow=False); ty += size * 1.2
            ty += 2
            for l in sl: text(c, l, tx, ty - size * 0.1, 'sb', s2, (176, 186, 198), al, shadow=False); ty += s2 * 1.28
        yy += hh + gap
    return yy


def bars(c, r, items, a=1.0, size=24):
    """bare orizontale: (eticheta, valoare 0..1, culoare, text valoare)."""
    if a <= 0: return
    x, y, w, h = r; panel(c, r, a); n = len(items); rh = (h - 24) / n
    for i, it in enumerate(items):
        yy = y + 12 + rh * i
        text(c, it[0], x + 26, yy + rh * 0.36, 'b', size, it[2], a, shadow=False)
        if len(it) > 3 and it[3]: text(c, it[3], x + w - 26, yy + rh * 0.36, 'anton', size * 1.15, it[2], a, 'r', shadow=False)
        rrect(c, x + 26, yy + rh * 0.50, w - 52, 22, 11, (40, 50, 62), a); rrect(c, x + 26, yy + rh * 0.50, max(22.0, (w - 52) * clamp(it[1])), 22, 11, it[2], a)


def legend(c, x, y, items, u=1.0, size=24, gap=26, a=1.0):
    """legenda de culori, pe un rand: (text, culoare)."""
    xx = x
    for i, (s, colr) in enumerate(items):
        al = a * fa(u, 0.05 + 0.18 * i, 0.15 + 0.18 * i); w = font('b', size).measureText(s) + 66
        rrect(c, xx, y, w, size + 26, 12, (16, 21, 29), 0.94 * al); rrect(c, xx + 16, y + (size + 26) / 2 - 5, 28, 10, 5, colr, al)
        text(c, s, xx + 54, y + size * 0.86 + 11, 'b', size, WHITE, al, shadow=False); xx += w + gap
    return xx


def chain(c, r, items, t, u, color=BLUE, size=26):
    """lant vertical de casete cu sageti animate: (text, culoare)."""
    x, y, w, h = r; n = len(items); bh = min(92.0, (h - (n - 1) * 44) / n); gap = (h - n * bh) / max(1, n - 1)
    for i, it in enumerate(items):
        s = it[0]; colr = it[1] if len(it) > 1 else (70, 82, 98)
        al = fa(u, 0.06 + 0.16 * i, 0.16 + 0.16 * i); cy = y + bh / 2 + i * (bh + gap)
        box(c, x + w / 2, cy, w, bh, s, al, color=colr, size=size)
        if i < n - 1 and al > 0: pulse_line(c, [(x + w / 2, cy + bh / 2 + 4), (x + w / 2, cy + bh / 2 + gap - 6)], t, color, al * fa(u, 0.12 + 0.16 * i, 0.2 + 0.16 * i), 4, speed=120, n=1)


def minimap(c, rect, im, V, a=1.0, title='UNDE SUNTEM'):
    """harta mica: toata plansa, cu dreptunghiul zonei aratate in scena."""
    if a <= 0: return
    x, y, w, h = rect; panel(c, rect, a)
    k = min((w - 24) / im.width(), (h - 24) / im.height()) / 0.74; ox = x + w / 2 - 0.47 * im.width() * k; oy = y + h / 2 + 8 - 0.49 * im.height() * k
    c.save(); c.clipRect(skia.Rect.MakeXYWH(x + 4, y + 4, w - 8, h - 8))
    p = skia.Paint(AntiAlias=True); p.setAlphaf(0.9 * a); c.drawImageRect(im, skia.Rect.MakeWH(im.width(), im.height()), skia.Rect.MakeXYWH(ox, oy, im.width() * k, im.height() * k), SAMP, p)
    sx, sy, sw, sh = V.rect; n0 = ((sx - V.ox) / (V.pw * V.k), (sy - V.oy) / (V.ph * V.k)); n1 = ((sx + sw - V.ox) / (V.pw * V.k), (sy + sh - V.oy) / (V.ph * V.k))
    rr = skia.Rect.MakeLTRB(ox + n0[0] * im.width() * k, oy + n0[1] * im.height() * k, ox + n1[0] * im.width() * k, oy + n1[1] * im.height() * k)
    c.drawRect(rr, paint(YEL, 0.16 * a)); c.drawRect(rr, paint(YEL, a, 3))
    c.restore(); text(c, title, x + 16, y + 30, 'b', 18, GREY, a, shadow=False)


def hydro(c, r, t, u, a=1.0):
    """lagarul hidrodinamic, schematic: axul se roteste si este purtat de pana de ulei."""
    if a <= 0: return
    x, y, w, h = r; panel(c, r, a); cx = x + w / 2; cy = y + h * 0.50; R = min(w, h) * 0.34; rs = R * 0.80
    ex_, ey_ = R * 0.07, R * 0.11                                  # axul sta usor excentric: pelicula este mai subtire jos
    c.drawCircle(cx, cy, R * 1.22, paint((58, 62, 70), a)); c.drawCircle(cx, cy, R, paint(AMBER, a))
    c.drawCircle(cx + ex_, cy + ey_, rs, paint((150, 156, 166), a)); c.drawCircle(cx + ex_, cy + ey_, rs, paint((30, 34, 40), a, 2))
    for k in range(6):
        ang = t * 4.0 + k * math.pi / 3
        c.drawLine(cx + ex_ + rs * 0.22 * math.cos(ang), cy + ey_ + rs * 0.22 * math.sin(ang), cx + ex_ + rs * 0.86 * math.cos(ang), cy + ey_ + rs * 0.86 * math.sin(ang), paint((96, 102, 112), a, 5))
    c.drawCircle(cx + ex_, cy + ey_, rs * 0.16, paint((70, 76, 86), a))
    k1 = fa(u, 0.25, 0.4)                                           # presiunea din pana de ulei
    for k in range(7):
        ang = math.radians(48 + k * 14); l = R * (0.10 + 0.30 * math.sin(math.pi * (k + 0.5) / 7.0))
        p0 = (cx + (R * 1.02) * math.cos(ang), cy + (R * 1.02) * math.sin(ang)); p1 = (cx + (R * 1.02 - l) * math.cos(ang), cy + (R * 1.02 - l) * math.sin(ang))
        arrow(c, p0, p1, YEL, a * k1, 4.0, 12.0)
    rc = skia.Rect.MakeLTRB(cx + ex_ - rs * 0.55, cy + ey_ - rs * 0.55, cx + ex_ + rs * 0.55, cy + ey_ + rs * 0.55)
    c.drawArc(rc, -150, 240, False, paint(WHITE, 0.85 * a, 4)); ang = math.radians(90)
    arrow(c, (cx + ex_ + rs * 0.55 * math.cos(ang) + 14, cy + ey_ + rs * 0.55 * math.sin(ang)), (cx + ex_ + rs * 0.55 * math.cos(ang) - 4, cy + ey_ + rs * 0.55 * math.sin(ang) + 1), WHITE, 0.85 * a, 4, 14)
    text(c, 'AX', cx + ex_, cy + ey_ - rs * 0.62, 'b', 22, (20, 24, 30), a, 'c', shadow=False)
    text(c, 'PELICULĂ DE ULEI', x + 22, y + 38, 'b', 22, AMBER, a, shadow=False); c.drawLine(x + 120, y + 48, cx - R * 0.62, cy - R * 0.66, paint(AMBER, 0.8 * a, 2.5))
    text(c, 'PRESIUNEA DIN PELICULĂ SUSȚINE AXUL', cx, y + h - 22, 'b', 20, YEL, a * k1, 'c', shadow=False)


def split_energy(c, r, f, a=1.0):
    """cat din gaze trece prin roata si cat o ocoleste (ilustrativ)."""
    if a <= 0: return
    x, y, w, h = r; panel(c, r, a)
    text(c, 'DEBITUL DE GAZE', x + 26, y + 44, 'b', 22, GREY, a, shadow=False)
    bx, by, bw, bh = x + 26, y + 66, w - 52, 54
    rrect(c, bx, by, bw, bh, 10, (150, 156, 166), a); rrect(c, bx, by, bw * (1 - f), bh, 10, ORANGE, a)
    text(c, 'PRIN ROATĂ', bx, by + bh + 34, 'b', 22, ORANGE, a, shadow=False); text(c, 'OCOLEȘTE ROATA', bx + bw, by + bh + 34, 'b', 22, (176, 182, 192), a, 'r', shadow=False)
    text(c, 'produce lucru mecanic', bx, by + bh + 62, 'sb', 19, GREY, a, shadow=False); text(c, 'energie pierdută', bx + bw, by + bh + 62, 'sb', 19, GREY, a, 'r', shadow=False)


def table4w(c, r, u, a=1.0):
    """cele patru actuatoare, in grila 2 x 2: avantaj / dezavantaj."""
    x, y, w, h = r
    rows = [('1 · PNEUMATIC, CU PRESIUNE', 'simplu, ieftin, fiabil', 'are nevoie de presiune; nu cunoaște poziția'),
            ('2 · PNEUMATIC, CU VACUUM', 'comandă în orice moment, forță mare', 'depinde de circuitul de vacuum'),
            ('3 · VACUUM + SENZOR DE POZIȚIE', 'reglaj precis, autodiagnoză', 'vacuumul rămâne; o componentă în plus'),
            ('4 · ELECTRONIC', 'rapid, precis, fără vacuum', 'scump; sensibil la căldură și umezeală')]
    cw = (w - 24) / 2; chh = (h - 24) / 2
    for i, (n, pl, mi) in enumerate(rows):
        al = a * fa(u, 0.05 + 0.2 * i, 0.17 + 0.2 * i); xx = x + (i % 2) * (cw + 24); yy = y + (i // 2) * (chh + 24)
        if al <= 0: continue
        panel(c, (xx, yy, cw, chh), al); text(c, n, xx + 24, yy + 50, 'anton', 34, YEL, al, shadow=False)
        for k, (s, colr) in enumerate(((pl, GREEN), (mi, RED))):
            y2 = yy + 104 + k * 52
            c.drawCircle(xx + 42, y2 - 9, 15, paint(colr, al)); c.drawLine(xx + 34, y2 - 9, xx + 50, y2 - 9, paint((10, 13, 18), al, 5))
            if k == 0: c.drawLine(xx + 42, y2 - 17, xx + 42, y2 - 1, paint((10, 13, 18), al, 5))
            text(c, s, xx + 72, y2, 'sb', 24, WHITE, al, shadow=False)


def end_card2(c, u, a=1.0):
    w1 = font('anton', 170).measureText('TURBO '); w2 = font('anton', 170).measureText('DOCTOR'); x0 = 960 - (w1 + w2) / 2
    text(c, 'TURBO ', x0, 400, 'anton', 170, WHITE, a * seg(u, 0.0, 0.15)); text(c, 'DOCTOR', x0 + w1, 400, 'anton', 170, YEL, a * seg(u, 0.0, 0.15))
    text(c, 'DIAGNOZĂ GRATUITĂ', 960, 540, 'anton', 84, WHITE, a * seg(u, 0.15, 0.3), 'c')
    rrect(c, 590, 600, 740, 140, 24, YEL, a * seg(u, 0.3, 0.45))
    text(c, '0739 065 065', 960, 708, 'anton', 108, (12, 14, 18), a * seg(u, 0.3, 0.45), 'c', shadow=False)
    text(c, 'Galați · București · Iași · Piatra Neamț', 960, 830, 'b', 40, WHITE, a * seg(u, 0.45, 0.6), 'c')


def status(c, x, y, w, s, sub='', color=YEL, a=1.0, size=30):
    if a <= 0: return
    hh = 70 + (30 if sub else 0); rrect(c, x, y, w, hh, 14, (16, 21, 29), 0.94 * a); rrect(c, x, y, w, hh, 14, color, a, 3)
    text(c, s, x + w / 2, y + 46, 'anton', size, color, a, 'c', shadow=False)
    if sub: text(c, sub, x + w / 2, y + 80, 'sb', 21, (176, 186, 198), a, 'c', shadow=False)
