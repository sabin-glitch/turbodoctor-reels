# Videoclip: Clapeta de evacuare (cererea 36dac8f8)

Produs 2026-12-24. Durată 2:59 (2:51 voce + cardul de final). Voce ElevenLabs „Sabin” (eleven_v4, 2 duble pe propoziție, 30 de propoziții): 3.148 credite.

- `clapeta.py`: compozitor skia, pe voce. Stă în `turbodoctor-reels/tools/app_clapeta/`; importă `../app_ulei_filtre/ulei.py` (din productie/app_ulei_filtre). `--sheet t1,t2 nume.jpg`, `--frames <dir> a b`.
- `flap_blender.py`: modelul 3D al clapetei (generic, reconstruit, nu după un cod de piesă). `sec 0 25`, `stuck`, `ext`; rulat cu bpy 5.0.1 / Python 3.11. Randările sunt în `flap/`.
- Alte imagini: motorul din ramura `claude/motor-4-cilindri` (A_motor, D_cilindru), turbina din `tools/blender_turbo_lagare`, filtrul de particule din `tools/blender_dpf`.
- `vo_script.json` + `make_vo.py lines` -> `vo/`. Dublele sunt în `lines/`; se descarcă direct de pe elevenlabsusercontent.com.
- Montaj: `new_reel.sh app_clapeta <mp4 negru cu pistă audio mută, 178,7 s>`, `frames_base` = legătură către cadre, `vo_track.wav` în audio/, `timeline.json` în out/, `out/v2.json` narrator, `out/frames_meta.json` {"n_out": 5361}, `retime.py`, `render_par.sh app_clapeta Clapeta_de_evacuare`.
