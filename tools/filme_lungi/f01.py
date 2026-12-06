# -*- coding: utf-8 -*-
"""Filmul 1: „Nu mai trage și intră în avarie? Eroarea P0299: de ce nu e mereu turbina” (35 de rânduri).
Previzualizare landscape, voce de test. Traseul aerului și al gazelor, circuitul de vacuum și geometria variabilă sunt DESENE SCHEMATICE (aer.py);
turbina (exterior, miez în secțiune, actuator) și filtrul de particule sunt planșe din modelele 3D. Toate defectele sunt STĂRI SIMULATE."""
from flk import *
import f03 as B
import f04 as B4
import f07 as F7
from f03 import lab, side, rowtiles
from aer import *

F = Film(1)
RB = (1230, 352, 650, 500); R1 = (1230, 352, 650, 215); R2 = (1230, 590, 650, 330); TS = (60, 150, 1110, 760); TW = (60, 225, 1180, 700)
CW = (0.37, 0.48); TWH = (0.67, 0.485); BRG = (0.52, 0.485)
def FX(u, **kw): return facts(c_[0], (1268, 240, 604, 600), kw.pop('items'), u, **kw)
c_ = [None]
def right(c, u, items, size=29, t0=0.12, dt=0.3, icon=None): facts(c, (1268, 240, 604, 600), items, u, t0=t0, dt=dt, size=size, icon=icon)
def tiles(c, u, T, y=280, h=520, t0=0.08, dt=0.25):
    for i, r in enumerate(rowtiles(len(T), y, h)):
        al = fa(u, t0 + dt * i, t0 + dt * i + 0.08); x, yy, w, hh = r; s, sub, colr, ic = T[i]
        if al <= 0: continue
        sch.panel(c, r, al); rrect(c, x, yy, w, 10, 5, colr, al); cx, cy = x + w / 2, yy + 170
        if ic == 'ok': c.drawLine(cx - 60, cy, cx - 15, cy + 45, paint(colr, al, 18)); c.drawLine(cx - 15, cy + 45, cx + 70, cy - 55, paint(colr, al, 18))
        elif ic == 'x': cross(c, (cx, cy), 55, al, colr, 18)
        else: text(c, ic, cx, cy + 50, 'anton', 150, colr, al, 'c', shadow=False)
        for k, l in enumerate(wrap(s, 'anton', 40, w - 50)): text(c, l, cx, yy + 330 + k * 48, 'anton', 40, WHITE, al, 'c', shadow=False)
        for k, l in enumerate(wrap(sub, 'sb', 24, w - 60)): text(c, l, cx, yy + 440 + k * 32, 'sb', 24, SOFT, al, 'c', shadow=False)


# ---- 0
@F.shot(1, flags=(SCH,))
def s1(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.2), focus=(600, 560)): tb(c, ST_S, 'ext')
    sch.engine_lamp(c, 1330, 450, 70, fa(u, 0.1, 0.18), math.sin(t * 6) > -0.4)
    screen(c, (1440, 352, 440, 190), 'TESTER', [('COD', 'P0299', RED)], fa(u, 0.25, 0.33), t)
    side(c, t, u, [('VERDICTUL, PE LOC: TURBINA', '', RED), ('CÂTEVA MII DE LEI', '', AMBER)], r=(1230, 600, 650, 330), size=30)
@F.shot(2, 'W', flags=(SCH,))
def s2(c, t, u, d):
    k = fa(u, 0.25, 0.8); traseu(c, TW, t, air=k, boost=k, gas=k)
    right(c, u, [('DE MULTE ORI, TURBINA ESTE BUNĂ', '', GREEN), ('AERUL NU A AJUNS LA PRESIUNEA CERUTĂ', '', YEL), ('EROAREA NU SPUNE DE CE', '', RED)])
@F.shot(3, 'W', flags=(SCH,))
def s3(c, t, u, d):
    n = int(fa(u, 0.15, 0.85) * 9.99); traseu(c, TW, t, nums=tuple(range(1, n + 1)), hl=(n,) if 0 < n < 10 else ())
    right(c, u, [('8 LOCURI', 'în care presiunea se pierde cu turbina întreagă', YEL), ('ABIA AL NOUĂLEA', 'este turbina', RED)], dt=0.5, size=32)

