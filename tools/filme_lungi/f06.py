# -*- coding: utf-8 -*-
"""Filmul 6: „Crește nivelul uleiului la diesel? Motorina din ulei și motorul care nu se mai oprește” (33 de rânduri). Previzualizare landscape, voce de test.
Planșe: buclele motorului, filtrul de particule cu catalizator (blender_dpf, T1 / TB), duza injectorului, pompa. Nivelul din baie, vaporii, funinginea,
arderea din catalizator și toate panourile sunt desenate la montaj și marcate pe ecran."""
from flk import *
import f03 as B
import f04 as B4
from f03 import lab, side, rowtiles, ENG, CYL

F = Film(6)
OIL = (232, 160, 28); EMU = (190, 150, 110); SOOT = (22, 20, 18); SX0, SX1, SY0, SY1 = 210, 858, 1200, 1355
GAS = [(0.42, 0.12), (0.47, 0.25), (0.50, 0.38), (0.50, 0.62), (0.56, 0.80), (0.62, 0.90)]
right = B4.right


def eng(c, t, speed=0.5): return loop(c, ST_S, 'A_motor', t, ENG, speed=speed)
def bath(c, Q, t, lvl=0.5, top=0.0, colr=OIL, a=1.0):
    """baia de ulei, desenata peste motor: lvl = inaltimea uleiului (0..1.6 din baie), top = stratul de motorina de deasupra."""
    p0 = Q(SX0, SY1); p1 = Q(SX1, SY1); h = (Q(0, SY1)[1] - Q(0, SY0)[1]); y1 = p0[1] - h * lvl; yt = y1 - h * top
    c.drawRect(skia.Rect.MakeLTRB(p0[0], y1, p1[0], p0[1]), paint(colr, 0.55 * a))
    if top > 0: c.drawRect(skia.Rect.MakeLTRB(p0[0], yt, p1[0], y1), paint(LP, 0.6 * a))
    c.drawLine(p0[0], yt, p1[0], yt, paint(WHITE, 0.8 * a, 3)); ym = p0[1] - h * 0.62
    pm = paint(GREEN, a, 3); pm.setPathEffect(skia.DashPathEffect.Make([12, 8], 0)); c.drawLine(p0[0] - 20, ym, p1[0] + 20, ym, pm); text(c, 'MAX', p1[0] + 28, ym + 8, 'b', 22, GREEN, a)
    return (p0[0], yt, p1[0] - p0[0], p0[1] - yt)
def dpf(c, rect, t, v=(0.5, 0.5, 1.0), a=1.0, gas=1.0, hot=0.0, soot=0.0, burn=0.0):
    V = pview(rect, 'dpf_T1_sec', v); V.draw(c, plate('dpf_T1_sec'), a)
    if soot > 0: p0 = V.P(0.40, 0.50); p1 = V.P(0.60, 0.74); dots(c, (p0[0], p0[1], p1[0] - p0[0], p1[1] - p0[1]), t, n=int(260 * soot), color=SOOT, r=5, seed=2, tw=False, a=0.9 * a)
    if burn > 0: p0 = V.P(0.40, 0.50); p1 = V.P(0.60, 0.74); dots(c, (p0[0], p0[1], p1[0] - p0[0], p1[1] - p0[1]), t, n=int(120 * burn), color=(255, 150, 40), r=5, seed=4, a=a)
    if hot > 0: p0 = V.P(0.40, 0.30); p1 = V.P(0.60, 0.45); dots(c, (p0[0], p0[1], p1[0] - p0[0], p1[1] - p0[1]), t, n=int(110 * hot), color=(255, 170, 60), r=5.5, seed=6, a=a)
    if gas > 0: stream(c, [V.P(*p) for p in GAS], t, n=int(22 * gas), speed=170, color=(255, 120 + int(60 * hot), 60) if hot > 0.3 else (190, 190, 190), w=4.5, jit=14, a=0.9 * a, seed=1, sm=True)
    return V
