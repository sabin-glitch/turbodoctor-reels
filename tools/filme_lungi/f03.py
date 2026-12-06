# -*- coding: utf-8 -*-
"""Filmul 3: „Dai la cheie și nu pornește: presiunea din rampă, de la rezervor la injector” (35 de rânduri). Previzualizare landscape, voce de test.
Planșe: bucla motorului (blender_motor4), rampa (blender/rampa.py), rezervorul, pompa din rezervor și filtrul (blender_rezervor), injectorul CRI2 (blender_cri2).
Stările de defect și panourile sunt desenate la montaj și marcate pe ecran (STARE SIMULATĂ, DESEN SCHEMATIC, VALORI ILUSTRATIVE)."""
from flk import *

F = Film(3)
PLD = os.environ['PLATES']
RZ = json.load(open(os.path.join(PLD, 'rez_info.json'))); RP = json.load(open(os.path.join(PLD, 'rp.json')))['pts']
PX = RZ['T']['px']; TUR = RZ['T']['tur']; RET_ = RZ['T']['ret']
MAP = (1230.0, 700.0, 650.0, 240.0); FB = (1230.0, 352.0, 650.0, 330.0); BS = (48.0, 112.0, 1188.0, 948.0)
ENG = (40, 330, 1000, 1090); PMP = (0, 380, 1080, 940); CYL = (0, 560, 1080, 790)


def mini(c, t, hl=(), a=1.0, **kw):
    x, y, w, h = MAP; sch.panel(c, MAP, a); text(c, 'DRUMUL MOTORINEI', x + 18, y + 30, 'b', 18, SOFT, a, shadow=False)
    circuit(c, (x + 12, y + 34, w - 24, h - 40), t, hl=hl, a=a, flow=0.7, **kw)
def side(c, t, u, items, hl=None, icon=None, size=27, r=FB, **kw):
    y = facts(c, r, items, u, t0=0.08, dt=0.22, size=size, icon=icon)
    if hl is not None: mini(c, t, hl, **kw)
    return y
def lab(c, p, s, dx, dy, a, color=YEL, size=24): label2(c, cam_pt(p), s, dx, dy, sync(s, a), color, size, BS)
def rowtiles(n, y=250.0, h=420.0, x0=60.0, x1=1860.0, gap=30.0):
    w = (x1 - x0 - gap * (n - 1)) / n; return [(x0 + i * (w + gap), y, w, h) for i in range(n)]

# ------------------------------------------------------------------ modelele
def rail(c, rect, t, box=(0.03, 0.06, 0.97, 0.84), a=1.0, hp=1.0, speed=1.0):
    im = plate('rp'); V = View2(rect, im.width(), im.height(), vbox(rect, im.width(), im.height(), box)); V.draw(c, im, a)
    if hp > 0:
        stream(c, [V.P(*RP['rail0']), V.P(*RP['rail1'])], t, n=int(26 * hp), speed=210 * speed, color=HP, w=4.5, jit=7, a=a, seed=1, sm=False)
        for i in range(4):
            p0, p1 = RP['line%d' % (i + 1)]; stream(c, [V.P(*p0), V.P(*p1)], t, n=int(5 * hp), speed=150 * speed, color=HP, w=4, jit=2, a=a, seed=10 + i, sm=False)
    return V
def tank(c, rect, t, shot='P', level=118.0, box=None, flow=1.0, a=1.0, potlvl=146.0):
    inf = RZ[shot]; V = PV(rect, 'rez_%s_plate' % shot, inf, box=box); V.show(c, a)
    V.mask(c, 'rez_%s_fuel' % shot, LP, 0.42 * a, zmax=level); tk = RZ['T']['tank']; level_line(c, V, tk[0], tk[1], level, t, (150, 205, 255), 0.8 * a)
    V.mask(c, 'rez_%s_pot' % shot, LP, 0.62 * a * (0.35 + 0.65 * min(1.0, flow)), zmax=max(potlvl, 282.0) if potlvl >= 146 else potlvl); V.mask(c, 'rez_%s_pot' % shot, RET, 0.5 * a, zmin=283.0, zmax=310.0)
    if flow > 0:
        stream(c, V.ML(TUR), t, n=int(16 * flow) + 1, speed=170 * (0.4 + 0.6 * flow), color=(150, 205, 255), w=4.2, jit=2.0, a=a, seed=3, sm=False)
        stream(c, V.ML(RET_), t, n=6, speed=110, color=RET, w=3.4, jit=1.5, a=0.8 * a, seed=4, sm=False)
        sk = RZ['T']['sock']
        for k in range(5):
            X = sk[0] + (sk[1] - sk[0]) * (k + 0.5) / 5; stream(c, [V.M(X + (X - PX) * 0.5, 9.0), V.M(X, 12.0), V.M(PX + (X - PX) * 0.12, 24.0)], t, n=2, speed=40, color=(150, 205, 255), w=3.0, jit=1, a=0.7 * a * flow, seed=20 + k, sm=False, tail=14)
    return V
FBX = (835.0, 1165.0, -25.0, 190.0)
def filt(c, rect, t, level=128.0, flow=1.0, a=1.0, clog=0.0):
    inf = RZ['F']; V = PV(rect, 'rez_F_plate', inf, box=FBX); V.show(c, a)
    V.mask(c, 'rez_F_dirty', LP, 0.50 * a, zmax=level if level < 128 else None); V.mask(c, 'rez_F_clean', (150, 205, 255), 0.55 * a * (1 - 0.6 * clog), zmax=level if level < 128 else None)
    if flow > 0:
        fx = inf['fx']; stream(c, [V.M(840, 150), V.M(970, 150), V.M(970, 126), V.M(fx - 40, 116), V.M(fx - 40, 40)], t, n=int(11 * flow) + 1, speed=120 * (0.4 + 0.6 * flow), color=LP, w=4, jit=2, a=a, seed=1, sm=False)
        stream(c, [V.M(fx + 40, 120), V.M(fx + 40, 40)], t, n=int(5 * flow), speed=90, color=LP, w=4, jit=2, a=a, seed=2, sm=False)
        for k in range(4):
            z = 46 + 19 * k
            for sg in (-1, 1): stream(c, [V.M(fx + sg * 40, z), V.M(fx + sg * 8, z)], t, n=1 + int(1.5 * flow * (1 - clog)), speed=38 * (1 - 0.7 * clog), color=(150, 205, 255), w=3.2, jit=1, a=a * (1 - 0.6 * clog), seed=30 + k + 5 * sg, sm=False, tail=16)
        stream(c, [V.M(fx, 44), V.M(fx, 150), V.M(1160, 150)], t, n=int(9 * flow * (1 - 0.75 * clog)) + 1, speed=130 * (0.3 + 0.7 * flow) * (1 - 0.6 * clog), color=(150, 205, 255), w=4, jit=2, a=a, seed=3, sm=False)
    return V
def pump(c, rect, t, speed=1.0, a=1.0): return loop(c, rect, 'B_pompa_inalta', t, PMP, speed=speed, a=a)
CV = (0.52, 0.455, 0.40); TINT = dict(fuel_hp=HP, fuel_ctrl=AMBER, fuel_lp=LP, fuel_sac=(255, 200, 90))
def pulse(t, per=2.6):
    """ciclul comenzii injectorului: (bobina, bila, acul), fiecare 0..1."""
    p = (t % per) / per; return seg(p, 0.12, 0.16) * (1 - seg(p, 0.55, 0.59)), seg(p, 0.16, 0.22) * (1 - seg(p, 0.57, 0.63)), seg(p, 0.24, 0.34) * (1 - seg(p, 0.62, 0.72))
