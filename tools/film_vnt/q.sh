#!/bin/bash
cd /home/claude/vf
run(){ [ -f seg/$3.mp4 ] || CRF=27 python3 film.py seg $1 $2 seg/$3.mp4 >> out/q.log 2>&1; }
(run 1 3 s01; run 33 42 s33; run 54 65 s54) &
(run 16 23 s16; run 43 53 s43; run 66 78 s66; run 79 82 s79) &
wait
