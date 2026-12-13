#!/bin/bash
# deleak2_all.sh NN ...: rebuild the frames under their light leaks with the estimated leak layer (leakmodel/L.npy), put the picture into the reel, re-extract frames
W=/home/claude/work
for N in "$@"; do
  if [ "$N" = "22" ]; then R=/home/claude/reels/pilot22_pilitura; else R=/home/claude/reels/c$N; fi
  python3 $W/deleak2.py $W/in/v$N.mp4 $W/clean/v${N}_clean_noaudio.mp4 $W/cfg/v$N.json $W/clean3/v${N}_noaudio.mp4 || { echo "DELEAK_FAIL $N"; continue; }
  ffmpeg -hide_banner -loglevel error -y -i $W/clean3/v${N}_noaudio.mp4 -i $W/clean/v${N}_audio.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest $R/src/cfr.mp4 || { echo "MUX_FAIL $N"; continue; }
  if [ "$N" = "09" ]; then   # c09 was built with the old defaults (30 fps, 7.5 s card): same settings as the series, full rebuild of the timeline
    echo '{"cuts": false, "speed": 1.0, "music_gain": 0.5, "fps": 25, "end_card": 4.0, "presence_db": 6.5, "denoise": false}' > $R/out/v2.json
    python3 $W/mkreel.py 09 > $R/out/mkreel_full.log 2>&1 || { echo "EXTRACT_FAIL $N"; continue; }
  else
    (cd $R && python3 extract_frames.py > out/extract.log 2>&1) || { echo "EXTRACT_FAIL $N"; continue; }
  fi
  echo "OK $N $(python3 -c "import json;d=json.load(open('$W/clean3/v${N}_noaudio.mp4.json'));print('cuts',d['cuts_in_leaks'],'repeated',d['repeated'])")"
done
echo ALL_DONE
