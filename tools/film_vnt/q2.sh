#!/bin/bash
# q2.sh "a:b a:b ..."  -> seg2/sAA.mp4 (AA = primul rand); sare peste segmentele care exista deja
cd /home/claude/vf; mkdir -p seg2
for ab in $@; do a=${ab%%:*}; b=${ab##*:}; n=$(printf "s%02d" $a)
  [ -f seg2/$n.mp4 ] || { CRF=28 PRESET=fast python3 film2.py seg $a $b seg2/$n.new.mp4 >> out/q2.log 2>&1 && mv -f seg2/$n.new.mp4 seg2/$n.mp4; }
done
echo "GATA $(date +%H:%M:%S) $@" >> out/q2.log
