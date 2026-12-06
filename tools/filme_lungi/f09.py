# -*- coding: utf-8 -*-
"""Filmul 9: „Ulei și «smoală» în admisie: de unde vin depunerile și ce strică mai departe” (33 de rânduri).
Previzualizare landscape, voce de test. Galeria de admisie, epuratorul, clapetele, vârtejul și supapa EGR sunt DESENE SCHEMATICE (aer.py);
motorul, turbina și filtrul de particule sunt planșe din modelele 3D. Depunerile și toate defectele sunt STĂRI SIMULATE."""
from flk import *
import f03 as B
import f04 as B4
import f06 as B6
import f07 as F7
from f03 import lab, side, rowtiles
from aer import *
from f01 import tiles, right, RB, R1, R2, TS, TW, BRG, CW

F = Film(9)
GR = (110, 220, 980, 640); CV_ = (0.525, 0.475, 0.42)


# ---- 0
@F.shot(1, flags=(SCH, SIM))
def s1(c, t, u, d):
    with clip(c, ST_S, zoom=(1.5, 1.0), focus=(500, 420)): P = gal(c, GR, t, dep=fa(u, 0.05, 0.6), flap=0.6)
    side(c, t, u, [('GALERIA DE ADMISIE, LA 100.000 KM', '', YEL), ('AR TREBUI SĂ TREACĂ DOAR AER CURAT', '', AIR), ('ASTUPATĂ CU O PASTĂ NEAGRĂ', '', RED)], r=RB, size=27)
@F.shot(2, 'W', flags=(SCH,))
def s2(c, t, u, d):
    P = traseu(c, TW, t, egr=fa(u, 0.45, 0.6), ok=(1,), hl=(5,) if u > 0.6 else ()); m = P['mot']; q = P['deb']; pts = [(m[0] - 100, m[1]), (m[0] - 230, m[1]), (q[0] + 90, m[1] - 40), (q[0] + 90, q[1])]
    stream(c, pts + [P['com']], t, n=10, speed=110, color=OILV, w=4, jit=3, a=fa(u, 0.3, 0.4), seed=9, sm=False); note(c, '1 · ULEI', 420, 560, fa(u, 0.3, 0.4), OILV, 30); note(c, '2 · FUNINGINE', P['egr'][0] - 130, P['egr'][1] - 70, fa(u, 0.5, 0.6), GREYG, 30)
    right(c, u, [('NU A INTRAT PE LA FILTRUL DE AER', '', GREEN), ('MOTORUL ȘI-A FĂCUT-O SINGUR', '', YEL), ('DIN DOUĂ LUCRURI', 'pe care le trimite el însuși în admisie', WHITE)], dt=0.25, size=28)
@F.shot(3, flags=(SCH, SIM))
def s3(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.25), focus=(400, 420)): gal(c, GR, t, dep=0.7, flap=0.6, egr=0.5, oil=0.5)
    side(c, t, u, [('DE UNDE VIN', '', YEL), ('CE STRICĂ PE DRUM', '', RED), ('DE CE UN SPRAY NU REZOLVĂ', '', AMBER)], r=RB, size=30)

# ---- 1
@F.shot(4, flags=(SIM,))
def s4(c, t, u, d):
    with clip(c, ST_S):
        Q = B6.eng(c, t, 0.6); rg = B6.bath(c, Q, t, 0.62, 0.0)
        for i, x in enumerate((380, 500, 620, 740)): stream(c, [Q(x, 760), Q(x - 14, 1000), Q(x - 14, 1180)], t, n=4, speed=90, color=GREYG, w=4, jit=3, a=fa(u, 0.2, 0.3), seed=i, sm=False)
    lab(c, Q(366, 1000), 'PE LÂNGĂ SEGMENȚI, ÎN CARTER', -160, -330, fa(u, 0.25, 0.33), GREYG)
    side(c, t, u, [('PRIMA SURSĂ: ULEIUL', '', OILV), ('GAZELE DE CARTER', 'puțin gaz scapă la fiecare ardere', GREYG)], r=RB, size=30)
