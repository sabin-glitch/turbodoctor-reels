# -*- coding: utf-8 -*-
"""Planse de control: python3 sheet.py <film> <u> <out_prefix> [rand | rand@u ...]  ->  cate 12 cadre pe plansa (4 x 3), la 1/4."""
import sys, os, importlib, numpy as np, skia
n = int(sys.argv[1]); u = float(sys.argv[2]); pre = sys.argv[3]; m = importlib.import_module('f%02d' % n); F = m.F
rows = [(int(v.split('@')[0]), float(v.split('@')[1]) if '@' in v else u) for v in sys.argv[4:]] or [(i, u) for i in range(1, len(F.rows) + 1)]
from PIL import Image
for k in range(0, len(rows), 12):
    sh = Image.new('RGB', (1920, 810))
    for j, (r, uu) in enumerate(rows[k:k + 12]):
        try:
            F.still(r - 1, uu, '/tmp/_s.png'); im = Image.open('/tmp/_s.png').convert('RGB').resize((480, 270), Image.LANCZOS); sh.paste(im, ((j % 4) * 480, (j // 4) * 270))
        except Exception as e:
            import traceback; print('RAND', r, 'EROARE', repr(e)); traceback.print_exc(limit=-2)
    sh.save('%s_%d.jpg' % (pre, k // 12 + 1), quality=88)
