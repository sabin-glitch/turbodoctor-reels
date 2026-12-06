# -*- coding: utf-8 -*-
"""Filmul 10: „Diesel la 200.000 km: ce se strică, în ce ordine și ce poți preveni” (38 de rânduri).
Previzualizare landscape, voce de test. Planșe 3D: motorul, turbina, filtrul de particule, duza și supapa injectorului, filtrul de motorină.
Galeria de admisie, EGR-ul, epuratorul, lagărul și traseul aerului sunt DESENE SCHEMATICE; depunerile, uzura și valorile sunt SIMULATE / ILUSTRATIVE."""
from flk import *
import f03 as B
import f04 as B4
import f06 as B6
import f07 as F7
import f02 as F2
from f03 import lab, side, rowtiles
from aer import *
from f01 import tiles, right, RB, R1, R2, TS, TW, BRG, CW, TWH

F = Film(10)
GR = (110, 220, 980, 640); CV_ = (0.525, 0.475, 0.42); N4 = ('ADMISIA ȘI EGR-UL', 'INJECTOARELE', 'TURBINA', 'FILTRUL DE PARTICULE')


def four4(c, t, u, hl=(), bad=(), ok=(), y=250.0, h=520.0, t0=0.05, dt=0.14, dep=0.5, soot=0.6, link=0.0, names=N4):
    R = rowtiles(4, y, h)
    for i, r in enumerate(R):
        al = fa(u, t0 + dt * i, t0 + dt * i + 0.08); x, yy, w, hh = r
        if al <= 0: continue
        c.saveLayerAlpha(skia.Rect.MakeXYWH(x - 4, yy - 4, w + 8, hh + 8), int(255 * al)); sch.panel(c, r, 1.0); rr = (x + 10, yy + 10, w - 20, hh - 100)
        with clip(c, rr, False):
            if i == 0: gal(c, (rr[0] + 10, rr[1] + 70, rr[2] - 30, rr[3] - 110), t, dep=dep, flap=0.6)
            elif i == 1: B4.noz(c, rr, t, lift=1.0, spray=1.0)
            elif i == 2: tb(c, rr, 'ext')
            else: F7.filt(c, t, soot=soot, ash=0.6, rect=rr)
        colr = RED if i in bad else GREEN if i in ok else YEL
        if i in hl or i in bad or i in ok: rrect(c, x, yy, w, hh, 16, colr, 1.0, 6)
        for k, l in enumerate(wrap(names[i], 'anton', 32, w - 30)): text(c, l, x + w / 2, yy + hh - 56 + k * 36, 'anton', 32, colr if (i in bad or i in ok) else WHITE, 1.0, 'c', shadow=False)
        c.restore()
    if link > 0:
        for i in range(3): p0 = (R[i][0] + R[i][2] - 6, y + h / 2); p1 = (R[i + 1][0] + 6, y + h / 2); sch.pulse_line(c, [p0, p1], t, RED, link)
    return R
def odo(c, x, y, km, a=1.0, size=110): rrect(c, x - 330, y - size * 0.9, 660, size * 1.25, 16, (10, 12, 16), a); rrect(c, x - 330, y - size * 0.9, 660, size * 1.25, 16, LINE, a, 3); text(c, ('%d' % km)[:-3] + '.' + ('%d' % km)[-3:] + ' km', x, y, 'anton', size, WHITE, a, 'c', shadow=False)
def bill(c, x, y, s, a=1.0, colr=RED):
    rrect(c, x - 120, y - 150, 240, 300, 10, (236, 236, 228), a)
    for i in range(5): rrect(c, x - 90, y - 60 + i * 34, 180 - 30 * (i % 3), 12, 5, (150, 150, 150), a)
    rrect(c, x - 120, y - 150, 240, 56, 10, colr, a); text(c, s, x, y - 112, 'anton', 26, WHITE, a, 'c', shadow=False)


