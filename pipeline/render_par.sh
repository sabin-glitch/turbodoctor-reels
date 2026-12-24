#!/bin/bash
# finish.sh with the full render split into parallel chunks: render_par.sh <slug> <Nume_Fisier> [chunks, default 4]
# Same result as finish.sh, about 3x faster on 4 cores (2:17 reel, 4110 frames: ~4 min). Run --prep --test before, as usual.
# LOUD2=1 adds the two-pass loudness (loud2.py). ONLY=2 re-renders just that chunk (0-based) and joins it with the ones already
# there: enough when a label changed in one part of the reel. DELIVER=<dir> writes somewhere else than /home/claude/deliver.
R=/home/claude/reels/$1; NAME=$2; K=${3:-4}; DEL=${DELIVER:-/home/claude/deliver}; cd "$R" || exit 1
[ -n "$NAME" ] || { echo "usage: $0 <slug> <Nume_Fisier> [chunks]"; exit 1; }
N=$(python3 -c "import json;print(json.load(open('out/frames_meta.json'))['n_out'])")
for q in $(seq 0 $((K - 1))); do
  [ -z "$ONLY" ] || [ "$ONLY" = "$q" ] || continue
  python3 render.py --full --start $((q * N / K)) --end $(((q + 1) * N / K)) --out out/vchunk_$q.mp4 > out/render_$q.log 2>&1 &
  sleep 2   # each start rewrites out/data.js and out/sfx.json: not all at the same moment
done
wait
: > out/vchunks.txt
for q in $(seq 0 $((K - 1))); do
  grep -q "render done" out/render_$q.log || { echo "RENDER_FAIL $1 chunk $q"; tail -n 3 out/render_$q.log; exit 1; }
  echo "file '$R/out/vchunk_$q.mp4'" >> out/vchunks.txt
done
ffmpeg -hide_banner -loglevel error -y -f concat -safe 0 -i out/vchunks.txt -c copy out/video_noaudio.mp4 || { echo "CONCAT_FAIL $1"; exit 1; }
GOT=$(ffprobe -v error -select_streams v:0 -count_packets -show_entries stream=nb_read_packets -of csv=p=0 out/video_noaudio.mp4)
[ "${GOT%%,*}" = "$N" ] || { echo "FRAMES_FAIL $1: $GOT instead of $N"; exit 1; }
python3 audio.py > out/audio.log 2>&1 || { echo "AUDIO_FAIL $1"; exit 1; }
[ -z "$LOUD2" ] || python3 loud2.py > out/loud2.log 2>&1 || { echo "LOUD2_FAIL $1"; exit 1; }
mkdir -p "$DEL"; OUT=$DEL/TurboDoctor_${NAME}.mp4
ffmpeg -hide_banner -loglevel error -y -i out/video_noaudio.mp4 -i audio/mix_final.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT" || { echo "MUX_FAIL $1"; exit 1; }
SZ=$(stat -c %s "$OUT"); if [ $SZ -gt 85000000 ]; then ffmpeg -hide_banner -loglevel error -y -i "$OUT" -c:v libx264 -preset medium -crf 20 -maxrate 10M -bufsize 20M -pix_fmt yuv420p -c:a copy -movflags +faststart "${OUT%.mp4}_tmp.mp4" && mv "${OUT%.mp4}_tmp.mp4" "$OUT"; fi
CT=$(python3 -c "import json,os;print(json.load(open('out/cover_t.json'))['t'] if os.path.exists('out/cover_t.json') else 1.2)")
ffmpeg -hide_banner -loglevel error -y -ss $CT -i "$OUT" -frames:v 1 -q:v 2 "$DEL/TurboDoctor_${NAME}_coperta.jpg"
python3 verify_sync.py > out/verify.log 2>&1
echo "FINISH_OK $1 $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")s $(du -h "$OUT" | cut -f1)"
