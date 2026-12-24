"""3D close-up shots: Blender frames of the compressor section (shot.py) + background of the Turbo Doctor 3D films + air, object, impacts."""
import os, sys, math, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from pb_lib import W, H, FONTS, B3D
import cam3d as c3
O3, FD = B3D, FONTS
AIR = (110, 198, 255)
_c = {}


def make_bg(header):
    key = ('bg', header)
    if key in _c: return _c[key]
    top = np.array([0x0e, 0x1a, 0x2c], np.float32); bot = np.array([0x06, 0x0b, 0x14], np.float32)
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]; col = top * (1 - yy) + bot * yy
    q = 4; Y, X = np.mgrid[0:H // q, 0:W // q].astype(np.float32) * q; R = max(W, H) * 0.62
    a = np.clip(1 - np.hypot(X - W / 2, Y - H * 0.45) / R, 0, 1) * 0.55
    a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32) / 255
    arr = col[:, None, :] * (1 - a[..., None]) + np.array([.13, .21, .34], np.float32) * 255 * a[..., None]
    im = Image.fromarray(np.clip(arr + .5, 0, 255).astype(np.uint8)).convert('RGBA')
    # watermark rows, as in tools/blender_turbo_lagare/comp/comp.py background()
    f = ImageFont.truetype(FD + 'Anton_400Regular.ttf', 58); s = 'TURBO DOCTOR'; w = f.getlength(s) + 120; ox, oy = 1700, 1900
    mw = Image.new('L', (W + 2 * ox, H + 2 * oy), 0); my = Image.new('L', mw.size, 0); dw, dy = ImageDraw.Draw(mw), ImageDraw.Draw(my)
    for row in range(-16, 26):
        sh = (row % 2) * w / 2
        for k in range(-4, 9):
            (dy if (row + k) % 3 == 0 else dw).text((-600 + k * w + sh + ox, row * 110 + oy), s, font=f, fill=255, anchor='ls')
    for m, colr, al in ((mw, (255, 255, 255), .04), (my, (255, 194, 26), .052)):
        m = m.rotate(20, resample=Image.BICUBIC, center=(W / 2 + ox, H / 2 + oy)).crop((ox, oy, ox + W, oy + H))
        lay = Image.new('RGBA', (W, H), colr + (0,)); lay.putalpha(m.point(lambda v: int(v * al))); im.alpha_composite(lay)
    _c[key] = im; return im


def put_header(im, header):
    """small label of the 3D films, top right, on the finished RGB frame."""
    if not header: return im
    key = ('hd', header)
    if key not in _c:
        lay = Image.new('RGBA', (W, 110), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); f = ImageFont.truetype(FD + 'Montserrat_800ExtraBold.ttf', 22)
        w = d.textlength(header, font=f); d.rounded_rectangle([W - 60 - w - 16, 36, W - 44, 76], 10, fill=(6, 11, 20, 150)); d.text((W - 60, 64), header, font=f, fill=(255, 255, 255, 170), anchor='rs')
        _c[key] = lay
    im = im.convert('RGBA'); im.alpha_composite(_c[key], (0, 0)); return im.convert('RGB')


def wheel(k):
    k %= 20
    if ('w', k) not in _c: _c[('w', k)] = Image.open(f'{O3}/slow_{k:03d}.png').convert('RGBA')
    return _c[('w', k)]


def still(name):
    if ('s', name) not in _c: _c[('s', name)] = Image.open(f'{O3}/{name}.png').convert('RGBA')
    return _c[('s', name)]


