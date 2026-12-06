# -*- coding: utf-8 -*-
"""Filmul 7: „Filtru de particule înfundat: regenerare forțată, aditiv, curățare sau anulare? Ce face fiecare” (36 de rânduri).
Previzualizare landscape, voce de test. Planșe: filtrul de particule cu catalizator (blender_dpf, T1 / TB), bucla motorului, duza injectorului.
Funinginea, cenușa, arderea, topirea, fisura, spălarea, miezul nou și toate panourile sunt desenate la montaj și marcate pe ecran."""
from flk import *
import f03 as B
import f04 as B4
import f06 as B6
from f03 import lab, side, rowtiles, ENG

F = Film(7)
SOOT = (22, 20, 18); ASH = (196, 190, 172); FIRE = (255, 140, 40); R1 = (1230, 352, 650, 215); R2 = (1230, 590, 650, 330); RB = (1230, 352, 650, 500)
BX0, BX1, BY0, BY1 = 0.405, 0.595, 0.505, 0.735          # miezul filtrului, pe planșa T1 (fracțiuni)
SOL = [('1', 'DRUMUL LUNG', GREEN), ('2', 'REGENERAREA FORȚATĂ', AMBER), ('3', 'ADITIVUL', AMBER), ('4', 'CURĂȚAREA DEMONTATĂ', GREEN), ('5', 'ANULAREA', RED)]


def brk(V): p0 = V.P(BX0, BY0); p1 = V.P(BX1, BY1); return p0[0], p0[1], p1[0] - p0[0], p1[1] - p0[1]
def filt(c, t, soot=0.0, ash=0.0, burn=0.0, hot=0.0, gas=1.0, melt=0.0, crack=0.0, empty=0.0, new=0.0, rev=0.0, v=(0.5, 0.5, 1.0), rect=ST_S, a=1.0):
    """filtrul în secțiune, cu starea miezului desenată peste el (STARE SIMULATĂ)."""
    V = B6.dpf(c, rect, t, v=v, a=a, gas=gas, hot=hot, soot=soot, burn=burn); x, y, w, h = brk(V)
    if ash > 0: rrect(c, x, y + h * (1 - 0.42 * ash), w, h * 0.42 * ash, 3, ASH, 0.92 * a)
    if melt > 0:
        cx, cy = x + w * 0.45, y + h * 0.42; c.drawCircle(cx, cy, w * 0.34 * melt, paint((255, 90, 20), 0.55 * a * melt)); c.drawCircle(cx, cy, w * 0.2 * melt, paint((40, 12, 6), 0.9 * a * melt))
        dots(c, (cx - w * 0.3, cy - w * 0.3, w * 0.6, w * 0.6), t, n=int(60 * melt), color=(255, 190, 80), r=4, seed=9, a=a)
    if crack > 0:
        pts = [(x + w * 0.2, y + h * 0.05), (x + w * 0.34, y + h * 0.28), (x + w * 0.3, y + h * 0.45), (x + w * 0.52, y + h * 0.66), (x + w * 0.5, y + h * 0.95)]; n = max(2, int(len(pts) * crack + 0.999))
        for i in range(min(n, len(pts)) - 1): c.drawLine(*pts[i], *pts[i + 1], paint(RED, 0.5 * a, 12)); c.drawLine(*pts[i], *pts[i + 1], paint((8, 6, 5), a, 5))
    if empty > 0: rrect(c, x + 4, y + 4, w - 8, h - 8, 6, (14, 16, 20), 0.94 * a * empty)
    if new > 0: rrect(c, x - 4, y - 4, w + 8, h + 8, 8, GREEN, a * new, 6)
    if rev > 0:
        for i in range(6): xx = x + w * (i + 0.5) / 6; stream(c, [(xx, y + h + 40), (xx, y - 60)], t, n=5, speed=260, color=(130, 210, 255), w=5, jit=4, a=a * rev, seed=i, sm=False)
    return V