def joja(c, r, lvl, a=1.0, top=0.0):
    """joja (desen schematic): lvl = 1 la MAX."""
    x, y, w, h = r; sch.panel(c, r, a); text(c, 'JOJA', x + 22, y + 38, 'b', 22, SOFT, a, shadow=False); cx = x + w * 0.32; y0 = y + h - 40; y1 = y + 70; hh = y0 - y1
    rrect(c, cx - 16, y1, 32, hh, 10, (150, 158, 170), a); ymin = y0 - hh * 0.22; ymax = y0 - hh * 0.55
    for yy, s in ((ymin, 'MIN'), (ymax, 'MAX')): c.drawLine(cx - 34, yy, cx + 34, yy, paint(INK, a, 4)); text(c, s, cx + 50, yy + 9, 'anton', 30, WHITE, a, shadow=False)
    yl = y0 - hh * 0.55 * lvl; rrect(c, cx - 16, yl, 32, y0 - yl, 10, OIL, 0.9 * a)
    if top > 0: rrect(c, cx - 16, yl, 32, hh * 0.55 * top, 6, LP, 0.9 * a)
    if lvl > 1.05: text(c, 'PESTE MAXIM', cx + 50, yl + 10, 'anton', 34, RED, a, shadow=False)
def temp(c, r, v, a=1.0, title='TEMPERATURA GAZELOR, LA FILTRU'): meter(c, r, title, '%d' % (round(v / 10) * 10), '°C', v / 700.0, RED if v > 560 else AMBER, a, mark=600 / 700.0, mark_s='600')
def tach(c, v, s, a=1.0): sch.gauge(c, 1555, 545, 170, v, 'TURAȚIE', s, a=a, redzone=0.78)

# ---- 0
@F.shot(1, flags=(SCH, SIM))
def s1(c, t, u, d):
    k = ease(seg(u, 0.1, 0.45))
    with clip(c, ST_S, zoom=(1.15, 1.5), focus=(610, 800)): Q = eng(c, t, 0.0); bath(c, Q, t, 0.50 + 0.42 * k, 0.0)
    joja(c, (1230, 352, 330, 560), 0.9 + 0.55 * k, fa(u, 0.03, 0.1)); facts(c, (1580, 380, 300, 500), [('NU AI COMPLETAT NIMIC', '', YEL), ('MIROASE A MOTORINĂ', '', RED)], u, t0=0.45, dt=0.25, size=24)
@F.shot(2, flags=(SIM,))
def s2(c, t, u, d):
    k = fa(u, 0.1, 0.4)
    with clip(c, ST_S): Q = eng(c, t, 0.5 + 2.0 * fa(u, 0.6, 0.95)); bath(c, Q, t, 0.62, 0.30 * k)
    lab(c, Q(520, SY0 - 30), 'MOTORINĂ ÎN BAIA DE ULEI', 150, -330, fa(u, 0.25, 0.33), LP)
    v = fa(u, 0.6, 0.95); tach(c, 0.2 + 0.7 * v, 'URCĂ SINGURĂ' if v > 0.3 else 'RALANTI', fa(u, 0.5, 0.58)); alarm(c, ST_S, t, v)
    facts(c, (1230, 745, 650, 200), [('NU MAI POATE FI OPRIT DIN CHEIE', '', RED)], u, t0=0.7, size=26, icon='x')
@F.shot(3, 'W')
def s3(c, t, u, d): B4.flow(c, (120, 380, 1680, 260), [('DE UNDE VINE MOTORINA', LP), ('CE STRICĂ PE DRUM', RED), ('CE FACI DACĂ ȚI SE ÎNTÂMPLĂ', GREEN)], u, t0=0.08, dt=0.25)

# ---- 1
@F.shot(4, flags=(SIM,))
def s4(c, t, u, d):
    with clip(c, ST_S): V = dpf(c, ST_S, t, soot=fa(u, 0.1, 0.5))
    lab(c, V.P(0.5, 0.62), 'FILTRUL DE PARTICULE', 260, 80, fa(u, 0.05, 0.12)); lab(c, V.P(0.5, 0.38), 'CATALIZATORUL', 260, -60, fa(u, 0.14, 0.22))
    side(c, t, u, [('FILTRUL STRÂNGE FUNINGINEA', '', YEL), ('DIN CÂND ÎN CÂND, FUNINGINEA TREBUIE ARSĂ', 'aceasta este regenerarea', HP)], r=(1230, 352, 650, 500), size=27)
