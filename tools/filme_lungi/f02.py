# -*- coding: utf-8 -*-
"""Filmul 2: „Turbina are joc și «dă ulei». E stricată? Ce e normal și ce nu” (33 de rânduri).
Previzualizare landscape, voce de test. Planșe 3D: turbina (exterior, miez întreg și în secțiune), motorul. Lagărul în secțiune transversală,
traseul aerului, undele de zgomot și toate defectele sunt DESENE SCHEMATICE / STĂRI SIMULATE, cu mișcări mărite."""
from flk import *
import f03 as B
import f04 as B4
import f06 as B6
import f01 as B1
from f03 import lab, side, rowtiles
from aer import *
from f01 import tiles, right, RB, R1, R2, TS, TW, CW, TWH, BRG

F = Film(2)
OIL = (230, 170, 50); BRZ = (190, 140, 70); CV_ = (0.525, 0.475, 0.42); SEG1 = (0.415, 0.485); SEG2 = (0.61, 0.485); RET = (0.52, 0.58); INL = (0.33, 0.42)


def core(c, zoom=(1.0, 1.15), focus=None, shake=0.0, whole=0.0): return clip(c, ST_S, zoom=zoom, focus=focus, shake=shake)
def lagar(c, cx, cy, R, t, oil=1.0, drop=0.0, a=1.0, spin=1.0, wear=0.0):
    """lagărul în secțiune transversală (DESEN SCHEMATIC, JOCURI MĂRITE): carcasă, bucșă de bronz, ax."""
    c.drawCircle(cx, cy, R, paint((70, 78, 90), a)); c.drawCircle(cx, cy, R * 0.78, paint(BRZ, a)); c.drawCircle(cx, cy, R * 0.60, paint((14, 17, 23), a))
    if oil > 0: c.drawCircle(cx, cy, R * 0.60, paint(OIL, 0.85 * a * oil)); c.drawCircle(cx, cy, R * 0.86, paint(OIL, 0.8 * a * oil, R * 0.04))
    sx, sy = cx, cy + drop * R * 0.10; r = R * (0.50 - 0.02 * wear); c.drawCircle(sx, sy, r, paint((200, 206, 216), a)); c.drawCircle(sx, sy, r, paint((120, 128, 140), a, 4))
    for i in range(3): an = t * 6 * spin + i * 2.1; c.drawLine(sx, sy, sx + r * 0.8 * math.cos(an), sy + r * 0.8 * math.sin(an), paint((150, 158, 170), a, 5))
    return (sx, sy)
def darrow(c, p0, p1, colr=YEL, a=1.0, w=7.0, h=18.0):
    c.drawLine(*p0, *p1, paint(colr, a, w)); dx, dy = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx, dy) or 1.0; ux, uy = dx / L, dy / L
    for p, sg in ((p0, 1), (p1, -1)):
        for k in (-1, 1): c.drawLine(p[0], p[1], p[0] + sg * ux * h - k * uy * h * 0.7, p[1] + sg * uy * h + k * ux * h * 0.7, paint(colr, a, w))
def wave(c, r, t, amp, freq, colr, a=1.0, rough=0.0):
    x, y, w, h = r; pa = skia.Path(); n = 160
    for i in range(n + 1):
        f = i / n; v = math.sin(f * freq * 6.28 + t * 9) * amp * (0.4 + 0.6 * math.sin(f * 3.14)) + rough * amp * math.sin(f * 97 + t * 23) * 0.5; p = (x + f * w, y + h / 2 - v * h / 2)
        pa.moveTo(*p) if i == 0 else pa.lineTo(*p)
    c.drawPath(pa, paint(colr, a, 5))
def arrows(c, V, t, air=1.0, gas=1.0, a=1.0):
    p = V.P(*SEG1); q = V.P(*SEG2)
    if air > 0: stream(c, [(p[0] - 230, p[1] - 30), (p[0] - 20, p[1] - 30)], t, n=int(10 * air) + 1, speed=160, color=AIR, w=7, jit=10, a=a, seed=1, sm=False)
    if gas > 0: stream(c, [(q[0] + 230, q[1] - 30), (q[0] + 20, q[1] - 30)], t, n=int(10 * gas) + 1, speed=160, color=GASC, w=7, jit=10, a=a, seed=2, sm=False)