# ---- 1
@F.shot(4, 'W', flags=(SCH, ILU))
def s4(c, t, u, d):
    a = fa(u, 0.03, 0.1); r = (60, 235, 1140, 640); sch.panel(c, r, a); text(c, 'HARTA PRESIUNII CERUTE', 90, 285, 'b', 24, SOFT, a, shadow=False)
    for i in range(8):
        for j in range(5):
            v = clamp(0.15 + 0.11 * i * (0.4 + 0.15 * j) + 0.06 * j); al = a * fa(u, 0.1 + 0.03 * (i + j), 0.16 + 0.03 * (i + j)); x = 190 + i * 118; y = 720 - j * 92
            rrect(c, x, y, 110, 84, 8, (int(40 + 215 * v), int(120 + 60 * (1 - v)), int(230 * (1 - v) + 30)), 0.85 * al); text(c, '%.1f' % (1.0 + 1.5 * v), x + 55, y + 54, 'anton', 30, WHITE, al, 'c', shadow=False)
    text(c, 'TURAȚIE →', 1130, 845, 'b', 22, SOFT, a, 'r', shadow=False); text(c, 'SARCINĂ ↑', 90, 330, 'b', 22, SOFT, a, shadow=False)
    right(c, u, [('PENTRU FIECARE TURAȚIE ȘI SARCINĂ', '', YEL), ('ȘTIE CE PRESIUNE VREA', 'în galeria de admisie', WHITE)], dt=0.35)
@F.shot(5, flags=(SCH, ILU))
def s5(c, t, u, d):
    with clip(c, ST_S): traseu(c, TS, t, hl=(8,), boost=1 - 0.5 * fa(u, 0.3, 0.7))
    a = fa(u, 0.1, 0.18); r = (1230, 352, 650, 420); sch.panel(c, r, a); g = (1290, 420, 540, 280); axes(c, g, 'TIMP →', 'PRESIUNE', a)
    curve(c, g, [(0, 0.2), (0.3, 0.5), (0.6, 0.85), (1.0, 0.9)], GREEN, a, fa(u, 0.15, 0.5)); curve(c, g, [(0, 0.2), (0.3, 0.45), (0.6, 0.55), (1.0, 0.5)], RED, a, fa(u, 0.3, 0.7))
    text(c, 'CERUTĂ', 1820, 440, 'b', 20, GREEN, a, 'r', shadow=False); text(c, 'MĂSURATĂ', 1820, 590, 'b', 20, RED, a * fa(u, 0.6, 0.7), 'r', shadow=False)
    text(c, 'CÂTEVA SECUNDE LA RÂND → EROARE', 1555, 830, 'anton', 32, RED, fa(u, 0.72, 0.8), 'c')
@F.shot(6, 'W', flags=(SCH, ILU))
def s6(c, t, u, d):
    sch.engine_lamp(c, 340, 540, 170, fa(u, 0.05, 0.12), True); k = fa(u, 0.2, 0.6)
    meter(c, (640, 300, 560, 215), 'MOTORINA INJECTATĂ', '%d' % (100 - 45 * k), '%', 1 - 0.45 * k, AMBER, fa(u, 0.1, 0.18)); meter(c, (640, 560, 560, 215), 'PUTEREA', '%d' % (100 - 50 * k), '%', 1 - 0.5 * k, RED, fa(u, 0.25, 0.33))
    right(c, u, [('TAIE DIN MOTORINĂ', 'ca să protejeze motorul', AMBER), ('MERGE, DAR FĂRĂ PUTERE', '', RED), ('REGIMUL DE AVARIE', '', RED)], dt=0.25)
@F.shot(7, 'W', flags=(SCH,))
def s7(c, t, u, d):
    B4.flow(c, (60, 330, 1800, 300), [('OPREȘTI ȘI REPORNEȘTI', YEL), ('PUTEREA REVINE', GREEN), ('ACCELEREZI MAI APĂSAT', AMBER), ('AVARIE, DIN NOU', RED)], u, t0=0.08, dt=0.2)
    sch.engine_lamp(c, 1640, 780, 70, fa(u, 0.75, 0.82), math.sin(t * 6) > -0.4)
