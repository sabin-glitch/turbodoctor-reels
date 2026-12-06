# -*- coding: utf-8 -*-
"""Filmul 3 · Pompa de înaltă presiune: scenele, câte una pe rândul din script.py.
Planșele: pompa tip CP4.1 din modelul motorului (blender_motor4), randată singură, în secțiune, + piesele ei separate."""
from pk import *

D = PL + '/pump/new/'
_L = {}
def L(n):
    if n not in _L: _L[n] = Lay(D + n + '.png')
    return _L[n]

BB = (0, 139, 839, 1507)
VP = View.fit(BB, 30)
VPL = View(VP.cx + 190 / VP.s, VP.cy, VP.s)                       # pompa în stânga scenei
CAM, ROL, TAP, PLG, CHB, HEAD, BALL, INL, MEU = (387, 1209), (380, 1040), (382, 930), (387, 640), (387, 380), (330, 300), (277, 359), (387, 200), (727, 610)
HP, LP = '#FF6A3D', '#2F8CFF'
TH, TT, TS = (840, 490), (850, 890), (800, 1070)                  # unde ajung piesele scoase: capul, tachetul, arborele
def pu(t, w=5.0): return .62 + .38 * math.sin(t * w)
def run(cv, v, t, a=1.0): put(cv, L('run_%03d' % ((int(t * 14) % 18) * 10)), v, a=a)
def base(cv, v, a=1.0, **kw): put(cv, L('housing'), v, a=a, **kw); put(cv, L('shaft'), v, a=a)


def outs(cv, v, e, st, lab=0, col=R, a=1.0):
    """Capul hidraulic și tachetul cu pistonașul, scoase din pompă, cu etichete."""
    x, y = callout(cv, v, L('head'), TH, 1.0, e, col, a=a, **st); f = a * sm(e * 2 - 1)
    if lab: label(cv, v, (x + 20, y - 100), 'CAPUL HIDRAULIC', 't', col, f * sm(lab * 3 - 2), 26, screen=True, size=27, sub='cu supapele lui')
    x, y = callout(cv, v, L('tappet'), TT, .95, e, col, a=a, **st)
    if lab:
        label(cv, v, (x - 6, y - 150), 'ELEMENTUL HIDRAULIC', 'l', col, f * sm(lab * 3 - 1), 70, screen=True, size=25, sub='pistonașul')
        label(cv, v, (x - 30, y + 150), 'TACHETUL', 'l', col, f * sm(lab * 3), 60, screen=True, size=27, sub='cu rolă')


def s1(cv, K):
    v = VP.zoom(1 + .05 * K.u); al = (1 - sm(K.seg(.25, .4))) * (.5 + .5 * math.sin(K.t * 9)); put(cv, L('all'), v, aura=R, aa=al); run(cv, v, K.t)


def s2(cv, K):
    v = VPL; put(cv, L('all'), v); r = sm(K.seg(.05, .25)); p = pu(K.t)
    for n in ('tappet', 'head'): put(cv, L(n), v, tint=R, k=.6 * r, aura=R, aa=r * p)
    outs(cv, v, eout(K.seg(.22, .45)), dict(tint=R, k=.5, aura=R, aa=p), K.seg(.3, .95), R, cl(K.seg(.22, .3) * 3))


def s3(cv, K):
    v = VPL; b = sm(K.seg(.02, .14)); out = eio(K.seg(.26, .46)); inn = eout(K.seg(.48, .74)); back = eio(K.seg(.84, 1)); p = pu(K.t)
    base(cv, v, aura=B, aa=b * (1 - back)); put(cv, L('all'), v, a=back)
    label(cv, v, (60, 1260), 'CARCASA RĂMÂNE', 'b', B, b * (1 - back), 70)
    if out < 1: cv.save(); cv.translate(out * 420, 0); outs(cv, v, 1, dict(tint=R, k=.55, aura=R, aa=p), 0, R, 1 - out); cv.restore()
    if inn > 0: cv.save(); cv.translate((1 - inn) * 420, 0); outs(cv, v, 1 - back, dict(aura=G, aa=1), 0, G, cl(inn * 3)); cv.restore()
    chip(cv, 300, ST[1] + 60, 'PIESE NOI', G, sm(K.seg(.6, .74)) * (1 - back), 32)


