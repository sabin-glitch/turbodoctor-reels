"""AdBlue films (long film 'L' and episodes '1'..'17'), 9:16, montage on the Blender plates of tools/blender_adblue (skia + numpy + OpenCV).
One spoken row = one shot: the plate chosen from the row's image description (shots.py), slow zoom, pulsing rings on the parts named,
the on-screen text (yellow) and the spoken sentence as a subtitle; title card, the closing statement and the end card.

  FILM=1 python3 film.py --cues          -> ../vo/f01/cues.json (where each spoken line starts; for the voice track)
  FILM=1 python3 film.py --png 3,20       -> proof/f01_<t>.jpg
  FILM=1 python3 film.py --out x.mp4 [--frames a b]
  FILM=1 python3 film.py --list           -> the shot chosen for each row
"""
import os, sys, json, math, subprocess
import numpy as np, cv2, skia
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
sys.path.insert(0, ROOT); sys.path.insert(0, HERE)
from fk import *
import shots as SH

W, H, FPS = 1080, 1920, 30
Y, WHT, BG = '#ffc21a', '#ffffff', '#0a1220'
PL = os.path.join(ROOT, '..', 'blender_adblue', 'out')
FILM = os.environ.get('FILM', '1')
D = json.load(open(os.path.join(ROOT, 'vo', 'lines.json'))); MEAS = json.load(open(os.path.join(ROOT, 'vo', 'meas.json')))
ROWS, META = SH.rows(FILM)
IDS = D['films'][FILM]
GAP, LEAD, ENDHOLD = 0.40, 0.35, 3.2

# ------------------------------------------------------------------ timeline
T0, T1, EV = [], [], []
t = LEAD
for i, ids in enumerate(IDS):
    if i: t += GAP + (0.15 if i == 1 else 0.0)
    T0.append(t)
    for k, lid in enumerate(ids):
        if k: t += 0.25
        EV.append(dict(line=lid, t=round(t, 3))); t += MEAS[str(lid)]['sp']
    T1.append(t)
DUR = t + ENDHOLD
SHOT = [SH.pick(FILM, i, r) for i, r in enumerate(ROWS)]


def row_at(tt):
    k = 0
    for i, a in enumerate(T0):
        if tt >= a - 0.2: k = i
    return k


# ------------------------------------------------------------------ plates (with simulated states)
_PL = {}


def plate(part, shot, state=None):
    key = (part, shot, state)
    if key in _PL: return _PL[key]
    f = os.path.join(PL, f'{part}_{shot}.png' if part != 'mot' else f'mot_{shot}.png')
    a = cv2.imread(f, cv2.IMREAD_UNCHANGED)
    if a.dtype == np.uint16: a = ((a.astype(np.float32) + 128.0) / 257.0).astype(np.uint8)
    if a.shape[2] == 3: a = np.dstack([a, np.full(a.shape[:2], 255, np.uint8)])
    a = cv2.cvtColor(a, cv2.COLOR_BGRA2RGBA)
    if a.shape[1] != W: a = cv2.resize(a, (W, int(a.shape[0] * W / a.shape[1])), interpolation=cv2.INTER_AREA)
    if state in ('ice', 'amber', 'dirty'):           # recolour the AdBlue blue: frozen (white-cyan), with diesel (amber), old / diluted (grey-yellow)
        f32 = a[:, :, :3].astype(np.float32); r, g, b = f32[..., 0], f32[..., 1], f32[..., 2]
        m = np.clip(((b - r) - 40.0) / 60.0, 0, 1) * (b > 110)
        tgt = {'ice': (225, 238, 248), 'amber': (220, 150, 50), 'dirty': (175, 170, 120)}[state]
        lum = (0.3 * r + 0.6 * g + 0.1 * b) / 180.0
        for c in range(3): f32[..., c] = f32[..., c] * (1 - m) + np.clip(tgt[c] * (0.55 + 0.45 * lum), 0, 255) * m
        a[:, :, :3] = f32.astype(np.uint8)
    ys, xs = np.where(a[:, :, 3] > 8)
    bb = (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else (0, 0, a.shape[1], a.shape[0])
    img = skia.Image.fromarray(np.ascontiguousarray(a), colorType=skia.ColorType.kRGBA_8888_ColorType, alphaType=skia.AlphaType.kUnpremul_AlphaType)
    _PL[key] = (img, bb, a.shape[1], a.shape[0]); return _PL[key]


_INFO = {}


def anchor(part, shot, name):
    if part not in _INFO:
        p = os.path.join(PL, f'{part}_info.json'); _INFO[part] = json.load(open(p)) if os.path.exists(p) else {}
    return _INFO[part].get(shot, {}).get(name)


BOX = (40, 130, W - 40, 1150)


def fit(bb, box, smax=1.45):
    x0, y0, x1, y1 = bb; bw, bh = max(1, x1 - x0), max(1, y1 - y0)
    s = min((box[2] - box[0]) / bw, (box[3] - box[1]) / bh, smax)
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    return s, cx - s * (x0 + x1) / 2, cy - s * (y0 + y1) / 2


def draw_plate(c, sh, a, u):
    img, bb, pw, ph = plate(sh['part'], sh['shot'], sh.get('state'))
    s, ox, oy = fit(bb, BOX, sh.get('smax', 1.45))
    z = 1.0 + 0.045 * sm(u); cx, cy = (BOX[0] + BOX[2]) / 2, (BOX[1] + BOX[3]) / 2
    s2 = s * z; ox2 = cx + (ox - cx) * z; oy2 = cy + (oy - cy) * z
    c.save(); c.translate(ox2, oy2); c.scale(s2, s2)
    p = skia.Paint(AntiAlias=True); p.setAlphaf(a)
    c.drawImageRect(img, skia.Rect.MakeWH(pw, ph), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), p)
    c.restore()
    return s2, ox2, oy2


