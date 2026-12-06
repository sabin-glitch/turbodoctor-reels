# -*- coding: utf-8 -*-
"""Motorul de montaj comun al filmelor lungi explicative (1920x1080; SCALE=2 pentru 4K). Porneste de la trusa filmului VNT (tools/film_vnt: eng, eng2, sch, sch2).
Un film = scripturi/fNN.md (textul) + vo/fNN (vocea) + fNN.py (cadrele, cate o functie pe rand, cu @F.shot(n, mod)).
Moduri de cadru: 'S' = scena in stanga + coloana cu titlul si panoul in dreapta; 'W' = scena lata sub titlu; 'F' = tot ecranul.
  python3 fNN.py still <rand> <u> <out.png> | seg <a> <b> <out.mp4> | audio <out.wav> | info"""
import os, sys, json, math, subprocess, re, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'film_vnt'))
os.environ.setdefault('PLATES', '/home/claude/fl/pl')
os.environ.setdefault('IMGCACHE', '110')
import numpy as np, skia
from eng2 import *
import sch
from sch2 import *
import sc
HERE = sc.HERE                                 # eng2 aduce HERE-ul trusei VNT; aici este dosarul filmelor lungi

LP = (70, 160, 255); HP = (255, 138, 36); RET = (110, 215, 235); WAT = (150, 235, 255); INK = (10, 13, 18); SOFT = (176, 186, 198); LINE = (70, 82, 98)
SIM = 'STARE SIMULATĂ'; SCH = 'DESEN SCHEMATIC'; ILU = 'VALORI ILUSTRATIVE'


NOW = dict(t=0.0, tc=0.0, d=1.0, u=0.0, off=0.0, lead=0.0, dur=1.0, say='')   # randul curent (pus de Film.content)
CAM = None; SPOTS = []; SPOT_ON = True
FX = os.environ.get('FX', '1') != '0'          # FX=0: fara efectele v2 (camera, stralucire, reflector, sincronizare cu vocea)


class clip:
    """scena decupata, cu camera ei: zoom lent (zoom = de la, pana la, pe durata randului) in jurul punctului focus; shake = tremur, in pixeli.
    Inelele (ring) desenate inauntru aprind un reflector: restul scenei se intuneca."""
    def __init__(s, c, rect, frame=True, zoom=(1.0, 1.07), focus=None, shake=0.0): s.c = c; s.r = rect; s.f = frame; s.zoom = zoom; s.focus = focus; s.shake = shake
    def __enter__(s):
        global CAM
        if s.f: stage_frame(s.c, s.r)
        s.c.save(); s.c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(*s.r), 18, 18), True)
        x, y, w, h = s.r; n = NOW; k = clamp(n['t'] / max(0.1, n['d'])); z = s.zoom[0] + (s.zoom[1] - s.zoom[0]) * k if FX else 1.0
        fx, fy = s.focus or (x + w / 2, y + h / 2); jx = jy = 0.0
        if s.shake and FX: jx = s.shake * (math.sin(n['t'] * 61.0) + 0.5 * math.sin(n['t'] * 97.0)); jy = s.shake * (math.cos(n['t'] * 71.0) + 0.5 * math.sin(n['t'] * 113.0))
        s.c.translate(fx + jx, fy + jy); s.c.scale(z, z); s.c.translate(-fx, -fy); CAM = (fx, fy, z, jx, jy); del SPOTS[:]
        return s
    def __exit__(s, *a):
        if SPOTS and FX:
            al = max(q[2] for q in SPOTS); x, y, w, h = s.r; b = skia.Rect.MakeXYWH(x - 80, y - 80, w + 160, h + 160)
            s.c.saveLayer(b, None); s.c.drawRect(b, paint((3, 5, 9), 0.50 * al))
            for p, r, a_ in SPOTS:
                sh = skia.GradientShader.MakeRadial(skia.Point(float(p[0]), float(p[1])), float(r), [0xFF000000, 0xFF000000, 0x00000000], [0.0, 0.5, 1.0])
                s.c.drawCircle(float(p[0]), float(p[1]), float(r), skia.Paint(AntiAlias=True, Shader=sh, BlendMode=skia.BlendMode.kDstOut))
            s.c.restore()
        del SPOTS[:]; s.c.restore()


