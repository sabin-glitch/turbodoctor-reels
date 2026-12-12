#!/bin/bash
# cut_sheet.sh <video> <out.jpg> <cut1> <cut2> ...  -> one row per cut: 2 frames before, 5 frames from the cut on (25 fps), with the time burned in
F=$1; OUT=$2; shift 2; i=0; ROWS=()
for c in "$@"; do i=$((i+1)); s=$(python3 -c "print(f'{$c-0.08:.3f}')")
  ffmpeg -hide_banner -loglevel error -y -ss $s -i "$F" -frames:v 1 -vf "scale=360:-1,tile=7x1" -update 1 /tmp/cutrow_$i.jpg; ROWS+=(-i /tmp/cutrow_$i.jpg); done
ffmpeg -hide_banner -loglevel error -y "${ROWS[@]}" -filter_complex "vstack=inputs=$i" -q:v 3 "$OUT"; echo "$OUT rows=$i"
