# -*- coding: utf-8 -*-
"""Filmul 5: „Simptome pompă de înaltă presiune defectă: cum face 2.000 de bari și de ce face pilitură” (35 de rânduri).
Previzualizare landscape, voce de test. Planșe: bucla pompei de înaltă presiune (blender_motor4, B), rezervorul și filtrul (blender_rezervor),
rampa, supapa de comandă a injectorului. Pilitura, pelicula, rugina, aerul, apa, tachetul rotit și toate panourile sunt desenate la montaj."""
from flk import *
import f03 as B
import f04 as B4
from f03 import lab, side, rowtiles, PMP, DOZ

F = Film(5)
CHIP = (240, 232, 200); WAT = (120, 200, 255); RUST = (190, 96, 40); GAS = (120, 230, 140)
ROL = (547, 1000); CAMC = (547, 1120); TAC = (547, 930); PLG = (547, 760); INL = (547, 450); MAC = (300, 800, 500, 365)
RB = (1230, 352, 650, 500); R1 = (1230, 352, 650, 215); R2 = (1230, 590, 650, 330)
BALL = B.CIF['valve']['anch']['ball']; FX = B.RZ['F']['fx']


def pump(c, t, speed=0.6, rect=ST_S, src=PMP, a=1.0): return loop(c, rect, 'B_pompa_inalta', t, src, speed=speed, a=a)
def glit(c, region, t, n=60, a=1.0, seed=1, drift=(6, 10)):
    """pilitura: puncte mici care sclipesc (STARE SIMULATĂ)."""
    dots(c, region, t, n=n, color=CHIP, r=3.4, seed=seed, drift=drift, a=a); dots(c, region, t * 1.7, n=max(1, n // 5), color=WHITE, r=5.0, seed=seed + 7, drift=drift, a=a)
def box(Q, x0, y0, x1, y1): p0 = Q(x0, y0); p1 = Q(x1, y1); return (p0[0], p0[1], p1[0] - p0[0], p1[1] - p0[1])
def topview(c, r, ang, a=1.0, bad=False, t=0.0):
    """tachetul văzut de sus: rola față de axul camei (DESEN SCHEMATIC)."""
    x, y, w, h = r; sch.panel(c, r, a); text(c, 'TACHETUL, VĂZUT DE SUS', x + 22, y + 38, 'b', 22, SOFT, a, shadow=False); cx, cy = x + w / 2, y + h / 2 + 20; R = min(w, h) * 0.30
    c.drawLine(x + 40, cy, x + w - 40, cy, paint(LINE, a, 3)); text(c, 'AXUL CAMEI', x + w - 44, cy - 14, 'b', 18, SOFT, a, 'r', shadow=False)
    c.drawCircle(cx, cy, R, paint((40, 46, 56), a)); c.drawCircle(cx, cy, R, paint(RED if bad else WHITE, a, 5))
    c.save(); c.rotate(ang, cx, cy); rrect(c, cx - R * 0.22, cy - R * 0.78, R * 0.44, R * 1.56, 12, RED if bad else YEL, a); c.restore()
    text(c, 'ROLA', cx, y + h - 24, 'anton', 30, RED if bad else YEL, a, 'c', shadow=False)
def bars2(c, r, items, u, a=1.0):
    x, y, w, h = r; n = len(items); bw = w / n * 0.5
    for i, (s, f, colr, lbl) in enumerate(items):
        al = a * fa(u, 0.1 + 0.25 * i, 0.2 + 0.25 * i); xx = x + w * (i + 0.5) / n - bw / 2; hh = (h - 120) * f * (0.2 + 0.8 * al)
        if al <= 0: continue
        rrect(c, xx, y + h - 70 - hh, bw, hh, 12, colr, al); text(c, lbl, xx + bw / 2, y + h - 90 - hh, 'anton', 44, colr, al, 'c', shadow=False)
        for k, l in enumerate(wrap(s, 'anton', 32, w / n - 30)): text(c, l, xx + bw / 2, y + h - 26 + k * 36, 'anton', 32, WHITE, al, 'c', shadow=False)


# ---- 0 · Cârligul
@F.shot(1, flags=(SIM,))
def s1(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.5), focus=(600, 640)):
        V = B.filt(c, ST_S, t, flow=0.25); p0 = V.M(FX - 44, 118); p1 = V.M(FX + 44, 44); glit(c, (p0[0], p0[1], p1[0] - p0[0], p1[1] - p0[1]), t, n=int(140 * fa(u, 0.15, 0.5)))
    lab(c, ((p0[0] + p1[0]) / 2, p1[1] - 40), 'PILITURĂ', 240, -40, fa(u, 0.5, 0.58), RED)
    side(c, t, u, [('MOTORUL S-A OPRIT ÎN MERS', '', RED), ('ÎN FILTRUL DE MOTORINĂ SCLIPEȘTE CEVA', '', CHIP), ('VINE DIN POMPA DE ÎNALTĂ PRESIUNE', '', YEL)], r=RB, size=27)
@F.shot(2, 'W', flags=(SCH, SIM))
def s2(c, t, u, d):
    k = fa(u, 0.2, 0.9); n = int(k * 6.99); circuit(c, (60, 225, 1180, 700), t, big=True, names=True, specks=1.5 * k, hl=tuple(range(1, n + 1)))
    facts(c, (1268, 240, 604, 600), [('NU MAI REPARI O POMPĂ', '', RED), ('REPARI UN SISTEM ÎNTREG', 'rezervor, conducte, rampă, injectoare', YEL)], u, t0=0.1, dt=0.4, size=30)
@F.shot(3)
def s3(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.3), focus=(620, 620)): Q = pump(c, t, 0.6)
    side(c, t, u, [('CUM LUCREAZĂ', '', YEL), ('DE CE SE ROADE SINGURĂ', '', RED), ('CE O ȚINE ÎN VIAȚĂ', '', GREEN)], r=RB, size=30, hl=(3,))