# ---- 0
@F.shot(1, 'W', flags=(SCH, ILU))
def s1(c, t, u, d):
    odo(c, 960, 380, 186000 + 14000 * fa(u, 0.05, 0.55), fa(u, 0.02, 0.08))
    for i, s in enumerate(('ADMISIE', 'INJECȚIE', 'TURBINĂ', 'FILTRU')): bill(c, 420 + i * 360, 680, s, fa(u, 0.55 + 0.08 * i, 0.61 + 0.08 * i))
@F.shot(2, 'W', flags=(SCH,))
def s2(c, t, u, d): four4(c, t, u, dt=0.12)
@F.shot(3, 'W', flags=(SCH,))
def s3(c, t, u, d): four4(c, t, u, t0=0.0, dt=0.0, link=fa(u, 0.2, 0.4), h=440); text(c, 'CE SE ADUNĂ · CUM SE STRICĂ UNA PE ALTA · CE POȚI FACE', 960, 800, 'anton', 44, YEL, fa(u, 0.4, 0.5), 'c')

# ---- 1
@F.shot(4)
def s4(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.15)): Q = B6.eng(c, t, 0.8)
    side(c, t, u, [('ULEI SCHIMBAT LA TIMP', '', GREEN), ('RAREORI MOARE DE UZURĂ MECANICĂ', '', GREEN), ('BLOCUL, PISTOANELE ȘI ARBORELE DUC MULT', '', WHITE)], r=RB, size=27, icon='ok')
@F.shot(5, 'W', flags=(SCH,))
def s5(c, t, u, d):
    n = int(fa(u, 0.1, 0.7) * 5.99); S = (5, 8, 4, 7, 9); traseu(c, TW, t, dim=('mot',), hl=tuple(S[:n]))
    right(c, u, [('ÎMBĂTRÂNESC SISTEMELE DIN JURUL LUI', '', YEL), ('DEPUNERI', '', AMBER), ('CENUȘĂ', '', AMBER), ('UZURĂ DE MICRONI', '', AMBER)], dt=0.18, size=29)
@F.shot(6, flags=(SCH, SIM, ILU))
def s6(c, t, u, d):
    k = fa(u, 0.15, 0.85)
    with clip(c, ST_S, zoom=(1.0, 1.15)): gal(c, GR, t, dep=0.75 * k, flap=0.6, egr=0.6, oil=0.6)
    odo(c, 1555, 440, 100000 * k, fa(u, 0.05, 0.12), 70)
    side(c, t, u, [('1 · ADMISIA ȘI EGR-UL', '', RED), ('CEAȚA DE ULEI + FUNINGINEA', 'strat peste strat', AMBER)], r=(1230, 560, 650, 380), size=29)
@F.shot(7, flags=(SIM, ILU))
def s7(c, t, u, d):
    k = fa(u, 0.1, 0.9); cyc = (u * 4) % 1.0
    with clip(c, ST_S, zoom=(1.3, 1.5), focus=(600, 680)): F7.filt(c, t, soot=0.7 * (1 - cyc), burn=0.6 * (cyc > 0.7), ash=k)
    side(c, t, u, [('2 · FILTRUL DE PARTICULE', '', RED), ('FUNINGINEA SE ARDE', 'la fiecare regenerare', GREEN), ('CENUȘA DIN ULEI RĂMÂNE', 'definitiv', RED)], r=RB, size=28)
@F.shot(8, 'W', flags=(SCH, ILU))
def s8(c, t, u, d):
    a = fa(u, 0.03, 0.1); r = (60, 235, 1140, 640); sch.panel(c, r, a); g = (160, 320, 960, 440); axes(c, g, 'KILOMETRI →', 'DISTANȚA DINTRE REGENERĂRI', a)
    curve(c, g, [(0, 0.9), (0.4, 0.86), (0.7, 0.66), (0.85, 0.42), (1.0, 0.18)], RED, a, fa(u, 0.15, 0.8)); xx = g[0] + g[2] * 0.72; c.drawLine(xx, g[1], xx, g[1] + g[3], paint(YEL, a * fa(u, 0.5, 0.6), 3)); text(c, '150.000 km', xx, g[1] - 14, 'anton', 30, YEL, a * fa(u, 0.5, 0.6), 'c', shadow=False)
    right(c, u, [('CENUȘA OCUPĂ LOC', '', AMBER), ('REGENERĂRI TOT MAI DESE', '', RED)], dt=0.4, size=32)