def oilin(c, V, t, lvl=0.0, a=1.0):
    b = V.P(*BRG); stream(c, [(b[0] - 20, b[1] - 190), (b[0] - 20, b[1] - 40)], t, n=6, speed=120, color=OIL, w=6, jit=3, a=a, seed=5, sm=False)
    stream(c, [(b[0] - 20, b[1] + 50), (b[0] - 20, b[1] + 230)], t, n=int(6 * (1 - lvl)) + 1, speed=110 * (1 - 0.8 * lvl), color=OIL, w=7, jit=3, a=a, seed=6, sm=False)


# ---- 0
@F.shot(1, flags=(SIM,))
def s1(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.3), focus=(420, 500)):
        V = tb(c, ST_S, 'ext'); p = V.P(*INL); ring(c, p, 90, t, fa(u, 0.1, 0.18)); dots(c, (p[0] - 50, p[1] + 10, 100, 50), 0.0, n=int(60 * fa(u, 0.4, 0.6)), color=OIL, r=5, seed=2, tw=False, a=0.9)
        dy = 8 * math.sin(t * 9) * fa(u, 0.1, 0.3); c.drawLine(p[0] - 40, p[1] + dy, p[0] + 40, p[1] + dy, paint(WHITE, fa(u, 0.1, 0.2), 8))
    lab(c, p, 'AXUL SE MIȘCĂ', 230, -110, fa(u, 0.15, 0.23)); lab(c, (p[0], p[1] + 40), 'ULEI', -40, 190, fa(u, 0.45, 0.53), OIL)
    side(c, t, u, [('„ARE JOC”', '', YEL), ('„DĂ ULEI”', '', OIL), ('VERDICTUL: TURBINA ESTE DUSĂ', '', RED)], r=RB, size=32)
@F.shot(2, 'W')
def s2(c, t, u, d):
    for i, (s, colr) in enumerate((('TURBINĂ NOUĂ, DIN CUTIE', GREEN), ('TURBINĂ RULATĂ', AMBER))):
        al = fa(u, 0.05 + 0.2 * i, 0.13 + 0.2 * i); r = (60 + i * 600, 235, 570, 640); sch.panel(c, r, al)
        with clip(c, (r[0] + 12, r[1] + 12, r[2] - 24, r[3] - 110), False):
            V = tb(c, (r[0] + 12, r[1] + 12, r[2] - 24, r[3] - 110), 'ext', a=al); p = V.P(*INL); dy = 5 * math.sin(t * 9 + i); c.drawLine(p[0] - 26, p[1] + dy, p[0] + 26, p[1] + dy, paint(WHITE, al, 6)); ring(c, p, 50, t, al)
        text(c, s, r[0] + r[2] / 2, r[1] + r[3] - 40, 'anton', 36, colr, al, 'c', shadow=False)
    right(c, u, [('ȘI CEA NOUĂ ARE JOC', '', YEL), ('PUȚIN ULEI PE ADMISIE', 'are aproape orice diesel', OIL)], dt=0.4, size=32)
@F.shot(3)
def s3(c, t, u, d):
    k = fa(u, 0.2, 0.45)
    with core(c): tb(c, ST_S, 'corew', v=CV_, a=1 - k); tb(c, ST_S, 'core', v=CV_, a=k)
    side(c, t, u, [('DE UNDE VINE JOCUL', '', YEL), ('DE UNDE VINE ULEIUL', '', OIL), ('SEMNELE ADEVĂRATE', 'ale unei turbine stricate', RED)], r=RB, size=30)