# ---- 1 · Ce face pompa
@F.shot(4, flags=(ILU,))
def s4(c, t, u, d):
    with clip(c, ST_S):
        Q = pump(c, t, 0.6); stream(c, [Q(547, 330), Q(*INL), Q(547, 560)], t, n=8, speed=90, color=WAT, w=5, jit=3, a=fa(u, 0.1, 0.2), seed=1, sm=False)
        stream(c, [Q(520, 566), Q(*DOZ), Q(330, 566)], t, n=8, speed=160, color=HP, w=5, jit=3, a=fa(u, 0.4, 0.5), seed=2, sm=False)
    lab(c, Q(*INL), 'INTRĂ', 190, -60, fa(u, 0.12, 0.2), WAT); lab(c, Q(380, 566), 'IESE, SPRE RAMPĂ', -60, -200, fa(u, 0.42, 0.5), HP)
    meter(c, R1, 'LA INTRARE', '5', 'bar', 0.04, LP, fa(u, 0.1, 0.18)); k = fa(u, 0.45, 0.9); meter(c, (1230, 590, 650, 215), 'LA IEȘIRE', '%d' % (5 + 1195 * k), 'bar', 0.04 + 0.6 * k, HP, fa(u, 0.4, 0.48))
@F.shot(5, 'W', flags=(SCH,))
def s5(c, t, u, d):
    a = fa(u, 0.03, 0.1); L = (60, 235, 860, 620); R = (1000, 235, 860, 620); sch.panel(c, L, a); sch.panel(c, R, a)
    rrect(c, 400, 330, 180, 400, 80, (60, 120, 200), a); rrect(c, 455, 290, 70, 60, 10, (150, 160, 175), a); text(c, 'BUTELIE DE SCAFANDRU', 490, 790, 'anton', 36, WHITE, a, 'c', shadow=False); text(c, '200 bar', 490, 560, 'anton', 44, WHITE, a, 'c', shadow=False)
    with clip(c, (1012, 247, 836, 420), False): B.rail(c, (1012, 247, 836, 420), t)
    k = fa(u, 0.35, 0.85); text(c, '%d bar' % (200 + 1800 * k), 1430, 760, 'anton', 80, HP, a, 'c', shadow=False); text(c, 'RAMPA DE INJECȚIE', 1430, 820, 'anton', 36, WHITE, a, 'c', shadow=False)
    text(c, '× 10', 960, 560, 'anton', 90, YEL, fa(u, 0.6, 0.7), 'c')
@F.shot(6)
def s6(c, t, u, d):
    with clip(c, ST_S, zoom=(1.15, 1.3), focus=(620, 620)):
        Q = pump(c, t, 0.45)
        for i, p in enumerate((CAMC, ROL, PLG)): ring(c, Q(*p), 50, t, fa(u, 0.12 + 0.25 * i, 0.2 + 0.25 * i) * (1 - fa(u, 0.3 + 0.25 * i, 0.4 + 0.25 * i)))
    lab(c, Q(*CAMC), 'CAMĂ', 200, 60, fa(u, 0.12, 0.2)); lab(c, Q(*ROL), 'TACHET CU ROLĂ', 220, -10, fa(u, 0.37, 0.45)); lab(c, Q(*PLG), 'PISTONAȘ', 200, -60, fa(u, 0.62, 0.7))
    side(c, t, u, [('ROLA SE ROSTOGOLEȘTE PE CAMĂ', '', YEL)], r=(1230, 352, 650, 200), size=28, hl=(3,))
