"""Frames of the explainer.
  python3 toy_render.py --png 2.4,5.2,9.8 [dir]          -> proof stills (full size JPEG) in proof/ or <dir>
  python3 toy_render.py --sheet 2.4,5.2,9.8 out.jpg [cols] -> the same moments on one contact sheet (each 360 px wide)
  python3 toy_render.py --frames <reel> [first last]    -> <reel>/frames_base/NNNNN.jpg, frame n = t n/30 (skips frames already there)
  N=2 ... --frames                                       -> N interleaved processes"""
import os, sys, time
import skia
from toy_core import W, H, FPS, END
from toy_scenes import draw_frame

HERE = os.path.dirname(os.path.abspath(__file__))


def frame(t):
    s = skia.Surface(W, H); c = s.getCanvas(); draw_frame(c, t); return s.makeImageSnapshot()


def save(img, path, q=92):
    tmp = path + '.tmp.jpg'
    img.save(tmp, skia.kJPEG, q); os.replace(tmp, path)


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == '--png':
        d = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, 'proof'); os.makedirs(d, exist_ok=True)
        for tt in sys.argv[2].split(','):
            save(frame(float(tt)), os.path.join(d, f's_{float(tt):06.2f}.jpg')); print('s', tt)
    elif mode == '--sheet':
        ts = [float(x) for x in sys.argv[2].split(',')]; cols = int(sys.argv[4]) if len(sys.argv) > 4 else 4
        tw, th = 360, 640; rows = (len(ts) + cols - 1) // cols
        s = skia.Surface(cols * tw, rows * th); c = s.getCanvas(); c.clear(skia.ColorBLACK)
        font = skia.Font(skia.Typeface.MakeFromFile(os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat_700Bold.ttf')), 22)
        for i, tt in enumerate(ts):
            x, y = (i % cols) * tw, (i // cols) * th
            c.drawImageRect(frame(tt), skia.Rect.MakeXYWH(x, y, tw, th), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
            c.drawRect(skia.Rect.MakeXYWH(x, y, 92, 30), skia.Paint(Color=skia.ColorBLACK)); c.drawString(f'{tt:.2f}', x + 6, y + 23, font, skia.Paint(Color=skia.ColorYELLOW, AntiAlias=True))
        save(s.makeImageSnapshot(), sys.argv[3], 88); print('sheet', sys.argv[3])
    elif mode == '--frames':
        reel = sys.argv[2]; out = os.path.join(reel, 'frames_base'); os.makedirs(out, exist_ok=True)
        last = int(END() * FPS)
        a = int(sys.argv[3]) if len(sys.argv) > 3 else 0; b = int(sys.argv[4]) if len(sys.argv) > 4 else last
        n = int(os.environ.get('N', '1'))
        if n > 1 and 'TOY_K' not in os.environ:
            import subprocess
            ps = [subprocess.Popen([sys.executable] + sys.argv, env=dict(os.environ, TOY_K=str(k))) for k in range(n)]
            rc = [p.wait() for p in ps]; print('FRAMES_DONE' if not any(rc) else f'FRAMES_FAIL {rc}', a, b); sys.exit(max(rc))
        k = int(os.environ.get('TOY_K', '0')); t0 = time.time(); done = 0
        for i in range(a, b + 1):
            if i % n != k: continue
            p = os.path.join(out, f'{i:05d}.jpg')
            if os.path.exists(p): continue
            save(frame(i / FPS), p, 93); done += 1
            if done % 200 == 0: print(f'[{k}] frame {i}/{b}  {done / (time.time() - t0):.1f} fps', flush=True)
        if n == 1: print('FRAMES_DONE', a, b)
    else:
        raise SystemExit(__doc__)