@F.shot(5, flags=(SCH,))
def s5(c, t, u, d):
    with clip(c, ST_S): P = epur(c, (330, 200, 520, 600), t)
    lab(c, P['intr'], 'GAZE DE CARTER', -40, -150, fa(u, 0.1, 0.18), GREYG); lab(c, P['ulei'], 'ULEIUL, ÎNAPOI ÎN BAIE', 230, 20, fa(u, 0.4, 0.48), OILV); lab(c, P['ies'], 'SPRE ADMISIE, ÎNAINTEA TURBINEI', 60, 150, fa(u, 0.6, 0.68), AIR)
    side(c, t, u, [('NU POT FI ARUNCATE AFARĂ', '', SOFT), ('EPURATORUL', 'le scoate uleiul', YEL)], r=RB, size=30)
@F.shot(6, flags=(SCH, SIM))
def s6(c, t, u, d):
    k = fa(u, 0.45, 0.8)
    with clip(c, ST_S): P = epur(c, (330, 200, 520, 600), t, clog=k)
    lab(c, P['ies'], 'CEAȚĂ FINĂ DE ULEI', 60, 150, fa(u, 0.1, 0.18), OILV)
    side(c, t, u, [('NICIUN EPURATOR NU SCOATE TOT', '', YEL), ('ÎNFUNDAT SAU CU MEMBRANA RUPTĂ', 'trece mult mai mult', RED)], r=RB, size=28)
@F.shot(7, flags=(SIM,))
def s7(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.15)):
        V = tb(c, ST_S, 'core', v=CV_); b = V.P(*BRG); p = V.P(0.415, 0.485); stream(c, [(b[0] - 60, b[1]), p, (p[0] - 150, p[1] - 20), (p[0] - 260, p[1] - 120)], t, n=10, speed=70, color=OILV, w=7, jit=6, a=fa(u, 0.15, 0.25), seed=8, sm=True); ring(c, p, 70, t, fa(u, 0.2, 0.28), RED)
    side(c, t, u, [('+ TURBINA', 'când returul sau presiunea din carter nu sunt în regulă', OILV), ('+ SEMERINGURILE DE SUPAPE', '', OILV)], r=RB, size=28)

# ---- 2
@F.shot(8, flags=(SCH,))
def s8(c, t, u, d):
    with clip(c, ST_S, zoom=(1.3, 1.5), focus=(330, 330)): P = gal(c, GR, t, egr=fa(u, 0.1, 0.3), flap=0.6); ring(c, P['egr'], 70, t, fa(u, 0.15, 0.23))
    lab(c, P['egr'], 'GURA EGR', 220, -40, fa(u, 0.17, 0.25))
    side(c, t, u, [('A DOUA SURSĂ: FUNINGINEA', '', GREYG), ('VINE PE LA EGR', 'cu gazele arse trimise înapoi', YEL)], r=RB, size=30)
@F.shot(9, flags=(SCH,))
def s9(c, t, u, d):
    k = u > 0.5
    with clip(c, ST_S): gal(c, GR, t, egr=1.0 if k else 0.0, oil=0.0 if k else 1.0, flap=0.6)
    text(c, 'FUNINGINEA SINGURĂ: TRECE ȘI ARDE' if k else 'ULEIUL SINGUR: S-AR SCURGE', 615, 900, 'anton', 36, GREYG if k else OILV, 1.0, 'c')
    side(c, t, u, [('SEPARAT', 'niciuna nu ar fi o problemă', GREEN)], r=RB, size=34, icon='ok')
@F.shot(10, flags=(SCH, SIM))
def s10(c, t, u, d):
    k = fa(u, 0.15, 0.9)
    with clip(c, ST_S, zoom=(1.2, 1.35), focus=(380, 380)): P = gal(c, GR, t, dep=k, egr=1.0, oil=1.0, flap=0.6); ring(c, P['mix'], 80, t, fa(u, 0.3, 0.38), RED)
    lab(c, P['mix'], 'AICI SE ÎNTÂLNESC', 200, 260, fa(u, 0.32, 0.4), RED); B6.temp(c, R1, 60 + 60 * k, fa(u, 0.1, 0.18), 'CĂLDURA O COACE (ILUSTRATIV)')
    side(c, t, u, [('ULEI + FUNINGINE + CĂLDURĂ', '', RED), ('O PASTĂ, STRAT PESTE STRAT', '', WHITE)], r=R2, size=29)