@F.shot(9, flags=(SIM,))
def s9(c, t, u, d):
    with clip(c, B4.L2): V, Q = B.inj(c, B4.L2, t, cyc=1.0); p = Q(F2.B1.F.rows and 540, 410) if False else Q(540, 407); ring(c, p, 60, t, fa(u, 0.45, 0.53), RED)
    with clip(c, B4.R2): B4.noz(c, B4.R2, t, lift=1.0, spray=1.0, weak=(1,) if u > 0.6 else ())
    text(c, 'SCAUNUL SUPAPEI', 322, 900, 'anton', 30, YEL, fa(u, 0.45, 0.55), 'c'); text(c, 'GĂURILE DUZEI', 908, 900, 'anton', 30, YEL, fa(u, 0.6, 0.7), 'c')
    side(c, t, u, [('3 · INJECTOARELE', '', RED), ('SUTE DE MILIOANE DE INJECȚII', 'la 2.000 de bari', YEL), ('SE ROD PUȚIN CÂTE PUȚIN', 'abaterile cresc', AMBER)], r=RB, size=27)
@F.shot(10, flags=(SCH, SIM))
def s10(c, t, u, d):
    k = fa(u, 0.3, 0.8)
    with clip(c, ST_S): p = F2.lagar(c, 615, 530, 330, t, oil=1.0, spin=2.0, wear=k); dots(c, (615 - 180, 530 - 180, 360, 360), 0.0, n=int(50 * k), color=(90, 60, 30), r=5, seed=3, tw=False)
    side(c, t, u, [('4 · TURBINA', '', RED), ('LAGĂRELE TRĂIESC CÂT ULEIUL', '', OILV), ('SCHIMB AMÂNAT, PORNIRE LA RECE', 'fiecare lasă o urmă', AMBER)], r=RB, size=28)
@F.shot(11, 'W', flags=(SCH,))
def s11(c, t, u, d): tiles(c, u, [('BUJIILE INCANDESCENTE', '', AMBER, '+'), ('SENZORII DE PE EVACUARE', '', AMBER, '+'), ('FURTUNAȘELE DE VACUUM', '', AMBER, '+'), ('EPURATORUL', '', AMBER, '+')], dt=0.17)

# ---- 2
@F.shot(12, 'W', flags=(SCH,))
def s12(c, t, u, d):
    n = int(fa(u, 0.4, 0.9) * 3.99); four4(c, t, u, t0=0.0, dt=0.0, link=fa(u, 0.2, 0.35), bad=tuple(range(n + 1)) if u > 0.4 else (), h=440); text(c, 'CÂND UNUL IESE DIN PARAMETRI, ÎL TRAGE PE URMĂTORUL', 960, 800, 'anton', 44, RED, fa(u, 0.45, 0.55), 'c')
@F.shot(13, flags=(SIM,))
def s13(c, t, u, d):
    with clip(c, B4.L2): B4.noz(c, B4.L2, t, lift=1.0, spray=1.0, rich=1.9); dots(c, B4.L2, t, n=int(120 * fa(u, 0.3, 0.5)), color=(30, 26, 22), r=5, seed=3, drift=(0, 30))
    with clip(c, B4.R2): F7.filt(c, t, soot=fa(u, 0.5, 0.95), rect=B4.R2)
    side(c, t, u, [('INJECTOR UZAT', 'prea multă motorină', RED), ('FUNINGINE', '', AMBER), ('FILTRUL SE ÎNCARCĂ MULT MAI REPEDE', '', RED)], r=RB, size=28)
