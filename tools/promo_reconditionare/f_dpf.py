# -*- coding: utf-8 -*-
"""Filmul 4 · Filtrul de particule: scenele, câte una pe rândul din script.py.
Planșele: filtrul cu catalizator în aceeași carcasă (blender_dpf) + carcasa, catalizatorul, miezul și senzorii separat."""
from pk import *
import json

D = PL + '/dpf/'
INF = json.load(open(D + 'out/info.json'))
def an(n, o=(0, 0)): return (INF['anch'][n][0] / 2 + o[0], INF['anch'][n][1] / 2 + o[1])
_L = {}
def L(n):
    if n not in _L:
        if n in ('sec', 'front'): _L[n] = Lay(D + 'out/T1_%s.png' % n, .5)
        elif n == 'ext': _L[n] = Lay(D + 'ext.png')
        else:
            p = D + 'new/%s.png' % n; _L[n] = Lay(p, den=cv2.imread(p, -1).shape[1] / 1080.0)
    return _L[n]

BB = (386, 116, 700, 1008); BR = (422, 488, 652, 778)             # carcasa; miezul filtrului
VD = View.fit(BB, 26)
VDL = View(VD.cx + 240 / VD.s, VD.cy, VD.s)                       # filtrul în stânga scenei
VB = View.fit(BR, 70)
def pu(t, w=5.0): return .62 + .38 * math.sin(t * w)


def brick(cv, v, soot=0.0, ash=0.0, clean=0.0, sol=0.0, hot=0.0, dx=0.0, dy=0.0, a=1.0, up=False, **kw):
    """Miezul filtrului, cu starea lui desenată peste ceramică: funingine, cenușă (la capătul canalelor), soluție, topire.
    clean = cât din miez e deja curățat (de sus în jos, sau de jos în sus cu up=True)."""
    x0, y0 = v.to(BR[0] + dx, BR[1] + dy); x1, y1 = v.to(BR[2] + dx, BR[3] + dy); h = y1 - y0
    def over(c):
        ya, yb = (y0 - 6, y1 + 6 - h * clean) if up else (y0 - 6 + h * clean, y1 + 6)
        if soot > 0 and yb > ya: c.drawRect(skia.Rect.MakeLTRB(x0 - 8, ya, x1 + 8, yb), PA('#0D0B09', .9 * soot))
        if ash > 0:
            yt = max(y1 - h * ash, ya)
            if yb > yt: c.drawRect(skia.Rect.MakeLTRB(x0 - 8, yt, x1 + 8, yb), PA('#BEB8A8', .93))
        if sol > 0: c.drawRect(skia.Rect.MakeLTRB(x0 - 8, y0 - 6, x1 + 8, y0 + h * sol), PA('#34C3D6', .42))
        if hot > 0:
            cx, cy = lerp(x0, x1, .42), lerp(y0, y1, .38); r = (x1 - x0) * .34
            c.drawCircle(cx, cy, r, PA('#000000', hot, shader=rad(cx, cy, r, [skia.ColorSetARGB(255, 30, 8, 4), skia.ColorSetARGB(255, 255, 90, 20), skia.ColorSetARGB(0, 255, 90, 20)], [0, .55, 1])))
    masked(cv, L('dpf'), v, over, dx, dy, a, **kw)


def cracks(cv, v, e, dx=0.0, a=1.0):
    if e <= 0 or a <= 0: return
    p = lambda fx, fy: v.to(lerp(BR[0], BR[2], fx) + dx, lerp(BR[1], BR[3], fy))
    crack(cv, jag(p(.12, .08), p(.62, .7), 9, 12 * v.s, 2), e); crack(cv, jag(p(.62, .7), p(.9, .95), 5, 8 * v.s, 5), e * 1.4 - .4); crack(cv, jag(p(.4, .36), p(.88, .2), 6, 9 * v.s, 8), e * 1.3 - .3)


def asm(cv, v, a=1.0, sh=None, **bk):
    """Filtrul asamblat din piese: carcasa, catalizatorul, miezul filtrului, senzorii."""
    put(cv, L('sh'), v, a=a, **(sh or {})); put(cv, L('doc'), v, a=a); brick(cv, v, a=a, **bk); put(cv, L('acc'), v, a=a)