@F.shot(7)
def s7(c, t, u, d):
    with clip(c, ST_S):
        Q = pump(c, t, 0.3); stream(c, [Q(547, 330), Q(*INL), Q(547, 560)], t, n=8, speed=90, color=WAT, w=5, jit=3, a=fa(u, 0.05, 0.15), seed=1, sm=False)
        stream(c, [Q(520, 566), Q(*DOZ), Q(330, 566)], t, n=8, speed=160, color=HP, w=5, jit=3, a=fa(u, 0.45, 0.55), seed=2, sm=False)
    side(c, t, u, [('COBOARĂ: ADMISIE', 'trage motorină', WAT), ('URCĂ: REFULARE', 'o comprimă și o trimite în rampă, printr-o supapă', HP)], r=RB, size=29)
@F.shot(8)
def s8(c, t, u, d):
    with clip(c, ST_S, zoom=(1.2, 1.5), focus=(540, 290)): Q = pump(c, t, 0.6); ring(c, Q(*DOZ), 62, t, fa(u, 0.08, 0.16))
    lab(c, Q(*DOZ), 'SUPAPA DE DOZARE', -40, -150, fa(u, 0.1, 0.18))
    side(c, t, u, [('LA INTRARE', '', YEL), ('DOAR CÂTĂ MOTORINĂ CERE CALCULATORUL', '', WHITE)], r=RB, size=29, hl=(3,))

# ---- 2 · Punctul slab: ungerea
@F.shot(9)
def s9(c, t, u, d):
    with clip(c, ST_S, zoom=(1.2, 1.45), focus=(620, 700)):
        Q = pump(c, t, 0.6); ring(c, Q(*CAMC), 150, t, fa(u, 0.25, 0.33), WAT); bubbles(c, box(Q, 400, 1000, 700, 1240), t, n=0)
    lab(c, Q(547, 1200), 'MOTORINĂ', 220, 60, fa(u, 0.3, 0.38), WAT)
    side(c, t, u, [('POMPA NU ARE ULEI', '', RED), ('UNSĂ ȘI RĂCITĂ DOAR DE MOTORINĂ', 'cama, rola, tachetul, pistonașul', WAT)], r=RB, size=29)
def macro(c, t, speed=0.35, shake=0.0):
    return pump(c, t, speed, src=MAC)
def film(c, Q, t, a, broken=0.0):
    p = Q(547, 1008); w = 120
    for i in range(12):
        if broken > 0 and 3 <= i <= 8 and (i * 0.37 + 0.2) % 1 < broken + 0.5: continue
        xx = p[0] - w + i * (2 * w / 12); c.drawLine(xx, p[1] + abs(i - 5.5) * 3, xx + 2 * w / 12 - 4, p[1] + abs(i - 4.5) * 3, paint(WAT, a, 10))
@F.shot(10, flags=(ILU,))
def s10(c, t, u, d):
    with clip(c, ST_S): Q = macro(c, t, 0.3); film(c, Q, t, fa(u, 0.2, 0.35)); ring(c, Q(547, 1022), 120, t, fa(u, 0.15, 0.23), WAT)
    lab(c, Q(547, 1022), 'PELICULA DE MOTORINĂ', 240, 120, fa(u, 0.22, 0.3), WAT)
    side(c, t, u, [('MOTORINĂ CURATĂ, CARE CURGE', '', GREEN), ('O PELICULĂ SUBȚIRE', 'desparte rola de camă', WAT)], r=RB, size=29, icon='ok')
@F.shot(11, flags=(SIM, ILU))
def s11(c, t, u, d):
    k = fa(u, 0.1, 0.4)
    with clip(c, ST_S, shake=2.5 * k):
        Q = macro(c, t, 0.3); film(c, Q, t, 1 - k, broken=k); p = Q(547, 1022); ring(c, p, 120, t, k, RED)
        dots(c, (p[0] - 90, p[1] - 50, 180, 90), t * 3, n=int(40 * k), color=(255, 200, 90), r=4, seed=4, drift=(0, -40))
    lab(c, p, 'METAL PE METAL', 240, 120, fa(u, 0.25, 0.33), RED)
    side(c, t, u, [('PELICULA SE RUPE', '', RED), ('SARCINI FOARTE MARI', '', RED)], r=RB, size=30, icon='x')