# ------------------------------------------------------------------ plansele ortografice (lucreaza in milimetri)
class PV(View2):
    """plansa cu camera ortografica: inf = dict(cx, cz, w, res). M(X, Z) = punctul de ecran al cotei (X, Z) in mm."""
    def __init__(s, rect, name, inf, box=None, v=None):
        im = plate(name); s.im = im; s.inf = inf; s.hmm = inf['w'] * inf['res'][1] / inf['res'][0]
        if box is not None:
            X0, X1, Z0, Z1 = box; zh = max(Z1 - Z0, (X1 - X0) * rect[3] / rect[2]) / s.hmm
            v = (0.5 + ((X0 + X1) / 2 - inf['cx']) / inf['w'], 0.5 - ((Z0 + Z1) / 2 - inf['cz']) / s.hmm, zh)
        View2.__init__(s, rect, im.width(), im.height(), v or (0.5, 0.5, 1.0))
    def M(s, X, Z): return s.P(0.5 + (X - s.inf['cx']) / s.inf['w'], 0.5 - (Z - s.inf['cz']) / s.hmm)
    def ML(s, pts): return [s.M(p[0], p[-1]) for p in pts]
    @property
    def ppm(s): return s.pw * s.k / s.inf['w']
    def show(s, c, a=1.0): s.draw(c, s.im, a)
    def mask(s, c, name, color, a=1.0, zmax=None, zmin=None):
        """masca de lichid colorata; zmax / zmin (mm) taie nivelul."""
        if a <= 0: return
        c.save()
        if zmax is not None or zmin is not None:
            x, y, w, h = s.rect; y0 = s.M(0, zmax)[1] if zmax is not None else y; y1 = s.M(0, zmin)[1] if zmin is not None else y + h
            c.clipRect(skia.Rect.MakeLTRB(x, y0, x + w, y1))
        s.draw(c, plate(name), a, tint=color); c.restore()


def vbox(rect, pw, ph, box):
    """vederea (cx, cy, zh) in care incape dreptunghiul normalizat box = (x0, y0, x1, y1) al plansei."""
    x0, y0, x1, y1 = box; return ((x0 + x1) / 2, (y0 + y1) / 2, max(y1 - y0, (x1 - x0) * pw / ph * rect[3] / rect[2]))


def loop(c, rect, key, t, src, n=72, fps=30.0, a=1.0, speed=1.0):
    """bucla motorului (cadre RGBA 1080x1920 din blender_motor4): zona src = (x, y, w, h) incape intreaga in rect. Intoarce functia punct-sursa -> ecran."""
    i = int(t * fps * speed) % n + 1; im = img(os.path.join(os.environ['PLATES'], 'loops', key, '%03d.png' % i))
    x, y, w, h = rect; sx, sy, sw, sh = src; k = min(w / sw, h / sh); ox = x + w / 2 - (sx + sw / 2) * k; oy = y + h / 2 - (sy + sh / 2) * k
    p = skia.Paint(AntiAlias=True); p.setAlphaf(clamp(a))
    c.drawImageRect(im, skia.Rect.MakeWH(1080, 1920), skia.Rect.MakeXYWH(ox, oy, 1080 * k, 1920 * k), SAMP, p)
    return lambda px, py: (ox + px * k, oy + py * k)


# ------------------------------------------------------------------ efecte desenate peste planse
def dots(c, region, t, n=40, color=(210, 200, 170), r=2.6, seed=0, drift=(0.0, 0.0), a=1.0, tw=True):
    """puncte (pilitura, parafina, picaturi): region = (x, y, w, h) pe ecran; drift = px/s."""
    if a <= 0: return
    x, y, w, h = region; p = paint(color, a)
    for i in range(n):
        px = x + ((rnd(i, seed) * w + drift[0] * t * (0.6 + 0.8 * rnd(i, seed + 5))) % w); py = y + ((rnd(i, seed + 1) * h + drift[1] * t * (0.6 + 0.8 * rnd(i, seed + 6))) % h)
        k = 0.55 + 0.45 * math.sin(t * 5.0 + i * 1.7) if tw else 1.0
        p.setAlphaf(clamp(a * k)); c.drawCircle(px, py, r * (0.6 + 0.8 * rnd(i, seed + 2)), p)
def bubbles(c, region, t, n=14, a=1.0, seed=0, speed=60.0, color=(225, 240, 255)):
    if a <= 0: return
    x, y, w, h = region
    for i in range(n):
        ph = (t * speed * (0.6 + 0.8 * rnd(i, seed)) / h + rnd(i, seed + 1)) % 1.0
        px = x + rnd(i, seed + 2) * w + 6 * math.sin(t * 3 + i); py = y + h * (1 - ph); rr_ = 3.0 + 6.0 * rnd(i, seed + 3)
        al = a * min(1.0, ph / 0.1) * min(1.0, (1 - ph) / 0.15)
        c.drawCircle(px, py, rr_, paint(color, 0.22 * al)); c.drawCircle(px, py, rr_, paint(color, 0.9 * al, 2.0))
def level_line(c, V, x0, x1, z, t, color, a=1.0):
    """suprafata lichidului: o linie usor ondulata, in mm."""
    if a <= 0: return
    pa = skia.Path(); n = 40
    for i in range(n + 1):
        X = x0 + (x1 - x0) * i / n; p = V.M(X, z + 0.9 * math.sin(t * 2.2 + i * 0.7))
        (pa.moveTo if i == 0 else pa.lineTo)(p[0], p[1])
    c.drawPath(pa, paint(color, a, 3.0))
def badge(c, p, s, color=YEL, a=1.0, r=22.0, t=None):
    if a <= 0: return
    if t is not None: ring(c, p, r * 1.45, t, a, color)
    c.drawCircle(p[0], p[1], r, paint(color, a)); text(c, s, p[0], p[1] + r * 0.42, 'xb', r * 1.15, INK, a, 'c', shadow=False)
