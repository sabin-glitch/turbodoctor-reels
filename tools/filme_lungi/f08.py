# -*- coding: utf-8 -*-
"""Filmul 8: „Simptome EGR defect: supapa, răcitorul și de ce anularea nu rezolvă” (39 de rânduri).
Previzualizare landscape, voce de test. Supapa EGR, răcitorul, cilindrul și traseul gazelor sunt DESENE SCHEMATICE (aer.py); motorul, turbina
și filtrul de particule sunt planșe din modelele 3D. Depunerile, fisura, aburul și toate defectele sunt STĂRI SIMULATE."""
from flk import *
import f03 as B
import f04 as B4
import f06 as B6
import f07 as F7
from f03 import lab, side, rowtiles
from aer import *
from f01 import tiles, right, RB, R1, R2, TS, TW

F = Film(8)
VR = (150, 160, 930, 740); CR = (190, 300, 850, 460); CY = (330, 150, 570, 760); OILC = (230, 170, 50)


# ---- 0
@F.shot(1, 'W', flags=(SCH,))
def s1(c, t, u, d):
    k = fa(u, 0.25, 0.5); traseu(c, TW, t, egr=k, hl=(5,) if k > 0.5 else ())
    right(c, u, [('AER CURAT PE ADMISIE', '', AIR), ('GAZE ARSE, ÎNAPOI ÎN MOTOR', '', EGRC), ('PARE O GREȘEALĂ DE PROIECTARE', 'nu este', YEL)], dt=0.25, size=29)
@F.shot(2, flags=(SCH,))
def s2(c, t, u, d):
    with clip(c, ST_S): P = egrv(c, (80, 150, 520, 520), t, op=0.5 + 0.5 * math.sin(t * 1.2)); cooler(c, (680, 300, 440, 330), t)
    text(c, 'SUPAPA', 340, 740, 'anton', 40, YEL, fa(u, 0.1, 0.2), 'c'); text(c, 'RĂCITORUL', 900, 740, 'anton', 40, YEL, fa(u, 0.2, 0.3), 'c')
    side(c, t, u, [('SISTEMUL SE NUMEȘTE EGR', '', YEL), ('5 SIMPTOME DIFERITE', '', RED), ('UNUL ARATĂ CA O GARNITURĂ DE CHIULASĂ ARSĂ', '', AMBER)], r=RB, size=27)
@F.shot(3, flags=(SCH,))
def s3(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.2), focus=(620, 600)): egrv(c, VR, t, op=fa(u, 0.2, 0.6))
    side(c, t, u, [('DE CE EXISTĂ', '', YEL), ('CUM LUCREAZĂ', '', YEL), ('CUM SE STRICĂ', '', RED), ('DE CE SCOATEREA LUI NU REZOLVĂ', '', RED)], r=RB, size=28)

# ---- 1
@F.shot(4, flags=(SCH, ILU))
def s4(c, t, u, d):
    with clip(c, ST_S): p = cyl(c, CY, t, egr=0.0, hot=fa(u, 0.1, 0.5))
    B6.temp(c, R1, 1400 + 800 * fa(u, 0.1, 0.5), fa(u, 0.05, 0.12), 'TEMPERATURA FLĂCĂRII (ILUSTRATIV)')
    side(c, t, u, [('MULT AER, TEMPERATURI FOARTE MARI', '', FIRE_), ('AZOTUL SE LEAGĂ DE OXIGEN', 'apar oxizii de azot', RED)], r=R2, size=27)
FIRE_ = (255, 150, 60)
@F.shot(5, flags=(SCH, ILU))
def s5(c, t, u, d):
    k = fa(u, 0.15, 0.6)
    with clip(c, ST_S): cyl(c, CY, t, egr=0.5 * k, hot=1 - 0.55 * k)
    side(c, t, u, [('GAZELE ARSE NU MAI ARD A DOUA OARĂ', '', GREYG), ('IAU DIN LOCUL OXIGENULUI', '', AIR), ('TRAG CĂLDURĂ DIN FLACĂRĂ', 'flacără mai rece', GREEN)], r=RB, size=27)
