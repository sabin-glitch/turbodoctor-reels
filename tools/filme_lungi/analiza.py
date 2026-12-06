# -*- coding: utf-8 -*-
"""Cat se misca imaginea in fiecare rand al unui film: python3 analiza.py <film> <fisier.mp4>
Decodeaza la 5 cadre/s, 320x180, si masoara, pe rand, procentul de pixeli care se schimba intre doua cadre (scena din stanga si coloana din dreapta)."""
import sys, subprocess, importlib, numpy as np
n = int(sys.argv[1]); F = importlib.import_module('f%02d' % n).F
raw = subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-i', sys.argv[2], '-vf', 'fps=5,scale=320:180', '-pix_fmt', 'gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, 180, 320).astype(np.int16); d = np.abs(np.diff(fr, axis=0)) > 10
st = d[:, 20:158, 8:198].mean(axis=(1, 2)) * 100; co = d[:, 20:158, 204:316].mean(axis=(1, 2)) * 100
rows = []
for i, r in enumerate(F.rows):
    a = int((F.start[i] + 0.8) * 5); b = int((F.start[i] + r['d'] - 0.3) * 5); rows.append((i + 1, float(st[a:b].mean()), float(co[a:b].mean()), F._sh(i)['mode']))
S = [r for r in rows if r[3] == 'S']
print('film', n, '| randuri', len(rows), '| scena 3D (mod S):', len(S), 'randuri | pixeli care se misca in scena, media: %.1f %%' % np.mean([r[1] for r in S]))
print('  randuri cu scena aproape nemiscata (< 1.5 %):', [r[0] for r in S if r[1] < 1.5])
print('  randuri vii (> 6 %):', [r[0] for r in S if r[1] > 6])
print('  randuri late / panouri (mod W, F):', [r[0] for r in rows if r[3] != 'S'], '| miscare medie %.1f %%' % np.mean([r[1] for r in rows if r[3] != 'S']))