def scale(c, r, val, u, a=1.0, lim=45.0):
    """scala încărcării cu funingine (grame), cu pragurile constructorului."""
    x, y, w, h = r; sch.panel(c, r, a); text(c, 'FUNINGINE ÎN FILTRU (CALCULATĂ)', x + 22, y + 38, 'b', 22, SOFT, a, shadow=False); x0 = x + 40; x1 = x + w - 40; yy = y + h * 0.55
    rrect(c, x0, yy, x1 - x0, 26, 13, (40, 46, 56), a); f = clamp(val / 55.0)
    rrect(c, x0, yy, max(26, (x1 - x0) * f), 26, 13, GREEN if val < 18 else AMBER if val < 40 else RED, a)
    for g, s in ((18, '18 g'), (40, '40 g'), (45, '45 g')):
        xx = x0 + (x1 - x0) * g / 55.0; c.drawLine(xx, yy - 16, xx, yy + 42, paint(WHITE, a, 3)); text(c, s, xx, yy + 74 if (g == 45 and w < 900) else yy - 26, 'anton', 28, WHITE, a, 'c', shadow=False)
    text(c, '%d g' % round(val), x0, yy + (92 if w >= 900 else 100), 'anton', 56, YEL, a, shadow=False)
def plates5(c, u, hl=None, y=250.0, h=560.0, t0=0.3, dt=0.11):
    for i, r in enumerate(rowtiles(5, y, h)):
        al = fa(u, t0 + dt * i, t0 + dt * i + 0.07); x, yy, w, hh = r; n, s, colr = SOL[i]
        if al <= 0: continue
        on = hl is None or hl == i; sch.panel(c, r, al * (1.0 if on else 0.35)); text(c, n, x + w / 2, yy + 190, 'anton', 170, colr, al * (1.0 if on else 0.3), 'c', shadow=False)
        for k, l in enumerate(wrap(s, 'anton', 36, w - 30)): text(c, l, x + w / 2, yy + 300 + k * 44, 'anton', 36, WHITE, al * (1.0 if on else 0.3), 'c', shadow=False)
def martor(c, x, y, s, a=1.0, t=0.0, blink=False):
    """martorul filtrului de particule (desen schematic)."""
    al = a * (0.35 + 0.65 * (math.sin(t * 7) > 0)) if blink else a
    rrect(c, x - 70 * s, y - 34 * s, 140 * s, 68 * s, 10 * s, AMBER, al, 7 * s)
    for i in range(3):
        for j in range(2): c.drawCircle(x - 34 * s + i * 34 * s, y - 12 * s + j * 24 * s, 6 * s, paint(AMBER, al))
    c.drawLine(x - 104 * s, y, x - 70 * s, y, paint(AMBER, al, 7 * s)); c.drawLine(x + 70 * s, y, x + 104 * s, y, paint(AMBER, al, 7 * s))


# ---- 0 · Cârligul
@F.shot(1, 'W', flags=(SCH,))
def s1(c, t, u, d):
    k = 1 - fa(u, 0.24, 0.3); martor(c, 960, 520, 3.2 * (1 + 0.06 * math.sin(t * 8)), k, t); alarm(c, (40, 205, 1840, 745), t, k * 0.8)
    plates5(c, u)
@F.shot(2, flags=(SIM,))
def s2(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.45), focus=(600, 620)): V = filt(c, t, soot=0.9 * fa(u, 0.2, 0.6), ash=fa(u, 0.5, 0.9))
    side(c, t, u, [('UNELE REZOLVĂ', '', GREEN), ('UNELE AMÂNĂ', '', AMBER), ('UNA STRICĂ', '', RED)], r=RB, size=30)

# ---- 1 · Funingine și cenușă
@F.shot(3, flags=(SIM,))
def s3(c, t, u, d):
    k = fa(u, 0.55, 0.95)
    with clip(c, ST_S, zoom=(1.5, 1.7), focus=(600, 640)): V = filt(c, t, soot=1.0 - 0.9 * k, burn=math.sin(math.pi * k)); x, y, w, h = brk(V); ring(c, (x + w / 2, y + h * 0.35), 120, t, fa(u, 0.12, 0.2))
    lab(c, (x + w / 2, y + h * 0.3), 'FUNINGINE', 250, -80, fa(u, 0.15, 0.22), WHITE)
    side(c, t, u, [('FUNINGINEA', 'carbon rămas din ardere', YEL), ('ARDE', 'la regenerare', FIRE)], r=RB, size=30)
@F.shot(4, flags=(SIM,))
def s4(c, t, u, d):
    with clip(c, ST_S, zoom=(1.5, 1.75), focus=(600, 700)): V = filt(c, t, soot=0.25, ash=0.3 + 0.7 * fa(u, 0.15, 0.9)); x, y, w, h = brk(V); ring(c, (x + w / 2, y + h * 0.85), 110, t, fa(u, 0.12, 0.2))
    lab(c, (x + w / 2, y + h * 0.88), 'CENUȘĂ', 250, 40, fa(u, 0.15, 0.22), ASH)
    side(c, t, u, [('CENUȘA', 'resturi din aditivii uleiului de motor', ASH), ('NU ARDE', 'rămâne în filtru și se adună', RED)], r=RB, size=30)