@F.shot(6, 'W', flags=(SCH, ILU))
def s6(c, t, u, d):
    k = fa(u, 0.3, 0.8); sch.panel(c, (160, 235, 1000, 640), fa(u, 0.03, 0.1))
    for i, (s, f, colr) in enumerate((('FĂRĂ EGR', 1.0, RED), ('CU EGR', 1.0 - 0.5 * k, GREEN))):
        al = fa(u, 0.08 + 0.1 * i, 0.16 + 0.1 * i); xx = 330 + i * 420; hh = 440 * f; rrect(c, xx, 800 - hh, 240, hh, 12, colr, al); text(c, s, xx + 120, 850, 'anton', 36, WHITE, al, 'c', shadow=False)
    text(c, 'OXIZI DE AZOT', 660, 290, 'b', 24, SOFT, fa(u, 0.03, 0.1), 'c', shadow=False); text(c, '−%d %%' % round(50 * k), 870, 800 - 440 * (1 - 0.5 * k) - 20, 'anton', 60, GREEN, fa(u, 0.3, 0.4), 'c', shadow=False)
    right(c, u, [('TEMPERATURA DE VÂRF SCADE', '', GREEN), ('OXIZII DE AZOT SCAD', 'cu până la jumătate', GREEN)], dt=0.35, size=30)
@F.shot(7, 'W', flags=(SCH, ILU))
def s7(c, t, u, d):
    a = fa(u, 0.03, 0.1); r = (60, 235, 1140, 640); sch.panel(c, r, a); text(c, 'UNDE LUCREAZĂ EGR-UL', 90, 285, 'b', 24, SOFT, a, shadow=False)
    for i in range(8):
        for j in range(5):
            on = i <= 4 and j <= 2; al = a * fa(u, 0.1 + 0.03 * (i + j), 0.16 + 0.03 * (i + j)); x = 190 + i * 118; y = 720 - j * 92; rrect(c, x, y, 110, 84, 8, EGRC if on else (50, 58, 70), (0.85 if on else 0.6) * al)
    text(c, 'TURAȚIE →', 1130, 845, 'b', 22, SOFT, a, 'r', shadow=False); text(c, 'SARCINĂ ↑', 90, 330, 'b', 22, SOFT, a, shadow=False); text(c, '3.000', 780, 845, 'anton', 30, YEL, a, 'c', shadow=False); text(c, 'RALANTI', 245, 845, 'anton', 26, YEL, a, 'c', shadow=False)
    right(c, u, [('NU LUCREAZĂ TOT TIMPUL', '', YEL), ('RALANTI, SARCINI MICI ȘI MIJLOCII', 'până pe la 3.000 de rotații', EGRC), ('ACCELERAȚIA LA CAPĂT', 'se închide', WHITE)], dt=0.25, size=27)
@F.shot(8, flags=(SCH, ILU))
def s8(c, t, u, d):
    with clip(c, ST_S): cyl(c, CY, t, egr=0.5 * fa(u, 0.1, 0.5), hot=0.5)
    meter(c, R1, 'GAZE RECIRCULATE, DIN CE INTRĂ ÎN CILINDRI', '%d' % (50 * fa(u, 0.1, 0.5)), '%', 0.5 * fa(u, 0.1, 0.5), EGRC, fa(u, 0.05, 0.12))
    side(c, t, u, [('PÂNĂ LA JUMĂTATE', 'pot fi gaze recirculate', EGRC)], r=R2, size=32)

# ---- 2
@F.shot(9, flags=(SCH,))
def s9(c, t, u, d):
    with clip(c, ST_S): P = egrv(c, VR, t, op=0.5 + 0.5 * math.sin(t * 1.4))
    for i, (k, s, dx, dy) in enumerate((('taler', 'TALER', 240, 60), ('motor', 'MOTORAȘ ELECTRIC', -220, -60), ('senzor', 'SENZOR DE POZIȚIE', 120, -70))): ring(c, P[k], 60, t, fa(u, 0.3 + 0.15 * i, 0.38 + 0.15 * i) * (1 - fa(u, 0.42 + 0.15 * i, 0.5 + 0.15 * i))); lab(c, P[k], s, dx, dy, fa(u, 0.32 + 0.15 * i, 0.4 + 0.15 * i))
    side(c, t, u, [('TREI PIESE', '', YEL), ('SUPAPA EGR', 'dozează gazele', FIRE_)], r=RB, size=30)
