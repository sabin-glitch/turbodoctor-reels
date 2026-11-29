#!/bin/bash
# Renders every shot that is not on disk yet (safe to restart): out/<part>_<shot>.png, RGBA 1080x1920.
cd "$(dirname "$0")"
PY=${PY:-/home/claude/venv/bin/python}
for part in ${@:-inj tank nox}; do
  [ -f out/$part.blend ] || $PY adblue.py build $part 2>&1 | grep saved >> out/queue.log
  $PY adblue.py shots $part 2>&1 | grep --line-buffered "DONE\|rror" >> out/queue.log
done
echo ALLDONE >> out/queue.log
