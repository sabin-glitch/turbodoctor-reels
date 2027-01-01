# Reel „Toată lumea spune că viitorul este electric. Noi spunem că este electrificat.” (Toyota, hibrid vs. electric; 01.01.2027)

Cerut de Sabin pe 01.01.2027: videoclip explicativ cu **vocea lui din ElevenLabs**, cu hook-ul dictat de el („toată lumea spune că viitorul este electric, noi spunem că este electrificat”),
ce crede Toyota, noile motoare 1.5 și 2.0 gândite pentru hibrid, comparația de cost inițial și de cost de exploatare și de ce merge Toyota pe hibrid.
**Stare: aprobat de Sabin pe 02.01.2027 („te rog să-l postezi pe toate rețelele sociale… pe toate brandurile”) și programat în Metricool pe duminică, 03.01.2027, ora 17:00,
pe toate brandurile: Turbo Doctor (Facebook, Instagram, TikTok, YouTube), Dpf Doctor (Facebook, TikTok) și Injector doctor (Facebook). 99,8 s.**

## Cum e făcut

- Fără filmare: toate cadrele (`frames_base/`) sunt desenate în Python cu skia (`toy_scenes.py`), ca funcție pură de timp, legate de cuvintele vocii (`vo/cues.json`).
  Textul se așază cu `skia.textlayout` (Anton + Montserrat din `fonts/`), ca să aibă kerning și diacritice corecte.
- `toy_facts.py`: **fiecare cifră de pe ecran sau din voce, cu sursa ei**, și calculele (lei/100 km, diferența de preț, anii de amortizare, raportul bateriilor).
  `python3 toy_facts.py` le afișează și verifică cifrele rostite (42, 21, 35, 10, 70) față de calcul.
- `toy_core.py`: paletă, easing, text, forme, căutarea cuvintelor (`Wd(rând, cuvânt)`), fundal. `toy_art.py`: desenele (baterie, motor în 4 cilindri cu pistoane care merg, turbo, motor electric,
  mașina văzută din lateral cu lanțul de tracțiune electric → hibrid, priză, casă, bloc, monede).
- `toy_scenes.py`: 10 scene, tăiate în pauzele dintre rânduri (doar hook-ul ține până la „ce crede”, ca mașina hibridă cu cele 3 etichete să aibă timp de citit):
  hook (mașina electrică la priză → devine hibrid și pleacă) → TOYOTA (11,3 mil., locul 1, 42 hibride / 1,9 electrice din 100) → Akio Toyoda (citat, 30%, „dușmanul este carbonul, nu motorul”) →
  regula 1:6:90 (baterii la scară) → motoarele noi 1.5 și 2.0 (rețeta hibridului, 4 cilindri, cu sau fără turbo, −10% înălțime și volum, +15%) → prețul de cumpărare →
  cât costă 100 km → în câți ani îți scoți banii → de ce merge Toyota pe hibrid (3 cartonașe) → concluzia („ELECTRIC” → „ELECTRIFICAT”).
  Eticheta scenei (pastila galbenă) e pe ecran din primul cadru al scenei, ca trecerea să nu lase ecranul gol.
- În `reel.js` (`pipeline/examples/reel_toyota_electrificat_animatie.js`) rămân doar: titlurile `boom` din hook pe cuvintele lui (două faze), `hideCap` pe hook, `bgFix` pe toată povestea,
  culorile din subtitrări și cardul de final. Sunet: doar vocea (`out/v2.json = {"narrator": true, "orig_gain": 0, "music": false, "sfx": false}`).
- Cardul de final e cel nou, cu WhatsApp (implicit în compozitor din 01.01.2027).

## Vocea (ElevenLabs)

- Vocea „Sabin”, `eleven_v4`, fiecare rând generat separat, câte 2 variante, cu prefixul `[calm] [matter of fact]` (hook-ul: `[serious] [matter of fact] [conversational tone]`).
  Textul e în `vo_script.json` (`{ce se vede|cum se rostește}` pentru cifre: `{1:6:90.|unu, șase, nouăzeci.}`). Cost: 3.256 de credite pentru cele 24 de variante.
