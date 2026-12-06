# -*- coding: utf-8 -*-
"""Traseul aerului și al gazelor, desenat schematic (DESEN SCHEMATIC), pentru filmele 1, 2, 8, 9, 10:
filtru de aer -> debitmetru -> compresor -> intercooler -> galeria de admisie -> motor -> galeria de evacuare -> turbină -> filtru de particule;
ramura EGR, capsula de vacuum. Plus geometria variabilă desenată (paletele) și planșele turbinei (tb_ext, tb_core, tb_corew, tb_act)."""
from flk import *

AIR = (120, 200, 255); GASC = (255, 150, 60); EGRC = (200, 120, 255); SOOTC = (60, 54, 48)
N = dict(fil=(0.08, 0.18), deb=(0.24, 0.18), com=(0.42, 0.18), ic=(0.63, 0.18), adm=(0.84, 0.30), mot=(0.84, 0.46), evg=(0.84, 0.64), tur=(0.42, 0.74), dpf=(0.22, 0.74),
         out=(0.05, 0.74), egr=(0.70, 0.46), cap=(0.52, 0.58), ax=(0.42, 0.46), map=(0.93, 0.24))
NUM = {1: 'fil', 2: 'ic', 3: 'cap', 4: 'tur', 5: 'egr', 6: 'evg', 7: 'dpf', 8: 'map', 9: 'ax'}
NAME = dict(fil='FILTRU|DE AER', deb='DEBIT-|METRU', com='COMPRESOR', ic='INTERCOOLER', mot='MOTOR', tur='TURBINĂ', dpf='FILTRU DE|PARTICULE', egr='EGR', cap='ACTUATOR', map='SENZOR DE|PRESIUNE')


