# -*- coding: utf-8 -*-
"""Filmul 1 · Turbina: scenele, câte una pe rândul din script.py. Planșele: turbina aprobată (blender_turbo_lagare) + piesele desfăcute."""
from pk import *
import json

D = PL + '/turbo/'
INF = json.load(open(D + 'out/info.json'))
def an(n, o=(0, 0)): return (INF['anch'][n][0] / 2 + o[0], INF['anch'][n][1] / 2 + o[1])
AX = np.array(an('turb_wheel')) - np.array(an('comp_wheel')); AX = AX / np.hypot(*AX)          # direcția axului pe ecran
C4 = INF['crops']
SPEC = dict(sec=('out/T1_A.png', .5), front=('out/T1_front.png', .5), ext=('ext.png', 1),
            T3=('out/T3_A.png', .5, C4['T3'][0] / 8, C4['T3'][1] / 8, 4), oil=('oil_T3.png', .5, C4['T3'][0] / 8, C4['T3'][1] / 8, 4),
            T2=('out/T2_A.png', .5, C4['T2'][0] / 4, C4['T2'][1] / 4, 2),
            trS=('out/trA_static.png', .4), trB=('out/trA_bush.png', .4), trX=('out/trA_shaft.png', .4))
_L = {}
def L(n):
    if n not in _L:
        if n in SPEC:
            s = SPEC[n]; _L[n] = Lay(D + s[0], s[1], *(s[2:4] if len(s) > 2 else (0, 0)), den=(s[4] if len(s) > 4 else 1))
        elif n[:2] in ('LC', 'LT'):
            c = C4[n[:2]]; _L[n] = Lay(D + 'out/%s_%02d.png' % (n[:2], int(n[2:])), 1, c[0] / 4, c[1] / 4, den=4)
        else:
            p = D + 'new/%s.png' % n
            _L[n] = Lay(p, den=cv2.imread(p, -1).shape[1] / 1080.0) if os.path.exists(p) else Lay('/home/claude/work/bl/pv_turbo/%s.png' % n, 2)
    return _L[n]

def pu(t, w=5.0): return .62 + .38 * math.sin(t * w)
OFF = dict(hc=-1.0, ht=1.0, vnt=0.45, core=0.0)
def parts(cv, v, o=0.0, st=None, order=('hc', 'ht', 'vnt', 'core')):
    for n in order:
        s = (st or {}).get(n, {})
        put(cv, L(n), v, AX[0] * o * OFF[n] + s.get('dx', 0), AX[1] * o * OFF[n] + s.get('dy', 0), s.get('a', 1), s.get('tint'), s.get('k', .6), s.get('aura'), s.get('aa', 1))
def vx(o, pad=34):
    b = L('sec').bb; return View.fit((b[0] - o, b[1], b[2] + o, b[3]), pad)
def spin(cv, v, t, a=1.0):
    k = int(t * FPS); put(cv, L('LC%d' % (k % 10)), v, a=a); put(cv, L('LT%d' % (k % 6)), v, a=a)
OX = 105


def s1(cv, K):
    e = eio(K.seg(.40, .72)); v = View.fit(L('ext').bb, 60).mix(View.fit(L('sec').bb, 40), e).zoom(1 + .04 * K.u)
    al = (1 - sm(K.seg(.25, .4))) * (.5 + .5 * math.sin(K.t * 9))      # „alarma” de pe piesa stricată
    put(cv, L('ext'), v, a=al * .9, aura=R, aa=al) if al > .01 and e == 0 else None
    put(cv, L('sec'), v); put(cv, L('front'), v, dy=-e * 330, a=1 - e)


def s2(cv, K):
    o = eout(K.seg(0, .3)) * OX; v = vx(o); r = sm(K.seg(.12, .4)); p = pu(K.t)
    w = dict(tint=R, k=.55 * r, aura=R, aa=r * p)
    parts(cv, v, o, dict(core=w, vnt=dict(w, k=.7 * r)))
    label(cv, v, an('chra_top'), '1 · MIEZUL', 't', R, K.ts(.20 * K.vd, .35), 110, sub='axul, roțile, lagărele')
    label(cv, v, an('vanes_bot', AX * o * .45), '2 · GEOMETRIA VARIABILĂ', 'b', R, K.ts(.74 * K.vd, .35), 150)