@F.shot(8, flags=(SIM,))
def s8(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.15)):
        V = tb(c, ST_S, 'core', v=(0.525, 0.475, 0.42)); p = V.P(*TWH); q = V.P(*CW)
        stream(c, [(p[0] + 40, p[1] - 230), (p[0] + 30, p[1] - 60), (p[0] + 130, p[1])], t, n=14, speed=200, color=GASC, w=6, jit=10, a=fa(u, 0.1, 0.2), seed=1)
        stream(c, [(q[0] - 150, q[1]), (q[0] - 30, q[1] - 40), (q[0] - 40, q[1] - 240)], t, n=14, speed=200, color=AIR, w=6, jit=10, a=fa(u, 0.2, 0.3), seed=2)
    lab(c, (p[0] + 40, p[1] - 200), 'GAZE DE EVACUARE', 60, -70, fa(u, 0.12, 0.2), GASC); lab(c, (q[0] - 40, q[1] - 200), 'AER COMPRIMAT', -80, -70, fa(u, 0.22, 0.3), AIR)
    side(c, t, u, [('AERUL SE PIERDE PE DRUM', '', AIR), ('TURBINA NU PRIMEȘTE DESTULE GAZE', '', GASC), ('NU ESTE COMANDATĂ CUM TREBUIE', '', YEL)], r=RB, size=27)

# ---- 2
@F.shot(9, flags=(SCH, SIM, ILU))
def s9(c, t, u, d):
    k = fa(u, 0.15, 0.6)
    with clip(c, ST_S, zoom=(1.0, 1.35), focus=(250, 330)): traseu(c, TS, t, hl=(1,), bad=(1,), clog=k)
    meter(c, R1, 'PRESIUNEA DE SUPRAALIMENTARE', '%d' % (100 - 35 * k), '%', 1 - 0.35 * k, AMBER, fa(u, 0.1, 0.18))
    side(c, t, u, [('1 · FILTRUL DE AER', 'înfundat: aer tras ca printr-un pai', RED), ('DEPRESIUNE LA GURA COMPRESORULUI', '', AMBER)], r=R2, size=27)
@F.shot(10, flags=(SCH, SIM))
def s10(c, t, u, d):
    k = fa(u, 0.3, 0.6)
    with clip(c, ST_S, zoom=(1.0, 1.35), focus=(680, 330)): traseu(c, TS, t, hl=(2,), bad=(2,), leak=k)
    side(c, t, u, [('2 · SCĂPĂRI PE PARTEA DE PRESIUNE', '', RED), ('FURTUNURI · COLIERE · INTERCOOLER', '', YEL), ('O CRĂPĂTURĂ CÂT UNGHIA', 'aerul comprimat iese afară', RED)], r=RB, size=26)
@F.shot(11, flags=(SCH, SIM))
def s11(c, t, u, d):
    with clip(c, ST_S, zoom=(1.3, 1.5), focus=(680, 330)):
        P = traseu(c, TS, t, hl=(2,), leak=1.0, air=0.2, boost=0.4, gas=0.2); q = ((P['com'][0] + P['ic'][0]) / 2 + 22, P['ic'][1])
        stream(c, [q, (q[0] + 20, q[1] - 90), (q[0] + 70, q[1] - 180)], t, n=22, speed=90, color=(235, 235, 235), w=12, jit=26, a=0.7 * fa(u, 0.45, 0.55), seed=9); dots(c, (q[0] - 30, q[1] + 6, 70, 26), 0.0, n=30, color=(70, 50, 20), r=5, seed=2, tw=False, a=fa(u, 0.2, 0.3))
    side(c, t, u, [('FÂȘÂIT LA ACCELERARE', '', AMBER), ('URME DE ULEI ÎN JURUL CRĂPĂTURII', '', (170, 120, 50)), ('PROBA CU FUM, SUB PRESIUNE', 'nu doar din ochi', GREEN)], r=RB, size=27)

# ---- 3
@F.shot(12, flags=(SCH,))
def s12(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.3), focus=(620, 380)): V = tb(c, ST_S, 'ext'); p = V.P(0.52, 0.30); ring(c, p, 90, t, fa(u, 0.25, 0.33))
    lab(c, p, 'ACTUATORUL', 200, -90, fa(u, 0.27, 0.35))
    a = fa(u, 0.4, 0.5); sch.panel(c, (1330, 352, 450, 400), a); vanes(c, 1555, 560, 170, 0.5 + 0.5 * math.sin(t * 1.3), t, a); text(c, 'PALETELE GEOMETRIEI VARIABILE', 1555, 800, 'anton', 30, YEL, a, 'c')
    text(c, 'la multe motoare, actuatorul lucrează cu vacuum', 1555, 850, 'sb', 24, SOFT, fa(u, 0.7, 0.8), 'c')
