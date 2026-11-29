"""Compositing of the AdBlue parts (skia-python + numpy + OpenCV): dark background with the faint Turbo Doctor mark, the Blender plates
(../out/<part>_<shot>.png, RGBA), numbered markers on the parts with a legend, titles; clean stills, labelled boards and a short clip.

  python3 comp.py --stills            -> stills/*.jpg   (no texts: background + plate + "MODEL 3D RECONSTRUIT", native framing)
  python3 comp.py --boards            -> boards/*.jpg   (title, numbered markers, legend; the plate is fitted between title and legend)
  python3 comp.py --png 12.5,30       -> proof/f_<t>.png (frames of the clip)
  python3 comp.py --out clip.mp4      -> the presentation clip (9:16, 30 fps)
"""
import os, sys, json, math, subprocess
import numpy as np, cv2, skia
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fk import *

HERE = os.path.dirname(os.path.abspath(__file__)); OUTD = os.path.join(HERE, '..', 'out')
W, H, FPS = 1080, 1920, 30
Y, WHT, BG = '#ffc21a', '#ffffff', '#0a1220'
NOTE = 'MODEL 3D RECONSTRUIT'
CLEAN = False

# ------------------------------------------------------------------ texts (Romanian)
PARTS = {
    'inj': ('INJECTORUL DE ADBLUE', 'supapă electromagnetică cu două orificii, răcită cu lichid de răcire'),
    'tank': ('REZERVORUL DE ADBLUE', 'cu unitatea de alimentare: filtru, încălzire, senzori, pompe'),
    'nox': ('SENZORUL NOx', 'sonda cu element ceramic, cablul și unitatea de comandă'),
}
ITEMS = {   # (part, shot): [(anchor, text)]
    ('inj', 'ext'): [('inlet', 'Intrare AdBlue (de la pompă, 5–6,5 bar)'), ('conn', 'Mufa electrică (comandă de la calculatorul motorului)'),
                     ('spig', 'Racordurile lichidului de răcire'), ('jacket', 'Cămașa de răcire (inox)'), ('flange', 'Flanșa de fixare pe eșapament'),
                     ('tip', 'Vârful cu cele două orificii')],
    ('inj', 'sec'): [('inlet', 'Intrare AdBlue'), ('filter', 'Filtru'), ('coil', 'Bobina (electromagnetul)'), ('core', 'Miezul fix'),
                     ('spring', 'Arcul care ține acul închis'), ('arm', 'Armătura: trasă de bobină, ridică acul'), ('needle', 'Acul'),
                     ('coolant', 'Lichid de răcire, în jurul supapei'), ('pins', 'Contactele mufei'), ('ball', 'Scaunul: bila acului închide orificiile')],
    ('inj', 'sec_mnt'): [('clamp', 'Clema de fixare'), ('gasket', 'Garnitura'), ('funnel', 'Pâlnia spre amestecător'),
                         ('spray', 'Două jeturi fine de AdBlue, în gazele de evacuare')],
    ('inj', 'tip'): [('ball', 'Bila acului, pe scaun'), ('holes', 'Cele două orificii de pulverizare'), ('spray', 'Jeturile de AdBlue')],
    ('tank', 'ext'): [('cap', 'Bușonul albastru'), ('head', 'Gura de umplere (inel magnetic pentru pistoalele de AdBlue)'), ('hose', 'Țeava de umplere'),
                      ('shell', 'Rezervorul din plastic, circa 13 litri'), ('tab', 'Prinderile pe caroserie')],
    ('tank', 'sec'): [('cap', 'Bușonul (cu membrană de aerisire)'), ('flap', 'Clapeta antiretur de la umplere'), ('baffle', 'Perete împotriva valurilor'),
                      ('level', 'Nivelul de AdBlue'), ('duct', 'Tubul senzorului de nivel'), ('module', 'Modulul cu pompe, sub rezervor'),
                      ('line', 'Spre conducta încălzită și injector')],
    ('tank', 'unit'): [('duct', 'Tubul pentru ultrasunete (undele urcă până la suprafață)'), ('heater', 'Încălzitorul (PTC) din jurul sorbului'),
                       ('ptc', 'Elementul de încălzire'), ('ntc', 'Senzorul de temperatură'), ('transd', 'Senzorul de nivel cu ultrasunete'),
                       ('filter', 'Filtrul'), ('bayonet', 'Inelul de fixare în rezervor')],
    ('tank', 'pump'): [('pump1', 'Pompa de AdBlue: bobină, piston, membrană'), ('pump2', 'Pompa de retur: golește conducta la oprire'),
                       ('outlet', 'Ieșirea spre conducta încălzită'), ('conn', 'Mufa electrică'), ('module', 'Modulul de pompare')],
    ('nox', 'ext'): [('cu', 'Unitatea de comandă a senzorului'), ('conn', 'Mufa (alimentare și CAN)'), ('cable', 'Cablul, legat definitiv de sondă'),
                     ('hex', 'Hexagon de 22 mm'), ('thread', 'Filet M20 × 1,5 (uns din fabrică)'), ('otube', 'Tubul de protecție, cu găuri pentru gaze')],
    ('nox', 'sec'): [('grommet', 'Garnitura cablului'), ('clips', 'Contactele elementului'), ('ins', 'Izolatori ceramici'), ('talc', 'Etanșarea (talc presat)'),
                     ('elem', 'Elementul ceramic din zirconiu (încălzit electric)'), ('itube', 'Tubul de protecție interior'),
                     ('otube', 'Tubul de protecție exterior')],
    ('nox', 'cell'): [('c_db1', 'Bariera de difuzie: gazele intră încet'), ('c_ch1', 'Camera 1: oxigenul este pompat afară'),
                      ('c_eout', 'Electrozii pompei de oxigen'), ('c_db2', 'A doua barieră de difuzie'), ('c_ch2', 'Camera 2: NOx se desface în azot și oxigen'),
                      ('c_emeas', 'Electrodul de măsurare: curentul lui = cât NOx'), ('c_air', 'Aer de referință'), ('c_heat', 'Încălzitorul')],
}
CAPTIONS = {('nox', 'cell'): 'Schemă mărită a vârfului elementului (nu la scară)'}