def s3(cv, K):
    o = OX * (1 - eio(K.seg(.86, 1))); v = vx(o); b = sm(K.seg(.02, .14)) * (1 - K.seg(.86, 1)); out = eio(K.seg(.24, .46)); inn = eout(K.seg(.48, .78)); p = pu(K.t)
    old = dict(tint=R, k=.6, aura=R, aa=p * (1 - out), dy=out * 560, a=1 - out)
    parts(cv, v, o, dict(hc=dict(aura=B, aa=b), ht=dict(aura=B, aa=b), core=old, vnt=old))
    if inn > 0:
        new = dict(aura=G, aa=inn, dy=-(1 - inn) * 600, a=cl(inn * 3)); parts(cv, v, o, dict(core=new, vnt=new), order=('vnt', 'core'))
    label(cv, v, an('volute_c_top', -AX * o), 'RĂMÂNE', 't', B, b, 90); label(cv, v, an('volute_t_top', AX * o), 'RĂMÂNE', 't', B, b, 90)
    chip(cv, 540, ST[3] - 60, 'MIEZ NOU  +  GEOMETRIE NOUĂ', G, sm(K.seg(.6, .78)), 34)


def s4(cv, K):
    v = View.fit(L('sec').bb, 16, (0, 262, 1080, 720)); put(cv, L('sec'), v); spin(cv, v, K.t)
    bars(cv, 90, 800, 900, [('TURBINĂ NOUĂ', 1.0, '#5B6573', '100%'), ('RECONDIȚIONATĂ LA TURBO DOCTOR', .37, Y, '30–40%')], K.seg(.04, .5))
    stamp(cv, 820, 380, 'GARANȚIE', '24 DE LUNI', G, K.seg(.62, .82))


def s_no(cv, K, l1):
    v = View.fit(L('htW').bb, 110); e = K.seg(.08, .5); put(cv, L('htW'), v, tint=R, k=.3 * sm(e))
    b = L('htW').bb; p0 = v.to(b[0] + (b[2] - b[0]) * .34, b[1] + (b[3] - b[1]) * .04); p1 = v.to(b[0] + (b[2] - b[0]) * .58, b[1] + (b[3] - b[1]) * .52)
    crack(cv, jag(p0, p1, 10, 20, 3), e); p2 = (lerp(p0[0], p1[0], .55), lerp(p0[1], p1[1], .55)); crack(cv, jag(p2, (p2[0] + 150, p2[1] + 60), 6, 14, 7), K.seg(.3, .6))
    stamp(cv, 540, ST[3] - 150, l1, '', R, K.seg(.55, .75), -5, 84)
    return dict(tag='STARE SIMULATĂ')
def s5(cv, K): return s_no(cv, K, 'TURBINĂ NOUĂ')
def s21(cv, K): return s_no(cv, K, 'TURBINĂ NOUĂ')


def s6(cv, K): bridge(cv, K, L('sec'), View.fit(L('sec').bb, 40))


def s7(cv, K):
    v = View.fit(L('sec').bb, 40).mix(View.fit(L('core').bb, 70), eio(K.seg(0, .55))); put(cv, L('sec'), v); spin(cv, v, K.t)
    for nm, r0 in (('comp_wheel', 150), ('turb_wheel', 130)):
        x, y = v.to(*an(nm)); r = r0 * v.s / 1.6; a0 = (K.t * 720) % 360
        for j in range(3): cv.drawArc(skia.Rect.MakeLTRB(x - r * .55, y - r, x + r * .55, y + r), a0 + j * 120, 62, False, P(Y, .75, stroke=5))