def s1(cv, K):
    e = eio(K.seg(.36, .68)); v = VD.zoom(1 + .04 * K.u); al = (1 - sm(K.seg(.22, .36))) * (.5 + .5 * math.sin(K.t * 9))
    asm(cv, v, soot=.88, ash=.28, sh=dict(aura=R, aa=al)); put(cv, L('front'), v, dx=-e * 150, a=1 - e)


def s2(cv, K):
    v = VDL; asm(cv, v, soot=.88, ash=.28)
    label(cv, v, (BR[2] - 20, BR[1] + 90), 'FUNINGINE', 'r', WH, K.ts(.50 * K.vd, .3), 170, size=30)
    label(cv, v, (BR[2] - 20, BR[3] - 36), 'CENUȘĂ', 'r', '#D8D2C2', K.ts(.78 * K.vd, .3), 170, size=30)
    f = K.seg(.22, .4); x, y = 800, 470; cv.drawCircle(x, y, 60, P('#0B0E12', sm(f))); cv.drawCircle(x, y, 60, P(G, sm(f), stroke=8)); tick(cv, x, y, 52, f * 1.3, G, 13)
    txt(cv, 'CERAMICA', x, y + 110, 34, 'm8', G, sm(f), 'c'); txt(cv, 'ÎNTREAGĂ', x, y + 150, 34, 'm8', G, sm(f), 'c')
    return dict(tag='MODEL 3D · STARE SIMULATĂ')


def jets(cv, v, t, a, up=True, col='#7FD3FF', n=6):
    for j in range(n):
        x = lerp(BR[0] + 14, BR[2] - 14, (j + .5) / n); p0, p1 = v.to(x, BR[3] + 30), v.to(x, BR[1] - 30)
        flow(cv, [p0, p1] if up else [p1, p0], t, 3, col, 6, 1.1, a, 46, j * .17)


def s3(cv, K):
    v = VDL; e = eio(K.seg(.12, .7)); asm(cv, v, soot=.88, ash=.28, clean=e, up=True); jets(cv, v, K.t, math.sin(math.pi * cl(e)) ** .5)
    bars(cv, 560, 520, 460, [('FILTRU NOU', 1.0, '#5B6573', '100%'), ('CURĂȚARE', .08, Y, '5–10%')], K.seg(.3, .8))
    return dict(tag='MODEL 3D · STARE SIMULATĂ')


TB = (800, 640)
def swap(cv, K, labels=False):
    v = VDL; b = sm(K.seg(.02, .14)); ck = K.seg(.0, .2); out = eio(K.seg(.24, .46)); inn = eout(K.seg(.5, .78)); p = pu(K.t)
    put(cv, L('sh'), v, aura=B, aa=b); put(cv, L('doc'), v)
    cx0, cy0 = v.to(*L('dpf').c)
    if out < 1:
        dx = (TB[0] - cx0) / v.s * out; brick(cv, v, soot=.5, dx=dx, a=1 - sm(K.seg(.4, .5)), tint=R, k=.45, aura=R, aa=p); cracks(cv, v, ck, dx, 1 - sm(K.seg(.4, .5)))
    if inn > 0:
        dx = (TB[0] - cx0) / v.s * (1 - inn); brick(cv, v, dx=dx, a=cl(inn * 3), aura=G, aa=1)
    put(cv, L('acc'), v)
    if labels:
        label(cv, v, (BB[0] + 30, 700), 'CARCASA ORIGINALĂ', 'l', B, K.ts(.42 * K.vd, .3), 40, size=24)
        label(cv, v, an('vband', (0, 30)), 'FLANȘELE', 'r', B, K.ts(.62 * K.vd, .3), 150, size=24, dy=30); label(cv, v, an('t3'), 'LOCAȘURILE SENZORILOR', 'r', B, K.ts(.78 * K.vd, .3), 250, size=24)
    else:
        chip(cv, 800, 420, 'MIEZ CERAMIC NOU', G, sm(K.seg(.55, .75)), 30); chip(cv, 800, 900, 'CARCASA TA ORIGINALĂ', B, sm(K.seg(.7, .85)), 28)
    return dict(tag='MODEL 3D · STARE SIMULATĂ')
def s4(cv, K): return swap(cv, K)
def s16(cv, K): return swap(cv, K, True)