@F.shot(5, flags=(SCH, ILU))
def s5(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.35), focus=(760, 300)): V = filt(c, t, soot=0.7, ash=0.5); p = V.P(0.66, 0.2); ring(c, p, 70, t, fa(u, 0.25, 0.33))
    lab(c, p, 'SENZORUL DE PRESIUNE DIFERENȚIALĂ', 60, -70, fa(u, 0.3, 0.38))
    k = fa(u, 0.45, 0.9); meter(c, R1, 'DIFERENȚA DE PRESIUNE', '%d' % (20 + 160 * k), 'mbar', 0.1 + 0.8 * k, RED if k > 0.6 else AMBER, fa(u, 0.03, 0.1))
    side(c, t, u, [('CALCULATORUL NU VEDE ÎN FILTRU', '', YEL), ('SOCOTEȘTE CÂTĂ FUNINGINE AR TREBUI SĂ FIE', '', WHITE)], r=R2, size=26)
@F.shot(6, flags=(SCH, SIM))
def s6(c, t, u, d):
    k = fa(u, 0.1, 0.6); rg = fa(u, 0.62, 0.95)
    with clip(c, ST_S): filt(c, t, soot=k * (1 - 0.8 * rg), burn=math.sin(math.pi * rg), hot=rg)
    scale(c, R1, 18 * k * (1 - 0.75 * rg), u, fa(u, 0.03, 0.1)); side(c, t, u, [('LA UN PRAG', 'pornește regenerarea în mers', FIRE), ('LA UN 2.0 TDI', 'pe la 18 grame', YEL)], r=R2, size=27)
@F.shot(7, 'W', flags=(SCH,))
def s7(c, t, u, d):
    k = fa(u, 0.1, 0.85); scale(c, (160, 300, 1600, 250), 18 + 30 * k, u, fa(u, 0.02, 0.08))
    B4.flow(c, (160, 600, 1600, 240), [('PESTE 40 g: DOAR ÎN SERVICE', AMBER), ('PESTE 45 g: FILTRU NOU, CERE CONSTRUCTORUL', RED)], u, t0=0.3, dt=0.35)

# ---- 2 · Soluția 1: drumul lung
@F.shot(8, flags=(SIM,))
def s8(c, t, u, d):
    k = fa(u, 0.3, 0.95)
    with clip(c, ST_S, zoom=(1.2, 1.5), focus=(600, 640)): filt(c, t, soot=0.85 * (1 - k), burn=math.sin(math.pi * k), hot=0.8, gas=1.6)
    side(c, t, u, [('DOAR FUNINGINE', '', YEL), ('REGENERARE ÎNTRERUPTĂ', 'de drumuri scurte', AMBER), ('ATUNCI AJUTĂ', '', GREEN)], r=RB, size=28, icon='ok')
@F.shot(9, flags=(SCH, ILU))
def s9(c, t, u, d):
    with clip(c, ST_S): B6.eng(c, t, 1.1)
    B6.tach(c, 0.42 + 0.01 * math.sin(t * 5), 'CONSTANTĂ', fa(u, 0.03, 0.1)); mm = int(15 * fa(u, 0.1, 0.95))
    meter(c, (1230, 745, 650, 200), 'TIMP', '%02d:00' % mm, 'min', mm / 15.0, GREEN, fa(u, 0.1, 0.18))
@F.shot(10, flags=(SIM, SCH))
def s10(c, t, u, d):
    with clip(c, ST_S):
        V = filt(c, t, soot=0.9, ash=0.4)
        for i, p in enumerate(((0.66, 0.20), (0.28, 0.33), (0.28, 0.48))): ring(c, V.P(*p), 50, t, fa(u, 0.45 + 0.05 * i, 0.5 + 0.05 * i), RED)
    martor(c, 1555, 430, 1.4, fa(u, 0.03, 0.1), t, True)
    side(c, t, u, [('MARTORUL CLIPEȘTE', '', AMBER), ('MOTORUL ESTE ÎN AVARIE', '', RED), ('SENZOR DEFECT · TERMOSTAT DESCHIS · EROARE ACTIVĂ', 'regenerarea este blocată', RED)], r=(1230, 540, 650, 400), size=24, icon='x')

