# Seria AdBlue — scenarii, voce, montaj

Filmul lung „Sistemul AdBlue: cum funcționează” (60 de rânduri, ~7:46) și seria „De ce se strică sistemul AdBlue” (17 episoade, ~1:40 fiecare), 9:16, vocea „Sabin” (ElevenLabs, eleven_v4).

## Scenarii
- `film_lung.py` (ROWS), `episoade.py` + `ep_a/b/c.py` (EP), `statx.py` (`rows_full(e)` adaugă formula de final C1/C2), `cauze.py`, `note_surse.md`.
- Fiecare rând: (text vorbit, descrierea imaginii, textul de pe ecran, surse). Textele se spun exact cum sunt scrise.

## Voce
- `vo_prep.py` -> `vo/lines.json` (266 de replici unice, pronunții: e-ge-re, nox, es-ce-re ...).
- `vo_batch.py` / `vo_gens.py` / `vo_fetch.sh` -> pachete MP3 pe ramura `sources` (`adbsdbNN.mp4`), `vo_split.py` -> `vo/takes/LNNN.wav`, `vo/meas.json`; verificare ASR în `vo/asr.json`.
- Fișierele audio nu sunt în git (`vo/raw`, `vo/takes`); pachetele brute stau pe ramura `sources`.

## Imagine
- Plăcile 3D vin din `tools/blender_adblue/out` (injector, rezervor + unitate, senzor NOx, ansamblul `ans`) și `mot_*.png` (motorul).
- `comp/shots.py` alege placa pentru fiecare rând din descriere (`OVR` = alegeri făcute de mână), `comp/film.py` compune cadrele (skia), `comp/proof_sheet.py` face o foaie de control.

## Comenzi
```
cd comp && FILM=3 python3 film.py --list          # placa aleasă pe fiecare rând
cd comp && FILM=3 python3 proof_sheet.py          # proof/sheet_3.jpg
./render_film.sh 3      # -> final/TurboDoctor_AdBlue_ep03_<nume>.mp4 + _coperta.jpg
./render_film.sh L      # filmul lung
./render_all.sh L 1 2 … # mai multe la rând (log: final/render_all.log)
```
Python: `/home/claude/venv_comp/bin/python` (skia-python, opencv, soundfile).
