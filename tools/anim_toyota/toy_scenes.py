"""Scenes of "Viitorul nu e electric, e electrificat": each is a pure function of time, every move starts on a word of the voice.
Layout rules (same as the other animated reels): the drawing lives between y 170 and 1270 (subtitles start at 1290),
nothing important right of x 968 below y 800 (app buttons), background fixed."""
import math
import skia
from toy_core import *
from toy_art import *
from toy_facts import F, D

# ---------------------------------------------------------------- helpers
def ap(t, t0, d=.34): return e_out(ramp(t, t0, d))
def pop(t, t0, d=.40): return e_back(ramp(t, t0, d)) if t >= t0 else 0.0
def win(t, t0, t1, din=.28, dout=.28): return min(ramp(t, t0, din), 1 - ramp(t, t1 - dout, dout))


def brand(c, a=.9):
    text(c, [('TURBO ', {'color': WH}), ('DOCTOR', {'color': Y})], 56, 182, 40, WH, 'AN', 'l', a, track=1.5)


def kicker(c, t, s, t0, color=Y, y=262):
    p = ap(t, t0, .3) if t0 >= 0 else 1.0               # t0 < 0: there from the first frame of the scene (it comes in with the cross-fade)
    pill(c, s, 540, y + (1 - p) * -18, 30, color, p)


def note(c, s, t, t0, y=1246, size=25, maxw=940, a=1.0):
    text(c, s, 540, y, size, GREY, 'M6', 'c', ap(t, t0, .4) * a * .95, maxw=maxw, lh=1.25)


def leader(c, x0, y0, x1, y1, color, p, a=1.0):
    """leader line from a label (x0, y0) to a part (x1, y1) with a dot on the part; p 0..1 draws it"""
    if p <= 0 or a <= 0.003: return
    xe, ye = lerp(x0, x1, e_out(p)), lerp(y0, y1, e_out(p))
    line(c, x0, y0, xe, ye, color, 4, a * .9)
    if p > .95: circle(c, x1, y1, 8, fill=color, a=a)


# ================================================================ S0 · HOOK  (titles are the compositor's boom pieces)
def s_hook(c, t, T):
    # phase 1: the electric car, plugged in. phase 2 ("Noi spunem..."): the powertrain becomes electrified and the car drives off the cable
    t_noi = T['noi']; t_ef = T['electrificat']
    m = e_io(ramp(t, t_noi + .05, 1.0))                 # 0 electric .. 1 hybrid
    cx, cy, cs = 78, 838, .924
    gy = cy + 368 * cs
    line(c, 40, gy + 2, 1040, gy + 2, LINE, 4, .9)
    roll = e_io(ramp(t, t_noi + .55, 1.1))
    off = (t * 620 * roll) % 120 if roll > 0 else 0
    for k in range(-1, 10):
        x0 = 40 + k * 120 - off
        xa, xb = max(40, x0), max(40, min(1040, x0 + 60))
        if xb > xa: line(c, xa, gy + 26, xb, gy + 26, LINE, 5, .75 * roll, 'butt')
    charge = 1 - ramp(t, t_noi, .45)
    car(c, cx, cy, cs, t, ev=1 - m, charge=charge * ap(t, .15, .5), roll=roll, show=ap(t, .1, .6))
    # phase 1 label
    a1 = win(t, T['viitorul'], t_noi + .2, .3, .3)
    if a1 > 0:
        bx, by = car_pt(cx, cy, cs, 473, 288)
        leader(c, 540, 1238, bx, by, CY, ramp(t, T['viitorul'], .35), a1)
        pill(c, 'DOAR BATERIE + PRIZĂ', 540, 1262, 32, CY, a1)
    # phase 2 labels
    a2 = ap(t, t_ef - .25, .35)
    if a2 > 0:
        ex, ey = car_pt(cx, cy, cs, 787, 162)
        px, py = car_pt(cx, cy, cs, 498, 242)
        leader(c, 812, 766, ex, ey, OR, ramp(t, t_ef - .25, .3), a2)
        pill(c, 'MOTOR TERMIC', 812, 742, 32, OR, a2)
        a3 = ap(t, t_ef - .05, .3)
        leader(c, 330, 766, px, py, CY, ramp(t, t_ef - .05, .3), a3)
        pill(c, 'BATERIE MICĂ', 330, 742, 32, CY, a3)
        pill(c, 'MERGE FĂRĂ PRIZĂ', 540, 1262, 32, Y, ap(t, t_ef + .15, .3))


