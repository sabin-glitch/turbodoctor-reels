# Filmul „Turbina cu geometrie variabilă” (previzualizarea landscape v2, 5.12.2026)

Film explicativ lung (82 de rânduri, 9 capitole, aproximativ 14 minute), 1920×1080. Nepublicat: așteaptă confirmarea lui Sabin; după aceea se fac vocea „Sabin” și randarea 4K.

## Varianta curentă (v2, landscape nativ)

- `script.py` – scenariul cu vocabularul revizuit pe 5.12.2026 (generat din `newtext.py`; `script_v1.py` este textul din 4.12).
- `anim.py` – planșele 3D noi (Blender `bpy`, Cycles): stări dese pentru palete (`fv`, 29), clapeta wastegate (`wg`, 21), mecanism în vedere 3/4 (`mq`, 29), capsule (`can p|v|s`, câte 19), actuatorul electronic (`ae`, 31) și buclele roții cu trei trepte de estompare (`fw`, `ww`). Refolosește `base.py`, `front.py`, `side.py`, `mech.py`, `act.py`. Coada de randare: `qa.sh`.
- `eng2.py`, `sch2.py`, `sch.py`, `film2.py` – montajul 2D (skia), 1920×1080 (`SCALE=2` pentru 4K, cu planșele randate la `RES` dublu):
  - `python3 film2.py still RAND U out.png` – un cadru;
  - `CRF=28 PRESET=fast python3 film2.py seg A B out.mp4` – rândurile A…B;
  - `python3 film2.py audio out.wav` – vocea montată pe cronologia filmului;
  - `q2.sh "1:3 4:8 …"` – coada de segmente; `sheet2.sh`, `sheet8.py` – planșe de control.
- `ttsgen.py` – vocea de test, generată local și gratuit cu Piper (vocea românească „mihai”); `vo/say2.json` (textul rostit), `vo/durs2.json` (duratele).

## Reguli de vocabular (cerute de Sabin pe 5.12.2026)

- Niciodată „îndeasă” despre turbină: „comprimă aerul și îl introduce cu forță în motor” / „comprimă aerul către motor”.
- Niciodată „melc” pentru carcasa de evacuare: „carcasa de evacuare” (carcasa turbinei), iar canalul în spirală este „voluta” (volută îngustă / largă, raport A/R).
- Vocea de test nu se face cu ElevenLabs. ElevenLabs (vocea „Sabin”) se folosește doar pentru varianta finală, după confirmare.

## Varianta veche (v1, 4.12.2026)

`film.py`, `eng.py` – primul montaj (portret și landscape prin `ORIENT=L`), cu `vo/say.json`, `vo/durs.json`.

Straturile turbinei aprobate vin din `tools/blender_turbo_lagare`, bucla motorului din `tools/blender_motor4` (ramura `claude/motor-4-cilindri`). Planșele randate nu sunt în depozit.