@F.shot(10, flags=(SCH,))
def s10(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.15)): P = cooler(c, CR, t)
    lab(c, (CR[0] + 300, CR[1] + 60), 'GAZELE, PRIN ȚEVI SUBȚIRI', 60, -200, fa(u, 0.25, 0.33), FIRE_); lab(c, (CR[0] + 520, CR[1] + CR[3] - 20), 'LICHIDUL DE RĂCIRE, ÎN JUR', 60, 150, fa(u, 0.5, 0.58), COOL)
    side(c, t, u, [('RĂCITORUL EGR', 'un schimbător de căldură', YEL)], r=RB, size=32)
@F.shot(11, flags=(SCH,))
def s11(c, t, u, d):
    k = fa(u, 0.3, 0.6)
    with clip(c, ST_S):
        cooler(c, (190, 380, 850, 400), t, flow=1 - 0.85 * k); pts = [(160, 580), (130, 260), (1100, 260), (1070, 580)]
        for i in range(3): c.drawLine(*pts[i], *pts[i + 1], paint((40, 48, 60), 1.0, 26))
        stream(c, pts, t, n=int(14 * k) + 1, speed=170, color=GASC, w=6, jit=4, a=k, seed=9, sm=False); c.save(); c.rotate(-60 * k, 150, 470); rrect(c, 110, 462, 80, 16, 6, YEL, 1.0); c.restore()
    lab(c, (150, 470), 'CLAPETA DE OCOLIRE', 230, -330, fa(u, 0.2, 0.28)); B6.temp(c, R1, 20, fa(u, 0.1, 0.18), 'MOTOR RECE')
    side(c, t, u, [('PENTRU MOTORUL RECE', 'gazele ocolesc răcitorul', YEL)], r=R2, size=30)
@F.shot(12, flags=(SCH,))
def s12(c, t, u, d):
    k = fa(u, 0.25, 0.55)
    with clip(c, ST_S):
        rrect(c, 80, 420, 1070, 220, 20, (60, 68, 80), 1.0); rrect(c, 80, 450, 1070, 160, 0, DARK, 1.0); stream(c, [(80, 530), (1150, 530)], t, n=int(22 * (1 - 0.5 * k)), speed=200 * (1 - 0.4 * k), color=AIR, w=6, jit=50, seed=1, sm=False)
        c.save(); c.rotate(-90 + 55 * k, 450, 530); rrect(c, 372, 522, 156, 16, 6, YEL, 1.0); c.restore(); c.drawCircle(450, 530, 12, paint(MET, 1.0)); rrect(c, 700, 610, 110, 200, 0, DARK, 1.0)
        stream(c, [(755, 810), (755, 600), (900, 540), (1150, 540)], t, n=int(12 * k) + 1, speed=140, color=EGRC, w=6, jit=10, a=k, seed=2)
    lab(c, (450, 530), 'CLAPETA DE PE ADMISIE', -60, -260, fa(u, 0.1, 0.18)); lab(c, (755, 760), 'GAZE RECIRCULATE', 220, 60, fa(u, 0.4, 0.48), EGRC)
    side(c, t, u, [('SE ÎNCHIDE PUȚIN', '', YEL), ('FACE DEPRESIUNE', 'ajută gazele să intre', EGRC)], r=RB, size=30)
@F.shot(13, 'W', flags=(SCH,))
def s13(c, t, u, d):
    P = traseu(c, TW, t, egr=fa(u, 0.15, 0.3)); k = fa(u, 0.5, 0.65); q = P['dpf']; dd = P['deb']; pts = [(q[0] - 110, q[1]), (q[0] - 110, (q[1] + dd[1]) / 2), (dd[0] + 90, (q[1] + dd[1]) / 2), (dd[0] + 90, dd[1])]
    for i in range(3): c.drawLine(*pts[i], *pts[i + 1], paint(COOL, 0.3 * k, 10))
    stream(c, pts, t, n=10, speed=150, color=COOL, w=5, jit=3, a=k, seed=8, sm=False); note(c, 'ÎNALTĂ PRESIUNE', P['egr'][0] - 150, P['egr'][1] - 70, fa(u, 0.2, 0.3), EGRC, 26); note(c, 'JOASĂ PRESIUNE', dd[0] + 250, (q[1] + dd[1]) / 2 - 20, k, COOL, 26)
    right(c, u, [('EURO 6: ADESEA DOUĂ CIRCUITE', '', YEL), ('SCURT, DE ÎNALTĂ PRESIUNE', 'dinaintea turbinei', EGRC), ('LUNG, DE JOASĂ PRESIUNE', 'de după filtrul de particule', COOL)], dt=0.25, size=27)