def causes(cv, K, v, q=True):
    its = ['INJECTOARE', 'EGR', 'TURBINĂ', 'SENZORI']; tp = v.to(*an('inlet'))
    for i, it in enumerate(its):
        a = K.ts((.12 + i * .16) * K.vd, .3); y = 430 + i * 150; chip(cv, 800, y, it, Y, a, 34); arrow(cv, (650, y), (tp[0] + 60 + i * 12, tp[1] + 30 + i * 26), Y, a * .7, 4, 16)
    if q: txt(cv, '?', 800, 1110, 120, 'anton', R, K.ts(.05, .3) * pu(K.t, 4), 'c')
def s5(cv, K): asm(cv, VDL); causes(cv, K, VDL)
def s20(cv, K):
    asm(cv, VDL); causes(cv, K, VDL, False); label(cv, VDL, (BB[0] + 30, 760), 'PIESĂ STATICĂ', 'l', WH, K.ts(.08 * K.vd, .3), 30, size=24)


def s6(cv, K): bridge(cv, K, L('sec'), VD)


def chan(cv, K, soot=0.0, ash=0.0, regen=0.0, fl=1.0, labels=True):
    """Canalele filtrului, schematic: intră pe canalele deschise sus, trec prin pereții poroși, ies pe canalele deschise jos."""
    a = K.ts(0, .3); panel(cv, 50, 300, 1030, 1150, a); n = 6; cw, ww = 104, 36; x0 = 540 - (n * cw + (n - 1) * ww) / 2; yt, yb = 400, 1050
    rrect(cv, x0 - ww, yt, x0 + n * (cw + ww), yb, 6, P('#CFC7B6', a))
    xs = [x0 + i * (cw + ww) for i in range(n)]
    for i, x in enumerate(xs):
        cv.drawRect(skia.Rect.MakeLTRB(x, yt, x + cw, yb), P('#12161C', a)); inl = i % 2 == 0
        cv.drawRect(skia.Rect.MakeLTRB(x, yb - 56, x + cw, yb) if inl else skia.Rect.MakeLTRB(x, yt, x + cw, yt + 56), P('#A39B8A', a))
        if inl:
            if ash > 0: cv.drawRect(skia.Rect.MakeLTRB(x, yb - 56 - 300 * ash, x + cw, yb - 56), P('#BEB8A8', a))
            if soot > 0:
                col = mix('#050505', '#FF7A1E', regen); wd = 5 + 24 * soot; top = yb - 56 - 300 * ash
                for sx in (x, x + cw - wd): cv.drawRect(skia.Rect.MakeLTRB(sx, yt, sx + wd, top), P(col, a * (.95 if regen < .5 else .95 * (1 - (regen - .5) * 1.2))))
                if regen > .1: cv.drawRect(skia.Rect.MakeLTRB(x, yt, x + cw, top), P('#FF7A1E', a * .22 * math.sin(regen * math.pi), blur=18))
    if fl > 0:
        for i in (0, 2, 4):
            for sd in (-1, 1):
                j = i + sd
                if not 0 <= j < n: continue
                for q in range(3):
                    yc = 520 + q * 130 + (i * 37 + sd * 23) % 60; xa, xb = xs[i] + cw / 2 + sd * 22, xs[j] + cw / 2 - sd * 22
                    flow(cv, [(xa, 330), (xa, yc), (xb, yc + 44), (xb, 1120)], K.t, 2, '#FFB067', 7, .32, a * fl, 34, q * .31 + i * .11 + (sd > 0) * .5)
    txt(cv, 'GAZELE INTRĂ', 540, 366, 24, 'm8', '#FFB067', a, 'c'); txt(cv, 'GAZELE IES CURATE', 540, 1112, 24, 'm8', B, a, 'c')
    if labels:
        label(cv, None, (xs[1] + cw / 2, yt + 28), 'CANAL ÎNCHIS', 'r', WH, K.ts(.25 * K.vd, .3), 150, screen=True, size=24)
        label(cv, None, (xs[3] - ww / 2, 760), 'PERETE POROS', 'r', WH, K.ts(.55 * K.vd, .3), 190, screen=True, size=24)
    return dict(tag='DESEN SCHEMATIC')