@F.shot(14, flags=(SIM, ILU))
def s14(c, t, u, d):
    k = fa(u, 0.2, 0.7)
    with clip(c, B4.L2): F7.filt(c, t, soot=1.0, ash=0.7, gas=0.3, rect=B4.L2)
    with clip(c, B4.R2): V = tb(c, B4.R2, 'core', v=(0.6, 0.48, 0.3)); p = V.P(*TWH); ring(c, p, 90, t, fa(u, 0.5, 0.58), RED); alarm(c, B4.R2, t, k * 0.7)
    meter(c, R1, 'PRESIUNEA DIN FAȚA FILTRULUI', '%d' % (30 + 270 * k), 'mbar', 0.1 + 0.85 * k, RED if k > 0.5 else AMBER, fa(u, 0.1, 0.18))
    side(c, t, u, [('FILTRUL PLIN ȚINE GAZELE ÎN LOC', '', RED), ('EXACT UNDE STĂ TURBINA', '', AMBER)], r=R2, size=28)
@F.shot(15, flags=(SIM,))
def s15(c, t, u, d):
    with clip(c, B4.L2): V = tb(c, B4.L2, 'core', v=(0.6, 0.48, 0.3)); p = V.P(0.61, 0.485); stream(c, [p, (p[0] + 80, p[1] + 10), (p[0] + 230, p[1] - 40)], t, n=8, speed=70, color=OILV, w=7, jit=6, a=fa(u, 0.1, 0.2), seed=8); ring(c, p, 60, t, fa(u, 0.15, 0.23), RED)
    with clip(c, B4.R2): F7.filt(c, t, soot=0.6, burn=0.5 * fa(u, 0.5, 0.6), ash=0.5 + 0.5 * fa(u, 0.55, 0.95), rect=B4.R2)
    side(c, t, u, [('TURBINA SCAPĂ ULEI', '', OILV), ('ULEIUL ARDE ÎN FILTRU', '', FIRE2), ('ȘI MAI MULTĂ CENUȘĂ', '', RED)], r=RB, size=29)
FIRE2 = (255, 150, 60)
@F.shot(16, 'W', flags=(SCH,))
def s16(c, t, u, d):
    for i, s in enumerate(('INJECTOR', 'FILTRU', 'TURBINĂ')): bill(c, 600 + i * 360, 520, s, fa(u, 0.1 + 0.2 * i, 0.18 + 0.2 * i))
    text(c, 'O CAUZĂ · TREI PIESE', 960, 800, 'anton', 64, YEL, fa(u, 0.6, 0.7), 'c')
@F.shot(17, flags=(SCH, SIM))
def s17(c, t, u, d):
    with clip(c, B4.L2): epur(c, (130, 260, 380, 500), t, clog=fa(u, 0.1, 0.4))
    with clip(c, B4.R2): V = tb(c, B4.R2, 'core', v=(0.45, 0.48, 0.3)); p = V.P(0.415, 0.485); stream(c, [(p[0] + 60, p[1]), p, (p[0] - 120, p[1] - 20), (p[0] - 220, p[1] - 110)], t, n=9, speed=70, color=OILV, w=7, jit=6, a=fa(u, 0.5, 0.6), seed=8, sm=True); ring(c, p, 60, t, fa(u, 0.5, 0.58), RED)
    side(c, t, u, [('EPURATOR ÎNFUNDAT', 'presiunea din carter crește', RED), ('TURBINA NU-ȘI MAI SCURGE ULEIUL', 'îl dă în admisie', OILV)], r=RB, size=28)
@F.shot(18, flags=(SCH, SIM))
def s18(c, t, u, d):
    k = fa(u, 0.1, 0.6)
    with clip(c, B4.L2): gal(c, (60, 300, 525, 420), t, dep=0.9 * k, flap=0.6, egr=0.8, oil=0.8)
    with clip(c, B4.R2): cyl(c, (720, 200, 380, 660), t, egr=0.4, hot=0.5); dots(c, (760, 220, 300, 300), t, n=int(70 * fa(u, 0.5, 0.8)), color=(30, 26, 22), r=8, seed=4, drift=(0, -20), tw=False)
    side(c, t, u, [('ULEI + FUNINGINEA DE LA EGR', 'astupă galeria', RED), ('MAI PUȚIN AER', '', AMBER), ('ȘI MAI MULTĂ FUNINGINE', '', RED)], r=RB, size=28)
