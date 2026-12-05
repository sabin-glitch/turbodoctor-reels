# -*- coding: utf-8 -*-
"""Panouri schematice 2D (grafice, bucla de reglare, liste, tabele). Valorile sunt ilustrative."""
import math, skia
from eng import *

def panel(c, r, a=1.0, border=(70, 82, 98)):
    x, y, w, h = r
    rrect(c, x, y, w, h, 18, (14, 18, 25), 0.92 * a); rrect(c, x, y, w, h, 18, border, 0.9 * a, 2)

def blur_paint(color, a, sigma):
    p = paint(color, a); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, sigma)); return p

# ---------------------------------------------------------------- graficul presiunii
def _logi(x, c0, w): return 1.0 / (1.0 + math.exp(-(x - c0) / w))
CURVES = {
    'larg':   dict(f=lambda x: 0.80 * _logi(x, 0.63, 0.075), col=(120, 170, 235), name='VOLUTĂ LARGĂ'),
    'stramt': dict(f=lambda x: 0.80 * _logi(x, 0.34, 0.06) + 0.50 * max(0.0, x - 0.50) ** 1.15, col=ORANGE, name='VOLUTĂ ÎNGUSTĂ'),
    'wg':     dict(f=lambda x: 0.80 * _logi(x, 0.34, 0.06), col=YEL, name='CU WASTEGATE'),
    'vnt':    dict(f=lambda x: 0.80 * _logi(x, 0.215, 0.045), col=GREEN, name='GEOMETRIE VARIABILĂ'),
}
def graph(c, r, curves, reveal=1.0, a=1.0, limit=False, mark_low=0.0, mini=False, dim=()):
    """curves: lista de chei; reveal: 0..1 pentru ultima curba (celelalte sunt intregi)."""
    if a <= 0: return
    x, y, w, h = r; panel(c, r, a)
    pl, pr, pt, pb = (54, 24, 30, 56) if mini else (90, 40, 60, 96)
    gx, gy, gw, gh = x + pl, y + pt, w - pl - pr, h - pt - pb
    ymax = 1.12
    def PT(u, v): return (gx + u * gw, gy + gh - (v / ymax) * gh)
    for i in range(1, 5):
        yy = gy + gh * i / 5.0; c.drawLine(gx, yy, gx + gw, yy, paint((60, 70, 84), 0.5 * a, 1.5))
    c.drawLine(gx, gy, gx, gy + gh, paint(GREY, a, 3)); c.drawLine(gx, gy + gh, gx + gw, gy + gh, paint(GREY, a, 3))
    fs = 17 if mini else 24
    text(c, 'TURAȚIA MOTORULUI →', gx + gw, gy + gh + (26 if mini else 44), 'b', fs, GREY, a, 'r', shadow=False)
    c.save(); c.translate(gx - (20 if mini else 34), gy + gh); c.rotate(-90)
    text(c, 'PRESIUNEA →', 0, 0, 'b', fs, GREY, a, shadow=False); c.restore()
    if mark_low > 0:
        x1 = gx + gw * 0.30
        c.drawRect(skia.Rect.MakeLTRB(gx, gy, x1, gy + gh), paint(RED, 0.16 * a * mark_low))
        text(c, 'TURAȚII JOASE', (gx + x1) / 2, gy + gh * 0.45, 'b', 22, RED, a * mark_low, 'c', shadow=False)
    if limit:
        p0 = PT(0, 0.80); p1 = PT(1, 0.80); pp = paint(WHITE, 0.7 * a, 2.5)
        pp.setPathEffect(skia.DashPathEffect.Make([12, 9], 0)); c.drawLine(p0[0], p0[1], p1[0], p1[1], pp)
        if not mini: text(c, 'PRESIUNEA CERUTĂ', gx + gw - 6, p0[1] - 12, 'b', 20, WHITE, 0.85 * a, 'r', shadow=False)
    c.save(); c.clipRect(skia.Rect.MakeLTRB(gx, gy - 4, gx + gw + 4, gy + gh))
    for k, key in enumerate(curves):
        cv = CURVES[key]; rv = reveal if k == len(curves) - 1 else 1.0
        if rv <= 0: continue
        al = a * (0.35 if key in dim else 1.0)
        pa = skia.Path(); n = 90; last = None
        for i in range(int(n * rv) + 1):
            u = i / n; p = PT(u, cv['f'](u)); last = p
            if i == 0: pa.moveTo(*p)
            else: pa.lineTo(*p)
        c.drawPath(pa, paint(cv['col'], al, 4 if mini else 7))
        if last and rv < 1.0: c.drawCircle(last[0], last[1], 9, paint(cv['col'], al))
    c.restore()
    if not mini:
        lx = gx + 16; ly = gy + 24
        for k, key in enumerate(curves):
            cv = CURVES[key]; rv = reveal if k == len(curves) - 1 else 1.0
            al = a * clamp(rv * 4)
            c.drawLine(lx, ly + k * 38, lx + 44, ly + k * 38, paint(cv['col'], al, 7))
            text(c, cv['name'], lx + 58, ly + k * 38 + 8, 'b', 23, WHITE, al, shadow=False)
    else:
        cv = CURVES[curves[-1]]; text(c, cv['name'], gx + 10, gy + 20, 'b', 18, cv['col'], a, shadow=False)