# ---- 3
@F.shot(14, flags=(SCH, SIM))
def s14(c, t, u, d):
    with clip(c, ST_S): P = egrv(c, VR, t, op=0.8); dots(c, (VR[0], VR[1] + VR[3] * 0.44, VR[2], VR[3] * 0.44), t, n=50, color=(30, 26, 22), r=6, seed=7, drift=(60, -14), tw=False, a=fa(u, 0.1, 0.2))
    side(c, t, u, [('GAZELE ADUC FUNINGINE', '', GREYG), ('SINGURĂ, ESTE USCATĂ', 'și ar trece', GREEN)], r=RB, size=30)
@F.shot(15, flags=(SCH, SIM))
def s15(c, t, u, d):
    k = fa(u, 0.35, 0.9)
    with clip(c, ST_S):
        P = egrv(c, VR, t, op=0.8, soot=k); stream(c, [(VR[0] + VR[2], VR[1] + VR[3] * 0.40), (VR[0] + VR[2] * 0.8, VR[1] + VR[3] * 0.52), (VR[0] + VR[2] * 0.56, VR[1] + VR[3] * 0.6)], t, n=10, speed=70, color=OILC, w=6, jit=8, a=fa(u, 0.1, 0.2), seed=9)
    lab(c, (VR[0] + VR[2] * 0.85, VR[1] + VR[3] * 0.5), 'VAPORI DE ULEI', 40, -330, fa(u, 0.12, 0.2), OILC); lab(c, P['scaun'], 'PASTĂ LIPICIOASĂ', 250, 130, fa(u, 0.5, 0.58), RED)
    side(c, t, u, [('VAPORI DE ULEI', 'de la epurator și de la turbină', OILC), ('FUNINGINE + ULEI = PASTĂ', 'se coace pe supapă și în galerie', RED)], r=RB, size=28)
@F.shot(16, flags=(SCH, SIM))
def s16(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.15)): P = egrv(c, VR, t, op=0.3, soot=1.0)
    side(c, t, u, [('O SPUNE PRODUCĂTORUL SUPAPELOR', '', SOFT), ('SUPAPA EGR NU SE MURDĂREȘTE SINGURĂ', '', YEL), ('DE UNDE VINE MURDĂRIA?', '', RED)], r=RB, size=28)
@F.shot(17, 'W', flags=(SCH,))
def s17(c, t, u, d):
    its = [('EPURATOR', 'înfundat'), ('TURBINĂ', 'care dă ulei'), ('SEMERINGURI', 'de supape'), ('ULEI', 'nepotrivit sau peste nivel'), ('INJECTOARE', 'care ard prost')]
    for i, r in enumerate(rowtiles(5, 330, 360, gap=22)):
        al = sync(its[i][0], fa(u, 0.02 + 0.17 * i, 0.08 + 0.17 * i)); x, y, w, h = r
        if al <= 0: continue
        sch.panel(c, r, al); rrect(c, x, y, w, 10, 5, OILC if i < 4 else GREYG, al); text(c, its[i][0], x + w / 2, y + 150, 'anton', 40, YEL, al, 'c', shadow=False)
        for k, l in enumerate(wrap(its[i][1], 'sb', 26, w - 30)): text(c, l, x + w / 2, y + 225 + k * 34, 'sb', 26, WHITE, al, 'c', shadow=False)
@F.shot(18, 'W', flags=(SCH, ILU))
def s18(c, t, u, d):
    a = fa(u, 0.03, 0.1)
    for i in range(5): al = a * fa(u, 0.1 + 0.08 * i, 0.16 + 0.08 * i); x = 160 + i * 200; rrect(c, x, 520, 150, 16, 8, YEL, al); c.drawCircle(x, 528, 16, paint(WHITE, al)); c.drawCircle(x + 150, 528, 16, paint(WHITE, al))
    text(c, 'DRUMURI SCURTE', 620, 440, 'anton', 60, YEL, a, 'c'); B6.temp(c, (300, 620, 650, 215), 35 + 8 * math.sin(t), a, 'TEMPERATURA MOTORULUI')
    right(c, u, [('MOTOR RECE', 'EGR-ul lucrează mult', AMBER), ('DEPUNERILE NU APUCĂ SĂ SE USUCE', '', RED)], dt=0.35, size=30)