def traseu(c, r, t, a=1.0, hl=(), nums=(), ok=(), dim=(), air=1.0, boost=1.0, gas=1.0, egr=0.0, leak=0.0, clog=0.0, dpfclog=0.0, exleak=0.0, names=True, speed=1.0, bad=()):
    """hl / nums / ok / bad = locurile (1..9) evidențiate / numerotate / bifate / marcate cu roșu; air, boost, gas = cât curge (0..1+);
    egr = cât de deschis este EGR-ul; leak = scăpare pe partea de presiune; exleak = scăpare la galeria de evacuare."""
    if a <= 0: return {}
    x, y, w, h = r; P = lambda k: (x + N[k][0] * w, y + N[k][1] * h); s = w / 1180.0; fs = 19 * max(0.75, min(1.2, s))
    def blk(k, bw, bh, colr=LINE, fill=(18, 23, 31)):
        p = P(k); al = a * (0.3 if k in dim else 1.0); bw *= s; bh *= s
        rrect(c, p[0] - bw / 2, p[1] - bh / 2, bw, bh, 10, fill, 0.96 * al); rrect(c, p[0] - bw / 2, p[1] - bh / 2, bw, bh, 10, colr, al, 2.5)
        if names and k in NAME:
            L = NAME[k].split('|')
            for i, l in enumerate(L): text(c, l, p[0], p[1] + fs * 0.36 + (i - (len(L) - 1) / 2) * fs * 1.15, 'b', fs, WHITE, al, 'c', shadow=False)
    fil, deb, com, ic, adm, mot, evg, tur, dpf, out, eg, cap, ax = [P(k) for k in ('fil', 'deb', 'com', 'ic', 'adm', 'mot', 'evg', 'tur', 'dpf', 'out', 'egr', 'cap', 'ax')]
    A1 = [(x + 0.0 * w, fil[1]), fil, deb, com]; A2 = [com, ic, (adm[0], ic[1]), (adm[0], mot[1] - 0.11 * h)]
    G1 = [(mot[0], mot[1] + 0.11 * h), (evg[0], tur[1]), tur]; G2 = [tur, dpf, out]; E = [(eg[0], tur[1]), eg, (eg[0], ic[1])]
    for pts, colr in ((A1, AIR), (A2, AIR), (G1, GASC), (G2, GASC), (E, EGRC)):
        for i in range(len(pts) - 1): c.drawLine(*pts[i], *pts[i + 1], paint((40, 48, 60), a, 16 * s)); c.drawLine(*pts[i], *pts[i + 1], paint(colr, 0.16 * a, 10 * s))
    c.drawLine(com[0], com[1], tur[0], tur[1], paint((150, 160, 175), a, 7 * s))                                # axul turbinei
    k1 = air * (1 - 0.7 * clog); stream(c, A1, t, n=int(14 * k1) + 1, speed=170 * speed * (0.3 + 0.7 * k1), color=AIR, w=4.5 * s, jit=3, a=a, seed=1, sm=False)
    k2 = boost * (1 - 0.7 * clog) * (1 - 0.5 * leak); stream(c, A2, t, n=int(26 * k2) + 1, speed=230 * speed * (0.3 + 0.7 * k2), color=AIR, w=5.5 * s, jit=3, a=a, seed=2, sm=False)
    k3 = gas * (1 - 0.5 * exleak) * (1 - 0.5 * egr) * (1 - 0.6 * dpfclog); stream(c, G1, t, n=int(22 * k3) + 1, speed=220 * speed * (0.3 + 0.7 * k3), color=GASC, w=5.5 * s, jit=3, a=a, seed=3, sm=False)
    stream(c, G2, t, n=int(14 * gas * (1 - 0.7 * dpfclog)) + 1, speed=150 * speed * (1 - 0.6 * dpfclog), color=GASC, w=4.5 * s, jit=3, a=a, seed=4, sm=False)
    if egr > 0: stream(c, E, t, n=int(12 * egr) + 1, speed=160 * speed, color=EGRC, w=4.5 * s, jit=3, a=a, seed=5, sm=False)
    if leak > 0:
        q = ((com[0] + ic[0]) / 2 + 0.02 * w, ic[1]); stream(c, [q, (q[0] + 30 * s, q[1] - 70 * s), (q[0] + 90 * s, q[1] - 120 * s)], t, n=int(10 * leak) + 1, speed=200, color=AIR, w=5 * s, jit=12, a=a, seed=6, sm=True)
        cross(c, q, 16 * s, a * leak, RED, 6 * s)
    if exleak > 0:
        q = (evg[0], evg[1] + 0.02 * h); stream(c, [q, (q[0] + 70 * s, q[1] + 20 * s), (q[0] + 130 * s, q[1] - 20 * s)], t, n=int(10 * exleak) + 1, speed=200, color=GASC, w=5 * s, jit=12, a=a, seed=7, sm=True); cross(c, q, 16 * s, a * exleak, RED, 6 * s)
    blk('fil', 130, 84, colr=RED if clog > 0.3 else LINE); blk('deb', 110, 70); blk('ic', 190, 84); blk('dpf', 150, 84, colr=RED if dpfclog > 0.3 else LINE); blk('egr', 96, 70, colr=EGRC if egr > 0.3 else LINE)
    if clog > 0: dots(c, (fil[0] - 55 * s, fil[1] - 34 * s, 110 * s, 68 * s), 0.0, n=int(90 * clog), color=SOOTC, r=5 * s, seed=3, tw=False, a=a)
    if dpfclog > 0: dots(c, (dpf[0] - 65 * s, dpf[1] - 34 * s, 130 * s, 68 * s), 0.0, n=int(110 * dpfclog), color=SOOTC, r=5 * s, seed=4, tw=False, a=a)
    # motorul: patru cilindri
    mw, mh = 190 * s, 0.22 * h; al = a * (0.3 if 'mot' in dim else 1.0); rrect(c, mot[0] - mw / 2, mot[1] - mh / 2, mw, mh, 12, (18, 23, 31), 0.96 * al); rrect(c, mot[0] - mw / 2, mot[1] - mh / 2, mw, mh, 12, LINE, al, 2.5)
    for i in range(4):
        cx = mot[0] - mw / 2 + mw * (i + 0.5) / 4; ph = math.sin(t * 9 * speed + i * math.pi / 2 * (1 if i % 2 else 3)); rrect(c, cx - 14 * s, mot[1] - 12 * s + ph * 18 * s, 28 * s, 26 * s, 4, (150, 160, 175), al)
    if names: text(c, 'MOTOR', mot[0], mot[1] + mh / 2 - 10 * s, 'b', fs, SOFT, al, 'c', shadow=False)
    # turbina: cele două roți
    for k, colr, rate in (('com', AIR, boost), ('tur', GASC, k3)):
        p = P(k); R = 46 * s; c.drawCircle(p[0], p[1], R, paint((18, 23, 31), 0.96 * a)); c.drawCircle(p[0], p[1], R, paint(colr, a, 3))
        for i in range(8):
            an = t * 7 * speed * max(0.08, rate) + i * math.pi / 4; c.drawLine(p[0] + 10 * s * math.cos(an), p[1] + 10 * s * math.sin(an), p[0] + (R - 8 * s) * math.cos(an + 0.5), p[1] + (R - 8 * s) * math.sin(an + 0.5), paint(colr, a, 4 * s))
        if names: text(c, NAME[k], p[0] - R - 12 * s, p[1] + (-R - 6 * s if k == 'com' else R + 24 * s), 'b', fs, WHITE, a, 'r', shadow=False)
    # capsula și tija; senzorul de presiune
    c.drawLine(cap[0], cap[1], tur[0] + 30 * s, tur[1] - 34 * s, paint((150, 160, 175), a, 5 * s)); c.drawCircle(cap[0], cap[1], 26 * s, paint((60, 70, 84), a)); c.drawCircle(cap[0], cap[1], 26 * s, paint(LINE, a, 2.5))
    if names: text(c, 'ACTUATOR', cap[0] + 36 * s, cap[1] + 6 * s, 'b', fs * 0.9, SOFT, a, shadow=False)
    mp = P('map'); c.drawLine(mp[0], mp[1], adm[0] + 6 * s, mp[1], paint(LINE, a, 3)); rrect(c, mp[0] - 12 * s, mp[1] - 26 * s, 62 * s, 52 * s, 8, (60, 70, 84), a)
    if names: text(c, 'SENZOR', mp[0] + 19 * s, mp[1] + 50 * s, 'b', fs * 0.8, SOFT, a, 'c', shadow=False)
    for n_ in range(1, 10):
        p = P(NUM[n_]); q = (p[0] - 62 * s, p[1] - 50 * s) if n_ not in (3, 8, 9, 6) else (p[0] - 50 * s, p[1])
        if n_ in hl: ring(c, p, 74 * s, t, a, RED if n_ in bad else YEL)
        if n_ in nums or n_ in ok or n_ in bad: badge(c, q, 'ok' if n_ in ok else str(n_), GREEN if n_ in ok else RED if n_ in bad else YEL, a, 20 * s)
    return {k: P(k) for k in N}


