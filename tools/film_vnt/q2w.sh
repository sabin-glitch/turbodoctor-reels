#!/bin/bash
# asteapta sa se termine cozile in lucru, apoi randeaza segmentele cerute
cd /home/claude/vf
sleep 3
while pgrep -f "film2.py seg" > /dev/null; do sleep 4; done
./q2.sh $@
