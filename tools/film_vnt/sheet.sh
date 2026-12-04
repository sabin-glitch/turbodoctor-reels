#!/bin/bash
# sheet.sh u rows...
u=$1; shift
for r in "$@"; do python3 film.py still $r $u out/st/s$r.png 2>&1 | grep -v Fontconfig | tail -2; done
python3 -c "
from PIL import Image
import sys
fs=sys.argv[1:]
sh=Image.new('RGB',(432*len(fs),768))
for i,f in enumerate(fs): sh.paste(Image.open('out/st/s%s.png'%f).convert('RGB').resize((432,768)),(i*432,0))
sh.save('out/st/sheet.jpg',quality=86)" "$@"