# ---- 3
@F.shot(11, flags=(SCH,))
def s11(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.5), focus=(560, 620)): P = gal(c, GR, t, flap=0.5 + 0.5 * math.sin(t * 1.5)); ring(c, P['flap'], 60, t, fa(u, 0.4, 0.48))
    lab(c, P['flap'], 'CLAPETA', 220, 60, fa(u, 0.42, 0.5))
    side(c, t, u, [('CE STRICĂ? ÎNTÂI, CLAPETELE', '', RED), ('DOUĂ CANALE PE CILINDRU', 'pe unul stă o clapetă', YEL)], r=RB, size=29)
@F.shot(12, flags=(SCH,))
def s12(c, t, u, d):
    with clip(c, ST_S): swirl(c, 615, 530, 330, t, 1.0)
    side(c, t, u, [('TURAȚIE MICĂ: UN CANAL ÎNCHIS', '', YEL), ('AERUL SE ÎNVÂRTE CA UN VÂRTEJ', '', AIR), ('AMESTEC MAI BUN, MAI PUȚIN FUM', '', GREEN)], r=RB, size=28, icon='ok')
@F.shot(13, flags=(SCH,))
def s13(c, t, u, d):
    k = fa(u, 0.1, 0.4)
    with clip(c, B4.L2): gal(c, (60, 300, 525, 420), t, flap=k)
    with clip(c, B4.R2): swirl(c, 908, 530, 230, t, 1.0 - k)
    side(c, t, u, [('TURAȚIE MARE', 'clapeta se deschide', YEL), ('CÂT MAI MULT AER', '', AIR)], r=RB, size=32)
@F.shot(14, flags=(SCH, SIM))
def s14(c, t, u, d):
    k = fa(u, 0.35, 0.7)
    with clip(c, ST_S): P = gal(c, GR, t, dep=0.8 * k, flap=0.3 + 0.3 * (1 - k) * math.sin(t * 2), stuck=k > 0.8, egr=0.5, oil=0.5); ring(c, P['act'], 70, t, fa(u, 0.1, 0.18))
    lab(c, P['act'], 'UN SINGUR ACTUATOR', -200, 120, fa(u, 0.12, 0.2)); sch.engine_lamp(c, 1555, 430, 80, fa(u, 0.75, 0.82), math.sin(t * 6) > -0.4)
    side(c, t, u, [('LEGATE ÎNTRE ELE', 'cu o tijă comună', YEL), ('PASTA LE ÎNȚEPENEȘTE', 'calculatorul dă eroare', RED)], r=(1230, 560, 650, 380), size=29)
@F.shot(15, flags=(SCH, SIM, ILU))
def s15(c, t, u, d):
    k = u > 0.5
    with clip(c, ST_S): gal(c, GR, t, dep=0.5, flap=1.0 if k else 0.0, stuck=True)
    a = fa(u, 0.05, 0.12); sch.panel(c, (1230, 352, 650, 330), a); g = (1290, 400, 540, 220); axes(c, g, 'TURAȚIE →', 'PUTERE', a); curve(c, g, [(0, 0.15), (0.4, 0.6), (0.7, 0.85), (1.0, 0.9)], SOFT, a * 0.7, 1.0, 3)
    curve(c, g, [(0, 0.15), (0.4, 0.58), (0.7, 0.6), (1.0, 0.45)] if not k else [(0, 0.08), (0.4, 0.5), (0.7, 0.84), (1.0, 0.9)], RED, a, 1.0)
    text(c, 'RĂMASE DESCHISE: FUMEGĂ JOS, ÎNCARCĂ FILTRUL' if k else 'RĂMASE ÎNCHISE: SE SUFOCĂ LA TURAȚIE MARE', 1555, 760, 'anton', 28, RED, 1.0, 'c')
@F.shot(16, flags=(SCH, SIM))
def s16(c, t, u, d):
    with clip(c, ST_S, zoom=(1.2, 1.5), focus=(700, 600)): P = gal(c, GR, t, dep=0.6, flap=0.4 + 0.1 * math.sin(t * 9), stuck=True, rodbad=1.0); ring(c, P['flap'], 60, t, fa(u, 0.2, 0.28), RED)
    side(c, t, u, [('FORȚATE ANI DE ZILE PRIN DEPUNERI', '', AMBER), ('TIJA CAPĂTĂ JOC', '', RED), ('AXUL SE RUPE', '', RED)], r=RB, size=29, icon='x')