# ---------------------------------------------------------------- turometre
def gauge(c, cx, cy, r, v, label, sub='', red=False, a=1.0, redzone=0.82):
    if a <= 0: return
    c.drawCircle(cx, cy, r, paint((14, 18, 25), 0.94 * a)); c.drawCircle(cx, cy, r, paint((70, 82, 98), a, 3))
    rc = skia.Rect.MakeLTRB(cx - r * 0.82, cy - r * 0.82, cx + r * 0.82, cy + r * 0.82)
    c.drawArc(rc, 135, 270, False, paint((60, 70, 84), a, r * 0.09, cap=False))
    c.drawArc(rc, 135 + 270 * redzone, 270 * (1 - redzone), False, paint(RED, a, r * 0.09, cap=False))
    c.drawArc(rc, 135, 270 * clamp(v), False, paint(RED if (red or v > redzone) else YEL, a, r * 0.09, cap=False))
    ang = math.radians(135 + 270 * clamp(v))
    c.drawLine(cx, cy, cx + r * 0.66 * math.cos(ang), cy + r * 0.66 * math.sin(ang), paint(WHITE, a, r * 0.05))
    c.drawCircle(cx, cy, r * 0.09, paint(WHITE, a))
    ls = r * 0.17; lw = font('b', ls).measureText(label)
    if lw > 1.02 * r: ls *= 1.02 * r / lw
    text(c, label, cx, cy + r * 0.52, 'b', ls, WHITE, a, 'c', shadow=False)
    if sub: text(c, sub, cx, cy + r * 0.72, 'anton', r * 0.135, RED if (red or v > redzone) else YEL, a, 'c', shadow=False)

def engine_lamp(c, cx, cy, s, a=1.0, on=True):
    col_ = AMBER if on else (70, 78, 90)
    if on: c.drawCircle(cx, cy, s * 1.25, blur_paint(AMBER, 0.35 * a, s * 0.35))
    pa = skia.Path(); k = s / 50.0
    pts = [(-34, -14), (-18, -14), (-12, -22), (14, -22), (14, -30), (-2, -30), (-2, -36), (34, -36), (34, -30), (22, -30), (22, -22), (30, -22), (38, -10), (48, -10), (48, 22), (38, 22), (38, 10), (34, 10), (26, 24), (-14, 24), (-24, 12), (-34, 12), (-34, 4), (-44, 4), (-44, 14), (-50, 14), (-50, -16), (-44, -16), (-44, -6), (-34, -6)]
    pa.moveTo(cx + pts[0][0] * k, cy + pts[0][1] * k)
    for p_ in pts[1:]: pa.lineTo(cx + p_[0] * k, cy + p_[1] * k)
    pa.close(); c.drawPath(pa, paint(col_, a, 5 * k))

# ---------------------------------------------------------------- cutii si sageti
def box(c, cx, cy, w, h, s, a=1.0, color=(70, 82, 98), fill=(18, 23, 31), size=24, tcol=WHITE, sub=None):
    if a <= 0: return
    rrect(c, cx - w / 2, cy - h / 2, w, h, 14, fill, 0.95 * a); rrect(c, cx - w / 2, cy - h / 2, w, h, 14, color, a, 3)
    lines = s.split('\n'); lh = size * 1.18; y0 = cy - (len(lines) - 1) * lh / 2 + size * 0.36 - (10 if sub else 0)
    for i, l in enumerate(lines): text(c, l, cx, y0 + i * lh, 'b', size, tcol, a, 'c', shadow=False)
    if sub: text(c, sub, cx, cy + h / 2 - 14, 'sb', size * 0.72, GREY, a, 'c', shadow=False)