@F.shot(13, 'W', flags=(SCH,))
def s13(c, t, u, d):
    vac(c, (60, 300, 1180, 420), t, u); text(c, 'ELECTROVALVA ESTE COMANDATĂ DE CALCULATOR', 650, 780, 'anton', 34, YEL, fa(u, 0.5, 0.6), 'c')
    right(c, u, [('VACUUMUL VINE DE LA O POMPĂ', '', AIR), ('TRECE PRINTR-O ELECTROVALVĂ', '', YEL), ('AJUNGE LA CAPSULĂ', 'pe un furtunaș subțire', WHITE)], dt=0.22)
@F.shot(14, 'W', flags=(SCH, SIM))
def s14(c, t, u, d):
    b = 1 + min(2, int(u / 0.2)); vac(c, (60, 250, 1180, 330), t, 1.0, bad=b, vacuum=0.1); nm = ('FURTUNAȘ CRĂPAT', 'ELECTROVALVĂ MURDARĂ', 'MEMBRANĂ SPARTĂ')
    text(c, nm[b - 1], 650, 640, 'anton', 44, RED, 1.0, 'c'); a = fa(u, 0.55, 0.63); vanes(c, 1560, 470, 190, fa(u, 0.55, 0.75), t, a, spin=0.3)
    text(c, 'PALETELE RĂMÂN PE DESCHIS', 1560, 730, 'anton', 34, RED, a, 'c'); text(c, 'turbina se poartă ca una prea mare: jos nu face presiune', 960, 850, 'sb', 30, WHITE, fa(u, 0.78, 0.86), 'c')
@F.shot(15, flags=(SCH, SIM))
def s15(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.2)): V = tb(c, ST_S, 'act'); p = V.P(0.49, 0.66); q = V.P(0.47, 0.74); ring(c, p, 70, t, fa(u, 0.3, 0.38), RED); ring(c, q, 70, t, fa(u, 0.5, 0.58), RED)
    lab(c, p, 'MUFA ȘI CABLAJUL', 220, -120, fa(u, 0.32, 0.4), RED); lab(c, q, 'ANGRENAJUL', 220, 90, fa(u, 0.52, 0.6), RED)
    side(c, t, u, [('ACTUATOR ELECTRONIC', 'fără vacuum', YEL), ('APĂ LA MUFĂ', '', RED), ('ANGRENAJ UZAT', 'aceeași eroare', RED)], r=RB, size=28)
    text(c, 'planșa arată un actuator cu capsulă; cel electronic este ilustrat prin etichete', 615, 930, 'sb', 20, SOFT, 0.8, 'c')
@F.shot(16, flags=(SCH, SIM, ILU))
def s16(c, t, u, d):
    k = fa(u, 0.2, 0.7)
    with clip(c, ST_S): vanes(c, 615, 530, 360, 0.5 + 0.5 * (1 - k) * math.sin(t * 1.5), t, 1.0, soot=k, stuck=k > 0.8, spin=0.5)
    meter(c, R1, 'CURSA PALETELOR', '%d' % (100 - 80 * k), '%', 1 - 0.8 * k, RED if k > 0.5 else AMBER, fa(u, 0.1, 0.18))
    side(c, t, u, [('4 · GEOMETRIA ÎNCLEIATĂ', '', RED), ('GAZE FIERBINȚI, FĂRĂ UNGERE', '', GASC), ('FUNINGINE ȘI CALAMINĂ', 'actuatorul trage degeaba', RED)], r=R2, size=26)
@F.shot(17, flags=(SCH, SIM, ILU))
def s17(c, t, u, d):
    with clip(c, ST_S): vanes(c, 615, 530, 360, 0.0, t, 1.0, soot=0.5, stuck=True, spin=2.6)
    sch.gauge(c, 1555, 520, 150, 0.6 + 0.38 * fa(u, 0.3, 0.8), 'TURAȚIA TURBINEI', '', True, fa(u, 0.1, 0.18))
    side(c, t, u, [('P0234 · PRESIUNE PREA MARE', 'paletele rămân pe închis', RED), ('TURBINA ESTE SUPRATURATĂ', '', RED)], r=(1230, 700, 650, 240), size=27)