@F.shot(19, 'W', flags=(SCH,))
def s19(c, t, u, d): four4(c, t, u, t0=0.0, dt=0.0, link=1.0, h=440); text(c, 'APROAPE NICIODATĂ „DOAR TURBINA” SAU „DOAR FILTRUL”', 960, 800, 'anton', 46, YEL, fa(u, 0.3, 0.4), 'c')

# ---- 3
@F.shot(20, 'W', flags=(SCH,))
def s20(c, t, u, d):
    a = fa(u, 0.05, 0.12); sch.gauge(c, 560, 540, 190, 0.3 + 0.03 * math.sin(t * 3), 'TURAȚIE', '', False, a); sch.gauge(c, 1000, 540, 190, 0.45, 'VITEZĂ', '', False, a); sch.engine_lamp(c, 780, 800, 50, a, False)
    right(c, u, [('VESTEA BUNĂ', '', GREEN), ('TOATE DAU SEMNE CU MULT ÎNAINTE', '', YEL), ('SEMNELE SE VĂD DE LA VOLAN', '', WHITE)], dt=0.25, size=30)
@F.shot(21, 'W', flags=(SCH, ILU))
def s21(c, t, u, d):
    k = fa(u, 0.2, 0.7); sch.panel(c, (160, 235, 1000, 640), fa(u, 0.03, 0.1)); text(c, 'KILOMETRI ÎNTRE DOUĂ REGENERĂRI', 660, 290, 'b', 24, SOFT, fa(u, 0.03, 0.1), 'c', shadow=False)
    for i, (s, f, colr) in enumerate((('ÎNAINTE', 1.0, GREEN), ('ACUM', 1.0 - 0.7 * k, RED))):
        al = fa(u, 0.08 + 0.1 * i, 0.16 + 0.1 * i); xx = 330 + i * 420; hh = 420 * f; rrect(c, xx, 800 - hh, 240, hh, 12, colr, al); text(c, s, xx + 120, 850, 'anton', 36, WHITE, al, 'c', shadow=False)
    text(c, '200 km', 870, 800 - 420 * (1 - 0.7 * k) - 20, 'anton', 50, RED, fa(u, 0.6, 0.7), 'c', shadow=False)
    right(c, u, [('1 · REGENERĂRI MAI DESE', '', RED), ('CEVA PRODUCE FUNINGINE', 'sau filtrul are cenușă', AMBER)], dt=0.4, size=30)
@F.shot(22, flags=(SIM,))
def s22(c, t, u, d):
    with clip(c, ST_S, shake=1.5): B6.eng(c, t, 0.35 + 0.08 * math.sin(t * 7))
    side(c, t, u, [('2 · PORNIRE CARE SE LUNGEȘTE', '', AMBER), ('RALANTI CARE NU MAI ESTE ROTUND', '', AMBER), ('UN ȚĂCĂNIT CARE NU ERA', '', RED)], r=RB, size=28)
@F.shot(23, flags=(SIM, SCH))
def s23(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.15)): tb(c, ST_S, 'ext')
    a = fa(u, 0.3, 0.38); sch.panel(c, (1230, 352, 650, 230), a); F2.wave(c, (1260, 372, 590, 190), t, 0.7, 14, AMBER, a, rough=0.5)
    side(c, t, u, [('3 · MAI PUȚINĂ PUTERE JOS', 'la plecarea de pe loc', AMBER), ('UN ȘUIERAT NOU', '', RED)], r=(1230, 620, 650, 320), size=29)