@F.shot(12, flags=(SIM,))
def s12(c, t, u, d):
    with clip(c, B4.L2): V = B.filt(c, B4.L2, t, level=128 - 70 * fa(u, 0.1, 0.4), flow=0.3); bubbles(c, B4.L2, t, n=18, a=fa(u, 0.2, 0.3), seed=3)
    with clip(c, B4.R2): Q = pump(c, t, 0.6, rect=B4.R2); bubbles(c, box(Q, 380, 420, 720, 1240), t, n=22, a=fa(u, 0.4, 0.5), seed=5, speed=90)
    text(c, 'FILTRU SCHIMBAT, FĂRĂ AMORSARE', 322, 900, 'anton', 30, YEL, fa(u, 0.15, 0.25), 'c'); text(c, 'POMPA ÎNVÂRTE PE USCAT', 908, 900, 'anton', 30, RED, fa(u, 0.45, 0.55), 'c')
    side(c, t, u, [('1 · AERUL', 'câteva secunde fără ungere', RED)], r=(1230, 352, 650, 200), size=34, hl=(2, 3))
@F.shot(13, flags=(SIM,))
def s13(c, t, u, d):
    k = fa(u, 0.45, 0.9)
    with clip(c, ST_S):
        Q = macro(c, t, 0.3); dots(c, box(Q, 330, 820, 770, 1150), t, n=26, color=WAT, r=9, seed=6, drift=(0, 26), tw=False, a=fa(u, 0.1, 0.2))
        dots(c, box(Q, 470, 880, 625, 1030), 0.0, n=int(160 * k), color=RUST, r=6, seed=8, tw=False, a=0.85); ring(c, Q(*TAC), 110, t, fa(u, 0.5, 0.58), RUST)
    lab(c, Q(*TAC), 'RUGINĂ PE SUPRAFEȚELE LUSTRUITE', 230, -150, fa(u, 0.52, 0.6), RUST)
    side(c, t, u, [('2 · APA', '', RED), ('NU UNGE', '', WAT), ('RUGINEȘTE', '', RUST)], r=RB, size=32)
@F.shot(14, flags=(SIM, ILU))
def s14(c, t, u, d):
    with clip(c, ST_S):
        V = B.tank(c, ST_S, t, flow=0.4); stream(c, [(430, 110), (460, 330), (470, 560)], t, n=10, speed=260, color=GAS, w=7, jit=5, a=fa(u, 0.1, 0.2), seed=3, sm=False)
    lab(c, (462, 330), 'BENZINĂ', 200, -80, fa(u, 0.14, 0.22), GAS); k = fa(u, 0.4, 0.9)
    meter(c, R1, 'PUTEREA DE UNGERE A MOTORINEI', '%d' % (100 - 55 * k), '%', 1.0 - 0.55 * k, RED if k > 0.4 else GREEN, fa(u, 0.3, 0.38))
    side(c, t, u, [('3 · BENZINA', 'chiar și puțină subțiază motorina', RED)], r=R2, size=32)
@F.shot(15, flags=(SIM, ILU))
def s15(c, t, u, d):
    k = fa(u, 0.1, 0.5)
    with clip(c, B4.L2): B.filt(c, B4.L2, t, flow=1.0 - 0.8 * k, clog=k)
    with clip(c, B4.R2): Q = pump(c, t, 0.6, rect=B4.R2); ring(c, Q(*CAMC), 120, t, fa(u, 0.55, 0.63), RED)
    meter(c, R1, 'MOTORINA CARE AJUNGE LA POMPĂ', '%d' % (100 - 70 * k), '%', 1.0 - 0.7 * k, RED if k > 0.5 else AMBER, fa(u, 0.05, 0.12))
    side(c, t, u, [('4 · MOTORINĂ PREA PUȚINĂ', '', RED), ('FILTRU ÎNFUNDAT · POMPĂ SLABĂ ÎN REZERVOR · REZERVOR APROAPE GOL', '', WHITE)], r=R2, size=25)

# ---- 3 · Cum apare pilitura
@F.shot(16, flags=(SCH,))
def s16(c, t, u, d):
    with clip(c, ST_S): Q = macro(c, t, 0.3); ring(c, Q(*TAC), 110, t, fa(u, 0.15, 0.23))
    lab(c, Q(*TAC), 'TACHETUL, ÎN LOCAȘUL LUI', 230, -150, fa(u, 0.17, 0.25))
    topview(c, (1230, 352, 650, 420), 8 * math.sin(t * 2.2) * fa(u, 0.5, 0.7), fa(u, 0.3, 0.38)); text(c, 'NIMIC NU ÎL ÎMPIEDICĂ SĂ SE ROTEASCĂ', 1555, 830, 'anton', 30, YEL, fa(u, 0.55, 0.65), 'c')
    text(c, 'cum este Bosch CP4', 1555, 880, 'sb', 26, SOFT, fa(u, 0.2, 0.3), 'c')