def note(c, s, x, y, a=1.0, color=YEL, size=30, align='c'):
    text(c, s, x, y, 'anton', size, color, a, align)
def cross(c, p, r, a=1.0, color=RED, w=8.0):
    c.drawLine(p[0] - r, p[1] - r, p[0] + r, p[1] + r, paint(color, a, w)); c.drawLine(p[0] - r, p[1] + r, p[0] + r, p[1] - r, paint(color, a, w))


# ------------------------------------------------------------------ panouri
def meter(c, r, title, value, unit, frac, color=YEL, a=1.0, mark=None, mark_s='', sub=''):
    """caseta cu o valoare mare si o bara; mark = pragul (0..1) desenat pe bara."""
    if a <= 0: return
    x, y, w, h = r; sch.panel(c, r, a); text(c, title, x + 24, y + 42, 'b', 22, SOFT, a, shadow=False)
    text(c, value, x + 24, y + 124, 'anton', 82, color, a, shadow=False); vw = font('anton', 82).measureText(value)
    text(c, unit, x + 36 + vw, y + 124, 'b', 30, color, a, shadow=False)
    bx, by, bw = x + 24, y + h - 58, w - 48
    rrect(c, bx, by, bw, 18, 9, (40, 50, 62), a); rrect(c, bx, by, max(18.0, bw * clamp(frac)), 18, 9, color, a)
    if mark is not None:
        mx = bx + bw * mark; c.drawLine(mx, by - 12, mx, by + 30, paint(WHITE, a, 3)); text(c, mark_s, mx, by - 20, 'b', 18, WHITE, a, 'c', shadow=False)
    if sub: text(c, sub, x + w - 24, y + 42, 'b', 22, color, a, 'r', shadow=False)
def screen(c, r, title, lines, a=1.0, t=0.0, blink=None):
    """ecranul testerului de diagnoza: linii (eticheta, valoare, culoare)."""
    if a <= 0: return
    x, y, w, h = r; sch.panel(c, r, a, border=BLUE); text(c, title, x + 22, y + 40, 'b', 22, BLUE, a, shadow=False)
    rrect(c, x + 18, y + 56, w - 36, h - 74, 10, (6, 22, 16), a); n = len(lines); lh = (h - 96) / max(1, n)
    for i, ln in enumerate(lines):
        yy = y + 56 + 14 + lh * i; colr = ln[2] if len(ln) > 2 else (120, 255, 170)
        al = a * (0.35 + 0.65 * (int(t * 2.5) % 2) if blink == i else 1.0)
        text(c, ln[0], x + 36, yy + lh * 0.42, 'b', min(24.0, lh * 0.34), (120, 220, 160), a, shadow=False)
        sz = min(52.0, lh * 0.62); sz = min(sz, sz * (w - 72) / max(1.0, font('anton', sz).measureText(ln[1])))
        text(c, ln[1], x + 36, yy + lh * 0.42 + sz * 1.02, 'anton', sz, colr, al, shadow=False)
def curve(c, r, pts, color, a=1.0, reveal=1.0, w=5.0):
    """curba prin punctele (fx, fy) 0..1 din dreptunghiul r (fy = 0 jos)."""
    if a <= 0: return
    x, y, ww, h = r; P = smooth([(x + fx * ww, y + h - fy * h) for fx, fy in pts]); n = max(2, int(len(P) * clamp(reveal))); pa = skia.Path(); pa.moveTo(float(P[0][0]), float(P[0][1]))
    for q in P[1:n]: pa.lineTo(float(q[0]), float(q[1]))
    c.drawPath(pa, paint(color, a, w)); c.drawCircle(float(P[n - 1][0]), float(P[n - 1][1]), w * 1.5, paint(color, a))
def axes(c, r, xl, yl, a=1.0):
    x, y, w, h = r; c.drawLine(x, y, x, y + h, paint(LINE, a, 3)); c.drawLine(x, y + h, x + w, y + h, paint(LINE, a, 3))
    text(c, xl, x + w, y + h + 34, 'b', 20, SOFT, a, 'r', shadow=False); text(c, yl, x + 8, y - 12, 'b', 20, SOFT, a, shadow=False)
def hline(c, r, fy, s, color=RED, a=1.0):
    x, y, w, h = r; yy = y + h - fy * h; p = paint(color, a, 3); p.setPathEffect(skia.DashPathEffect.Make([14, 10], 0)); c.drawLine(x, yy, x + w, yy, p)
    text(c, s, x + w - 6, yy - 10, 'b', 20, color, a, 'r', shadow=False)
