# -*- coding: utf-8 -*-
"""Filmul 4: „Simptome injector defect: cum afli care dintre ele e stricat” (33 de rânduri). Previzualizare landscape, voce de test.
Planșe: injectorul CRI2 (camerele valve, nozzle, exteriorul), buclele motorului, filtrul. Defectele și panourile sunt desenate la montaj și marcate pe ecran."""
from flk import *
import f03 as B
from f03 import inj, lab, side, mini, rowtiles, ENG, CYL, CV

F = Film(4)
CI = json.load(open(os.path.join(os.environ['PLATES'], 'cri_info.json')))['nozzle']
HOLES = CI['holes']; DPX = CI['dpx_g2'][1]; TIP = (540.0, 990.0)
NV = (0.5, 0.415, 0.46); CV2 = (0.52, 0.52, 0.42)
L2 = (40.0, 110.0, 565.0, 840.0); R2 = (625.0, 110.0, 565.0, 840.0)


def noz(c, rect, t, lift=0.0, spray=0.0, v=NV, a=1.0, weak=(), rich=1.0):
    """duza: acul (stratul g2) urca cu lift; jeturile pornesc din gaurile duzei. weak = gaurile infundate."""
    V = pview(rect, 'cri_nozzle_plate', v); Q = lambda x, y: V.P(x / 1080.0, y / 1920.0)
    V.draw(c, plate('cri_nozzle_plate'), a); V.draw(c, plate('cri_nozzle_fuel_hp'), a, tint=HP); V.draw(c, plate('cri_nozzle_fuel_sac'), a * (0.25 + 0.75 * lift), tint=(255, 200, 90)); glowdraw(V, c, plate('cri_nozzle_fuel_hp'), HP, 0.4 * a)
    c.save(); c.translate(0, (Q(0, DPX)[1] - Q(0, 0)[1]) * lift); V.draw(c, plate('cri_nozzle_g2'), a); c.restore()
    if spray > 0:
        for i, (p0, p1, _) in enumerate(HOLES):
            k = spray * (0.22 if i in weak else 1.0); e = (p0[0] + (p1[0] - p0[0]) * 0.55, p0[1] + (p1[1] - p0[1]) * 0.55)
            stream(c, [Q(*p0[:2]), Q(*e)], t, n=int(9 * k * rich) + 1, speed=520, color=(255, 190, 110), w=3.2 * rich, jit=10 * rich, a=a * min(1.0, k * 1.4), seed=40 + i, sm=False, tail=26)
    return V, Q
def pulse(t, per=2.6):
    """ciclul comenzii: (bobina, bila, acul) 0..1."""
    p = (t % per) / per; return seg(p, 0.12, 0.16) * (1 - seg(p, 0.55, 0.59)), seg(p, 0.16, 0.22) * (1 - seg(p, 0.57, 0.63)), seg(p, 0.24, 0.34) * (1 - seg(p, 0.62, 0.72))
def four(c, t, u, y=235.0, h=560.0, marks=None, a=1.0):
    out = []
    for i, r in enumerate(rowtiles(4, y, h, 120, 1800, 40)):
        al = a * fa(u, 0.03 + 0.05 * i, 0.10 + 0.05 * i); sch.panel(c, r, al); V = pview((r[0] + 20, r[1] + 20, r[2] - 40, r[3] - 110), 'cri_full_ext', (0.5, 0.345, 0.60)); V.draw(c, plate('cri_full_ext'), al)
        text(c, 'INJECTORUL %d' % (i + 1), r[0] + r[2] / 2, r[1] + r[3] - 62, 'b', 24, WHITE, al, 'c', shadow=False)
        if marks: text(c, marks[i][0], r[0] + r[2] / 2, r[1] + r[3] - 22, 'anton', 30, marks[i][1], al * marks[i][2], 'c', shadow=False)
        out.append(r)
    return out
