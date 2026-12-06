# -*- coding: utf-8 -*-
"""Filmul 2 · Injectoarele: scenele, câte una pe rândul din script.py. Planșele: injectorul Bosch CRI2 (blender_cri2) + piesele desfăcute."""
from pk import *
import json

D = PL + '/cri/'
INF = json.load(open(D + 'cri_info.json'))
def an(n, cam='full', o=(0, 0)): return (INF[cam]['anch'][n][0] + o[0], INF[cam]['anch'][n][1] + o[1])
KV = INF['valve']['lens'] / INF['full']['lens']
HP, LP = '#FF6A3D', '#2F8CFF'
FILES = dict(sec='cri_full_plate', coil='cri_full_coil', sa='cri_full_spr_arm', sn='cri_full_spr_noz', g1='cri_full_g1', g2='cri_full_g2', ext='cri_full_ext',
             vP='cri_valve_plate', vC='cri_valve_coil', vS='cri_valve_spr_arm', v1='cri_valve_g1', v2='cri_valve_g2', nP='cri_nozzle_plate', n2='cri_nozzle_g2')
FUEL = dict(fhp=('cri_full_fuel_hp', HP), fct=('cri_full_fuel_ctrl', HP), flp=('cri_full_fuel_lp', LP), fsa=('cri_full_fuel_sac', HP),
            vfh=('cri_valve_fuel_hp', HP), vfc=('cri_valve_fuel_ctrl', HP), vfl=('cri_valve_fuel_lp', LP), nfh=('cri_nozzle_fuel_hp', HP), nfs=('cri_nozzle_fuel_sac', HP))
_L = {}
def L(n):
    if n not in _L:
        if n in FILES: _L[n] = Lay(D + FILES[n] + '.png')
        elif n in FUEL: _L[n] = Lay('', arr=colorize(D + FUEL[n][0] + '.png', FUEL[n][1]))
        elif n == 'noz' and os.path.exists(D + 'new/noz2.png'): _L[n] = Lay(D + 'new/noz2.png', den=2)
        elif n == 'valve' and os.path.exists(D + 'new/valveV.png'):
            a = INF['valve']['anch']['ball']; b = INF['full']['anch']['ball']; _L[n] = Lay(D + 'new/valveV.png', ox=b[0] - a[0] / KV, oy=b[1] - a[1] / KV, den=KV)
        else: _L[n] = Lay(D + 'new/%s.png' % n)
    return _L[n]

BB = (366, 150, 666, 1181)
VI = View.fit(BB, 30)
VIL = View(VI.cx + 215 / VI.s, VI.cy, VI.s)                      # injectorul în stânga scenei
def pu(t, w=5.0): return .62 + .38 * math.sin(t * w)


def inj(cv, v, l1=0.0, l2=0.0, a=1.0, fuel=0.0):
    """Injectorul în secțiune; l1 = ridicarea supapei de control, l2 = ridicarea acului (0..1)."""
    put(cv, L('sec'), v, a=a)
    if fuel > 0:
        put(cv, L('fhp'), v, a=a * fuel * .95); put(cv, L('fct'), v, a=a * fuel * (.95 - .55 * l1)); put(cv, L('flp'), v, a=a * fuel * (.45 + .5 * l1)); put(cv, L('fsa'), v, a=a * fuel * l2)
    for n in ('coil', 'sa', 'sn'): put(cv, L(n), v, a=a)
    put(cv, L('g1'), v, dy=INF['full']['dpx_g1'][1] * l1, a=a); put(cv, L('g2'), v, dy=INF['full']['dpx_g2'][1] * l2, a=a)


def cyc(t, T=1.9):
    """O ardere: preinjecție, injecție principală, postinjecție -> (supapă, ac, fracția din ciclu)."""
    f = (t % T) / T; l1 = l2 = 0.0
    for a, b in ((.06, .16), (.30, .66), (.80, .90)):
        l1 = max(l1, sm((f - a) / .025) * (1 - sm((f - b) / .025))); l2 = max(l2, sm((f - a - .02) / .03) * (1 - sm((f - b - .015) / .03)))
    return l1, l2, f