# ---- 1
@F.shot(4, flags=(SCH,))
def s4(c, t, u, d):
    with core(c, zoom=(1.0, 1.5), focus=(640, 500)): V = tb(c, ST_S, 'core', v=CV_); b = V.P(*BRG); ring(c, b, 110, t, fa(u, 0.2, 0.28))
    lab(c, b, 'LAGĂR DE BRONZ', -40, -250, fa(u, 0.25, 0.33), BRZ)
    a = fa(u, 0.45, 0.55); sch.panel(c, (1330, 352, 450, 420), a); lagar(c, 1555, 550, 160, t, oil=0.0, a=a, spin=0.0); text(c, 'SPAȚIU LĂSAT ANUME, PENTRU ULEI', 1555, 820, 'anton', 32, YEL, a, 'c'); text(c, 'spațiul este mărit în desen', 1555, 866, 'sb', 22, SOFT, a, 'c')
@F.shot(5, flags=(SCH, ILU))
def s5(c, t, u, d):
    with clip(c, ST_S): p = lagar(c, 615, 530, 340, t, oil=fa(u, 0.1, 0.4), spin=3.0)
    lab(c, (615 + 245, 530), 'PELICULA DE ULEI', 120, -200, fa(u, 0.3, 0.38), OIL); lab(c, (615, 530), 'AXUL', 300, 220, fa(u, 0.5, 0.58))
    side(c, t, u, [('MOTOR PORNIT', 'uleiul sub presiune umple spațiul', OIL), ('AXUL PLUTEȘTE PE PELICULĂ', 'fără să atingă metalul', GREEN)], r=RB, size=29, icon='ok')
@F.shot(6, flags=(SCH, ILU))
def s6(c, t, u, d):
    k = fa(u, 0.1, 0.35)
    with clip(c, ST_S): p = lagar(c, 615, 530, 340, t, oil=1 - k, drop=k * (0.4 + 0.6 * math.sin(t * 4)), spin=0.0)
    darrow(c, (1040, 450), (1040, 610), YEL, fa(u, 0.4, 0.5))
    side(c, t, u, [('MOTOR OPRIT', 'uleiul s-a scurs', SOFT), ('JOC RADIAL', 'în sus și în jos', YEL), ('ESTE NORMAL', '', GREEN)], r=RB, size=30, icon='ok'); text(c, 'MIȘCĂRI MĂRITE', 615, 925, 'b', 22, SOFT, 0.9, 'c')
@F.shot(7)
def s7(c, t, u, d):
    with core(c, zoom=(1.0, 1.3), focus=(300, 400)): V = tb(c, ST_S, 'core', v=CV_); p = V.P(0.388, 0.408); ring(c, p, 70, t, fa(u, 0.15, 0.23), RED)
    lab(c, p, 'VÂRFUL PALETEI ȘI CARCASA', 240, -120, fa(u, 0.2, 0.28), RED)
    side(c, t, u, [('LIMITA ESTE SIMPLĂ', '', YEL), ('PALETELE NU AU VOIE SĂ ATINGĂ CARCASA', '', RED)], r=RB, size=30)
@F.shot(8, flags=(SCH,))
def s8(c, t, u, d):
    with clip(c, ST_S, zoom=(1.1, 1.3), focus=(420, 500)):
        V = tb(c, ST_S, 'ext'); p = V.P(*INL); k = fa(u, 0.15, 0.3); c.drawLine(p[0] - 70, p[1], p[0] + 70 * k, p[1], paint(YEL, k, 8))
        for i in range(8): an = t * 2.5 + i * 0.785; c.drawCircle(p[0] + 100 * math.cos(an), p[1] + 100 * math.sin(an), 7, paint(YEL, fa(u, 0.4, 0.5) * (0.3 + 0.7 * i / 8)))
    side(c, t, u, [('MOTOR OPRIT ȘI RECE', '', SOFT), ('ÎMPINGI AXUL ÎNTR-O PARTE ȘI ÎL ROTEȘTI', '', YEL), ('PALETELE NU ATING, CARCASA FĂRĂ URME', 'jocul radial este în regulă', GREEN)], r=RB, size=27, icon='ok')