@F.shot(24, flags=(SIM, ILU))
def s24(c, t, u, d):
    k = math.sin(u * math.pi * 2)
    with clip(c, ST_S): Q = B6.eng(c, t, 0.6); B6.bath(c, Q, t, 0.62 - 0.2 * max(0, k), 0.3 * max(0, -k))
    side(c, t, u, [('4 · CONSUM DE ULEI CARE CREȘTE', '', AMBER), ('SAU NIVEL DE ULEI CARE URCĂ', '', RED)], r=RB, size=29)
@F.shot(25, 'W', flags=(SCH, ILU))
def s25(c, t, u, d):
    k = fa(u, 0.2, 0.8); meter(c, (360, 380, 900, 260), 'CONSUMUL DE MOTORINĂ', ('%.1f' % (6.2 + 1.3 * k)).replace('.', ','), 'l / 100 km', 0.55 + 0.25 * k, AMBER, fa(u, 0.05, 0.12))
    text(c, '5 · CONSUM MAI MARE, FĂRĂ ALT MOTIV', 960, 760, 'anton', 50, YEL, fa(u, 0.3, 0.4), 'c')
@F.shot(26, 'W', flags=(SCH, ILU))
def s26(c, t, u, d):
    a = fa(u, 0.03, 0.1); g = (200, 320, 1000, 420); sch.panel(c, (100, 235, 1200, 640), a); axes(c, g, 'TIMP →', 'UZURA PIESEI', a); curve(c, g, [(0, 0.05), (0.4, 0.2), (0.7, 0.5), (0.9, 0.8), (1.0, 0.95)], AMBER, a, fa(u, 0.1, 0.7)); hline(c, g, 0.8, 'LIMITA', RED, a)
    sch.engine_lamp(c, g[0] + g[2] * 0.9, g[1] + g[3] * 0.2 - 70, 46, a, u > 0.65); text(c, 'SEMNELE', g[0] + g[2] * 0.5, g[1] + g[3] * 0.55, 'anton', 34, YEL, a * fa(u, 0.3, 0.4), 'c', shadow=False)
    facts(c, (1340, 300, 540, 500), [('NICIUNUL NU APRINDE UN MARTOR', '', AMBER), ('MARTORUL VINE TÂRZIU', 'piesa a ieșit deja din limite', RED)], u, t0=0.3, dt=0.35, size=28)

# ---- 4
@F.shot(27, flags=(SIM, ILU))
def s27(c, t, u, d):
    with clip(c, ST_S): Q = B6.eng(c, t, 0.6); B6.bath(c, Q, t, 0.62, 0.0)
    meter(c, R1, 'SCHIMBUL DE ULEI', '10–15.000', 'km', 0.45, GREEN, fa(u, 0.3, 0.38), mark=0.95, mark_s='30.000')
    side(c, t, u, [('ULEIUL CERUT DE CONSTRUCTOR', 'cu cenușă puțină', GREEN), ('NU LA 30.000 KM', '', RED)], r=R2, size=29, icon='ok')
@F.shot(28, 'W', flags=(SCH,))
def s28(c, t, u, d): tiles(c, u, [('TURBINA', '', GREEN, 'ok'), ('DISTRIBUȚIA', '', GREEN, 'ok'), ('FILTRUL DE PARTICULE', '', GREEN, 'ok')], h=420, dt=0.15); text(c, 'CEA MAI IEFTINĂ ASIGURARE', 960, 800, 'anton', 60, YEL, fa(u, 0.1, 0.2), 'c')
@F.shot(29, flags=(SCH,))
def s29(c, t, u, d):
    with clip(c, B4.L2): B.filt(c, B4.L2, t)
    with clip(c, B4.R2, zoom=(1.6, 1.6), focus=(760, 300)): traseu(c, (640, 200, 1100, 700), t, hl=(1,), ok=(1,))
    text(c, 'FILTRUL DE MOTORINĂ: APĂRĂ INJECȚIA', 322, 900, 'anton', 28, YEL, fa(u, 0.2, 0.3), 'c'); text(c, 'FILTRUL DE AER: APĂRĂ TURBINA', 908, 900, 'anton', 28, YEL, fa(u, 0.5, 0.6), 'c')
    side(c, t, u, [('FILTRELE, LA TIMP', '', GREEN)], r=RB, size=36, icon='ok')