def inj(c, rect, t, v=CV, a=1.0, cyc=0.0):
    """supapa de comanda (camera valve). cyc > 0: bobina se aprinde, iar armatura cu bila urca, in ciclul lui pulse."""
    V = pview(rect, 'cri_valve_plate', v); co, ba, _ = pulse(t); co *= cyc; ba *= cyc
    for l in ('plate', 'fuel_hp', 'fuel_ctrl', 'fuel_lp', 'coil', 'g1', 'g2', 'spr_arm'):
        if l == 'g1' and ba > 0: c.save(); c.translate(0, -12.0 * V.k * ba); V.draw(c, plate('cri_valve_g1'), a); c.restore(); continue
        V.draw(c, plate('cri_valve_' + l), a, tint=TINT.get(l))
        if l == 'coil' and co > 0: V.draw(c, plate('cri_valve_coil'), 0.7 * co * a, tint=YEL)
    glowdraw(V, c, plate('cri_valve_fuel_hp'), HP, 0.32 * a); glowdraw(V, c, plate('cri_valve_fuel_ctrl'), AMBER, 0.22 * a)
    return V, (lambda x, y: V.P(x / 1080.0, y / 1920.0))
CIF = json.load(open(os.path.join(PLD, 'cri_info.json'))); SQ = 1440.0
FL = ('plate', 'fuel_hp', 'fuel_ctrl', 'fuel_lp', 'fuel_sac', 'coil', 'g1', 'g2', 'spr_noz', 'spr_arm')
def _sq(rect): x, y, w, h = rect; return (x + w / 2 - SQ / 2, y + h / 2 - SQ / 2, SQ, SQ)
def injfull(c, rect, v=None, a=1.0, cut=1.0, rot=-90.0):
    """injectorul intreg (camera full), culcat (rot = -90, varful spre dreapta) sau in picioare (0). v = (cx, cy, zh raportat la inaltimea scenei).
    cut: 0 = exteriorul .. 1 = toata sectiunea; taietura inainteaza de la cap spre varf."""
    x, y, w, h = rect; v = v or (0.5, 0.345, 0.46); R = _sq(rect); V = pview(R, 'cri_full_plate', (v[0], v[1], v[2] * SQ / h))
    c.save(); c.rotate(rot, x + w / 2, y + h / 2)
    if cut > 0:
        for l in FL: V.draw(c, plate('cri_full_' + l), a, tint=TINT.get(l))
        glowdraw(V, c, plate('cri_full_fuel_hp'), HP, 0.45 * a)
    if cut < 1:
        yc = V.P(0.5, 0.05 + 0.60 * cut)[1]
        c.save(); c.clipRect(skia.Rect.MakeLTRB(R[0], yc, R[0] + SQ, R[1] + SQ)); V.draw(c, plate('cri_full_ext'), a); c.restore()
        if cut > 0:
            x0 = V.P(0.36, 0)[0]; x1 = V.P(0.64, 0)[0]; p = paint(YEL, 0.9 * a, 14.0); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9.0)); c.drawLine(x0, yc, x1, yc, p); c.drawLine(x0, yc, x1, yc, paint(WHITE, a, 3.0))
    c.restore(); return V
def dive(c, rect, k, cam, v1, draw, v0=(0.5, 0.345, 0.46)):
    """din injectorul intreg, culcat, camera intra in detaliu si il ridica in picioare: k = 0 .. 1. draw(rect, v) deseneaza detaliul (camera cam) si intoarce (V, Q).
    Camerele full, valve si nozzle au aceeasi axa, deci trecerea este un zoom exact. Intoarce (V, Q) abia cand detaliul este la locul lui."""
    if k >= 1.0 or not FX: return draw(rect, v1)
    A = CIF['full']['anch']; Bn = CIF[cam]['anch']; q = (Bn['needle_tip'][1] - Bn['ball'][1]) / (A['needle_tip'][1] - A['ball'][1]); x, y, w, h = rect
    vt = ((A['ball'][0] + (v1[0] * 1080 - Bn['ball'][0]) / q) / 1080.0, (A['ball'][1] + (v1[1] * 1920 - Bn['ball'][1]) / q) / 1920.0, v1[2] / q)
    zh = v0[2] * (vt[2] / v0[2]) ** ease(k); f = (zh - vt[2]) / (v0[2] - vt[2]); v = (vt[0] + (v0[0] - vt[0]) * f, vt[1] + (v0[1] - vt[1]) * f, zh)
    rot = -90.0 * (1 - ease(seg(k, 0.0, 0.8))); injfull(c, rect, v, rot=rot); kk = fa(k, 0.45, 0.9)
    if kk > 0:
        vd = ((Bn['ball'][0] + (v[0] * 1080 - A['ball'][0]) * q) / 1080.0, (Bn['ball'][1] + (v[1] * 1920 - A['ball'][1]) * q) / 1920.0, v[2] * q * SQ / h)
        c.saveLayerAlpha(skia.Rect.MakeXYWH(x, y, w, h), int(255 * kk)); c.rotate(rot, x + w / 2, y + h / 2); draw(_sq(rect), vd); c.restore()
    return None
