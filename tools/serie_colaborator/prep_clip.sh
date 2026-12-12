#!/bin/bash
# prep_clip.sh <NN>: cleaned collaborator clip -> reel folder c<NN>, transcription windows
set -e
N=$1; W=/home/claude/work; R=/home/claude/reels/c$N
ffmpeg -hide_banner -loglevel error -y -i $W/clean/v${N}_clean_noaudio.mp4 -i $W/clean/v${N}_audio.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest $W/clean/v${N}_clean.mp4
TD_FPS=25 bash /home/claude/turbodoctor-reels/new_reel.sh c$N $W/clean/v${N}_clean.mp4 > /dev/null
ffmpeg -hide_banner -loglevel error -y -i $W/clean/v${N}_audio.wav -ac 1 -ar 16000 $R/audio/voice16k.wav
ffmpeg -hide_banner -loglevel error -y -i $W/clean/v${N}_audio.wav -ac 1 -ar 48000 $R/audio/src48.wav
cd $R && python3 transcribe.py > out/tr1.log 2>&1 && python3 $W/auto_wins.py $R > /dev/null && python3 transcribe2.py 2>&1 | grep -v sandbox > out/tr2.log
echo '{"cuts": false, "speed": 1.0, "music_gain": 0.5, "fps": 25, "end_card": 4.0, "presence_db": 6.5, "denoise": false}' > out/v2.json
echo "prep ok c$N $(ffprobe -v error -show_entries format=duration -of csv=p=0 src/cfr.mp4)"
