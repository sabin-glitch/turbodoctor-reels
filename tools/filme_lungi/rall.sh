#!/bin/bash
# randeaza din nou filmele date (toate segmentele), cate doua procese pe film: ./rall.sh "3 4 6"
cd "$(dirname "$0")"
for n in $1; do
  rm -rf /home/claude/fl/seg/f0$n
  if [ "$n" = "3" ]; then A="1:3 8:11 16:21 26:29"; B="4:7 12:15 22:25 30:35"; elif [ "$n" = "4" ]; then A="1:2 7:10 16:19 24:27"; B="3:6 11:15 20:23 28:33"; else A="1:3 8:11 16:19 24:27"; B="4:7 12:15 20:23 28:33"; fi
  ./rf.sh $n "$A" & ./rf.sh $n "$B" & wait
  echo "FILM $n GATA $(date +%H:%M:%S)" >> /home/claude/fl/seg/rall.log
done