# ================================================================ S1 · TOYOTA, the giant
def s_toyota(c, t, T):
    brand(c); kicker(c, t, 'CE CREDE TOYOTA?', T['toyota'] + .12)
    # the question first, big, on "ce crede"; the name takes its place when it is spoken
    qi = pop(t, T['ce'], .36); qo = ramp(t, T['toyota'] - .17, .16)
    if qi > 0 and qo < 1:
        text(c, 'CE CREDE', 540, 408 - 46 * e_io(qo), 150, WH, 'AN', a=clamp(qi * 1.6) * (1 - qo), scale=lerp(1.2, 1, clamp(qi)), track=5)
    p = pop(t, T['toyota'], .45)
    if p > 0:
        text(c, 'TOYOTA', 540, 408, 190, WH, 'AN', a=clamp(p * 1.6), scale=lerp(1.25, 1, clamp(p)), track=6, glow=(CY, 22, .35))
    text(c, 'CEL MAI MARE CONSTRUCTOR AUTO DIN LUME', 540, 530 + (1 - ap(t, T['gigantul'])) * 24, 35, Y, 'M8', a=ap(t, T['gigantul']), track=1.2)
    # the counter
    tc = T['industriei']
    a = ap(t, tc, .3)
    if a > 0:
        v = F['toyota_sales_2025_mil'] * e_out(ramp(t, tc, 1.0))
        text(c, [(num_ro(v, 1), {'color': WH, 'size': 168, 'font': 'AN'}), ('  MILIOANE', {'color': WH, 'size': 70, 'font': 'AN'})], 540, 686, 168, WH, 'AN', a=a)
        text(c, 'de vehicule vândute în 2025', 540, 796, 38, GREY, 'M7', a=ap(t, tc + .25))
        q = pop(t, T['auto'], .4)
        pill(c, f"LOCUL 1 ÎN LUME · AL {F['toyota_rank_years']}-LEA AN LA RÂND", 540, 876, 28, GRN, clamp(q * 1.5), scale=lerp(.8, 1, clamp(q)))
    # what Toyota actually sells: the stacked bar
    tb = T['si']
    a = ap(t, tb, .35)
    if a > 0:
        y0 = 950 + (1 - a) * 30
        text(c, 'DIN 100 DE MAȘINI TOYOTA VÂNDUTE', 540, y0, 32, WH, 'M8', a=a, track=1.5)
        bx, bw, by, bh = 90, 860, y0 + 40, 96
        rrect(c, bx, by, bw, bh, 20, fill=PANEL, a=a, stroke=LINE, sw=3)
        hy = F['hyb_share_2025'] / 100; bv = F['bev_share_2025'] / 100
        g1 = e_out(ramp(t, T['pariaza'] - .1, .7)); g2 = e_out(ramp(t, T['full'], .5))
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(bx + 4, by + 4, bw - 8, bh - 8), 16, 16), True)
        w1 = (bw - 8) * hy * g1
        rrect(c, bx + 4, by + 4, w1, bh - 8, 0, fill=Y, a=a)
        wr = (bw - 8) * (1 - hy - bv) * g1
        rrect(c, bx + 4 + w1, by + 4, wr, bh - 8, 0, fill='#3A4A5C', a=a)
        w2 = max(0.0, (bw - 8) * bv * g2)
        rrect(c, bx + bw - 4 - max(w2, 0), by + 4, max(w2, 0), bh - 8, 0, fill=CY, a=a)
        c.restore()
        a1 = ap(t, T['pariaza'] + .25, .3)
        text(c, f"{num_ro(F['hyb_share_2025'])} HIBRIDE", bx + 4 + (bw - 8) * hy / 2, by + bh / 2, 50, INK, 'AN', a=a1)
        text(c, 'benzină · diesel · plug-in', bx + 4 + (bw - 8) * (hy + (1 - hy - bv) / 2), by + bh / 2, 29, '#C4D0DC', 'M7', a=a1)
        # the electric slice is thin: it gets a call-out
        a2 = ap(t, T['full'] + .1, .3)
        if a2 > 0:
            ex = bx + bw - 4 - (bw - 8) * bv / 2
            line(c, ex, by + bh + 6, ex, by + bh + 40, CY, 4, a2)
            text(c, [('DOAR ', {'color': WH}), (f"{num_ro(F['bev_share_2025'], 1)} ELECTRICE", {'color': CY})], 944, by + bh + 70, 50, WH, 'AN', 'r', a2)
        note(c, '11,3 milioane: tot grupul, cu Lexus, Daihatsu și Hino\nProcentele: Toyota + Lexus, 2025 · sursa: Reuters', t, tb + .3, y=1247)


# ================================================================ S2 · Akio Toyoda: 30% / the enemy is carbon
def s_toyoda(c, t, T):
    brand(c); kicker(c, t, 'CE SPUNE TOYOTA', -1)
    # who
    q = pop(t, T['akio'], .42)
    text(c, 'AKIO TOYODA', 540, 368, 118, WH, 'AN', a=clamp(q * 1.6), scale=lerp(1.25, 1, clamp(q)), track=3)
    text(c, 'nepotul fondatorului Toyota', 540, 452 + (1 - ap(t, T['nepotul'])) * 16, 35, Y, 'M8', a=ap(t, T['nepotul']))
    # quote card
    a = ap(t, T['spus'] - .1, .35)
    if a > 0:
        y0 = 500 + (1 - a) * 24
        rrect(c, 70, y0, 940, 226, 28, fill=PANEL, a=a * .96, stroke=LINE, sw=3)
        rrect(c, 70, y0 + 24, 8, 178, 4, fill=Y, a=a)
        text(c, '„', 124, y0 + 54, 130, Y, 'AN', a=a)
        text(c, 'Oricât ar progresa electricele,\ncred că vor avea doar 30% din piață.”', 576, y0 + 98, 40, WH, 'M8', a=a, maxw=840, lh=1.26)
        text(c, 'ianuarie 2024', 576, y0 + 190, 27, GREY, 'M6', a=a)
    # ring: 30% at most
    t_e = T['electricele']; t_d = T['dusmanul']
    ar = win(t, t_e - .1, t_d + .05, .3, .3)
    if ar > 0:
        cx, cy, r = 540, 960, 168
        arc(c, cx, cy, r, -90, 360, '#2B3A4C', 58, ar)
        g = e_io(ramp(t, T['30'] - .45, .9))
        arc(c, cx, cy, r, -90, 360 * F['bev_cap'] / 100 * g, CY, 58, ar)
        g2 = e_io(ramp(t, T['din'], .8))
        arc(c, cx, cy, r, -90 + 360 * .30, 360 * .70 * g2, Y, 58, ar * .92)
        text(c, f"{round(F['bev_cap'] * g)}%", cx, cy - 18, 134, CY, 'AN', a=ar * ap(t, T['30'] - .45, .3))
        text(c, 'ELECTRICE', cx, cy + 66, 31, CY, 'M8', a=ar * ap(t, T['30'] - .2, .3), track=2)
        a3 = ar * ap(t, T['din'] + .2, .3)
        text(c, 'RESTUL DE 70%: HIBRIDE, HIDROGEN, MOTOARE TERMICE', 540, 1206, 30, Y, 'M8', a=a3, track=.3)
    # the enemy is carbon, not the engine
    ad = ap(t, t_d, .32)
    if ad > 0:
        text(c, 'DUȘMANUL ESTE', 540, 800 + (1 - ad) * 20, 84, WH, 'AN', a=ad, track=2)
        for k, (x0, colr) in enumerate([(70, RED), (560, GRN)]):
            tk = T['carbonul'] - .15 if k == 0 else T['nu2'] - .05
            q = pop(t, tk, .42); aq = clamp(q * 1.6)
            if aq <= 0: continue
            c.save(); c.translate(x0 + 225, 1050); c.scale(lerp(.86, 1, clamp(q)), lerp(.86, 1, clamp(q))); c.translate(-(x0 + 225), -1050)
            rrect(c, x0, 868, 450, 368, 30, fill=PANEL, a=aq * .96, stroke=colr, sw=5)
            if k == 0:
                cloud(c, x0 + 222, 992, 250, GREY, aq)
                text(c, 'CO₂', x0 + 225, 1002, 78, WH, 'M9', a=aq)
                cross(c, x0 + 225, 996, 270, RED, aq, ramp(t, T['carbonul'] + .25, .35), 18)
                text(c, 'CARBONUL', x0 + 225, 1176, 66, RED, 'AN', a=aq, track=2)
            else:
                engine(c, x0 + 95, 892, 260, 204, t, aq, rpm=1.2)
                check(c, x0 + 368, 912, 120, GRN, aq, ramp(t, T['motorul'] + .15, .35), 20)
                text(c, 'NU MOTORUL', x0 + 225, 1176, 66, GRN, 'AN', a=aq, track=2)
            c.restore()