def s7(cv, K): return chan(cv, K, soot=sm(K.seg(.55, 1)) * .8)
def s8(cv, K):
    f = (K.u * 2.6) % 1; rg = sm((f - .55) / .25); chan(cv, K, soot=.9 * (1 - sm((f - .75) / .25)) * sm(f * 5), ash=min(.85, K.u * .95), regen=rg, fl=.7, labels=False)
    chip(cv, 300, 340, 'REGENERARE', '#FF7A1E', rg * (1 - sm((f - .92) / .08)), 28, fill='#FF7A1E'); label(cv, None, (540 - 3 * 140 + 52, 1000 - 300 * min(.85, K.u * .95) * .5), 'CENUȘA RĂMÂNE', 'r', '#D8D2C2', K.ts(.5 * K.vd, .3), 330, screen=True, size=24)
    return dict(tag='DESEN SCHEMATIC')


def s9(cv, K):
    v = VDL; asm(cv, v, soot=1, ash=.48); e = eout(K.seg(.1, .6)); gauge(cv, 800, 540, 150, .12 + .78 * e + .015 * math.sin(K.t * 11), 1, 'CONTRAPRESIUNE', zone=(.7, 1), zc=R)
    a = K.ts(.45 * K.vd, .3) * (.45 + .55 * (math.sin(K.t * 6) > 0)); ico(cv, 'engine', 800, 880, 1.5, '#FFB000', a, K.t)
    return dict(tag='MODEL 3D · STARE SIMULATĂ')


def s10(cv, K):
    v = VB.zoom(1 + .03 * K.u); s_ = K.seg(.42, .95); asm(cv, v, soot=.88, ash=.28, sol=s_)
    f = K.seg(.06, .26); x, y = 900, 380; cv.drawCircle(x, y, 44, P('#0B0E12', sm(f))); cv.drawCircle(x, y, 44, P(G, sm(f), stroke=6)); tick(cv, x, y, 38, f * 1.3, G, 10); txt(cv, 'VERIFICAT', x, y + 84, 26, 'm8', G, sm(f), 'c')
    a = K.ts(.4 * K.vd, .3); ico(cv, 'drop', 170, 420, .8, '#34C3D6', a); txt(cv, 'SOLUȚIE', 170, 520, 28, 'm8', '#34C3D6', a, 'c')
    return dict(tag='MODEL 3D · STARE SIMULATĂ')


def s11(cv, K):
    v = VB.zoom(1 + .03 * K.u); e = eio(K.seg(.1, .9)); asm(cv, v, soot=.88, ash=.28, clean=e, up=True); jets(cv, v, K.t, 1, True, '#7FD3FF', 8); jets(cv, v, K.t * 1.3 + .4, .8, True, '#FFFFFF', 5)
    for j in range(18):                                           # depunerile scoase din canale
        f = (K.t * .7 + j / 18) % 1; x = lerp(BR[0] + 10, BR[2] - 10, h01(j, 4)); p = v.to(x, BR[1] - 10 - 90 * f); cv.drawCircle(p[0] + 30 * math.sin(j + f * 5), p[1], 5 + 6 * h01(j, 6), P('#16120E', (1 - f) * (1 - e * .7)))
    chips(cv, ['APĂ', 'AER', 'PRESIUNE MARE'], ST[3] - 60, K.seg(.05, .6), ['#7FD3FF', WH, Y], 30)
    return dict(tag='MODEL 3D · STARE SIMULATĂ')


def s12(cv, K):
    v = VB.zoom(1 + .03 * K.u); asm(cv, v); a1 = 1 - sm(K.seg(.45, .55)); jets(cv, v, K.t * .8, a1 * .9, True, '#FF9A4D', 7)
    chip(cv, 300, ST[1] + 60, 'USCARE CU AER CALD', '#FF9A4D', a1 * K.ts(.1, .3), 28)
    a2 = sm(K.seg(.5, .62)); e = eout(K.seg(.55, .85)); panel(cv, 610, 760, 1040, 1160, a2); gauge(cv, 825, 920, 120, (.74 + .25 * math.exp(-max(0, K.t - .55 * K.d) * 2) * math.cos(K.t * 7)) * e, a2, 'TEST DE PRESIUNE')
    f = K.seg(.82, .95); cv.drawCircle(985, 815, 30, P('#0B0E12', a2 * sm(f))); cv.drawCircle(985, 815, 30, P(G, a2 * sm(f), stroke=5)); tick(cv, 985, 815, 26, f * 1.4, G, 8)
    return dict(tag='MODEL 3D · DESEN SCHEMATIC')


