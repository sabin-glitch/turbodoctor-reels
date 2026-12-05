# sheet8.py nume u r1 r2 ...  -> out/s2/<nume>.jpg (2 coloane x 4 randuri)
import sys; sys.path.insert(0,'/home/claude/vf'); import film2 as F
from PIL import Image
name=sys.argv[1]; u=float(sys.argv[2]); rows=[int(x) for x in sys.argv[3:]]
sh=Image.new('RGB',(1920,540*((len(rows)+1)//2)))
for i,r in enumerate(rows):
    f='/home/claude/vf/out/s2/q_%d.png'%r
    try:
        F.render_still(r-1,u,f); sh.paste(Image.open(f).convert('RGB').resize((960,540),Image.LANCZOS),((i%2)*960,(i//2)*540))
    except Exception as e: print('EROARE',r,repr(e)[:200])
sh.save('/home/claude/vf/out/s2/%s.jpg'%name,quality=84)
