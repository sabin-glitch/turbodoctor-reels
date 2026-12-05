# -*- coding: utf-8 -*-
"""Motorul de montaj pentru varianta landscape (1920x1080, SCALE=2 pentru 4K) a filmului "Turbina cu geometrie variabila".
Vederi pe inaltime, familii de stari fine (fara "fantome"), roti cu neclaritate de miscare, curgeri cu particule pe linii de curent."""
import os, json, math
import numpy as np
import skia
from eng import (col, paint, font, text, wrap, rrect, label, ring, arrow, poly_len, poly_at, clamp, ease, seg, lerp, rnd, img, plate, pinfo,
                 chunks, SAMP, PL, TL, HERE, FPS, SCALE, YEL, WHITE, GREY, ORANGE, BLUE, AMBER, RED, GREEN, DARK, VAC)

FW, FH = 1920.0, 1080.0
W, H = int(FW * SCALE), int(FH * SCALE)
ST_S = (40.0, 110.0, 1150.0, 840.0)        # scena, cand in dreapta este coloana cu titlul si panoul
ST_W = (40.0, 205.0, 1840.0, 745.0)        # scena lata, sub titlu
COL = (1230.0, 110.0, 650.0, 840.0)        # coloana din dreapta
PAN = (1230.0, 330.0, 650.0, 610.0)        # panoul de sub titlu, in coloana din dreapta
HOT = (255, 122, 38)


def fa(u, a, b): return ease(seg(u, a, b))


class View2:
    """v = (cx, cy, zh): centrul (normalizat pe plansa) si fractiunea din inaltimea plansei care incape in inaltimea dreptunghiului."""
    def __init__(s, rect, pw, ph, v):
        x, y, w, h = rect; cx, cy, zh = v
        s.rect = rect; s.pw = pw; s.ph = ph
        s.k = h / (zh * ph); s.ox = x + w / 2 - cx * pw * s.k; s.oy = y + h / 2 - cy * ph * s.k
    def P(s, nx, ny): return (s.ox + nx * s.pw * s.k, s.oy + ny * s.ph * s.k)
    def PA(s, a):
        """a: tablou (..., 2) normalizat -> ecran."""
        o = np.empty_like(a, dtype=np.float64); o[..., 0] = s.ox + a[..., 0] * s.pw * s.k; o[..., 1] = s.oy + a[..., 1] * s.ph * s.k; return o
    def mm(s, inf):
        """pixeli de ecran pe milimetru (din proiectia plansei)."""
        return math.hypot(inf['ez'][0] * s.pw, inf['ez'][1] * s.ph) * s.k
    def draw(s, c, im, a=1.0, dst_n=None, tint=None):
        p = skia.Paint(AntiAlias=True)
        if tint is not None: p.setColorFilter(skia.ColorFilters.Blend(col(tint), skia.BlendMode.kSrcIn))
        if a < 1.0: p.setAlphaf(clamp(a))
        if dst_n is None: dst = skia.Rect.MakeXYWH(s.ox, s.oy, s.pw * s.k, s.ph * s.k)
        else:
            x0, y0 = s.P(dst_n[0], dst_n[1]); x1, y1 = s.P(dst_n[2], dst_n[3]); dst = skia.Rect.MakeLTRB(x0, y0, x1, y1)
        c.drawImageRect(im, skia.Rect.MakeWH(im.width(), im.height()), dst, SAMP, p)


def vz(v0, v1, u):
    t = ease(clamp(u)); return (lerp(v0[0], v1[0], t), lerp(v0[1], v1[1], t), v0[2] * (v1[2] / v0[2]) ** t)
def slow(v, u, k=0.05): return (v[0], v[1], v[2] * (1.0 - k * clamp(u)))
def P3(inf, x, y, z):
    return (inf['o'][0] + inf['ex'][0] * x + inf['ey'][0] * y + inf['ez'][0] * z, inf['o'][1] + inf['ex'][1] * x + inf['ey'][1] * y + inf['ez'][1] * z)

# ------------------------------------------------------------------ plansele si familiile de stari
def have(n): return os.path.exists(os.path.join(PL, n + '.png'))
_js = {}
def pjson(n):
    if n not in _js: _js[n] = json.load(open(os.path.join(PL, n + '.json')))
    return _js[n]