def vanes(c, cx, cy, R, op, t, a=1.0, soot=0.0, n=11, spin=1.0, stuck=False):
    """geometria variabilă, din față (DESEN SCHEMATIC): op = 0 închis … 1 deschis."""
    c.drawCircle(cx, cy, R, paint((26, 31, 40), a)); c.drawCircle(cx, cy, R, paint(LINE, a, 4)); c.drawCircle(cx, cy, R * 0.42, paint((14, 17, 23), a)); col = RED if stuck else (200, 206, 216)
    for i in range(n):
        an = 2 * math.pi * i / n; px, py = cx + R * 0.72 * math.cos(an), cy + R * 0.72 * math.sin(an); c.save(); c.rotate(math.degrees(an) + 90 - 18 - 52 * op, px, py)
        rrect(c, px - R * 0.19, py - R * 0.035, R * 0.38, R * 0.07, R * 0.03, col, a); c.restore(); c.drawCircle(px, py, R * 0.03, paint(YEL, a))
    for i in range(9):
        an = t * 5 * spin + i * 2 * math.pi / 9; c.drawLine(cx + R * 0.08 * math.cos(an), cy + R * 0.08 * math.sin(an), cx + R * 0.38 * math.cos(an + 0.7), cy + R * 0.38 * math.sin(an + 0.7), paint(GASC, a, R * 0.035))
    if soot > 0: dots(c, (cx - R, cy - R, 2 * R, 2 * R), 0.0, n=int(170 * soot), color=SOOTC, r=R * 0.022, seed=5, tw=False, a=a)
