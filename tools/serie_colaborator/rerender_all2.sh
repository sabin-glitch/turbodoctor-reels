#!/bin/bash
# rerender_all.sh NN ...: wait for each clip's rebuilt frames, regenerate reel.js, render + mix + mux, overview, loudness, freeze check (no ASR here)
W=/home/claude/work
for N in "$@"; do
  while ! grep -qE "^(OK|DELEAK_FAIL|MUX_FAIL|EXTRACT_FAIL) $N( |$)" $W/deleak2_all.log; do sleep 15; done
  if ! grep -q "^OK $N " $W/deleak2_all.log; then echo "SKIP $N (deleak failed)"; continue; fi
  if [ "$N" = "22" ]; then R=/home/claude/reels/pilot22_pilitura; SLUG=pilot22_pilitura; NAME=Pilot_22_Pilitura_a_ramas
  else R=/home/claude/reels/c$N; SLUG=c$N; NAME=${N}_$(grep "^$N " $W/names.txt | cut -d' ' -f2); python3 $W/mkreel.py $N --only-js > $R/out/mkreel.log 2>&1 || { echo "MKREEL_FAIL $N"; continue; }; fi
  cd $R && echo '{"t": 1.9}' > out/cover_t.json && python3 render.py --prep > out/prep.log 2>&1; F1=$(bash finish.sh $SLUG $NAME 2>&1 | tail -1)
  F=/home/claude/deliver/TurboDoctor_$NAME.mp4
  ffmpeg -hide_banner -loglevel error -y -i $F -vf "fps=2,scale=180:-1,tile=16x5" -frames:v 1 -update 1 -q:v 3 $W/qa3/ov_$N.jpg
  L=$(ffmpeg -hide_banner -nostats -i $F -af loudnorm=print_format=summary -f null - 2>&1 | grep -E "Input (Integrated|True Peak)" | tr -s ' ' | tr '\n' ' ')
  SE=$(python3 -c "import json;print(json.load(open('$R/out/timeline.json'))['story_end'])")
  CU=$(grep -o "cuts \[[^]]*\]" $R/out/mkreel.log 2>/dev/null | head -1 | tr -d 'cuts []' )
  [ "$N" = "22" ] && CU="2.20,3.20,7.96,17.80,21.88,26.56,30.72"
  FC=$(python3 $W/freeze_check.py $F $SE "$CU")
  echo "$N | $F1 | $L | render: $(grep -o 'errors: .*' out/render.log | tail -1) | $FC"
done
echo RENDER_ALL_DONE
