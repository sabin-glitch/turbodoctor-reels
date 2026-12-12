"""Before / after sheet: same moments from the collaborator's edit and from the pilot.
python3 compare_sheet.py <before.mp4> <after.mp4> <out.jpg> t1,t2,..."""
import sys, subprocess, os, tempfile
from PIL import Image, ImageDraw, ImageFont
B, A, OUT, TS = sys.argv[1], sys.argv[2], sys.argv[3], [float(x) for x in sys.argv[4].split(",")]
FONT = "/home/claude/turbodoctor-reels/assets/fonts/Montserrat_800ExtraBold.ttf"
TW, TH, PAD, LAB, HEAD = 320, 569, 10, 132, 64
W = LAB + len(TS) * (TW + PAD) + PAD; H = HEAD + 2 * (TH + PAD) + PAD
img = Image.new("RGB", (W, H), (12, 16, 22)); d = ImageDraw.Draw(img)
f1 = ImageFont.truetype(FONT, 30); f2 = ImageFont.truetype(FONT, 22); f3 = ImageFont.truetype(FONT, 24)
tmp = tempfile.mkdtemp()


def grab(src, t, name):
    p = f"{tmp}/{name}.jpg"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{t:.3f}", "-i", src, "-frames:v", "1", "-q:v", "2", p], check=True)
    return Image.open(p).convert("RGB").resize((TW, TH), Image.LANCZOS)


for j, t in enumerate(TS):
    x = LAB + PAD + j * (TW + PAD)
    d.text((x + TW / 2, HEAD / 2), f"{t:.1f} s".replace(".", ","), font=f3, fill=(255, 210, 31), anchor="mm")
    img.paste(grab(B, t, f"b{j}"), (x, HEAD)); img.paste(grab(A, t, f"a{j}"), (x, HEAD + TH + PAD))
for k, (txt, sub, col) in enumerate([("ÎNAINTE", "montajul\nprimit", (255, 107, 107)), ("DUPĂ", "pilotul", (74, 222, 128))]):
    y = HEAD + k * (TH + PAD) + TH / 2
    d.text((LAB / 2 + 4, y - 22), txt, font=f1 if len(txt) < 6 else ImageFont.truetype(FONT, 25), fill=col, anchor="mm")
    d.multiline_text((LAB / 2 + 4, y + 24), sub, font=f2, fill=(190, 200, 212), anchor="mm", align="center", spacing=2)
img.save(OUT, quality=90); print(OUT, img.size)