FAM = {'fv': dict(base='front_vnt0', pre='fv_', n=29, crop='fv'), 'wgf': dict(base='wg_0', pre='wgf_', n=21, crop='wgf'),
       'mq': dict(pre='mq_', n=29), 'cp': dict(pre='cp_', n=19), 'cv': dict(pre='cv_', n=19), 'cs': dict(pre='cs_', n=19), 'e': dict(pre='e_', n=31)}
def _near(pre, i, n):
    for k in sorted(range(n), key=lambda j: abs(j - i)):
        if have('%s%02d' % (pre, k)): return '%s%02d' % (pre, k)
    raise RuntimeError('nu exista ' + pre)
def pview(rect, name, v):
    im = plate(name); return View2(rect, im.width(), im.height(), v)
def one(c, rect, name, v, a=1.0):
    V = pview(rect, name, v); V.draw(c, plate(name), a); return V, (pinfo(name) if os.path.exists(os.path.join(PL, name + '.json')) else None)
def fam(c, rect, key, x, v, a=1.0):
    """deseneaza starea x (0..1) a familiei; intre doua stari vecine se trece lin."""
    F = FAM[key]; n = F['n']; f = clamp(x) * (n - 1); i0 = int(math.floor(f)); fr = f - i0
    if 'crop' in F and not os.path.exists(os.path.join(PL, F['crop'] + '.json')):
        V = pview(rect, F['base'], v); V.draw(c, plate(F['base']), a); return V, pinfo(F['base'])
    n0 = _near(F['pre'], i0, n); n1 = _near(F['pre'], min(n - 1, i0 + 1), n)
    if 'crop' in F:
        V = pview(rect, F['base'], v); V.draw(c, plate(F['base']), a)
        b = pjson(F['crop'])['box']; dn = (b['x0'] / b['w'], b['y0'] / b['h'], b['x1'] / b['w'], b['y1'] / b['h'])
        V.draw(c, plate(n0), a, dst_n=dn)
        if fr > 0.02 and n1 != n0: V.draw(c, plate(n1), a * fr, dst_n=dn)
        return V, pinfo(F['base'])
    V = pview(rect, n0, v); V.draw(c, plate(n0), a)
    if fr > 0.02 and n1 != n0: V.draw(c, plate(n1), a * fr)
    return V, pinfo(n0 if fr < 0.5 else n1)

def wheel(c, V, key, t, rate, a=1.0):
    """bucla rotii turbinei ('fw' din fata, 'ww' din lateral). rate = pasi de paleta pe secunda (un pas = 36 de grade)."""
    if not os.path.exists(os.path.join(PL, key + '.json')): return
    b = pjson(key)['box']; dn = (b['x0'] / b['w'], b['y0'] / b['h'], b['x1'] / b['w'], b['y1'] / b['h'])
    r = abs(rate); ph = (t * rate) % 1.0
    def loop(k, n, al):
        if al <= 0.01: return
        f = ph * n; i0 = int(f) % n; fr = f - int(f)
        n0 = '%s_%s%02d' % (key, k, i0); n1 = '%s_%s%02d' % (key, k, (i0 + 1) % n)
        if not have(n0): return
        V.draw(c, plate(n0), a * al, dst_n=dn)
        if fr > 0.02 and have(n1): V.draw(c, plate(n1), a * al * fr, dst_n=dn)
    wm = clamp((r - 1.6) / 1.0); wf = clamp((r - 5.0) / 2.5)
    if wf >= 0.99 and have(key + '_f00'):
        V.draw(c, plate(key + '_f00'), a, dst_n=dn); loop('m', 6, 0.30)
    elif wf > 0 and have(key + '_f00'):
        loop('m', 6, 1.0); V.draw(c, plate(key + '_f00'), a * wf, dst_n=dn)
    elif wm > 0 and have(key + '_m00'):
        if wm < 0.99: loop('s', 12, 1.0)
        loop('m', 6, 1.0 if wm >= 0.99 else wm)
    else: loop('s', 12, 1.0)

# ------------------------------------------------------------------ curgeri: linii de curent, particule cu coada, "corpul" de gaz
def smooth(pts, n=8):
    """Catmull-Rom prin punctele date -> polilinie deasa."""
    P = [np.asarray(p, dtype=np.float64) for p in pts]
    if len(P) < 3: return np.array(P)
    Q = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; out = []
    for i in range(1, len(Q) - 2):
        p0, p1, p2, p3 = Q[i - 1], Q[i], Q[i + 1], Q[i + 2]
        for k in range(n):
            u = k / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3))
    out.append(P[-1]); return np.array(out)