def corr(c, r, vals, a=1.0, hl=None, t=0.0):
    """corectiile pe cilindri: bare in jurul liniei de zero (mm3 pe cursa, valori ilustrative)."""
    x, y, w, h = r; sch.panel(c, r, a, border=BLUE); text(c, 'TESTER · CORECȚIA CANTITĂȚII PE CILINDRI, LA RALANTI', x + 24, y + 42, 'b', 22, BLUE, a, shadow=False)
    y0 = y + h * 0.55; c.drawLine(x + 40, y0, x + w - 40, y0, paint(SOFT, a, 2)); bw = (w - 160) / 4
    for i, v in enumerate(vals):
        cx = x + 80 + bw * (i + 0.5); hh = v * h * 0.09; colr = RED if hl == i else (120, 255, 170)
        rrect(c, cx - bw * 0.28, min(y0, y0 - hh), bw * 0.56, abs(hh), 6, colr, a)
        text(c, ('%+.1f' % v).replace('.', ','), cx, (y0 - hh - 16) if v >= 0 else (y0 - hh + 44), 'anton', 40, colr, a, 'c', shadow=False); text(c, 'CIL. %d' % (i + 1), cx, y + h - 26, 'b', 24, WHITE, a, 'c', shadow=False)
        if hl == i: ring(c, (cx, y0 - hh / 2), 90, t, a, RED)
def stand(c, t, a, u):
    rrect(c, 180, 170, 560, 110, 14, (40, 46, 56), a); rrect(c, 180, 170, 560, 110, 14, (120, 128, 140), a, 3); text(c, 'STAND DE PROBĂ', 460, 240, 'anton', 44, YEL, a, 'c', shadow=False)
    for xx in (230, 660): rrect(c, xx, 280, 30, 560, 6, (40, 46, 56), a)
    rrect(c, 180, 840, 560, 40, 10, (40, 46, 56), a); V = pview((250, 285, 420, 560), 'cri_full_ext', (0.5, 0.345, 0.60)); V.draw(c, plate('cri_full_ext'), a)
    tip = V.P(0.5, 0.612); stream(c, [tip, (tip[0], tip[1] + 60)], t, n=6, speed=200, color=HP, w=3, jit=5, a=a * (0.5 + 0.5 * math.sin(t * 9) ** 2), seed=1, sm=False, tail=18)
    tubes(c, (800, 330, 330, 470), [0.52 + 0.02 * math.sin(t), 0.20], t, a * fa(u, 0.2, 0.3), labels=['INJECTAT', 'RETUR'])
def flow(c, r, items, u, t0=0.08, dt=0.16):
    """lant de casete cu sageti: (text, culoare)."""
    x, y, w, h = r; n = len(items); bw = (w - (n - 1) * 70) / n
    for i, (s, colr) in enumerate(items):
        al = fa(u, t0 + dt * i, t0 + dt * i + 0.08); xx = x + i * (bw + 70)
        if al <= 0: continue
        rrect(c, xx, y, bw, h, 16, (16, 21, 29), 0.95 * al); rrect(c, xx, y, bw, h, 16, colr, al, 3); badge(c, (xx + 44, y + 48), str(i + 1), colr, al, 24)
        L = wrap(s, 'anton', 40, bw - 40)
        for k, l in enumerate(L): text(c, l, xx + bw / 2, y + h / 2 + 30 + (k - (len(L) - 1) / 2) * 50, 'anton', 40, WHITE, al, 'c', shadow=False)
        if i < n - 1: text(c, '→', xx + bw + 35, y + h / 2 + 18, 'xb', 50, SOFT, al, 'c', shadow=False)
LEAK = [(540, 985), (540, 900), (540, 800), (440, 760), (440, 620), (540, 520), (540, 320)]

# ---- 0 · carligul
@F.shot(1)
def s1(c, t, u, d):
    with clip(c, ST_S, zoom=(1.10, 1.24), focus=(615, 400), shake=3.2 * (1 - fa(u, 0.60, 0.66))):
        loop(c, ST_S, 'A_motor', t, ENG, speed=0.5); dots(c, (600, 110, 560, 360), t, n=int(70 * fa(u, 0.18, 0.3)), color=(72, 72, 78), r=18, seed=3, drift=(30, -70), a=0.45, tw=False)
    facts(c, (1230, 352, 650, 300), [('TREPIDEAZĂ', '', RED), ('ȚĂCĂNE', '', RED), ('FUMEGĂ', '', RED)], u, t0=0.03, dt=0.09, size=30, icon='x')
    status(c, 1230, 650, 650, 'UN INJECTOR SCHIMBAT', '', GREEN, fa(u, 0.55, 0.62), 36); status(c, 1230, 770, 650, 'NU SE SCHIMBĂ NIMIC', '', RED, fa(u, 0.74, 0.8), 36)
@F.shot(2)
def s2(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.04)): B.injfull(c, ST_S, cut=ease(seg(u, 0.12, 0.60)))
    side(c, t, u, [('CE SE STRICĂ ÎN EL', '', RED), ('CE SIMȚI LA FIECARE DEFECT', '', AMBER), ('CELE TREI PROBE', 'care arată adevărul', GREEN)], r=(1230, 352, 650, 500), size=30)