@F.shot(5, flags=(SIM, ILU))
def s5(c, t, u, d):
    with clip(c, ST_S): V = dpf(c, ST_S, t, soot=1.0)
    temp(c, (1230, 352, 650, 215), 220 + 110 * ease(seg(u, 0.1, 0.6)) + 8 * math.sin(t * 2), fa(u, 0.03, 0.1))
    side(c, t, u, [('CA FUNINGINEA SĂ ARDĂ', 'gazele trebuie să ajungă la aproximativ 600 de grade', HP), ('ÎN ORAȘ NU AJUNG', '', RED)], r=(1230, 590, 650, 330), size=26)
@F.shot(6, flags=(SCH,))
def s6(c, t, u, d):
    with clip(c, ST_S): loop(c, ST_S, 'D_cilindru', t, CYL, n=91, speed=0.3)
    r = (1230, 352, 650, 330); a = fa(u, 0.03, 0.1); sch.panel(c, r, a); text(c, 'INJECȚIILE LA O ARDERE', r[0] + 22, r[1] + 38, 'b', 22, SOFT, a, shadow=False); y0 = r[1] + 250; c.drawLine(r[0] + 30, y0, r[0] + 620, y0, paint(LINE, a, 3))
    for i, (x, w, h, s, colr) in enumerate(((70, 26, 60, 'PILOT', HP), (150, 110, 170, 'PRINCIPALĂ', HP), (380, 40, 80, 'POST 1', RED), (490, 40, 80, 'POST 2', RED))):
        al = a * fa(u, 0.1 + 0.15 * i, 0.18 + 0.15 * i); rrect(c, r[0] + x, y0 - h, w, h, 6, colr, al); text(c, s, r[0] + x + w / 2, y0 + 34, 'b', 20, colr, al, 'c', shadow=False)
    side(c, t, u, [('POST-INJECȚIILE', 'una sau două injecții târzii, după cea principală', RED)], r=(1230, 700, 650, 230), size=27)
@F.shot(7, flags=(SIM, ILU))
def s7(c, t, u, d):
    k = fa(u, 0.25, 0.6)
    with clip(c, ST_S): V = dpf(c, ST_S, t, soot=1.0, hot=k)
    lab(c, V.P(0.5, 0.38), 'MOTORINA ARDE ÎN CATALIZATOR', 260, -60, fa(u, 0.3, 0.38), HP)
    temp(c, (1230, 352, 650, 215), 330 + 290 * ease(seg(u, 0.3, 0.9)), fa(u, 0.03, 0.1))
    side(c, t, u, [('NU MAI ARDE ÎN CILINDRU', 'pleacă odată cu gazele', YEL), ('AȘA URCĂ TEMPERATURA', '', HP)], r=(1230, 590, 650, 330), size=26)
@F.shot(8, flags=(SIM,))
def s8(c, t, u, d):
    with clip(c, ST_S): Q = loop(c, ST_S, 'D_cilindru', t, CYL, n=91, speed=0.25); p = Q(345, 1240); ring(c, p, 70, t, fa(u, 0.3, 0.38), RED); dots(c, (p[0] - 16, p[1] - 90, 32, 180), t, n=18, color=LP, r=5, seed=3, drift=(0, 40), a=fa(u, 0.3, 0.4))
    lab(c, p, 'MOTORINĂ PE PERETELE RECE AL CILINDRULUI', 200, 100, fa(u, 0.35, 0.43), RED)
    side(c, t, u, [('INJECTATĂ TÂRZIU', 'când pistonul a coborât deja', YEL), ('O PARTE NU MAI NIMEREȘTE ÎN BOLUL PISTONULUI', '', RED)], r=(1230, 352, 650, 500), size=27)
