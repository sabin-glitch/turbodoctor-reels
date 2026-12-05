#!/bin/bash
# rf.sh <film> "a:b a:b ..."  -> /home/claude/fl/seg/fNN/sAA.mp4 ; sare peste segmentele care exista
cd "$(dirname "$0")"; n=$(printf "%02d" $1); d=/home/claude/fl/seg/f$n; mkdir -p $d
for ab in $2; do a=${ab%%:*}; b=${ab##*:}; s=$(printf "s%02d" $a)
  [ -f $d/$s.mp4 ] || CRF=${CRF:-27} PRESET=fast python3 f$n.py seg $a $b $d/$s.mp4 >> $d/log.txt 2>&1
done
echo "GATA $2" >> $d/log.txt