def path_len(P):
    d = np.hypot(np.diff(P[:, 0]), np.diff(P[:, 1])); return np.concatenate([[0.0], np.cumsum(d)])
def path_at(P, L, s):
    """s: tablou de distante -> (xy, tangenta unitara)."""
    s = np.clip(s, 0.0, L[-1] - 1e-6); i = np.clip(np.searchsorted(L, s, side='right') - 1, 0, len(P) - 2)
    f = ((s - L[i]) / np.maximum(1e-9, L[i + 1] - L[i]))[..., None]
    d = P[i + 1] - P[i]; xy = P[i] + d * f; nrm = np.maximum(1e-9, np.hypot(d[..., 0], d[..., 1]))[..., None]
    return xy, d / nrm
_pp = None
def _stroke():
    global _pp
    if _pp is None:
        _pp = skia.Paint(AntiAlias=True); _pp.setStyle(skia.Paint.kStroke_Style); _pp.setStrokeCap(skia.Paint.kRound_Cap); _pp.setBlendMode(skia.BlendMode.kPlus)
    return _pp
NT = 7
def comets(c, XY, color, w, al):
    """XY: (n, NT, 2) puncte de ecran, de la coada la cap; al: (n,) opacitatea capului."""
    p = _stroke(); p.setColor(col(color)); n = XY.shape[0]
    for i in range(n):
        a_ = float(al[i])
        if a_ <= 0.01: continue
        for k in range(NT - 1):
            f = (k + 1) / (NT - 1)
            p.setAlphaf(clamp(a_ * f * f)); p.setStrokeWidth(w * (0.45 + 0.55 * f))
            c.drawLine(XY[i, k, 0], XY[i, k, 1], XY[i, k + 1, 0], XY[i, k + 1, 1], p)
        p.setColor(col((255, 240, 205))); p.setAlphaf(clamp(a_ * 0.35)); p.setStrokeWidth(w * 0.42)
        c.drawLine(XY[i, NT - 2, 0], XY[i, NT - 2, 1], XY[i, NT - 1, 0], XY[i, NT - 1, 1], p); p.setColor(col(color))
def stream(c, pts, t, n=24, speed=220.0, color=ORANGE, w=4.5, jit=8.0, a=1.0, seed=0, tail=46.0, amount=1.0, fin=0.07, fout=0.14, sm=True):
    """particule cu coada pe o linie de curent (puncte de ecran)."""
    n = int(n * amount + 0.5)
    if a <= 0 or n <= 0 or len(pts) < 2: return
    P = smooth(pts) if sm else np.asarray(pts, dtype=np.float64); L = path_len(P)
    if L[-1] < 1: return
    i = np.arange(n); r0 = np.array([rnd(int(k), seed) for k in i]); r1 = np.array([rnd(int(k), seed + 7) for k in i]); r2 = np.array([rnd(int(k), seed + 3) for k in i])
    ph = (t * speed / L[-1] * (0.85 + 0.3 * r2) + r0) % 1.0; s = ph * L[-1]
    ks = np.linspace(-1.0, 0.0, NT)[None, :] * tail * (0.7 + 0.6 * r2[:, None]); S = s[:, None] + ks
    xy, tg = path_at(P, L, S); nx = -tg[..., 1]; ny = tg[..., 0]; j = ((r1 - 0.5) * 2 * jit)[:, None]
    XY = np.stack([xy[..., 0] + nx * j, xy[..., 1] + ny * j], axis=-1)
    al = a * np.minimum(1.0, ph / fin) * np.minimum(1.0, (1 - ph) / fout) * (0.55 + 0.45 * r2)
    comets(c, XY, color, w, al)