@F.shot(9, flags=(SIM,))
def s9(c, t, u, d):
    with clip(c, ST_S):
        Q = eng(c, t, 0.5); bath(c, Q, t, 0.62, 0.12 * fa(u, 0.3, 0.9))
        for i, x in enumerate((380, 500, 620, 740)): stream(c, [Q(x, 760), Q(x - 14, 1000), Q(x - 14, SY0)], t, n=4, speed=90, color=LP, w=4, jit=3, a=fa(u, 0.1, 0.2), seed=i, sm=False)
    lab(c, Q(366, 1000), 'PE LÂNGĂ SEGMENȚI, ÎN JOS', -160, -330, fa(u, 0.15, 0.23), LP)
    side(c, t, u, [('SEGMENȚII O DUC ÎN JOS', 'în baia de ulei', LP)], r=(1230, 352, 650, 300), size=30)
@F.shot(10, flags=(SIM,))
def s10(c, t, u, d):
    with clip(c, ST_S): Q = eng(c, t, 0.9); rg = bath(c, Q, t, 0.62, 0.10 * (1 - 0.7 * fa(u, 0.3, 0.9))); bubbles(c, (rg[0], rg[1] - 160, rg[2], 160), t, n=12, a=fa(u, 0.3, 0.4), seed=2, speed=50, color=(190, 215, 255))
    side(c, t, u, [('REGENERARE DUSĂ PÂNĂ LA CAPĂT', 'cantitatea este mică', GREEN), ('LA DRUM LUNG', 'uleiul se încălzește bine și o parte se evaporă', GREEN)], r=(1230, 352, 650, 500), size=27, icon='ok')
@F.shot(11, 'W', flags=(SCH,))
def s11(c, t, u, d):
    for i, (s, colr, sub) in enumerate((('MOTORINA', LP, 'o parte se evaporă'), ('BIODIESELUL', GREEN, 'fierbe la o temperatură mai mare: rămâne în ulei'))):
        r = (60 + 920 * i, 235, 880, 640); al = fa(u, 0.05 + 0.3 * i, 0.13 + 0.3 * i); sch.panel(c, r, al, border=colr); cx = r[0] + 440; k = fa(u, 0.5, 0.9) if i == 0 else 0.0
        c.drawCircle(cx, 520, 120 * (1 - 0.6 * k), paint(colr, 0.85 * al)); bubbles(c, (cx - 120, 280, 240, 200), t, n=10, a=al * k, seed=3, speed=60, color=colr)
        text(c, s, cx, 760, 'anton', 64, colr, al, 'c', shadow=False); text(c, sub, cx, 820, 'sb', 28, WHITE, al, 'c', shadow=False)

# ---- 2
@F.shot(12, 'W', flags=(SCH, ILU))
def s12(c, t, u, d):
    sch.panel(c, (60, 225, 1160, 700), 1.0)
    for i in range(4):
        al = fa(u, 0.08 + 0.2 * i, 0.14 + 0.2 * i); y = 290 + i * 150; k = seg(u, 0.1 + 0.2 * i, 0.24 + 0.2 * i)
        text(c, 'DRUMUL %d' % (i + 1), 100, y + 52, 'b', 26, WHITE, al, shadow=False); rrect(c, 300, y + 20, 860, 50, 10, (40, 50, 62), al); rrect(c, 300, y + 20, max(20, 860 * 0.42 * k), 50, 10, HP, al)
        if k > 0.98: cross(c, (300 + 860 * 0.42 + 40, y + 45), 18, al); text(c, 'MOTOR OPRIT', 740, y + 56, 'anton', 30, RED, al, shadow=False)
    right(c, u, [('REGENERAREA PORNEȘTE', 'oprești motorul după zece minute', RED), ('DATA VIITOARE', 'o ia de la capăt', RED)])