# ------------------------------------------------------------------ plates
_PL = {}


def plate(part, shot):
    k = (part, shot)
    if k not in _PL:
        a = cv2.imread(os.path.join(OUTD, f'{part}_{shot}.png'), cv2.IMREAD_UNCHANGED)
        if a.dtype == np.uint16: a = ((a.astype(np.float32) + 128.0) / 257.0).astype(np.uint8)
        a = cv2.cvtColor(a, cv2.COLOR_BGRA2RGBA)
        if a.shape[1] != W: a = cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA)
        ys, xs = np.where(a[:, :, 3] > 8)
        bb = (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else (0, 0, W, H)
        _PL[k] = (skia.Image.fromarray(np.ascontiguousarray(a), colorType=skia.ColorType.kRGBA_8888_ColorType, alphaType=skia.AlphaType.kUnpremul_AlphaType), bb)
    return _PL[k]


_INFO = {}


def anchors(part, shot):
    if part not in _INFO: _INFO[part] = json.load(open(os.path.join(OUTD, f'{part}_info.json')))
    return _INFO[part][shot]


def fit(bb, box):
    """scale + offset that fits the plate's content bbox into box (x0, y0, x1, y1), never enlarging more than 1.25x."""
    x0, y0, x1, y1 = bb; bw, bh = x1 - x0, y1 - y0
    s = min((box[2] - box[0]) / bw, (box[3] - box[1]) / bh, 1.25)
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    return s, cx - s * (x0 + x1) / 2, cy - s * (y0 + y1) / 2


def draw_plate(c, part, shot, a=1.0, xf=(1.0, 0.0, 0.0)):
    img, _ = plate(part, shot); s, ox, oy = xf
    c.save(); c.translate(ox, oy); c.scale(s, s)
    p = skia.Paint(AntiAlias=True); p.setAlphaf(a)
    c.drawImageRect(img, skia.Rect.MakeWH(W, H), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), p)
    c.restore()