def vac(c, r, t, u, a=1.0, bad=0, vacuum=1.0):
    """circuitul de vacuum: pompă -> electrovalvă -> capsulă (DESEN SCHEMATIC). bad = 1 furtunaș, 2 electrovalvă, 3 membrană."""
    x, y, w, h = r; P = [(x + 0.14 * w, y + 0.5 * h), (x + 0.5 * w, y + 0.5 * h), (x + 0.86 * w, y + 0.5 * h)]; nm = ('POMPĂ DE|VACUUM', 'ELECTRO-|VALVĂ', 'CAPSULĂ')
    for i in range(2): c.drawLine(*P[i], *P[i + 1], paint((40, 48, 60), a, 14)); c.drawLine(*P[i], *P[i + 1], paint(AIR, 0.2 * a, 8))
    stream(c, [P[2], P[1], P[0]], t, n=int(12 * vacuum) + 1, speed=150 * (0.2 + 0.8 * vacuum), color=AIR, w=4, jit=2, a=a, seed=1, sm=False)
    for i, p in enumerate(P):
        al = a * fa(u, 0.05 + 0.2 * i, 0.13 + 0.2 * i); colr = RED if bad == i + 1 and i > 0 else LINE; rrect(c, p[0] - 90, p[1] - 60, 180, 120, 14, (18, 23, 31), 0.96 * al); rrect(c, p[0] - 90, p[1] - 60, 180, 120, 14, colr, al, 3)
        for k, l in enumerate(nm[i].split('|')): text(c, l, p[0], p[1] - 4 + k * 28, 'b', 22, WHITE, al, 'c', shadow=False)
    if bad == 1: q = ((P[0][0] + P[1][0]) / 2, P[0][1]); cross(c, q, 18, a, RED, 7); ring(c, q, 60, t, a, RED)
    elif bad in (2, 3): ring(c, P[bad - 1], 120, t, a, RED)
    return P
def tb(c, rect, name='ext', v=None, a=1.0):
    """planșele turbinei: ext, core (secțiune), corew, act."""
    D = dict(ext=(0.5, 0.57, 0.95), core=(0.525, 0.475, 0.5), corew=(0.525, 0.475, 0.5), act=(0.49, 0.71, 0.32)); V = pview(rect, 'tb_' + name, v or D[name]); V.draw(c, plate('tb_' + name), a); return V