# ================================================================ S3 · the 1 : 6 : 90 rule
def s_rule(c, t, T):
    brand(c); kicker(c, t, 'ARGUMENTUL TOYOTA', -1)
    t_r = T['regula']; t_n = T['169']; t_b = T['cu']
    # the three numbers: big while they are spoken, then they move up as a header of the drawing
    k = e_io(ramp(t, t_b - .15, .7))                     # 0 big centred .. 1 header
    sz = lerp(230, 104, k); yn = lerp(670, 392, k)
    xs = [lerp(250, 300, k), 540, lerp(830, 780, k)]
    cols = [CY, GRN, Y]; vals = ['1', '6', '90']; names = ['ELECTRICĂ', 'HIBRIDE PLUG-IN', 'HIBRIDE']
    tn = [t_n, t_n + .62, t_n + 1.22]
    qa = pop(t, T['argumentul'] + .05, .42)
    text(c, 'ARGUMENTUL LOR', 540, 372, 76, WH, 'AN', a=clamp(qa * 1.6) * (1 - k), scale=lerp(1.2, 1, clamp(qa)), track=3)
    text(c, 'REGULA', 540, 468, 64, GREY, 'AN', a=ap(t, t_r - .1, .3) * (1 - k), track=10)
    for i in range(3):
        q = pop(t, tn[i], .42)
        if q <= 0: continue
        text(c, vals[i], xs[i], yn, sz, cols[i], 'AN', a=clamp(q * 1.7), scale=lerp(1.5, 1, clamp(q)), glow=(cols[i], 18, .4 * (1 - k)))
        text(c, names[i], xs[i], yn + lerp(150, 0, k), 30, cols[i], 'M8', a=clamp(q * 1.7) * (1 - k) * ap(t, tn[i] + .15, .3), track=1)
    for i, xx in enumerate([(xs[0] + xs[1]) / 2 - lerp(0, 8, k), (xs[1] + xs[2]) / 2 - lerp(14, 6, k)]):
        text(c, ':', xx, yn - sz * .06, sz * .8, GREY, 'AN', a=ap(t, tn[i + 1] - .2, .25))
    if k <= 0: return
    # the drawing: the same raw materials as 1 / 6 / 90 batteries (equal total area)
    X0, BW, BH = 316, 624, 168
    rows = [(468, T['bateria'], CY, '1', 'ELECTRICĂ'), (704, T['6'], GRN, '6', 'PLUG-IN'), (940, T['90'], Y, '90', 'HIBRIDE')]
    for ri, (y0, t0, colr, big, name) in enumerate(rows):
        a = ap(t, t0 - .2, .35)
        if a <= 0: continue
        # left label
        text(c, big, 168, y0 + BH / 2 - 14, 132, colr, 'AN', a=a, scale=lerp(1.3, 1, clamp(pop(t, t0 - .2, .4))))
        text(c, name, 168, y0 + BH / 2 + 74, 28, colr, 'M8', a=a, track=1)
        if ri == 0:
            g = ap(t, t0 - .1, .5)
            battery(c, X0, y0, BW * g, BH, colr, 1.0, 10, a, 7, glow=.45 + .15 * pulse(t, .8))
        elif ri == 1:
            n = 6; gap = 14; w = (BW - gap * (n - 1)) / n
            for i in range(n):
                q = pop(t, t0 - .1 + i * .07, .35)
                if q <= 0: continue
                c.save(); c.translate(X0 + i * (w + gap) + w / 2, y0 + BH / 2); c.scale(clamp(q, 0, 1.2), clamp(q, 0, 1.2))
                battery(c, -w / 2, -BH / 2 + 8, w, BH - 8, colr, 1.0, 4, a, 5, glow=.3, horiz=False)
                c.restore()
        else:
            cols_n, rows_n = 15, 6; gx, gy = 7, 7
            w = (BW - gx * (cols_n - 1)) / cols_n; h = (BH + 18 - gy * (rows_n - 1)) / rows_n
            for j in range(rows_n):
                for i in range(cols_n):
                    idx = j * cols_n + i
                    q = e_out(ramp(t, t0 - .05 + idx * .0075, .22))
                    if q <= 0: continue
                    rrect(c, X0 + i * (w + gx), y0 - 6 + j * (h + gy), w, h, 5, fill=mix(colr, PANEL, .25), a=a * q)
                    rrect(c, X0 + i * (w + gx) + w, y0 - 6 + j * (h + gy) + h * .3, 3, h * .4, 1, fill=colr, a=a * q)
        # arrows between rows
        if ri > 0:
            pa = ramp(t, t0 - .45, .3)
            arrow(c, X0 + BW / 2 - 52, y0 - 52, X0 + BW / 2 - 52, y0 - 18, GREY, 6, a, 16, pa)
            text(c, 'SAU', X0 + BW / 2 + 10, y0 - 36, 30, WH, 'M8', a=a * pa, track=3)
    text(c, 'ACELEAȘI MATERII PRIME: LITIU, NICHEL, COBALT', 540, 1176, 30, WH, 'M8', a=ap(t, T['faci'], .35), track=.8)
    note(c, 'Calculul Toyota, pentru o electrică cu autonomie mare', t, T['faci'] + .2, y=1228, size=26)