# ------------------------------------------------------------------ background, mark, note
def background(c, t):
    c.drawRect(skia.Rect.MakeWH(W, H), P(shader=lin(0, 0, 0, H, ['#0e1a2c', '#060b14'])))
    cx, cy = W / 2, H * 0.45; R = max(W, H) * 0.62
    c.drawCircle(cx, cy, R, P(shader=rad(cx, cy, R, [skia.Color4f(.13, .21, .34, .55).toColor(), skia.Color4f(0, 0, 0, 0).toColor()])))
    c.save(); c.rotate(-20, W / 2, H / 2)
    f = font('anton', 58); s = 'TURBO DOCTOR'; w = f.measureText(s) + 120; off = (t * 9) % w
    for row in range(-16, 26):
        yy = row * 110; sh = (row % 2) * w / 2
        for k in range(-4, 9):
            x = -600 + k * w + sh + off
            col = (1, 1, 1, .04) if (row + k) % 3 else (1, .76, .1, .052)
            c.drawString(s, x, yy, f, P(col[:3], col[3]))
    c.restore()


def note(c, a=0.45):
    txt(c, NOTE, W - 60, 64, 20, 'm8', WHT, a, 'r')


def header(c, part, a=1.0, sub=None):
    if a <= 0.01: return
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, 300), P(shader=lin(0, 0, 0, 300, [skia.Color4f(0.02, 0.04, 0.07, 0.94 * a).toColor(), skia.Color4f(0.02, 0.04, 0.07, 0.84 * a).toColor(),
                                                                             skia.Color4f(0.02, 0.04, 0.07, 0.0).toColor()], [0.0, 0.62, 1.0])))
    t1, t2 = PARTS[part]
    txt(c, t1, 60, 150, 62, 'anton', WHT, a, shadow=8)
    txt(c, sub or t2, 62, 198, 27, 'm7', WHT, 0.84 * a)


def marker(c, x, y, n, a, hi=0.0):
    if a <= 0.01: return
    r = 19 + 4 * hi
    c.drawCircle(x, y, r + 7, P('#000000', 0.35 * a, blur=6))
    c.drawCircle(x, y, r, P(Y, a)); c.drawCircle(x, y, r, P('#0b1424', a, stroke=3))
    txt(c, str(n), x, y + 9.5, 26, 'm9', BG, a, 'c')


def wrap_lines(text, size, name, maxw):
    out, cur = [], ''
    for wd in text.split():
        cand = (cur + ' ' + wd).strip()
        if tw(cand, size, name) > maxw and cur: out.append(cur); cur = wd
        else: cur = cand
    return out + [cur]


def legend_h(items, size=30, maxw=880):
    return sum(len(wrap_lines(t, size, 'm7', maxw)) for _, t in items) * size * 1.3 + len(items) * 12 + 56


def legend(c, items, y0, alphas, size=30, maxw=880):
    hh = legend_h(items, size, maxw)
    a0 = max(alphas) if alphas else 0
    if a0 <= 0.01: return
    rrect(c, 34, y0, W - 34, y0 + hh, 22, P('#0b1424', 0.88 * a0)); rrect(c, 34, y0, W - 34, y0 + hh, 22, P(Y, 0.35 * a0, stroke=2))
    y = y0 + 28 + size
    for i, ((_, t), a) in enumerate(zip(items, alphas)):
        lines = wrap_lines(t, size, 'm7', maxw)
        marker(c, 82, y - size * 0.36, i + 1, a)
        for ln in lines:
            txt(c, ln, 122, y, size, 'm7', WHT, a); y += size * 1.3
        y += 12