def rings(c, sh, xf, a, tt):
    s, ox, oy = xf
    for k, nm in enumerate(sh.get('mark', [])[:3]):
        p = anchor(sh['part'], sh['shot'], nm)
        if not p or not (0 <= p[0] <= W and 0 <= p[1] <= H): continue      # anchor outside the rendered plate
        x, y = ox + s * p[0], oy + s * p[1]
        ph = (tt * 1.6 + k * 0.33) % 1.0
        c.drawCircle(x, y, 16 + 34 * ph, P(Y, a * 0.85 * (1 - ph), stroke=5))
        c.drawCircle(x, y, 13, P(Y, a * 0.95, stroke=4)); c.drawCircle(x, y, 5, P(Y, a))


# ------------------------------------------------------------------ texts and panels
def wrap(text, size, name, maxw):
    out, cur = [], ''
    for wd in text.split():
        cand = (cur + ' ' + wd).strip()
        if tw(cand, size, name) > maxw and cur: out.append(cur); cur = wd
        else: cur = cand
    return out + [cur]


def screen_text(c, s, a, y=1238):
    if a <= 0.01 or not s: return
    size = 70
    while tw(s, size, 'anton') > 980 and size > 40: size -= 2
    txt(c, s, W / 2, y, size, 'anton', Y, a, 'c', shadow=10)


def subtitle(c, s, a, y0=1318):
    if a <= 0.01: return
    lines = wrap(s, 34, 'm7', 960)[:4]
    for i, ln in enumerate(lines): txt(c, ln, W / 2, y0 + i * 46, 34, 'm7', WHT, a * 0.96, 'c', shadow=7)


def chip(c, s, a, x=W - 50, y=1150):
    if a <= 0.01 or not s: return
    w = tw(s, 20, 'm8') + 28
    rrect(c, x - w, y - 30, x, y + 4, 10, P('#0b1424', 0.82 * a)); rrect(c, x - w, y - 30, x, y + 4, 10, P(Y, 0.6 * a, stroke=2))
    txt(c, s, x - 14, y - 7, 20, 'm8', Y, a, 'r')


def panel(c, kind, text, a, tt):
    if a <= 0.01: return
    cx, cy = W / 2, 640
    if kind == 'dash':                       # instrument cluster with the AdBlue warning
        rrect(c, 90, 330, W - 90, 950, 60, P('#05080e', 0.95 * a)); rrect(c, 90, 330, W - 90, 950, 60, P('#2a3446', a, stroke=6))
        c.drawCircle(cx, 560, 120, P('#10161f', a)); c.drawCircle(cx, 560, 120, P('#2a3446', a, stroke=4))
        bl = 0.6 + 0.4 * (math.sin(tt * 6.0) > 0)
        path = skia.Path(); path.moveTo(cx, 470); path.lineTo(cx + 92, 630); path.lineTo(cx - 92, 630); path.close()
        c.drawPath(path, P('#ffb000', a * bl)); txt(c, '!', cx, 615, 110, 'anton', '#05080e', a, 'c')
        lines = wrap(text, 46, 'm8', 760)[:3]
        for i, ln in enumerate(lines): txt(c, ln, cx, 760 + i * 58, 46, 'm8', '#ffb000', a, 'c')
    elif kind == 'tester':                   # diagnostic tester screen
        rrect(c, 120, 360, W - 120, 920, 34, P('#1b2230', a)); rrect(c, 160, 400, W - 160, 880, 18, P('#06120a', a))
        txt(c, 'DIAGNOZĂ · SISTEM SCR', 200, 470, 30, 'm8', '#58e07a', a)
        lines = wrap(text, 50, 'm8', 640)[:4]
        for i, ln in enumerate(lines): txt(c, ln, 200, 580 + i * 70, 50, 'm8', '#9dffb4', a)
        if (tt * 2) % 1 < 0.5: c.drawRect(skia.Rect.MakeXYWH(200, 580 + len(lines) * 70 - 40, 26, 46), P('#9dffb4', a))
    else:                                    # big statement card
        rrect(c, 80, 380, W - 80, 900, 40, P('#0b1424', 0.92 * a)); rrect(c, 80, 380, W - 80, 900, 40, P(Y, 0.7 * a, stroke=4))
        size = 96; lines = wrap(text, size, 'anton', 820)
        while len(lines) > 3 and size > 50: size -= 6; lines = wrap(text, size, 'anton', 820)
        y0 = 640 - (len(lines) - 1) * size * 0.58
        for i, ln in enumerate(lines): txt(c, ln, cx, y0 + i * size * 1.16 + size * 0.35, size, 'anton', WHT, a, 'c', shadow=8)


