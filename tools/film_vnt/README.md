# Filmul „Turbina cu geometrie variabilă” (previzualizare, 4.12.2026)

- `script.py` – scenariul aprobat (82 de rânduri, 9 capitole).
- `base.py`, `front.py`, `side.py`, `mech.py`, `act.py` – planșele 3D (Blender `bpy`, Cycles, PNG transparent + JSON cu proiecția). Refolosesc `tools/blender_turbo_lagare/turbo.py`.
- `eng.py`, `sch.py`, `film.py` – montajul 2D (skia): `film.py seg A B out.mp4`, `film.py still RAND U out.png`, `film.py audio out.wav`. `SCALE=2` pentru 4K (planșele trebuie randate din nou cu `RES` dublu).
- `vo/say.json` – textul rostit; `vo/durs.json` – duratele replicilor. Vocea de previzualizare: ElevenLabs „Claudiu Mihai Ciobanu” (eleven_v4). Varianta finală: vocea „Sabin”.
- Straturile turbinei aprobate vin din `tools/blender_turbo_lagare`, bucla motorului din `tools/blender_motor4` (ramura `claude/motor-4-cilindri`).

Nepublicat. Așteaptă confirmarea lui Sabin; după aceea: vocea lui și randarea 4K.