@F.shot(9, flags=(SIM,))
def s9(c, t, u, d):
    dx = 7 * math.sin(t * 5) * fa(u, 0.1, 0.3)
    with core(c, zoom=(1.1, 1.3), focus=(600, 500)):
        c.save(); c.translate(dx, 0); V = tb(c, ST_S, 'core', v=CV_); c.restore(); p = V.P(0.44, 0.485); ring(c, p, 80, t, fa(u, 0.35, 0.43), RED)
    lab(c, p, 'LAGĂRUL AXIAL', -80, -250, fa(u, 0.37, 0.45), RED); darrow(c, (515, 860), (715, 860), YEL, fa(u, 0.1, 0.2))
    side(c, t, u, [('JOCUL ÎNAINTE ȘI ÎNAPOI', 'de-a lungul axului', YEL), ('CÂTEVA SUTIMI DE MILIMETRU', '', WHITE), ('ÎL SIMȚI CLAR ÎN MÂNĂ?', 'lagărul axial este uzat', RED)], r=RB, size=28); text(c, 'MIȘCĂRI MĂRITE', 615, 925, 'b', 22, SOFT, 0.9, 'c')
@F.shot(10, 'W', flags=(SCH,))
def s10(c, t, u, d): tiles(c, u, [('ULEIUL MURDAR', '', RED, '1'), ('LIPSA ULEIULUI', '', RED, '2'), ('CONTRAPRESIUNEA MARE', 'de pe evacuare', RED, '3')])

# ---- 2
@F.shot(11)
def s11(c, t, u, d):
    with core(c, zoom=(1.1, 1.35), focus=(620, 500)):
        V = tb(c, ST_S, 'core', v=CV_)
        for i, p in enumerate((SEG1, SEG2)): ring(c, V.P(*p), 60, t, fa(u, 0.3 + 0.15 * i, 0.38 + 0.15 * i))
    lab(c, V.P(*SEG1), 'SEGMENT DE METAL', -120, -240, fa(u, 0.32, 0.4)); lab(c, V.P(*SEG2), 'SEGMENT DE METAL', 60, 230, fa(u, 0.47, 0.55))
    side(c, t, u, [('FĂRĂ SIMERINGURI DE CAUCIUC', '', RED), ('UN SEGMENT LA FIECARE CAPĂT', 'ca un segment de piston în miniatură', YEL)], r=RB, size=28)
@F.shot(12, flags=(SIM,))
def s12(c, t, u, d):
    with core(c): V = tb(c, ST_S, 'core', v=CV_); arrows(c, V, t, a=fa(u, 0.2, 0.3)); oilin(c, V, t, a=fa(u, 0.05, 0.15))
    lab(c, (V.P(*SEG1)[0] - 200, V.P(*SEG1)[1] - 30), 'PRESIUNEA AERULUI', -10, -200, fa(u, 0.25, 0.33), AIR); lab(c, (V.P(*SEG2)[0] + 200, V.P(*SEG2)[1] - 30), 'PRESIUNEA GAZELOR', -80, 250, fa(u, 0.4, 0.48), GASC)
    side(c, t, u, [('SEGMENTUL NU ETANȘEAZĂ SINGUR', '', YEL), ('PRESIUNEA ȚINE ULEIUL ÎNĂUNTRU', '', GREEN)], r=RB, size=28)
@F.shot(13, flags=(SIM,))
def s13(c, t, u, d):
    k = fa(u, 0.15, 0.5)
    with core(c):
        V = tb(c, ST_S, 'core', v=CV_); arrows(c, V, t, air=1 - k, gas=1 - 0.5 * k); oilin(c, V, t, lvl=k); p = V.P(*SEG1); b = V.P(*BRG)
        stream(c, [(b[0] - 60, b[1]), p, (p[0] - 150, p[1] - 20), (p[0] - 260, p[1] - 120)], t, n=int(10 * k), speed=70, color=OIL, w=7, jit=6, seed=8, sm=True); ring(c, p, 70, t, k, RED)
    lab(c, p, 'ULEIUL TRECE DE SEGMENT', -120, -240, fa(u, 0.4, 0.48), RED)
    side(c, t, u, [('ECHILIBRUL SE STRICĂ', '', RED), ('DE CELE MAI MULTE ORI', 'din afara turbinei', YEL)], r=RB, size=30)