@F.shot(17, flags=(SIM, SCH))
def s17(c, t, u, d):
    k = fa(u, 0.1, 0.4)
    with clip(c, ST_S, shake=2.5 * k):
        Q = macro(c, t, 0.3); p = Q(547, 1022); ring(c, p, 120, t, k, RED); dots(c, (p[0] - 110, p[1] - 50, 220, 90), t * 3, n=int(50 * k), color=(255, 200, 90), r=4, seed=4, drift=(0, -40))
    lab(c, p, 'ALUNECĂ ȘI ZGÂRIE', 240, 120, fa(u, 0.5, 0.58), RED)
    topview(c, (1230, 352, 650, 420), 90 * k, 1.0, bad=k > 0.5); text(c, 'ROLA DE-A CURMEZIȘUL PE CAMĂ', 1555, 830, 'anton', 32, RED, fa(u, 0.35, 0.45), 'c')
@F.shot(18, flags=(SIM,))
def s18(c, t, u, d):
    k = fa(u, 0.1, 0.6)
    with clip(c, ST_S, zoom=(1.1, 1.3), focus=(620, 700)):
        Q = pump(c, t, 0.6); glit(c, box(Q, 390, 980, 710, 1250), t, n=int(90 * k), drift=(10, -25))
        stream(c, [Q(547, 1000), Q(*PLG), Q(547, 560), Q(*DOZ), Q(330, 566)], t, n=int(16 * k), speed=80, color=CHIP, w=5.5, jit=9, seed=5, sm=False, tail=5)
    lab(c, Q(547, 1180), 'AȘCHII FINE DE OȚEL', 230, 60, fa(u, 0.2, 0.28), RED)
    side(c, t, u, [('DIN CAMĂ ȘI DIN ROLĂ', '', RED), ('ACEASTA ESTE PILITURA', '', CHIP)], r=RB, size=30)
@F.shot(19, 'W', flags=(SCH,))
def s19(c, t, u, d):
    a = fa(u, 0.03, 0.1); L = (60, 235, 560, 620); M = (650, 235, 560, 620); sch.panel(c, L, a); sch.panel(c, M, a); cx, cy = 340, 500
    c.drawCircle(cx, cy, 215, paint((150, 160, 175), a, 6)); c.drawCircle(cx, cy, 70, paint((60, 70, 84), a)); c.drawCircle(cx + 18 * math.cos(t * 3), cy + 18 * math.sin(t * 3), 40, paint(YEL, a))
    for i in range(3):
        an = math.radians(-90 + 120 * i); ex = 14 * math.cos(t * 3 - an); c.save(); c.rotate(-90 + 120 * i + 90, cx, cy); rrect(c, cx - 26, cy - 190 - ex, 52, 110, 8, (150, 160, 175), a); c.restore()
    text(c, 'TREI PISTONAȘE, FĂRĂ ROLĂ', 340, 770, 'anton', 34, WHITE, a, 'c', shadow=False); text(c, 'mai răbdătoare', 340, 815, 'sb', 26, GREEN, a, 'c', shadow=False)
    with clip(c, (662, 247, 536, 470), False): pump(c, t, 0.6, rect=(662, 247, 536, 470))
    text(c, 'CAMĂ ȘI TACHET CU ROLĂ', 930, 770, 'anton', 34, WHITE, a, 'c', shadow=False); text(c, 'mai sensibilă', 930, 815, 'sb', 26, AMBER, a, 'c', shadow=False)
    facts(c, (1268, 300, 604, 500), [('NICIO POMPĂ NU REZISTĂ', 'la apă, la aer și la motorină proastă', RED)], u, t0=0.5, dt=0.2, size=34, icon='x')

# ---- 4 · Unde ajunge pilitura
@F.shot(20, 'W', flags=(SCH, SIM))
def s20(c, t, u, d):
    k = fa(u, 0.25, 0.7); circuit(c, (60, 225, 1180, 700), t, big=True, names=True, specks=1.5, hl=(3,) + ((4, 5, 6) if k > 0.5 else ()), ret=False)
    facts(c, (1268, 240, 604, 600), [('NU RĂMÂNE ÎN POMPĂ', '', RED), ('ÎNAINTE, SUB PRESIUNE', 'rampă, regulator, injectoare', HP)], u, t0=0.1, dt=0.35, size=30)