# ---- 4
@F.shot(19, flags=(SCH, SIM))
def s19(c, t, u, d):
    with clip(c, B4.L2): egrv(c, (60, 250, 525, 520), t, op=1.0, soot=0.6)
    with clip(c, B4.R2): cyl(c, (720, 200, 380, 660), t, egr=0.8, hot=0.25); dots(c, (760, 220, 300, 300), t, n=60, color=(30, 26, 22), r=8, seed=4, drift=(0, -20), tw=False)
    side(c, t, u, [('1 · RĂMÂNE DESCHISĂ', 'gaze arse și când are nevoie de aer', RED), ('FUM NEGRU · LIPSĂ DE PUTERE', '', RED), ('RALANTI NEREGULAT · SMUCITURI', '', AMBER)], r=RB, size=27)
@F.shot(20, flags=(SIM, ILU))
def s20(c, t, u, d):
    k = fa(u, 0.1, 0.8)
    with clip(c, ST_S, zoom=(1.1, 1.3), focus=(600, 600)): F7.filt(c, t, soot=k, gas=1.2)
    meter(c, R1, 'ÎNCĂRCAREA FILTRULUI DE PARTICULE', '%d' % (15 + 80 * k), '%', 0.15 + 0.8 * k, RED if k > 0.5 else AMBER, fa(u, 0.05, 0.12))
    side(c, t, u, [('FILTRUL SE ÎNCARCĂ MULT MAI REPEDE', '', RED)], r=R2, size=30)
@F.shot(21, flags=(SCH, SIM))
def s21(c, t, u, d):
    with clip(c, ST_S): P = egrv(c, VR, t, op=0.0, soot=0.8); cross(c, P['scaun'], 34, fa(u, 0.15, 0.23), RED, 10)
    sch.engine_lamp(c, 1330, 450, 70, fa(u, 0.45, 0.53), math.sin(t * 6) > -0.4); screen(c, (1440, 352, 440, 190), 'TESTER', [('COD', 'P0401', RED)], fa(u, 0.55, 0.63), t)
    side(c, t, u, [('2 · RĂMÂNE ÎNCHISĂ', 'sau canalul este înfundat', RED), ('NU SIMȚI NIMIC LA VOLAN', '', SOFT), ('DEBIT INSUFICIENT', '', AMBER)], r=(1230, 590, 650, 350), size=27)
@F.shot(22, flags=(SCH, ILU))
def s22(c, t, u, d):
    k = fa(u, 0.1, 0.5)
    with clip(c, ST_S): cyl(c, CY, t, egr=0.0, hot=0.5 + 0.5 * k)
    meter(c, R1, 'OXIZI DE AZOT', '%d' % (100 + 90 * k), '%', 0.5 + 0.45 * k, RED, fa(u, 0.05, 0.12)); meter(c, (1230, 590, 650, 215), 'CONSUMUL DE ADBLUE', '%d' % (100 + 60 * k), '%', 0.5 + 0.3 * k, AMBER, fa(u, 0.5, 0.58))
    text(c, 'ARDERE MAI FIERBINTE', 1555, 870, 'anton', 40, RED, fa(u, 0.1, 0.2), 'c')
@F.shot(23, flags=(SCH, SIM))
def s23(c, t, u, d):
    k = fa(u, 0.15, 0.6)
    with clip(c, ST_S, zoom=(1.0, 1.15)): cooler(c, CR, t, clog=k)
    screen(c, (1230, 352, 650, 190), 'TESTER', [('COD', 'P0401', RED)], fa(u, 0.6, 0.68), t)
    side(c, t, u, [('3 · RĂCITORUL ÎNFUNDAT', 'țevile subțiri se astupă', RED), ('ACEEAȘI EROARE', 'chiar cu o supapă nouă', AMBER)], r=(1230, 590, 650, 350), size=28)
@F.shot(24, flags=(SIM,))
def s24(c, t, u, d):
    with clip(c, ST_S, zoom=(1.1, 1.25), focus=(600, 600)): F7.filt(c, t, soot=0.9, burn=0.15 * (0.5 + 0.5 * math.sin(t * 3)), gas=0.8)
    side(c, t, u, [('LA MULTE MOTOARE', '', SOFT), ('FILTRUL DE PARTICULE NU SE MAI REGENEREAZĂ CUM TREBUIE', '', RED)], r=RB, size=28, icon='x')