N6 = ('POMPA DIN REZERVOR', 'FILTRUL DE MOTORINĂ', 'POMPA DE ÎNALTĂ PRESIUNE', 'REGULATORUL', 'SENZORUL DE PRESIUNE', 'INJECTOARELE')
def six(c, t, u, a, t0=0.56, dt=0.045):
    """cele sase locuri, fiecare cu piesa lui in 3D."""
    for i in range(6):
        r = (60 + (i % 3) * 607, 225 + (i // 3) * 362, 587, 342); al = a * fa(u, t0 + dt * i, t0 + dt * i + 0.06)
        if al <= 0: continue
        c.saveLayerAlpha(skia.Rect.MakeXYWH(*r), int(255 * al)); sch.panel(c, r, 1.0); rr = (r[0] + 8, r[1] + 8, r[2] - 16, r[3] - 16)
        with clip(c, rr, False, zoom=(1.0, 1.0)):
            if i == 0: tank(c, rr, t, 'P', box=PBX)
            elif i == 1: filt(c, rr, t)
            elif i == 2: pump(c, rr, t, speed=0.6)
            elif i == 3: rail(c, rr, t, box=RBX)
            elif i == 4: rail(c, rr, t, box=SBX)
            else: inj(c, rr, t)
        rrect(c, r[0] + 8, r[1] + r[3] - 62, r[2] - 16, 54, 10, INK, 0.85); badge(c, (r[0] + 42, r[1] + r[3] - 35), str(i + 1), YEL, 1.0, 20); text(c, N6[i], r[0] + 76, r[1] + r[3] - 24, 'anton', 30, WHITE, 1.0, shadow=False)
        c.restore()
def regulator(c, r, t, x_open=0.0, leak=0.0, a=1.0):
    """regulatorul de presiune de pe rampa, in sectiune (desen schematic): bobina, armatura cu ac, arc, scaun; motorina din rampa (portocaliu) si returul (albastru deschis)."""
    if a <= 0: return
    x, y, w, h = r; sch.panel(c, r, a); cy = y + h * 0.50; x0 = x + 40; bw = w - 80; bh = h * 0.56
    rrect(c, x0, cy - bh / 2, bw, bh, 12, (58, 64, 74), a); rrect(c, x0, cy - bh / 2, bw, bh, 12, (120, 128, 140), a, 2.5)
    sx = x0 + bw * 0.24; d = 10.0 * x_open                                    # scaunul; deplasarea acului
    c.drawRect(skia.Rect.MakeXYWH(x0 - 30, cy - 13, bw * 0.24 + 30, 26), paint(HP, a))                               # canalul din rampa
    c.drawRect(skia.Rect.MakeXYWH(sx, cy - 30, bw * 0.16, 60), paint((20, 26, 35), a))                             # camera supapei
    c.drawRect(skia.Rect.MakeXYWH(sx + bw * 0.05, cy + 26, 30, bh / 2 + 6), paint((20, 26, 35), a))                # iesirea spre retur
    for sg in (-1, 1): rrect(c, sx + bw * 0.36, cy + sg * bh * 0.30 - bh * 0.11, bw * 0.34, bh * 0.22, 6, (184, 105, 46), a)   # bobina
    nx = sx + 6 + d
    pa = skia.Path(); pa.moveTo(nx, cy); pa.lineTo(nx + 26, cy - 12); pa.lineTo(nx + bw * 0.30, cy - 12); pa.lineTo(nx + bw * 0.30, cy + 12); pa.lineTo(nx + 26, cy + 12); pa.close(); c.drawPath(pa, paint((200, 206, 214), a))
    rrect(c, nx + bw * 0.30, cy - bh * 0.17, bw * 0.16, bh * 0.34, 5, (150, 158, 170), a)                          # armatura
    xs0 = nx + bw * 0.46; xs1 = x0 + bw - 16                                                                       # arcul
    pa = skia.Path(); n = 9; pa.moveTo(xs0, cy)
    for i in range(1, n + 1): pa.lineTo(xs0 + (xs1 - xs0) * i / n, cy + (16 if i % 2 else -16) * (1 if i < n else 0))
    c.drawPath(pa, paint((210, 214, 220), a, 4))
    if x_open > 0.02 or leak > 0:
        k = max(x_open, leak); c.drawRect(skia.Rect.MakeXYWH(sx, cy - 30, bw * 0.16, 60), paint(RET, 0.35 * a * k)); c.drawRect(skia.Rect.MakeXYWH(sx + bw * 0.05, cy + 26, 30, bh / 2 + 6), paint(RET, 0.35 * a * k))
        stream(c, [(x0 - 20, cy), (sx + 8, cy), (sx + bw * 0.05 + 15, cy + 22), (sx + bw * 0.05 + 15, cy + bh / 2 + 28)], t, n=int(4 + 10 * k), speed=150, color=RET, w=4, jit=3, a=a, seed=7, sm=False)
    stream(c, [(x0 - 30, cy), (sx - 2, cy)], t, n=5, speed=120, color=(255, 190, 120), w=3.5, jit=4, a=a, seed=8, sm=False)
    f = 19
    text(c, 'DIN RAMPĂ', x0 - 24, cy - 26, 'b', f, HP, a, shadow=False); text(c, 'SCAUN', sx - 8, cy + 58, 'b', f, WHITE, a, 'r', shadow=False); text(c, 'AC', nx + 60, cy - 24, 'b', f, WHITE, a, shadow=False)
    text(c, 'BOBINĂ', sx + bw * 0.53, cy - bh * 0.30 + 7, 'b', f, INK, a, 'c', shadow=False); text(c, 'ARC', (xs0 + xs1) / 2, cy + 44, 'b', f, WHITE, a, 'c', shadow=False)
    text(c, 'RETUR', sx + bw * 0.05 + 56, cy + bh / 2 + 30, 'b', f, RET, a, shadow=False); text(c, 'REGULATORUL, ÎN SECȚIUNE', x + 20, y + 32, 'b', 19, SOFT, a, shadow=False)

# ------------------------------------------------------------------ 0 · carligul
@F.shot(1)
def s1(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.10)): loop(c, ST_S, 'A_motor', 0.45 * t + 0.04 * math.sin(t * 11.0), ENG, speed=1.0)
    alarm(c, ST_S, t, 0.8 * fa(u, 0.42, 0.52))
    screen(c, (1230, 360, 650, 300), 'TESTER DE DIAGNOZĂ', [('COD DE EROARE', 'P0087', RED), ('PRESIUNE ÎN RAMPĂ', 'PREA MICĂ', RED)], fa(u, 0.42, 0.52), t, blink=0)
    facts(c, (1230, 690, 650, 250), [('DEMARORUL ÎNVÂRTE', 'motorul nu pornește', RED), ('SAU PORNEȘTE ABIA DUPĂ ZECE SECUNDE', '', AMBER)], u, t0=0.04, dt=0.2, icon='x')
@F.shot(2, 'W')
def s2(c, t, u, d):
    k = fa(u, 0.50, 0.60)
    if k < 1:
        for i, (r, s) in enumerate(zip(rowtiles(3), ('SENZORUL', 'REGULATORUL', 'POMPA'))):
            al = (1 - k) * fa(u, 0.03 + 0.11 * i, 0.10 + 0.11 * i); x, y, w, h = r
            if al <= 0: continue
            sch.panel(c, r, al); text(c, s, x + w / 2, y + 120, 'anton', 64, WHITE, al, 'c', shadow=False)
            status(c, x + 60, y + 170, w - 120, 'SCHIMBAT', '', GREEN, al * fa(u, 0.08 + 0.11 * i, 0.13 + 0.11 * i), 40)
            status(c, x + 60, y + 290, w - 120, 'P0087 RĂMÂNE', '', RED, al * fa(u, 0.11 + 0.11 * i, 0.16 + 0.11 * i), 40)
        note(c, 'UNEORI, DEGEABA', 960, 790, (1 - k) * fa(u, 0.38, 0.46), RED, 64)
    six(c, t, u, k)
@F.shot(3, 'W', flags=(SCH,))
def s3(c, t, u, d):
    n = 1 + min(5, int(seg(u, 0.18, 0.95) * 6)); circuit(c, (60, 225, 1800, 700), t, hl=(n,), big=True, names=True)
    legend(c, 60, 232, [('JOASĂ PRESIUNE', LP), ('ÎNALTĂ PRESIUNE', HP), ('RETUR', RET)], u, size=22)

# ------------------------------------------------------------------ 1 · de ce are nevoie motorul de presiune
@F.shot(4)
def s4(c, t, u, d):
    with clip(c, ST_S): V = rail(c, ST_S, t)
    lab(c, V.P(*RP['rail']), 'RAMPA COMUNĂ', 40, -170, fa(u, 0.10, 0.18), HP); lab(c, V.P(*RP['injc3']), 'INJECTOARELE', 90, 120, fa(u, 0.42, 0.50))
    lab(c, V.P(*RP['pompa']), 'DE LA POMPA DE ÎNALTĂ PRESIUNE', 60, -330, fa(u, 0.62, 0.70), HP)
    side(c, t, u, [('MOTORINA STĂ SUB PRESIUNE', 'într-o rampă comună', HP), ('TOATE INJECTOARELE', 'iau motorina din aceeași rampă', HP)], hl=())
@F.shot(5)
def s5(c, t, u, d):
    with clip(c, ST_S): V = rail(c, ST_S, t, speed=1.0 + 1.2 * u)
    v = ease(seg(u, 0.05, 0.80)); bar = 300 + 1750 * v
    sch.gauge(c, 1555, 545, 175, 0.12 + 0.76 * v, 'PRESIUNE ÎN RAMPĂ', '%d BAR' % (round(bar / 10) * 10), a=fa(u, 0.02, 0.10), redzone=1.0)
    facts(c, (1230, 745, 650, 200), [('ÎN MERS: PÂNĂ LA 1.800 DE BARI', '', HP), ('SISTEMELE MAI NOI: PESTE 2.000', '', HP)], u, t0=0.30, dt=0.30, size=25, gap=12)
@F.shot(6, flags=(ILU,))
def s6(c, t, u, d):
    with clip(c, ST_S):
        V = rail(c, ST_S, t, hp=0.35, speed=0.35)
        for i in range(4): cross(c, V.P(*RP['injc%d' % (i + 1)]), 22, fa(u, 0.25 + 0.04 * i, 0.31 + 0.04 * i))
    lab(c, V.P(*RP['injc3']), 'INJECTOARELE AȘTEAPTĂ', 60, 200, fa(u, 0.45, 0.53), RED)
    bar = 18 + 84 * ease(seg(u, 0.05, 0.9)) + 4 * math.sin(t * 7)
    meter(c, (1230, 352, 650, 215), 'PRESIUNEA DIN RAMPĂ, LA DEMAROR', '%d' % bar, 'BAR', bar / 200.0, RED, fa(u, 0.03, 0.10), mark=0.60, mark_s='PRAG')
    status(c, 1230, 585, 650, 'INJECȚIE: NECOMANDATĂ', 'calculatorul așteaptă presiunea de prag', RED, fa(u, 0.22, 0.30), 36)
    facts(c, (1230, 715, 650, 220), [('EXEMPLU: 2.0 HDi CU SISTEM DELPHI', 'pragul este de circa 120 de bari', YEL)], u, t0=0.50, size=25)
@F.shot(7, flags=(ILU,))
def s7(c, t, u, d):
    with clip(c, ST_S): pump(c, ST_S, t, speed=0.30)
    bars(c, (1230, 352, 650, 250), [('ÎN MERS: POMPA SE ÎNVÂRTE REPEDE', 0.92 * fa(u, 0.05, 0.25), GREEN, 'DEBIT MARE'), ('LA DEMAROR: SE ÎNVÂRTE ÎNCET', 0.15 * fa(u, 0.25, 0.4), RED, 'DEBIT MIC')], fa(u, 0.03, 0.10), size=22)
    side(c, t, u, [('O PIERDERE MICĂ', 'în mers nu se simte; la cheie nu te lasă să pleci', RED)], hl=(3,), r=(1230, 620, 650, 80))

# ------------------------------------------------------------------ 2 · joasa presiune
PBX = (PX - 135.0, PX + 160.0, -4.0, 304.0)
@F.shot(8)
def s8(c, t, u, d):
    with clip(c, ST_S): V = tank(c, ST_S, t, 'P', box=PBX); locate(c, ST_S, 1)
    lab(c, V.M(PX + 14, 84), 'POMPA ELECTRICĂ', 150, -40, fa(u, 0.10, 0.18), LP); lab(c, V.M(PX - 36, 13), 'SITA POMPEI', -90, -90, fa(u, 0.26, 0.34))
    lab(c, V.M(PX + 54, 40), 'VASUL POMPEI', 130, 30, fa(u, 0.40, 0.48)); lab(c, V.M(PX + 70, 268), 'SPRE MOTOR', 60, -50, fa(u, 0.54, 0.62), LP); lab(c, V.M(PX + 110, 296), 'RETUR', 70, 60, fa(u, 0.62, 0.70), RET)
    side(c, t, u, [('POMPA ELECTRICĂ DIN REZERVOR', 'împinge motorina spre motor', LP), ('PRESIUNE JOASĂ: CÂȚIVA BARI', '', LP)], hl=(1,))
@F.shot(9, flags=(SIM,))
def s9(c, t, u, d):
    k = fa(u, 0.10, 0.35); sk = RZ['T']['sock']
    with clip(c, ST_S):
        V = tank(c, ST_S, t, 'P', box=PBX, flow=1.0 - 0.82 * k); p0 = V.M(sk[0] - 4, sk[3] + 5); p1 = V.M(sk[1] + 4, sk[2] - 8)
        dots(c, (p0[0], p0[1], p1[0] - p0[0], p1[1] - p0[1]), t, n=int(170 * k), color=(60, 44, 30), r=5.0, seed=4, tw=False)
    lab(c, V.M(PX - 30, 13), 'SITA ÎNFUNDATĂ', -80, -110, fa(u, 0.22, 0.30), RED); lab(c, V.M(PX + 60, 268), 'DEBIT MIC', 60, -50, fa(u, 0.40, 0.48), RED)
    meter(c, (1230, 352, 650, 200), 'ALIMENTAREA POMPEI DE ÎNALTĂ PRESIUNE', 'PREA PUȚIN', '', 1.0 - 0.78 * k, RED, fa(u, 0.30, 0.38))
    side(c, t, u, [('LA RALANTI MERGE', '', GREEN), ('LA ACCELERARE, PRESIUNEA CADE', '', RED)], hl=(1,), r=(1230, 568, 650, 120), size=25)
@F.shot(10, flags=(SIM,))
def s10(c, t, u, d):
    k = fa(u, 0.12, 0.40); w = fa(u, 0.52, 0.70); inf = RZ['F']
    with clip(c, ST_S):
        V = filt(c, ST_S, t, flow=1.0 - 0.7 * k, clog=k)
        for sg in (-1, 1):
            p0 = V.M(inf['fx'] + (-41 if sg < 0 else 31), 112); p1 = V.M(inf['fx'] + (-31 if sg < 0 else 41), 36)
            dots(c, (p0[0], p0[1], p1[0] - p0[0], p1[1] - p0[1]), t, n=int(150 * k), color=(48, 36, 26), r=5.5, seed=5 + sg, tw=False)
            dots(c, (p0[0] - 8, p0[1], p1[0] - p0[0] + 16, p1[1] - p0[1]), t, n=int(90 * w), color=(240, 240, 232), r=5.0, seed=9 + sg, tw=False, a=0.9)
        locate(c, ST_S, 2)
    lab(c, V.M(inf['fx'] - 30, 80), 'ELEMENTUL DE HÂRTIE, ÎNFUNDAT', -60, -260, fa(u, 0.20, 0.28), RED); lab(c, V.M(inf['fx'] + 37, 60), 'PARAFINĂ, PE GER', 110, 90, w, WAT)
    lab(c, V.M(1140, 150), 'DEBIT MIC SPRE POMPĂ', -40, -90, fa(u, 0.36, 0.44), RED)
    side(c, t, u, [('FILTRU ÎNFUNDAT', 'strânge debitul, la fel ca o pompă slabă', RED), ('IARNA: PARAFINA', 'se depune în filtru, pe ger', WAT)], hl=(2,))
@F.shot(11, flags=(SIM,))
def s11(c, t, u, d):
    inf = RZ['F']; k = fa(u, 0.48, 0.80); lv = 128.0 - 70.0 * k
    with clip(c, ST_S):
        V = filt(c, ST_S, t, level=lv, flow=0.55 * (1 - k))
        p0 = V.M(inf['fx'] - 47, 128); p1 = V.M(inf['fx'] - 38, 60); bubbles(c, (p0[0], p0[1], p1[0] - p0[0], p1[1] - p0[1]), t, n=7, a=fa(u, 0.06, 0.14), seed=1, speed=-50)
        p0 = V.M(inf['fx'] - 9, 150); p1 = V.M(inf['fx'] + 9, 40); bubbles(c, (p0[0], p0[1], p1[0] - p0[0], p1[1] - p0[1]), t, n=6, a=fa(u, 0.12, 0.2), seed=2, speed=70)
        p0 = V.M(1010, 156); p1 = V.M(1160, 144); dots(c, (p0[0], p0[1], p1[0] - p0[0], p1[1] - p0[1]), t, n=12, color=(225, 240, 255), r=5, seed=3, drift=(70, 0), a=fa(u, 0.14, 0.22))
        ring(c, V.M(inf['fx'] - 46, 128), 30, t, fa(u, 0.04, 0.10), RED)
    lab(c, V.M(inf['fx'] - 46, 128), 'GARNITURĂ PUSĂ PROST: INTRĂ AER', -30, -250, fa(u, 0.08, 0.16), RED); lab(c, V.M(1120, 150), 'POMPA TRAGE AER', -20, -100, fa(u, 0.24, 0.32), RED)
    lab(c, V.M(inf['fx'] + 30, lv), 'PESTE NOAPTE, MOTORINA SE SCURGE ÎNAPOI', 60, 60, fa(u, 0.52, 0.6), WAT)
    side(c, t, u, [('GARNITURĂ SAU FURTUN POROS', 'pompa trage aer în loc de motorină', RED), ('DIMINEAȚA', 'motorul pornește greu', RED)], hl=(2,))

# ------------------------------------------------------------------ 3 · pompa de inalta presiune
DOZ = (432, 566); PLG = (540, 640); CAM = (540, 1010)
@F.shot(12)
def s12(c, t, u, d):
    with clip(c, ST_S): Q = pump(c, ST_S, t, speed=0.6); locate(c, ST_S, 3)
    lab(c, Q(*PLG), 'PISTONAȘ', 170, -30, fa(u, 0.12, 0.20)); lab(c, Q(*CAM), 'CAMĂ', 200, 60, fa(u, 0.24, 0.32)); lab(c, Q(540, 440), 'SPRE RAMPĂ', 150, -80, fa(u, 0.50, 0.58), HP)
    side(c, t, u, [('INTRĂ: CÂȚIVA BARI', '', LP), ('IESE: PESTE O MIE DE BARI', '', HP)], hl=(3,))
@F.shot(13)
def s13(c, t, u, d):
    with clip(c, ST_S): Q = pump(c, ST_S, t, speed=0.6); ring(c, Q(*DOZ), 62, t, fa(u, 0.08, 0.16))
    lab(c, Q(*DOZ), 'SUPAPA DE DOZARE', -40, -190, fa(u, 0.10, 0.18))
    side(c, t, u, [('COMANDATĂ DE CALCULATOR', '', YEL), ('HOTĂRĂȘTE CÂTĂ MOTORINĂ', 'intră în pompă', YEL)], hl=(3,))
@F.shot(14, flags=(SIM,))
def s14(c, t, u, d):
    with clip(c, ST_S): Q = pump(c, ST_S, t, speed=0.6 - 0.45 * fa(u, 0.1, 0.4)); ring(c, Q(*DOZ), 62, t, 1.0, RED); cross(c, Q(*DOZ), 26, fa(u, 0.12, 0.2))
    lab(c, Q(*DOZ), 'ÎNȚEPENITĂ SAU MURDARĂ', -40, -190, fa(u, 0.10, 0.18), RED)
    side(c, t, u, [('POMPA PRIMEȘTE PREA PUȚIN', 'sau prea mult', RED), ('MOTORUL INTRĂ ÎN AVARIE', 'se oprește în mers sau nu mai pornește', RED)], hl=(3,), icon='x')
@F.shot(15, flags=(SIM,))
def s15(c, t, u, d):
    k = fa(u, 0.25, 0.55)
    with clip(c, ST_S):
        Q = pump(c, ST_S, t, speed=0.6); ring(c, Q(540, 905), 70, t, fa(u, 0.05, 0.12), RED)
        p0 = Q(380, 860); p1 = Q(700, 1150); dots(c, (p0[0], p0[1], p1[0] - p0[0], p1[1] - p0[1]), t, n=int(70 * k), color=(240, 232, 200), r=3.2, seed=2, drift=(10, -25))
        stream(c, [Q(540, 900), Q(540, 640), Q(540, 440), Q(540, 330)], t, n=int(16 * k), speed=80, color=(240, 232, 200), w=5.5, jit=9, a=1.0, seed=5, sm=False, tail=5)
    lab(c, Q(540, 905), 'UZURĂ PE TACHET ȘI PE CAMĂ', 170, 110, fa(u, 0.08, 0.16), RED); lab(c, Q(540, 480), 'PILITURĂ FINĂ DE METAL', 150, -120, fa(u, 0.40, 0.48), RED)
    side(c, t, u, [('POMPĂ UZATĂ', 'nu mai ține presiunea la turație mică', RED), ('PILITURA', 'semnal de alarmă pentru tot sistemul', RED)], hl=(3,), specks=k)

# ------------------------------------------------------------------ 4 · rampa: regulatorul si senzorul
RBX = (0.52, 0.04, 0.99, 0.62); SBX = (0.02, 0.04, 0.50, 0.62)
@F.shot(16, flags=(SCH,))
def s16(c, t, u, d):
    with clip(c, ST_S): V = rail(c, ST_S, t, box=RBX); ring(c, V.P(*RP['regulator']), 85, t, fa(u, 0.24, 0.32)); locate(c, ST_S, 4)
    lab(c, V.P(*RP['regulator']), 'REGULATORUL DE PRESIUNE', -330, 240, fa(u, 0.08, 0.16))
    x = 0.5 + 0.5 * math.sin(t * 1.6); regulator(c, (1230, 352, 650, 330), t, x_open=max(0.0, x) * fa(u, 0.3, 0.4), a=fa(u, 0.12, 0.2))
    mini(c, t, (4,))
@F.shot(17, flags=(SIM, SCH))
def s17(c, t, u, d):
    with clip(c, ST_S): V = rail(c, ST_S, t, box=RBX, hp=0.55); ring(c, V.P(*RP['regulator']), 85, t, 1.0, RED)
    lab(c, V.P(*RP['regulator']), 'ACUL NU MAI ETANȘEAZĂ PE SCAUN', -380, 240, fa(u, 0.30, 0.38), RED)
    regulator(c, (1230, 352, 650, 330), t, x_open=0.12, leak=fa(u, 0.35, 0.5))
    status(c, 1230, 700, 650, 'RAMPA SE SCURGE PE RETUR', 'tot timpul, chiar și cu regulatorul comandat închis', RED, fa(u, 0.5, 0.58), 34)
    status(c, 1230, 822, 650, 'CALCULATORUL ÎL ÎNCHIDE MAI MULT SAU MAI PUȚIN', '', YEL, fa(u, 0.04, 0.12) * (1 - fa(u, 0.44, 0.5)), 24)
@F.shot(18, 'W', flags=(ILU,))
def s18(c, t, u, d):
    r = (140, 300, 1000, 540); a = fa(u, 0.03, 0.10); sch.panel(c, (60, 225, 1160, 700), a); axes(c, r, 'TIMP, LA DEMAROR', 'PRESIUNEA DIN RAMPĂ', a); hline(c, r, 0.62, 'PRAGUL DE PORNIRE', YEL, a)
    curve(c, r, [(0, 0.02), (0.12, 0.30), (0.25, 0.58), (0.36, 0.74), (0.6, 0.80), (1, 0.82)], GREEN, a * 0.55, seg(u, 0.08, 0.30)); text(c, 'MOTOR SĂNĂTOS', 560, 372, 'b', 22, GREEN, a * fa(u, 0.28, 0.34), shadow=False)
    curve(c, r, [(0, 0.02), (0.15, 0.16), (0.3, 0.28), (0.5, 0.38), (0.75, 0.44), (1, 0.47)], RED, a, seg(u, 0.34, 0.72), 6); text(c, 'REGULATOR CARE SCAPĂ', 800, 620, 'b', 24, RED, a * fa(u, 0.6, 0.68), shadow=False)
    facts(c, (1268, 240, 604, 600), [('MOTORUL PORNEȘTE GREU', 'mai ales cald', RED), ('PRESIUNEA CERUTĂ', 'nu se face la demaror', RED)], u, t0=0.30, dt=0.25, size=30, icon='x')
@F.shot(19, flags=(ILU,))
def s19(c, t, u, d):
    with clip(c, ST_S): V = rail(c, ST_S, t, box=SBX); ring(c, V.P(*RP['senzor']), 85, t, fa(u, 0.24, 0.32)); locate(c, ST_S, 5)
    lab(c, V.P(*RP['senzor']), 'SENZORUL DE PRESIUNE', 150, 250, fa(u, 0.06, 0.14)); k = fa(u, 0.60, 0.68); a1 = fa(u, 0.26, 0.34) * (1 - k)
    bars(c, (1230, 352, 650, 210), [('PRESIUNEA REALĂ', 0.6, GREEN, ''), ('CE ARATĂ SENZORUL: MAI PUȚIN', 0.36, RED, '')], a1, size=22)
    status(c, 1230, 575, 650, 'CALCULATORUL CERE ȘI MAI MULTĂ PRESIUNE', '', RED, a1 * fa(u, 0.38, 0.46), 27)
    bars(c, (1230, 352, 650, 210), [('PRESIUNEA REALĂ', 0.34, GREEN, ''), ('CE ARATĂ SENZORUL: MAI MULT', 0.62, RED, '')], k, size=22)
    status(c, 1230, 575, 650, 'MOTORUL RĂMÂNE FĂRĂ MOTORINĂ', '', RED, fa(u, 0.74, 0.82), 30)
    mini(c, t, (5,))
@F.shot(20)
def s20(c, t, u, d):
    with clip(c, ST_S): V = rail(c, ST_S, t); ring(c, V.P(*RP['senzor']), 70, t, fa(u, 0.05, 0.12)); ring(c, V.P(*RP['regulator']), 70, t, fa(u, 0.12, 0.2))
    lab(c, V.P(*RP['senzor']), 'SENZOR', 60, -200, fa(u, 0.06, 0.14)); lab(c, V.P(*RP['regulator']), 'REGULATOR', -60, -200, fa(u, 0.14, 0.22))
    side(c, t, u, [('AVARIE', '', RED), ('EZITĂRI', '', RED), ('OPRIRI', '', RED)], hl=(4, 5), icon='x', size=30)
    status(c, 1230, 610, 650, 'SE SCHIMBĂ DES UNUL ÎN LOCUL CELUILALT', '', YEL, fa(u, 0.62, 0.7), 27)
@F.shot(21, flags=(ILU,))
def s21(c, t, u, d):
    with clip(c, ST_S): V = rail(c, ST_S, t, box=SBX, hp=0.0); ring(c, V.P(*RP['senzor']), 85, t, 1.0)
    a = fa(u, 0.08, 0.16); k = fa(u, 0.52, 0.6)
    screen(c, (1230, 352, 318, 250), 'TESTER', [('SENZOR RAMPĂ', '290 BAR' if k < 0.5 else '3 BAR')], a, t); sch.gauge(c, 1730, 477, 122, 0.30 if k < 0.5 else 0.02, 'MANOMETRU', '290 BAR' if k < 0.5 else '0 BAR', a=a, redzone=1.0)
    status(c, 1230, 622, 650, 'CU UN MANOMETRU DE PROBĂ' if k < 0.5 else 'CONTACT PUS, MOTOR OPRIT: APROAPE ZERO', 'cele două valori trebuie să fie la fel' if k < 0.5 else '', GREEN, a, 27)
    mini(c, t, (5,))

# ------------------------------------------------------------------ 5 · injectoarele
@F.shot(22)
def s22(c, t, u, d):
    with clip(c, ST_S):
        res = dive(c, ST_S, seg(now('tc'), 1.7, 3.9), 'valve', CV, lambda r, v: inj(c, r, t, v, cyc=1.0 if now('tc') > 4.3 else 0.0)); p = pulse(t)[1] if now('tc') > 4.3 else 0.0
        if res: V, Q = res; stream(c, [Q(540, 985), Q(540, 900), Q(540, 800), Q(440, 760), Q(440, 620), Q(540, 520), Q(540, 320)], t, n=10, speed=260, color=RET, w=4, jit=3, a=p, seed=2, sm=False)
        locate(c, ST_S, 6)
    if res:
        lab(c, Q(540, 987), 'CAMERA DE COMANDĂ', 190, 60, fa(u, 0.34, 0.42), AMBER); lab(c, Q(540, 839), 'SUPAPA CU BILĂ', 210, -30, fa(u, 0.42, 0.5)); lab(c, Q(382, 555), 'BOBINA', -150, -60, fa(u, 0.48, 0.56))
        lab(c, Q(540, 300), 'RETUR', 170, -40, fa(u, 0.52, 0.6), LP)
    side(c, t, u, [('O PARTE DIN MOTORINA SUB PRESIUNE', 'comandă acul injectorului', AMBER), ('PARTEA ACEEA PLEACĂ PE RETUR', '', LP)], hl=(6,))
@F.shot(23, flags=(SIM,))
def s23(c, t, u, d):
    k = fa(u, 0.10, 0.30)
    with clip(c, ST_S):
        V, Q = inj(c, ST_S, t); ring(c, Q(540, 842), 46, t, k, RED)
        stream(c, [Q(540, 985), Q(540, 900), Q(540, 800), Q(440, 760), Q(440, 620), Q(540, 520), Q(540, 320)], t, n=int(22 * k), speed=230, color=RET, w=4.5, jit=3, a=1.0, seed=2, sm=False)
    lab(c, Q(540, 842), 'BILA NU MAI ETANȘEAZĂ', 210, -30, fa(u, 0.12, 0.2), RED); lab(c, Q(540, 300), 'RETUR CONTINUU', 170, -40, fa(u, 0.3, 0.38), RED)
    bar = 150 - 110 * fa(u, 0.35, 0.8) + 3 * math.sin(t * 6)
    meter(c, (1230, 352, 650, 215), 'PRESIUNEA DIN RAMPĂ, LA DEMAROR', '%d' % bar, 'BAR', bar / 200.0, RED, fa(u, 0.28, 0.36), mark=0.60, mark_s='PRAG', sub=ILU)
    side(c, t, u, [('UN SINGUR INJECTOR CU RETUR MARE', 'golește rampa mai repede decât o umple pompa', RED)], hl=(6,), r=(1230, 585, 650, 100), size=24)
@F.shot(24, 'W', flags=(SCH, ILU))
def s24(c, t, u, d):
    a = fa(u, 0.03, 0.10); sch.panel(c, (60, 225, 1160, 700), a); f = seg(u, 0.10, 0.85)
    rettest(c, (120, 245, 1040, 665), [0.20 * f, 0.24 * f, min(1.0, 1.9 * f), 0.18 * f], t, a, bad=2 if u > 0.5 else None)
    facts(c, (1268, 240, 604, 600), [('TESTUL DE RETUR', 'câte o eprubetă la fiecare injector', LP), ('CEL CARE O UMPLE PRIMUL', 'cu mult înaintea celorlalte: el este cel cu probleme', RED)], u, t0=0.10, dt=0.40, size=30)
@F.shot(25, flags=(SCH,))
def s25(c, t, u, d):
    with clip(c, ST_S):
        x0, y0 = 420, 190; a = fa(u, 0.03, 0.1); c.translate(-150, -130); c.scale(1.28, 1.28)
        rrect(c, x0, y0, 150, 420, 22, (58, 64, 74), a); rrect(c, x0, y0, 150, 420, 22, (120, 128, 140), a, 3); rrect(c, x0 + 40, y0 + 420, 70, 150, 10, (58, 64, 74), a)
        pa = skia.Path(); pa.moveTo(x0 + 50, y0 + 570); pa.lineTo(x0 + 100, y0 + 570); pa.lineTo(x0 + 75, y0 + 640); pa.close(); c.drawPath(pa, paint((120, 128, 140), a))
        for i in range(9): rrect(c, x0 + 30, y0 + 60 + i * 30, 90, 22, 4, (184, 105, 46), a)
        text(c, 'PIEZO', x0 + 75, y0 + 44, 'b', 22, WHITE, a, 'c', shadow=False)
        pts = [(x0 + 150, y0 + 60), (760, y0 + 60), (760, 520), (980, 520)]
        for i in range(3): c.drawLine(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], paint(LP, 0.5 * a, 12))
        stream(c, pts, t, n=9, speed=90, color=LP, w=4, jit=2, a=a, seed=1, sm=False)
        rrect(c, 800, 478, 120, 84, 12, (18, 23, 31), a); rrect(c, 800, 478, 120, 84, 12, YEL, a * fa(u, 0.3, 0.4), 3)
        c.drawCircle(842, 520, 15, paint(YEL, a * fa(u, 0.3, 0.4))); c.drawLine(858, 520, 900, 520, paint((210, 214, 220), a, 4))
        lab(c, (860, 480), 'SUPAPĂ DE MENȚINERE A PRESIUNII', -60, -170, fa(u, 0.32, 0.4)); lab(c, (760, 300), 'RETUR SUB PRESIUNE', 110, -60, fa(u, 0.14, 0.22), LP)
        note(c, 'INJECTOR PIEZO', 495, 760, a, WHITE, 40)
    side(c, t, u, [('LA INJECTOARELE PIEZO', 'returul lucrează sub presiune', LP), ('TESTUL SE FACE ALTFEL', 'cu scule dedicate', YEL)], hl=(6,))