def header(c, a=1.0):
    txt(c, META['tag'], 50, 72, 22, 'm8', WHT, 0.62 * a)
    txt(c, 'MODEL 3D RECONSTRUIT', W - 50, 72, 20, 'm8', WHT, 0.42 * a, 'r')


def title_card(c, a):
    if a <= 0.01: return
    c.drawRect(skia.Rect.MakeLTRB(0, 1090, W, 1560), P(shader=lin(0, 1090, 0, 1560, [skia.Color4f(0.02, 0.04, 0.07, 0.0).toColor(), skia.Color4f(0.02, 0.04, 0.07, 0.9 * a).toColor()])))
    if META['kind'] == 'ep':
        txt(c, 'SERIA', W / 2, 1190, 26, 'm8', WHT, 0.8 * a, 'c')
        txt(c, 'DE CE SE STRICĂ SISTEMUL ADBLUE', W / 2, 1262, 58, 'anton', WHT, a, 'c', shadow=8)
        pill = META['pill']; w = tw(pill, 30, 'm9') + 50
        rrect(c, W / 2 - w / 2, 1296, W / 2 + w / 2, 1352, 28, P(Y, a)); txt(c, pill, W / 2, 1335, 30, 'm9', BG, a, 'c')
        for i, ln in enumerate(wrap(META['title'], 44, 'm8', 960)[:2]): txt(c, ln, W / 2, 1420 + i * 56, 44, 'm8', WHT, a, 'c', shadow=8)
    else:
        txt(c, 'SISTEMUL ADBLUE', W / 2, 1262, 84, 'anton', WHT, a, 'c', shadow=8)
        pill = 'CUM FUNCȚIONEAZĂ'; w = tw(pill, 32, 'm9') + 50
        rrect(c, W / 2 - w / 2, 1300, W / 2 + w / 2, 1358, 28, P(Y, a)); txt(c, pill, W / 2, 1341, 32, 'm9', BG, a, 'c')


def end_card(c, a):
    if a <= 0.01: return
    c.drawRect(skia.Rect.MakeWH(W, H), P(shader=lin(0, 0, 0, H, [skia.Color4f(0.03, 0.05, 0.09, 0.96 * a).toColor(), skia.Color4f(0.01, 0.02, 0.04, 0.98 * a).toColor()])))
    txt(c, 'TURBO DOCTOR', W / 2, 700, 120, 'anton', WHT, a, 'c', shadow=10)
    for i, ln in enumerate(wrap('Căutăm cauza înainte să schimbăm piesa', 38, 'm7', 900)): txt(c, ln, W / 2, 790 + i * 50, 38, 'm7', WHT, 0.9 * a, 'c')
    w = tw('DIAGNOZĂ GRATUITĂ', 42, 'm9') + 70
    rrect(c, W / 2 - w / 2, 880, W / 2 + w / 2, 960, 40, P(Y, a)); txt(c, 'DIAGNOZĂ GRATUITĂ', W / 2, 935, 42, 'm9', BG, a, 'c')
    txt(c, '0739 065 065', W / 2, 1100, 96, 'anton', Y, a, 'c', shadow=8)
    txt(c, 'Galați · București · Iași · Piatra Neamț', W / 2, 1180, 34, 'm7', WHT, 0.9 * a, 'c')


