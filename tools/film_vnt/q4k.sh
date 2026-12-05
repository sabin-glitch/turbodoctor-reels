#!/bin/bash
# planse la rezolutie dubla pentru varianta 4K (esantioane la jumatate: acelasi zgomot pe suprafata de ecran)
cd /home/claude/vf
export PLATES=/home/claude/vf/plates4k
run(){ echo "== $* $(date +%H:%M:%S)" >> out/q4k.log; "$@" 2>&1 | grep -E "PLATE|Error|Traceback" >> out/q4k.log; }
export SPP=20
RES=3240 run python3 front.py fixS
RES=3240 run python3 front.py fixL
RES=3240 run python3 front.py vnt 0
RES=3240 run python3 side.py wg 0
RES=3240 run python3 mech.py mx
RES=3000 run python3 act.py sx
RES=3000 run python3 act.py ex
RES=3000 run python3 act.py vac
export SPP=15
RES=3240 run python3 anim.py fv
RES=3240 run python3 anim.py fw
RES=3240 run python3 anim.py ww
RES=3240 run python3 anim.py wg
RES=2400 run python3 anim.py mq
RES=2400 run python3 anim.py can p
RES=2400 run python3 anim.py can v
RES=2400 run python3 anim.py can s
RES=2400 run python3 anim.py ae
echo "== GATA $(date +%H:%M:%S)" >> out/q4k.log