# ---- 1 · cum lucreaza un injector
@F.shot(3)
def s3(c, t, u, d):
    with clip(c, ST_S): loop(c, ST_S, 'D_cilindru', t, CYL, n=91, speed=0.35)
    side(c, t, u, [('O SUPAPĂ FOARTE RAPIDĂ', 'deschide și închide în mai puțin de o miime de secundă', YEL), ('DE MAI MULTE ORI LA O ARDERE', 'injecția pilot, apoi cea principală', HP)], r=(1230, 352, 650, 500), size=28)
@F.shot(4)
def s4(c, t, u, d):
    with clip(c, ST_S): res = B.dive(c, ST_S, seg(now('tc'), 0.3, 2.7), 'valve', CV2, lambda r, v: inj(c, r, t, v))
    if res: V, Q = res; lab(c, Q(540, 987), 'CAMERA DE COMANDĂ', 200, -60, fa(u, 0.40, 0.48), AMBER); lab(c, Q(500, 1290), 'PISTONUL DE COMANDĂ', 210, 40, fa(u, 0.55, 0.63)); lab(c, Q(382, 640), 'BOBINA', -150, -40, fa(u, 0.28, 0.36))
    side(c, t, u, [('ACUL NU ESTE RIDICAT DE BOBINĂ', '', YEL), ('PRESIUNEA MOTORINEI ÎL ȚINE ÎNCHIS', 'apasă pe pistonul de comandă, deasupra acului', AMBER)], r=(1230, 352, 650, 500), size=27)
@F.shot(5)
def s5(c, t, u, d):
    co, ba, ne = pulse(t)
    with clip(c, L2):
        V = pview(L2, 'cri_valve_plate', (0.5, 0.44, 0.30)); Q = lambda x, y: V.P(x / 1080.0, y / 1920.0)
        for l in ('plate', 'fuel_hp', 'fuel_ctrl', 'fuel_lp', 'coil'): V.draw(c, plate('cri_valve_' + l), 1.0, tint=B.TINT.get(l))
        V.draw(c, plate('cri_valve_coil'), 0.7 * co, tint=YEL)
        c.save(); c.translate(0, -9.0 * ba); V.draw(c, plate('cri_valve_g1'), 1.0); c.restore(); V.draw(c, plate('cri_valve_g2'), 1.0); V.draw(c, plate('cri_valve_spr_arm'), 1.0)
        stream(c, [Q(*p) for p in LEAK[:5]], t, n=9, speed=260, color=RET, w=4, jit=3, a=ba, seed=2, sm=False)
    with clip(c, R2): V2, Q2 = noz(c, R2, t, lift=ne, spray=ne)
    rrect(c, 52, 850, 541, 88, 12, INK, 0.9); rrect(c, 637, 850, 541, 88, 12, INK, 0.9)
    text(c, '1 · BOBINA', 72, 906, 'anton', 34, YEL if co > 0.5 else SOFT, 1.0, shadow=False); text(c, '2 · BILA SE DESCHIDE', 270, 906, 'anton', 34, YEL if ba > 0.5 else SOFT, 1.0, shadow=False)
    text(c, '3 · ACUL SE RIDICĂ', 657, 906, 'anton', 34, YEL if ne > 0.5 else SOFT, 1.0, shadow=False)
    side(c, t, u, [('BOBINA DESCHIDE SUPAPA CU BILĂ', '', YEL), ('PRESIUNEA DE DEASUPRA PISTONULUI CADE', '', AMBER), ('PRESIUNEA DE LA VÂRF RIDICĂ ACUL', '', HP)], r=(1230, 352, 650, 560), size=26)
@F.shot(6)
def s6(c, t, u, d):
    with clip(c, ST_S): V, Q = inj(c, ST_S, t, cyc=1.0); stream(c, [Q(*p) for p in LEAK], t, n=10, speed=260, color=RET, w=4, jit=3, a=pulse(t)[1], seed=2, sm=False)
    lab(c, Q(540, 300), 'RETUR', 170, -40, fa(u, 0.10, 0.18), LP); lab(c, Q(540, 839), 'SUPAPA CU BILĂ', 210, -30, fa(u, 0.3, 0.38))
    side(c, t, u, [('MOTORINA FOLOSITĂ LA COMANDĂ', 'pleacă pe retur', LP), ('ȚINE MINTE RETURUL', 'este primul lucru care se schimbă când injectorul se uzează', YEL)], r=(1230, 352, 650, 500), size=27)