# ------------------------------------------------------------------ EGR: supapa, răcitorul, cilindrul (DESENE SCHEMATICE)
COOL = (90, 220, 150); GREYG = (150, 150, 150); MET = (150, 160, 175); DARK = (18, 23, 31)
def egrv(c, r, t, op=0.0, soot=0.0, a=1.0, flow=1.0, bad=None, gcol=GASC):
    """supapa EGR în secțiune: gazele vin din stânga-jos (evacuare), trec prin scaun și pleacă în dreapta (admisie). op = 0 închisă … 1 deschisă.
    Întoarce punctele: taler, scaun, motor, senzor, mufa."""
    x, y, w, h = r; X = lambda f: x + f * w; Y = lambda f: y + f * h
    rrect(c, X(0.04), Y(0.36), w * 0.92, h * 0.60, 26, (60, 68, 80), a)                                              # corpul
    rrect(c, X(0.04), Y(0.68), w * 0.54, h * 0.20, 10, DARK, a); rrect(c, X(0.42), Y(0.44), w * 0.54, h * 0.20, 10, DARK, a); rrect(c, X(0.44), Y(0.60), w * 0.12, h * 0.12, 0, DARK, a)
    ty = Y(0.685 + 0.10 * op); c.drawLine(X(0.50), Y(0.30), X(0.50), ty, paint(MET, a, w * 0.022))                     # tija
    rrect(c, X(0.415), ty, w * 0.17, h * 0.035, 6, (210, 214, 222), a)                                              # talerul
    rrect(c, X(0.34), Y(0.06), w * 0.32, h * 0.28, 16, (40, 46, 56), a); rrect(c, X(0.34), Y(0.06), w * 0.32, h * 0.28, 16, RED if bad == 'motor' else LINE, a, 3)
    cx, cy = X(0.50), Y(0.20); c.drawCircle(cx, cy, h * 0.085, paint(MET, a, 5))
    for i in range(8): an = t * 2.0 * (1 if op > 0.02 and op < 0.98 else 0) + i * 0.785; c.drawLine(cx + h * 0.085 * math.cos(an), cy + h * 0.085 * math.sin(an), cx + h * 0.11 * math.cos(an), cy + h * 0.11 * math.sin(an), paint(MET, a, 5))
    rrect(c, X(0.70), Y(0.10), w * 0.16, h * 0.14, 8, (40, 46, 56), a); rrect(c, X(0.70), Y(0.10), w * 0.16, h * 0.14, 8, RED if bad == 'senzor' else LINE, a, 3); c.drawLine(X(0.66), Y(0.17), X(0.70), Y(0.17), paint(LINE, a, 3))
    rrect(c, X(0.16), Y(0.12), w * 0.12, h * 0.10, 6, (40, 46, 56), a); rrect(c, X(0.16), Y(0.12), w * 0.12, h * 0.10, 6, RED if bad == 'mufa' else LINE, a, 3); c.drawLine(X(0.28), Y(0.17), X(0.34), Y(0.17), paint(LINE, a, 3))
    stream(c, [(X(0.0), Y(0.78)), (X(0.40), Y(0.78))], t, n=int(10 * flow) + 1, speed=140 * (0.3 + 0.7 * max(op, 0.15)), color=gcol, w=6, jit=10, a=a, seed=1, sm=False)
    if op > 0.03:
        k = op * flow * (1 - 0.8 * soot)
        for sg in (-1, 1): stream(c, [(X(0.40), Y(0.80)), (X(0.50 + sg * 0.05), Y(0.74)), (X(0.50 + sg * 0.05), Y(0.62)), (X(0.62), Y(0.54)), (X(1.0), Y(0.54))], t, n=int(8 * k) + 1, speed=150 * (0.3 + 0.7 * k), color=gcol, w=6, jit=5, a=a, seed=3 + sg, sm=True)
    if soot > 0:
        dots(c, (X(0.40), Y(0.60), w * 0.20, h * 0.16), 0.0, n=int(170 * soot), color=(12, 10, 8), r=w * 0.012, seed=5, tw=False, a=a); dots(c, (X(0.56), Y(0.46), w * 0.38, h * 0.16), 0.0, n=int(90 * soot), color=(12, 10, 8), r=w * 0.010, seed=6, tw=False, a=a)
    return dict(taler=(X(0.50), ty), scaun=(X(0.50), Y(0.66)), motor=(cx, cy), senzor=(X(0.78), Y(0.17)), mufa=(X(0.22), Y(0.17)), intr=(X(0.10), Y(0.78)), ies=(X(0.90), Y(0.54)))
def cooler(c, r, t, clog=0.0, crack=0.0, a=1.0, flow=1.0, n=5):
    """răcitorul EGR în secțiune: țevile cu gaze, lichidul de răcire în jurul lor. Întoarce punctele: fisura, intrarea, ieșirea."""
    x, y, w, h = r; rrect(c, x, y, w, h, 30, (60, 68, 80), a); rrect(c, x + 14, y + 14, w - 28, h - 28, 20, (20, 60, 44), a)
    for k in range(3): stream(c, [(x + w * (0.2 + 0.3 * k), y - 50), (x + w * (0.2 + 0.3 * k), y + h * 0.5), (x + w * (0.25 + 0.3 * k), y + h + 50)], t, n=5, speed=70, color=COOL, w=6, jit=12, a=0.9 * a, seed=20 + k)
    th = (h - 60) / n * 0.5; pc = None
    for i in range(n):
        ty = y + 30 + (h - 60) * (i + 0.5) / n; rrect(c, x - 30, ty - th / 2, w + 60, th, th / 2, DARK, a); rrect(c, x - 30, ty - th / 2, w + 60, th, th / 2, MET, a, 3); kk = flow * (1 - clog * (0.95 if i % 2 == 0 else 0.6))
        stream(c, [(x - 30, ty), (x + w + 30, ty)], t, n=int(7 * kk) + 1, speed=180 * (0.2 + 0.8 * kk), color=GASC, w=5, jit=th * 0.2, a=a, seed=i, sm=False)
        if clog > 0: dots(c, (x + w * 0.15, ty - th / 2 + 3, w * 0.7, th - 6), 0.0, n=int(90 * clog * (1.0 if i % 2 == 0 else 0.5)), color=(12, 10, 8), r=th * 0.16, seed=30 + i, tw=False, a=a)
        if i == 2: pc = (x + w * 0.45, ty - th / 2)
    if crack > 0:
        c.drawLine(pc[0] - 16, pc[1] - 6, pc[0] + 4, pc[1] + 6, paint(RED, a * crack, 6)); c.drawLine(pc[0] + 4, pc[1] + 6, pc[0] + 20, pc[1] - 4, paint(RED, a * crack, 6))
        stream(c, [(pc[0], pc[1] - 40), (pc[0], pc[1] + th * 0.5), (x + w + 30, pc[1] + th * 0.5)], t, n=int(8 * crack) + 1, speed=120, color=COOL, w=6, jit=4, a=a, seed=40, sm=False)
    return dict(fis=pc, intr=(x - 30, y + h / 2), ies=(x + w + 30, y + h / 2))