# ---- 4
@F.shot(18, flags=(SCH, SIM))
def s18(c, t, u, d):
    k = fa(u, 0.2, 0.5)
    with clip(c, ST_S, zoom=(1.0, 1.25), focus=(800, 520)): traseu(c, TS, t, hl=(5,), bad=(5,), egr=k, boost=1 - 0.5 * k)
    side(c, t, u, [('5 · EGR RĂMAS DESCHIS', '', RED), ('GAZELE NU MAI AJUNG LA TURBINĂ', '', GASC), ('IAU LOCUL AERULUI PROASPĂT', '', EGRC)], r=RB, size=28)
@F.shot(19, flags=(SIM,))
def s19(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.15)):
        V = tb(c, ST_S, 'core', v=(0.525, 0.475, 0.42)); p = V.P(*TWH); stream(c, [(p[0] + 40, p[1] - 230), (p[0] + 30, p[1] - 60), (p[0] + 130, p[1])], t, n=4, speed=70, color=GASC, w=6, jit=10, seed=1)
        dots(c, (p[0] + 60, p[1] - 80, 260, 200), t, n=int(120 * fa(u, 0.3, 0.6)), color=(40, 36, 32), r=8, seed=3, drift=(40, -10), tw=False)
    side(c, t, u, [('TURBINĂ LENEȘĂ', '', AMBER), ('FUM NEGRU', '', (150, 150, 150)), ('LIPSĂ DE PUTERE', 'cu o turbină perfect sănătoasă', RED)], r=RB, size=30)
@F.shot(20, flags=(SCH, SIM))
def s20(c, t, u, d):
    k = fa(u, 0.25, 0.55)
    with clip(c, ST_S, zoom=(1.0, 1.3), focus=(900, 640)): traseu(c, TS, t, hl=(6,), bad=(6,), exleak=k, boost=1 - 0.4 * k)
    side(c, t, u, [('6 · GAZE PIERDUTE ÎNAINTE DE TURBINĂ', '', RED), ('GALERIE DE EVACUARE FISURATĂ', '', GASC), ('SAU GARNITURĂ ARSĂ', '', GASC)], r=RB, size=27)
@F.shot(21, flags=(SIM, ILU))
def s21(c, t, u, d):
    k = fa(u, 0.2, 0.7)
    with clip(c, ST_S, zoom=(1.1, 1.3), focus=(600, 600)): F7.filt(c, t, soot=k, ash=0.7 * k, gas=1.0 - 0.75 * k)
    meter(c, R1, 'PRESIUNEA DIN FAȚA FILTRULUI', '%d' % (30 + 270 * k), 'mbar', 0.1 + 0.85 * k, RED if k > 0.5 else AMBER, fa(u, 0.1, 0.18))
    side(c, t, u, [('7 · FILTRUL DE PARTICULE ÎNFUNDAT', '', RED), ('TURBINA NU MAI ARE UNDE SĂ ÎMPINGĂ GAZELE', '', GASC)], r=R2, size=26)
@F.shot(22, flags=(SIM,))
def s22(c, t, u, d):
    k = fa(u, 0.2, 0.6)
    with clip(c, ST_S, zoom=(1.15, 1.4), focus=(640, 520)):
        V = tb(c, ST_S, 'core', v=(0.525, 0.475, 0.42)); p = V.P(*TWH); b = V.P(*BRG); stream(c, [p, ((p[0] + b[0]) / 2, p[1] + 12), b], t, n=int(12 * k) + 1, speed=90, color=GASC, w=6, jit=8, seed=1, sm=False)
        dots(c, (b[0] - 60, b[1] - 40, 190, 80), 0.0, n=int(140 * fa(u, 0.45, 0.85)), color=(20, 16, 12), r=6, seed=3, tw=False); ring(c, b, 110, t, fa(u, 0.4, 0.48), RED)
    lab(c, b, 'ULEI CARBONIZAT LA LAGĂRE', -60, -230, fa(u, 0.45, 0.53), RED)
    side(c, t, u, [('GAZE FIERBINȚI SPRE CARCASA LAGĂRELOR', '', GASC), ('ULEIUL SCAPĂ PE LÂNGĂ SEGMENȚI', '', AMBER), ('CONTRAPRESIUNEA STRICĂ TURBINA', '', RED)], r=RB, size=26)