# ---- 3 · Soluția 2: regenerarea forțată
@F.shot(11, flags=(SIM, SCH))
def s11(c, t, u, d):
    k = fa(u, 0.35, 0.95)
    with clip(c, ST_S, zoom=(1.1, 1.3), focus=(600, 600)): filt(c, t, soot=0.9 * (1 - 0.8 * k), burn=math.sin(math.pi * k), hot=fa(u, 0.25, 0.5), gas=0.6)
    B6.tach(c, 0.2 + 0.4 * fa(u, 0.15, 0.3), 'PE LOC, TURAT', fa(u, 0.03, 0.1)); B6.temp(c, (1230, 745, 650, 200), 250 + 380 * fa(u, 0.25, 0.7), fa(u, 0.2, 0.28))
@F.shot(12, flags=(SIM,))
def s12(c, t, u, d):
    k = fa(u, 0.1, 0.5)
    with clip(c, ST_S, zoom=(1.5, 1.7), focus=(600, 700)): V = filt(c, t, soot=0.8 * (1 - k), burn=math.sin(math.pi * k), ash=1.0); x, y, w, h = brk(V); ring(c, (x + w / 2, y + h * 0.8), 120, t, fa(u, 0.5, 0.58), RED)
    lab(c, (x + w / 2, y + h * 0.8), 'CENUȘA RĂMÂNE TOATĂ', 250, 40, fa(u, 0.52, 0.6), ASH)
    side(c, t, u, [('LIMITA 1', 'arde doar funinginea', AMBER), ('PRESIUNEA RĂMÂNE MARE', 'martorul revine repede', RED)], r=RB, size=28)
@F.shot(13, flags=(SIM, ILU))
def s13(c, t, u, d):
    k = fa(u, 0.3, 0.9)
    with clip(c, ST_S, zoom=(1.3, 1.7), focus=(590, 620), shake=2.0 * k): filt(c, t, soot=1.0, burn=k, hot=k, gas=0.35, melt=k * 0.8)
    B6.temp(c, R1, 600 + 500 * k, fa(u, 0.03, 0.1), 'TEMPERATURA ÎN MIEZ (ILUSTRATIV)'); alarm(c, ST_S, t, fa(u, 0.6, 0.9))
    side(c, t, u, [('LIMITA 2: CĂLDURA', 'mai multă funingine = ardere mai puternică', FIRE), ('PE LOC, DEBIT MIC DE GAZE', 'căldura nu mai este dusă afară', RED)], r=R2, size=25)
@F.shot(14, flags=(SIM,))
def s14(c, t, u, d):
    with clip(c, ST_S, zoom=(1.6, 1.8), focus=(590, 620)): V = filt(c, t, soot=0.4, gas=0.6, melt=1.0, crack=fa(u, 0.1, 0.6))
    side(c, t, u, [('TOPIT', '', FIRE), ('CRĂPAT', '', RED), ('NU MAI POATE FI NICI CURĂȚAT', '', RED)], r=RB, size=30, icon='x')
@F.shot(15, 'W', flags=(SCH,))
def s15(c, t, u, d):
    scale(c, (160, 300, 1600, 250), 47 + 3 * math.sin(t * 2), u, fa(u, 0.02, 0.08)); alarm(c, (160, 300, 1600, 250), t, fa(u, 0.3, 0.5))
    B4.flow(c, (160, 600, 1600, 240), [('PESTE LIMITĂ', RED), ('REGENERAREA FORȚATĂ NU MAI ESTE PERMISĂ', RED)], u, t0=0.3, dt=0.3)

# ---- 4 · Soluția 3: aditivii
def flacon(c, x, y, s, a, colr=(90, 200, 230)):
    rrect(c, x - 60 * s, y - 60 * s, 120 * s, 220 * s, 18 * s, colr, 0.85 * a); rrect(c, x - 26 * s, y - 120 * s, 52 * s, 64 * s, 8 * s, (60, 70, 84), a); rrect(c, x - 44 * s, y + 10 * s, 88 * s, 90 * s, 6 * s, WHITE, 0.9 * a)
    text(c, 'ADITIV', x, y + 66 * s, 'anton', 26 * s, INK, a, 'c', shadow=False)
@F.shot(16, flags=(SIM, SCH))
def s16(c, t, u, d):
    k = fa(u, 0.4, 0.95)
    with clip(c, ST_S, zoom=(1.2, 1.4), focus=(600, 640)): filt(c, t, soot=0.85 * (1 - 0.7 * k), burn=math.sin(math.pi * k) * 0.7, hot=0.4)
    flacon(c, 1400, 520, 1.2, fa(u, 0.03, 0.1)); B6.temp(c, (1560, 380, 320, 215), 600 - 150 * fa(u, 0.35, 0.7), fa(u, 0.3, 0.38), 'FUNINGINEA ARDE LA')
    side(c, t, u, [('ADITIVUL PUS ÎN REZERVOR', 'coboară temperatura la care arde funinginea', YEL)], r=(1230, 745, 650, 200), size=24)