# ================================================================ S4 · the new engines
def s_engines(c, t, T):
    brand(c); kicker(c, t, 'MOTOARELE NOI TOYOTA', -1)
    t2 = T['patru']                                           # second half: one engine, details
    k = e_io(ramp(t, t2 - .3, .6))
    a1 = 1 - k
    # ---- part 1: two engines, 1.5 and 2.0, then the hybrid recipe
    if a1 > 0.003:
        text(c, 'MOTOARE NOI PE BENZINĂ', 540, 334, 54, WH, 'AN', a=ap(t, T['motoare'] - .1, .3) * a1, track=2)
        for i, (x0, lab, t0, sub) in enumerate([(78, '1.5', T['15'], 'ASPIRAT SAU TURBO'), (582, '2.0', T['20'], 'TURBO')]):
            te_ = T['deaceea'] - .12 + i * .2             # the two engines come in with the scene, before they are named
            ae = ap(t, te_, .45) * a1
            engine(c, x0, 566 + (1 - ap(t, te_, .45)) * 40, 420, 300, t + i * .13, ae, rpm=1.25)
            q = pop(t, t0 - .05, .42)
            if q > 0:
                text(c, lab, x0 + 170, 458, 160, Y, 'AN', a=clamp(q * 1.6) * a1, scale=lerp(1.45, 1, clamp(q)), glow=(Y, 16, .35))
                text(c, 'LITRI', x0 + 170 + tw(lab, 160, 'AN') / 2 + 16, 500, 36, WH, 'M8', 'l', ap(t, t0 + .15, .3) * a1, track=2)
                pill(c, sub, x0 + 210, 908, 26, GREY, ap(t, t0 + .3, .3) * a1, tcol=WH)
        # the recipe: engine + electric motor + battery = hybrid
        tg = T['gandite']
        ag = ap(t, tg - .1, .35) * a1
        if ag > 0:
            y0 = 966
            rrect(c, 60, y0, 908, 250, 30, fill=PANEL, a=ag * .96, stroke=GRN, sw=4)
            text(c, 'GÂNDITE DIN START PENTRU HIBRID', 514, y0 + 42, 34, GRN, 'M8', a=ag, track=1.5)
            parts = [(T['gandite'], 190), (T['din2'], 440), (T['start'], 690)]
            for j, (tj, xx) in enumerate(parts):
                q = pop(t, tj, .4); aq = clamp(q * 1.6) * a1
                if aq <= 0: continue
                c.save(); c.translate(xx, y0 + 140); c.scale(lerp(.7, 1, clamp(q)), lerp(.7, 1, clamp(q)))
                if j == 0: engine(c, -92, -58, 184, 116, t, aq, rpm=1.25, simple=True)
                elif j == 1: emotor(c, 0, 0, 56, t, aq, CY, .8)
                else: battery(c, -88, -44, 176, 88, CY, 1.0, 4, aq, 6, glow=.4)
                c.restore()
                text(c, ['MOTOR TERMIC', 'MOTOR ELECTRIC', 'BATERIE MICĂ'][j], xx, y0 + 222, 24, WH, 'M8', a=aq, track=.5)
                if j < 2: text(c, '+', xx + 126, y0 + 136, 70, WH, 'AN', a=aq)
            q = pop(t, T['hibrid'], .4)
            text(c, '=', 818, y0 + 132, 70, WH, 'AN', a=clamp(q * 1.6) * a1)
            bolt(c, 894, y0 + 128, 92, Y, clamp(q * 1.6) * a1)
            text(c, 'HIBRID', 894, y0 + 222, 24, Y, 'M9', a=clamp(q * 1.6) * a1, track=.5)
    if k <= 0.003: return
    # ---- part 2: four cylinders, with or without turbo, smaller and lower, +15%
    a2 = k
    EX, EW, EH0 = 96, 610, 470
    sh = e_io(ramp(t, T['mici'] - .05, .9))                  # the engine gets 10% lower
    EH = EH0 * (1 - .10 * sh); EB = 920                       # bottom edge stays, the top comes down
    EY = EB - EH
    hl = win(t, T['patru'], T['cu'] + .2, .3, .4)
    if sh > 0.02: engine(c, EX - 6, EB - EH0 - 6, EW + 12, EH0 + 6, t, a2 * ap(t, T['mici'], .3) * .9, ghost=True)
    engine(c, EX, EY, EW, EH, t, a2, rpm=1.25, hl=hl, label_n=ap(t, T['patru'], .3))
    pill(c, '4 CILINDRI ÎN LINIE', EX + EW / 2, 380, 30, Y, a2 * ap(t, T['patru'] + .1, .3))
    # turbo, ducted to the head
    tt = T['turbo']; q = pop(t, tt - .25, .45)
    if q > 0:
        aq = clamp(q * 1.6) * a2
        line(c, 716, EY + EH * .2, 812, EY + EH * .2, METAL, 16, aq, 'butt')
        c.save(); c.translate(880, 640); c.scale(lerp(.6, 1, clamp(q)), lerp(.6, 1, clamp(q)))
        turbo(c, 0, 0, 92, t, aq, Y, 2.2)
        c.restore()
        text(c, 'CU SAU FĂRĂ', 880, 792, 26, WH, 'M8', a=aq, track=1)
        text(c, 'TURBO', 880, 838, 56, Y, 'AN', a=aq, track=2)
    # smaller and lower: dimension arrows + chips
    am = ap(t, T['mici'] + .25, .35) * a2
    if am > 0:
        x = 58
        line(c, x, EB - EH0, x, EB, GREY, 3, am * .6, dash=(8, 8))
        arrow(c, x, EB - EH0 + 4, x, EY - 2, RED, 6, am, 16, sh)
        pill(c, f"−{abs(F['eng15_h'])}% ÎNĂLȚIME", 262, 962, 28, RED, am, tcol=WH)
        pill(c, f"−{abs(F['eng15_vol'])}% VOLUM", 560, 962, 28, RED, ap(t, T['joase'], .3) * a2, tcol=WH)
        text(c, '1.5 nou, față de actualul 1.5 în 3 cilindri', 410, 1014, 25, GREY, 'M6', a=ap(t, T['joase'] + .2, .3) * a2)
    # the new hybrid system: the same petrol, 15% further
    te = T['iar']
    ae = ap(t, te, .35) * a2
    if ae > 0:
        y0 = 1052
        rrect(c, 60, y0, 908, 200, 28, fill=PANEL, a=ae * .97, stroke=GRN, sw=4)
        text(c, 'NOUL SISTEM HIBRID · CU ACEEAȘI BENZINĂ', 84, y0 + 34, 25, WH, 'M8', 'l', ae, track=.6)
        bx, bmax = 84, 540
        g1 = e_out(ramp(t, T['sistem'], .6)); g2 = e_out(ramp(t, T['consum'], .9))
        rrect(c, bx, y0 + 62, bmax / 1.15 * g1, 44, 12, fill='#4A5B6E', a=ae)
        text(c, 'AZI', bx + 16, y0 + 84, 26, WH, 'M8', 'l', ae * g1)
        rrect(c, bx, y0 + 122, bmax / 1.15 * g1 + (bmax - bmax / 1.15) * g2, 44, 12, fill=GRN, a=ae)
        text(c, 'NOUL 1.5 HIBRID', bx + 16, y0 + 144, 26, INK, 'M9', 'l', ae * g1)
        q = pop(t, T['15p'] - .1, .42)
        text(c, f"+{F['hyb_new_eff']}%", 806, y0 + 98, 104, GRN, 'AN', a=clamp(q * 1.6) * a2, scale=lerp(1.4, 1, clamp(q)), glow=(GRN, 16, .35))
        text(c, 'DRUM', 806, y0 + 166, 28, WH, 'M8', a=clamp(q * 1.6) * a2, track=3)