@F.shot(25, flags=(SCH, SIM))
def s25(c, t, u, d):
    k = fa(u, 0.3, 0.5)
    with clip(c, ST_S, zoom=(1.0, 1.5), focus=(570, 500)): P = cooler(c, CR, t, crack=k); ring(c, P['fis'], 70, t, k, RED)
    lab(c, P['fis'], 'FISURĂ: LICHIDUL TRECE ÎN GAZE', 200, -230, fa(u, 0.4, 0.48), RED)
    side(c, t, u, [('4 · RĂCITORUL FISURAT', 'pe dinăuntru', RED), ('CEL CARE PĂCĂLEȘTE', '', AMBER)], r=RB, size=30)
@F.shot(26, 'W', flags=(SCH, ILU))
def s26(c, t, u, d):
    a = fa(u, 0.03, 0.1); k = fa(u, 0.15, 0.7); sch.panel(c, (60, 235, 560, 640), a); rrect(c, 220, 330, 240, 380, 40, (40, 46, 56), a); rrect(c, 220, 330, 240, 380, 40, LINE, a, 4); lv = 300 * (0.8 - 0.5 * k); rrect(c, 232, 698 - lv, 216, lv, 30, COOL, 0.8 * a)
    for s_, yy in (('MAX', 440), ('MIN', 610)): c.drawLine(440, yy, 500, yy, paint(WHITE, a, 3)); text(c, s_, 510, yy + 8, 'b', 22, WHITE, a, shadow=False)
    text(c, 'VASUL DE EXPANSIUNE', 340, 800, 'anton', 34, WHITE, a, 'c', shadow=False); sch.panel(c, (650, 235, 560, 640), a); rrect(c, 700, 560, 300, 50, 20, MET, a)
    stream(c, [(1000, 585), (1080, 540), (1150, 420), (1160, 300)], t, n=26, speed=90, color=(240, 240, 240), w=16, jit=40, a=0.7 * fa(u, 0.45, 0.55), seed=3); text(c, 'ABUR ALB PE EVACUARE', 930, 800, 'anton', 34, WHITE, a, 'c', shadow=False)
    right(c, u, [('NIVELUL SCADE', '', COOL), ('NICIO PATĂ SUB MAȘINĂ', '', AMBER), ('ABUR ALB, MIROS DULCEAG', '', WHITE)], dt=0.25, size=29)
@F.shot(27, flags=(SIM,))
def s27(c, t, u, d):
    with clip(c, ST_S): Q = B6.eng(c, t, 0.0); ring(c, Q(560, 520), 150, t, fa(u, 0.1, 0.18), AMBER)
    lab(c, Q(560, 520), 'GARNITURA DE CHIULASĂ?', 150, -200, fa(u, 0.12, 0.2), AMBER)
    side(c, t, u, [('ARATĂ EXACT CA O GARNITURĂ DE CHIULASĂ', '', AMBER), ('SE SCHIMBĂ GARNITURI ȘI CHIULASE', 'degeaba', RED)], r=RB, size=28, icon='x')
@F.shot(28, flags=(SIM, SCH))
def s28(c, t, u, d):
    with clip(c, B4.L2): F7.filt(c, t, soot=0.5, crack=fa(u, 0.2, 0.5), gas=0.5, rect=B4.L2)
    with clip(c, B4.R2): cyl(c, (720, 200, 380, 660), t, egr=0.2, hot=0.1, liquid=fa(u, 0.5, 0.8)); alarm(c, B4.R2, t, fa(u, 0.75, 0.9))
    side(c, t, u, [('LICHIDUL STRICĂ FILTRUL DE PARTICULE', '', RED), ('STRÂNS ÎN ADMISIE', 'poate bloca un cilindru', RED)], r=RB, size=28)
@F.shot(29, 'W', flags=(SCH,))
def s29(c, t, u, d):
    k = fa(u, 0.3, 0.8); text(c, ('%.1f' % (1.6 * k)).replace('.', ',') + ' MILIOANE', 960, 520, 'anton', 190, YEL, fa(u, 0.25, 0.33), 'c'); text(c, 'DE MAȘINI DIESEL, CHEMATE LA SERVICE', 960, 640, 'anton', 56, WHITE, fa(u, 0.4, 0.5), 'c')
    text(c, 'un singur constructor, pentru răcitorul EGR', 960, 720, 'sb', 34, SOFT, fa(u, 0.5, 0.6), 'c')
