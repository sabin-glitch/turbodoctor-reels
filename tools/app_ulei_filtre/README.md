# Videoclip aplicație: „Turbină recondiționată: de ce schimbăm uleiul, filtrele și curățăm admisia” (cererea 0d347f42, Piatra Neamț, 26.11.2026)

Imaginea e compusă pe voce cu `ulei.py` (skia), la fel ca `app_joc_radial/joc.py`:
- turbina în secțiune: straturile Blender din `tools/blender_turbo_lagare` (`tar xf layers.tar` în `out/`), prin `comp/comp.py`;
- motorul în secțiune: buclele Blender de pe ramura `claude/motor-4-cilindri` (`tools/blender_motor4/media/*_alfa.webm`), decodate cu `ffmpeg -c:v libvpx-vp9 -i X.webm -pix_fmt rgba <plan>/f%04d.png` în `$MOTOR4/<plan>/` (A_motor, D_cilindru) + `info.json` (ancore). Uleiul din baie e trecut din portocaliu în brun cu o mască de culoare (`eng_img(..., dirt=True)`);
- desenate 2D: filtrul de ulei cu supapa de ocolire, filtrul de aer, traseul de admisie cu intercooler, coloanele fără/cu, lista finală.
Regia e legată de cuvinte: `W(rând, 'cuvânt')` din `vo/cues.json`. `python3 ulei.py --sheet 3,20,41 nume.jpg` planșă · `--frames <dir> [a b]` cadrele (4 procese, cam 8 minute în total).
Vocea: `lines/` (două variante pe propoziție, eleven_v4, vocea Sabin), `make_vo.py lines lines/`.
Montaj: `new_reel.sh app_ulei_filtre <mp4 negru 126,97 s>`; dacă mp4-ul negru nu are sunet, `audio/src48.wav` și `audio/voice16k.wav` trebuie create ca liniște de aceeași durată (altfel `audio.py` cade); `vo_track.wav` + `timeline.json`, `out/v2.json` doar voce, `retime.py`, `frames_meta.json` {"n_out": 3809}, `reel.js` de aici, `finish.sh`. Fișierul final a ieșit 56 MB și l-am recodat la crf 22, maxrate 2,7 Mbps, ca să rămână sub 50 MB pentru aplicație.
Cost voce: 4.498 de credite ElevenLabs (23 de propoziții × 2 variante).
