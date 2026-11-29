#!/bin/bash
# render_film.sh N|L  -> final/TurboDoctor_AdBlue_<...>.mp4 (imagine în două jumătăți pe 2 nuclee, apoi vocea) + coperta
cd "$(dirname "$0")"; F=$1; PY=/home/claude/venv_comp/bin/python; mkdir -p final seg
if [ "$F" = "L" ]; then T=fL; NAME="TurboDoctor_AdBlue_Sistemul_AdBlue_cum_functioneaza"; else T=$(printf "f%02d" $F); NAME=$($PY - <<P
import re, unicodedata, sys
sys.path.insert(0, '.')
from episoade import EP
e = [x for x in EP if x['n'] == $F][0]
s = unicodedata.normalize('NFD', e['nume'].lower()); s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
print('TurboDoctor_AdBlue_ep%02d_' % $F + re.sub(r'[^a-z0-9]+', '_', s).strip('_'))
P
); fi
NF=$(cd comp && FILM=$F $PY film.py --cues 2>/dev/null | awk '{print $7}'); H=$((NF / 2))
$PY vo_film.py $F || exit 1
(cd comp && FILM=$F $PY film.py --out ../seg/${T}_a.mp4 --frames 0 $H 2>../seg/${T}_a.log) &
(cd comp && FILM=$F $PY film.py --out ../seg/${T}_b.mp4 --frames $H $NF 2>../seg/${T}_b.log) &
wait
printf "file '%s_a.mp4'\nfile '%s_b.mp4'\n" $T $T > seg/$T.txt
ffmpeg -y -nostdin -loglevel error -f concat -safe 0 -i seg/$T.txt -i vo/$T/vo_track.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -ar 48000 -shortest -movflags +faststart final/tmp_$T.mp4 && mv final/tmp_$T.mp4 "final/$NAME.mp4" && rm -f seg/${T}_a.mp4 seg/${T}_b.mp4
(cd comp && FILM=$F $PY film.py --png 3.0 2>/dev/null) && cp comp/proof/f${F}_0003.0.jpg "final/${NAME}_coperta.jpg"
echo "DONE $T $(date +%H:%M:%S) $(du -h final/$NAME.mp4 | cut -f1)"