@F.shot(13, flags=(SIM, ILU))
def s13(c, t, u, d):
    n = min(4, int(u * 5)); lv = 0.62 + 0.14 * n
    with clip(c, ST_S): Q = eng(c, t, 0.5); bath(c, Q, t, 0.62, 0.14 * n)
    meter(c, (1230, 352, 650, 215), 'NIVELUL DIN BAIE, DUPĂ', '%d' % (n + 1), 'ÎNCERCĂRI' if n else 'ÎNCERCARE', lv / 1.4, RED if n > 1 else AMBER, 1.0, mark=0.62 / 1.4, mark_s='MAX')
    side(c, t, u, [('FIECARE ÎNCERCARE', 'alte post-injecții și altă motorină în ulei', RED)], r=(1230, 590, 650, 300), size=28)
@F.shot(14, 'W', flags=(SIM,))
def s14(c, t, u, d):
    S = [('SENZOR DE PRESIUNE DIFERENȚIALĂ', 'care arată greșit'), ('FILTRU PLIN DE CENUȘĂ', ''), ('EGR SAU INJECTOARE', 'care fac multă funingine')]
    for i, r in enumerate(rowtiles(3, 235, 600)):
        al = fa(u, 0.1 + 0.22 * i, 0.18 + 0.22 * i); x, y, w, h = r
        if al <= 0: continue
        c.saveLayerAlpha(skia.Rect.MakeXYWH(x, y, w, h), int(255 * al)); sch.panel(c, r, 1.0); rr = (x + 12, y + 12, w - 24, h - 190)
        with clip(c, rr, False):
            if i == 0: V = pview(rr, 'dpf_T1_sec', (0.62, 0.22, 0.3)); V.draw(c, plate('dpf_T1_sec'), 1.0); ring(c, V.P(0.66, 0.2), 60, t, 1.0, RED)
            elif i == 1: V = pview(rr, 'dpf_TB_sec', (0.5, 0.45, 0.5)); V.draw(c, plate('dpf_TB_sec'), 1.0)
            else: B4.noz(c, rr, t, lift=1.0, spray=1.0, rich=1.9); dots(c, rr, t, n=120, color=SOOT, r=5, seed=3, drift=(0, 30))
        L = wrap(S[i][0], 'anton', 36, w - 40)
        for k, l in enumerate(L): text(c, l, x + w / 2, y + h - 130 + k * 42, 'anton', 36, YEL, 1.0, 'c', shadow=False)
        text(c, S[i][1], x + w / 2, y + h - 30, 'sb', 26, WHITE, 1.0, 'c', shadow=False); c.restore()
@F.shot(15, flags=(SIM,))
def s15(c, t, u, d):
    with clip(c, B4.L2):
        V, Q = B4.noz(c, B4.L2, t)
        for i in range(3): ph = (t * 0.55 + i / 3.0) % 1.0; p = Q(540, 1000 + 330 * ph * ph); c.drawOval(skia.Rect.MakeXYWH(p[0] - 7, p[1] - 10, 14, 22), paint((255, 190, 110), 1 - ph * 0.6))
    with clip(c, B4.R2): loop(c, B4.R2, 'B_pompa_inalta', t, (250, 380, 600, 900), speed=0.5)
    side(c, t, u, [('UN INJECTOR CARE PICURĂ', '', RED), ('LA UNELE MOTOARE', 'pe la pompa de înaltă presiune', RED)], r=(1230, 352, 650, 500), size=28)
@F.shot(16, flags=(SIM,))
def s16(c, t, u, d):
    with clip(c, ST_S): Q = eng(c, t, 0.5); bath(c, Q, t, 0.62 + 0.3 * fa(u, 0.1, 0.5), 0.0, EMU)
    lab(c, Q(520, SY0), 'EMULSIE CAFENIE', 150, -330, fa(u, 0.4, 0.48), EMU)
    side(c, t, u, [('LICHID DE RĂCIRE ÎN ULEI', 'de la un răcitor de ulei sau de la chiulasă', WAT), ('ULEIUL SE FACE CAFENIU', 'ca o maioneză', EMU)], r=(1230, 352, 650, 500), size=27)