# ------------------------------------------------------------------ 6 · cand presiunea este buna si tot nu porneste
@F.shot(26)
def s26(c, t, u, d):
    with clip(c, ST_S): Q = loop(c, ST_S, 'D_cilindru', t, CYL, n=91, speed=0.5); ring(c, Q(555, 1116), 70, t, fa(u, 0.25, 0.33))
    lab(c, Q(555, 1116), 'BUJIA INCANDESCENTĂ', 150, 150, fa(u, 0.27, 0.35))
    side(c, t, u, [('BUJII INCANDESCENTE ARSE', 'pe frig', RED), ('COMPRESIE SCĂZUTĂ', '', RED), ('BATERIE SLABĂ', 'demarorul nu învârte destul de repede', RED)], icon='x', r=(1230, 352, 650, 500), size=27)
@F.shot(27, flags=(ILU,))
def s27(c, t, u, d):
    with clip(c, ST_S): loop(c, ST_S, 'A_motor', t, ENG, speed=0.55)
    bar = 20 + 290 * ease(seg(u, 0.10, 0.55)); ok = u > 0.55
    screen(c, (1230, 352, 650, 300), 'TESTER DE DIAGNOZĂ · VALORI REALE', [('PRESIUNE RAMPĂ, LA DEMAROR', '%d BAR' % bar, (120, 255, 170) if ok else YEL), ('PRESIUNE CERUTĂ', '300 BAR')], fa(u, 0.03, 0.1), t)
    status(c, 1230, 672, 650, 'PRESIUNEA SE FACE', 'problema este în altă parte', GREEN, fa(u, 0.58, 0.66), 36)
    status(c, 1230, 800, 650, 'PRIMA VALOARE CITITĂ', '', YEL, fa(u, 0.05, 0.12), 30)