def steps(c, r, items, u, t0=0.1, dt=0.16, a=1.0):
    """trepte care cresc spre dreapta: (titlu, subtitlu, culoare)."""
    x, y, w, h = r; n = len(items); bw = (w - (n - 1) * 22) / n
    for i, it in enumerate(items):
        al = a * fa(u, t0 + dt * i, t0 + dt * i + 0.10); hh = h * (0.34 + 0.66 * (i + 1) / n) * (0.6 + 0.4 * al); xx = x + i * (bw + 22); colr = it[2] if len(it) > 2 else YEL
        if al <= 0: continue
        rrect(c, xx, y + h - hh, bw, hh, 14, (16, 21, 29), 0.95 * al); rrect(c, xx, y + h - hh, bw, 10, 5, colr, al)
        ty = y + h - hh + 62
        for l in wrap(it[0], 'anton', 34, bw - 36): text(c, l, xx + 18, ty, 'anton', 34, colr, al, shadow=False); ty += 42
        for l in wrap(it[1], 'sb', 22, bw - 36): text(c, l, xx + 18, ty, 'sb', 22, SOFT, al, shadow=False); ty += 29
def tubes(c, r, levels, t, a=1.0, bad=None, labels=None):
    """eprubetele testului de retur: levels = 0..1."""
    x, y, w, h = r; n = len(levels); tw = min(110.0, w / n * 0.5)
    for i, lv in enumerate(levels):
        cx = x + w * (i + 0.5) / n; x0 = cx - tw / 2; colr = RED if bad == i else LP
        rr_ = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, y + 40, tw, h - 90), tw / 2.2, tw / 2.2)
        c.save(); c.clipRRect(rr_, True); c.drawRect(skia.Rect.MakeXYWH(x0, y + 40, tw, h - 90), paint((14, 18, 25), a))
        hh = (h - 90) * clamp(lv); c.drawRect(skia.Rect.MakeXYWH(x0, y + 40 + (h - 90) - hh, tw, hh), paint(colr, 0.85 * a)); c.restore()
        c.drawRRect(rr_, paint((150, 160, 172), a, 3))
        for k in range(1, 6): c.drawLine(x0 + tw - 16, y + 40 + (h - 90) * k / 6, x0 + tw - 2, y + 40 + (h - 90) * k / 6, paint((150, 160, 172), 0.7 * a, 2))
        if lv < 0.98: stream(c, [(cx, y - 10), (cx, y + 40 + (h - 90) - hh)], t, n=3 if bad != i else 9, speed=260, color=colr, w=4, jit=3, a=a, seed=i, sm=False)
        text(c, (labels or ['INJ. %d' % (k + 1) for k in range(n)])[i], cx, y + h - 14, 'b', 24, colr if bad == i else WHITE, a, 'c', shadow=False)