@F.shot(30, 'W', flags=(SCH,))
def s30(c, t, u, d):
    n = int(fa(u, 0.3, 0.9) * 4.99); four4(c, t, u, t0=0.0, dt=0.0, ok=tuple(range(n)), h=440, dep=0.5 * (1 - fa(u, 0.3, 0.5)), soot=0.6 * (1 - fa(u, 0.7, 0.9)), names=('ADMISIA', 'INJECTOARELE', 'EGR-UL CU RĂCITORUL', 'FILTRUL DE PARTICULE') if False else N4)
    text(c, 'LA 100.000 KM ȘI APOI LA FIECARE 100.000: VERIFICATE ȘI CURĂȚATE PREVENTIV', 960, 800, 'anton', 38, GREEN, fa(u, 0.1, 0.2), 'c')
@F.shot(31, 'W', flags=(SCH,))
def s31(c, t, u, d):
    B4.flow(c, (60, 260, 1800, 230), [('LA TIMP', GREEN), ('INJECTORUL: CURĂȚAT ȘI RECALIBRAT', GREEN), ('FILTRUL: CURĂȚAT', GREEN)], u, t0=0.05, dt=0.15)
    B4.flow(c, (60, 560, 1800, 230), [('TÂRZIU, LA AVARIE', RED), ('RECONDIȚIONATE SAU ÎNLOCUITE', RED), ('TRAG DUPĂ ELE TURBINA', RED)], u, t0=0.5, dt=0.13)
@F.shot(32, 'W', flags=(SCH,))
def s32(c, t, u, d): tiles(c, u, [('NU TRAGE TARE DE MOTORUL RECE', '', GREEN, '1'), ('CÂTEVA ZECI DE SECUNDE ÎNAINTE SĂ-L OPREȘTI', 'după drum întins', GREEN, '2'), ('LASĂ REGENERĂRILE SĂ SE TERMINE', '', GREEN, '3')], dt=0.25)

# ---- 5
@F.shot(33, 'W', flags=(SCH,))
def s33(c, t, u, d): four4(c, t, u, t0=0.0, dt=0.0, hl=(0, 1, 2, 3), h=440); text(c, 'ACELEAȘI PATRU LOCURI ÎȚI SPUN ADEVĂRUL DESPRE EL', 960, 800, 'anton', 46, YEL, fa(u, 0.2, 0.3), 'c')
@F.shot(34, 'W', flags=(SCH, ILU))
def s34(c, t, u, d):
    L = [('CENUȘĂ ÎN FILTRU', '38 g', AMBER), ('FUNINGINE ÎN FILTRU', '14 g', WHITE), ('KM DE LA ULTIMA REGENERARE', '210', RED), ('CORECȚIILE INJECTOARELOR', '+0,4  −1,9  +0,2  +2,6', AMBER), ('PRESIUNE CERUTĂ / MĂSURATĂ', '1,90 / 1,82 bar', GREEN)]
    n = 1 + int(fa(u, 0.1, 0.85) * 4.99); screen(c, (160, 280, 900, 560), 'CE CITEȘTI ÎN DIAGNOZĂ (VALORI ILUSTRATIVE)', L[:n], fa(u, 0.03, 0.1), t)
    right(c, u, [('VALORILE DIN DIAGNOZĂ', '', YEL)], size=34)