# ---- 5
@F.shot(23, flags=(SCH, SIM, ILU))
def s23(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.4), focus=(1000, 330)): P = traseu(c, TS, t, hl=(8,), bad=(8,)); p = P['map']; dots(c, (p[0] - 14, p[1] - 28, 66, 56), 0.0, n=int(70 * fa(u, 0.2, 0.5)), color=(30, 26, 22), r=5, seed=3, tw=False)
    k = fa(u, 0.4, 0.8); meter(c, R1, 'PRESIUNEA REALĂ', '1,4', 'bar', 0.8, GREEN, fa(u, 0.3, 0.38)); meter(c, (1230, 590, 650, 215), 'CE ARATĂ SENZORUL', ('%.1f' % (1.4 - 0.4 * k)).replace('.', ','), 'bar', 0.8 - 0.25 * k, RED, fa(u, 0.4, 0.48))
    text(c, '8 · SENZORUL: FUNINGINE ȘI ULEI', 1555, 870, 'anton', 34, RED, fa(u, 0.1, 0.2), 'c')
@F.shot(24, flags=(SCH,))
def s24(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.35), focus=(330, 330)): P = traseu(c, TS, t); ring(c, P['deb'], 80, t, fa(u, 0.1, 0.18))
    side(c, t, u, [('DEBITMETRUL', 'câtă masă de aer intră', YEL), ('DACĂ ARATĂ GREȘIT', 'calculatorul socotește greșit și EGR-ul, și motorina', RED)], r=RB, size=29)
@F.shot(25, 'W', flags=(SCH,))
def s25(c, t, u, d):
    tiles(c, u, [('DEBITMETRU NOU', 'piesă bună, schimbată degeaba', GREY, 'x'), ('EGR NOU', 'piesă bună, schimbată degeaba', GREY, 'x'), ('MAȘINA TOT NU TRAGE', 'aceeași eroare', RED, '!')])
    sch.engine_lamp(c, 1560, 850, 50, fa(u, 0.6, 0.68), math.sin(t * 6) > -0.4)

# ---- 6
@F.shot(26, flags=(SIM,))
def s26(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.2)):
        V = tb(c, ST_S, 'core', v=(0.525, 0.475, 0.42))
        for i, p in enumerate((CW, BRG, TWH)): ring(c, V.P(*p), 90, t, fa(u, 0.3 + 0.15 * i, 0.38 + 0.15 * i), RED)
    lab(c, V.P(*CW), 'PALETE LOVITE SAU ROASE', -40, -230, fa(u, 0.32, 0.4), RED); lab(c, V.P(*BRG), 'AX CU JOC MARE', 0, 230, fa(u, 0.47, 0.55), RED); lab(c, V.P(*TWH), 'ROȚI CARE AU ATINS CARCASA', 20, -230, fa(u, 0.62, 0.7), RED)
    side(c, t, u, [('9 · TURBINA', 'când este ea de vină, se vede pe piesă', RED)], r=RB, size=32)
@F.shot(27, 'W', flags=(SCH,))
def s27(c, t, u, d): tiles(c, u, [('ULEIUL', '', AMBER, '1'), ('UN CORP STRĂIN', '', AMBER, '2'), ('TEMPERATURA', '', AMBER, '3'), ('FĂRĂ RĂSPUNS', 'turbina următoare pățește la fel', RED, '?')], dt=0.18)

# ---- 7
@F.shot(28, 'W', flags=(SCH, ILU))
def s28(c, t, u, d):
    L = [('PRESIUNE CERUTĂ', '1,90 bar', GREEN), ('PRESIUNE MĂSURATĂ', '1,35 bar', RED), ('POZIȚIA ACTUATORULUI', '82 %', AMBER), ('MASA DE AER', '410 mg', WHITE), ('PRESIUNE DIFERENȚIALĂ', '34 mbar', WHITE)]
    n = 1 + int(fa(u, 0.1, 0.8) * 4.99); screen(c, (160, 280, 900, 560), 'VALORILE DIN DIAGNOZĂ (ILUSTRATIVE)', L[:n], fa(u, 0.03, 0.1), t)
    right(c, u, [('DE LA IEFTIN LA SCUMP', '', GREEN), ('ÎNTÂI SE CITESC VALORILE', '', YEL)], dt=0.3, size=32)