@F.shot(17, flags=(SCH, SIM))
def s17(c, t, u, d):
    with clip(c, B4.L2): gal(c, (60, 300, 525, 420), t, flaps=False)
    with clip(c, B4.R2): swirl(c, 908, 530, 230, t, 0.0); dots(c, (700, 320, 420, 420), t, n=int(70 * fa(u, 0.3, 0.6)), color=(30, 26, 22), r=8, seed=4, drift=(0, -20), tw=False)
    side(c, t, u, [('ANULAREA NU ESTE O SOLUȚIE', '', RED), ('MOTORUL A FOST REGLAT SĂ MEARGĂ CU ELE', '', YEL)], r=RB, size=29, icon='x')

# ---- 4
@F.shot(18, flags=(SCH, SIM, ILU))
def s18(c, t, u, d):
    k = fa(u, 0.1, 0.5)
    with clip(c, B4.L2): gal(c, (60, 300, 525, 420), t, dep=k, flap=1.0)
    with clip(c, B4.R2): cyl(c, (720, 200, 380, 660), t, egr=0.3, hot=0.5 + 0.4 * k); dots(c, (760, 220, 300, 300), t, n=int(60 * k), color=(30, 26, 22), r=8, seed=4, drift=(0, -20), tw=False)
    meter(c, R1, 'AER ÎN CILINDRI', '%d' % (100 - 40 * k), '%', 1 - 0.4 * k, RED if k > 0.5 else AMBER, fa(u, 0.05, 0.12))
    side(c, t, u, [('MAI PUȚIN AER, ACEEAȘI MOTORINĂ', '', RED), ('FUM · FUNINGINE · GAZE MAI FIERBINȚI', '', AMBER)], r=R2, size=27)
@F.shot(19, flags=(SCH, SIM, ILU))
def s19(c, t, u, d):
    D = (0.9, 0.3, 0.7, 0.15); k = fa(u, 0.1, 0.5)
    with clip(c, ST_S): P = gal(c, GR, t, deps=[x * k for x in D], flap=1.0)
    for i, p in enumerate(P['r']): text(c, '%d %%' % (100 - 75 * D[i] * k), p[0], GR[1] + GR[3] + 50, 'anton', 40, RED if D[i] > 0.5 else GREEN, fa(u, 0.3, 0.4), 'c')
    side(c, t, u, [('DEPUNERILE NU SE AȘAZĂ EGAL', '', YEL), ('CILINDRI INEGALI', 'motorul merge aspru', RED)], r=RB, size=30)
@F.shot(20, flags=(SCH, SIM, ILU))
def s20(c, t, u, d):
    k = fa(u, 0.2, 0.6)
    with clip(c, ST_S, zoom=(1.2, 1.6), focus=(700, 300)): P = gal(c, GR, t, dep=0.6, flap=1.0); p = P['senz']; dots(c, (p[0] - 30, p[1] + 20, 60, 50), 0.0, n=int(60 * k), color=PASTE, r=6, seed=3, tw=False); ring(c, p, 60, t, fa(u, 0.1, 0.18), RED)
    lab(c, p, 'SENZORUL DE PRESIUNE', 200, -60, fa(u, 0.12, 0.2), RED)
    meter(c, R1, 'CE ARATĂ SENZORUL', ('%.1f' % (1.4 - 0.4 * k)).replace('.', ','), 'bar', 0.8 - 0.25 * k, RED, fa(u, 0.3, 0.38))
    side(c, t, u, [('CITEȘTE GREȘIT', '', RED), ('TURBINA ȘI EGR-UL', 'reglate după o valoare falsă', AMBER)], r=R2, size=29)
@F.shot(21, flags=(SCH, SIM))
def s21(c, t, u, d):
    with clip(c, ST_S): egrv(c, (150, 160, 930, 740), t, op=0.3, soot=fa(u, 0.1, 0.6))
    side(c, t, u, [('SUPAPA EGR', '', RED), ('CLAPETA DE PE ADMISIE', '', RED), ('SE ÎNCLEIAZĂ ÎN ACEEAȘI PASTĂ', '', WHITE)], r=RB, size=30)