# ================================================================ S5 · the money: list price
def s_price(c, t, T):
    brand(c)
    t_a = T['acum']; t_m = T['aceeasi']
    k = e_io(ramp(t, t_m - .3, .5))                          # big title -> the comparison
    q = pop(t, t_a, .45)
    if q > 0 and k < 1:
        text(c, 'ACUM, BANII', 540, 640, 170, WH, 'AN', a=clamp(q * 1.6) * (1 - k), scale=lerp(1.3, 1, clamp(q)) * lerp(1, .8, k), track=3)
        for i, (dx, dy, r) in enumerate([(-330, 170, 58), (0, 210, 70), (330, 170, 58)]):
            qq = pop(t, T['banii'] - .1 + i * .09, .4)
            euro_coin(c, 540 + dx, 640 + dy + (1 - clamp(qq)) * -80, r * clamp(qq, 0, 1.15), clamp(qq * 1.5) * (1 - k))
    kicker(c, t, 'PREȚUL DE CUMPĂRARE', t_m - .15)
    if k <= 0.003: return
    base = 1140; scale_px = 440 / F['price_bev']; bw = 230
    cols = [(292, 'HIBRID', Y, F['price_hev'], T['33000'], 0.0, 'Toyota C-HR 1.8 Hybrid', T['aceeasi']),
            (756, 'ELECTRIC', CY, F['price_bev'], T['38500'], 1.0, 'Toyota C-HR+ · 57,7 kWh', T['aceeasi2'])]
    h1 = F['price_hev'] * scale_px; h2 = F['price_bev'] * scale_px
    td = T['38500'] + .8
    qd = pop(t, td, .42)
    for (cx, lab, colr, price, tp, ev, model, t0) in cols:
        a = ap(t, t0 - .05, .35) * k
        if a <= 0: continue
        text(c, lab, cx, 366 + (1 - ap(t, t0 - .05, .35)) * 18, 76, colr, 'AN', a=a, track=2)
        car(c, cx - 175, 404, .35, t, ev=ev, a=a, roll=0)
        text(c, model, cx, 574, 29, WH, 'M7', a=a)
        g = e_out(ramp(t, tp - .55, 1.0)); h = price * scale_px * g
        rrect(c, cx - bw / 2, base - max(h, 2), bw, max(h, 2), 18, a=a, grad=(colr, mix(colr, '#000000', .45), 'v'))
        if ev and qd > 0:                                     # the part of the electric bar above the hybrid's price
            c.save(); c.clipRect(skia.Rect.MakeLTRB(cx - bw / 2 - 2, base - h2 - 2, cx + bw / 2 + 2, base - h1))
            rrect(c, cx - bw / 2, base - h2, bw, h2, 18, fill=RED, a=clamp(qd) * k)
            c.restore()
        text(c, num_ro(price * g) + ' €', cx, base - h - 42, 68, WH, 'AN', a=ap(t, tp - .45, .3) * k)
    line(c, 80, base + 2, 968, base + 2, LINE, 4, k)
    if qd > 0:
        aq = clamp(qd * 1.5) * k
        line(c, 292 + bw / 2 + 6, base - h1, 756 + bw / 2, base - h1, WH, 3, aq * .8, dash=(10, 8))
        pill(c, f"+{num_ro(D['price_diff'])} €", 524, base - h1 + 58, 35, RED, aq, tcol=WH, scale=lerp(.7, 1, clamp(qd)), padx=18, track=1.5)
        text(c, 'ÎN PLUS', 524, base - h1 + 118, 26, WH, 'M8', a=aq, track=2)
    note(c, 'Prețuri de listă cu TVA, Toyota România, decembrie 2026.\nFără Rabla și fără reduceri.', t, t_m + .4, y=1212, size=25, maxw=940)