def s8(cv, K):
    v = View.fit(L('T3').bb, 26).zoom(1 + .05 * K.u); put(cv, L('T3'), v); put(cv, L('oil'), v, a=.55 + .3 * pu(K.t, 3))
    label(cv, v, an('outer_t'), 'FILM DE ULEI', 't', '#FFB02E', K.ts(.45 * K.vd, .35), 130, sub='câțiva microni')
    label(cv, v, an('shaft'), 'AXUL', 'b', WH, K.ts(.08 * K.vd, .35), 120)
    return dict(tag='MODEL 3D · JOCURI MĂRITE')


def s9(cv, K):
    S_, Bb, X = L('trS'), L('trB'), L('trX'); wb = Bb.bb[2] - Bb.bb[0]; v = View(Bb.c[0], Bb.c[1], (430 + 30 * K.u) / wb); g = sm(K.seg(.1, .7)); w = K.t * 9
    r = wb * .035 * g; cv.saveLayer(None, None); put(cv, S_, v); put(cv, Bb, v, dx=.45 * r * math.cos(w * .5), dy=.45 * r * math.sin(w * .5), tint=R, k=.5 * g)
    put(cv, X, v, dx=r * math.cos(w), dy=r * math.sin(w), tint=R, k=.35 * g, aura=R, aa=g * pu(K.t, 9))
    m = P(shader=rad(540, 715, 470, [skia.ColorSetARGB(255, 0, 0, 0), skia.ColorSetARGB(255, 0, 0, 0), skia.ColorSetARGB(0, 0, 0, 0)], [0, .7, 1])); m.setBlendMode(skia.BlendMode.kDstIn); cv.drawRect(skia.Rect.MakeWH(W, H), m); cv.restore()
    cx, cy = v.to(*X.c); label(cv, v, (cx + 70, cy - 60), 'JOC', 'r', R, K.ts(.42 * K.vd, .3), 170, screen=True, size=40)
    return dict(tag='SECȚIUNE PRIN LAGĂR · STARE SIMULATĂ')


def s10(cv, K):
    v = View.fit(L('sec').bb, 40).mix(View.fit(bbu(L('ht'), L('vnt')), 60), eio(K.seg(0, .32))); put(cv, L('sec'), v); put(cv, L('vnt'), v, aura=Y, aa=pu(K.t))
    w = eout(K.seg(.36, .56)); rc = (40, 720, 520, 1165); panel(cv, *rc, w); put(cv, L('vntW'), View.fit(L('vntW').bb, 26, rc), a=w)
    txt(cv, 'INELUL DE PALETE', rc[0] + 24, rc[1] + 44, 24, 'm8', Y, w)
    label(cv, v, an('vanes'), 'PALETE DIRECTOARE', 't', Y, K.ts(.5 * K.vd, .35), 120)


def s11(cv, K):
    v = View.fit(L('vntW').bb, 190).zoom(1 + .04 * K.u); d = sm(K.seg(.08, .55)); put(cv, L('vntW'), v, tint='#3A2414', k=.82 * d, aura=R, aa=d * pu(K.t))
    b = L('vntW').bb; cx, cy = v.to((b[0] + b[2]) / 2, (b[1] + b[3]) / 2); rr = (b[3] - b[1]) / 2 * v.s
    for i in range(int(90 * d)):
        an_ = h01(i, 1) * 6.283; rad_ = rr * (.62 + .36 * h01(i, 2)); cv.drawCircle(cx + rad_ * .42 * math.cos(an_), cy + rad_ * math.sin(an_), 4 + 9 * h01(i, 3), P('#120B06', .8))
    chips(cv, ['CALAMINĂ', 'PALETE BLOCATE', 'JOC'], ST[3] - 110, K.seg(.3, .9), [MUT, R, R], 30)
    return dict(tag='STARE SIMULATĂ')


def s12(cv, K):
    v = View.fit(L('T2').bb, 20).zoom(1.25, 0, -20); put(cv, L('T2'), v)
    for i, (nm, lab) in enumerate((('bush_c', None), ('bush_t', 'LAGĂRE'), ('ring_c', None), ('ring_t', 'SEGMENȚI'))):
        a = K.ts(.3 + i * .35, .3); x, y = v.to(*an(nm)); cv.drawCircle(x, y, 46 if 'bush' in nm else 34, P(Y, a, stroke=5))
        if lab: label(cv, v, an(nm), lab, 't' if 'bush' in nm else 'b', Y, a, 150)
    stamp(cv, 540, ST[3] - 120, 'NU DOAR ATÂT', '', R, K.seg(.55, .75), -4, 70)