def sprite(kind):
    """the berry rendered alone (shot.py berry) as a small sprite; 'stone' = the same shape in neutral grey-brown."""
    if ('sp', kind) in _c: return _c[('sp', kind)]
    b = Image.open(f'{O3}/berry.png').convert('RGBA'); J = json.load(open(f'{O3}/berry.json')); cx, cy = J['c'][0], J['c'][1]; r = 52
    sp = b.crop((round(cx) - r, round(cy) - r, round(cx) + r, round(cy) + r))
    if kind == 'stone':
        a = sp.getchannel('A'); g = sp.convert('L'); g = Image.eval(g, lambda v: min(255, int(v * 1.55 + 22)))
        sp = Image.merge('RGBA', (Image.eval(g, lambda v: min(255, int(v * 1.02))), Image.eval(g, lambda v: int(v * .95)), Image.eval(g, lambda v: int(v * .84)), a))
    _c[('sp', kind)] = sp; return sp


def paste_sprite(fr, sp, x, y, scale=1.0, alpha=1.0, rot=0.0):
    s = sp
    if rot: s = s.rotate(rot, resample=Image.BICUBIC)
    if abs(scale - 1) > 1e-3: s = s.resize((max(2, round(sp.width * scale)), max(2, round(sp.height * scale))), Image.LANCZOS)
    if alpha < 1: s = s.copy(); s.putalpha(s.getchannel('A').point(lambda v: int(v * alpha)))
    fr.alpha_composite(s, (round(x - s.width / 2), round(y - s.height / 2))) if 0 <= round(x - s.width / 2) and 0 <= round(y - s.height / 2) and round(x + s.width / 2) < W and round(y + s.height / 2) < H else _clip_paste(fr, s, x, y)


def _clip_paste(fr, s, x, y):
    x0, y0 = round(x - s.width / 2), round(y - s.height / 2); cx0, cy0 = max(0, x0), max(0, y0); cx1, cy1 = min(W, x0 + s.width), min(H, y0 + s.height)
    if cx1 <= cx0 or cy1 <= cy0: return
    fr.alpha_composite(s.crop((cx0 - x0, cy0 - y0, cx1 - x0, cy1 - y0)), (cx0, cy0))


_rng = np.random.RandomState(7)
PART = [dict(rho=float(_rng.uniform(2.5, 15.5)), al=float(_rng.uniform(0, 2 * math.pi)), ph=float(_rng.uniform(0, 1))) for _ in range(34)]


def air(d, t, speed=70.0, dash=.12, x0=-196.0, x1=-70.0, alpha=1.0, wide=6, pj=None):
    """air dashes flowing along the inlet into the wheel (x0 -> x1 mm), drawn on ImageDraw d (RGBA overlay)."""
    L = x1 - x0; pj = pj or c3.proj
    for p in PART:
        u = (t * speed / L + p['ph']) % 1.0
        pts = []
        for du in (0.0, -dash * speed / L):
            x = x0 + (u + du) * L
            if x < x0: x = x0
            k = 1 + 0.75 * min(1.0, max(0.0, (-112 - x) / 80.0)); rho = p['rho'] * k
            pts.append(pj((x, rho * math.cos(p['al']), rho * math.sin(p['al'])))[:2])
        a = min(1.0, u / .12) * min(1.0, (1 - u) / .10) * alpha
        if a <= 0.02: continue
        d.line(pts, fill=AIR + (int(70 * a),), width=wide + 6); d.line(pts, fill=(200, 235, 255, int(235 * a)), width=wide)


def flash(fr, x, y, k, col=(255, 236, 170), R=95):
    """impact flash, k = frames since the hit (0..6)."""
    if k < 0 or k > 6: return
    p = k / 6.0; r = R * (.45 + .75 * p); a = (1 - p) ** 1.4
    g = Image.new('L', (64, 64), 0); gd = ImageDraw.Draw(g)
    for i in range(32, 0, -1): gd.ellipse([32 - i, 32 - i, 32 + i, 32 + i], fill=int(255 * (1 - i / 32) ** 1.6))
    g = g.resize((round(2 * r), round(2 * r)), Image.BILINEAR)
    lay = Image.new('RGBA', g.size, col + (0,)); lay.putalpha(g.point(lambda v: int(v * a))); _clip_paste(fr, lay, x, y)
    d = ImageDraw.Draw(fr)
    for i in range(7):   # sparks
        ang = i * 2.399 + 0.6; r0 = 14 + 70 * p; r1 = r0 + 26 * (1 - p) + 6
        d.line([(x + r0 * math.cos(ang), y + r0 * math.sin(ang)), (x + r1 * math.cos(ang), y + r1 * math.sin(ang))], fill=(255, 244, 200, int(255 * a)), width=4)


