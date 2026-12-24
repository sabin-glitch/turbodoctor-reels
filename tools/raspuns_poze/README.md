# Răspuns la un comentariu, cu explicație pe pozele piesei („Răspuns pentru Axa Automobile”, 24.12.2026)

Reel de răspuns în două părți (2:17): filmarea lui Sabin, neatinsă, cu comentariul de pe TikTok în stânga, apoi o explicație cu vocea lui din
ElevenLabs pe pozele piesei (prima recondiționare și revenirea în garanție) și pe grafica 3D din Blender. Aprobat pe 24.12.2026 și programat în
aceeași zi pe cele patru rețele ale brandului Turbo Doctor. `reel.js`: `pipeline/examples/reel_axa_corp_strain_raspuns_poze_3d.js`.

## Fișiere

| Fișier | Rol |
|---|---|
| `lines.json` | rândurile vocii, cu pauza dinaintea fiecăruia (`gap`); `{afișat\|rostit}` pentru cifre |
| `orig.json` | cuvintele lui Sabin din filmare, cu timpi, pentru subtitrările primei părți |
| `sched.py <reel> pass1\|final [orig.json]` | scrie `vo_script.json`: `pass1` pune rândurile departe unul de altul, doar ca să măsoare variantele; `final` le pune unul după altul |
| `shots.py` | tabelul cadrelor: poza, mișcarea lentă (vedere A → vedere B), punctele de urmărit, cadrele 3D; tăieturile cad pe început de frază |
| `pb_lib.py` | poza cu rotația EXIF și profilul de culoare aplicate, marginile extinse, mișcarea și conversia punct din poză → punct pe ecran |
| `build_partb.py` | randează explicația și scrie `tracks.json` (inelele și etichetele urmăresc punctele din poze). `--sheet foaie.jpg 3` = foaie de control în ~12 s, `--range a,b` = o bucată, `--jpg-dir <folder>` = scrie cadrele direct în `frames_base/` |
| `partb_par.sh`, `assemble.sh <slug>` | explicația în 4 procese; apoi filmarea + explicația, folderul reel-ului, vocea, timeline-ul și traseele |
| `shot.py` | cadre noi din scena Blender a turbinei (`../blender_turbo_lagare/out/turbo.blend`, bpy 5.0.1): gura de admisie, roata care se învârte (`loop`), roata la turație mare (`still` cu `mblur`), corpul străin (`berry`) |
| `c3d.py`, `cam3d.py` | montajul cadrelor noi: aerul, obiectul care intră cu el, lovitura fiecărei palete, urma care se învârte cu roata, eticheta „Animație 3D ilustrativă” |
| `prev_sheet.py` | cadrele din `preview/` alăturate, pentru verificare |

## Pașii

1. În `/home/claude/work` (sau `TD_WORK`): `clip_sdr.mp4` (filmarea, prin `pipeline/sdr.sh`), pozele în `z1/` și `z2/`.
2. Cadrele 3D existente, ca `pb/<nume>/f_%04d.jpg`: `eng` = toată bucla `Motor4_A_motor_bucla.mp4` (branch `claude/motor-4-cilindri`, `tools/blender_motor4/media/`);
   `wide` = 102 cadre de la 5,6 s și `extr` = primele 99 de cadre din `../blender_turbo_lagare/animatii/TurboDoctor_Turbina_Lagare_Flotante_curat_9x16.mp4`.
3. Cadrele 3D noi: `shot.py`. Cele randate pentru acest reel (roata la 20 de unghiuri, turația mare, bobița) sunt refolosibile și stau în
   `reel-axa/sursa/reel-axa-cadre-3d.tar`, în fișierele proiectului „Raspunsuri comentarii Video”.
4. Vocea: fiecare rând generat separat, 2 variante (`eleven_v4`, vocea „Sabin”, `[calm] [matter of fact]` în față). `sched.py … pass1`, apoi
   `../vo_clip/build_vo_clip.py` alege varianta, apoi cadrele din `shots.py` se așază pe timpii vocii.
5. `assemble.sh <slug>`, `reel.js`, `render.py --prep --test …`, apoi `LOUD2=1 bash render_par.sh <slug> <Nume_Fisier>`.

Pentru alt reel: copiezi folderul, schimbi `lines.json`, `orig.json` și `shots.py`.

## Ce am învățat

- **Notele se termină cu 0,3 s înainte de tăietură.** Stingerea ține 0,2–0,25 s; cu mai puțin, eticheta rămâne 3–4 cadre peste poza următoare.
- **Ultimul cuvânt al filmării rămâne scris peste prima poză** (subtitrarea mai stă 0,3 s): se ascunde cu `hideCap: [[tăietura, tăietura + .35]]`.
- O etichetă `call` începe să se scrie la 0,42 s după `t0`: pe un cadru scurt pornește la 0,2–0,3 s după tăietură, altfel nu se apucă să se citească.
- O poză întunecată sub un card mare se luminează la loc (`UNDIM`) înainte să apară inele pe ea.
- Cardul mare al comentariului se face autocolant în stânga (`compact`, `w`), iar eticheta hook-ului se stinge înainte să se micșoreze cardul.
- În reel nu apar telefonul clientului, AWB-ul, fișa de recepție sau numărul mașinii, deși sunt printre poze.
- Afirmațiile despre piesă pe care nu le-a spus Sabin i se dau separat, ca listă de confirmat, împreună cu reelul.