def cyl(c, r, t, egr=0.0, hot=1.0, a=1.0, liquid=0.0):
    """cilindrul în secțiune (DESEN SCHEMATIC): aer (albastru), gaze recirculate (gri), flacăra; punctele roșii = oxizi de azot."""
    x, y, w, h = r; cx = x + w / 2; cw = w * 0.5; rrect(c, cx - cw / 2 - 16, y, cw + 32, h, 14, (60, 68, 80), a); rrect(c, cx - cw / 2, y + 16, cw, h - 16, 6, DARK, a)
    py = y + h * 0.62 + h * 0.03 * math.sin(t * 3); rrect(c, cx - cw / 2 + 3, py, cw - 6, h * 0.2, 8, MET, a); rrect(c, cx - 14, py + h * 0.2, 28, h * 0.2, 4, MET, a)
    reg = (cx - cw / 2 + 10, y + 26, cw - 20, py - y - 36); dots(c, reg, t, n=int(70 * (1 - egr)), color=AIR, r=6, seed=1, drift=(6, 4), tw=False, a=a); dots(c, reg, t, n=int(70 * egr), color=GREYG, r=6, seed=2, drift=(-5, 5), tw=False, a=a)
    fc = (255, int(150 + 90 * hot), int(40 + 180 * hot)); R = cw * (0.20 + 0.08 * hot) * (1 + 0.06 * math.sin(t * 11)); c.drawCircle(cx, y + h * 0.36, R * 1.5, paint(fc, 0.25 * a)); c.drawCircle(cx, y + h * 0.36, R, paint(fc, 0.9 * a))
    dots(c, reg, t * 2, n=int(34 * hot * hot * (1 - 0.3 * egr)), color=RED, r=7, seed=3, drift=(0, -8), tw=False, a=a)
    if liquid > 0: rrect(c, cx - cw / 2 + 3, py - h * 0.12 * liquid, cw - 6, h * 0.12 * liquid, 2, COOL, 0.85 * a)
    return (cx, y + h * 0.36)