# ================================================================ S6 · the money: cost per 100 km
def s_cost(c, t, T):
    brand(c); kicker(c, t, 'COSTUL LA DRUM', -1)
    a = ap(t, T['la'], .35)
    text(c, 'CÂT COSTĂ 100 KM', 540, 376 + (1 - a) * 20, 94, WH, 'AN', a=a, track=2)
    rows = [(484, 'HIBRID', 'benzină', OR, D['cost_hev'], T['hibridul'], T['42'], 'drop'),
            (712, 'ELECTRIC', 'încărcat acasă', GRN, D['cost_bev_home'], T['electrica'], T['21'], 'house'),
            (940, 'ELECTRIC', 'la stația rapidă', CY, D['cost_bev_dc'], T['35'] - .35, T['35'], 'fast')]
    px = 560 / 42.0
    for (y0, lab, sub, colr, val, t0, tv, ic) in rows:
        a = ap(t, t0 - .08, .35)
        if a <= 0: continue
        xo = (1 - a) * -40
        rrect(c, 60 + xo, y0, 908, 200, 28, fill=PANEL, a=a * .96, stroke=LINE, sw=3)
        ix, iy = 138 + xo, y0 + 100
        circle(c, ix, iy, 58, fill='#0C121A', a=a, stroke=colr, sw=5)
        if ic == 'drop': drop(c, ix, iy, 64, colr, a)
        elif ic == 'house':
            house(c, ix - 4, iy + 26, 66, colr, a); bolt(c, ix + 30, iy - 24, 34, Y, a)
        else:
            bolt(c, ix - 12, iy, 64, colr, a); bolt(c, ix + 16, iy, 64, colr, a)
        text(c, [(lab, {'color': colr, 'font': 'AN', 'size': 50}), ('  ' + sub, {'color': WH, 'font': 'M7', 'size': 30})], 222 + xo, y0 + 50, 50, WH, 'AN', 'l', a)
        g = e_out(ramp(t, tv - .4, .85))
        bw = val * px * g
        rrect(c, 222 + xo, y0 + 96, max(bw, 2), 64, 16, a=a, grad=(mix(colr, '#000000', .35), colr, 'h'))
        av = ap(t, tv - .3, .28)
        text(c, [(f'{round(val * g)}', {'font': 'AN', 'size': 96, 'color': WH}), (' lei', {'font': 'M8', 'size': 36, 'color': WH})], 222 + xo + bw + 18, y0 + 124, 96, WH, 'AN', 'l', av)
    note(c, 'Consum oficial WLTP: 4,7 litri și 13,4 kWh la 100 km · benzină 8,95 lei/litru\ncurent acasă ≈ 1,60 lei/kWh · la stația rapidă ≈ 2,60 lei/kWh', t, T['la'] + .5, y=1232, size=24, maxw=960)


# ================================================================ S7 · payback
def s_payback(c, t, T):
    brand(c); kicker(c, t, 'ÎN CÂȚI ANI ÎȚI SCOȚI BANII', -1)
    a = ap(t, T['diferenta'], .35)
    text(c, 'ELECTRICA COSTĂ ÎN PLUS', 540, 346, 34, WH, 'M8', a=a, track=1.5)
    q = pop(t, T['pret'] - .1, .42)
    text(c, f"+{num_ro(D['price_diff'])} €", 540, 432, 126, RED, 'AN', a=clamp(q * 1.6), scale=lerp(1.35, 1, clamp(q)))
    # timeline: the saving fills year after year
    ts = T['scoti']
    at = ap(t, ts - .1, .35)
    if at > 0:
        x0, x1, y0 = 96, 944, 640
        yrs = 10; seg = (x1 - x0) / yrs
        pb = D['payback_home']
        g = e_io(ramp(t, ts + .05, 1.35)) * pb                 # years elapsed in the drawing
        rrect(c, x0, y0, x1 - x0, 56, 16, fill=PANEL, a=at, stroke=LINE, sw=3)
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0 + 3, y0 + 3, x1 - x0 - 6, 50), 13, 13), True)
        rrect(c, x0, y0, seg * g, 56, 0, a=at, grad=(mix(GRN, '#000000', .4), GRN, 'h'))
        c.restore()
        for i in range(yrs + 1):
            xx = x0 + i * seg
            line(c, xx, y0 + 62, xx, y0 + 78, GREY, 3, at * .8, 'butt')
            if i in (0, 2, 4, 6, 8, 10): text(c, str(i), xx, y0 + 102, 26, GREY, 'M7', a=at)
        text(c, 'ANI', x1 + 4, y0 + 138, 24, GREY, 'M7', 'r', at)
        text(c, [('economie: ', {'color': GREY}), (f"{num_ro(min(g, pb) * D['save_home_eur'])} €", {'color': GRN, 'font': 'M9'})], x0, y0 - 36, 32, WH, 'M7', 'l', at)
        text(c, f"≈ {num_ro(D['save_home_eur'])} € pe an, la {num_ro(F['km_year'])} km", x1, y0 - 36, 26, GREY, 'M6', 'r', at)
    q = pop(t, T['10'] - .08, .45)
    if q > 0:
        text(c, [('≈ 10', {'color': Y, 'size': 190}), (' ANI', {'color': WH, 'size': 110})], 540, 870, 190, Y, 'AN', a=clamp(q * 1.6), scale=lerp(1.4, 1, clamp(q)), glow=(Y, 18, .35))
    # ...and only if you can charge at home
    td = T['si']
    ad = ap(t, td, .35)
    if ad > 0:
        y0 = 1000 + (1 - ad) * 24
        for k, (x0, colr) in enumerate([(60, GRN), (524, RED)]):
            tk = td if k == 0 else T['incarci'] - .2
            aq = ap(t, tk, .32)
            if aq <= 0: continue
            rrect(c, x0, y0, 444, 226, 26, fill=PANEL, a=aq * .96, stroke=colr, sw=4)
            if k == 0:
                house(c, x0 + 88, y0 + 146, 112, GRN, aq); bolt(c, x0 + 140, y0 + 64, 44, Y, aq)
                text(c, 'ÎNCARCI ACASĂ', x0 + 298, y0 + 70, 40, GRN, 'AN', a=aq, track=1)
                text(c, '≈ 10 ani', x0 + 298, y0 + 138, 54, WH, 'AN', a=aq)
            else:
                flats(c, x0 + 82, y0 + 186, 128, GREY, aq, 1)
                text(c, 'DOAR STAȚII RAPIDE', x0 + 290, y0 + 70, 34, RED, 'AN', a=aq, track=.5)
                text(c, 'peste 20 de ani', x0 + 290, y0 + 138, 42, WH, 'AN', a=aq)