def spray(cv, tip, k, s=1.0, bad=0.0, t=0.0):
    """Jetul la vârful duzei (desenat): fin și larg când e bun; gros și puține fire când duza e uzată."""
    if k <= 0.01: return
    n = 7
    for j in range(n):
        ang = math.radians(90 + (j - (n - 1) / 2) * 23); L_ = 190 * s * k * (.85 + .15 * h01(j, 3))
        if bad < 1:
            for q in range(5):
                a2 = ang + (q - 2) * .035; cv.drawLine(tip[0], tip[1], tip[0] + L_ * math.cos(a2), tip[1] + L_ * math.sin(a2), P(HP, .32 * k * (1 - bad), stroke=2.2 * s))
            for q in range(6):
                f = ((t * 2.2 + q / 6 + j * .13) % 1); cv.drawCircle(tip[0] + L_ * f * math.cos(ang), tip[1] + L_ * f * math.sin(ang), 2.6 * s, P('#FFC08A', .8 * k * (1 - bad) * (1 - f)))
        if bad > 0 and j in (1, 4, 5):
            Lb = L_ * (.55 if j != 4 else .9); cv.drawLine(tip[0], tip[1], tip[0] + Lb * math.cos(ang), tip[1] + Lb * math.sin(ang), P(HP, .85 * k * bad, stroke=(11 if j == 4 else 6) * s))
            f = (t * .9 + j * .31) % 1; cv.drawCircle(tip[0] + (Lb + 60 * f) * math.cos(ang), tip[1] + (Lb + 60 * f) * math.sin(ang) + 40 * f * f, 7 * s, P(HP, .9 * bad * (1 - f)))


TV, TN = (800, 530), (810, 945)                                   # unde ajung piesele scoase: supapa, duza
def outs(cv, v, e, st, lab=True, col=R, a=1.0):
    """Supapa de control și duza scoase din injector, mărite, cu etichete."""
    x, y = callout(cv, v, L('valve'), TV, 2.4, e, col, a=a, **st)
    if lab: label(cv, v, (x + 60, y - 150), 'SUPAPA DE CONTROL', 't', col, a * sm(e * 2 - 1), 34, screen=True, size=28)
    x, y = callout(cv, v, L('noz'), TN, 1.4, e, col, a=a, **st)
    if lab: label(cv, v, (x - 40, y + 40), 'DUZA', 'l', col, a * sm(e * 2 - 1), 60, screen=True, size=28)


def s1(cv, K):
    e = eio(K.seg(.40, .72)); v = VI.zoom(1 + .04 * K.u); inj(cv, v); al = (1 - sm(K.seg(.25, .4))) * (.5 + .5 * math.sin(K.t * 9))
    put(cv, L('ext'), v, dx=-e * 60, a=1 - e, aura=R, aa=al)


def s2(cv, K):
    v = VIL; inj(cv, v); r = sm(K.seg(.05, .3)); p = pu(K.t)
    for n in ('noz', 'valve'): put(cv, L(n), v, tint=R, k=.6 * r, aura=R, aa=r * p)
    e1 = eout(K.seg(.50, .72)); e2 = eout(K.seg(.14, .36))
    x, y = callout(cv, v, L('noz'), TN, 1.4, e2, R, tint=R, k=.5, aura=R, aa=p, a=cl(e2 * 4)); label(cv, v, (x - 40, y + 40), '1 · DUZA', 'l', R, sm(e2 * 2 - 1), 60, screen=True, size=28)
    x, y = callout(cv, v, L('valve'), TV, 2.4, e1, R, tint=R, k=.5, aura=R, aa=p, a=cl(e1 * 4)); label(cv, v, (x + 60, y - 150), '2 · SUPAPA DE CONTROL', 't', R, sm(e1 * 2 - 1), 34, screen=True, size=28)