# ------------------------------------------------------------------ galeria de admisie, epuratorul, vârtejul (DESENE SCHEMATICE)
OILV = (230, 170, 50); PASTE = (10, 9, 8); RX = (0.30, 0.48, 0.66, 0.84)
def gal(c, r, t, dep=0.0, flap=1.0, a=1.0, egr=0.0, air=1.0, oil=0.0, deps=None, flaps=True, stuck=False, rodbad=0.0, hlf=None):
    """galeria de admisie în secțiune: intrarea (stânga), gura EGR (sus), patru ramuri cu câte două canale, clapeta pe canalul din dreapta, tija comună și actuatorul.
    dep = 0..1 depuneri (sau deps = câte una pe ramură); flap = 0 închisă … 1 deschisă. Întoarce punctele."""
    x, y, w, h = r; X = lambda f: x + f * w; Y = lambda f: y + f * h; deps = deps or [dep] * 4; rw = 0.13 * w; body = (104, 114, 130)
    rrect(c, X(0.0), Y(0.08), w * 0.98, h * 0.26, 30, body, a); rrect(c, X(0.0), Y(0.12), w * 0.96, h * 0.18, 20, (22, 27, 36), a); rrect(c, X(0.10), Y(-0.06), w * 0.10, h * 0.20, 8, body, a); rrect(c, X(0.115), Y(-0.06), w * 0.07, h * 0.24, 0, (22, 27, 36), a)
    for i, fx in enumerate(RX):
        cx = X(fx); rrect(c, cx - rw / 2 - 12, Y(0.28), rw + 24, h * 0.66, 12, body, a); rrect(c, cx - rw / 2, Y(0.26), rw, h * 0.68, 4, (22, 27, 36), a); c.drawLine(cx, Y(0.42), cx, Y(0.94), paint(body, a, 8))
    md = sum(deps) / 4.0; stream(c, [(X(-0.04), Y(0.21)), (X(0.94), Y(0.21))], t, n=int(26 * air * (1 - 0.5 * md)) + 1, speed=220 * (1 - 0.4 * md), color=AIR, w=5, jit=h * 0.05 * (1 - 0.6 * md), a=a, seed=1, sm=False)
    if egr > 0: stream(c, [(X(0.15), Y(-0.08)), (X(0.15), Y(0.16)), (X(0.30), Y(0.22)), (X(0.90), Y(0.22))], t, n=int(14 * egr) + 1, speed=170, color=GREYG, w=5, jit=6, a=a, seed=2, sm=True)
    if oil > 0: stream(c, [(X(-0.04), Y(0.25)), (X(0.90), Y(0.27))], t, n=int(12 * oil) + 1, speed=120, color=OILV, w=4, jit=4, a=a, seed=3, sm=False)
    for i, fx in enumerate(RX):
        cx = X(fx); d = deps[i]; op = flap
        for sg in (-1, 1):
            k = air * (1 - 0.85 * d) * (1.0 if sg < 0 or not flaps else (0.05 + 0.95 * op)); xx = cx + sg * rw / 4
            stream(c, [(xx, Y(0.24)), (xx, Y(0.96))], t, n=int(5 * k) + (1 if k > 0.1 else 0), speed=200 * (0.3 + 0.7 * k), color=AIR, w=4.5, jit=rw * 0.06, a=a, seed=10 + i * 2 + sg, sm=False)
            if d > 0:
                th = d * rw * 0.2; rrect(c, cx + sg * rw / 2 - (th if sg > 0 else 0), Y(0.30), th, h * 0.64, 3, (104, 72, 36), a); rrect(c, cx - (th * 0.8 if sg < 0 else 0) + (4 if sg > 0 else -4), Y(0.44), th * 0.8, h * 0.50, 3, (104, 72, 36), a)
        if flaps:
            px, py = cx + rw / 4, Y(0.58); c.save(); c.rotate(-80 * op, px, py); rrect(c, px - rw * 0.22, py - 5, rw * 0.44, 10, 4, RED if stuck else YEL, a); c.restore(); c.drawCircle(px, py, 7, paint(MET, a))
    if md > 0: rrect(c, X(0.20), Y(0.30) - md * h * 0.07, w * 0.74, md * h * 0.07, 3, (104, 72, 36), a); rrect(c, X(0.20), Y(0.12), w * 0.74, md * h * 0.05, 3, (104, 72, 36), a); dots(c, (X(0.12), Y(0.10), w * 0.84, h * 0.22), 0.0, n=int(120 * md), color=(104, 72, 36), r=7, seed=4, tw=False, a=a)
    if flaps:
        ry = Y(0.58) + rodbad * 6 * math.sin(t * 9); c.drawLine(X(RX[0]) + rw / 4, ry, X(0.955), ry, paint(MET, 0.8 * a, 5)); rrect(c, X(0.94), Y(0.50), w * 0.07, h * 0.16, 8, (40, 46, 56), a); rrect(c, X(0.94), Y(0.50), w * 0.07, h * 0.16, 8, RED if stuck else LINE, a, 3)
    rrect(c, X(0.58), Y(0.0), w * 0.05, h * 0.10, 6, (40, 46, 56), a); rrect(c, X(0.58), Y(0.0), w * 0.05, h * 0.10, 6, LINE, a, 3)
    return dict(egr=(X(0.15), Y(0.10)), intr=(X(0.03), Y(0.21)), senz=(X(0.605), Y(0.06)), act=(X(0.975), Y(0.58)), flap=(X(RX[1]) + rw / 4, Y(0.58)), r=[(X(f), Y(0.7)) for f in RX], mix=(X(0.24), Y(0.22)))