def bench(cv, K, col=Y):
    """Bancul de probă, schematic: pompa pe banc și cele trei verificări."""
    a = K.ts(0, .3); panel(cv, 50, 300, 1030, 1150, a); v = View.fit(BB, 0, (80, 350, 470, 1010)); run(cv, v, K.t, a)
    cv.drawLine(70, 1016, 480, 1016, P(MUT, a, stroke=10)); [cv.drawLine(x, 1016, x, 1100, P(MUT, a, stroke=10)) for x in (110, 440)]
    for i, (lab, val) in enumerate((('DEBIT', .76), ('PRESIUNE', .88), ('ETANȘEITATE', .8))):
        e = K.seg(.12 + i * .22, .4 + i * .22); y = 440 + i * 245; gauge(cv, 600, y, 84, val * eout(e), a, zone=(.66, .96))
        txt(cv, lab, 706, y + 4, 28, 'm8', WH, a * sm(e * 3)); f = cl(e * 2 - 1); cv.drawCircle(968, y - 8, 30, P('#0B0E12', a * sm(f))); cv.drawCircle(968, y - 8, 30, P(G, a * sm(f), stroke=5)); tick(cv, 968, y - 8, 26, f * 1.4, G, 8)
    return dict(tag='DESEN SCHEMATIC')
def s4(cv, K): return bench(cv, K)
def s16(cv, K): return bench(cv, K)


def s5(cv, K):
    price_scene(cv, K, lambda: run(cv, View.fit(BB, 10, (0, 262, 360, 1170)), K.t), [('POMPĂ NOUĂ', 1.0, '#5B6573', '100%'), ('RECONDIȚIONATĂ LA TURBO DOCTOR', .37, Y, '30–40%')], 400, 620)


def s6(cv, K): bridge(cv, K, L('all'), VP)


def s7(cv, K):
    v = VPL; run(cv, v, K.t); a = K.ts(.15, .3)
    flow(cv, [v.to(INL[0], 40), v.to(*INL)], K.t, 3, LP, 9, 1.1, a); flow(cv, [v.to(*BALL), v.to(-60, BALL[1])], K.t, 4, HP, 10, 1.4, a)
    gauge(cv, 820, 470, 110, .1 + .02 * math.sin(K.t * 3), a, zone=(.04, .16)); txt(cv, 'INTRARE', 820, 620, 28, 'm8', LP, a, 'c'); txt(cv, 'câțiva bari', 820, 656, 26, 'm6', WH, a, 'c')
    e = eout(K.seg(.3, .7)); gauge(cv, 820, 870, 110, (.9 + .03 * math.sin(K.t * 14)) * e, a, zone=(.8, 1)); txt(cv, 'IEȘIRE', 820, 1020, 28, 'm8', HP, a, 'c'); txt(cv, 'aproape 2.000 de bari', 820, 1056, 26, 'm6', WH, a, 'c')


def s8(cv, K):
    v = VP.zoom(1.0, 60, 0); run(cv, v, K.t)
    for (pt, lab, sd, ds, f) in ((CAM, 'CAMA', 'l', 250, .02), (ROL, 'TACHETUL CU ROLĂ', 'r', 250, .2), (PLG, 'PISTONAȘUL', 'r', 240, .45), (HEAD, 'CAPUL HIDRAULIC', 'l', 200, .74)):
        label(cv, v, pt, lab, sd, Y, K.ts(f * K.vd, .3), ds, size=27)


def s9(cv, K):
    v = VP.zoom(1.0, 60, 0); run(cv, v, K.t); x, y = v.to(CAM[0] - 150, CAM[1] + 30)
    label(cv, v, (CAM[0] - 150, CAM[1] + 30), 'MOTORINA UNGE TOT', 'l', LP, K.ts(.15 * K.vd, .3), 90, size=27)
    a = K.ts(.6 * K.vd, .3); chip(cv, 800, 520, 'ULEI', MUT, a, 40); cv.drawLine(700, 560, 900, 480, P(R, a, stroke=9))
    txt(cv, 'în pompă nu există', 800, 600, 26, 'm6', WH, a, 'c')