- Uneltele de voce sunt cele din `../anim_blowoff`, neschimbate; le copiez aici, pentru că citesc fișierele de lângă ele:
  `cp ../anim_blowoff/{make_vo.py,vo_qc.py,asr2.py,mix_qc.py,run_iso.sh} .`
- `./run_iso.sh make_vo.py lines <folderul cu variante>` alege varianta fiecărui rând (recunoaștere + măsurători; alegerile sunt în `vo/picks.json`) și scrie `vo/vo_track.wav`, `vo/timeline.json`, `vo/cues.json`.
- De ascultat de Sabin: „pariază” (rândul 2) e recunoscut „parează” de ambele recunoașteri; restul textului iese corect pe mixul final (`mix_qc.py`).

## Pași

```bash
pip install --break-system-packages skia-python
cd tools/anim_toyota && python3 toy_facts.py                                    # cifrele și verificarea lor
python3 toy_render.py --sheet 2.9,9,19.5,34.8,42.8,61.5,70.5,76.5,84.3,91.5 /tmp/s.jpg 5   # probe pe o planșă
bash new_reel.sh toyota_electrificat <un mp4 negru>                              # folderul reel-ului; apoi: audio/vo_track.wav, out/timeline.json, out/v2.json, retime.py,
                                                                                 # out/frames_meta.json = {"n_out": 2995}, reel.js din examples
N=2 python3 toy_render.py --frames /home/claude/reels/toyota_electrificat       # frames_base/ (2771 de cadre, ~6 min pe 2 nuclee; sare peste cele existente)
cd /home/claude/reels/toyota_electrificat && python3 render.py --prep --test 0.5,2.9,5.45,9,19.5,34.8,51.5,61.5,76.5,91.5,97
bash render_par.sh toyota_electrificat Toyota_Viitorul_e_electrificat 2
```

După o schimbare într-o scenă: șterg din `frames_base/` cadrele acelei scene, rulez iar `--frames` (le face doar pe cele lipsă) și `ONLY=<bucata> bash render_par.sh …`.

## Ce e al meu, nu vorbele lui Sabin (de confirmat cu el)

- „nu pariază totul pe mașina full electrică” în loc de „nu au încredere în mașina full electrică” (Toyota vinde și electrice).
- Perechea comparată: Toyota C-HR 1.8 Hybrid (32.993 €) vs. Toyota C-HR+ 57,7 kWh (38.553 €), prețuri de listă cu TVA, fără Rabla și fără reducerile de dealer.
- Prețurile medii alese pentru energie: curent acasă ≈ 1,60 lei/kWh, stație rapidă ≈ 2,60 lei/kWh; 15.000 km pe an.
- Explicațiile de pe cartonașe: „se încarcă singur, din mers”, „alimentezi oriunde, ca pe benzină”, „mai puține materii prime, mai puțină greutate”;
  „+15% drum cu aceeași benzină” (ținta de +15% eficiență desenată ca distanță); „peste 20 de ani” doar cu stații rapide (calcul: 27).
- Citatul lui Toyoda, tradus din engleză: „Oricât ar progresa electricele, cred că vor avea doar 30% din piață.” (ianuarie 2024).

## Publicarea (02.01.2027)

- Peste 90 s: pe Facebook merge ca postare video (`type: "POST"` cu `title`), nu ca Reel. Instagram Reel, TikTok și YouTube Short rămân la fel.
- Vocea e generată: `isAiGenerated: true` pe Instagram și `isAigc: true` pe TikTok; pe YouTube `isAiGeneratedContent: false`.
- Același text și aceleași hashtaguri pe toate brandurile (ca la seria din Piatra Neamț); copertă la 5.450 ms.
- Sabin a scris „mâine la ora 5 după-amiaza” la 00:51: am întrebat o dată ce zi vrea și a ales duminică, 3 ianuarie (ziua următoare din calendar).