@F.shot(14, flags=(SIM,))
def s14(c, t, u, d):
    k = fa(u, 0.3, 0.8)
    with core(c, zoom=(1.0, 1.25), focus=(640, 620)):
        V = tb(c, ST_S, 'core', v=CV_); oilin(c, V, t, lvl=k); r_ = V.P(*RET); b = V.P(*BRG); cross(c, (r_[0] - 20, r_[1] + 130), 30, fa(u, 0.25, 0.33), RED, 10)
        rrect(c, b[0] - 130, b[1] + 60 - 90 * k, 240, 90 * k + 4, 8, OIL, 0.75); ring(c, (r_[0] - 20, r_[1] + 130), 80, t, fa(u, 0.25, 0.33), RED)
    lab(c, (r_[0] - 20, r_[1] + 130), 'RETURUL: STRÂMTAT, ÎNDOIT SAU COCSAT', 200, 40, fa(u, 0.3, 0.38), RED)
    side(c, t, u, [('1 · RETURUL ÎNFUNDAT', '', RED), ('ULEIUL PLEACĂ PRIN CĂDERE', 'pe o țeavă groasă, spre baie', OIL), ('SE ADUNĂ ÎN CARCASĂ', 'și dă pe dinafară', RED)], r=RB, size=27)
@F.shot(15, flags=(SIM, ILU))
def s15(c, t, u, d):
    k = fa(u, 0.2, 0.7)
    with clip(c, ST_S): Q = B6.eng(c, t, 0.6); rg = B6.bath(c, Q, t, 0.62, 0.0); bubbles(c, (rg[0], rg[1] - 420, rg[2], 420), t, n=int(34 * k), a=0.9, seed=4, speed=90, color=(210, 200, 180))
    meter(c, R1, 'PRESIUNEA DIN CARTER', '%d' % (5 + 55 * k), 'mbar', 0.08 + 0.85 * k, RED if k > 0.5 else AMBER, fa(u, 0.1, 0.18))
    side(c, t, u, [('2 · PRESIUNEA DIN CARTER', '', RED), ('EPURATOR ÎNFUNDAT SAU GAZE PE LÂNGĂ SEGMENȚI', 'uleiul din turbină nu mai are unde să curgă', WHITE)], r=R2, size=25)
@F.shot(16, flags=(SCH, SIM))
def s16(c, t, u, d):
    k = fa(u, 0.15, 0.5)
    with clip(c, ST_S, zoom=(1.0, 1.35), focus=(330, 330)): P = traseu(c, TS, t, hl=(1,), bad=(1,), clog=k); p = P['com']; stream(c, [(p[0], p[1] + 60), (p[0] - 10, p[1] + 10), (p[0] + 40, p[1] - 6)], t, n=int(6 * k), speed=50, color=OIL, w=6, jit=4, seed=3)
    side(c, t, u, [('3 · FILTRUL DE AER ÎNFUNDAT', '', RED), ('DEPRESIUNE LA GURA COMPRESORULUI', '', AMBER), ('TRAGE ULEIUL PE LÂNGĂ SEGMENT', '', OIL)], r=RB, size=27)
@F.shot(17, flags=(SIM, ILU))
def s17(c, t, u, d):
    k = fa(u, 0.15, 0.6)
    with clip(c, ST_S): Q = B6.eng(c, t, 0.6); B6.bath(c, Q, t, 0.62, 0.3 * k)
    meter(c, R1, 'NIVELUL DIN BAIE', 'MAX' if k < 0.4 else 'PESTE', '' if k < 0.4 else 'MAX', (0.62 + 0.3 * k) / 1.0, GREEN if k < 0.4 else RED, fa(u, 0.05, 0.12), mark=0.62, mark_s='MAX')
    side(c, t, u, [('4 · ULEI PESTE MAXIM', '', RED), ('SAU ULEI NEPOTRIVIT', '', AMBER)], r=R2, size=30)