# ================================================================ S8 · why Toyota goes hybrid
def s_why(c, t, T):
    brand(c); kicker(c, t, 'DE CE MERGE TOYOTA PE HIBRID', -1)
    cards = [(332, T['costa'], GRN, 'COSTĂ MAI PUȚIN', f"cu {num_ro(D['price_diff'])} € mai ieftin la cumpărare", 'coin'),
             (634, T['nu'], Y, 'NU DEPINDE DE PRIZĂ', 'se încarcă singur, din mers', 'plug'),
             (936, T['are'], CY, 'BATERIE DE 70 DE ORI MAI MICĂ', 'mai puține materii prime, mai puțină greutate', 'batt')]
    for i, (y0, t0, colr, title, sub, ic) in enumerate(cards):
        # the three empty cards come first ("De asta merge Toyota pe hibrid:"), each fills in on its own words
        a0 = ap(t, T['deasta'] - .2 + i * .18, .35)
        if a0 <= 0: continue
        q = pop(t, t0 - .1, .42); a = clamp(q * 1.6)
        yy = y0 + (1 - a0) * 30
        rrect(c, 60, yy, 908, 274, 30, fill=PANEL, a=a0 * .96, stroke=mix(LINE, colr, a), sw=lerp(3, 5, a))
        circle(c, 132, yy + 72, 42, fill=mix('#243447', colr, a), a=a0)
        text(c, str(i + 1), 132, yy + 72, 58, mix(GREY, INK, a), 'AN', a=a0, scale=lerp(1, 1.18, max(0.0, q - 1) * 4 if q > 1 else 0))
        if a <= 0: continue
        text(c, title, 198, yy + 72, 52 if i < 2 else 44, colr, 'AN', 'l', a, track=1)
        text(c, sub, 198, yy + 136, 29 if i == 2 else 31, WH, 'M7', 'l', ap(t, t0 + .2, .3))
        if ic == 'coin':
            for j in range(3): euro_coin(c, 792 + j * 46, yy + 84 - j * 8, 34, ap(t, t0 + .1 + j * .08, .3))
            check(c, 230, yy + 208, 60, GRN, a, ramp(t, t0 + .3, .3), 12)
            text(c, 'hibrid 32.993 €  ·  electric 38.553 €', 282, yy + 210, 28, GREY, 'M6', 'l', ap(t, t0 + .35, .3))
        elif ic == 'plug':
            plug(c, 846, yy + 78, 80, GREY, a)
            cross(c, 848, yy + 78, 116, RED, a, ramp(t, T['priza'], .3), 12)
            check(c, 230, yy + 208, 60, GRN, a, ramp(t, T['priza'] + .15, .3), 12)
            text(c, 'alimentezi oriunde, ca pe benzină', 282, yy + 210, 28, GREY, 'M6', 'l', ap(t, T['priza'] + .2, .3))
        else:
            g = e_out(ramp(t, T['70'] - .25, .7))
            bw, bh = 470, 78                                      # the two batteries to scale by capacity (area): 57.7 vs 0.8 kWh
            battery(c, 198, yy + 174, bw * g, bh, CY, 1.0, 0, a, 5, glow=.35)
            text(c, f"ELECTRIC · {num_ro(F['batt_bev'], 1)} kWh", 198 + bw / 2, yy + 174 + bh / 2, 36, INK, 'AN', a=a * ramp(t, T['70'] + .1, .3), track=1.5)
            sw_ = math.sqrt(bw * bh / D['batt_ratio']); sx = 806
            battery(c, sx, yy + 174 + bh - sw_ * .62, sw_ * 1.6, sw_ * .62, Y, 1.0, 0, a, 3, glow=.6)
            text(c, f"HIBRID · {num_ro(F['batt_hev'], 1)} kWh", sx + sw_ * .8, yy + 174 + bh - sw_ * .62 - 30, 28, Y, 'AN', a=a, track=1)


# ================================================================ S9 · the close
def s_close(c, t, T):
    brand(c); kicker(c, t, 'CONCLUZIA', -1)
    # "Electrica are locul ei."
    a = ap(t, T['electrica'], .35)
    if a > 0:
        car(c, 296, 306 + (1 - a) * 20, .47, t, ev=1.0, a=a, roll=0)
        circle(c, 806, 392, 50, fill=PANEL, a=a * ap(t, T['locul'] - .1, .3), stroke=GRN, sw=5)
        check(c, 806, 392, 58, GRN, a, ramp(t, T['locul'], .35), 12)
        text(c, 'ELECTRICA ARE LOCUL EI', 540, 546, 58, WH, 'AN', a=ap(t, T['are'] - .1, .3), track=2)
    # "Dar viitorul nu este doar electric."  -> the four paths
    td = T['dar']
    ad = ap(t, td, .35)
    if ad > 0:
        text(c, 'MAI MULTE DRUMURI, ACELAȘI SCOP: MAI PUȚIN CO₂', 540, 644, 29, GREY, 'M8', a=ad, track=.6)
        tiles = [('HIBRID', Y, T['viitorul']), ('PLUG-IN', GRN, T['nu']), ('ELECTRIC', CY, T['doar']), ('HIDROGEN', WH, T['electric'] - .25)]
        tw_, gap = 214, 17; x0 = (W - (4 * tw_ + 3 * gap)) / 2
        for i, (lab, colr, t0) in enumerate(tiles):
            q = pop(t, t0 - .08, .42); aq = clamp(q * 1.6)
            if aq <= 0: continue
            xx = x0 + i * (tw_ + gap); yy = 690 + (1 - clamp(q)) * 40
            rrect(c, xx, yy, tw_, 236, 24, fill=PANEL, a=aq * .97, stroke=colr, sw=5)
            cx, cy = xx + tw_ / 2, yy + 94
            if i == 0:
                engine(c, cx - 88, cy - 44, 112, 82, t, aq, rpm=1.25, simple=True); battery(c, cx + 34, cy + 2, 54, 32, CY, 1.0, 0, aq, 3)
            elif i == 1:
                engine(c, cx - 90, cy - 44, 96, 72, t, aq, rpm=1.25, simple=True); battery(c, cx + 14, cy - 40, 74, 42, GRN, 1.0, 2, aq, 3)
                plug(c, cx + 40, cy + 40, 40, GRN, aq, cable=False)
            elif i == 2:
                battery(c, cx - 78, cy - 38, 150, 76, CY, 1.0, 5, aq, 5, glow=.35)
            else:
                circle(c, cx, cy, 54, fill='#0C121A', a=aq, stroke=WH, sw=5)
                text(c, 'H₂', cx, cy - 2, 58, WH, 'M9', a=aq)
            text(c, lab, cx, yy + 194, 42, colr, 'AN', a=aq, track=1.5)
    # "Este electrificat."  ELECTRIC -> ELECTRIFICAT
    te = T['electric']; tf = T['electrificat']
    a1 = ap(t, te - .05, .3)
    if a1 > 0:
        k = e_io(ramp(t, tf - .12, .5))
        size = 156; yy = 1104
        w_full = tw('ELECTRIFICAT', size, 'AN', 3); w_el = tw('ELECTRIC', size, 'AN', 3)
        x_l = lerp(540 - w_el / 2, 540 - w_full / 2, k)       # ELECTRIC centred, then the whole new word centred
        if k < 1: text(c, 'ELECTRIC', x_l, yy, size, WH, 'AN', 'l', a1 * (1 - k), track=3)
        if k > 0: text(c, [('ELECTR', {'color': WH}), ('IFICAT', {'color': Y})], x_l, yy, size, WH, 'AN', 'l', a1 * k, track=3, glow=(Y, 22, .45 * k))
        text(c, 'VIITORUL ESTE', 540, yy - 112, 40, WH, 'M8', a=a1, track=4)
        q = ramp(t, tf + .35, .45)
        if q > 0: rrect(c, 540 - w_full / 2 * e_out(q), yy + 96, w_full * e_out(q), 10, 5, fill=Y, a=1)