@F.shot(21, flags=(SIM,))
def s21(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.25), focus=(600, 520)):
        V, Q = B.inj(c, ST_S, t, cyc=1.0 - fa(u, 0.3, 0.4)); p = Q(BALL[0], BALL[1] + 6); ring(c, p, 60, t, fa(u, 0.25, 0.33), RED); c.drawCircle(p[0] + 7, p[1] + 5, 6, paint(CHIP, fa(u, 0.2, 0.3))); c.drawCircle(p[0] + 7, p[1] + 5, 3, paint(WHITE, fa(u, 0.2, 0.3) * (0.5 + 0.5 * math.sin(t * 9))))
    lab(c, p, 'AȘCHIA, PE SCAUNUL SUPAPEI DE COMANDĂ', 180, -170, fa(u, 0.3, 0.38), RED)
    side(c, t, u, [('O SINGURĂ AȘCHIE', '', RED), ('INJECTORUL NU MAI ÎNCHIDE', '', RED)], r=RB, size=30, hl=(6,))
@F.shot(22, 'W', flags=(SCH, SIM))
def s22(c, t, u, d):
    k = fa(u, 0.45, 0.6); circuit(c, (60, 225, 1180, 700), t, big=True, names=True, specks=1.5, hl=(1,) + ((2,) if k > 0.5 else ()))
    facts(c, (1268, 240, 604, 600), [('ÎNAPOI, PE RETUR', 'în rezervor', RED), ('POMPA DIN REZERVOR', 'o trimite din nou spre motor', RED)], u, t0=0.1, dt=0.4, size=30)
@F.shot(23, 'W', flags=(SCH, SIM))
def s23(c, t, u, d):
    k = fa(u, 0.1, 0.25); circuit(c, (60, 225, 1180, 700), t, big=True, names=True, specks=1.2, hl=(3,), ok=(3,) if u < 0.6 else ())
    note(c, 'POMPĂ NOUĂ', 330, 300, k, GREEN, 40)
    facts(c, (1268, 240, 604, 600), [('SCHIMBI DOAR POMPA', '', AMBER), ('PILITURA DIN REZERVOR ȘI DIN CONDUCTE', 'o strică și pe cea nouă', RED)], u, t0=0.1, dt=0.4, size=28, icon='x')

# ---- 5 · Semnele
@F.shot(24, 'W', flags=(SCH, ILU))
def s24(c, t, u, d):
    a = fa(u, 0.03, 0.1); r = (60, 235, 1140, 640); sch.panel(c, r, a); g = (150, 320, 980, 440); axes(c, g, 'ACCELERARE →', 'PRESIUNEA ÎN RAMPĂ', a)
    curve(c, g, [(0, 0.25), (0.25, 0.45), (0.5, 0.68), (0.75, 0.86), (1.0, 0.95)], SOFT, a * 0.7, 1.0, 3); curve(c, g, [(0, 0.25), (0.25, 0.44), (0.5, 0.6), (0.65, 0.58), (0.8, 0.4), (1.0, 0.22)], RED, a, fa(u, 0.2, 0.7))
    text(c, 'CERUTĂ', 1100, 345, 'b', 22, SOFT, a, 'r', shadow=False); text(c, 'REALĂ', 1100, 712, 'b', 22, RED, a * fa(u, 0.6, 0.7), 'r', shadow=False)
    facts(c, (1268, 240, 604, 600), [('PORNIRE TOT MAI LUNGĂ', '', AMBER), ('AVARIE LA ACCELERARE APĂSATĂ', '', RED), ('MOTOR CARE SE OPREȘTE ÎN MERS', '', RED)], u, t0=0.1, dt=0.25, size=30)
@F.shot(25, flags=(SIM,))
def s25(c, t, u, d):
    with clip(c, B4.L2, zoom=(1.3, 1.5), focus=(300, 300)): Q = pump(c, t, 0.0, rect=B4.L2); p = Q(*DOZ); ring(c, p, 60, t, fa(u, 0.1, 0.18)); glit(c, (p[0] - 60, p[1] - 30, 120, 60), t, n=int(26 * fa(u, 0.2, 0.4)), drift=(0, 0))
    with clip(c, B4.R2): V = B.filt(c, B4.R2, t, flow=0.0); p0 = V.M(FX - 44, 118); p1 = V.M(FX + 44, 44); glit(c, (p0[0], p0[1], p1[0] - p0[0], p1[1] - p0[1]), t, n=int(110 * fa(u, 0.5, 0.7)), drift=(0, 0))
    text(c, 'SUPAPA DE DOZARE, SCOASĂ', 322, 900, 'anton', 30, YEL, fa(u, 0.15, 0.25), 'c'); text(c, 'FILTRUL, DESFĂCUT', 908, 900, 'anton', 30, YEL, fa(u, 0.5, 0.6), 'c')
    side(c, t, u, [('O PROBĂ SIMPLĂ', '', YEL), ('CAUȚI SCLIPIREA DE METAL', '', CHIP)], r=RB, size=30)
