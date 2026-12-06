#!/bin/bash
# fin.sh <film> <Titlu_fisier>  -> lipeste segmentele, pune vocea de test, face si copia 720p
cd "$(dirname "$0")"; n=$(printf "%02d" $1); d=/home/claude/fl/seg/f$n; o=/home/claude/fl/out
ls $d/s*.mp4 | grep -v part | sort | sed "s/^/file '/;s/$/'/" > $d/list.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i $d/list.txt -c copy $d/video.mp4
python3 f$n.py audio $d/audio.wav > /dev/null 2>&1
ffmpeg -y -loglevel error -i $d/video.mp4 -i $d/audio.wav -c:v copy -c:a aac -b:a 160k -shortest -movflags +faststart $o/TurboDoctor_Film${n}_$2_preview_v2.mp4
ffmpeg -y -loglevel error -i $o/TurboDoctor_Film${n}_$2_preview_v2.mp4 -vf scale=1280:720 -c:v libx264 -crf 27 -preset fast -c:a copy -movflags +faststart $o/TurboDoctor_Film${n}_$2_preview_v2_720p.mp4
ffprobe -v error -show_entries format=duration,size -of csv=p=0 $o/TurboDoctor_Film${n}_$2_preview_v2.mp4