def caption(c, s, y, a):
    if a > 0.01: txt(c, s, W / 2, y, 28, 'm7', Y, a, 'c', shadow=8)


def surface_to_bgr(surf):
    a = surf.toarray()[:, :, :3]
    return cv2.cvtColor(a, cv2.COLOR_RGBA2BGR) if a.shape[2] == 4 else a[:, :, ::-1]


def new_canvas():
    s = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.ColorType.kRGBA_8888_ColorType, skia.AlphaType.kPremul_AlphaType)); return s, s.getCanvas()


def save_jpg(surf, path):
    a = surf.toarray(); cv2.imwrite(path, cv2.cvtColor(a, cv2.COLOR_RGBA2BGR), [cv2.IMWRITE_JPEG_QUALITY, 93])


# ------------------------------------------------------------------ stills + boards
STILLS = [('inj', 'ext'), ('inj', 'ext2'), ('inj', 'sec'), ('inj', 'sec_dry'), ('inj', 'coil'), ('inj', 'tip'), ('inj', 'ext_mnt'), ('inj', 'sec_mnt'),
          ('tank', 'ext'), ('tank', 'below'), ('tank', 'sec'), ('tank', 'unit'), ('tank', 'pump'), ('tank', 'filler'),
          ('nox', 'ext'), ('nox', 'probe'), ('nox', 'unit'), ('nox', 'sec'), ('nox', 'tip'), ('nox', 'cell')]
NAMES = {'inj': 'Injector', 'tank': 'Rezervor', 'nox': 'Senzor_NOx'}


def stills():
    os.makedirs(os.path.join(HERE, 'stills'), exist_ok=True)
    cnt = {}
    for part, shot in STILLS:
        if not os.path.exists(os.path.join(OUTD, f'{part}_{shot}.png')): print('missing', part, shot); continue
        cnt[part] = cnt.get(part, 0) + 1
        s, c = new_canvas(); background(c, 0.0); draw_plate(c, part, shot); note(c)
        save_jpg(s, os.path.join(HERE, 'stills', f'TurboDoctor_AdBlue_{NAMES[part]}_{cnt[part]:02d}_{shot}.jpg'))
    print('stills done')


def board_xf(part, shot, items):
    _, bb = plate(part, shot)
    lh = legend_h(items); y1 = H - 40 - lh - 30
    return fit(bb, (60, 250, W - 60, y1)), H - 40 - lh


def board(part, shot, path):
    items = ITEMS[(part, shot)]; A = anchors(part, shot)
    xf, ly = board_xf(part, shot, items); s_, ox, oy = xf
    s, c = new_canvas(); background(c, 0.0); draw_plate(c, part, shot, 1.0, xf); header(c, part); note(c)
    if (part, shot) in CAPTIONS: caption(c, CAPTIONS[(part, shot)], 262, 1.0)
    for i, (k, _) in enumerate(items):
        x, y = A[k]; marker(c, ox + s_ * x, oy + s_ * y, i + 1, 1.0)
    legend(c, items, ly, [1.0] * len(items))
    save_jpg(s, path)


def boards():
    os.makedirs(os.path.join(HERE, 'boards'), exist_ok=True)
    for (part, shot) in ITEMS:
        if not os.path.exists(os.path.join(OUTD, f'{part}_{shot}.png')): print('missing', part, shot); continue
        board(part, shot, os.path.join(HERE, 'boards', f'TurboDoctor_AdBlue_{NAMES[part]}_{shot}_etichete.jpg'))
    print('boards done')