@F.shot(17, 'W', flags=(SCH,))
def s17(c, t, u, d):
    a = fa(u, 0.03, 0.1); r = (200, 300, 700, 560); sch.panel(c, r, a); rrect(c, 300, 480, 420, 230, 30, (60, 70, 84), a); text(c, 'REZERVOR DE MOTORINĂ', 510, 610, 'b', 26, WHITE, a, 'c', shadow=False)
    rrect(c, 740, 560, 110, 150, 18, (90, 200, 230), a * fa(u, 0.2, 0.3)); text(c, 'ADITIV', 795, 760, 'b', 24, (90, 200, 230), a * fa(u, 0.2, 0.3), 'c', shadow=False); text(c, 'DIN FABRICĂ', 550, 380, 'anton', 44, YEL, a, 'c', shadow=False)
    facts(c, (1000, 320, 760, 520), [('REZERVOR SEPARAT DE ADITIV', 'la unele mașini', YEL), ('ADITIVUL FACE PARTE DIN ÎNTREȚINERE', 'se completează la intervalul constructorului', GREEN)], u, t0=0.25, dt=0.3, size=30)
@F.shot(18, flags=(SIM,))
def s18(c, t, u, d):
    with clip(c, ST_S, zoom=(1.5, 1.7), focus=(600, 700)): V = filt(c, t, soot=0.5 * (1 - 0.6 * fa(u, 0.1, 0.4)), ash=1.0, hot=0.9 * fa(u, 0.7, 0.95), melt=0.35 * fa(u, 0.75, 0.95)); x, y, w, h = brk(V); ring(c, (x + w / 2, y + h * 0.8), 120, t, fa(u, 0.3, 0.38), RED)
    side(c, t, u, [('POATE AJUTA', 'un filtru încărcat ușor', GREEN), ('NU SCOATE CENUȘA', '', RED), ('NU REPARĂ UN SENZOR', '', RED), ('NU OPREȘTE CAUZA', '', RED), ('ÎN EXCES', 'poate supraîncălzi filtrul', FIRE)], r=(1230, 300, 650, 620), size=24)
@F.shot(19, flags=(SIM,))
def s19(c, t, u, d):
    k = fa(u, 0.2, 0.7)
    with clip(c, ST_S, zoom=(1.4, 1.6), focus=(600, 600)):
        V = filt(c, t, soot=0.9, ash=1.0, gas=0.0); x, y, w, h = brk(V); p = V.P(0.28, 0.48)
        stream(c, [p, (x + w * 0.2, y + h * 0.04), (x + w * 0.8, y + h * 0.1)], t, n=14, speed=200, color=(200, 235, 255), w=5, jit=18, a=fa(u, 0.1, 0.2), seed=3, sm=True)
        rrect(c, x, y, w, h * 0.2 * k, 3, (120, 110, 96), 0.75); ring(c, (x + w / 2, y + h * 0.85), 100, t, fa(u, 0.6, 0.68), RED)
    lab(c, (x + w / 2, y + h * 0.1), 'FUNINGINEA DE LA SUPRAFAȚĂ SE ÎNMOAIE', 220, -120, fa(u, 0.25, 0.33))
    lab(c, (x + w / 2, y + h * 0.85), 'CENUȘA DIN FUND RĂMÂNE', 220, 60, fa(u, 0.62, 0.7), ASH)

# ---- 5 · Soluția 4: curățarea cu filtrul demontat
@F.shot(20, flags=(SIM,))
def s20(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.25), focus=(600, 600)): V = filt(c, t, soot=0.8, ash=1.0, gas=0.0)
    side(c, t, u, [('FILTRUL ESTE DEMONTAT', '', YEL), ('SINGURA CARE SCOATE ȘI CENUȘA', '', GREEN)], r=RB, size=30, icon='ok')