# ------------------------------------------------------------------ 7 · ordinea corecta
@F.shot(28, 'W', flags=(SCH,), title='ORDINEA DE VERIFICARE')
def s28(c, t, u, d):
    st = min(3, int(seg(u, 0.10, 0.92) * 4)); H_ = [(1, 2), (6,), (4, 5), (3,)]
    circuit(c, (60, 225, 1180, 700), t, hl=H_[st], big=True, names=True, dim=tuple(n for n in range(1, 7) if n not in H_[st]))
    L = [('1 · ALIMENTAREA ȘI FILTRUL', '', LP), ('2 · TESTUL DE RETUR', 'la injectoare', RET), ('3 · REGULATORUL ȘI SENZORUL', '', YEL), ('4 · POMPA DE ÎNALTĂ PRESIUNE', 'la urmă', HP)]
    yy = 250.0
    for i, it in enumerate(L):
        al = fa(u, 0.10 + 0.205 * i, 0.16 + 0.205 * i); on = i == st
        yy = facts(c, (1268 + (0 if on else 18), yy, 604 - (0 if on else 18), 100), [(it[0], it[1], it[2] if on or i < st else (96, 106, 120))], 1.0 if al > 0.99 else al * 0.2, t0=0.0, size=30 if on else 26) + 0