@F.shot(18, flags=(SIM,))
def s18(c, t, u, d):
    with clip(c, ST_S, zoom=(1.0, 1.25), focus=(420, 500)): V = tb(c, ST_S, 'ext'); p = V.P(*INL); dots(c, (p[0] - 50, p[1] + 10, 100, 50), 0.0, n=int(70 * fa(u, 0.3, 0.6)), color=OIL, r=5, seed=2, tw=False, a=0.9); ring(c, p, 90, t, fa(u, 0.3, 0.38), RED)
    side(c, t, u, [('POȚI SCHIMBA TURBINA DE CÂTE ORI VREI', '', AMBER), ('VA DA ULEI ȘI CEA NOUĂ', '', RED)], r=RB, size=30, icon='x')
@F.shot(19, 'W', flags=(SCH,))
def s19(c, t, u, d):
    P = traseu(c, TW, t); m = P['mot']; q = P['deb']; cm = P['com']; pts = [(m[0] - 100, m[1]), (m[0] - 230, m[1]), (q[0] + 90, m[1] - 40), (q[0] + 90, q[1])]
    for i in range(len(pts) - 1): c.drawLine(*pts[i], *pts[i + 1], paint(OIL, 0.25 * fa(u, 0.1, 0.2), 8))
    stream(c, pts + [cm], t, n=10, speed=110, color=OIL, w=4, jit=3, a=fa(u, 0.15, 0.25), seed=9, sm=False); note(c, 'GAZELE DIN CARTER, CU VAPORI DE ULEI', 420, 560, fa(u, 0.2, 0.3), OIL, 28)
    right(c, u, [('ULEI CARE NU VINE DIN TURBINĂ', '', OIL), ('TRAS ÎN ADMISIE ÎNAINTEA COMPRESORULUI', '', WHITE), ('O PELICULĂ SUBȚIRE ESTE NORMALĂ', 'pe furtunuri și în intercooler', GREEN)], dt=0.25, size=27)
@F.shot(20, flags=(SCH, SIM, ILU))
def s20(c, t, u, d):
    k = fa(u, 0.1, 0.5)
    with clip(c, ST_S, zoom=(1.3, 1.6), focus=(720, 330)): P = traseu(c, TS, t, hl=(2,), bad=(2,), speed=1 + 2 * fa(u, 0.6, 0.9)); p = P['ic']; rrect(c, p[0] - 88, p[1] + 38 - 30 * k, 176, 30 * k, 6, OIL, 0.9)
    B6.tach(c, 0.25 + 0.7 * fa(u, 0.6, 0.95), 'URCĂ SINGURĂ', fa(u, 0.5, 0.58)); alarm(c, ST_S, t, fa(u, 0.7, 0.9))
    side(c, t, u, [('ULEI ADUNAT ÎN INTERCOOLER', 'cauza trebuie găsită', RED), ('RISC DE AMBALARE', 'nu îl mai poți opri din cheie', RED)], r=(1230, 700, 650, 240), size=26)

# ---- 3
@F.shot(21, flags=(SCH,))
def s21(c, t, u, d):
    with core(c): tb(c, ST_S, 'core', v=CV_)
    a = fa(u, 0.1, 0.18); sch.panel(c, (1230, 352, 650, 260), a); wave(c, (1260, 372, 590, 220), t, 0.35 + 0.25 * fa(u, 0.3, 0.9), 6 + 8 * fa(u, 0.3, 0.9), GREEN, a)
    side(c, t, u, [('FLUIERAT FIN', 'urcă odată cu turația', GREEN), ('NORMAL', '', GREEN)], r=(1230, 640, 650, 300), size=30, icon='ok')
@F.shot(22, 'W', flags=(SCH, SIM))
def s22(c, t, u, d):
    traseu(c, TW, t, hl=(2, 6), bad=(2, 6), leak=fa(u, 0.2, 0.35), exleak=fa(u, 0.5, 0.65)); wave(c, (1280, 620, 580, 200), t, 0.8, 16, AMBER, fa(u, 0.1, 0.2), rough=0.6)
    right(c, u, [('ȘUIERAT PUTERNIC, DINTR-ODATĂ', '', AMBER), ('DE OBICEI O SCĂPARE', 'aer pe un furtun sau gaze la galerie', YEL)], dt=0.35, size=28)