# ------------------------------------------------------------------ schema circuitului de motorina (desen schematic)
CN = dict(rez=(0.105, 0.80), pj=(0.105, 0.72), fil=(0.30, 0.66), pi=(0.47, 0.72), ram=(0.66, 0.22), reg=(0.925, 0.22), sen=(0.395, 0.22))
def circuit(c, r, t, hl=(), a=1.0, flow=1.0, nums=True, names=False, ret=True, hp=1.0, big=False, dim=(), specks=0.0, ok=()):
    """drumul motorinei: rezervor (1 pompa) -> 2 filtru -> 3 pompa de inalta -> rampa (5 senzor, 4 regulator) -> 6 injectoare; returul inapoi in rezervor.
    hl = locurile evidentiate (1..6); dim = locurile estompate; ok = locurile bifate; specks = pilitura care circula."""
    if a <= 0: return {}
    x, y, w, h = r; P = lambda k: (x + CN[k][0] * w, y + CN[k][1] * h); s = (w / 1840.0) if big else (w / 760.0); fs = 20 * max(0.8, min(1.3, s * (1.0 if big else 1.15)))
    rez = P('rez'); pj = P('pj'); fil = P('fil'); pi = P('pi'); ram = P('ram'); reg = P('reg'); sen = P('sen')
    rw = 0.44 * w; inj = [(ram[0] - rw / 2 + rw * (i + 0.85) / 4.3, y + 0.50 * h) for i in range(4)]
    def blk(p, bw, bh, s_, colr=LINE, fill=(18, 23, 31), al=1.0, tc=WHITE):
        rrect(c, p[0] - bw / 2, p[1] - bh / 2, bw, bh, 10, fill, 0.96 * a * al); rrect(c, p[0] - bw / 2, p[1] - bh / 2, bw, bh, 10, colr, a * al, 2.5)
        if s_ and names:
            for i, l in enumerate(s_.split('|')): text(c, l, p[0], p[1] + fs * 0.36 + (i - (len(s_.split('|')) - 1) / 2) * fs * 1.15, 'b', fs, tc, a * al, 'c', shadow=False)
    def al_of(k): return 0.32 if k in dim else 1.0
    # traseele
    lp1 = [pj, (pj[0], y + 0.60 * h), (fil[0] - 0.07 * w, y + 0.60 * h), (fil[0] - 0.07 * w, fil[1]), fil]
    lp2 = [fil, (fil[0] + 0.07 * w, fil[1]), (fil[0] + 0.07 * w, pi[1]), pi]
    hp1 = [pi, (pi[0], ram[1] + 0.03 * h)]
    rt = [(reg[0], reg[1] + 0.05 * h), (reg[0], y + 0.93 * h), (rez[0] + 0.07 * w, y + 0.93 * h), (rez[0] + 0.07 * w, rez[1] + 0.02 * h)]
    for pts, colr, wd in ((lp1, LP, 9), (lp2, LP, 9), (hp1, HP, 9)):
        for i in range(len(pts) - 1): c.drawLine(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], paint(colr, 0.30 * a, wd * s ** 0.5))
    if ret:
        for i in range(len(rt) - 1): c.drawLine(rt[i][0], rt[i][1], rt[i + 1][0], rt[i + 1][1], paint(RET, 0.26 * a, 6 * s ** 0.5))
        for q in inj: c.drawLine(q[0] + 0.03 * w, q[1], q[0] + 0.03 * w, y + 0.93 * h, paint(RET, 0.18 * a, 4 * s ** 0.5))
    # piesele
    tw_, th_ = 0.17 * w, 0.22 * h
    rrect(c, rez[0] - tw_ / 2, rez[1] - th_ / 2, tw_, th_, 16, (18, 23, 31), 0.96 * a); c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(rez[0] - tw_ / 2, rez[1] - th_ / 2, tw_, th_), 16, 16), True)
    c.drawRect(skia.Rect.MakeXYWH(rez[0] - tw_ / 2, rez[1] - th_ * 0.02, tw_, th_), paint(LP, 0.30 * a)); c.restore(); rrect(c, rez[0] - tw_ / 2, rez[1] - th_ / 2, tw_, th_, 16, LINE, a, 2.5)
    blk(pj, 0.075 * w, 0.085 * h, '', LP, al=al_of(1))
    blk(fil, 0.085 * w, 0.15 * h, 'FILTRU' if big else '', LP, al=al_of(2)); blk(pi, 0.12 * w, 0.17 * h, 'POMPA DE|ÎNALTĂ' if big else '', HP, al=al_of(3))
    rrect(c, ram[0] - rw / 2, ram[1] - 0.045 * h, rw, 0.09 * h, 12, (40, 26, 14), 0.96 * a); rrect(c, ram[0] - rw / 2, ram[1] - 0.045 * h, rw, 0.09 * h, 12, HP, a * hp, 3)
    if names: text(c, 'RAMPA COMUNĂ', ram[0], ram[1] + fs * 0.36, 'b', fs, WHITE, a, 'c', shadow=False)
    blk(sen, 0.07 * w, 0.11 * h, 'SENZOR' if big else '', YEL, al=al_of(5)); blk(reg, 0.085 * w, 0.11 * h, 'REGULATOR' if big else '', YEL, al=al_of(4))
    for i, q in enumerate(inj):
        c.drawLine(q[0], ram[1] + 0.045 * h, q[0], q[1] - 0.07 * h, paint(HP, 0.5 * a * hp, 5 * s ** 0.5)); al = al_of(6)
        rrect(c, q[0] - 0.02 * w, q[1] - 0.07 * h, 0.04 * w, 0.14 * h, 8, (18, 23, 31), 0.96 * a * al); rrect(c, q[0] - 0.02 * w, q[1] - 0.07 * h, 0.04 * w, 0.14 * h, 8, LINE, a * al, 2.5)
        pa = skia.Path(); pa.moveTo(q[0] - 0.008 * w, q[1] + 0.07 * h); pa.lineTo(q[0] + 0.008 * w, q[1] + 0.07 * h); pa.lineTo(q[0], q[1] + 0.105 * h); pa.close(); c.drawPath(pa, paint(LINE, a * al))
    if names and big:
        text(c, 'REZERVOR', rez[0], rez[1] + th_ / 2 + fs * 1.4, 'b', fs, WHITE, a, 'c', shadow=False); text(c, 'INJECTOARE', ram[0], y + 0.66 * h, 'b', fs, WHITE, a, 'c', shadow=False)
        if ret: text(c, 'RETUR', (reg[0] + rez[0]) / 2, y + 0.93 * h - 12, 'b', fs * 0.9, RET, a, 'c', shadow=False)
    # curgerea
    if flow > 0:
        k = s ** 0.5
        for pts, colr, sd in ((lp1, LP, 1), (lp2, LP, 2), (hp1, HP, 3)): stream(c, pts, t, n=int(7 * k) + 3, speed=150 * k * flow, color=colr, w=4.2 * k, jit=2.5, a=a, seed=sd, sm=False, tail=30 * k)
        stream(c, [(ram[0] - rw / 2 + 6, ram[1]), (ram[0] + rw / 2 - 6, ram[1])], t, n=int(9 * k) + 3, speed=170 * k * flow, color=HP, w=4.2 * k, jit=5 * k, a=a * hp, seed=4, sm=False, tail=30 * k)
        if ret: stream(c, rt, t, n=int(7 * k) + 3, speed=110 * k * flow, color=RET, w=3.2 * k, jit=2, a=0.8 * a, seed=5, sm=False, tail=24 * k)
    if specks > 0:
        for pts, sd in ((lp1, 11), (lp2, 12), (hp1, 13), (rt, 14)): stream(c, pts, t, n=int(10 * specks) + 2, speed=90, color=(235, 225, 190), w=5.0, jit=6, a=a * min(1.0, specks), seed=sd, sm=False, tail=5)
    pos = {1: pj, 2: fil, 3: pi, 4: reg, 5: sen, 6: inj[1]}
    if nums:
        br = (26.0 if big else 17.0) * max(0.8, min(1.4, s if big else s * 1.2))
        for n_, p in pos.items():
            q = (p[0], p[1] - (0.115 * h if n_ in (1,) else 0.0)) if not big else (p[0] - (0.0 if n_ != 6 else 0.0), p[1] - {1: 0.10, 2: 0.125, 3: 0.135, 4: 0.105, 5: 0.105, 6: 0.0}[n_] * h)
            if not big and n_ != 1: q = p
            on = n_ in hl; colr = GREEN if n_ in ok else (YEL if on or not hl else (96, 106, 120))
            badge(c, q, '✓' if n_ in ok and False else str(n_), colr, a * al_of(n_), br * (1.18 if on else 1.0), t if on else None)
    return pos


