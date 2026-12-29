"""Core for the "turbine hibride" schematic part: the Blender section layers of tools/blender_turbo_lagare
(stock turbo) + an oversized compressor wheel made from the same loop frames (wheel silhouette scaled about its back face).
World space = pixels of the T1 plate (2160 x 2160), as in comp.py."""
import os, sys, math
os.environ.setdefault('FMT', 'V'); os.environ.setdefault('VAR', 'A'); os.environ['CLEAN'] = '1'
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
_COMP = os.path.join(HERE, '..', 'blender_turbo_lagare', 'comp')     # comp.py + fk.py; layers: tar xf ../blender_turbo_lagare/layers.tar
if os.path.isdir(_COMP): sys.path.insert(0, _COMP)
import numpy as np, skia, cv2
import comp as K
from fk import *

W, H = 1080, 1920
SAMP = K.SAMP
proj = K.proj
C_AIR, C_GAS, Y, WHT = '#6ec6ff', '#ff7a30', '#ffc21a', '#ffffff'
RED, GRN, CY = '#ff4b4b', '#3ddc84', '#5ad1ff'

# ---------------------------------------------------------------- compressor wheel silhouette (body of revolution)
# hub/shroud meridional lines as in comp.c_mid(): x -66 .. -40.5, tip radius 18 (inducer) .. 25 (exducer); nut in front
def wheel_profile():
    pts = [(-73.5, 3.2), (-70.5, 5.6), (-66.6, 5.8), (-66.0, 18.2)]
    for k in range(1, 13):
        t = k / 12
        pts.append((-66.0 + 21.5 * math.sin(t * math.pi / 2), 25.0 - 7.0 * math.cos(t * math.pi / 2) + 0.35))
    pts += [(-41.2, 25.5), (-40.2, 25.5)]
    return pts


PIV3 = (-40.2, 0.0, 0.0)           # back face centre: the wheel grows from here (towards the inlet and outwards)
PIV = proj(PIV3)


def ring_pts(x, r, n=72):
    return [proj((x, r * math.cos(a), r * math.sin(a))) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def silhouette_mask(scale=1.0, dens=2, off=(0, 0), shape=None, grow=0.0):
    """filled union of the projected circles of the revolved profile, in an image of `dens` x world px."""
    prof = wheel_profile(); m = np.zeros(shape, np.uint8)
    dense = []
    for (x0, r0), (x1, r1) in zip(prof, prof[1:]):
        for f in np.linspace(0, 1, 6, endpoint=False): dense.append((x0 + (x1 - x0) * f, r0 + (r1 - r0) * f))
    dense.append(prof[-1])
    prev = None
    for x, r in dense:
        q = np.array(ring_pts(x, r + grow))
        q = (PIV + (q - PIV) * scale) * dens - np.array(off)
        if prev is not None:
            hull = cv2.convexHull(np.vstack([prev, q]).astype(np.float32)).astype(np.int32)
            cv2.fillConvexPoly(m, hull, 255)
        prev = q
    return m


def silhouette_path(scale=1.0, grow=0.0):
    """outline of the silhouette in world px (skia path), from the mask contour."""
    x0, y0 = K.CROPS['LC'][:2]; shape = (1124 + 400, 1027 + 400)
    m = silhouette_mask(scale, 2, (x0 - 200, y0 - 200), shape, grow)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=cv2.contourArea)[:, 0, :].astype(np.float32)
    c = cv2.approxPolyDP(c, 0.8, True)[:, 0, :]
    pts = [((x + x0 - 200) / 2, (y + y0 - 200) / 2) for x, y in c]
    return path_of(pts, close=True), pts


_WH = {}


def wheel_cut(k):
    """loop frame k of the compressor wheel, cut to the wheel silhouette (alpha), LC density."""
    if k not in _WH:
        a = K._read(f'LC_{k:02d}'); x0, y0 = K.CROPS['LC'][:2]
        m = silhouette_mask(1.0, 2, (x0, y0), a.shape[:2])
        m = cv2.GaussianBlur(m, (0, 0), 1.6).astype(np.float32) / 255
        b = a.copy(); b[..., 3] = (b[..., 3].astype(np.float32) * m).astype(np.uint8)
        _WH[k] = K._sk(b)
    return _WH[k]


_SIL = {}


def sil(scale, grow=0.0):
    k = (round(scale, 3), round(grow, 2))
    if k not in _SIL: _SIL[k] = silhouette_path(*k)
    return _SIL[k]


# ---------------------------------------------------------------- views
def view_rect(pts3, rect):
    q = np.array(K.projs(pts3)); x0, y0 = q.min(0); x1, y1 = q.max(0)
    sx0, sy0, sx1, sy1 = rect
    z = min((sx1 - sx0) / (x1 - x0), (sy1 - sy0) / (y1 - y0))
    return z, (x0 + x1) / 2 - ((sx0 + sx1) / 2 - W / 2) / z, (y0 + y1) / 2 - ((sy0 + sy1) / 2 - H / 2) / z


