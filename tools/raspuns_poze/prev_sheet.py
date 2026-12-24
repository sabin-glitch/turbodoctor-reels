"""prev_sheet.py <reel> <out.jpg> t1,t2,...  -> the preview frames side by side at 480 px wide (time printed on each)."""
import sys
from PIL import Image, ImageDraw, ImageFont
R, out, ts = sys.argv[1], sys.argv[2], [float(t) for t in sys.argv[3].split(',')]
w = int(sys.argv[4]) if len(sys.argv) > 4 else 480; h = w * 16 // 9
sh = Image.new('RGB', (w * len(ts), h))
f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
for i, t in enumerate(ts):
    im = Image.open(f'{R}/preview/t{t:06.2f}.jpg').convert('RGB').resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    d.rectangle([0, h - 28, 90, h], fill=(0, 0, 0)); d.text((5, h - 26), f'{t:.2f}', fill=(255, 230, 0), font=f); sh.paste(im, (i * w, 0))
sh.save(out, quality=88); print(out, sh.size)
