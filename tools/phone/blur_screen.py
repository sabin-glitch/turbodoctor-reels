"""Privacy blur for a phone screen recording, before it goes into the `phone` piece (03.12.2026, „Ne-ați blocat call center-ul”).

  python3 blur_screen.py <spec.json> full <out.mp4>              # whole recording -> CFR copy (frame k <-> t = k/fps)
  python3 blur_screen.py <spec.json> preview <dir> k1,k2,...      # only the listed frames, as JPEG, for checking
  python3 blur_screen.py <spec.json> probe                        # per-frame template scores/positions, to choose the windows

The recording is read through ffmpeg at a constant frame rate (iPhone screen recordings are variable: ~60 fps with gaps), so the
frame numbers here, in build_phone_frames.py and in the spec are the same. Then build_phone_frames.py takes the clean copy as "src".

Rules in the spec (all windows are frame numbers at spec.fps; templates are crops WITHOUT personal data, in blur_tpl/):
  "picker": iOS photo picker (gallery). The sheet slides, so its header (X + „Poze | Colecții”) is found by template matching on every
            frame; everything from header_y + grid_dy down to the bottom is replaced by a heavy blur (downscale 1/f + gaussian):
            no face, text or screenshot of the gallery stays recognisable. {"k": [k0, k1], "tpl": file, "grid_dy": 665, "f": 30}
  "plate":  a fixed box with a client photo (the talon thumbnail on „Un moment, citim talonul”). The box is replaced by a blurred plate
            taken from frame plate_k (chosen with the scan line away from the box) and the moving scan line + its glow are re-drawn
            over it with the alpha measured on a plain strip of the card next to the box: no strip of the original photo is shown.
            While the picker sheet is still sliding down, only the rows above the sheet are painted.
            {"k": [k0, k1], "box": [x0, y0, x1, y1], "plate_k": k, "card_x": [x0, x1], "line_bgr": [b, g, r], "sigma": 11, "sheet_dy": -50}
  "track":  a text field that scrolls (the VIN on „Verifică datele citite”), found through its LABEL („Serie de șasiu (VIN)”), never
            through the value: {"k": [k0, k1], "tpl": file, "search_x": [x0, x1], "thr": .8, "box_x": [x0, x1], "box_dy": [d0, d1], "f": 9}
"""
import sys, os, json, subprocess, cv2, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC_PATH = sys.argv[1]; S = json.load(open(SPEC_PATH)); MODE = sys.argv[2]
FPS = S.get('fps', 60); SRC = S['src']
W, H = [int(v) for v in subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', SRC],
                                       capture_output=True, text=True).stdout.strip().split(',')[:2]]