# ---- 3
@F.shot(17, 'W', flags=(SCH, SIM))
def s17(c, t, u, d):
    for i, (s, g, colr) in enumerate((('ULEI BUN: PELICULA ȚINE', 46, GREEN), ('ULEI SUBȚIAT: PELICULA SE RUPE', 8, RED))):
        r = (60 + 920 * i, 235, 880, 640); al = fa(u, 0.05 + 0.35 * i, 0.13 + 0.35 * i); sch.panel(c, r, al, border=colr); x = r[0] + 80; y = 480
        rrect(c, x, y - 150, 720, 150 - g / 2, 8, (120, 128, 140), al); rrect(c, x, y + g / 2, 720, 150, 8, (150, 158, 170), al); c.drawRect(skia.Rect.MakeXYWH(x, y - g / 2, 720, g), paint(OIL, 0.9 * al))
        stream(c, [(x, y), (x + 720, y)], t, n=10, speed=120, color=(255, 220, 140), w=3, jit=g / 3, a=al, seed=i, sm=False)
        if i == 1: dots(c, (x, y - 10, 720, 20), t, n=26, color=(255, 240, 200), r=5, seed=5, a=al)
        text(c, 'AX', x + 20, y - 80, 'b', 26, INK, al, shadow=False); text(c, 'LAGĂR', x + 20, y + 110, 'b', 26, INK, al, shadow=False); text(c, s, r[0] + 440, 770, 'anton', 46, colr, al, 'c', shadow=False)
@F.shot(18, 'W')
def s18(c, t, u, d): steps(c, (120, 300, 1680, 600), [('TURBINA', 'axul plutește pe ulei, la turații uriașe: prima care simte', RED), ('CUZINEȚII', '', AMBER), ('AXELE CU CAME', '', AMBER), ('LANȚUL DE DISTRIBUȚIE', '', AMBER)][::-1][::-1], u, t0=0.05, dt=0.18)
@F.shot(19, flags=(SIM,))
def s19(c, t, u, d):
    with clip(c, ST_S):
        Q = eng(c, t, 0.8); rg = bath(c, Q, t, 0.62, 0.55); bubbles(c, (rg[0], rg[1] - 60, rg[2], 120), t, n=16, a=1.0, seed=2, speed=70, color=(200, 220, 255))
        stream(c, [Q(260, 1150), Q(215, 800), Q(250, 520), Q(470, 430)], t, n=16, speed=120, color=(200, 220, 255), w=4.5, jit=8, a=fa(u, 0.4, 0.5), seed=6, sm=True)
    lab(c, Q(520, 1150), 'ARBORELE COTIT BATE ÎN ULEI', 160, -260, fa(u, 0.15, 0.23), RED); lab(c, Q(250, 520), 'VAPORI SPRE ADMISIE, PRIN EPURATOR', 60, -150, fa(u, 0.45, 0.53), RED)
    side(c, t, u, [('NIVELUL, MULT PESTE MAXIM', '', RED), ('VAPORI DE ULEI ȘI DE MOTORINĂ', 'pleacă prin epurator spre admisie', RED)], r=(1230, 352, 650, 500), size=27)
@F.shot(20, flags=(SIM,))
def s20(c, t, u, d):
    with clip(c, ST_S): Q = loop(c, ST_S, 'D_cilindru', t, CYL, n=91, speed=0.45); stream(c, [Q(120, 760), Q(300, 860), Q(430, 1080)], t, n=14, speed=160, color=(200, 220, 255), w=5, jit=8, a=fa(u, 0.3, 0.4), seed=2, sm=True)
    lab(c, Q(250, 830), 'VAPORII INTRĂ CU AERUL', -60, -200, fa(u, 0.35, 0.43), RED)
    side(c, t, u, [('UN DIESEL NU ARE NEVOIE DE SCÂNTEIE', '', YEL), ('DACĂ PRIMEȘTE PE ADMISIE CEVA CARE ARDE', 'arde', RED)], r=(1230, 352, 650, 500), size=27)