@F.shot(21, flags=(SIM,))
def s21(c, t, u, d):
    k = fa(u, 0.3, 0.95)
    with clip(c, ST_S, zoom=(1.4, 1.65), focus=(600, 640)):
        V = filt(c, t, soot=0.8 * (1 - k), ash=1.0 - k, gas=0.0, rev=fa(u, 0.2, 0.3)); x, y, w, h = brk(V)
        dots(c, (x, y - 150, w, 150), t, n=int(70 * math.sin(math.pi * k)), color=SOOT, r=6, seed=5, drift=(0, -60), tw=False)
    lab(c, (x + w / 2, y - 40), 'IESE PE UNDE A INTRAT', 240, -90, fa(u, 0.6, 0.68), (130, 210, 255))
    side(c, t, u, [('ÎN SENS INVERS GAZELOR', '', (130, 210, 255)), ('SOLUȚIA DESPRINDE DEPUNERILE', '', YEL), ('APA ȘI AERUL SUB PRESIUNE', 'le împing afară', (130, 210, 255))], r=RB, size=26)
@F.shot(22, flags=(SCH, ILU))
def s22(c, t, u, d):
    with clip(c, ST_S, zoom=(1.2, 1.35), focus=(600, 640)): filt(c, t, gas=0.0)
    k = fa(u, 0.45, 0.9); meter(c, R1, 'REZISTENȚA LA CURGERE, ÎNAINTE', '100', '%', 1.0, RED, fa(u, 0.25, 0.33)); meter(c, (1230, 590, 650, 215), 'DUPĂ CURĂȚARE', '%d' % (100 - 82 * k), '%', 1.0 - 0.82 * k, GREEN, fa(u, 0.4, 0.48))
    text(c, 'USCARE, APOI MĂSURARE', 1555, 870, 'anton', 40, YEL, fa(u, 0.03, 0.1), 'c')
@F.shot(23, flags=(SIM,))
def s23(c, t, u, d):
    with clip(c, ST_S, zoom=(1.5, 1.7), focus=(590, 640)):
        V = filt(c, t, soot=0.2, melt=0.7, crack=1.0); x, y, w, h = brk(V); stream(c, [(x + w * 0.3, y), (x + w * 0.4, y + h * 0.5), (x + w * 0.5, y + h + 80)], t, n=14, speed=200, color=SOOT, w=7, jit=10, a=fa(u, 0.35, 0.45), seed=2, sm=True)
    side(c, t, u, [('CERAMICA TOPITĂ SAU CRĂPATĂ', 'curățarea nu mai ajută', RED), ('FUNINGINEA TRECE PRIN FISURĂ', '', RED), ('EROARE DE EFICIENȚĂ', 'nu de înfundare', AMBER)], r=RB, size=26, icon='x')
@F.shot(24, flags=(SIM,))
def s24(c, t, u, d):
    k = fa(u, 0.15, 0.55)
    with clip(c, ST_S, zoom=(1.3, 1.5), focus=(600, 640)): V = filt(c, t, gas=0.4 * fa(u, 0.7, 0.9), melt=0.7 * (1 - k), crack=1.0 * (k < 0.5), new=fa(u, 0.5, 0.6)); x, y, w, h = brk(V)
    lab(c, (x + w / 2, y + h * 0.5), 'MIEZ CERAMIC NOU', 250, -40, fa(u, 0.55, 0.63), GREEN)
    side(c, t, u, [('MIEZUL SE ÎNLOCUIEȘTE', '', GREEN), ('CARCASA ORIGINALĂ RĂMÂNE', 'cu senzorii și prinderile ei', YEL)], r=RB, size=28, icon='ok')

# ---- 6 · Soluția 5: anularea
@F.shot(25, flags=(SIM, SCH))
def s25(c, t, u, d):
    with clip(c, ST_S, zoom=(1.2, 1.4), focus=(600, 640)): filt(c, t, soot=0.3 * (1 - fa(u, 0.1, 0.3)), empty=fa(u, 0.15, 0.4), gas=1.5)
    a = fa(u, 0.45, 0.55); r = (1230, 352, 650, 300); sch.panel(c, r, a); text(c, 'CALCULATORUL MOTORULUI', r[0] + 22, r[1] + 38, 'b', 22, SOFT, a, shadow=False); text(c, 'FILTRU DE PARTICULE', r[0] + 325, r[1] + 150, 'anton', 50, GREY, a, 'c', shadow=False)
    c.drawLine(r[0] + 90, r[1] + 135, r[0] + 560, r[1] + 135, paint(RED, a * fa(u, 0.6, 0.7), 8)); text(c, 'ȘTERS DIN PROGRAM', r[0] + 325, r[1] + 240, 'anton', 40, RED, a * fa(u, 0.65, 0.75), 'c', shadow=False)
@F.shot(26, 'W', flags=(SCH,))
def s26(c, t, u, d):
    steps(c, (160, 300, 1600, 600), [('NU MAI CORESPUNDE OMOLOGĂRII', 'lucrare neautorizată', RED), ('SANCȚIUNI LA CONTROL', '', RED), ('FĂRĂ INSPECȚIE TEHNICĂ', '', RED)], u, t0=0.2, dt=0.25)