@F.shot(29, 'W', flags=(SCH,))
def s29(c, t, u, d):
    S = ((2, 'PROBA CU FUM, PE ADMISIE'), (3, 'VACUUMUL LA CAPSULĂ'), (4, 'CURSA ACTUATORULUI'), (7, 'CONTRAPRESIUNEA PE EVACUARE')); n = min(3, int(u * 4)); traseu(c, TW, t, hl=(S[n][0],), ok=tuple(s[0] for s in S[:n]))
    right(c, u, [(s[1], '', GREEN) for s in S], dt=0.25, t0=0.02, size=28, icon='ok')
@F.shot(30, flags=(SCH,))
def s30(c, t, u, d):
    k = fa(u, 0.3, 0.55)
    with clip(c, ST_S, zoom=(1.0, 1.15)): tb(c, ST_S, 'corew', v=(0.525, 0.475, 0.42), a=1 - k); tb(c, ST_S, 'core', v=(0.525, 0.475, 0.42), a=k)
    side(c, t, u, [('TURBINA SE DEMONTEAZĂ ULTIMA', '', YEL), ('SE DESFACE ȘI SE MĂSOARĂ', '', GREEN), ('NU SE SCHIMBĂ PE GHICITE', '', RED)], r=RB, size=29)
@F.shot(31, 'W', flags=(SCH,))
def s31(c, t, u, d):
    B4.flow(c, (60, 330, 1800, 300), [('PRESIUNE PUȚINĂ', AMBER), ('ARDERE PROASTĂ, FUNINGINE', RED), ('FILTRUL DE PARTICULE SE ÎNCARCĂ', RED), ('GEOMETRIA SE ÎNCLEIAZĂ', RED)], u, t0=0.2, dt=0.18)
    text(c, 'NU MERGE SUTE DE KILOMETRI ÎN AVARIE', 960, 760, 'anton', 54, YEL, fa(u, 0.05, 0.13), 'c')

# ---- 8
@F.shot(32, 'W', flags=(SCH,))
def s32(c, t, u, d):
    traseu(c, TW, t, ok=tuple(n for i, n in enumerate((1, 2, 3, 4, 5, 6, 7, 8)) if u > 0.3 + 0.07 * i))
    right(c, u, [('DIAGNOZĂ ÎNTÂI', 'nu direct o turbină', YEL), ('VALORILE', '', GREEN), ('TRASEUL DE AER · VACUUMUL', '', GREEN), ('ACTUATORUL · EVACUAREA', '', GREEN)], dt=0.2, size=28, icon='ok')
@F.shot(33, flags=(SCH, ILU))
def s33(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.15)):
        V = tb(c, ST_S, 'core', v=(0.525, 0.475, 0.42))
        for i, p in enumerate((CW, BRG, TWH)): ring(c, V.P(*p), 80, t, fa(u, 0.15 + 0.1 * i, 0.23 + 0.1 * i), GREEN)
    side(c, t, u, [('O RECONDIȚIONĂM', '', GREEN), ('O ECHILIBRĂM', '', GREEN), ('O REGLĂM PE BANC', '', GREEN)], r=RB, size=32, icon='ok')
@F.shot(34, 'W', flags=(SCH,))
def s34(c, t, u, d):
    B4.flow(c, (260, 330, 1400, 300), [('CAUZA', AMBER), ('TURBINA STRICATĂ A DOUA OARĂ', RED)], u, t0=0.05, dt=0.2); k = fa(u, 0.5, 0.6); cross(c, (960, 480), 70, k, GREEN, 20)
    text(c, 'REPARĂM ȘI CAUZA', 960, 780, 'anton', 64, GREEN, k, 'c')
@F.shot(35, 'F', title='')
def s35(c, t, u, d):
    k = fa(t, 0.0, 0.5) * (1 - fa(t, F.dur[-1] * 0.50, F.dur[-1] * 0.50 + 0.6))
    for i, s in enumerate(['DIAGNOSTICĂM TOT', 'de la piesa care dă simptomul', 'până la rezolvarea întregii probleme,', 'de la cap la coadă']):
        text(c, s, 960, 400 + i * 78 + (30 if i else 0), 'anton', 96 if i == 0 else 54, YEL if i == 0 else WHITE, k, 'c')
    end_card2(c, (t - F.dur[-1] * 0.50 - 0.4) / 3.0)


if __name__ == '__main__': F.main()