@F.shot(30, flags=(SCH, SIM))
def s30(c, t, u, d):
    b = ('motor', 'senzor', 'mufa')[min(2, int(u / 0.2))]
    with clip(c, ST_S): P = egrv(c, VR, t, op=0.5 + 0.5 * math.sin(t * 1.4), bad=b); ring(c, P[b], 70, t, 1.0, RED)
    side(c, t, u, [('5 · PARTEA ELECTRICĂ', '', RED), ('MOTORAȘUL · SENZORUL DE POZIȚIE · MUFA', '', AMBER), ('SUPAPA SE MIȘCĂ', 'dar calculatorul nu mai știe unde este', RED)], r=RB, size=27)

# ---- 5
@F.shot(31, flags=(SCH,))
def s31(c, t, u, d):
    with clip(c, ST_S): P = egrv(c, VR, t, op=0.2, soot=0.9, a=1 - 0.5 * fa(u, 0.3, 0.5)); k = fa(u, 0.3, 0.45); c.drawLine(VR[0] + 60, VR[1] + 60, VR[0] + 60 + (VR[2] - 120) * k, VR[1] + 60 + (VR[3] - 120) * k, paint(RED, 1.0, 18))
    side(c, t, u, [('DE CE SĂ NU-L SCOȚI?', '', YEL), ('EGR-UL NU ESTE CAUZA', '', RED), ('ESTE LOCUL ÎN CARE SE VEDE', '', AMBER)], r=RB, size=30)
@F.shot(32, 'W', flags=(SCH, SIM))
def s32(c, t, u, d):
    P = traseu(c, TW, t, dim=('egr',), hl=tuple(n for i, n in enumerate((8, 4, 7)) if u > 0.3 + 0.15 * i), bad=(8, 4, 7), dpfclog=fa(u, 0.6, 0.9)); cross(c, P['egr'], 40, fa(u, 0.05, 0.13), RED, 12)
    for i, k_ in enumerate(('adm', 'tur', 'dpf')): p = P[k_]; dots(c, (p[0] - 40, p[1] - 30, 80, 60), 0.0, n=int(50 * fa(u, 0.3 + 0.15 * i, 0.45 + 0.15 * i)), color=(12, 10, 8), r=6, seed=i, tw=False)
    right(c, u, [('ULEIUL ȘI FUNINGINEA VIN ÎN CONTINUARE', '', RED), ('ÎN GALERIE', '', AMBER), ('ÎN TURBINĂ', '', AMBER), ('ÎN FILTRUL DE PARTICULE', '', AMBER)], dt=0.18, size=27)
@F.shot(33, 'W', flags=(SCH,))
def s33(c, t, u, d):
    a = fa(u, 0.03, 0.1); C = (640, 540); N3 = (('CÂT AER INTRĂ', (260, 340)), ('TEMPERATURA GAZELOR', (1020, 340)), ('REGENERAREA FILTRULUI', (640, 800)))
    for i, (s_, p) in enumerate(N3):
        al = fa(u, 0.15 + 0.15 * i, 0.23 + 0.15 * i); c.drawLine(*C, *p, paint(RED if u > 0.7 else LINE, al, 5)); sch.pulse_line(c, [C, p], t, RED if u > 0.7 else YEL, al); rrect(c, p[0] - 190, p[1] - 44, 380, 88, 14, DARK, al); rrect(c, p[0] - 190, p[1] - 44, 380, 88, 14, RED if u > 0.7 else LINE, al, 3); text(c, s_, p[0], p[1] + 10, 'anton', 30, WHITE, al, 'c', shadow=False)
    rrect(c, C[0] - 100, C[1] - 50, 200, 100, 16, EGRC, a); text(c, 'EGR', C[0], C[1] + 18, 'anton', 50, INK, a, 'c', shadow=False); cross(c, C, 70, fa(u, 0.65, 0.72), RED, 14)
    right(c, u, [('CALCULATORUL ȚINE CONT DE EGR', 'în tot ce face', YEL), ('FĂRĂ EL', 'restul sistemelor lucrează pe valori greșite', RED)], dt=0.5, size=28)