@F.shot(27, flags=(SIM,))
def s27(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.3), focus=(700, 800)):
        V = filt(c, t, empty=1.0, gas=1.6); p = V.P(0.62, 0.90); dots(c, (p[0] - 40, p[1] - 60, 420, 260), t, n=160, color=(96, 90, 84), r=7, seed=8, drift=(70, 10), tw=False, a=fa(u, 0.1, 0.25))
    side(c, t, u, [('FUNINGINEA IESE PE ȚEAVĂ', '', RED), ('ÎN AERUL PE CARE ÎL RESPIRI ȘI TU', '', WHITE)], r=RB, size=30)
@F.shot(28, 'W', flags=(SIM,))
def s28(c, t, u, d):
    S = [('INJECTORUL', 'dă prea multă motorină'), ('EGR-UL', 'rămas deschis'), ('TURBINA', 'dă ulei')]
    for i, r in enumerate(rowtiles(3, 235, 600)):
        al = fa(u, 0.3 + 0.12 * i, 0.38 + 0.12 * i); x, y, w, h = r
        if al <= 0: continue
        c.saveLayerAlpha(skia.Rect.MakeXYWH(x, y, w, h), int(255 * al)); sch.panel(c, r, 1.0); rr = (x + 12, y + 12, w - 24, h - 190)
        with clip(c, rr, False):
            if i == 0: B4.noz(c, rr, t, lift=1.0, spray=1.0, rich=1.9)
            elif i == 1: loop(c, rr, 'A_motor', t, ENG, speed=0.5)
            else: loop(c, rr, 'C_pompa_ulei', t, (200, 300, 700, 900), n=60, speed=0.5)
            dots(c, rr, t, n=110, color=SOOT, r=5, seed=3 + i, drift=(0, 30))
        text(c, S[i][0], x + w / 2, y + h - 110, 'anton', 44, YEL, 1.0, 'c', shadow=False); text(c, S[i][1], x + w / 2, y + h - 50, 'sb', 26, WHITE, 1.0, 'c', shadow=False); c.restore()
@F.shot(29, flags=(SIM, SCH))
def s29(c, t, u, d):
    with clip(c, ST_S, shake=1.2): B6.eng(c, t, 0.6); dots(c, (300, 300, 600, 500), t, n=90, color=SOOT, r=6, seed=4, drift=(20, -30), tw=False)
    martor(c, 1555, 470, 1.5, 0.22 * fa(u, 0.03, 0.1)); text(c, 'STINS', 1555, 590, 'anton', 44, GREY, fa(u, 0.1, 0.2), 'c')
    side(c, t, u, [('NICIUN MARTOR', '', GREY), ('ACEEAȘI PROBLEMĂ', '', RED)], r=(1230, 640, 650, 300), size=30)

# ---- 7 · Cauza
@F.shot(30, flags=(SIM,))
def s30(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.2), focus=(600, 600)): V = filt(c, t, soot=0.8 * fa(u, 0.3, 0.9), gas=1.3)
    side(c, t, u, [('O PIESĂ STATICĂ', 'nu are nimic care să se miște', YEL), ('ALTCEVA ÎL FACE SĂ SE ÎNFUNDE', '', RED)], r=RB, size=30)
@F.shot(31, 'W')
def s31(c, t, u, d):
    its = [('INJECTOARE', 'prea multă motorină'), ('EGR', 'blocat'), ('AER', 'scăpări pe admisie'), ('TURBINĂ', 'dă ulei'), ('SENZORI', 'arată greșit'), ('ULEI', 'nepotrivit'), ('DRUMURI', 'doar scurte')]
    for i, r in enumerate(rowtiles(7, 330, 360, gap=18)):
        al = sync(its[i][0], fa(u, 0.02 + 0.125 * i, 0.08 + 0.125 * i)); x, y, w, h = r
        if al <= 0: continue
        sch.panel(c, r, al); rrect(c, x, y, w, 10, 5, RED, al); sz = 34 if len(its[i][0]) < 9 else 28
        text(c, its[i][0], x + w / 2, y + 150, 'anton', sz, YEL, al, 'c', shadow=False)
        for k, l in enumerate(wrap(its[i][1], 'sb', 22, w - 20)): text(c, l, x + w / 2, y + 220 + k * 30, 'sb', 22, WHITE, al, 'c', shadow=False)
