#!/bin/bash
# coada de randare a starilor fine (in ordinea importantei)
cd /home/claude/vf
export PLATES=/home/claude/vf/plates SPP=30
run(){ echo "== $* $(date +%H:%M:%S)" >> out/qa.log; "$@" 2>&1 | grep -E "PLATE|Error|Traceback" >> out/qa.log; }
RES=1620 run python3 anim.py fv
RES=1620 run python3 anim.py fw
RES=1200 run python3 anim.py mq
RES=1620 run python3 anim.py ww
RES=1620 run python3 anim.py wg
RES=1200 run python3 anim.py ae
RES=1200 run python3 anim.py can p
RES=1200 run python3 anim.py can v
RES=1200 run python3 anim.py can s
echo "== GATA $(date +%H:%M:%S)" >> out/qa.log