def s13(cv, K):
    v = View.fit(L('coreW').bb, 130); e = eout(K.seg(0, .16)); x = eio(K.seg(.36, .5))
    put(cv, L('coreW'), v, a=(1 - x) * cl(e * 3), aura=G, aa=e, dy=-(1 - e) * 260); put(cv, L('core'), v, a=x, aura=G, aa=1)
    for i, (nm, lab, sd, ds) in enumerate((('comp_wheel', 'ROȚI', 't', 170), ('shaft', 'AX', 'b', 200), ('bush_t', 'LAGĂRE', 't', 200), ('ring_t', 'ETANȘĂRI', 'b', 150))):
        label(cv, v, an(nm), lab, sd, G, sm((K.seg(.5, .92) * 5 - i) * 1.5), ds)


def s14(cv, K):
    e = eout(K.seg(0, .5)); v = View.fit(L('vntW').bb, 190); put(cv, L('vntW'), v, a=cl(e * 3), aura=G, aa=e, sc=1.35 - .35 * e)
    chip(cv, 540, ST[3] - 90, 'GEOMETRIE VARIABILĂ NOUĂ', G, sm(K.seg(.3, .6)), 34)


def housings(cv, K, st=None, o=85):
    hb, tb = L('hcW').bb, L('htW').bb; v = View.fit((hb[0] - o, min(hb[1], tb[1]), tb[2] + o, max(hb[3], tb[3])), 30)
    for n, sg in (('htW', 1), ('hcW', -1)):
        s = (st or {}).get(n, st or {}); put(cv, L(n), v, AX[0] * o * sg, AX[1] * o * sg, 1, s.get('tint'), s.get('k', .6), s.get('aura'), s.get('aa', 1))
    return v, o
def s15(cv, K):
    a = sm(K.seg(0, .2)); v, o = housings(cv, K, dict(aura=B, aa=a))
    label(cv, v, an('volute_c_top', -AX * o), 'CARCASA COMPRESORULUI', 't', B, K.ts(.5, .35), 100, sub='aluminiu turnat')
    label(cv, v, an('turb_inlet', AX * o + (0, -40)), 'CARCASA DE EVACUARE', 'b', B, K.ts(1.6, .35), 50, sub='fontă')


def s16(cv, K):
    e = eio(K.seg(.12, .86)); v, o = housings(cv, K, dict(tint='#2A1B10', k=.78))
    xw = lerp(-30, W + 30, e); cv.save(); cv.clipRect(skia.Rect.MakeLTRB(0, ST[1], xw, ST[3])); housings(cv, K, dict(aura=B, aa=.6)); cv.restore()
    if 0 < e < 1: cv.drawLine(xw, ST[1] + 40, xw, ST[3] - 40, P(WH, .9, stroke=4)); cv.drawLine(xw, ST[1] + 40, xw, ST[3] - 40, P(B, .5, stroke=26, blur=14))
    chips(cv, ['CURĂȚARE TERMICĂ', 'SABLARE', 'METAL CURAT'], ST[3] - 70, K.seg(.1, .95), [WH, WH, B], 28)
    return dict(tag='STARE SIMULATĂ')


def s17(cv, K):
    o = OX; v = vx(o); a = sm(K.seg(0, .2)); g = dict(aura=G, aa=a * pu(K.t, 3)); b = dict(aura=B, aa=a * .9)
    parts(cv, v, o, dict(core=g, vnt=g, hc=b, ht=b))
    label(cv, v, an('chra_top'), 'NOU', 't', G, K.ts(.3, .3), 110, size=38)
    label(cv, v, an('volute_c_top', -AX * o), 'REFOLOSIT', 't', B, K.ts(1.6, .3), 80); label(cv, v, an('volute_t_bot', AX * o), 'REFOLOSIT', 'b', B, K.ts(1.6, .3), 80)