@F.shot(22, 'W', flags=(SCH, SIM))
def s22(c, t, u, d):
    k = fa(u, 0.3, 0.6); traseu(c, TW, t, hl=tuple(n for i, n in enumerate((8, 7, 9)) if u > 0.1 + 0.25 * i), bad=(8, 7, 9), dpfclog=k)
    B4.flow(c, (1268, 300, 604, 0), [], u) if False else None
    right(c, u, [('FUNINGINEA ÎN PLUS', 'încarcă filtrul de particule', AMBER), ('FILTRUL PLIN', 'ridică presiunea pe evacuare', RED), ('PRESIUNEA ACEEA', 'lovește turbina', RED)], dt=0.25, size=28)
@F.shot(23, flags=(SIM,))
def s23(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.2)): V = tb(c, ST_S, 'core', v=CV_); b = V.P(*BRG); dots(c, (b[0] - 60, b[1] - 40, 190, 80), 0.0, n=int(140 * fa(u, 0.2, 0.6)), color=(20, 16, 12), r=6, seed=3, tw=False); ring(c, b, 110, t, fa(u, 0.2, 0.28), RED)
    side(c, t, u, [('O CURĂȚARE DE ADMISIE AMÂNATĂ', '', AMBER), ('AJUNGE SĂ COSTE O TURBINĂ', '', RED)], r=RB, size=30)

# ---- 5
@F.shot(24, flags=(SCH, SIM))
def s24(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.15)): gal(c, GR, t, dep=0.9, flap=0.5, air=0.0)
    side(c, t, u, [('SE CURĂȚĂ DEMONTATĂ', '', GREEN), ('DEPUNERILE COAPTE NU SE DIZOLVĂ', 'cu un spray tras pe admisie, cu motorul pornit', RED)], r=RB, size=28)
@F.shot(25, flags=(SCH, SIM))
def s25(c, t, u, d):
    k = fa(u, 0.45, 0.9)
    with clip(c, ST_S):
        P = gal(c, GR, t, dep=0.85, flap=0.5); stream(c, [(GR[0] - 30, GR[1] + GR[3] * 0.2), (GR[0] + GR[2] * 0.5, GR[1] + GR[3] * 0.2)], t, n=14, speed=200, color=(200, 235, 255), w=5, jit=22, a=fa(u, 0.1, 0.2) * (1 - fa(u, 0.4, 0.5)), seed=7, sm=False)
        p0 = P['r'][1]; py = GR[1] + GR[3] * (0.34 + 0.7 * k); rrect(c, p0[0] - 44, py, 34, 26, 6, (40, 34, 28), fa(u, 0.42, 0.5)); ring(c, (p0[0] - 27, py + 13), 50, t, fa(u, 0.45, 0.55), RED)
    lab(c, (p0[0] - 27, GR[1] + GR[3] * 0.6), 'O BUCATĂ DESPRINSĂ', 240, 80, fa(u, 0.5, 0.58), RED)
    side(c, t, u, [('SPRAY-UL ÎNMOAIE STRATUL DE DEASUPRA', '', AMBER), ('SUB O SUPAPĂ SAU ÎN TURBINĂ', 'în cel mai rău caz', RED)], r=RB, size=28)
@F.shot(26, flags=(SCH,))
def s26(c, t, u, d):
    k = fa(u, 0.1, 0.6)
    with clip(c, ST_S): P = gal(c, GR, t, dep=0.9 * (1 - k), flap=0.5 + 0.5 * math.sin(t * 1.5) * k)
    for i, p in enumerate(P['r']): badge(c, (p[0], GR[1] + GR[3] + 40), 'ok', GREEN, fa(u, 0.6 + 0.07 * i, 0.66 + 0.07 * i), 22)
    side(c, t, u, [('CURĂȚATĂ PÂNĂ LA METAL', '', GREEN), ('CLAPETELE, VERIFICATE UNA CÂTE UNA', '', GREEN), ('ȘI CANALELE DIN CHIULASĂ', '', GREEN)], r=RB, size=28, icon='ok')