def pulse_line(c, pts, t, color=YEL, a=1.0, w=4.0, speed=260.0, head=True, n=3):
    if a <= 0: return
    pa = skia.Path(); pa.moveTo(*pts[0])
    for p_ in pts[1:]: pa.lineTo(*p_)
    c.drawPath(pa, paint(color, 0.55 * a, w))
    L = poly_len(pts)
    for i in range(n):
        s = ((t * speed / L[-1]) + i / n) % 1.0 * L[-1]; x, y, _ = poly_at(pts, L, s)
        c.drawCircle(x, y, w * 1.9, paint(color, a))
    if head: arrow(c, pts[-2], pts[-1], color, a, w, 16)

def control_loop(c, r, t, u, pos=None, a=1.0):
    """bucla de reglare. pos: None (fara informatie de pozitie), '?' sau True (cu senzor de pozitie)."""
    x, y, w, h = r; panel(c, r, a)
    cx = x + w / 2
    B = {'ecu': (cx, y + 110), 'act': (x + w - 190, y + h * 0.40), 'pal': (x + w - 190, y + h * 0.72), 'pre': (cx, y + h - 100), 'sen': (x + 190, y + h * 0.56)}
    names = [('ecu', 'CALCULATORUL\nMOTORULUI'), ('act', 'ACTUATOR'), ('pal', 'PALETE'), ('pre', 'PRESIUNE\nÎN ADMISIE'), ('sen', 'SENZOR DE\nPRESIUNE')]
    seqa = [seg(u, 0.02 + 0.12 * i, 0.12 + 0.12 * i) for i in range(5)]
    def edge(p0, p1, k, color=YEL):
        al = a * seqa[min(4, k)]
        pulse_line(c, [p0, p1], t, color, al)
    edge((B['ecu'][0] + 150, B['ecu'][1] + 10), (B['act'][0], B['act'][1] - 52), 1)
    edge((B['act'][0], B['act'][1] + 52), (B['pal'][0], B['pal'][1] - 52), 2)
    edge((B['pal'][0] - 130, B['pal'][1] + 30), (B['pre'][0] + 150, B['pre'][1]), 3)
    edge((B['pre'][0] - 150, B['pre'][1]), (B['sen'][0], B['sen'][1] + 56), 4)
    edge((B['sen'][0], B['sen'][1] - 56), (B['ecu'][0] - 150, B['ecu'][1] + 10), 4)
    for i, (k, s) in enumerate(names):
        box(c, B[k][0], B[k][1], 280, 100, s, a * seqa[i], color=YEL if k == 'ecu' else (70, 82, 98))
    if pos is not None:
        ap = a * seg(u, 0.62, 0.78); mx = cx; my = (B['act'][1] + B['pal'][1]) / 2
        if pos == '?':
            pp = paint(RED, ap, 4); pp.setPathEffect(skia.DashPathEffect.Make([12, 10], 0))
            pa = skia.Path(); pa.moveTo(B['pal'][0] - 140, B['pal'][1] - 10); pa.lineTo(mx, my); pa.lineTo(B['ecu'][0], B['ecu'][1] + 52); c.drawPath(pa, pp)
            c.drawCircle(mx, my, 44, paint((18, 23, 31), ap)); c.drawCircle(mx, my, 44, paint(RED, ap, 4))
            text(c, '?', mx, my + 24, 'anton', 66, RED, ap, 'c', shadow=False)
            text(c, 'POZIȚIA PALETELOR', mx, my + 84, 'b', 22, RED, ap, 'c', shadow=False)
        else:
            pulse_line(c, [(B['pal'][0] - 140, B['pal'][1] - 10), (mx, my), (B['ecu'][0], B['ecu'][1] + 52)], t, GREEN, ap, 5)
            box(c, mx, my, 250, 74, 'POZIȚIA REALĂ', ap, color=GREEN, size=22)

def bullets(c, r, title, items, u, plus=True, a=1.0, size=34):
    x, y, w, h = r; panel(c, r, a, border=GREEN if plus else RED)
    col_ = GREEN if plus else RED
    text(c, title, x + 30, y + 54, 'anton', 40, col_, a, shadow=False)
    lh = (h - 90) / max(1, len(items))
    for i, it in enumerate(items):
        al = a * seg(u, 0.08 + 0.2 * i, 0.2 + 0.2 * i); yy = y + 90 + lh * (i + 0.5)
        c.drawCircle(x + 54, yy, 22, paint(col_, al))
        c.drawLine(x + 42, yy, x + 66, yy, paint((10, 13, 18), al, 6))
        if plus: c.drawLine(x + 54, yy - 12, x + 54, yy + 12, paint((10, 13, 18), al, 6))
        ls = wrap(it, 'b', size, w - 130)
        for j, l in enumerate(ls): text(c, l, x + 96, yy + size * 0.36 + (j - (len(ls) - 1) / 2) * size * 1.15, 'b', size, WHITE, al, shadow=False)

