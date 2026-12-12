#!/bin/bash
# run_clip.sh <NN>: render + mix + mux, then overview sheet, loudness and ASR check
N=$1; W=/home/claude/work; R=/home/claude/reels/c$N; NAME=${N}_$(grep "^$N " $W/names.txt | cut -d' ' -f2)
cd $R && echo '{"t": 1.9}' > out/cover_t.json && python3 render.py --prep > out/prep.log 2>&1; bash finish.sh c$N $NAME > out/finish.log 2>&1
F=/home/claude/deliver/TurboDoctor_$NAME.mp4
ffmpeg -hide_banner -loglevel error -y -i $F -vf "fps=2,scale=180:-1,tile=16x5" -frames:v 1 -update 1 -q:v 3 $W/qa2/ov_$N.jpg
L=$(ffmpeg -hide_banner -nostats -i $F -af loudnorm=print_format=summary -f null - 2>&1 | grep -E "Input (Integrated|True Peak)" | tr -s ' ' | tr '\n' ' ')
echo "$(tail -1 out/finish.log) | $L | render errors: $(grep -o 'errors: .*' out/render.log | tail -1)"
python3 $W/asr_clip.py $R 2>&1 | grep -v sandbox