@F.shot(21, flags=(SIM,))
def s21(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.12), shake=4.0): Q = eng(c, t, 2.4); dots(c, (60, 120, 1100, 300), t, n=140, color=(60, 60, 64), r=16, seed=3, drift=(40, -60), a=0.5 * fa(u, 0.1, 0.3), tw=False)
    alarm(c, ST_S, t, 1.0); tach(c, 0.86 + 0.04 * math.sin(t * 9), 'ÎN ROȘU', 1.0); status(c, 1230, 745, 650, 'CHEIA SCOASĂ: NU SE OPREȘTE', 'cheia taie doar motorina de la injectoare', RED, fa(u, 0.45, 0.53), 32)
@F.shot(22, flags=(SIM,))
def s22(c, t, u, d):
    te = d * 2.4 * (min(u, 0.6) - min(u, 0.6) ** 2 / 1.2)
    with clip(c, ST_S): eng(c, te, 1.0)
    tach(c, 0.86 * (1 - fa(u, 0.3, 0.6)), 'OPRIT' if u > 0.6 else '', 1.0)
    facts(c, (1230, 745, 650, 200), [('RĂMÂNE FĂRĂ ULEI', '', RED), ('SAU CEDEAZĂ CEVA ÎN EL', '', RED)], u, t0=0.1, dt=0.3, size=26, icon='x')

# ---- 4
@F.shot(23, 'W', flags=(SCH,))
def s23(c, t, u, d):
    B4.flow(c, (60, 330, 1800, 300), [('TREAPTA CEA MAI MARE', YEL), ('FRÂNA APĂSATĂ PÂNĂ LA CAPĂT', YEL), ('AMBREIAJUL ELIBERAT', YEL)], u, t0=0.2, dt=0.2)
    note(c, 'LA O MAȘINĂ CU CUTIE MANUALĂ', 960, 290, fa(u, 0.0, 0.05), WHITE, 46); note(c, 'MOTORUL TREBUIE ÎNECAT', 960, 760, fa(u, 0.75, 0.83), RED, 56)
@F.shot(24, 'W')
def s24(c, t, u, d):
    a = fa(u, 0.05, 0.13); rrect(c, 260, 300, 1400, 200, 20, (16, 21, 29), 0.95 * a); rrect(c, 260, 300, 1400, 200, 20, RED, a, 4); text(c, 'NU STA LÂNGĂ MOTOR', 960, 435, 'anton', 100, RED, a, 'c', shadow=False)
    a = fa(u, 0.45, 0.53); rrect(c, 260, 560, 1400, 150, 20, (16, 21, 29), 0.95 * a); rrect(c, 260, 560, 1400, 150, 20, YEL, a, 4); text(c, 'DACĂ NU SE OPREȘTE, TE ÎNDEPĂRTEZI', 960, 658, 'anton', 62, YEL, a, 'c', shadow=False)

# ---- 5
@F.shot(25, flags=(SCH,))
def s25(c, t, u, d):
    with clip(c, ST_S): eng(c, t, 0.0)
    joja(c, (1230, 352, 330, 560), 0.85 + 0.25 * fa(u, 0.55, 0.9), 1.0); facts(c, (1580, 380, 300, 500), [('O DATĂ PE LUNĂ', '', GREEN), ('NIVELUL CARE URCĂ', 'este semnalul', RED)], u, t0=0.3, dt=0.3, size=24)
@F.shot(26, flags=(SIM,))
def s26(c, t, u, d):
    with clip(c, ST_S): dpf(c, ST_S, t, soot=1 - 0.7 * u, hot=1.0, burn=1.0)
    side(c, t, u, [('RALANTI MAI RIDICAT', '', YEL), ('VENTILATOR PORNIT', '', YEL), ('CONSUM INSTANTANEU MAI MARE', '', YEL), ('MIROS DE ÎNCINS', '', YEL)], r=(1230, 352, 650, 560), size=28)