# ---- 2 · ce se strica si ce simti
@F.shot(7, flags=(SIM,))
def s7(c, t, u, d):
    k = fa(u, 0.12, 0.3)
    with clip(c, ST_S): V, Q = inj(c, ST_S, t); ring(c, Q(540, 842), 46, t, k, RED); stream(c, [Q(*p) for p in LEAK], t, n=int(22 * k), speed=230, color=RET, w=4.5, jit=3, a=1.0, seed=2, sm=False)
    lab(c, Q(540, 842), 'SCAUNUL BILEI, UZAT', 210, -30, fa(u, 0.14, 0.22), RED); lab(c, Q(540, 300), 'SCURGERE CONTINUĂ PE RETUR', 170, -40, fa(u, 0.32, 0.4), RED)
    side(c, t, u, [('MOTORINA SCAPĂ PE RETUR TOT TIMPUL', '', RED), ('PRESIUNEA DIN RAMPĂ SE FACE GREU', '', RED)], hl=(6,), icon='x', size=26)
@F.shot(8)
def s8(c, t, u, d):
    with clip(c, ST_S): loop(c, ST_S, 'A_motor', t, ENG, speed=0.35)
    status(c, 1230, 380, 650, 'PORNIRE GREA', 'mai ales cu motorul cald', RED, fa(u, 0.08, 0.16), 44); status(c, 1230, 540, 650, 'AVARIE LA ACCELERARE', '', RED, fa(u, 0.5, 0.58), 40); mini(c, t, (6,))
@F.shot(9, flags=(SIM,))
def s9(c, t, u, d):
    k = fa(u, 0.3, 0.5); sp = 0.5 + 0.5 * math.sin(t * 5) ** 2
    with clip(c, ST_S):
        res = B.dive(c, ST_S, seg(now('tc'), 0.2, 2.4), 'nozzle', NV, lambda r, v: noz(c, r, t, lift=1.0, spray=sp, weak=(1, 2, 5) if k > 0.5 else (), v=v))
        if res: V, Q = res; p0 = Q(505, 985); p1 = Q(575, 1035); dots(c, (p0[0], p0[1], p1[0] - p0[0], p1[1] - p0[1]), t, n=int(46 * k), color=(26, 22, 20), r=4.0, seed=3, tw=False)
    if res: lab(c, Q(*TIP), 'GĂURILE DUZEI: CAM CÂT UN FIR DE PĂR', 150, -170, fa(u, 0.30, 0.38)); lab(c, Q(520, 1010), 'CALAMINĂ: JET STRÂMB, SLAB', -160, 150, fa(u, 0.42, 0.5), RED)
    side(c, t, u, [('SE ÎNGUSTEAZĂ', 'de la calamină', RED), ('SAU SE LĂRGESC', 'de la uzură', RED)], r=(1230, 352, 650, 500), size=28)
@F.shot(10, flags=(SIM,))
def s10(c, t, u, d):
    k = u > 0.5
    with clip(c, ST_S): noz(c, ST_S, t, lift=1.0, spray=0.5 + 0.5 * math.sin(t * 5) ** 2, weak=() if k else (0, 1, 2, 3, 4, 5, 6, 7), rich=1.9 if k else 1.0)
    rrect(c, 250, 842, 730, 86, 12, INK, 0.9); note(c, 'UZATĂ: PREA MULTĂ MOTORINĂ' if k else 'ÎNFUNDATĂ: PREA PUȚINĂ MOTORINĂ', 615, 900, 1.0, RED, 40)
    facts(c, (1230, 352, 650, 250), [('CILINDRUL TRAGE MAI SLAB', 'motorul trepidează', RED)], u, t0=0.08, size=27, icon='x')
    facts(c, (1230, 560, 650, 380), [('FUM NEGRU', '', RED), ('CONSUM', '', RED), ('FUNINGINE ÎN FILTRUL DE PARTICULE', '', RED)], u, t0=0.52, dt=0.1, size=27, icon='x')
@F.shot(11, flags=(SIM,))
def s11(c, t, u, d):
    with clip(c, ST_S):
        V, Q = noz(c, ST_S, t); a = fa(u, 0.3, 0.4)
        for i in range(3):
            ph = (t * 0.55 + i / 3.0) % 1.0; p = Q(540, 1000 + 330 * ph * ph); c.drawOval(skia.Rect.MakeXYWH(p[0] - 7, p[1] - 10, 14, 22), paint((255, 190, 110), a * (1 - ph * 0.6)))
        ring(c, Q(*TIP), 50, t, a, RED)
    lab(c, Q(*TIP), 'ACUL NU MAI ÎNCHIDE ETANȘ', 170, -150, fa(u, 0.32, 0.4), RED); lab(c, Q(540, 1200), 'PICĂ DUPĂ ÎNCHIDERE', 170, 60, fa(u, 0.5, 0.58), RED)
    side(c, t, u, [('CEL MAI PERICULOS DEFECT', 'injectorul picură', RED)], r=(1230, 352, 650, 300), size=30)