# ------------------------------------------------------------------ v2: stralucire, reflector, sincronizare cu vocea, harta -> piesa
def now(k): return NOW[k]
def cam_pt(p):
    """punctul p al scenei, mutat de camera scenei curente (zoom lent, tremur): pentru etichetele desenate dupa scena."""
    if CAM is None: return p
    fx, fy, z, jx, jy = CAM; return (fx + (p[0] - fx) * z + jx, fy + (p[1] - fy) * z + jy)
_stream = stream
def stream(c, pts, t, **kw):
    """curgerea din eng2, cu o stralucire aditiva dedesubt."""
    if FX and kw.get('a', 1.0) > 0.05 and len(pts) >= 2:
        xs = [float(p[0]) for p in pts]; ys = [float(p[1]) for p in pts]; m = 36.0
        gp = skia.Paint(ImageFilter=skia.ImageFilters.Blur(6.0, 6.0), BlendMode=skia.BlendMode.kPlus); gp.setAlphaf(0.6)
        c.saveLayer(skia.Rect.MakeLTRB(min(xs) - m, min(ys) - m, max(xs) + m, max(ys) + m), gp); k2 = dict(kw); k2['w'] = kw.get('w', 4.0) * 1.7; _stream(c, pts, t, **k2); c.restore()
    return _stream(c, pts, t, **kw)
_ring = ring
def ring(c, p, r, t, a=1.0, color=YEL):
    """inelul din eng; intr-o scena (clip) aprinde si reflectorul pe piesa."""
    if CAM is not None and SPOT_ON and a > 0.02: SPOTS.append((p, r * 2.5 + 40.0, a))
    _ring(c, p, r, t, a, color)
STOP = {'acest', 'aceasta', 'aceea', 'acela', 'poate', 'pentru', 'foarte', 'numai', 'atunci', 'prima', 'primul', 'peste', 'dintre', 'unele', 'inainte'}
def _norm(s): return ''.join(ch for ch in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(ch) != 'Mn')
def spoken_u(text):
    """u-ul la care vocea rosteste primul cuvant important al textului (potrivire pe radacina); None daca nu il rosteste.
    Timpul cuvantului este socotit dupa pozitia lui in fraza (vocea de test); la vocea finala se pot pune timpii reali ai cuvintelor."""
    n = NOW; say = _norm(n['say'])
    for w in re.findall(r'[a-z]{5,}', _norm(text)):
        if w in STOP: continue
        i = say.find(w[:max(4, len(w) - 2)])
        if i < 0: return None
        return (n['lead'] + n['dur'] * i / max(1, len(say)) - 0.20 - n['off']) / max(0.1, n['d'] - n['off'])
    return None
def sync(text, a):
    """alfa unei etichete: apare cand vocea ii rosteste cuvantul; altfel ramane alfa dat."""
    uw = spoken_u(text) if FX else None
    return a if uw is None else fa(NOW['u'], uw, uw + 0.25 / max(0.1, NOW['d'] - NOW['off']))
_facts = facts
def facts(c, r, items, u, t0=0.10, dt=0.20, size=28, gap=16, icon=None):
    """cardurile din sch2, fiecare aparand cand vocea ii rosteste titlul (altfel dupa t0 + dt * i)."""
    x, y, w, h = r
    for i, it in enumerate(items):
        uw = spoken_u(it[0]) if FX else None; y = _facts(c, (x, y, w, h), [it], u, t0 + dt * i if uw is None else uw, 0.0, size, gap, icon)
    return y
def alarm(c, rect, t, a=1.0, color=RED):
    """chenar rosu, difuz, care pulseaza (avarie)."""
    if a <= 0 or not FX: return
    x, y, w, h = rect; rr_ = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), 18, 18); p = paint(color, a * (0.45 + 0.35 * math.sin(t * 6.0)), 40.0); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 34.0))
    c.save(); c.clipRRect(rr_, True); c.drawRRect(rr_, p); c.restore()