def glow(c, paths, color=HOT, a=0.22, blur=7.0, widths=None, fills=None, fade=0.0):
    """corpul de gaz: benzi / poligoane estompate, cu opacitate uniforma. paths: liste de puncte de ecran; widths: latimea benzii."""
    if a <= 0: return
    c.saveLayerAlpha(None, int(255 * clamp(a)))
    for k, pts in enumerate(paths or []):
        P = smooth(pts); pa = skia.Path(); pa.moveTo(float(P[0, 0]), float(P[0, 1]))
        for q in P[1:]: pa.lineTo(float(q[0]), float(q[1]))
        p = paint(color, 1.0, widths[k] if widths else 20.0); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
        if fade > 0:
            p.setShader(skia.GradientShader.MakeLinear([(float(P[0, 0]), float(P[0, 1])), (float(P[-1, 0]), float(P[-1, 1]))], [col(color), col(color), col(color, 0.0)], [0.0, 1.0 - fade, 1.0]))
        c.drawPath(pa, p)
    for pts in (fills or []):
        pa = skia.Path(); pa.moveTo(float(pts[0][0]), float(pts[0][1]))
        for q in pts[1:]: pa.lineTo(float(q[0]), float(q[1]))
        pa.close(); p = paint(color, 1.0); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur)); c.drawPath(pa, p)
    c.restore()

# ------------------------------------------------------------------ gazele in vederea din fata (voluta -> palete -> roata)
NVANE, RPV, XCUT = 11, 28.6, 45.2
def _front_geo(inf):
    if '_geo' in inf: return inf['_geo']
    ey, ez, o, ex = inf['ey'], inf['ez'], inf['o'], inf['ex']
    det = ey[0] * ez[1] - ey[1] * ez[0]
    def inv(p):
        qx = p[0] - o[0] - ex[0] * XCUT; qy = p[1] - o[1] - ex[1] * XCUT
        return ((qx * ez[1] - qy * ez[0]) / det, (ey[0] * qy - ey[1] * qx) / det)
    inl = np.array([inv(p) for p in inf['inl']][::-1])          # de la flansa spre inceputul volutei (y, z in mm)
    Li = path_len(inl); vr = np.array(inf['vol_r'], dtype=np.float64); n = len(inl)
    rin = np.array([vr[0] + (15.5 - vr[0]) * (lambda x: x * x * (3 - 2 * x))(1 - i / (n - 1)) for i in range(n)])
    g = dict(inl=inl, Li=Li, vr=vr, rin=rin); inf['_geo'] = g; return g