@F.shot(12, flags=(SIM,))
def s12(c, t, u, d):
    with clip(c, ST_S): loop(c, ST_S, 'D_cilindru', t, CYL, n=91, speed=0.35)
    side(c, t, u, [('MOTORINA PICURATĂ ARDE TÂRZIU', 'și necontrolat', RED), ('ȚĂCĂNIT METALIC · FUM LA RECE', '', RED), ('SPALĂ ULEIUL', 'de pe peretele cilindrului', RED)], r=(1230, 352, 650, 560), size=27, icon='x')
@F.shot(13, flags=(SIM,))
def s13(c, t, u, d):
    with clip(c, ST_S):
        Q = loop(c, ST_S, 'D_cilindru', t, CYL, n=91, speed=0.25); p = Q(470, 1285); k = fa(u, 0.15, 0.6)
        for i in range(7): c.drawCircle(p[0], p[1], 90 * k * (1 - i / 7.0) + 6, paint((255, 120 + 18 * i, 30 + 20 * i), 0.16 * k))
        ring(c, p, 80, t, k, RED)
    lab(c, p, 'PISTONUL SE ÎNCINGE ÎNTR-UN SINGUR PUNCT', 120, 120, fa(u, 0.2, 0.28), RED)
    side(c, t, u, [('PISTONUL SE POATE TOPI', '', RED), ('UN INJECTOR STRICĂ UN MOTOR', '', RED)], r=(1230, 352, 650, 400), size=30, icon='x')
@F.shot(14, flags=(SIM,))
def s14(c, t, u, d):
    with clip(c, ST_S): V, Q = inj(c, ST_S, t); on = int(t * 7) % 3 != 0; V.draw(c, plate('cri_valve_coil'), 0.6 if on else 0.0, tint=YEL); ring(c, Q(382, 560), 80, t, fa(u, 0.1, 0.18), RED)
    lab(c, Q(382, 560), 'BOBINA: CONTACT ÎNTRERUPT', 60, 330, fa(u, 0.12, 0.2), RED)
    side(c, t, u, [('BOBINA SAU ELEMENTUL PIEZO', 'mufa, cablajul', YEL), ('PERFECT PE STAND', '', GREEN), ('RATEURI PE MOTOR, LA CALD', '', RED)], r=(1230, 352, 650, 560), size=27)
@F.shot(15, flags=(SIM,))
def s15(c, t, u, d):
    k = fa(u, 0.35, 0.6)
    with clip(c, ST_S):
        V, Q = noz(c, ST_S, t)
        for sg in (-1, 1): stream(c, [Q(540 + sg * 62, 960), Q(540 + sg * 70, 520), Q(540 + sg * 190, 440), Q(540 + sg * 200, 250)], t, n=int(12 * k), speed=120, color=(170, 170, 170), w=4, jit=5, a=0.9, seed=3 + sg, sm=False)
        for sg in (-1, 1): p0 = Q(540 + sg * 60 - 22, 250); p1 = Q(540 + sg * 60 + 22, 470); dots(c, (p0[0], p0[1], p1[0] - p0[0], p1[1] - p0[1]), t, n=int(60 * k), color=(24, 20, 18), r=4.5, seed=6 + sg, tw=False)
        ring(c, Q(387, 453), 46, t, fa(u, 0.12, 0.2))
    lab(c, Q(387, 453), 'ȘAIBA DE CUPRU', -150, -120, fa(u, 0.14, 0.22)); lab(c, Q(610, 700), 'GAZELE URCĂ PE LÂNGĂ INJECTOR', 170, 60, fa(u, 0.4, 0.48), RED)
    side(c, t, u, [('ȘAIBA ETANȘEAZĂ CILINDRUL', '', YEL), ('DACĂ SCAPĂ', 'gazele îngroapă injectorul în calamină', RED)], r=(1230, 352, 650, 400), size=28)