# ------------------------------------------------------------------ frame
def frame(tt):
    s_ = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.ColorType.kRGBA_8888_ColorType, skia.AlphaType.kPremul_AlphaType)); c = s_.getCanvas()
    background(c, tt)
    k = row_at(tt)
    XF = 0.4
    for j in (k - 1, k):
        if j < 0: continue
        sh = SHOT[j]
        a = (1.0 if j == 0 else ramp(tt, T0[j] - 0.2, XF)) if j == k else 1.0 - ramp(tt, T0[k] - 0.2, XF)
        if a <= 0.01: continue
        ta = (1.0 if j == 0 else min(1.0, max(0.0, 2.0 * a - 1.0))) if j == k else min(1.0, max(0.0, 2.0 * a - 1.0))   # texts never overlap in a crossfade
        u = (tt - T0[j]) / max(1.0, (T0[j + 1] if j + 1 < len(T0) else DUR) - T0[j])
        if sh['kind'] == 'plate':
            xf = draw_plate(c, sh, a, min(1.2, max(0.0, u)))
            rings(c, sh, xf, a * ramp(tt, T0[j] + 0.4, 0.3), tt)
        elif sh['kind'] == 'panel':
            if sh.get('part'): draw_plate(c, dict(sh, part=sh['part'], shot=sh['shot']), a * 0.25, u)
            c.save(); sc = 0.94 + 0.06 * a; c.translate(W / 2, 640); c.scale(sc, sc); c.translate(-W / 2, -640)
            panel(c, sh['panel'], sh.get('ptext') or ROWS[j][2], a, tt); c.restore()
        chip(c, sh.get('chip'), a)
        if sh.get('title'): title_card(c, a)
        elif not sh.get('end') and sh['kind'] != 'panel': screen_text(c, ROWS[j][2], ta)
        if not sh.get('end') and not sh.get('title'): subtitle(c, ROWS[j][0], ta)
        if j == 0 and tt < 0.4: c.drawRect(skia.Rect.MakeWH(W, H), P('#ffffff', 0.55 * (1 - tt / 0.4)))
    if SHOT[k].get('end'): end_card(c, ramp(tt, T0[k] - 0.2, 0.5))
    header(c, 1.0 - (ramp(tt, T0[k] - 0.2, 0.5) if SHOT[k].get('end') else 0.0))
    return s_


def background(c, tt):
    c.drawRect(skia.Rect.MakeWH(W, H), P(shader=lin(0, 0, 0, H, ['#0e1a2c', '#060b14'])))
    cx, cy = W / 2, H * 0.36; R = max(W, H) * 0.6
    c.drawCircle(cx, cy, R, P(shader=rad(cx, cy, R, [skia.Color4f(.13, .21, .34, .55).toColor(), skia.Color4f(0, 0, 0, 0).toColor()])))
    c.save(); c.rotate(-20, W / 2, H / 2)
    f = font('anton', 58); s = 'TURBO DOCTOR'; w = f.measureText(s) + 120; off = (tt * 9) % w
    for row in range(-16, 26):
        yy = row * 110; sh = (row % 2) * w / 2
        for k in range(-4, 9):
            x = -600 + k * w + sh + off
            col = (1, 1, 1, .04) if (row + k) % 3 else (1, .76, .1, .052)
            c.drawString(s, x, yy, f, P(col[:3], col[3]))
    c.restore()


def render(out, f0=0, f1=None):
    n1 = int(DUR * FPS) if f1 is None else f1
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'medium', '-crf', '22', '-pix_fmt', 'yuv420p',
                          '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for i in range(f0, n1):
        p.stdin.write(frame(i / FPS).toarray().tobytes())
    p.stdin.close()
    if p.wait() != 0: raise SystemExit('ffmpeg failed')


if __name__ == '__main__':
    a = sys.argv[1:]
    if '--cues' in a:
        d = os.path.join(ROOT, 'vo', 'f' + (FILM if FILM == 'L' else f'{int(FILM):02d}')); os.makedirs(d, exist_ok=True)
        json.dump(dict(events=EV, dur=round(DUR, 3)), open(os.path.join(d, 'cues.json'), 'w'), indent=0)
        print('cues', FILM, len(EV), 'dur', round(DUR, 2), 'frames', int(DUR * FPS))
    if '--list' in a:
        for i, (r, s) in enumerate(zip(ROWS, SHOT)):
            print(i, f'{T0[i]:6.1f}', s.get('kind'), s.get('part'), s.get('shot'), s.get('state') or '', s.get('mark') or '', s.get('panel') or '', '|', r[1][:70])
    if '--png' in a:
        os.makedirs(os.path.join(HERE, 'proof'), exist_ok=True)
        for x in a[a.index('--png') + 1].split(','):
            arr = frame(float(x)).toarray(); cv2.imwrite(os.path.join(HERE, 'proof', f'f{FILM}_{float(x):06.1f}.jpg'), cv2.cvtColor(arr, cv2.COLOR_RGBA2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])
    if '--out' in a:
        fr = a[a.index('--frames') + 1:a.index('--frames') + 3] if '--frames' in a else None
        render(a[a.index('--out') + 1], int(fr[0]) if fr else 0, int(fr[1]) if fr else None)