@F.shot(29, 'W', flags=(SCH,))
def s29(c, t, u, d):
    steps(c, (120, 300, 1680, 560), [('FILTRUL', 'și alimentarea', GREEN), ('TESTUL DE RETUR', 'la injectoare', GREEN), ('REGULATORUL ȘI SENZORUL', '', AMBER), ('POMPA DE ÎNALTĂ PRESIUNE', 'cea mai scumpă piesă', RED)], u, t0=0.05, dt=0.12)
    note(c, 'DACĂ NU EA ESTE CAUZA, O SCHIMBI DEGEABA', 960, 925, fa(u, 0.62, 0.72), RED, 46)

# ------------------------------------------------------------------ 8 · ce poti face tu
@F.shot(30, flags=(SCH,))
def s30(c, t, u, d):
    k = ease(seg(u, 0.30, 0.80)); inf = RZ['F']
    with clip(c, ST_S): V = filt(c, ST_S, t, level=14.0 + 114.0 * k, flow=0.3 + 0.7 * k)
    lab(c, V.M(inf['fx'] - 30, 80), 'FILTRU NOU', -60, -260, fa(u, 0.06, 0.14), GREEN); lab(c, V.M(inf['fx'] + 30, 14 + 114 * k), 'AMORSARE: FILTRUL SE UMPLE', 70, 70, fa(u, 0.32, 0.4), LP)
    side(c, t, u, [('FILTRUL DE MOTORINĂ, SCHIMBAT LA TIMP', '', GREEN), ('AMORSAREA SISTEMULUI DUPĂ SCHIMB', 'motorul nu se pornește pe uscat', GREEN)], hl=(2,), icon='ok', size=25)
