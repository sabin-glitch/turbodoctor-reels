#!/bin/bash
# Part B (the explanation) in 4 parallel chunks, then a lossless join + merged tracks.  partb_par.sh  -> $TD_WORK/pb/partB.mp4 + tracks.json
set -e
H=$(cd "$(dirname "$0")" && pwd); W=${TD_WORK:-/home/claude/work}; K=4; mkdir -p $W/pb
N=$(python3 -c "import sys; sys.path.insert(0, '$H'); from shots import T0, SEND; print(round((SEND - T0) * 30))")
for q in 0 1 2 3; do python3 "$H/build_partb.py" --range $((q * N / K)),$(((q + 1) * N / K)) --out $W/pb/pB_$q.mp4 > $W/pb/pB_$q.log 2>&1 & done
wait
: > $W/pb/pB_list.txt
for q in 0 1 2 3; do tail -n 1 $W/pb/pB_$q.log; echo "file '$W/pb/pB_$q.mp4'" >> $W/pb/pB_list.txt; done
ffmpeg -hide_banner -loglevel error -y -f concat -safe 0 -i $W/pb/pB_list.txt -c copy $W/pb/partB.mp4
python3 - "$W" <<'P'
import json, sys
T = {}
for q in range(4):
    for k, v in json.load(open(f'{sys.argv[1]}/pb/pB_{q}.tracks.json')).items(): T.setdefault(k, {}).update(v)
json.dump(T, open(f'{sys.argv[1]}/pb/tracks.json', 'w')); print('tracks', len(T))
P
GOT=$(ffprobe -v error -select_streams v:0 -count_packets -show_entries stream=nb_read_packets -of csv=p=0 $W/pb/partB.mp4)
[ "${GOT%%,*}" = "$N" ] && echo "PARTB_DONE $N frames" || { echo "PARTB_FAIL $GOT instead of $N"; exit 1; }