def front_gas(c, V, inf, t, beta=30.0, amount=1.0, speed=1.0, a=1.0, vanes=False, color=ORANGE, crowd=0.0, body=0.14, n=64, acc=1.6, w=None):
    """gazele de evacuare in sectiunea din fata. beta = unghiul curgerii fata de tangenta (grade) la trecerea spre roata."""
    if a <= 0: return
    g = _front_geo(inf); vr = g['vr']; inl = g['inl']; Li = g['Li']
    def proj(yz):
        o = np.empty(yz.shape, dtype=np.float64)
        o[..., 0] = inf['o'][0] + inf['ex'][0] * XCUT + inf['ey'][0] * yz[..., 0] + inf['ez'][0] * yz[..., 1]
        o[..., 1] = inf['o'][1] + inf['ex'][1] * XCUT + inf['ey'][1] * yz[..., 0] + inf['ez'][1] * yz[..., 1]
        return V.PA(o)
    def rvol(phi): return np.interp(phi, np.arange(len(vr)) * 5.0, vr)
    mm = V.mm(inf)
    # corpul de gaz: canalul de intrare + voluta + coroana dintre voluta si roata
    if body > 0:
        nrm = np.zeros_like(inl); d = np.gradient(inl, axis=0); ln = np.maximum(1e-9, np.hypot(d[:, 0], d[:, 1])); nrm[:, 0] = -d[:, 1] / ln; nrm[:, 1] = d[:, 0] / ln
        k = 0.86; A = inl + nrm * (g['rin'] * k)[:, None]; B = inl - nrm * (g['rin'] * k)[:, None]
        duct = np.concatenate([A, B[::-1]])
        ph = np.arange(0.0, 361.0, 5.0); th = np.radians(ph - 90.0); r = rvol(np.minimum(ph, 345.0)); Ro = np.where(ph <= 345.0, 36.0 + 0.9 * r + 0.88 * r, 36.6)
        outer = np.stack([Ro * np.cos(th), Ro * np.sin(th)], axis=-1); inner = np.stack([22.2 * np.cos(th[::-1]), 22.2 * np.sin(th[::-1])], axis=-1)
        ring_ = np.concatenate([outer, inner])
        glow(c, None, HOT, a * body * (0.75 + 0.5 * min(1.5, amount)), blur=max(2.0, 1.6 * mm), fills=[proj(duct).tolist(), proj(ring_).tolist()])
    n = int(n * amount + 0.5)
    if n <= 0: return
    be = math.radians(max(6.0, beta)); tb = math.tan(be); sb = math.sin(be)
    bA = math.radians(24.0); tA = math.tan(bA); sA = math.sin(bA)
    i = np.arange(n); r0 = np.array([rnd(int(k), 1) for k in i]); r1 = np.array([rnd(int(k), 2) for k in i]); r2 = np.array([rnd(int(k), 3) for k in i]); r3 = np.array([rnd(int(k), 4) for k in i])
    q = (r1 - 0.5) * 1.2                                           # pozitia in latimea canalului (-0.6 .. 0.6 din raza sectiunii)
    if vanes:
        # particula trece prin mijlocul unui canal dintre doua palete (la raza pivotilor), apoi pastreaza unghiul paletelor
        ro = np.full(n, RPV + 6.3 * sb)
        kch = np.floor(r0 * NVANE); dlt = (r3 - 0.5) * 0.30 * (2 * math.pi / NVANE)
        th_rp = 2 * math.pi * (kch + 0.25) / NVANE + math.pi / NVANE + dlt
        thO = th_rp - math.log(ro[0] / RPV) / tb
        phiL = np.full(n, 180.0)
        for _ in range(3):
            R0 = np.maximum(ro + 0.5, 36.0 + 0.9 * rvol(phiL) + q * rvol(phiL) * 0.8)
            thL = thO - np.log(R0 / ro) / tA
            phiL = (np.degrees(thL) + 90.0) % 360.0
        phiL = np.clip(phiL, 6.0, 342.0)
        rL = rvol(phiL); R0 = np.maximum(ro + 0.5, 36.0 + 0.9 * rL + q * rL * 0.8); thL = np.radians(phiL - 90.0); thO = thL + np.log(R0 / ro) / tA
    else:
        phiL = 8.0 + 330.0 * r0
        rL = rvol(phiL); R0 = 36.0 + 0.9 * rL + q * rL * 0.8; thL = np.radians(phiL - 90.0); ro = R0.copy(); thO = thL.copy()
    Rm = 36.0 + 0.9 * rvol(phiL * 0.5)
    Sv = np.radians(phiL) * Rm                                      # lungimea parcursa in voluta (aprox.)
    REND = 15.0; SA = (R0 - ro) / sA; SB = (ro - REND) / sb / acc
    Ttot = Li[-1] + Sv + SA + SB
    v = 62.0 * speed * (0.85 + 0.3 * r2)                            # mm/s
    s = (t * v + r3 * Ttot * 7.0) % Ttot
    tail = (9.0 + 9.0 * speed) * (0.7 + 0.6 * r2)
    S = s[:, None] + np.linspace(-1.0, 0.0, NT)[None, :] * tail[:, None]
    S = np.maximum(S, 0.0)
    # 1) canalul de intrare
    m1 = S <= Li[-1]
    xy1, tg1 = path_at(inl, Li, np.where(m1, S, 0.0)); off1 = (q[:, None] * np.interp(np.where(m1, S, 0.0), Li, g['rin']) * 0.8)
    yz1 = np.stack([xy1[..., 0] + tg1[..., 1] * off1, xy1[..., 1] - tg1[..., 0] * off1], axis=-1)
    # 2) voluta
    sv = np.clip(S - Li[-1], 0.0, None); frac = np.clip(sv / np.maximum(1e-6, Sv[:, None]), 0.0, 1.0)
    phi = frac * phiL[:, None]; rr = rvol(phi); Rv = 36.0 + 0.9 * rr + q[:, None] * rr * 0.8; tv = np.radians(phi - 90.0)
    yz2 = np.stack([Rv * np.cos(tv), Rv * np.sin(tv)], axis=-1)
    # 3) spre roata: intai cu unghiul volutei, apoi cu unghiul paletelor
    ss = np.clip(S - Li[-1] - Sv[:, None], 0.0, None)
    rA = np.maximum(ro[:, None], R0[:, None] - ss * sA); thA = thL[:, None] + np.log(R0[:, None] / rA) / tA
    sB = np.clip(ss - SA[:, None], 0.0, None) * acc; rB = np.maximum(REND, ro[:, None] - sB * sb); thB = thO[:, None] + np.log(ro[:, None] / rB) / tb
    inB = ss > SA[:, None]
    rs = np.where(inB, rB, rA); ts = np.where(inB, thB, thA)
    yz3 = np.stack([rs * np.cos(ts), rs * np.sin(ts)], axis=-1)
    m3 = S > (Li[-1] + Sv[:, None])
    yz = np.where(m1[..., None], yz1, np.where(m3[..., None], yz3, yz2))
    XY = proj(yz)
    rhead = np.hypot(yz[:, -1, 0], yz[:, -1, 1])
    al = a * np.minimum(1.0, s / 14.0) * np.clip((rhead - 16.0) / 6.0, 0.0, 1.0) * (0.6 + 0.4 * r2)
    comets(c, XY, color, (w or max(3.0, 0.78 * mm)), al)
    if crowd > 0:
        # gazele care se ingramadesc la intrare: particule lente, dese, rosiatice
        m = int(70 * crowd); k = np.arange(m); a0 = np.array([rnd(int(x), 11) for x in k]); a1 = np.array([rnd(int(x), 12) for x in k])
        sc = (0.25 + 0.75 * ((t * 0.07 + a0) % 1.0)) * Li[-1]
        Sc = sc[:, None] + np.linspace(-1.0, 0.0, NT)[None, :] * 5.0
        xyc, tgc = path_at(inl, Li, Sc); offc = ((a1 - 0.5) * 1.5)[:, None] * np.interp(Sc, Li, g['rin']) * 0.8 + np.sin(t * 9.0 + k)[:, None] * 0.5
        yzc = np.stack([xyc[..., 0] + tgc[..., 1] * offc, xyc[..., 1] - tgc[..., 0] * offc], axis=-1)
        comets(c, proj(yzc), RED, max(3.0, 0.75 * mm), np.full(m, 0.8 * crowd * a))