def s3(cv, K):
    v = VIL; b = sm(K.seg(.02, .14)); out = eio(K.seg(.26, .46)); inn = eout(K.seg(.48, .74)); back = eio(K.seg(.84, 1)); p = pu(K.t)
    put(cv, L('body'), v, aura=B, aa=b * (1 - back)); inj(cv, v, a=back)
    label(cv, v, (BB[0] + 20, 560), 'CORPUL RĂMÂNE', 'l', B, b * (1 - back), 90)
    if out < 1: cv.save(); cv.translate(out * 420, 0); outs(cv, v, 1, dict(tint=R, k=.55, aura=R, aa=p), False, R, 1 - out); cv.restore()
    if inn > 0: cv.save(); cv.translate((1 - inn) * 420, 0); outs(cv, v, 1 - back, dict(aura=G, aa=1), False, G, cl(inn * 3)); cv.restore()
    chip(cv, 300, ST[3] - 50, 'PIESE NOI', G, sm(K.seg(.6, .74)) * (1 - back), 32)


def stand(cv, K, val=.85, items=None, col=Y):
    """Standul de probă, schematic: injectorul prins, manometrul, eprubetele de măsură."""
    a = K.ts(0, .3); panel(cv, 50, 300, 1030, 1150, a); v = View.fit(BB, 0, (90, 340, 380, 960)); put(cv, L('ext'), v, a=a)
    tip = v.to(*an('needle_tip')); k = .5 + .5 * math.sin(K.t * 7); spray(cv, tip, k * a, .55, 0, K.t)
    for x in (120, 350): cv.drawLine(x, 360, x, 1080, P(MUT, a * .8, stroke=8))
    cv.drawLine(100, 1080, 370, 1080, P(MUT, a, stroke=10)); cv.drawLine(120, 640, 350, 640, P(MUT, a * .8, stroke=10))
    g = eout(K.seg(.1, .6)); gauge(cv, 720, 520, 150, val * g, a, 'PRESIUNE', zone=(.72, .96)); txt(cv, '%s BAR' % format(int(round(2400 * g / 50) * 50), ',').replace(',', '.'), 720, 760, 74, 'anton', col, a, 'c')
    if items: checklist(cv, 470, 850, items, K.seg(.3, .92), 28, 70)
    else:
        for j in range(4):
            x = 520 + j * 110; h = 150 * eout(K.seg(.2 + j * .08, .8)) * (.82 + .06 * j); rrect(cv, x, 840, x + 70, 1070, 8, P(MUT, a, stroke=4)); rrect(cv, x + 6, 1064 - h, x + 64, 1064, 4, P(HP, a * .85))
        txt(cv, 'DEBIT MĂSURAT PE FIECARE INJECTOR', 720, 1118, 22, 'm8', MUT, a, 'c')
    return dict(tag='DESEN SCHEMATIC')
def s4(cv, K): return stand(cv, K)


def s5(cv, K):
    price_scene(cv, K, lambda: inj(cv, View.fit(BB, 10, (0, 262, 340, 1170))), [('INJECTOR NOU', 1.0, '#5B6573', '100%'), ('RECONDIȚIONAT LA TURBO DOCTOR', .37, Y, '30–40%')])


def s6(cv, K): bridge(cv, K, L('sec'), VI)