def s18(cv, K):
    v = View.fit(L('ext').bb, 60).zoom(1 + .05 * K.u, 20, 40); put(cv, L('ext'), v); a = sm(K.seg(.08, .3)); put(cv, L('act'), v, a=a * .96, aura=Y, aa=a * pu(K.t))
    c = L('act').c; label(cv, v, (c[0], c[1] + 60), 'ACTUATOR', 'b', Y, K.ts(.25 * K.vd, .3), 70, sub='pneumatic sau electronic')
    x, y = v.to(c[0] + 150, c[1] - 120); f = K.seg(.6, .8); cv.drawCircle(x, y, 44, P('#0B0E12', sm(f))); cv.drawCircle(x, y, 44, P(G, sm(f), stroke=6)); tick(cv, x, y, 38, f * 1.3, G, 10)


def s19(cv, K):
    a = K.ts(0, .3); panel(cv, 50, 300, 1030, 1150, a)
    v = View.fit(L('ext').bb, 0, (90, 400, 690, 900)); put(cv, L('ext'), v, a=a)
    cv.drawLine(80, 905, 720, 905, P(MUT, a, stroke=8)); [cv.drawLine(x, 905, x, 1010, P(MUT, a, stroke=8)) for x in (130, 670)]
    val = .72 + .32 * math.exp(-K.t * 1.1) * math.cos(K.t * 5.5); gauge(cv, 860, 520, 135, val, a, 'DEBIT DE AER')
    for j in range(5):                                           # aerul care trece prin turbină
        f = ((K.t * .55 + j / 5) % 1); x = lerp(730, 560, f); cv.drawLine(x, 800 - 40 * math.sin(f * 3.1), x - 34, 800 - 40 * math.sin((f + .05) * 3.1), P(B, a * math.sin(f * 3.14), stroke=7))
    rc = (740, 740, 990, 1010); put(cv, L('vntW'), View.fit(L('vntW').bb, 10, rc), a=a); cv.drawArc(skia.Rect.MakeLTRB(rc[0] + 10, rc[1] + 10, rc[2] - 10, rc[3] - 10), -60 + 25 * math.sin(K.t * 2.2), 70, False, P(G, a, stroke=7))
    txt(cv, 'REGLAJUL PALETELOR', (rc[0] + rc[2]) / 2, 1060, 24, 'm8', G, a, 'c'); txt(cv, 'TURBINA PE BANC', 400, 1060, 24, 'm8', MUT, a, 'c')
    return dict(tag='DESEN SCHEMATIC')


def s20(cv, K):
    v = View.fit(L('ext').bb, 70).zoom(1 + .04 * K.u); put(cv, L('ext'), v, aura=G, aa=sm(K.seg(0, .3)) * .8)
    stamp(cv, 540, 930, 'GARANȚIE', '24 DE LUNI', G, K.seg(.45, .65), -7, 110)


def s22(cv, K): grid10(cv, L('ext'), K.seg(.05, .8))


def s23(cv, K):
    v = View.fit(L('sec').bb, 150); put(cv, L('sec'), v); spin(cv, v, K.t)
    for i, (nm, lab, sd, col, ds) in enumerate((('oil_in', 'ULEI', 't', '#FFB02E', 110), ('comp_inlet', 'AER', 'b', B, 190), ('turb_inlet', 'GAZE', 'b', '#FF8A3D', 60), ('vanes', 'COMANDĂ', 't', Y, 200))):
        label(cv, v, an(nm), lab, sd, col, sm((K.seg(.3, .75) * 5 - i) * 1.4), ds, size=34)


def s24(cv, K): put(cv, L('ext'), View.fit(L('ext').bb, 80), a=.5)


SC = {1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7, 8: s8, 9: s9, 10: s10, 11: s11, 12: s12, 13: s13, 14: s14, 15: s15, 16: s16,
      17: s17, 18: s18, 19: s19, 20: s20, 21: s21, 22: s22, 23: s23, 24: s24}