@F.shot(35, 'W', flags=(SCH, SIM))
def s35(c, t, u, d):
    T = (('ÎN GALERIE', 0), ('LA GURA TURBINEI', 1), ('LA CAPĂTUL ȚEVII DE EVACUARE', 2))
    for i, r in enumerate(rowtiles(3, 250, 500)):
        al = fa(u, 0.05 + 0.2 * i, 0.13 + 0.2 * i); x, y, w, h = r
        if al <= 0: continue
        c.saveLayerAlpha(skia.Rect.MakeXYWH(x, y, w, h), int(255 * al)); sch.panel(c, r, 1.0); rr = (x + 10, y + 10, w - 20, h - 100)
        with clip(c, rr, False):
            if i == 0: gal(c, (rr[0] + 20, rr[1] + 70, rr[2] - 50, rr[3] - 110), t, dep=0.7, flap=0.6)
            elif i == 1: tb(c, rr, 'ext', v=(0.36, 0.45, 0.6))
            else: rrect(c, rr[0] + 60, rr[1] + 150, 300, 90, 40, MET, 1.0); c.drawCircle(rr[0] + 360, rr[1] + 195, 45, paint((8, 7, 6), 1.0)); dots(c, (rr[0] + 300, rr[1] + 140, 120, 110), 0.0, n=90, color=(8, 7, 6), r=6, seed=2, tw=False)
        text(c, T[i][0], x + w / 2, y + h - 40, 'anton', 32, YEL, 1.0, 'c', shadow=False); c.restore()
    text(c, 'ȚEAVĂ NEAGRĂ DE FUNINGINE = FILTRU SPART SAU SCOS', 960, 830, 'anton', 44, RED, fa(u, 0.6, 0.7), 'c')

# ---- 6
@F.shot(36, 'W', flags=(SCH,))
def s36(c, t, u, d): four4(c, t, u, t0=0.0, dt=0.0, ok=(0, 1, 2, 3), h=440, dep=0.0, soot=0.0, names=('ADMISIE CU EGR', 'INJECTOARE ȘI POMPE', 'TURBINE', 'FILTRE DE PARTICULE')); text(c, 'LE PRIVIM ÎMPREUNĂ, NU PE RÂND', 960, 800, 'anton', 54, YEL, fa(u, 0.3, 0.4), 'c')
@F.shot(37, 'W', flags=(SCH, ILU))
def s37(c, t, u, d):
    a = fa(u, 0.03, 0.1); r = (260, 250, 900, 620); sch.panel(c, r, a); text(c, 'FIȘA DE DIAGNOZĂ (EXEMPLU ILUSTRATIV)', 290, 300, 'b', 24, SOFT, a, shadow=False); S = (('ADMISIE CU EGR', 'DE FĂCUT ACUM, PREVENTIV', AMBER), ('INJECTOARE', 'ÎN REGULĂ', GREEN), ('TURBINĂ', 'ÎN REGULĂ', GREEN), ('FILTRU DE PARTICULE', 'POATE AȘTEPTA', YEL))
    for i, (s_, st, colr) in enumerate(S):
        al = a * fa(u, 0.15 + 0.15 * i, 0.23 + 0.15 * i); yy = 380 + i * 115; text(c, s_, 310, yy, 'anton', 38, WHITE, al, shadow=False); rrect(c, 760, yy - 44, 370, 62, 12, colr, al); text(c, st, 945, yy - 2, 'anton', 26, INK, al, 'c', shadow=False)
    facts(c, (1240, 320, 620, 500), [('ÎNCEPEM CU DIAGNOZA', '', YEL), ('CE MERITĂ FĂCUT ACUM', '', AMBER), ('CE POATE AȘTEPTA', '', GREEN)], u, t0=0.15, dt=0.25, size=30)
@F.shot(38, 'F', title='')
def s38(c, t, u, d):
    k = fa(t, 0.0, 0.5) * (1 - fa(t, F.dur[-1] * 0.50, F.dur[-1] * 0.50 + 0.6))
    for i, s in enumerate(['DIAGNOSTICĂM TOT', 'de la piesa care dă simptomul', 'până la rezolvarea întregii probleme,', 'de la cap la coadă']):
        text(c, s, 960, 400 + i * 78 + (30 if i else 0), 'anton', 96 if i == 0 else 54, YEL if i == 0 else WHITE, k, 'c')
    end_card2(c, (t - F.dur[-1] * 0.50 - 0.4) / 3.0)


if __name__ == '__main__': F.main()
