#!/bin/bash
# deleak_all.sh NN ...: rebuild the transition frames of each clip (no freeze), put the new picture into the reel folder, re-extract frames
W=/home/claude/work
for N in "$@"; do
  if [ "$N" = "22" ]; then R=/home/claude/reels/pilot22_pilitura; else R=/home/claude/reels/c$N; fi
  python3 $W/deleak.py $W/in/v$N.mp4 $W/clean/v${N}_clean_noaudio.mp4 $W/cfg/v$N.json $W/clean2/v${N}_noaudio.mp4 || { echo "DELEAK_FAIL $N"; continue; }
  ffmpeg -hide_banner -loglevel error -y -i $W/clean2/v${N}_noaudio.mp4 -i $W/clean/v${N}_audio.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest $R/src/cfr.mp4 || { echo "MUX_FAIL $N"; continue; }
  (cd $R && python3 extract_frames.py > out/extract.log 2>&1) || { echo "EXTRACT_FAIL $N"; continue; }
  echo "OK $N $(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 $R/src/cfr.mp4) frames, $(tail -1 $R/out/extract.log | cut -c1-40)"
done