TBX = (-300.0, 345.0, -20.0, 320.0)
@F.shot(31, flags=(SIM,))
def s31(c, t, u, d):
    k = fa(u, 0.20, 0.60); tk = RZ['T']['tank']
    with clip(c, ST_S):
        V = tank(c, ST_S, t, 'T', level=34.0, box=TBX, flow=0.5)
        p0 = V.M(tk[0] + 6, tk[3] - 4); p1 = V.M(tk[1] - 6, 40); dots(c, (p0[0], p0[1], p1[0] - p0[0], p1[1] - p0[1]), t, n=int(120 * k), color=WAT, r=4.0, seed=3, drift=(0, 14), a=0.85)
        V.mask(c, 'rez_T_fuel', WAT, 0.85 * k, zmax=5.0 + 9.0 * k)
    lab(c, V.M(120, 150), 'CONDENS PE PEREȚI', 60, -200, fa(u, 0.22, 0.3), WAT); lab(c, V.M(200, 9), 'APĂ PE FUND', 40, 110, fa(u, 0.45, 0.53), WAT); lab(c, V.M(-240, 34), 'REZERVOR APROAPE GOL', 20, -200, fa(u, 0.06, 0.14), RED)
    side(c, t, u, [('IARNA, NU CU REZERVORUL PE ROȘU', '', RED), ('APA AJUNGE ÎN POMPĂ', 'și în injectoare', WAT)], hl=(1,), icon='x', size=25)