def signal(c, r, t, duty=0.5, a=1.0, label='SEMNAL DE LA CALCULATOR', color=GREEN):
    x, y, w, h = r; panel(c, r, a)
    text(c, label, x + 18, y + 30, 'b', 19, GREY, a, shadow=False)
    pa = skia.Path(); per = 70.0; off = (t * 90) % per; yy0 = y + h - 18; yy1 = y + 48
    c.save(); c.clipRect(skia.Rect.MakeLTRB(x + 14, y + 36, x + w - 14, y + h - 6))
    xx = x + 14 - off; pa.moveTo(xx, yy0)
    while xx < x + w:
        pa.lineTo(xx, yy1); pa.lineTo(xx + per * duty, yy1); pa.lineTo(xx + per * duty, yy0); pa.lineTo(xx + per, yy0); xx += per
    c.drawPath(pa, paint(color, a, 4)); c.restore()
    text(c, '%d%%' % round(duty * 100), x + w - 18, y + 32, 'anton', 26, color, a, 'r', shadow=False)

def tester(c, r, t, v, a=1.0, lines=None):
    x, y, w, h = r; panel(c, r, a, border=BLUE)
    text(c, 'TESTER ACTUATOR', x + 22, y + 40, 'b', 22, BLUE, a, shadow=False)
    rrect(c, x + 20, y + 58, w - 40, h - 140, 10, (6, 22, 16), a)
    text(c, 'POZIȚIE', x + 40, y + 100, 'b', 22, (120, 220, 160), a, shadow=False)
    text(c, '%d %%' % round(v * 100), x + w - 40, y + 150, 'anton', 76, (120, 255, 170), a, 'r', shadow=False)
    bx, by, bw = x + 40, y + h - 118, w - 80
    rrect(c, bx, by, bw, 16, 8, (30, 60, 46), a); rrect(c, bx, by, bw * clamp(v), 16, 8, (120, 255, 170), a)
    for i, l in enumerate(lines or ['CAPĂT 1: REGLAT', 'CAPĂT 2: REGLAT']):
        sz = min(19.0, 19.0 * (w / 2 - 34) / max(1.0, font('b', 19).measureText(l))); text(c, l, x + 22 + i * (w / 2 - 8), y + h - 30, 'b', sz, WHITE, a, shadow=False)

def timeline(c, r, u, a=1.0):
    x, y, w, h = r; panel(c, r, a)
    items = [('1905', 'BREVETUL LUI\nALFRED BÜCHI'), ('', 'TURBINA SIMPLĂ\nGEOMETRIE FIXĂ'), ('', 'SUPAPA WASTEGATE\nOCOLIREA ROȚII'), ("ANII '90", 'GEOMETRIA VARIABILĂ\nPE MOTOARELE DIESEL DE SERIE')]
    lx = x + 150; y0 = y + 110; y1 = y + h - 110
    c.drawLine(lx, y0, lx, y1, paint((60, 70, 84), a, 6)); c.drawLine(lx, y0, lx, lerp(y0, y1, ease(seg(u, 0.05, 0.85))), paint(YEL, a, 6))
    for i, (yr, s) in enumerate(items):
        yy = lerp(y0, y1, i / 3.0); al = a * seg(u, 0.05 + 0.26 * i, 0.16 + 0.26 * i)
        c.drawCircle(lx, yy, 18, paint(YEL, al)); c.drawCircle(lx, yy, 9, paint((14, 18, 25), al))
        if yr: text(c, yr, lx - 34, yy + 16, 'anton', 40, YEL, al, 'r', shadow=False)
        for j, l in enumerate(s.split('\n')): text(c, l, lx + 50, yy - 6 + j * 40, 'b', 30 if j == 0 else 24, WHITE if j == 0 else GREY, al, shadow=False)