@F.shot(27, 'W', flags=(SCH, ILU))
def s27(c, t, u, d):
    a = fa(u, 0.03, 0.1); sch.panel(c, (60, 300, 1800, 420), a); k = seg(u, 0.1, 0.9); rrect(c, 140, 470, 1640, 70, 14, (40, 50, 62), a); rrect(c, 140, 470, max(30, 1640 * k), 70, 14, GREEN if k > 0.66 else HP, a)
    for m in (0, 5, 10, 15): x = 140 + 1640 * m / 15.0; c.drawLine(x, 450, x, 560, paint(WHITE, a, 3)); text(c, '%d MIN' % m, x, 610, 'b', 26, WHITE, a, 'c', shadow=False)
    text(c, 'LA DRUM ÎNTINS, FĂRĂ SĂ OPREȘTI MOTORUL', 960, 400, 'anton', 44, YEL, a, 'c', shadow=False); note(c, 'REGENERARE TERMINATĂ', 960, 690, fa(u, 0.88, 0.94), GREEN, 44)
@F.shot(28, flags=(SIM,))
def s28(c, t, u, d):
    with clip(c, ST_S): Q = eng(c, t, 1.6); bath(c, Q, t, 0.62, 0.25 * fa(u, 0.4, 0.9))
    status(c, 1230, 380, 650, 'NU TURA MOTORUL PE LOC', '', RED, fa(u, 0.05, 0.12), 38)
    side(c, t, u, [('FĂRĂ SARCINĂ', 'gazele sunt puține și reci', YEL), ('MOTORINA AJUNGE ȘI MAI UȘOR ÎN ULEI', '', RED)], r=(1230, 520, 650, 400), size=27)
@F.shot(29)
def s29(c, t, u, d):
    with clip(c, ST_S): loop(c, ST_S, 'C_pompa_ulei', t, (0, 380, 1080, 940), n=60, speed=0.5)
    side(c, t, u, [('MULT PRIN ORAȘ', 'schimbă uleiul mai des decât scrie în carte', GREEN), ('ULEIUL SUBȚIAT NU SE REPARĂ', 'se înlocuiește', YEL)], r=(1230, 352, 650, 500), size=27, icon='ok')
@F.shot(30, 'W')
def s30(c, t, u, d): B4.flow(c, (60, 330, 1800, 300), [('NU MAI MERGE CU MAȘINA', RED), ('SCHIMBUL DE ULEI ȘI CAUZA', YEL), ('APOI DRUMUL', GREEN)], u, t0=0.08, dt=0.25)

# ---- 6
@F.shot(31)
def s31(c, t, u, d):
    with clip(c, ST_S):
        V = dpf(c, ST_S, t)
        for i, p in enumerate(((0.68, 0.20), (0.28, 0.33), (0.28, 0.48), (0.30, 0.80))): ring(c, V.P(*p), 46, t, fa(u, 0.3 + 0.06 * i, 0.38 + 0.06 * i))
    side(c, t, u, [('NU NE OPRIM LA SCHIMBUL DE ULEI', '', YEL), ('DE CE NU SE TERMINĂ REGENERĂRILE', 'filtrul, senzorii lui, EGR-ul', GREEN)], r=(1230, 352, 650, 500), size=27)
@F.shot(32, flags=(SCH, ILU))
def s32(c, t, u, d):
    with clip(c, ST_S): B4.stand(c, t, fa(u, 0.02, 0.08), u)
    side(c, t, u, [('INJECTOARELE, PE STAND', 'să nu picure', GREEN), ('TURBINA', 'a lucrat cu ulei subțiat', GREEN)], r=(1230, 352, 650, 500), size=28, icon='ok')
@F.shot(33, 'F', title='')
def s33(c, t, u, d):
    k = fa(t, 0.0, 0.5) * (1 - fa(t, F.dur[-1] * 0.50, F.dur[-1] * 0.50 + 0.6))
    for i, s in enumerate(['DIAGNOSTICĂM TOT', 'de la piesa care dă simptomul', 'până la rezolvarea întregii probleme,', 'de la cap la coadă']):
        text(c, s, 960, 400 + i * 78 + (30 if i else 0), 'anton', 96 if i == 0 else 54, YEL if i == 0 else WHITE, k, 'c')
    end_card2(c, (t - F.dur[-1] * 0.50 - 0.4) / 3.0)


if __name__ == '__main__': F.main()