@F.shot(26, 'W', flags=(SCH,))
def s26(c, t, u, d):
    a = fa(u, 0.03, 0.1); cx, cy = 560, 540; c.drawCircle(cx - 150, cy, 110, paint((150, 160, 175), a)); c.drawCircle(cx - 150, cy, 44, paint(BG if 'BG' in globals() else (10, 13, 18), a)); rrect(c, cx - 60, cy - 28, 380, 56, 10, (150, 160, 175), a)
    for i in range(4): rrect(c, cx + 110 + i * 50, cy + 28, 30, 30 + 12 * (i % 2), 4, (150, 160, 175), a)
    k = fa(u, 0.3, 0.4); c.drawCircle(cx, cy, 300, paint(RED, k, 22)); c.drawLine(cx - 212, cy - 212, cx + 212, cy + 212, paint(RED, k, 22))
    facts(c, (1100, 300, 760, 500), [('NU MAI PORNI MOTORUL', '', RED), ('FIECARE PORNIRE', 'împinge pilitura mai departe', RED)], u, t0=0.3, dt=0.3, size=36, icon='x')

# ---- 6 · Ce o ține în viață
@F.shot(27, flags=(SIM,))
def s27(c, t, u, d):
    k = fa(u, 0.35, 0.85)
    with clip(c, ST_S, zoom=(1.0, 1.2), focus=(600, 560)): V = B.filt(c, ST_S, t, level=50 + 78 * k, flow=0.3 + 0.7 * k); bubbles(c, ST_S, t, n=int(20 * (1 - k)) + 1, a=1 - k, seed=3, speed=110)
    side(c, t, u, [('FILTRUL DE MOTORINĂ, SCHIMBAT LA TIMP', '', GREEN), ('AMORSAREA DIN DIAGNOZĂ', 'pompa din rezervor umple circuitul înainte de prima pornire', GREEN)], r=RB, size=27, icon='ok', hl=(1, 2))
@F.shot(28, flags=(SIM,))
def s28(c, t, u, d):
    k = fa(u, 0.3, 0.9)
    with clip(c, ST_S, zoom=(1.2, 1.5), focus=(600, 800)):
        V = B.filt(c, ST_S, t, flow=0.3); p0 = V.M(FX - 44, 66); p1 = V.M(FX + 44, 42); hh = (p1[1] - p0[1]) * (1 - k); rrect(c, p0[0], p1[1] - hh, p1[0] - p0[0], hh, 4, WAT, 0.8)
        m = ((p0[0] + p1[0]) / 2, p1[1]); stream(c, [m, (m[0], m[1] + 160)], t, n=6, speed=160, color=WAT, w=7, jit=3, a=math.sin(math.pi * k) ** 0.5 if 0 < k < 1 else 0.0, seed=2, sm=False)
    lab(c, (m[0], p1[1] - 10), 'APA SE ADUNĂ JOS', 230, 20, fa(u, 0.1, 0.18), WAT)
    side(c, t, u, [('APA, SCURSĂ', 'din paharul filtrului, acolo unde există', GREEN)], r=RB, size=32, icon='ok')
@F.shot(29, 'W', flags=(SCH,))
def s29(c, t, u, d):
    T = [('STAȚII CU RULAJ MARE', '', GREEN, 'ok'), ('NU DIN BIDOANE', '', RED, 'x'), ('NU IMEDIAT DUPĂ CISTERNĂ', 'depunerile din rezervorul stației sunt răscolite', RED, 'x')]
    for i, r in enumerate(rowtiles(3, 280, 520)):
        al = fa(u, 0.08 + 0.28 * i, 0.16 + 0.28 * i); x, y, w, h = r
        if al <= 0: continue
        sch.panel(c, r, al); colr = T[i][2]; rrect(c, x, y, w, 10, 5, colr, al); cx, cy = x + w / 2, y + 170
        if T[i][3] == 'ok': c.drawLine(cx - 60, cy, cx - 15, cy + 45, paint(colr, al, 18)); c.drawLine(cx - 15, cy + 45, cx + 70, cy - 55, paint(colr, al, 18))
        else: cross(c, (cx, cy), 55, al, colr, 18)
        for k, l in enumerate(wrap(T[i][0], 'anton', 42, w - 50)): text(c, l, cx, y + 330 + k * 50, 'anton', 42, WHITE, al, 'c', shadow=False)
        for k, l in enumerate(wrap(T[i][1], 'sb', 24, w - 60)): text(c, l, cx, y + 440 + k * 32, 'sb', 24, SOFT, al, 'c', shadow=False)