def hose_analogy(c, r, t, u, a=1.0):
    x, y, w, h = r; panel(c, r, a)
    for k in range(2):
        yy = y + h * (0.30 + 0.42 * k); x0 = x + 70; x1 = x + w - 70; xm = x + w * 0.55
        hh = 62; hn = 62 if k == 0 else 20
        pa = skia.Path(); pa.moveTo(x0, yy - hh); pa.lineTo(xm - 60, yy - hh); pa.lineTo(xm, yy - hn); pa.lineTo(x1, yy - hn)
        pb = skia.Path(); pb.moveTo(x0, yy + hh); pb.lineTo(xm - 60, yy + hh); pb.lineTo(xm, yy + hn); pb.lineTo(x1, yy + hn)
        c.drawPath(pa, paint(GREY, a, 6)); c.drawPath(pb, paint(GREY, a, 6))
        sp = 1.0 if k == 0 else 3.1
        for i in range(34):
            ph = (t * 0.22 + rnd(i, 50 + k)) % 1.0
            # timpul petrecut in zona ingusta este mai scurt (viteza mai mare)
            f1 = 0.55 * sp / (0.55 * sp + 0.45); xx = lerp(x0, xm, ph / f1) if ph < f1 else lerp(xm, x1, (ph - f1) / (1 - f1))
            hl = hh if xx < xm - 60 else (hn if xx > xm else lerp(hh, hn, (xx - xm + 60) / 60))
            yy2 = yy + (rnd(i, 60 + k) - 0.5) * 2 * hl * 0.78; ln = 16 if xx < xm else 16 * sp
            c.drawLine(xx - ln, yy2, xx, yy2, paint(BLUE, a * 0.9, 5))
        text(c, 'SECȚIUNE LARGĂ · VITEZĂ MICĂ' if k == 0 else 'SECȚIUNE ÎNGUSTĂ · VITEZĂ MARE', x + w / 2, yy + hh + 50, 'b', 26, WHITE if k == 0 else YEL, a, 'c', shadow=False)
    text(c, 'ACELAȘI DEBIT', x + 40, y + 50, 'b', 24, GREY, a, shadow=False)

def table4(c, r, u, a=1.0):
    x, y, w, h = r; panel(c, r, a)
    rows = [('1 · PE PRESIUNE', 'simplu, ieftin, rezistent', 'are nevoie de presiune, fără poziție'),
            ('2 · PE VACUUM', 'comandă oricând, forță mare', 'furtunuri, pompă, nu cunoaște poziția'),
            ('3 · VACUUM + SENZOR', 'reglaj exact, diagnoză', 'vacuumul rămâne, o piesă în plus'),
            ('4 · ELECTRONIC', 'rapid, exact, fără vacuum', 'scump; căldură, vibrații, apă')]
    rh = (h - 30) / 4.0
    for i, (n, pl, mi) in enumerate(rows):
        al = a * seg(u, 0.04 + 0.2 * i, 0.16 + 0.2 * i); yy = y + 15 + rh * i
        if i: c.drawLine(x + 20, yy, x + w - 20, yy, paint((60, 70, 84), al, 2))
        text(c, n, x + 28, yy + 50, 'anton', 38, YEL, al, shadow=False)
        for k, (s, col_) in enumerate(((pl, GREEN), (mi, RED))):
            y2 = yy + 100 + k * 56
            c.drawCircle(x + 48, y2 - 10, 17, paint(col_, al)); c.drawLine(x + 39, y2 - 10, x + 57, y2 - 10, paint((10, 13, 18), al, 5))
            if k == 0: c.drawLine(x + 48, y2 - 19, x + 48, y2 - 1, paint((10, 13, 18), al, 5))
            text(c, s, x + 82, y2, 'sb', 28, WHITE, al, shadow=False)

def end_card(c, u, a=1.0):
    al = a
    w1 = font('anton', 150).measureText('TURBO '); w2 = font('anton', 150).measureText('DOCTOR'); x0 = 540 - (w1 + w2) / 2
    text(c, 'TURBO ', x0, 760, 'anton', 150, WHITE, al * seg(u, 0.0, 0.15)); text(c, 'DOCTOR', x0 + w1, 760, 'anton', 150, YEL, al * seg(u, 0.0, 0.15))
    text(c, 'DIAGNOZĂ GRATUITĂ', 540, 900, 'anton', 76, WHITE, al * seg(u, 0.15, 0.3), 'c')
    rrect(c, 190, 960, 700, 130, 22, YEL, al * seg(u, 0.3, 0.45))
    text(c, '0739 065 065', 540, 1060, 'anton', 100, (12, 14, 18), al * seg(u, 0.3, 0.45), 'c', shadow=False)
    text(c, 'Galați · București · Iași · Piatra Neamț', 540, 1190, 'b', 38, WHITE, al * seg(u, 0.45, 0.6), 'c')