def epur(c, r, t, clog=0.0, a=1.0, mist=0.15):
    """epuratorul (separatorul de ulei), ca ciclon: gazele de carter intră, uleiul cade înapoi în baie, gazele pleacă spre admisie."""
    x, y, w, h = r; cx = x + w / 2; pa = skia.Path(); pa.moveTo(cx - w * 0.3, y + h * 0.15); pa.lineTo(cx + w * 0.3, y + h * 0.15); pa.lineTo(cx + w * 0.08, y + h * 0.85); pa.lineTo(cx - w * 0.08, y + h * 0.85); pa.close()
    c.drawPath(pa, paint(DARK, a)); c.drawPath(pa, paint(RED if clog > 0.5 else LINE, a, 5))
    stream(c, [(x - 20, y + h * 0.25), (cx - w * 0.28, y + h * 0.25)], t, n=8, speed=140, color=GREYG, w=5, jit=8, a=a, seed=1, sm=False)
    for i in range(28):
        ph = (t * 0.5 + i / 28.0) % 1.0; an = ph * 14 + i; rr = w * 0.26 * (1 - 0.7 * ph); c.drawCircle(cx + rr * math.cos(an), y + h * (0.2 + 0.6 * ph), 5, paint(OILV if i % 3 == 0 else GREYG, a * (1 - 0.5 * ph)))
    stream(c, [(cx, y + h * 0.85), (cx, y + h * 1.05)], t, n=int(6 * (1 - clog)) + 1, speed=90, color=OILV, w=7, jit=3, a=a, seed=2, sm=False)
    stream(c, [(cx, y + h * 0.3), (cx, y + h * 0.02), (x + w + 30, y + h * 0.02)], t, n=9, speed=150, color=AIR, w=5, jit=5, a=a, seed=3, sm=False)
    stream(c, [(cx, y + h * 0.3), (cx, y + h * 0.04), (x + w + 30, y + h * 0.04)], t, n=int(22 * min(1.0, mist + clog)) + 1, speed=140, color=OILV, w=4, jit=8, a=a, seed=4, sm=False)
    if clog > 0: dots(c, (cx - w * 0.2, y + h * 0.5, w * 0.4, h * 0.35), 0.0, n=int(90 * clog), color=PASTE, r=6, seed=5, tw=False, a=a)
    return dict(intr=(x, y + h * 0.25), ulei=(cx, y + h * 0.95), ies=(x + w, y + h * 0.03))
def swirl(c, cx, cy, R, t, k=1.0, a=1.0):
    """cilindrul văzut de sus: cele două supape de admisie; k = 1 vârtej (un singur canal), 0 = ambele canale."""
    c.drawCircle(cx, cy, R, paint(DARK, a)); c.drawCircle(cx, cy, R, paint(MET, a, 8))
    for sg in (-1, 1): c.drawCircle(cx + sg * R * 0.4, cy - R * 0.45, R * 0.2, paint((40, 46, 56), a)); c.drawCircle(cx + sg * R * 0.4, cy - R * 0.45, R * 0.2, paint(AIR if (sg < 0 or k < 0.5) else RED, a, 5))
    for i in range(40):
        ph = (t * 0.6 + i / 40.0) % 1.0
        if k >= 0.5: an = -2.2 + ph * 9; rr = R * (0.85 - 0.6 * ph); p = (cx + rr * math.cos(an), cy + rr * math.sin(an))
        else: sg = 1 if i % 2 else -1; p = (cx + sg * R * 0.4 * (1 - 0.3 * ph) + 20 * math.sin(i), cy - R * 0.45 + ph * R * 1.2)
        c.drawCircle(p[0], p[1], 6, paint(AIR, a * (1 - 0.6 * ph)))
