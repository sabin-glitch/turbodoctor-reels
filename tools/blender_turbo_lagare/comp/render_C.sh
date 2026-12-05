#!/bin/bash
# Varianta C (rulmenti): cele 4 filme (9:16 / 16:9, cu texte / curat), buclele cartusului si cadrele fixe.
cd "$(dirname "$0")"
mkdir -p final stills
run() {  # FMT CLEAN name
  local f="final/$3.mp4"
  [ -s "$f" ] && { echo "skip $f"; return; }
  CLEAN=$2 FMT=$1 VAR=C python3 comp.py --out "$f.tmp.mp4" 2>&1 | grep -v Fontconfig
  mv "$f.tmp.mp4" "$f" && echo "DONE $f $(du -h "$f" | cut -f1)"
}
run V 0 TurboDoctor_Turbina_Rulmenti_9x16 &
run H 0 TurboDoctor_Turbina_Rulmenti_16x9 & wait
run V 1 TurboDoctor_Turbina_Rulmenti_curat_9x16 &
run H 1 TurboDoctor_Turbina_Rulmenti_curat_16x9 & wait
for f in V H; do
  CLEAN=1 FMT=$f VAR=C python3 comp.py --stills 2>&1 | grep -v Fontconfig
  n=$([ $f = V ] && echo 9x16 || echo 16x9)
  FMT=$f python3 cart.py --out final/TurboDoctor_Cartus_Rulmenti_bucla_$n.mp4 --still stills/TurboDoctor_Cartus_Rulmenti_$f.jpg 2>&1 | grep -v Fontconfig
done
echo ALLDONE