def s7(cv, K):
    v = VIL; l1, l2, f = cyc(K.t); inj(cv, v, l1, l2, 1, 1); spray(cv, v.to(*an('needle_tip')), l2, .8, 0, K.t)
    a = K.ts(.2, .4); x0, x1, y0 = 560, 1010, 700; panel(cv, 520, 420, 1050, 800, a); txt(cv, 'O SINGURĂ ARDERE', 785, 475, 26, 'm8', MUT, a, 'c')
    cv.drawLine(x0, y0, x1, y0, P(MUT, a, stroke=3))
    for (p0, p1), lab in zip(((.06, .16), (.30, .66), (.80, .90)), ('PRE', 'PRINCIPALĂ', 'POST')):
        on = f >= p0; h = 150 if lab == 'PRINCIPALĂ' else 70
        rrect(cv, lerp(x0, x1, p0), y0 - h, lerp(x0, x1, p1), y0, 6, P(HP if on else '#3A4250', a)); txt(cv, lab, lerp(x0, x1, (p0 + p1) / 2), y0 + 34, 20, 'm8', WH if on else MUT, a, 'c')
    cv.drawLine(lerp(x0, x1, f), y0 - 170, lerp(x0, x1, f), y0 + 8, P(Y, a, stroke=4))
    label(cv, v, an('hp_bore'), 'PESTE 2.000 BAR', 'l', HP, K.ts(.3, .3), 60, size=26)


def s8(cv, K):
    a = K.ts(0, .3); panel(cv, 50, 300, 1030, 1150, a); e = eout(K.seg(.05, .35)); cx, cy, r = 300, 660, 215
    cv.drawCircle(cx, cy, r * e, P('#4A3526', a)); cv.drawCircle(cx, cy, r * e, P('#8B6B4E', a, stroke=6))
    for j in range(7): cv.drawArc(skia.Rect.MakeLTRB(cx - r * e * (.25 + j * .1), cy - r * e * (.25 + j * .1), cx + r * e * (.25 + j * .1), cy + r * e * (.25 + j * .1)), 20 + j * 47, 60, False, P('#6B4E38', a, stroke=3))
    txt(cv, 'FIR DE PĂR', cx, cy + r + 62, 34, 'm8', WH, a, 'c'); txt(cv, '50–70 microni', cx, cy + r + 100, 28, 'm6', MUT, a, 'c')
    e2 = eout(K.seg(.35, .6)); gx = 770; gap = 7
    for sg in (-1, 1):
        x0 = gx + sg * gap / 2; x1 = gx + sg * (gap / 2 + 150); rrect(cv, min(x0, x1), 440, max(x0, x1), 880, 4, P('#7C8591', a * e2))
        for j in range(12): cv.drawLine(min(x0, x1) + 6, 470 + j * 36, max(x0, x1) - 6, 450 + j * 36, P('#5B6470', a * e2, stroke=3))
    cv.drawLine(gx, 430, gx, 890, P(Y, a * e2 * pu(K.t), stroke=gap))
    arrow(cv, (gx - 120, 400), (gx - 8, 432), Y, a * e2, 5, 18); arrow(cv, (gx + 120, 400), (gx + 8, 432), Y, a * e2, 5, 18)
    txt(cv, 'JOCUL DINTRE PIESE', gx, 942, 34, 'm8', Y, a * e2, 'c'); txt(cv, '1–2 microni', gx, 980, 28, 'm6', MUT, a * e2, 'c')
    txt(cv, 'DESENATE LA ACEEAȘI SCARĂ', 540, 1100, 24, 'm8', MUT, a * sm(K.seg(.5, .7)), 'c')
    return dict(tag='DESEN SCHEMATIC')


VV = View(540, 880, 1.12)
def valve_view(cv, v, l1, fuel=1.0):
    put(cv, L('vP'), v)
    if fuel: put(cv, L('vfh'), v, a=.95); put(cv, L('vfc'), v, a=.95 - .55 * l1); put(cv, L('vfl'), v, a=.4 + .55 * l1)
    put(cv, L('vC'), v); put(cv, L('vS'), v); put(cv, L('v2'), v); put(cv, L('v1'), v, dy=INF['valve']['dpx_g1'][1] * l1)