def nick(d, x, y, age, big=1.0):
    """mark left on a blade edge after a hit: small red notch with a soft ring that settles."""
    p = min(1.0, age / 8.0); r = (11 + 10 * (1 - p)) * big
    d.ellipse([x - r - 5, y - r - 5, x + r + 5, y + r + 5], outline=(0, 0, 0, 120), width=5)
    d.ellipse([x - r, y - r, x + r, y + r], outline=(255, 75, 75, 255), width=5)
    d.ellipse([x - 5 * big, y - 5 * big, x + 5 * big, y + 5 * big], fill=(255, 75, 75, 255))


def zoom2d(im, z, cx, cy):
    """2D push-in of a finished frame around (cx, cy)."""
    if abs(z - 1) < 1e-4: return im
    w, h = W / z, H / z; x0 = min(max(0.0, cx - w * cx / W), W - w); y0 = min(max(0.0, cy - h * cy / H), H - h)
    return im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))


def zpt(p, z, cx, cy):
    w, h = W / z, H / z; x0 = min(max(0.0, cx - w * cx / W), W - w); y0 = min(max(0.0, cy - h * cy / H), H - h)
    return [(p[0] - x0) * z, (p[1] - y0) * z]


# ---------------- shots ----------------
OBJ_YZ = (3.0, -14.0)                      # where the object sits in the inlet cross-section (mm from the axis)
OBJ_S = (math.hypot(*OBJ_YZ) - 6) / 12      # span position on the leading edge
HIT_ANG = (math.degrees(math.atan2(OBJ_YZ[1], OBJ_YZ[0])) + math.degrees(0.05 * OBJ_S)) % 60   # wheel angle (mod 60) at which a leading edge reaches the object


def k0_for(first_hit_frame):
    """wheel frame offset so that a leading edge reaches the object at `first_hit_frame` (3 deg per frame)."""
    return (round(HIT_ANG / 3.0) - first_hit_frame) % 20


def blade_at_hit(phi):
    return round(((math.degrees(math.atan2(OBJ_YZ[1], OBJ_YZ[0])) + math.degrees(0.05 * OBJ_S)) - phi) / 60.0) % 6