def s13(cv, K):
    cards(cv, [('cam', 'PROCEDURA ESTE FILMATĂ', 'toată curățarea'), ('mail', 'O PRIMEȘTI PE E-MAIL', 'înregistrarea')], K.seg(.03, .8), K.t, w=380)
    return dict(tag='DESEN SCHEMATIC')


def s14(cv, K):
    price_scene(cv, K, lambda: asm(cv, View.fit(BB, 10, (0, 262, 380, 1170))), [('ÎNLOCUIRE CU FILTRU NOU', 1.0, '#5B6573', '100%'), ('CURĂȚARE LA TURBO DOCTOR', .08, Y, '5–10%')], 420, 600, 620, ('GARANȚIE', '24 DE LUNI'))


def s15(cv, K):
    v = VB.zoom(1 + .03 * K.u); asm(cv, v, soot=.55, ash=.2, hot=sm(K.seg(.35, .6))); cracks(cv, v, K.seg(.08, .5))
    chips(cv, ['SPARTĂ', 'TOPITĂ', 'CRĂPATĂ'], ST[3] - 60, K.seg(.25, .75), [R, '#FF7A1E', R], 32)
    return dict(tag='MODEL 3D · STARE SIMULATĂ')


def s17(cv, K):
    v = View.fit(BR, 30, (20, 300, 500, 1150)); brick(cv, v, aura=G, aa=sm(K.seg(0, .25)))
    a = K.ts(.2, .3); txt(cv, 'TEMPERATURA', 770, 470, 30, 'm8', MUT, a, 'c'); txt(cv, 'PE CARE O SUPORTĂ', 770, 508, 30, 'm8', MUT, a, 'c')
    bars(cv, 540, 620, 470, [('CORDIERITĂ', .5, '#8A93A0', ''), ('CARBURĂ DE SILICIU', 1.0, G, '')], K.seg(.25, .75))
    txt(cv, 'comparație ilustrativă', 770, 960, 22, 'm6', MUT, a, 'c')
    return dict(tag='MODEL 3D · COMPARAȚIE ILUSTRATIVĂ')


def s18(cv, K):
    asm(cv, View.fit(BB, 10, (0, 262, 380, 1170)))
    bars(cv, 420, 470, 620, [('FILTRU ORIGINAL NOU', 1.0, '#5B6573', '100%'), ('RECONDIȚIONARE · MIEZ NOU', .37, Y, '30–40%'), ('CURĂȚARE', .08, G, '5–10%')], K.seg(.04, .7))


def s19(cv, K):
    a = K.ts(0, .3); panel(cv, 60, 420, 500, 1000, a); panel(cv, 580, 420, 1020, 1000, K.ts(.45 * K.vd, .3))
    v = View.fit(BR, 60, (60, 420, 500, 900)); put(cv, L('dpf'), v, a=a, tint='#8A8F96', k=.85)
    txt(cv, 'FILTRU IEFTIN', 280, 900, 30, 'm8', WH, a, 'c'); txt(cv, 'fără metale prețioase', 280, 946, 24, 'm6', MUT, a, 'c')
    a2 = K.ts(.45 * K.vd, .3); arrow(cv, (508, 710), (572, 710), MUT, a2, 5, 18); ico(cv, 'engine', 800, 640, 1.7, R, a2 * (.5 + .5 * (math.sin(K.t * 6) > 0)), K.t)
    txt(cv, 'EROARE DE EFICIENȚĂ', 800, 900, 30, 'm8', R, a2, 'c'); txt(cv, 'la unele dintre ele', 800, 946, 24, 'm6', MUT, a2, 'c')
    return dict(tag='DESEN SCHEMATIC')


def s21(cv, K): grid10(cv, L('ext'), K.seg(.05, .8), y=290, cell=200, cellh=370)
def s22(cv, K): put(cv, L('ext'), VD, a=.5)


SC = {1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7, 8: s8, 9: s9, 10: s10, 11: s11, 12: s12, 13: s13, 14: s14, 15: s15, 16: s16,
      17: s17, 18: s18, 19: s19, 20: s20, 21: s21, 22: s22}
