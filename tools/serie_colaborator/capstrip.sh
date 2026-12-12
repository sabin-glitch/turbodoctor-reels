#!/bin/bash
# capstrip.sh <NN> : the collaborator's burned captions, every 0.2 s, as a reading aid for the transcript
N=$1; E=$(python3 -c "import json;print(json.load(open('/home/claude/work/cfg/v$N.json'))['end']/25+0.4)")
ffmpeg -hide_banner -loglevel error -y -t $E -i /home/claude/work/in/v$N.mp4 -vf "fps=5,crop=888:120:96:1236,scale=370:50,tile=7x30" -frames:v 1 -update 1 -q:v 3 /home/claude/work/capchk/strip$N.jpg