@F.shot(27, flags=(SCH,))
def s27(c, t, u, d):
    k = fa(u, 0.1, 0.6)
    with clip(c, B4.L2): egrv(c, (60, 250, 525, 520), t, op=0.5 + 0.5 * math.sin(t * 1.4), soot=1 - k)
    with clip(c, B4.R2): cooler(c, (680, 330, 450, 380), t, clog=1 - k)
    side(c, t, u, [('TOT ATUNCI: SUPAPA EGR ȘI RĂCITORUL', '', GREEN), ('ALTFEL GALERIA SE MURDĂREȘTE LA LOC', '', AMBER)], r=RB, size=28)

# ---- 6
@F.shot(28, flags=(SIM, ILU))
def s28(c, t, u, d):
    k = fa(u, 0.55, 0.85)
    with clip(c, ST_S): Q = B6.eng(c, t, 0.6); B6.bath(c, Q, t, 0.62, 0.3 * k)
    side(c, t, u, [('ULEI BUN, SCHIMBAT LA TIMP', '', GREEN), ('NIVEL CORECT', '', GREEN), ('PESTE MAXIM', 'mai mult ulei în admisie', RED)], r=RB, size=30)
@F.shot(29, flags=(SCH,))
def s29(c, t, u, d):
    with clip(c, ST_S): rrect(c, 180, 170, 870, 150, 30, (60, 68, 80), 1.0); text(c, 'CAPACUL DE CHIULASĂ', 615, 260, 'anton', 44, WHITE, fa(u, 0.3, 0.4), 'c', shadow=False); P = epur(c, (400, 330, 430, 520), t)
    side(c, t, u, [('EPURATORUL', 'verificat și schimbat când este cazul', GREEN), ('LA MULTE MOTOARE', 'stă în capacul de chiulasă și se schimbă cu tot cu capac', YEL)], r=RB, size=27)
@F.shot(30, 'W', flags=(SCH, ILU))
def s30(c, t, u, d):
    a = fa(u, 0.03, 0.1); k = fa(u, 0.1, 0.9); rrect(c, 160, 520, 1000, 16, 8, (60, 68, 80), a); rrect(c, 160, 520, 1000 * k, 16, 8, GREEN, a); c.drawCircle(160 + 1000 * k, 528, 22, paint(WHITE, a))
    text(c, 'DRUM LUNG, MOTOR CALD', 660, 440, 'anton', 60, GREEN, a, 'c'); B6.temp(c, (340, 620, 650, 215), 40 + 50 * k, a, 'TEMPERATURA MOTORULUI')
    right(c, u, [('DIN CÂND ÎN CÂND', '', GREEN), ('DRUMURILE SCURTE, LA RECE', 'fac cele mai multe depuneri', RED)], dt=0.4, size=30)

# ---- 7
@F.shot(31, flags=(SCH,))
def s31(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.15)): gal(c, GR, t, flap=0.5 + 0.5 * math.sin(t * 1.5), egr=0.4)
    side(c, t, u, [('ADMISIA, CURĂȚATĂ DEMONTATĂ', 'împreună cu EGR-ul și răcitorul lui', GREEN), ('O DATĂ LA 100.000 KM', 'recomandarea noastră', YEL)], r=RB, size=29, icon='ok')
@F.shot(32, 'W', flags=(SCH,))
def s32(c, t, u, d):
    tiles(c, u, [('EPURATORUL', '', GREEN, 'ok'), ('TURBINA', '', GREEN, 'ok'), ('INJECTOARELE', '', GREEN, 'ok')], h=420, dt=0.15); text(c, 'ALTFEL CURĂȚĂM ACEEAȘI GALERIE DIN NOU PESTE UN AN', 960, 800, 'anton', 44, YEL, fa(u, 0.55, 0.65), 'c')
@F.shot(33, 'F', title='')
def s33(c, t, u, d):
    k = fa(t, 0.0, 0.5) * (1 - fa(t, F.dur[-1] * 0.50, F.dur[-1] * 0.50 + 0.6))
    for i, s in enumerate(['DIAGNOSTICĂM TOT', 'de la piesa care dă simptomul', 'până la rezolvarea întregii probleme,', 'de la cap la coadă']):
        text(c, s, 960, 400 + i * 78 + (30 if i else 0), 'anton', 96 if i == 0 else 54, YEL if i == 0 else WHITE, k, 'c')
    end_card2(c, (t - F.dur[-1] * 0.50 - 0.4) / 3.0)


if __name__ == '__main__': F.main()
