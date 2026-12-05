#!/bin/bash
# sheet2.sh nume "r:u r:u ..."  -> out/s2/<nume>.jpg  (2 coloane, 960x540 fiecare)
cd /home/claude/vf; name=$1; shift
fs=""
for ru in $@; do r=${ru%%:*}; u=${ru##*:}; f=out/s2/f_${r}_${u}.png; python3 film2.py still $r $u $f 2>&1 | grep -v Fontconfig | tail -4; fs="$fs $f"; done
python3 - $name $fs <<'PY'
import sys
from PIL import Image
name=sys.argv[1]; fs=sys.argv[2:]; n=len(fs); cols=2; rows=(n+1)//2
sh=Image.new('RGB',(960*cols,540*rows),(0,0,0))
for i,f in enumerate(fs):
    try: sh.paste(Image.open(f).convert('RGB').resize((960,540), Image.LANCZOS),((i%cols)*960,(i//cols)*540))
    except Exception as e: print('lipsa', f, e)
sh.save('out/s2/%s.jpg'%name,quality=86)
PY
