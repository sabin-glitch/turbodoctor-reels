#!/bin/bash
# remix_clip.sh <NN>: sound-only change -> new sfx list, new mix, mux over the rendered video (no re-render)
N=$1; W=/home/claude/work; R=/home/claude/reels/c$N; NAME=${N}_$(grep "^$N " $W/names.txt | cut -d' ' -f2); F=/home/claude/deliver/TurboDoctor_$NAME.mp4
cd $W && python3 mkreel.py $N --only-js > /dev/null 2>&1; cd $R && python3 render.py --test 1.0 > /dev/null 2>&1 && python3 audio.py > out/audio.log 2>&1 &&
ffmpeg -hide_banner -loglevel error -y -i out/video_noaudio.mp4 -i audio/mix_final.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart $F && python3 $W/asr_clip.py $R 2>&1 | grep -v sandbox