@F.shot(23, flags=(SIM, SCH))
def s23(c, t, u, d):
    with core(c, shake=2.0):
        V = tb(c, ST_S, 'core', v=CV_)
        for i, p in enumerate((CW, BRG, TWH)): ring(c, V.P(*p), 90, t, fa(u, 0.35 + 0.12 * i, 0.43 + 0.12 * i), RED)
    a = fa(u, 0.05, 0.12); sch.panel(c, (1230, 352, 650, 260), a); wave(c, (1260, 372, 590, 220), t, 0.5 + 0.4 * fa(u, 0.1, 0.8), 9, RED, a, rough=1.2)
    side(c, t, u, [('SIRENĂ CARE CREȘTE · HURUIT METALIC', '', RED), ('ROȚI DEZECHILIBRATE · PALETE LOVITE · LAGĂRE UZATE', '', RED)], r=(1230, 640, 650, 300), size=25)
@F.shot(24, flags=(SIM,))
def s24(c, t, u, d):
    k = fa(u, 0.25, 0.6)
    with core(c, zoom=(1.1, 1.35), focus=(380, 500), shake=3.0 * k):
        V = tb(c, ST_S, 'core', v=CV_); p = V.P(*CW); dots(c, (p[0] - 380 * k, p[1] - 140, 380 * k + 40, 280), t * 2, n=int(46 * k), color=(210, 215, 225), r=7, seed=6, drift=(-160, 10), tw=False); ring(c, p, 120, t, k, RED)
    alarm(c, ST_S, t, k); lab(c, p, 'BUCĂȚILE PLEACĂ ÎN INTERCOOLER ȘI ÎN MOTOR', 60, -260, fa(u, 0.5, 0.58), RED)
    side(c, t, u, [('NU MAI AȘTEPTA', '', RED), ('O ROATĂ CARE ATINGE CARCASA SE RUPE', '', RED)], r=RB, size=30, icon='x')

# ---- 4
@F.shot(25, 'W', flags=(SCH,))
def s25(c, t, u, d): tiles(c, u, [('ROȚILE AU ATINS CARCASA', '', RED, '1'), ('JOCUL AXIAL SE SIMTE ÎN MÂNĂ', '', RED, '2'), ('PALETE LOVITE SAU ROASE', '', RED, '3'), ('AXUL NU SE MAI ÎNVÂRTE LIBER', '', RED, '4')], dt=0.2)
@F.shot(26, 'W', flags=(SCH,))
def s26(c, t, u, d):
    tiles(c, u, [('FUM ALBASTRU', '', AMBER, '?'), ('LIPSĂ DE PUTERE', '', AMBER, '?'), ('ULEI PE FURTUNURI', '', AMBER, '?')], h=420, dt=0.15); text(c, 'SEMNE, NU VERDICT: NU SPUN, SINGURE, CĂ ESTE TURBINA', 960, 800, 'anton', 44, YEL, fa(u, 0.55, 0.65), 'c')
@F.shot(27, 'W', flags=(SCH,))
def s27(c, t, u, d):
    a = fa(u, 0.05, 0.13); c.drawCircle(480, 560, 250, paint(RED, a)); rrect(c, 300, 520, 360, 80, 12, WHITE, a)
    facts(c, (900, 320, 900, 500), [('NU MERGE MAI DEPARTE', '', RED), ('CU O TURBINĂ CARE URLĂ', '', RED), ('CU ULEI CARE SE ADUNĂ ÎN INTERCOOLER', '', RED)], u, t0=0.15, dt=0.25, size=36, icon='x')

