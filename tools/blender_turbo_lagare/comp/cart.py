"""Cartusul cu rulmenti (randarea „cart”): bucla curata pe fundalul Turbo Doctor si un cadru fix.
  FMT=V|H python3 cart.py --out bucla.mp4 [--still cadru.jpg]"""
import os, sys, math, subprocess
os.environ['VAR'] = 'C'; os.environ['CLEAN'] = '1'
import numpy as np, skia, cv2
import comp as K
from fk import *
W, H, FPS = K.W, K.H, K.FPS
CS = K.INFO['cart']['size']


def frame(t, k):
    surf = skia.Surface(W, H); c = surf.getCanvas(); K.background(c, t)
    s = (1010 if K.FMT == 'V' else 1000) / CS; cx, cy = W / 2 - (20 if K.FMT == 'V' else 0), H / 2 - (60 if K.FMT == 'V' else 0)
    K.draw_img(c, 'cartC_static', s, cx - CS * s / 2, cy - CS * s / 2); K.draw_img(c, f'cartC_b{k % 18:02d}', s, cx - CS * s / 2, cy - CS * s / 2)
    K.header(c, t)
    return surf.makeImageSnapshot()


if __name__ == '__main__':
    a = sys.argv[1:]
    if '--still' in a:
        arr = frame(1.0, 0).toarray(colorType=skia.kRGBA_8888_ColorType)
        cv2.imwrite(a[a.index('--still') + 1], cv2.cvtColor(arr, cv2.COLOR_RGBA2BGR), [cv2.IMWRITE_JPEG_QUALITY, 93])
    if '--out' in a:
        o = a[a.index('--out') + 1]; n = 18 * 10
        p = subprocess.Popen(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
                              '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', o], stdin=subprocess.PIPE)
        for f in range(n): p.stdin.write(frame(f / FPS, f).toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
        p.stdin.close(); p.wait()