# ================================================================ timeline
def anchors():
    """every moment used by the scenes, taken from the voice (vo/cues.json)"""
    T = {}
    T['hook'] = dict(viitorul=Wd(0, 'viitorul'), electric=Wd(0, 'electric.'), noi=Wd(0, 'Noi'), electrificat=Wd(0, 'electrificat.'))
    T['toyota'] = dict(hai=Wd(1, 'Hai'), ce=Wd(1, 'ce'), toyota=Wd(1, 'Toyota,'), gigantul=Wd(1, 'gigantul'), industriei=Wd(1, 'industriei'), auto=Wd(1, 'auto,'), si=Wd(1, 'și'),
                       pariaza=Wd(1, 'pariază'), full=Wd(1, 'full'))
    T['toyoda'] = dict(akio=Wd(2, 'Akio'), nepotul=Wd(2, 'nepotul'), spus=Wd(2, 'spus-o'), electricele=Wd(2, 'electricele'), **{'30': Wd(2, '30%')}, din=Wd(2, 'din'), dusmanul=Wd(2, 'Dușmanul'),
                       carbonul=Wd(2, 'carbonul,'), nu2=Wd(2, 'nu', 1), motorul=Wd(2, 'motorul.'))
    T['rule'] = dict(argumentul=Wd(3, 'Argumentul'), regula=Wd(3, 'regula'), **{'169': Wd(3, '1:6:90.')}, cu=Wd(4, 'Cu'), bateria=Wd(4, 'bateria'), faci=Wd(4, 'faci'),
                     **{'6': Wd(4, '6'), '90': Wd(4, '90')})
    T['engines'] = dict(deaceea=Wd(5, 'De'), toyota=Wd(5, 'Toyota'), motoare=Wd(5, 'motoare'), **{'15': Wd(5, '1.5'), '20': Wd(5, '2.0,')}, gandite=Wd(5, 'gândite'), din2=Wd(5, 'din'), start=Wd(5, 'start'),
                        hibrid=Wd(5, 'hibrid.'), patru=Wd(6, 'Patru'), cu=Wd(6, 'cu'), turbo=Wd(6, 'turbo,'), mici=Wd(6, 'mici'), joase=Wd(6, 'joase.'), iar=Wd(6, 'Iar'),
                        sistem=Wd(6, 'sistem'), consum=Wd(6, 'consum'), **{'15p': Wd(6, '15%.')})
    T['price'] = dict(acum=Wd(7, 'Acum,'), banii=Wd(7, 'banii.'), aceeasi=Wd(7, 'Aceeași'), aceeasi2=Wd(7, 'aceeași', 1), marca=Wd(7, 'marcă,'), clasa=Wd(7, 'clasă:'), **{'33000': Wd(7, '33.000'), '38500': Wd(7, '38.500.')})
    T['cost'] = dict(la=Wd(8, 'La'), hibridul=Wd(8, 'hibridul'), electrica=Wd(8, 'Electrica:'), **{'42': Wd(8, '42'), '21': Wd(8, '21'), '35': Wd(8, '35')})
    T['payback'] = dict(diferenta=Wd(9, 'Diferența'), pret=Wd(9, 'preț'), scoti=Wd(9, 'scoți'), **{'10': Wd(9, '10')}, si=Wd(9, 'Și'), incarci=Wd(9, 'încarci'))
    T['why'] = dict(deasta=Wd(10, 'De'), costa=Wd(10, 'costă'), nu=Wd(10, 'nu'), priza=Wd(10, 'priză'), are=Wd(10, 'are'), **{'70': Wd(10, '70')})
    T['close'] = dict(electrica=Wd(11, 'Electrica'), are=Wd(11, 'are'), locul=Wd(11, 'locul'), dar=Wd(11, 'Dar'), viitorul=Wd(11, 'viitorul'), nu=Wd(11, 'nu'), doar=Wd(11, 'doar'),
                      electric=Wd(11, 'electric.'), electrificat=Wd(11, 'electrificat.'))
    return T


def scene_table():
    """(name, draw, t_in, t_out): the cut between two scenes falls in the pause between two voice lines"""
    mid = lambda i: (L1(i) + L0(i + 1)) / 2
    cuts = [0.0, Wd(1, 'ce') - .06, mid(1), mid(2), mid(4), mid(6), mid(7), mid(8), mid(9), mid(10), END() + .6]
    names = ['hook', 'toyota', 'toyoda', 'rule', 'engines', 'price', 'cost', 'payback', 'why', 'close']
    fns = [s_hook, s_toyota, s_toyoda, s_rule, s_engines, s_price, s_cost, s_payback, s_why, s_close]
    return [(names[i], fns[i], cuts[i], cuts[i + 1]) for i in range(len(names))]


_T = None; _S = None


def draw_frame(c, t):
    global _T, _S
    if _T is None: _T = anchors(); _S = scene_table()
    background(c, t)
    X = .16                                               # half of the cross-fade between scenes
    for name, fn, t0, t1 in _S:
        if t < t0 - X or t > t1 + X: continue
        a = min(ramp(t, t0 - X, 2 * X) if t0 > 0 else 1.0, 1 - ramp(t, t1 - X, 2 * X))
        if not layer(c, a): continue
        fn(c, t, _T[name])
        c.restore()