# ------------------------------------------------------------------ textul filmului: titlu, subtitrare, antet
def title_col(c, s, a=1.0, x=1230.0, y=168.0, maxw=650.0, size=50):
    """titlul cadrului, in coloana din dreapta (aliniat la stanga)."""
    if not s or a <= 0: return y
    parts = [p.strip() for p in s.split(' · ')]; lines = []
    if len(parts) > 1 and len(parts[0]) <= 2: parts = [parts[0] + ' · ' + parts[1]] + parts[2:]
    for p_ in parts: lines += wrap(p_, 'anton', size, maxw)
    def pack(sz):                                                      # mai multe parti pe acelasi rand, fara separator la capat de rand
        out = []; cur = ''
        for p_ in parts:
            cand = (cur + '  ·  ' + p_) if cur else p_
            if font('anton', sz).measureText(cand) <= maxw: cur = cand
            else:
                if cur: out.append(cur)
                w_ = wrap(p_, 'anton', sz, maxw); out += w_[:-1]; cur = w_[-1]
        if cur: out.append(cur)
        return out
    if len(lines) > 3: lines = pack(size)
    if len(lines) > 3: size = 42; lines = pack(size)
    lh = size * 1.18
    for i, ln in enumerate(lines[:4]): text(c, ln, x, y + i * lh, 'anton', size, YEL if i == 0 else WHITE, a)
    return y + len(lines[:4]) * lh
def title_wide(c, s, a=1.0, x=48.0, y=172.0, maxw=1820.0, size=56):
    if not s or a <= 0: return
    parts = [p.strip() for p in s.split(' · ')]; ft = font('anton', size)
    full = '  ·  '.join(parts); wtot = ft.measureText(full)
    if wtot > maxw: size = int(size * maxw / wtot); ft = font('anton', size)
    xx = x
    for i, p_ in enumerate(parts):
        if i: xx += text(c, '  ·  ', xx, y, 'anton', size, GREY, a)
        xx += text(c, p_, xx, y, 'anton', size, YEL if (i == 0 or (i == 1 and len(parts[0]) <= 2)) else WHITE, a)