def shot_hits(i, n, first_hit, kind, header, hits_max=6, zoom=(1.0, 1.05), obj_from=-192.0, frag=False, t_air=0.0):
    """slow motion: the object comes in with the air; every leading edge that passes strikes it. Returns frame + tracks."""
    k0 = k0_for(first_hit); phi = 3.0 * (i + k0)
    fr = make_bg(None).copy(); fr.alpha_composite(wheel(i + k0))
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    air(d, t_air + i / 30.0)
    hits = [first_hit + 20 * q for q in range(hits_max) if first_hit + 20 * q < n]
    done = [h for h in hits if h <= i]
    # object position
    if i < first_hit:
        u = i / max(1, first_hit); e = 1 - (1 - u) ** 1.6; x = obj_from + (-70.2 - obj_from) * e; wob = 0.0
    else:
        since = i - done[-1]; x = -70.2 - 3.2 * math.exp(-since / 5.0) * math.sin(min(1.0, since / 6.0) * math.pi) - 1.2 * math.exp(-since / 9.0); wob = 1.0
    oy = OBJ_YZ[0] + (0.5 * math.sin(i * .21) if wob else 1.2 * math.sin(i * .11)); oz = OBJ_YZ[1] + (0.4 * math.cos(i * .17) if wob else 1.0 * math.cos(i * .09))
    P3 = (x, oy, oz); sx, sy, _ = c3.proj(P3); sc = c3.px_per_mm(P3) / c3.px_per_mm((-74.0, 0.0, -10.0))
    shrink = 1.0 - (0.07 * len(done) if frag else 0.0)
    # nicks on the blades already hit (they turn with the wheel)
    for q, h in enumerate(done):
        j = blade_at_hit(3.0 * (h + k0)); px, py, _ = c3.proj(c3.le_point(j, OBJ_S, phi)); nick(d, px, py, i - h)
    fr.alpha_composite(ov)
    paste_sprite(fr, sprite(kind), sx, sy, sc * shrink, 1.0, rot=(i * 7.0) % 360)
    hx, hy, _ = c3.proj((-66.0, OBJ_YZ[0], OBJ_YZ[1]))
    for h in done:
        flash(fr, (sx + hx) / 2, (sy + hy) / 2, i - h)
        if frag:   # bits of the berry fly off
            dd = ImageDraw.Draw(fr); a = i - h
            if a <= 16:
                for q in range(6):
                    ang = q * 1.05 + h * .7; r = 10 + a * (5.5 + q % 3); al = int(255 * max(0, 1 - a / 16.0)); rr = 4 - a * .12
                    dd.ellipse([sx + r * math.cos(ang) - rr, sy + r * math.sin(ang) - rr, sx + r * math.cos(ang) + rr, sy + r * math.sin(ang) + rr], fill=(150, 20, 30, al))
    u = i / max(1, n - 1); z = zoom[0] + (zoom[1] - zoom[0]) * (u * u * (3 - 2 * u)); ZC = (570.0, 880.0)
    out = put_header(zoom2d(fr.convert('RGB'), z, *ZC), header)
    return out, dict(obj=zpt((sx, sy), z, *ZC), hit=zpt((hx, hy), z, *ZC), wheel=zpt(c3.proj((-66.0, 0, 0))[:2], z, *ZC), inlet=zpt(c3.proj((-150.0, 0, 0))[:2], z, *ZC))


def shot_fast(i, n, header):
    fr = make_bg(None).copy(); fr.alpha_composite(still('fast'))
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); air(d, i / 30.0, speed=520.0, dash=.05, wide=4); fr.alpha_composite(ov)
    jx = 1.6 * math.sin(i * 2.1) + 1.1 * math.sin(i * 3.7); jy = 1.4 * math.cos(i * 2.6)
    u = i / max(1, n - 1); z = 1.03 + .05 * u
    out = put_header(zoom2d(fr.convert('RGB'), z, 570.0 + jx * 4, 880.0 + jy * 4), header)
    return out, dict(wheel=zpt(c3.proj((-66.0, 0, 0))[:2], z, 570.0, 880.0))


def shot_hero(i, n, header):
    """the berry in front of the wheel (its own closer render, hero.png + hero.json)."""
    J = json.load(open(f'{O3}/hero.json')) if 'hj' not in _c else _c['hj']; _c['hj'] = J
    fr = make_bg(None).copy(); fr.alpha_composite(still('hero'))
    C = J['cam']; cc, r, u_, dd = (np.array(C[k], float) for k in 'crud')
    def pj(p3):
        q = np.asarray(p3, float) - cc; zc = q @ dd
        return (C['W'] / 2 + C['f_px'] * (q @ r) / zc, C['H'] / 2 - C['f_px'] * (q @ u_) / zc, zc)
    bx, by, _ = pj((-75.0, -5.0, -7.0))
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); air(d, 2.0 + i / 30.0, speed=26.0, dash=.5, x1=-78.0, alpha=.8, wide=7, pj=pj); fr.alpha_composite(ov)
    u = i / max(1, n - 1); z = 1.0 + .10 * (u * u * (3 - 2 * u))
    out = put_header(zoom2d(fr.convert('RGB'), z, bx, by), header)
    return out, dict(berry=zpt((bx, by), z, bx, by))