# ---- 5
@F.shot(28, 'W')
def s28(c, t, u, d):
    T = (('corew', 'MIEZUL', CV_), ('core', 'ÎN SECȚIUNE', CV_), ('act', 'ACTUATORUL', None), ('ext', 'CARCASELE', None))
    for i, r in enumerate(rowtiles(4, 260, 520)):
        al = fa(u, 0.05 + 0.15 * i, 0.13 + 0.15 * i); x, y, w, h = r
        if al <= 0: continue
        sch.panel(c, r, al); rr = (x + 10, y + 10, w - 20, h - 100)
        with clip(c, rr, False): tb(c, rr, T[i][0], v=T[i][2], a=al)
        text(c, T[i][1], x + w / 2, y + h - 36, 'anton', 36, YEL, al, 'c', shadow=False)
    text(c, 'SE DESFACE PIESĂ CU PIESĂ ȘI SE MĂSOARĂ', 960, 860, 'anton', 44, WHITE, fa(u, 0.6, 0.7), 'c')
@F.shot(29, flags=(SIM,))
def s29(c, t, u, d):
    with core(c, zoom=(1.1, 1.3)):
        V = tb(c, ST_S, 'core', v=CV_)
        for i, p in enumerate((BRG, (0.44, 0.485), CW, TWH)): ring(c, V.P(*p), 70, t, fa(u, 0.1 + 0.1 * i, 0.18 + 0.1 * i))
    side(c, t, u, [('URMELE DE PE LAGĂRE, AX ȘI ROȚI', 'arată ce a stricat-o', YEL), ('ULEIUL', '', AMBER), ('UN CORP STRĂIN', '', AMBER), ('TEMPERATURA', '', AMBER)], r=(1230, 340, 650, 600), size=27)
@F.shot(30, 'W', flags=(SCH,))
def s30(c, t, u, d):
    traseu(c, TW, t, hl=(1,) if u > 0.75 else (9,), ok=(1,) if u > 0.9 else ())
    right(c, u, [('TURBINA ESTE BUNĂ ȘI DOAR DĂ ULEI?', 'căutăm cauza pe mașină', YEL), ('RETURUL', '', GREEN), ('PRESIUNEA DIN CARTER · EPURATORUL', '', GREEN), ('FILTRUL DE AER', '', GREEN)], dt=0.2, size=27, icon='ok')
@F.shot(31, flags=(SCH, ILU))
def s31(c, t, u, d):
    with core(c):
        V = tb(c, ST_S, 'core', v=CV_)
        for i, p in enumerate((CW, BRG, TWH)): ring(c, V.P(*p), 80, t, fa(u, 0.15 + 0.1 * i, 0.23 + 0.1 * i), GREEN)
    side(c, t, u, [('RECONDIȚIONATĂ CU PIESE NOI', '', GREEN), ('ECHILIBRATĂ', '', GREEN), ('REGLATĂ PE BANC', '', GREEN)], r=RB, size=32, icon='ok')
@F.shot(32, 'W', flags=(SCH,))
def s32(c, t, u, d):
    B4.flow(c, (260, 330, 1400, 300), [('CAUZA', AMBER), ('TURBINA STRICATĂ A DOUA OARĂ', RED)], u, t0=0.05, dt=0.2); k = fa(u, 0.5, 0.6); cross(c, (960, 480), 70, k, GREEN, 20)
    text(c, 'REZOLVĂM ȘI CAUZA', 960, 780, 'anton', 64, GREEN, k, 'c')
@F.shot(33, 'F', title='')
def s33(c, t, u, d):
    k = fa(t, 0.0, 0.5) * (1 - fa(t, F.dur[-1] * 0.50, F.dur[-1] * 0.50 + 0.6))
    for i, s in enumerate(['DIAGNOSTICĂM TOT', 'de la piesa care dă simptomul', 'până la rezolvarea întregii probleme,', 'de la cap la coadă']):
        text(c, s, 960, 400 + i * 78 + (30 if i else 0), 'anton', 96 if i == 0 else 54, YEL if i == 0 else WHITE, k, 'c')
    end_card2(c, (t - F.dur[-1] * 0.50 - 0.4) / 3.0)


if __name__ == '__main__': F.main()