def chunks1(s, size, maxw, maxc=60):
    """bucatile de subtitrare; cele care nu incap pe un rand sunt impartite in doua, la spatiul cel mai apropiat de mijloc."""
    out = []
    for x in chunks(s, maxc):
        ks = [k for k in range(len(x)) if x[k] == ' ']
        if font('sb', size).measureText(x) <= maxw or not ks: out.append(x); continue
        k = min(ks, key=lambda q: abs(q - len(x) // 2)); out += [x[:k], x[k + 1:]]
    return out
def subtitle2(c, s, u, cy=1003.0, maxw=1400.0, size=38):
    ch = chunks1(s, size, maxw); tot = sum(len(x) for x in ch); acc = 0.0; cur = ch[-1]
    for x in ch:
        f = len(x) / tot
        if u < acc + f: cur = x; break
        acc += f
    lines = wrap(cur, 'sb', size, maxw); lh = size * 1.22; y = cy - (len(lines) - 1) * lh
    wmax = max(font('sb', size).measureText(l) for l in lines)
    rrect(c, 960 - wmax / 2 - 24, y - size - 4, wmax + 48, lh * len(lines) + 20, 14, (6, 8, 12), 0.66)
    for i, l in enumerate(lines): text(c, l, 960, y + i * lh, 'sb', size, WHITE, 1.0, 'c')
def background2(c):
    sh = skia.GradientShader.MakeLinear([(0, 0), (0, FH)], [col((17, 22, 30)), col((9, 12, 17))])
    p = skia.Paint(); p.setShader(sh); c.drawRect(skia.Rect.MakeWH(FW, FH), p)
    sh = skia.GradientShader.MakeRadial((620, 520), 1000, [col((32, 43, 60), 0.55), col((9, 12, 17), 0.0)])
    p = skia.Paint(); p.setShader(sh); c.drawRect(skia.Rect.MakeWH(FW, FH), p)
def chrome2(c, chap_label, prog, chaps, flags=(), wm=True):
    x0, x1, y = 48.0, 1872.0, 36.0
    c.drawLine(x0, y, x1, y, paint((60, 70, 84), 1.0, 5)); c.drawLine(x0, y, x0 + (x1 - x0) * clamp(prog), y, paint(YEL, 1.0, 5))
    for f in chaps[1:]:
        xx = x0 + (x1 - x0) * f; c.drawLine(xx, y - 7, xx, y + 7, paint((16, 21, 29), 1.0, 4, cap=False))
    text(c, chap_label, 48, 84, 'xb', 24, GREY, 1.0)
    fx = 1872.0
    for f in flags:
        w = font('b', 20).measureText(f) + 22; fx -= w
        rrect(c, fx, 60, w, 34, 6, (20, 24, 31), 0.85); rrect(c, fx, 60, w, 34, 6, GREY, 0.7, 1.5)
        text(c, f, fx + 11, 84, 'b', 20, (200, 206, 214), 1.0, shadow=False); fx -= 12
    if wm:
        w2 = font('anton', 40).measureText('DOCTOR'); w1 = font('anton', 40).measureText('TURBO ')
        text(c, 'TURBO ', 1872 - w1 - w2, 1058, 'anton', 40, WHITE, 0.92); text(c, 'DOCTOR', 1872 - w2, 1058, 'anton', 40, YEL, 0.92)
        text(c, 'MODEL 3D RECONSTRUIT', 48, 1054, 'b', 18, (120, 128, 140), 0.9, shadow=False)
def inset(c, rect, fn, a=1.0, title=None, r=22, border=YEL, bg=(20, 26, 35)):
    if a <= 0: return
    x, y, w, h = rect
    c.saveLayerAlpha(skia.Rect.MakeXYWH(x - 6, y - 6, w + 12, h + 12), int(255 * clamp(a)))
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)
    c.save(); c.clipRRect(rr, True); c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), paint(bg))
    fn(rect); c.restore(); c.drawRRect(rr, paint(border, 1.0, 3))
    if title:
        w2 = font('b', 20).measureText(title) + 24; rrect(c, x + 12, y + 12, w2, 34, 8, (10, 13, 18), 0.9); text(c, title, x + 24, y + 37, 'b', 20, border, shadow=False)
    c.restore()
def tile(c, rect, fn, cap, a=1.0, border=YEL):
    inset(c, rect, fn, a, border=border)
    if a > 0:
        x, y, w, h = rect; c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), 22, 22), True)
        c.drawRect(skia.Rect.MakeXYWH(x, y + h - 52, w, 52), paint((10, 13, 18), 0.88 * a)); c.restore()
        text(c, cap, x + w / 2, y + h - 17, 'b', 22, WHITE, a, 'c', shadow=False)

def stage_frame(c, rect=ST_S, a=1.0):
    """fundalul si chenarul discret al scenei din stanga."""
    x, y, w, h = rect; rrect(c, x, y, w, h, 18, (12, 16, 23), 0.55 * a); rrect(c, x, y, w, h, 18, (46, 56, 70), 0.9 * a, 1.5)