def glowdraw(V, c, im, color, a=0.5, sigma=9.0):
    """stralucirea unui strat de lichid: stratul colorat, estompat si adunat peste imagine."""
    if not FX or a <= 0: return
    gp = skia.Paint(ImageFilter=skia.ImageFilters.Blur(sigma, sigma), BlendMode=skia.BlendMode.kPlus); gp.setAlphaf(clamp(a))
    c.saveLayer(skia.Rect.MakeXYWH(*V.rect), gp); V.draw(c, im, 1.0, tint=color); c.restore()
LOC = {1: 'pj', 2: 'fil', 3: 'pi', 4: 'reg', 5: 'sen', 6: 'ram'}
def locate(c, rect, n, T=1.8):
    """inaintea piesei: harta drumului motorinei cu locul n, in care camera intra (se deseneaza peste scena, in primele T secunde ale randului)."""
    tl = NOW['tc']
    if not FX or tl >= T: return
    x, y, w, h = rect; a = 1.0 - fa(tl, T - 0.45, T); z = 1.0 + 2.4 * ease(seg(tl, T * 0.45, T)); r = (x + 30, y + 70, w - 60, h - 140)
    px = r[0] + CN[LOC[n]][0] * r[2]; py = r[1] + CN[LOC[n]][1] * r[3]
    c.saveLayerAlpha(skia.Rect.MakeXYWH(x, y, w, h), int(255 * a)); c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), paint((12, 16, 22), 1.0))
    c.translate(px, py); c.scale(z, z); c.translate(-px, -py); globals()['SPOT_ON'] = False; circuit(c, r, NOW['t'], hl=(n,), big=True, names=True); globals()['SPOT_ON'] = True; c.restore()
def rettest(c, r, levels, t, a=1.0, bad=None):
    """testul de retur: injectoarele, fiecare cu furtunul si eprubeta lui."""
    if a <= 0: return
    x, y, w, h = r; n = len(levels); hi = h * 0.52; im = plate('cri_full_ext')
    for i in range(n):
        cx = x + w * (i + 0.5) / n; colr = RED if bad == i else LP; V = pview((cx - 100, y, 200, hi), 'cri_full_ext', (0.5, 0.345, 0.60)); V.draw(c, im, a)
        P = [(cx + 16, y + hi * 0.13), (cx + 74, y + hi * 0.13), (cx + 74, y + hi + 8), (cx, y + hi + 8), (cx, y + hi + 30)]
        for k in range(len(P) - 1): c.drawLine(P[k][0], P[k][1], P[k + 1][0], P[k + 1][1], paint(colr, 0.45 * a, 6))
        stream(c, P, t, n=3 if bad != i else 9, speed=120, color=colr, w=3.5, jit=1.5, a=a, seed=60 + i, sm=False)
    tubes(c, (x, y + hi, w, h - hi), levels, t, a, bad=bad)