def s9(cv, K):
    v = VV.zoom(1 + .05 * K.u); l1 = cyc(K.t, 1.3)[0]; g = sm(K.seg(.42, .7)); valve_view(cv, v, max(l1, 0)); b = an('ball', 'valve')
    x, y = v.to(b[0], b[1] + 26); cv.drawCircle(x, y, 60, P(R, .5 * g * pu(K.t, 7), stroke=14, blur=10)); cv.drawCircle(x, y, 46, P(R, g, stroke=5))
    flow(cv, [v.to(b[0], b[1] - 20), v.to(b[0], b[1] - 190), v.to(b[0] - 150, b[1] - 330)], K.t, 7, LP, 9, .9, g)
    label(cv, v, (b[0], b[1] - 60), 'BILA', 'r', WH, K.ts(.06 * K.vd, .3), 200, size=28)
    label(cv, v, (b[0], b[1] + 28), 'SCAUN UZAT', 'r', R, K.ts(.52 * K.vd, .3), 200, sub='nu mai etanșează', size=28)
    label(cv, v, (b[0] - 110, b[1] - 300), 'PIERDERI PE RETUR', 'l', LP, K.ts(.72 * K.vd, .3), 60, size=26)
    return dict(tag='MODEL 3D · STARE SIMULATĂ')


VN = View(540, 880, 1.2)
def s10(cv, K):
    v = VN.zoom(1 + .05 * K.u); l1, l2, f = cyc(K.t, 1.5); bad = sm(K.seg(.50, .64)); tipp = an('needle_tip', 'nozzle')
    put(cv, L('nP'), v); put(cv, L('nfh'), v, a=.95); put(cv, L('nfs'), v, a=l2); put(cv, L('n2'), v, dy=INF['nozzle']['dpx_g2'][1] * l2)
    tp = v.to(tipp[0], tipp[1] + 30); spray(cv, tp, l2, 1.0, bad, K.t)
    cv.drawCircle(tp[0], tp[1] - 20, 70, P(R, .45 * bad * pu(K.t, 7), stroke=14, blur=10))
    label(cv, v, an('needle', 'nozzle', (0, 420)), 'ACUL', 'l', WH, K.ts(.05 * K.vd, .3), 170, size=28)
    label(cv, v, (tipp[0] + 30, tipp[1] - 10), 'GĂURILE DUZEI', 'r', bad > .5 and R or WH, K.ts(.2 * K.vd, .3), 150, size=28)
    chip(cv, 540, ST[3] - 60, 'JET BUN' if bad < .5 else 'JET STRICAT', G if bad < .5 else R, 1, 32)
    return dict(tag='MODEL 3D · JET DESENAT · STARE SIMULATĂ')


def s11(cv, K):
    inj(cv, VIL, a=.55); its = ['PORNIRE GREA', 'FUM', 'CONSUM MAI MARE', 'MOTOR CARE TREPIDEAZĂ']
    for i, it in enumerate(its):
        a = K.ts((.22 + i * .2) * K.vd, .3); chip(cv, 760, 470 + i * 150 - (1 - a) * 20, it, R if i % 2 else Y, a, 36)


def s12(cv, K):
    cards(cv, [('gauge', 'PROBĂ PE STAND', ''), ('bath', 'CURĂȚARE CU ULTRASUNETE', ''), ('micro', 'VERIFICARE LA MICROSCOP', 'duza · supapa')], K.seg(.03, .85), K.t)
    return dict(tag='DESEN SCHEMATIC')


def s13(cv, K):
    v = VIL; inn = eout(K.seg(.05, .4)); back = eio(K.seg(.8, 1)); put(cv, L('body'), v, a=1 - back); inj(cv, v, a=back)
    cv.save(); cv.translate((1 - inn) * 420, 0); outs(cv, v, 1 - back, dict(aura=G, aa=1), True, G, cl(inn * 3) ); cv.restore()


def s14(cv, K):
    v = VI.zoom(1 + .03 * K.u); put(cv, L('body'), v, aura=B, aa=sm(K.seg(0, .25)))
    label(cv, v, (BB[2] - 30, 600), 'CORPUL INJECTORULUI', 'r', B, K.ts(.3, .3), 110, sub='refolosit', size=28)