@F.shot(30, flags=(SIM, ILU))
def s30(c, t, u, d):
    k = fa(u, 0.35, 0.8)
    with clip(c, ST_S):
        V = B.tank(c, ST_S, t, level=60 + 130 * k, flow=0.3); dots(c, (140, 180, 900, 250), t, n=int(46 * (1 - k)), color=WAT, r=6, seed=4, drift=(0, 18), tw=False, a=0.9 * (1 - k))
    lab(c, (600, 250), 'CONDENS PE PEREȚI', 200, -90, fa(u, 0.1, 0.18) * (1 - k), WAT)
    side(c, t, u, [('IARNA, REZERVORUL MAI PLIN', '', GREEN), ('MAI PUȚIN AER', 'mai puțin condens', WAT)], r=RB, size=30, icon='ok')
@F.shot(31, flags=(SIM,))
def s31(c, t, u, d):
    k = fa(u, 0.45, 0.6)
    with clip(c, ST_S): V = B.tank(c, ST_S, t, flow=k); stream(c, [(430, 110), (460, 330), (470, 560)], t, n=8, speed=260, color=GAS, w=7, jit=5, a=1 - fa(u, 0.2, 0.3), seed=3, sm=False)
    alarm(c, ST_S, t, k * 0.8); lab(c, (462, 330), 'BENZINĂ', 200, -80, fa(u, 0.05, 0.12) * (1 - fa(u, 0.2, 0.3)), GAS)
    side(c, t, u, [('BENZINĂ? NU PUNE CONTACTUL', '', RED), ('CU CONTACTUL PUS', 'pompa din rezervor o trimite deja spre pompa de înaltă presiune', RED)], r=RB, size=28, hl=(1, 3))

# ---- 7 · Ce facem noi
@F.shot(32, flags=(SCH, ILU))
def s32(c, t, u, d):
    with clip(c, ST_S, zoom=(1.1, 1.25), focus=(620, 640)):
        Q = pump(c, t, 0.4)
        for i, p in enumerate((ROL, CAMC, PLG)): ring(c, Q(*p), 46, t, fa(u, 0.3 + 0.08 * i, 0.38 + 0.08 * i), GREEN)
    k = fa(u, 0.6, 0.95); meter(c, R1, 'PE STAND: PRESIUNEA', '%d' % (1800 * k), 'bar', k * 0.9, GREEN, fa(u, 0.55, 0.63))
    side(c, t, u, [('DESFĂCUTĂ ȘI MĂSURATĂ', '', YEL), ('REFĂCUTĂ CU PIESE NOI', '', GREEN), ('PROBATĂ PE STAND', '', GREEN)], r=R2, size=28, icon='ok')
@F.shot(33, 'W', flags=(SCH,))
def s33(c, t, u, d):
    k = fa(u, 0.1, 0.9); n = int(k * 6.99); circuit(c, (60, 225, 1180, 700), t, big=True, names=True, specks=1.2 * (1 - k), ok=tuple(range(1, n + 1)), hl=tuple(range(1, n + 1)))
    facts(c, (1268, 240, 604, 600), [('REZERVORUL ȘI CONDUCTELE', 'curățate', GREEN), ('RAMPA ȘI REGULATORUL', 'verificate', GREEN), ('INJECTOARELE', 'probate', GREEN)], u, t0=0.15, dt=0.25, size=29, icon='ok')
@F.shot(34, 'W', flags=(SCH, ILU))
def s34(c, t, u, d):
    sch.panel(c, (160, 235, 1000, 640), fa(u, 0.03, 0.1)); bars2(c, (200, 260, 920, 590), [('SISTEM NOU', 1.0, GREY, ''), ('RECONDIȚIONARE, PE TOT SISTEMUL', 0.42, GREEN, '')], u)
    text(c, 'coloane ilustrative, fără sume', 660, 262, 'sb', 22, SOFT, fa(u, 0.1, 0.2), 'c', shadow=False)
    facts(c, (1268, 300, 604, 500), [('COSTĂ MAI PUȚIN', 'decât un sistem nou', GREEN), ('NU SE STRICĂ A DOUA OARĂ', '', YEL)], u, t0=0.2, dt=0.4, size=32, icon='ok')
@F.shot(35, 'F', title='')
def s35(c, t, u, d):
    k = fa(t, 0.0, 0.5) * (1 - fa(t, F.dur[-1] * 0.50, F.dur[-1] * 0.50 + 0.6))
    for i, s in enumerate(['DIAGNOSTICĂM TOT', 'de la piesa care dă simptomul', 'până la rezolvarea întregii probleme,', 'de la cap la coadă']):
        text(c, s, 960, 400 + i * 78 + (30 if i else 0), 'anton', 96 if i == 0 else 54, YEL if i == 0 else WHITE, k, 'c')
    end_card2(c, (t - F.dur[-1] * 0.50 - 0.4) / 3.0)


if __name__ == '__main__': F.main()