@F.shot(34, 'W', flags=(SCH,))
def s34(c, t, u, d):
    a = fa(u, 0.05, 0.13); rrect(c, 560, 300, 800, 440, 24, (30, 60, 90), a); rrect(c, 560, 300, 800, 440, 24, LINE, a, 4); text(c, 'CERTIFICAT DE ÎNMATRICULARE', 960, 370, 'b', 28, SOFT, a, 'c', shadow=False)
    for i in range(5): rrect(c, 620, 420 + i * 56, 680 - 90 * (i % 3), 20, 8, (70, 100, 130), a)
    k = fa(u, 0.35, 0.45); c.save(); c.rotate(-12, 960, 520); rrect(c, 640, 460, 640, 120, 14, RED, 0.9 * k, 10); text(c, 'NU MAI CORESPUNDE OMOLOGĂRII', 960, 540, 'anton', 44, RED, k, 'c', shadow=False); c.restore()

# ---- 6
@F.shot(35, flags=(SCH,))
def s35(c, t, u, d):
    k = fa(u, 0.1, 0.5)
    with clip(c, B4.L2): egrv(c, (60, 250, 525, 520), t, op=0.5 + 0.5 * math.sin(t * 1.4), soot=1 - k)
    with clip(c, B4.R2): cooler(c, (680, 330, 450, 380), t, clog=1 - k)
    meter(c, R1, 'PROBA DE ETANȘEITATE A RĂCITORULUI', 'ȚINE', '', 0.9 * fa(u, 0.6, 0.9), GREEN, fa(u, 0.55, 0.63))
    side(c, t, u, [('SE DEMONTEAZĂ ȘI SE CURĂȚĂ', '', GREEN), ('O SUPAPĂ UZATĂ SE ÎNLOCUIEȘTE', '', YEL)], r=R2, size=28, icon='ok')
@F.shot(36, 'W', flags=(SCH,))
def s36(c, t, u, d): tiles(c, u, [('EPURATORUL', '', GREEN, 'ok'), ('TURBINA', '', GREEN, 'ok'), ('INJECTOARELE', '', GREEN, 'ok')], dt=0.2)

# ---- 7
@F.shot(37, flags=(SCH,))
def s37(c, t, u, d):
    with clip(c, B4.L2): egrv(c, (60, 250, 525, 520), t, op=0.5 + 0.5 * math.sin(t * 1.4))
    with clip(c, B4.R2): cooler(c, (680, 330, 450, 380), t)
    side(c, t, u, [('EGR + RĂCITOR + ADMISIE', 'curățate demontate', GREEN), ('VERIFICĂM DE UNDE VIN', 'uleiul și funinginea', YEL)], r=RB, size=29, icon='ok')
@F.shot(38, 'W', flags=(SCH, ILU))
def s38(c, t, u, d):
    steps(c, (160, 300, 1100, 560), [('CURĂȚARE PREVENTIVĂ', 'EGR, răcitor, admisie', GREEN), ('TURBINĂ', '', AMBER), ('FILTRU DE PARTICULE', '', RED)], u, t0=0.15, dt=0.2); text(c, 'trepte ilustrative, fără sume', 710, 900, 'sb', 22, SOFT, fa(u, 0.2, 0.3), 'c')
    facts(c, (1320, 320, 540, 500), [('PREVENTIV', 'o dată la 100.000 km', GREEN), ('COSTĂ MULT MAI PUȚIN', '', YEL)], u, t0=0.2, dt=0.4, size=30, icon='ok')
@F.shot(39, 'F', title='')
def s39(c, t, u, d):
    k = fa(t, 0.0, 0.5) * (1 - fa(t, F.dur[-1] * 0.50, F.dur[-1] * 0.50 + 0.6))
    for i, s in enumerate(['DIAGNOSTICĂM TOT', 'de la piesa care dă simptomul', 'până la rezolvarea întregii probleme,', 'de la cap la coadă']):
        text(c, s, 960, 400 + i * 78 + (30 if i else 0), 'anton', 96 if i == 0 else 54, YEL if i == 0 else WHITE, k, 'c')
    end_card2(c, (t - F.dur[-1] * 0.50 - 0.4) / 3.0)


if __name__ == '__main__': F.main()
