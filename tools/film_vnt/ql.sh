#!/bin/bash
cd /home/claude/vf; mkdir -p segL
run(){ [ -f segL/$3.mp4 ] || ORIENT=L CRF=25 python3 film.py seg $1 $2 segL/$3.mp4 >> out/ql.log 2>&1; }
(run 1 8 s01; run 24 32 s24; run 43 53 s43; run 66 78 s66) &
(run 9 15 s09; run 16 23 s16; run 33 42 s33; run 54 65 s54; run 79 82 s79) &
wait