# ---- 3 · ce doar seamana
@F.shot(16, 'W', flags=(SCH,))
def s16(c, t, u, d):
    T = rowtiles(3, 235, 600); S = [('COMPRESIE MICĂ', 'trepidează la fel'), ('EGR RĂMAS DESCHIS', 'fumegă la fel'), ('POMPĂ SLABĂ', 'pornește la fel de greu')]
    for i, r in enumerate(T):
        al = fa(u, 0.06 + 0.26 * i, 0.14 + 0.26 * i); x, y, w, h = r
        if al <= 0: continue
        c.saveLayerAlpha(skia.Rect.MakeXYWH(x, y, w, h), int(255 * al)); sch.panel(c, r, 1.0); rr = (x + 12, y + 12, w - 24, h - 170)
        with clip(c, rr, False):
            if i == 0: loop(c, rr, 'D_cilindru', t, CYL, n=91, speed=0.3)
            elif i == 2: loop(c, rr, 'B_pompa_inalta', t, B.PMP, speed=0.3)
            else:
                cy = y + 210; c.drawLine(x + 50, cy, x + w - 50, cy, paint((70, 70, 70), 1.0, 46)); stream(c, [(x + 50, cy), (x + w - 50, cy)], t, n=22, speed=120, color=(40, 40, 40), w=7, jit=14, a=1.0, seed=2, sm=False)
                rrect(c, x + w / 2 - 14, cy - 110, 28, 90, 6, (150, 158, 170), 1.0); text(c, 'GAZE ARSE ÎN ADMISIE', x + w / 2, cy + 90, 'b', 22, SOFT, 1.0, 'c', shadow=False)
        text(c, S[i][0], x + w / 2, y + h - 98, 'anton', 44, YEL, 1.0, 'c', shadow=False); text(c, S[i][1], x + w / 2, y + h - 46, 'sb', 28, WHITE, 1.0, 'c', shadow=False); c.restore()
@F.shot(17, 'W')
def s17(c, t, u, d):
    four(c, t, u, marks=[('?', YEL, 1.0)] * 4); note(c, 'NU SE SCHIMBĂ DUPĂ URECHE. SE PROBEAZĂ.', 960, 880, fa(u, 0.45, 0.55), YEL, 56)

# ---- 4 · cele trei probe
def right(c, u, items, **kw): facts(c, (1268, 240, 604, 600), items, u, t0=kw.pop('t0', 0.12), dt=kw.pop('dt', 0.3), size=29, **kw)
@F.shot(18, 'W', flags=(ILU,))
def s18(c, t, u, d):
    corr(c, (60, 225, 1160, 700), [0.3 + 0.1 * math.sin(t * 3), -0.4 + 0.1 * math.sin(t * 2.3), 0.2 + 0.1 * math.sin(t * 2.7), -0.1 + 0.1 * math.sin(t * 3.4)], fa(u, 0.03, 0.1))
    right(c, u, [('PROBA 1, PE MAȘINĂ', 'corecțiile, citite în diagnoză', GREEN), ('LA RALANTI', 'calculatorul adaugă sau scade motorină la fiecare cilindru', YEL)])
@F.shot(19, 'W', flags=(ILU,))
def s19(c, t, u, d):
    k = ease(seg(u, 0.08, 0.35)); corr(c, (60, 225, 1160, 700), [0.3, -0.4, 0.2 + 3.2 * k, -0.1], 1.0, hl=2 if k > 0.6 else None, t=t)
    right(c, u, [('ARATĂ CILINDRUL CU PROBLEMA', '', YEL), ('NU ARATĂ CAUZA', 'injectorul sau compresia?', RED)], t0=0.3)
@F.shot(20, 'W', flags=(SCH,))
def s20(c, t, u, d):
    a = fa(u, 0.03, 0.1); sch.panel(c, (60, 225, 1160, 700), a); f = seg(u, 0.2, 1.0); rettest(c, (120, 245, 1040, 665), [0.22 * f, 0.25 * f, 0.20 * f, 0.24 * f], t, a)
    right(c, u, [('PROBA 2, TOT PE MAȘINĂ', 'testul de retur', GREEN), ('CÂTE O EPRUBETĂ LA FIECARE INJECTOR', 'cu motorul pornit sau învârtit la demaror', LP)])
@F.shot(21, 'W', flags=(SCH, ILU))
def s21(c, t, u, d):
    sch.panel(c, (60, 225, 1160, 700), 1.0); f = seg(u, 0.0, 0.7); rettest(c, (120, 245, 1040, 665), [0.22 + 0.04 * f, 0.25 + 0.04 * f, min(1.0, 0.2 + 1.2 * f), 0.24 + 0.04 * f], t, 1.0, bad=2 if f > 0.4 else None)
    right(c, u, [('UMPLE EPRUBETA CU MULT ÎNAINTEA CELORLALTE', '', RED), ('SUPAPA DE COMANDĂ ESTE UZATĂ', '', RED)], t0=0.25)