# ------------------------------------------------------------------ filmul
class Film:
    GAP = 0.70; LEAD = 0.15; CH = 1.7; XF = 0.45; END = 4.6
    def __init__(s, n):
        s.n = n; s.meta, s.caps, s.rows = sc.load(n); s.vo = os.path.join(HERE, 'vo', 'f%02d' % n); s.dur = json.load(open(os.path.join(s.vo, 'durs.json')))
        s.SH = {}; s.start = []; t = 0.0; N = len(s.rows)
        for i, r in enumerate(s.rows):
            r['first'] = (i == 0 or s.rows[i - 1]['ch'] != r['ch']) and s.caps[r['ch']]['n'] > 0
            r['lead'] = s.LEAD + (s.CH if r['first'] else 0.0); r['d'] = r['lead'] + s.dur[i] + s.GAP + (s.END if i == N - 1 else 0.0); s.start.append(t); t += r['d']
        s.total = t; s.tb = t - 2.0; s.nch = max(cp['n'] for cp in s.caps)
        s.chst = [s.start[[r['ch'] for r in s.rows].index(ci)] / s.tb for ci in range(len(s.caps))]
    def shot(s, n, mode='S', flags=(), title=None):
        def deco(f):
            for k in (n if isinstance(n, (list, tuple)) else [n]): s.SH[k] = dict(f=f, mode=mode, flags=flags, title=title)
            return f
        return deco
    def _sh(s, j):
        return s.SH.get(j + 1) or dict(f=s._default, mode='W', flags=(), title=None)
    def _default(s, c, t, u, d):
        text(c, 'CADRU ÎN LUCRU', 960, 560, 'anton', 60, GREY, 1.0, 'c')
    def content(s, c, j, tt):
        sh = s._sh(j); r = s.rows[j]; off = s.CH * 0.75 if r['first'] else 0.0; tc = max(0.0, tt - off)
        u = clamp(tc / (r['d'] - off)); globals().update(CAM=None, NOW=dict(t=tt, tc=tc, d=r['d'], u=u, off=off, lead=r['lead'], dur=s.dur[j], say=r['say']))
        c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 100, FW, 956)); s.row = r; s.j = j; sh['f'](c, tt, u, r['d']); c.restore()
        ttl = sh['title'] if sh['title'] is not None else r['scr']
        if sh['mode'] == 'S': title_col(c, ttl)
        elif sh['mode'] == 'W': title_wide(c, ttl)
    def frame(s, c, T):
        R = s.rows; i = max(k for k in range(len(R)) if s.start[k] <= T + 1e-6); t = T - s.start[i]; r = R[i]; last = i == len(R) - 1
        background2(c); k = clamp(t / s.XF) if i > 0 else 1.0
        if k < 1.0:
            s.content(c, i - 1, R[i - 1]['d'] + t)
            c.saveLayerAlpha(skia.Rect.MakeLTRB(0, 96, FW, 960), int(255 * ease(k))); background2(c); s.content(c, i, t); c.restore()
        else: s.content(c, i, t)
        cp = s.caps[r['ch']]
        chrome2(c, ('%d / %d · %s' % (cp['n'], s.nch, cp['titlu'].upper())) if cp['n'] else 'TURBO DOCTOR EXPLICĂ', min(1.0, T / s.tb), s.chst, flags=s._sh(i)['flags'], wm=not last)
        if r['first'] and t < s.CH + 0.5:
            a = fa(t, 0.0, 0.3) * (1 - fa(t, s.CH, s.CH + 0.5)); c.drawRect(skia.Rect.MakeLTRB(0, 96, FW, 960), paint((8, 10, 14), 0.72 * a))
            rrect(c, 0, 410, FW, 230, 0, INK, a); c.drawRect(skia.Rect.MakeXYWH(0, 410, FW, 3), paint((52, 60, 74), a)); c.drawRect(skia.Rect.MakeXYWH(0, 637, FW, 3), paint((52, 60, 74), a))
            c.drawRect(skia.Rect.MakeXYWH(0, 410, 14, 230), paint(YEL, a)); text(c, 'CAPITOLUL %d' % cp['n'], 80, 500, 'anton', 64, YEL, a)
            s_ = cp['titlu'].upper(); sz = min(56.0, 56.0 * 1760.0 / max(1.0, font('anton', 56).measureText(s_))); text(c, s_, 80, 580, 'anton', sz, WHITE, a)
        if not (last and t > r['lead'] + s.dur[i] + 0.3):
            us = (t - r['lead']) / s.dur[i]
            if -0.02 <= us <= 1.03: subtitle2(c, r['say'], clamp(us, 0, 0.999))
        fb = max(1.0 - T / 0.5, (T - (s.total - 0.5)) / 0.5)
        if fb > 0: c.drawRect(skia.Rect.MakeWH(FW, FH), paint((0, 0, 0), clamp(fb)))
    def still(s, i, u, out):
        arr = np.zeros((H, W, 4), np.uint8); sf_ = skia.Surface(arr); c = sf_.getCanvas(); c.scale(SCALE, SCALE)
        s.frame(c, s.start[i] + u * s.rows[i]['d']); sf_.flushAndSubmit(); skia.Image.fromarray(arr).save(out, skia.kPNG)
    def seg(s, a, b, out):
        f0 = int(round(s.start[a] * FPS)); f1 = int(round((s.start[b] + s.rows[b]['d']) * FPS)) if b < len(s.rows) - 1 else int(round(s.total * FPS))
        tmp = out.replace('.mp4', '.part.mp4')
        p = subprocess.Popen(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-', '-c:v', 'libx264',
                              '-preset', os.environ.get('PRESET', 'veryfast'), '-crf', os.environ.get('CRF', '26'), '-pix_fmt', 'yuv420p', '-g', '60', tmp], stdin=subprocess.PIPE)
        arr = np.zeros((H, W, 4), np.uint8); sf_ = skia.Surface(arr); c = sf_.getCanvas()
        for f in range(f0, f1):
            c.save(); c.scale(SCALE, SCALE); s.frame(c, f / FPS); c.restore(); sf_.flushAndSubmit(); p.stdin.write(arr.tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(tmp, out); print('SEG', a + 1, b + 1, f1 - f0, flush=True)
    def audio(s, out):
        import soundfile as sf
        sr = None; buf = None
        for i, r in enumerate(s.rows):
            x, r_ = sf.read(os.path.join(s.vo, 'r%02d.wav' % (i + 1)), dtype='float32')
            if buf is None: sr = r_; buf = np.zeros(int((s.total + 0.5) * sr), np.float32)
            o = int((s.start[i] + r['lead']) * sr); n = min(len(x), len(buf) - o); buf[o:o + n] += x[:n]
        sf.write(out, buf, sr)
    def main(s):
        a = sys.argv[1:]
        if a[0] == 'still': s.still(int(a[1]) - 1, float(a[2]), a[3])
        elif a[0] == 'seg': s.seg(int(a[1]) - 1, int(a[2]) - 1, a[3])
        elif a[0] == 'audio': s.audio(a[1])
        elif a[0] == 'info': print(round(s.total, 1), 's;', len(s.rows), 'randuri; lipsa cadre:', [i + 1 for i in range(len(s.rows)) if (i + 1) not in s.SH])