def view_px(b, rect):
    x0, y0, x1, y1 = b; sx0, sy0, sx1, sy1 = rect
    z = min((sx1 - sx0) / (x1 - x0), (sy1 - sy0) / (y1 - y0))
    return z, (x0 + x1) / 2 - ((sx0 + sx1) / 2 - W / 2) / z, (y0 + y1) / 2 - ((sy0 + sy1) / 2 - H / 2) / z


def to_screen(V, p):
    z, cx, cy = V
    return (p[0] - cx) * z + W / 2, (p[1] - cy) * z + H / 2


def S3(V, p3): return to_screen(V, proj(p3))
def SA(V, key): return to_screen(V, K.INFO['anch'][key][:2])


# ---------------------------------------------------------------- the turbo
def loop_idx(n, period, ang):
    return int(math.floor((ang % period) / 6.0 + 1e-6)) % n


def draw_turbo(c, V, ang, hyb=0.0, flow=1.0, air=1.0, gas=1.0, t=0.0, shake=(0, 0), bore=0.0, dim=0.0):
    """ang = rotor angle (deg); hyb = 0 stock .. 1 oversized wheel (scale 1 .. HK); bore = 0..1 highlight of the bored housing."""
    z, cx, cy = V
    c.save(); c.translate(W / 2 + shake[0], H / 2 + shake[1]); c.scale(z, z); c.translate(-cx, -cy)
    K.draw_img(c, 'T1_A', 1.0, 0, 0)
    x0, y0 = K.CROPS['T2'][:2]; K.draw_img(c, 'T2_A', 0.5, x0 / 2, y0 / 2, fe=40)
    kc = loop_idx(10, 60.0, ang); kt = loop_idx(6, 36.0, ang)
    for key, k in (('LC', kc), ('LT', kt)):
        x0, y0 = K.CROPS[key][:2]
        K.draw_img(c, f'{key}_{k:02d}', 0.5, x0 / 2, y0 / 2, fe=22, excl=K.bearing_excl)
    if z > 1.1:
        x0, y0 = K.CROPS['T3'][:2]; K.draw_img(c, 'T3_A', 0.25, x0 / 4, y0 / 4, alpha=ramp(z, 1.1, 0.6), fe=60)
    if hyb > 0.002:
        s = 1 + (HK - 1) * hyb
        # the bored pocket: dark clearance just outside the bigger wheel
        pth, _ = sil(s, 1.1)
        c.drawPath(pth, P('#05080d', 0.92 * min(1, hyb * 3)))
        if bore > 0.01:
            c.drawPath(pth, P(RED, 0.9 * bore, stroke=3.2 / z, pe=skia.DashPathEffect.Make([9 / z, 7 / z], t * 30 / z)))
        x0, y0 = K.CROPS['LC'][:2]
        c.save(); c.translate(PIV[0], PIV[1]); c.scale(s, s); c.translate(-PIV[0], -PIV[1])
        c.translate(x0 / 2, y0 / 2); c.scale(0.5, 0.5); c.drawImage(wheel_cut(kc), 0, 0, SAMP, skia.Paint()); c.restore()
    if dim > 0.01:
        c.drawRect(skia.Rect.MakeLTRB(0, 0, 2160, 2160), P('#060b14', dim))
    c.restore()


HK = 1.17


def draw_flows(c, V, t, air=1.0, gas=1.0, v_air=1.0, v_gas=1.0, n_air=1.0, r=2.6):
    z, cx, cy = V
    c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-cx, -cy)
    for k in K.PATHS:
        if k.startswith('air') and air > 0.01:
            K.flow_dots(c, k, t + h01(sum(map(ord, k)) % 97) * 3, 300 * v_air, 40 / n_air, C_AIR, air * 0.9, r, z)
        elif k.startswith('gas') and gas > 0.01:
            K.flow_dots(c, k, t + h01(sum(map(ord, k)) % 89) * 3, 340 * v_gas, 42, C_GAS, gas * 0.9, r, z)
    c.restore()


def background(c, t):
    c.drawRect(skia.Rect.MakeWH(W, H), P(shader=lin(0, 0, 0, H, ['#0e1a2c', '#060b14'])))
    cx, cy = W / 2, H * 0.45; R = H * 0.62
    c.drawCircle(cx, cy, R, P(shader=rad(cx, cy, R, [skia.Color4f(.13, .21, .34, .55).toColor(), skia.Color4f(0, 0, 0, 0).toColor()])))
    g = P('#e8edf3', 0.035, stroke=2)
    for i in range(0, 11): c.drawLine(i * 108, 0, i * 108, H, g)
    for j in range(0, 19): c.drawLine(0, j * 108 - 12, W, j * 108 - 12, g)