def s10(cv, K):
    v = View(385, 1090, 1.45 + .08 * K.u); put(cv, L('all'), v); g = sm(K.seg(.35, .65)); x, y = v.to(ROL[0], 1076)
    cv.drawCircle(x, y, 70, P(R, .5 * g * pu(K.t, 9), stroke=18, blur=12)); cv.drawCircle(x, y, 48, P(R, g, stroke=5))
    for j in range(9):                                            # scântei la contactul rolei cu cama (stare simulată)
        f = (K.t * 2.6 + j / 9) % 1; an_ = math.radians(200 + j * 17 + 20 * h01(j, 2)); cv.drawLine(x + 30 * f * math.cos(an_), y + 30 * f * math.sin(an_), x + (30 + 110 * f) * math.cos(an_), y + (30 + 110 * f) * math.sin(an_), P(Y, g * (1 - f), stroke=4))
    chips(cv, ['AER', 'APĂ', 'IMPURITĂȚI'], ST[1] + 60, K.seg(.05, .4), [LP, LP, MUT], 32)
    label(cv, v, (ROL[0] + 20, 1076), 'ROLA FREACĂ PE CAMĂ', 'r', R, K.ts(.55 * K.vd, .3), 150, size=27)
    return dict(tag='STARE SIMULATĂ')


def s11(cv, K):
    v = VPL; run(cv, v, K.t); g = sm(K.seg(.05, .3))
    path = [v.to(380, 1090), v.to(300, 1010), v.to(292, 700), v.to(300, 430), v.to(*BALL), v.to(-80, BALL[1])]
    flow(cv, path, K.t, 16, '#E3C96B', 7, .16, g, 10); flow(cv, path, K.t, 12, '#9AA4B2', 5, .12, g, 8, .37)
    val = lerp(.9, .32, sm(K.seg(.3, .7))); gauge(cv, 830, 560, 120, val + .02 * math.sin(K.t * 9), 1, 'PRESIUNE', zone=(.8, 1))
    a = K.ts(.6 * K.vd, .3); x, y = v.to(-40, BALL[1]); label(cv, v, (x + 70, y + 4), 'SPRE RAMPĂ ȘI INJECTOARE', 'b', R, a, 150, screen=True, size=24)
    chip(cv, 830, 800, 'PILITURĂ', '#E3C96B', K.ts(.1 * K.vd, .3), 36)
    return dict(tag='STARE SIMULATĂ')


def s12(cv, K):
    v = VPL; e = eout(K.seg(.02, .35)); put(cv, L('housing'), v)
    xs, ys = callout(cv, v, L('shaft'), TS, .9, e, WH); xh, yh = callout(cv, v, L('head'), (840, 420), .9, e, WH); xt, yt = callout(cv, v, L('tappet'), (870, 750), .85, e, WH)
    w = sm(K.seg(.45, .6))
    for (x, y) in ((xh, yh), (xt, yt), (xs, ys)):
        for j in range(3):
            o = (K.t * .8 + j / 3) % 1; cv.drawCircle(x, y, 70 + 150 * o, P(LP, w * .55 * (1 - o), stroke=5))
    chips(cv, ['DESFĂCUTĂ COMPLET', 'ULTRASUNETE'], ST[1] + 60, K.seg(.05, .75), [WH, LP], 30)


def s13(cv, K):
    cards(cv, [('phone', 'TE SUNĂM', 'managerul de laborator'), ('doc', 'CE AM GĂSIT', 'constatarea'), ('cert', 'HOTĂRÂM ÎMPREUNĂ', 'înainte de reparație')], K.seg(.03, .85), K.t)
    return dict(tag='DESEN SCHEMATIC')


