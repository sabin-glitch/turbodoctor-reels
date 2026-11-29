#!/bin/bash
# render_all.sh 2 3 4 ...  -> renders the listed films one after another (log: final/render_all.log)
cd "$(dirname "$0")"
for F in "$@"; do ./render_film.sh $F >> final/render_all.log 2>&1; done
echo ALLDONE >> final/render_all.log