@F.shot(32, flags=(SIM,))
def s32(c, t, u, d):
    k = fa(u, 0.35, 0.95)
    with clip(c, ST_S, zoom=(1.2, 1.45), focus=(600, 640)): filt(c, t, soot=0.9 * k, ash=0.15 * k, gas=1.2)
    meter(c, R1, 'ÎNCĂRCAREA FILTRULUI CURĂȚAT', '%d' % (5 + 90 * k), '%', 0.05 + 0.9 * k, GREEN if k < 0.4 else RED, fa(u, 0.03, 0.1))
    side(c, t, u, [('FĂRĂ CAUZĂ', 'se înfundă din nou, repede', RED)], r=R2, size=30)

# ---- 8 · Ce alegi
@F.shot(33, 'W', flags=(SCH,))
def s33(c, t, u, d):
    T = [('DOAR FUNINGINE, DRUMURI SCURTE', 'DRUM LUNG', GREEN), ('ÎNCĂRCAT, DAR SUB LIMITĂ', 'REGENERARE ÎN SERVICE, DUPĂ CE S-A GĂSIT CAUZA', AMBER), ('CENUȘĂ SAU KILOMETRI MULȚI', 'CURĂȚARE CU FILTRUL DEMONTAT', GREEN), ('TOPIT SAU CRĂPAT', 'MIEZ NOU', YEL)]
    for i, (a_, b_, colr) in enumerate(T):
        al = fa(u, 0.08 + 0.2 * i, 0.16 + 0.2 * i); y = 290 + i * 150
        if al <= 0: continue
        rrect(c, 120, y, 760, 126, 14, (16, 21, 29), 0.95 * al); text(c, a_, 150, y + 76, 'anton', 36, WHITE, al, shadow=False)
        c.drawLine(900, y + 63, 990, y + 63, paint(colr, al, 6)); rrect(c, 1010, y, 790, 126, 14, (16, 21, 29), 0.95 * al); rrect(c, 1010, y, 12, 126, 6, colr, al)
        L = wrap(b_, 'anton', 34, 740)
        for k, l in enumerate(L): text(c, l, 1045, y + (76 if len(L) == 1 else 54) + k * 42, 'anton', 34, colr, al, shadow=False)

# ---- 9 · Ce facem noi
@F.shot(34, flags=(SIM, SCH))
def s34(c, t, u, d):
    with clip(c, ST_S, zoom=(1.3, 1.5), focus=(600, 640)): V = filt(c, t, soot=0.8 * (1 - fa(u, 0.45, 0.8)), ash=1.0 - fa(u, 0.45, 0.8), gas=0.0, new=fa(u, 0.85, 0.95)); x, y, w, h = brk(V); ring(c, (x + w / 2, y + h * 0.3), 90, t, fa(u, 0.2, 0.28))
    lab(c, (x + w / 2, y + h * 0.3), 'CAMERA ENDOSCOPICĂ', 250, -90, fa(u, 0.22, 0.3))
    side(c, t, u, [('DEMONTAT ȘI VERIFICAT CU CAMERA', '', YEL), ('CURĂȚAT', '', GREEN), ('SAU RECONDIȚIONAT CU MIEZ NOU', '', GREEN)], r=RB, size=27, icon='ok')
@F.shot(35)
def s35(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.15)):
        Q = B6.eng(c, t, 0.5)
        for i, p in enumerate(((380, 700), (560, 520), (740, 760), (520, 980))): ring(c, Q(*p), 60, t, fa(u, 0.2 + 0.1 * i, 0.28 + 0.1 * i), GREEN)
    side(c, t, u, [('CÂT FILTRUL ESTE LA CURĂȚAT', '', YEL), ('CĂUTĂM PE MAȘINĂ CE L-A ÎNFUNDAT', 'ca să nu mai intre în eroare', GREEN)], r=RB, size=28)
@F.shot(36, 'F', title='')
def s36(c, t, u, d):
    k = fa(t, 0.0, 0.5) * (1 - fa(t, F.dur[-1] * 0.50, F.dur[-1] * 0.50 + 0.6))
    for i, s in enumerate(['DIAGNOSTICĂM TOT', 'de la piesa care dă simptomul', 'până la rezolvarea întregii probleme,', 'de la cap la coadă']):
        text(c, s, 960, 400 + i * 78 + (30 if i else 0), 'anton', 96 if i == 0 else 54, YEL if i == 0 else WHITE, k, 'c')
    end_card2(c, (t - F.dur[-1] * 0.50 - 0.4) / 3.0)


if __name__ == '__main__': F.main()
