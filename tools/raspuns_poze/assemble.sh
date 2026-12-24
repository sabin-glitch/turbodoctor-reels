#!/bin/bash
# Build the reel folder from Sabin's clip + the explanation (Part B).  assemble.sh <slug> [skip-partb]
# Needs in $TD_WORK (default /home/claude/work): clip_sdr.mp4 (sdr.sh of his clip), z1/ z2/ (the photos), pb/eng pb/wide pb/extr (frames of the
# existing 3D films), vo_pick/ (the voice takes, prefix "ax").  It deletes and rebuilds /home/claude/reels/<slug>.
set -e
H=$(cd "$(dirname "$0")" && pwd); T=$(cd "$H/../.." && pwd); W=${TD_WORK:-/home/claude/work}; SLUG=$1; R=/home/claude/reels/$SLUG
[ -n "$SLUG" ] || { echo "usage: $0 <slug> [skip-partb]"; exit 1; }
if [ "$2" != "skip-partb" ]; then bash "$H/partb_par.sh"; fi
END=$(python3 -c "import sys; sys.path.insert(0, '$H'); from shots import SEND; print(SEND)")
ffmpeg -hide_banner -loglevel error -y -i $W/clip_sdr.mp4 -i $W/pb/partB.mp4 -filter_complex "[0:v]fps=30,setsar=1,format=yuv420p[a];[1:v]fps=30,setsar=1,format=yuv420p[b];[a][b]concat=n=2:v=1:a=0[v];[0:a]apad[au]" \
  -map "[v]" -map "[au]" -t $END -c:v libx264 -preset fast -crf 12 -pix_fmt yuv420p -c:a aac -b:a 256k $W/pb/source.mp4
ffprobe -v error -show_entries stream=codec_type,nb_frames,duration -of compact $W/pb/source.mp4
rm -rf "$R"; bash "$T/new_reel.sh" "$SLUG" $W/pb/source.mp4
python3 "$H/sched.py" "$R" final "$H/orig.json"
cd "$R" && python3 "$T/tools/vo_clip/build_vo_clip.py" "$R" $W/vo_pick ax > out/vo_build.log 2>&1; tail -n 22 out/vo_build.log
echo '{"cuts": false, "speed": 1.0, "music_gain": 0.5, "narrator": true, "orig_gain": 1.0, "orig_duck": 0.0}' > out/v2.json
python3 retime.py; python3 extract_frames.py | tail -n 1
python3 - "$W" "$R" <<'P'
import json, sys
W, R = sys.argv[1:]; T = json.load(open(f'{W}/pb/tracks.json'))
for k, v in T.items(): json.dump(v, open(f'{R}/out/track_{k}.json', 'w'))
print('tracks', len(T))
P
echo '{"t": 1.6}' > out/cover_t.json
echo "ASSEMBLED $R  (now reel.js, then render.py --prep --test ..., then pipeline/render_par.sh)"