# ------------------------------------------------------------------ clip
# each scene: (part, shot, duration, zoom end, with markers)
SCENES = [('inj', 'ext', 6.0, 1.03, True), ('inj', 'sec', 9.5, 1.03, True), ('inj', 'sec_mnt', 5.5, 1.04, True),
          ('tank', 'ext', 5.6, 1.03, True), ('tank', 'sec', 7.5, 1.03, True), ('tank', 'unit', 8.0, 1.03, True), ('tank', 'pump', 6.5, 1.03, True),
          ('nox', 'ext', 7.0, 1.03, True), ('nox', 'sec', 8.0, 1.03, True), ('nox', 'cell', 9.0, 1.03, True)]
XF = 0.7          # crossfade
_T0 = []
t = 0.0
for sc in SCENES:
    _T0.append(t); t += sc[2]
DUR = t + 1.0


def scene_xf(part, shot, mk, u, zend):
    items = ITEMS.get((part, shot), []) if mk else []
    if items: (s, ox, oy), ly = board_xf(part, shot, items)
    else:
        _, bb = plate(part, shot); (s, ox, oy), ly = fit(bb, (60, 300, W - 60, H - 120)), None
    z = lerp(1.0, zend, sm(u))
    cx, cy = W / 2, (300 + (ly - 70 if ly else H - 120)) / 2
    return (s * z, cx + (ox - cx) * z, cy + (oy - cy) * z), items, ly


def frame(t):
    s, c = new_canvas(); background(c, t)
    k = max(i for i, t0 in enumerate(_T0) if t >= t0 - 1e-6)
    for j in (k - 1, k):
        if j < 0: continue
        part, shot, d, zend, mk = SCENES[j]; t0 = _T0[j]; u = (t - t0) / d
        a = 1.0 if j == k else 1.0 - ramp(t, _T0[k], XF)
        if j == k and j > 0: a = ramp(t, t0, XF)
        if a <= 0.01 or u > 1.25: continue
        xf, items, ly = scene_xf(part, shot, mk, min(u, 1.2), zend)
        draw_plate(c, part, shot, a, xf)
        if items:
            A = anchors(part, shot); n = len(items); step = min(0.62, (d - 2.0) / n)
            al = [ramp(t, t0 + 0.8 + i * step, 0.35) * (a if j == k else a) for i in range(n)]
            sx, ox, oy = xf
            for i, (kk, _) in enumerate(items):
                x, y = A[kk]; marker(c, ox + sx * x, oy + sx * y, i + 1, al[i])
            legend(c, items, ly, al)
        if (part, shot) in CAPTIONS: caption(c, CAPTIONS[(part, shot)], 262, a * ramp(t, t0 + 0.5, 0.4))
    part = SCENES[k][0]
    fh = ramp(t, _T0[k], 0.5) if (k == 0 or SCENES[k - 1][0] != part) else 1.0
    nxt = SCENES[k + 1][0] if k + 1 < len(SCENES) else None
    if nxt != part: fh *= 1 - ramp(t, _T0[k] + SCENES[k][2] - 0.4, 0.4) if nxt else 1.0
    header(c, part, fh)
    note(c)
    return s


def render(out):
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'medium', '-crf', '22', '-pix_fmt', 'yuv420p',
                          '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for i in range(n):
        p.stdin.write(frame(i / FPS).toarray().tobytes())
        if i % 150 == 0: print(f'{i}/{n}', flush=True)
    p.stdin.close()
    if p.wait() != 0: raise SystemExit('ffmpeg failed')
    print('done', out, f'{DUR:.1f}s')


if __name__ == '__main__':
    a = sys.argv[1:]
    if '--stills' in a: stills()
    if '--boards' in a: boards()
    if '--png' in a:
        os.makedirs(os.path.join(HERE, 'proof'), exist_ok=True)
        for tt in a[a.index('--png') + 1].split(','):
            save_jpg(frame(float(tt)), os.path.join(HERE, 'proof', f'f_{float(tt):05.1f}.jpg'))
    if '--out' in a: render(a[a.index('--out') + 1])