@F.shot(22, flags=(SCH, ILU))
def s22(c, t, u, d):
    with clip(c, ST_S): stand(c, t, fa(u, 0.02, 0.08), u)
    bars(c, (1230, 352, 650, 480), [(s, v * fa(u, 0.3 + 0.1 * i, 0.4 + 0.1 * i), GREEN, 'MĂSURAT') for i, (s, v) in enumerate((('RALANTI', 0.2), ('INJECȚIE PILOT', 0.12), ('SARCINĂ PLINĂ', 0.9), ('RETUR', 0.3), ('ETANȘEITATE', 1.0)))], fa(u, 0.2, 0.28), size=22)
    status(c, 1230, 850, 650, 'PROBA 3, CEA CARE HOTĂRĂȘTE', '', GREEN, fa(u, 0.03, 0.1), 30)
@F.shot(23, 'W', flags=(SCH, ILU))
def s23(c, t, u, d):
    four(c, t, u, marks=[('LA LIMITĂ', AMBER, fa(u, 0.62, 0.7)), ('LA LIMITĂ', AMBER, fa(u, 0.66, 0.74)), ('IEȘIT DIN TOLERANȚĂ', RED, fa(u, 0.3, 0.38)), ('LA LIMITĂ', AMBER, fa(u, 0.7, 0.78))])
    note(c, 'ACEIAȘI KILOMETRI · ACEEAȘI MOTORINĂ', 960, 880, fa(u, 0.18, 0.26), YEL, 50)
@F.shot(24)
def s24(c, t, u, d):
    with clip(c, ST_S): loop(c, ST_S, 'A_motor', t, ENG, speed=0.7)
    side(c, t, u, [('PATRU INJECTOARE CARE DAU LA FEL', 'doar așa motorul merge rotund', GREEN)], r=(1230, 352, 650, 300), size=30, icon='ok')

# ---- 5 · dupa reparatie
@F.shot(25, flags=(ILU,))
def s25(c, t, u, d):
    with clip(c, ST_S):
        V = pview(ST_S, 'cri_full_ext', (0.5, 0.20, 0.30)); V.draw(c, plate('cri_full_ext'), 1.0); p = V.P(0.5, 0.10); a = fa(u, 0.3, 0.4)
        rrect(c, p[0] + 120, p[1] - 10, 400, 90, 12, (16, 21, 29), a); rrect(c, p[0] + 120, p[1] - 10, 400, 90, 12, YEL, a, 3); text(c, 'COD: 7H4K 2M9Q', p[0] + 320, p[1] + 52, 'anton', 44, YEL, a, 'c', shadow=False); c.drawLine(p[0] + 20, p[1] + 36, p[0] + 120, p[1] + 36, paint(YEL, a, 3))
    screen(c, (1230, 352, 650, 300), 'TESTER · CODARE INJECTOARE', [('CILINDRUL 3 · COD', '7H4K 2M9Q'), ('STARE', 'SCRIS ÎN CALCULATOR' if u > 0.75 else 'SE SCRIE...')], fa(u, 0.55, 0.63), t)
    side(c, t, u, [('NICIUN INJECTOR NU ESTE IDENTIC CU ALTUL', '', YEL), ('CODUL ÎI DESCRIE ABATERILE', '', YEL)], r=(1230, 670, 650, 270), size=24)
@F.shot(26, 'W', flags=(ILU,))
def s26(c, t, u, d):
    corr(c, (60, 225, 1160, 700), [2.4 + 0.5 * math.sin(t * 5), -2.9 + 0.5 * math.sin(t * 4.1), 1.8 + 0.5 * math.sin(t * 6), -2.2 + 0.5 * math.sin(t * 3.3)], fa(u, 0.03, 0.1), hl=None)
    right(c, u, [('FĂRĂ COD', 'calculatorul comandă un injector pe care nu-l cunoaște', RED), ('RALANTI ASPRU · FUM · CONSUM', '', RED)], icon='x')