def frames(k0=0, k1=None):
    vf = f'fps={FPS}' + (f',select=gte(n\\,{k0})' if k0 > 0 else '')
    p = subprocess.Popen(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-i', SRC, '-vf', vf, '-vsync', '0', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                         stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=W * H * 6)
    k = k0; n = W * H * 3
    try:
        while k1 is None or k <= k1:
            b = p.stdout.read(n)
            if len(b) < n: break
            yield k, np.frombuffer(b, np.uint8).reshape(H, W, 3); k += 1
    finally:
        p.stdout.close(); p.kill(); p.wait()

def tpl(name): return cv2.imread(os.path.join(HERE, 'blur_tpl', name), cv2.IMREAD_GRAYSCALE)
PK = S.get('picker'); PL = S.get('plate'); TR = S.get('track', [])
PK_T = tpl(PK['tpl']) if PK else None
TR_T = [tpl(r['tpl']) for r in TR]

def heavy_blur(region, f=30):
    h, w = region.shape[:2]
    sm = cv2.resize(region, (max(2, w // f), max(2, h // f)), interpolation=cv2.INTER_AREA)
    sm = cv2.GaussianBlur(sm, (0, 0), 1.6, borderType=cv2.BORDER_REPLICATE)
    return cv2.resize(sm, (w, h), interpolation=cv2.INTER_CUBIC)

def feather_paste(dst, src, x0, y0, feather=6):
    h, w = src.shape[:2]; m = np.ones((h, w), np.float32)
    for i in range(min(feather, h // 2, w // 2)):
        a = (i + 1) / (feather + 1)
        m[i, :] = np.minimum(m[i, :], a); m[h - 1 - i, :] = np.minimum(m[h - 1 - i, :], a)
        m[:, i] = np.minimum(m[:, i], a); m[:, w - 1 - i] = np.minimum(m[:, w - 1 - i], a)
    roi = dst[y0:y0 + h, x0:x0 + w].astype(np.float32)
    dst[y0:y0 + h, x0:x0 + w] = (roi * (1 - m[..., None]) + src.astype(np.float32) * m[..., None]).clip(0, 255).astype(np.uint8)

def match(g, t, x0=0, x1=None):
    r = cv2.matchTemplate(g[:, x0:x1], t, cv2.TM_CCOEFF_NORMED); _, mx, _, loc = cv2.minMaxLoc(r)
    return mx, loc[0] + x0, loc[1]

PLATE = BG = None
def process(k, fr):
    fr = fr.copy(); g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY); hy = None
    if PK and PK['k'][0] <= k <= PK['k'][1]:
        s, _, y = match(g, PK_T, 0, PK.get('search_x1'))
        hy = y if s > PK.get('thr', .9) else None
        if hy is None and PK['k'][0] < k < PK['k'][1]: hy = PK.get('open_y', 235)   # inside the window and not found: assume open (safe side)
        if hy is not None:
            y0 = max(0, hy + PK['grid_dy'])
            if y0 < H: fr[y0:, :] = heavy_blur(fr[y0:, :], PK.get('f', 30))
    if PL and PL['k'][0] <= k <= PL['k'][1]:
        x0, y0, x1, y1 = PL['box']; bot = y1
        if PK and k <= PK['k'][1]:
            bot = max(y0, min(y1, hy + PL.get('sheet_dy', -50))) if hy is not None else y1
        if bot > y0:
            cx0, cx1 = PL['card_x']; C = np.array(PL['line_bgr'], np.float32)
            card = fr[y0:bot, cx0:cx1].astype(np.float32).mean(1)
            a = np.clip((card[:, 0] - BG[0]) / max(1., C[0] - BG[0]), 0, 1)[:, None, None]
            fr[y0:bot, x0:x1] = (a * C[None, None, :] + (1 - a) * PLATE[:bot - y0]).clip(0, 255).astype(np.uint8)
    for r, t in zip(TR, TR_T):
        if r['k'][0] <= k <= r['k'][1]:
            s, _, ly = match(g, t, *r.get('search_x', [0, W]))
            if s > r.get('thr', .8):
                ya, yb = max(0, ly + r['box_dy'][0]), min(H, ly + r['box_dy'][1]); xa, xb = r['box_x']
                if yb > ya: feather_paste(fr, heavy_blur(fr[ya:yb, xa:xb], r.get('f', 9)), xa, ya)
    return fr

def load_plate():
    global PLATE, BG
    for k, fr in frames(PL['plate_k'], PL['plate_k']):
        x0, y0, x1, y1 = PL['box']; cx0, cx1 = PL['card_x']
        PLATE = cv2.GaussianBlur(fr[y0:y1, x0:x1].copy(), (0, 0), PL.get('sigma', 11), borderType=cv2.BORDER_REPLICATE).astype(np.float32)
        BG = np.median(fr[y0:y1, cx0:cx1].astype(np.float32).mean(1), axis=0)

if MODE == 'probe':
    ks = [w for r in ([PK] if PK else []) + TR for w in r['k']]
    for k, fr in frames(max(0, min(ks) - 30), max(ks) + 30):
        g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY); row = [f'k={k} t={k / FPS:.3f}']
        if PK: row.append('picker %.3f x%d y%d' % match(g, PK_T, 0, PK.get('search_x1')))
        for r, t in zip(TR, TR_T): row.append(f"{r['tpl']} " + '%.3f x%d y%d' % match(g, t, *r.get('search_x', [0, W])))
        print('  '.join(row), flush=True)
    sys.exit()
if PL: load_plate()
if MODE == 'preview':
    out = sys.argv[3]; want = sorted(int(x) for x in sys.argv[4].split(',')); os.makedirs(out, exist_ok=True)
    for k, fr in frames(want[0], want[-1]):
        if k in want: cv2.imwrite(f'{out}/b{k}.jpg', process(k, fr), [cv2.IMWRITE_JPEG_QUALITY, 92])
else:
    dst = sys.argv[3]
    enc = subprocess.Popen(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p',
                            '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', dst], stdin=subprocess.PIPE)
    n = 0
    for k, fr in frames(0):
        enc.stdin.write(process(k, fr).tobytes()); n += 1
        if n % 300 == 0: print('frames', n, flush=True)
    enc.stdin.close(); enc.wait(); print('CLEAN_DONE', n, dst)