def s15(cv, K):
    v = VV.zoom(1.05); valve_view(cv, v, 0); g = an('gap_arm', 'valve'); x, y = v.to(*g); e = sm(K.seg(.1, .4)); o = 26 + 8 * math.sin(K.t * 4)
    arrow(cv, (x, y - 90 - o), (x, y - 12), Y, e, 6, 20); arrow(cv, (x, y + 90 + o), (x, y + 12), Y, e, 6, 20)
    label(cv, v, (g[0] + 10, g[1]), 'REGLAJ', 'r', Y, K.ts(.35 * K.vd, .3), 230, sub='toleranțe sub 1 micron', size=30)
    return dict(tag='MODEL 3D · JOCURI MĂRITE')


def s16(cv, K): return stand(cv, K, .85, ['PRESIUNI DIFERITE', 'TIMPI DE INJECȚIE DIFERIȚI', 'PÂNĂ LA 2.400 BAR'])


def s17(cv, K):
    put(cv, L('ext'), VIL); a = K.ts(.1, .3); panel(cv, 520, 420, 1050, 700, a); txt(cv, 'COD DE CALIBRARE', 785, 475, 26, 'm8', MUT, a, 'c')
    code = 'B7K4QX2'; st = K.seg(.2, .6)
    for i, ch in enumerate(code):
        fixed = st * (len(code) + 1) > i + 1; c = ch if fixed else 'ABCDEFGHJKLMNPQRSTUVWXYZ0123456789'[int(K.t * 22 + i * 7) % 34]
        x = 560 + i * 68; rrect(cv, x, 520, x + 58, 610, 8, P('#0B0E12', a)); rrect(cv, x, 520, x + 58, 610, 8, P(G if fixed else MUT, a, stroke=3)); txt(cv, c, x + 29, 588, 54, 'anton', G if fixed else WH, a, 'c')
    txt(cv, 'exemplu · valori ilustrative', 785, 660, 20, 'm6', MUT, a, 'c')
    e = sm(K.seg(.62, .8)); arrow(cv, (785, 720), (785, 820), G, e, 6, 22); chip(cv, 785, 880, 'CALCULATORUL MOTORULUI', G, e, 30)
    txt(cv, 'corectează fiecare injecție', 785, 950, 24, 'm6', WH, e * .9, 'c')
    return dict(tag='COD ILUSTRATIV')


def s18(cv, K):
    v = VIL; e = eio(K.seg(.35, .8)); inj(cv, v); yw = lerp(ST[1], ST[3], e)
    cv.save(); cv.clipRect(skia.Rect.MakeLTRB(0, yw, W, ST[3] + 20))
    for n in ('noz', 'valve'): put(cv, L(n), v, tint='#5A3A1A', k=.8)
    cv.restore()
    if 0 < e < 1: cv.drawLine(120, yw, 540, yw, P(WH, .9, stroke=4)); cv.drawLine(120, yw, 540, yw, P(LP, .5, stroke=24, blur=12))
    for i, it in enumerate(('DEPUNERI, NU UZURĂ', 'CURĂȚARE', 'RECALIBRARE')):
        a = K.ts((.12 + i * .28) * K.vd, .3); chip(cv, 780, 500 + i * 160, it, (MUT, LP, G)[i], a, 34)
    return dict(tag='STARE SIMULATĂ')


def s19(cv, K): return no_scene(cv, K, L('body'), 'INJECTOR NOU', (.2, .30, .85, .52), 40)
def s20(cv, K): grid10(cv, L('ext'), K.seg(.05, .8), y=290, cell=200, cellh=370)
def s21(cv, K): put(cv, L('ext'), VI, a=.5)


SC = {1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7, 8: s8, 9: s9, 10: s10, 11: s11, 12: s12, 13: s13, 14: s14, 15: s15, 16: s16,
      17: s17, 18: s18, 19: s19, 20: s20, 21: s21}