@F.shot(27, flags=(SCH,))
def s27(c, t, u, d):
    with clip(c, ST_S): V, Q = noz(c, ST_S, t); ring(c, Q(387, 453), 46, t, fa(u, 0.08, 0.16), GREEN)
    lab(c, Q(387, 453), 'ȘAIBĂ DE CUPRU NOUĂ', -150, -120, fa(u, 0.1, 0.18), GREEN); lab(c, Q(700, 470), 'SCAUN CURĂȚAT', 150, 60, fa(u, 0.4, 0.48), GREEN)
    side(c, t, u, [('ȘAIBĂ DE CUPRU NOUĂ', '', GREEN), ('SCAUN CURĂȚAT', '', GREEN), ('STRÂNGERE LA CUPLU', '', GREEN)], r=(1230, 352, 650, 500), size=30, icon='ok')

# ---- 6 · ce le strica si ce poti face
@F.shot(28, flags=(SIM,))
def s28(c, t, u, d):
    with clip(c, ST_S):
        V, Q = inj(c, ST_S, t); p0 = Q(560, 900); p1 = Q(900, 1260)
        for k, (colr, sd) in enumerate((((40, 30, 22), 1), (WAT, 2), ((235, 240, 255), 3), ((240, 228, 190), 4))): dots(c, (p0[0], p0[1], p1[0] - p0[0], p1[1] - p0[1]), t, n=int(26 * fa(u, 0.1 + 0.18 * k, 0.2 + 0.18 * k)), color=colr, r=4.5, seed=sd, drift=(-25, -18))
    side(c, t, u, [('PARTICULE', '', RED), ('APĂ', '', WAT), ('AER', '', WHITE), ('PILITURA VENITĂ DE LA POMPĂ', '', AMBER)], r=(1230, 352, 650, 330), size=26, hl=(6,), specks=0.8)
@F.shot(29)
def s29(c, t, u, d):
    with clip(c, ST_S): B.filt(c, ST_S, t)
    side(c, t, u, [('FILTRU DE MOTORINĂ SCHIMBAT LA TIMP', '', GREEN), ('STAȚII SIGURE', 'niciodată din bidoane', GREEN), ('NICIUN KILOMETRU CU BENZINĂ ÎN REZERVOR', '', RED)], r=(1230, 352, 650, 330), size=24, icon='ok', hl=(2,))
@F.shot(30, 'W')
def s30(c, t, u, d):
    for i, (ttl, colr, its, t0) in enumerate((('PRINS LA TIMP', GREEN, [('SE CURĂȚĂ', '', GREEN), ('SE RECALIBREAZĂ', '', GREEN)], 0.08), ('LĂSAT SĂ PICURE', RED, [('UN FILTRU DE PARTICULE', '', RED), ('O TURBINĂ', '', RED), ('SAU UN PISTON', '', RED)], 0.45))):
        r = (60 + 920 * i, 235, 880, 640); al = fa(u, t0, t0 + 0.08); sch.panel(c, r, al, border=colr); text(c, ttl, r[0] + 440, r[1] + 100, 'anton', 72, colr, al, 'c', shadow=False)
        facts(c, (r[0] + 80, r[1] + 170, 720, 420), its, u, t0=t0 + 0.08, dt=0.1, size=36, icon='ok' if i == 0 else 'x')

# ---- 7 · ce facem noi
@F.shot(31, 'W')
def s31(c, t, u, d):
    flow(c, (60, 330, 1800, 300), [('PROBĂ PE STAND', YEL), ('RECONDIȚIONARE CU PIESE NOI', YEL), ('PROBĂ DIN NOU', YEL), ('CODARE', GREEN)], u, t0=0.06, dt=0.2)
@F.shot(32, 'W', flags=(SCH,))
def s32(c, t, u, d):
    n = 1 + int(seg(u, 0.1, 1.0) * 5.99); circuit(c, (60, 225, 1180, 700), t, hl=(n,), big=True, names=True)
    right(c, u, [('CĂUTĂM CE LE-A STRICAT', '', YEL), ('CA SETUL REPARAT', 'să nu pățească la fel', GREEN)])
@F.shot(33, 'F', title='')
def s33(c, t, u, d):
    k = fa(t, 0.0, 0.5) * (1 - fa(t, F.dur[-1] * 0.50, F.dur[-1] * 0.50 + 0.6))
    for i, s in enumerate(['DIAGNOSTICĂM TOT', 'de la piesa care dă simptomul', 'până la rezolvarea întregii probleme,', 'de la cap la coadă']):
        text(c, s, 960, 400 + i * 78 + (30 if i else 0), 'anton', 96 if i == 0 else 54, YEL if i == 0 else WHITE, k, 'c')
    end_card2(c, (t - F.dur[-1] * 0.50 - 0.4) / 3.0)


if __name__ == '__main__': F.main()