def s14(cv, K):
    v = VPL; inn = eout(K.seg(.04, .3)); back = eio(K.seg(.84, 1)); base(cv, v, a=1 - back); put(cv, L('all'), v, a=back)
    cv.save(); cv.translate((1 - inn) * 420, 0); outs(cv, v, 1 - back, dict(aura=G, aa=1), K.seg(.25, .8) * (1 - back), G, cl(inn * 3)); cv.restore()


def s15(cv, K):
    v = VP.zoom(1 + .03 * K.u); base(cv, v, aura=B, aa=sm(K.seg(0, .25)))
    label(cv, v, (700, 900), 'CARCASA POMPEI', 'r', B, K.ts(.2, .3), 60, sub='refolosită', size=28)


def s17(cv, K):
    cards(cv, [('doc', 'FIȘA DE TESTARE', 'valorile măsurate'), ('box', 'PIESELE ÎNLOCUITE', 'le primești înapoi'), ('cert', 'GARANȚIE 12 LUNI', 'certificat')], K.seg(.03, .85), K.t, arrows=False)
    return dict(tag='DESEN SCHEMATIC')


def s18(cv, K): return no_scene(cv, K, L('all'), 'POMPĂ NOUĂ', (.12, .62, .86, .93), 60)
def s19(cv, K): grid10(cv, L('all'), K.seg(.05, .8), y=290, cell=200, cellh=370)


def s20(cv, K):
    a = K.ts(0, .3); panel(cv, 50, 300, 1030, 1150, a)
    def box(x0, y0, x1, y1, lab, col=WH):
        rrect(cv, x0, y0, x1, y1, 14, P('#0B0E12', a)); rrect(cv, x0, y0, x1, y1, 14, P(col, a, stroke=4)); txt(cv, lab, (x0 + x1) / 2, (y0 + y1) / 2 + 10, 28, 'm8', col, a, 'c')
    hp = [(210, 540), (210, 400), (480, 400)]; ret = [(545, 640), (545, 730), (1000, 730), (1000, 990), (340, 990)]; feed = [(210, 900), (210, 700)]
    cv.drawPath(path_of(hp), P(HP, a, stroke=10)); cv.drawPath(path_of(ret), P(LP, a, stroke=8)); cv.drawPath(path_of(feed), P(LP, a, stroke=8))
    for x in (545, 675, 805, 935): cv.drawLine(x, 430, x, 640, P(HP, a, stroke=10)); cv.drawLine(x, 640, x, 730, P(LP, a, stroke=6)); rrect(cv, x - 22, 470, x + 22, 640, 8, P('#0B0E12', a)); rrect(cv, x - 22, 470, x + 22, 640, 8, P(WH, a, stroke=4))
    box(90, 540, 330, 700, 'POMPA', Y); box(480, 370, 1000, 430, 'RAMPA'); box(90, 900, 340, 1080, 'REZERVOR'); txt(cv, 'INJECTOARE', 740, 690, 24, 'm8', WH, a, 'c'); txt(cv, 'RETUR', 880, 770, 22, 'm8', LP, a, 'c')
    g = sm(K.seg(.12, .4)); loop = hp + [(935, 400), (935, 640), (935, 730)] + ret[2:] + [(210, 990)] + feed
    flow(cv, loop, K.t, 34, '#E3C96B', 7, .07, g * a, 8); flow(cv, hp + [(545, 400), (545, 640)] + ret[1:], K.t, 22, '#C7CDD6', 5, .09, g * a, 6, .2)
    chip(cv, 660, 900, 'PILITURA CIRCULĂ', R, K.ts(.3 * K.vd, .3), 28); chip(cv, 660, 1080, 'TOT SISTEMUL SE CURĂȚĂ', G, K.ts(.72 * K.vd, .3), 28)
    return dict(tag='DESEN SCHEMATIC')


def s21(cv, K): run(cv, VP, K.t, .5)


SC = {1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7, 8: s8, 9: s9, 10: s10, 11: s11, 12: s12, 13: s13, 14: s14, 15: s15, 16: s16,
      17: s17, 18: s18, 19: s19, 20: s20, 21: s21}
