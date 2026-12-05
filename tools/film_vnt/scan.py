# -*- coding: utf-8 -*-
"""scan.py film.mp4 pas prefix [t0 t1]  ->  planse de control out/s2/<prefix>_NN.jpg (4x4 cadre de 480x270, cu timpul scris pe fiecare)."""
import sys, subprocess, os
from PIL import Image, ImageDraw
f = sys.argv[1]; step = float(sys.argv[2]); pre = sys.argv[3]
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip())
t0 = float(sys.argv[4]) if len(sys.argv) > 4 else step / 2; t1 = float(sys.argv[5]) if len(sys.argv) > 5 else dur
tmp = '/home/claude/vf/out/s2/scan'; os.makedirs(tmp, exist_ok=True)
for x in os.listdir(tmp): os.remove(os.path.join(tmp, x))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '%.3f' % t0, '-to', '%.3f' % t1, '-i', f, '-vf', 'fps=1/%g,scale=480:270' % step, '-q:v', '3', tmp + '/f%04d.jpg'], check=True)
fs = sorted(os.listdir(tmp)); n = 0
for k in range(0, len(fs), 16):
    sh = Image.new('RGB', (1920, 1080), (0, 0, 0)); d = ImageDraw.Draw(sh)
    for i, x in enumerate(fs[k:k + 16]):
        im = Image.open(os.path.join(tmp, x)); px, py = (i % 4) * 480, (i // 4) * 270; sh.paste(im, (px, py))
        tt = t0 + (k + i + 0.5) * step; d.rectangle([px, py, px + 62, py + 16], fill=(0, 0, 0)); d.text((px + 3, py + 2), '%d:%02d' % (tt // 60, tt % 60), fill=(255, 255, 0))
    n += 1; sh.save('/home/claude/vf/out/s2/%s_%02d.jpg' % (pre, n), quality=84)
print(len(fs), 'cadre,', n, 'planse')