@F.shot(32, 'W', flags=(ILU,))
def s32(c, t, u, d):
    a = fa(u, 0.03, 0.1); r = (140, 300, 1000, 540); sch.panel(c, (60, 225, 1160, 700), a); axes(c, r, 'LUNI', 'TIMPUL DE PORNIRE', a); V_ = [0.12, 0.13, 0.16, 0.21, 0.30, 0.44, 0.66, 0.95]
    for i, v in enumerate(V_):
        al = a * fa(u, 0.08 + 0.07 * i, 0.14 + 0.07 * i); bw = 1000 / len(V_) - 26; colr = GREEN if i < 2 else (AMBER if i < 5 else RED)
        rrect(c, r[0] + 16 + i * (bw + 26), r[1] + r[3] - v * r[3] * al, bw, v * r[3] * al, 8, colr, al)
    note(c, 'MAȘINA NU MAI PORNEȘTE', 1010, 330, fa(u, 0.66, 0.74), RED, 34, 'r')
    facts(c, (1268, 240, 604, 600), [('PORNIREA CARE SE LUNGEȘTE', 'este primul semn', AMBER), ('APARE CU LUNI ÎNAINTE', 'ca mașina să te lase', RED)], u, t0=0.15, dt=0.35, size=30)

# ------------------------------------------------------------------ 9 · ce facem noi
@F.shot(33, flags=(SCH, ILU))
def s33(c, t, u, d):
    with clip(c, ST_S):
        a = fa(u, 0.02, 0.08); rrect(c, 180, 170, 560, 110, 14, (40, 46, 56), a); rrect(c, 180, 170, 560, 110, 14, (120, 128, 140), a, 3); text(c, 'STAND DE PROBĂ', 460, 240, 'anton', 44, YEL, a, 'c', shadow=False)
        for xx in (230, 660): rrect(c, xx, 280, 30, 560, 6, (40, 46, 56), a)
        rrect(c, 180, 840, 560, 40, 10, (40, 46, 56), a)
        V = pview((250, 285, 420, 560), 'cri_full_ext', (0.5, 0.345, 0.60)); V.draw(c, plate('cri_full_ext'), a)
        tip = V.P(0.5, 0.612); stream(c, [tip, (tip[0], tip[1] + 60)], t, n=6, speed=200, color=HP, w=3, jit=5, a=a * (0.5 + 0.5 * math.sin(t * 9) ** 2), seed=1, sm=False, tail=18)
        tubes(c, (800, 330, 330, 470), [0.52 + 0.02 * math.sin(t), 0.20], t, a * fa(u, 0.2, 0.3), labels=['INJECTAT', 'RETUR'])
    bars(c, (1230, 352, 650, 330), [('PRESIUNEA DE PROBĂ', 0.86 * fa(u, 0.15, 0.3), GREEN, 'CA LA PRODUCĂTOR'), ('CANTITATEA INJECTATĂ', 0.6 * fa(u, 0.3, 0.45), GREEN, 'MĂSURATĂ'), ('RETURUL', 0.25 * fa(u, 0.45, 0.6), GREEN, 'MĂSURAT')], fa(u, 0.1, 0.18), size=22)
    side(c, t, u, [('POMPELE ȘI INJECTOARELE', 'se verifică pe standuri de probă', GREEN)], hl=(3, 6), r=(1230, 596 + 100, 0, 0), ok=(3, 6)) if False else mini(c, t, (3, 6), ok=(3, 6))
@F.shot(34, 'W', flags=(SCH, SIM))
def s34(c, t, u, d):
    k = fa(u, 0.50, 0.66); circuit(c, (60, 225, 1180, 700), t, big=True, names=True, specks=1.4 * (1 - k), ok=(1, 2, 3, 4, 5, 6) if k > 0.5 else (), hl=(1, 2, 3, 4, 5, 6) if k > 0.5 else ())
    note(c, 'PILITURA AJUNGE PESTE TOT', 650, 300, fa(u, 0.08, 0.16) * (1 - k), RED, 40)
    facts(c, (1268, 240, 604, 600), [('NU SCHIMBĂM O SINGURĂ PIESĂ', '', RED), ('CURĂȚĂM REZERVORUL ȘI CONDUCTELE', '', GREEN), ('VERIFICĂM TOT SISTEMUL', 'altfel pilitura strică și piesele noi', GREEN)], u, t0=0.10, dt=0.24, size=28, icon='ok')
@F.shot(35, 'F', title='')
def s35(c, t, u, d):
    k = fa(t, 0.0, 0.5) * (1 - fa(t, F.dur[-1] * 0.50, F.dur[-1] * 0.50 + 0.6))
    for i, s in enumerate(['DIAGNOSTICĂM TOT', 'de la piesa care dă simptomul', 'până la rezolvarea întregii probleme,', 'de la cap la coadă']):
        text(c, s, 960, 400 + i * 78 + (30 if i else 0), 'anton', 96 if i == 0 else 54, YEL if i == 0 else WHITE, k, 'c')
    end_card2(c, (t - F.dur[-1] * 0.50 - 0.4) / 3.0)


if __name__ == '__main__': F.main()
