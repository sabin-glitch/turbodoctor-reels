#!/bin/bash
# render.sh <film> <nume fișier>  — două procese pe cadre, lipire, voce (normalizată la -15 LUFS)
f=$1; name=$2; cd /home/claude/work/promo; O=/home/claude/work/out; export PRESET=${PRESET:-veryfast} CRF=${CRF:-18}
nf=$(python3 pk.py $f info 2>/dev/null | grep -o 'cadre [0-9]*' | cut -d' ' -f2); h=$((nf/2))
python3 pk.py $f seg 0 $h $O/${f}_a.mp4 > $O/${f}_a.log 2>&1 &
python3 pk.py $f seg $h $nf $O/${f}_b.mp4 > $O/${f}_b.log 2>&1 &
wait
printf "file '%s'\nfile '%s'\n" $O/${f}_a.mp4 $O/${f}_b.mp4 > $O/${f}.txt
ffmpeg -v error -y -f concat -safe 0 -i $O/${f}.txt -c copy $O/${f}_v.mp4
python3 pk.py $f audio $O/${f}.wav > /dev/null 2>&1
ffmpeg -v error -y -i $O/${f}_v.mp4 -i $O/${f}.wav -c:v copy -af "loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000" -c:a aac -b:a 192k -movflags +faststart $O/$name
echo "GATA $f $(ffprobe -v error -show_entries format=duration,size -of csv=p=0 $O/$name)" >> $O/done.log
