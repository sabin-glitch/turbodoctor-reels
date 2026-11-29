# Piesele sistemului AdBlue (SCR) · Blender (29.11.2026)

Modele 3D făcute în Blender pentru explicațiile video Turbo Doctor despre AdBlue (seria „De ce se strică sistemul AdBlue” și filmul lung): **injectorul de AdBlue**, **rezervorul de AdBlue cu unitatea de alimentare** și **senzorul NOx**. Fiecare piesă e întreagă (exterior) și în secțiune, cu lichidele „grafice” (AdBlue albastru, lichid de răcire roz, gaze portocalii).

## Ce conține fiecare model

**Injectorul (supapa de dozare, tipul VW 2.0 TDI EA288 / Bosch, N474)**
- Exterior: racordul de AdBlue sus (cu inel de etanșare), corpul de plastic cu mufa electrică, cămașa de răcire din inox cu cele două racorduri de lichid de răcire, flanșa, vârful.
- Secțiune: filtrul de la intrare, bobina pe carcasă, miezul fix, arcul, armătura și acul (altă nuanță: piesele care se mișcă), bila acului pe scaun, cele două orificii, cămașa de răcire cu peretele de ghidare (lichidul coboară pe exterior, se întoarce sub perete, lângă vârful fierbinte, și urcă pe interior), contactele mufei.
- Montajul: pâlnia de pe eșapament, garnitura, clema cu șurubul; cele două jeturi de AdBlue.

**Rezervorul (tipul VW MQB / Passat B8, circa 13 litri)**
- Rezervorul din plastic, cu nervuri, prinderile cu bucșe și cauciucuri, țeava de umplere cu coliere, gura de umplere cu inelul magnetic, bușonul albastru, conducta de aerisire cu vasul de expansiune, peretele împotriva valurilor, clapeta antiretur de la capătul țevii de umplere.
- Unitatea de alimentare din fundul rezervorului (inel de fixare tip baionetă, garnitură): filtrul plisat, încălzitorul din aluminiu cu nervuri și elementul PTC, senzorul de temperatură, senzorul de nivel cu ultrasunete și tubul lui (cu găuri jos și aerisire sus).
- Modulul cu pompe, prins dedesubt cu trei șuruburi în cauciucuri: pompa de AdBlue și pompa de retur (bobină, piston, arc, membrană, supape), amortizorul de pulsații, canalele, ieșirea cu cupla rapidă și conducta încălzită, mufa.

**Senzorul NOx (sondă + cablu + unitate de comandă)**
- Sonda: tubul de protecție exterior (8 găuri sus) și cel interior (6 găuri jos), filetul M20 × 1,5 uns, garnitura, hexagonul de 22 mm, carcasa cu crestăturile de sertizare, garnitura cablului.
- Secțiune: elementul plan de zirconiu (întreg, cu stratul poros la vârf), izolatorii ceramici, etanșarea de talc, contactele, firele.
- Cablul și unitatea de comandă din aluminiu, cu două urechi de prindere, eticheta și mufa cu 5 pini.
- O schemă mărită a vârfului elementului (nu la scară): bariera de difuzie, camera 1 cu electrozii pompei de oxigen, a doua barieră, camera 2 cu electrodul de măsurare, canalul de aer de referință, încălzitorul.

## Fișiere

| Fișier | Ce e |
|---|---|
| `adblue.py` | modelele (Python pentru Blender 5.0, `bpy`), materialele, lumina, camerele (`SHOTS`), randarea, ancorele etichetelor (`ANCHORS`) |
| `kit.py` | ajutoarele de modelare (aceleași ca în `tools/blender_dpf`) |
| `queue.sh` | construiește scenele care lipsesc și randează toate cadrele care nu există încă (se poate reporni) |
| `out/inj.blend`, `out/tank.blend`, `out/nox.blend` | scenele Blender (Blender 5.0+, Cycles), pe colecții |
| `plates.tar` | toate cadrele randate (PNG RGBA pe 8 biți, fundal transparent) + ancorele (`*_info.json`); `tar xf plates.tar` și montajul se reface fără Blender |
| `comp/comp.py`, `comp/fk.py` | montajul (skia-python + numpy + OpenCV): cadre curate, planșe cu etichete, clipul de prezentare |
| `animatii/` | clipul de prezentare 9:16, cadrele curate (`stills/`), planșele cu etichete (`planse/`) |

Colecțiile: `<piesa>` = jumătatea din spate (secțiunea), `<piesa>_front` = jumătatea din față (pentru exterior), `inj_liq` / `tank_liq` / `nox_gas` = lichidele și gazele, `inj_mount` (+`_front`) = pâlnia, garnitura și clema, `inj_spray` = jeturile, `tank_cap` = bușonul (întreg și în secțiune), `nox_cell` + `nox_cell_gas` = schema elementului (stă la x = 1000 mm, în picioare, vârful jos).

## Cum e făcut

1 unitate = 1 mm. Piesele sunt profile de revoluție, tuburi pe traseu și booleene (solverul MANIFOLD). Fiecare piesă e tăiată în planul y = 0; camera privește din partea −Y, deci secțiunea arată jumătatea din spate. Fețele tăiate sunt mate, mai închise (circa 0,42 din culoarea piesei) și hașurate în coordonatele obiectului (pas 0,9 mm la injector, 0,7 mm la senzor, 4 mm la rezervor, mai fin la pompe); piesele care se mișcă au hașura în sens invers. Lichidele sunt „grafice”: bază neagră + emisie în culoarea convenției, amestecată cu transparent. Randarea: Cycles pe procesor, 1080 × 1920, fundal transparent, AgX; fundalul închis cu marcajul „TURBO DOCTOR” e pus în montaj.

```
uv venv -p python3.11 venv && uv pip install -p venv/bin/python bpy==5.0.1 numpy==1.26.4
venv/bin/python adblue.py build inj          # out/inj.blend (~2 s); la fel tank, nox
venv/bin/python adblue.py shot inj sec 24 50 proba.png     # probă rapidă (24 eșantioane, 50 %)
venv/bin/python adblue.py info inj           # out/inj_info.json: ancorele în pixeli pentru fiecare cadru
PY=venv/bin/python ./queue.sh                # toate cadrele (~35 min pe 2 nuclee); sare peste ce există
cd comp                                      # pip install skia-python opencv-python-headless numpy
python3 comp.py --stills --boards            # cadrele curate și planșele cu etichete
python3 comp.py --png 5,14                   # cadre de probă din clip
python3 comp.py --out clip.mp4               # clipul de prezentare
```

Cadrele (`SHOTS`): injector `ext`, `ext2` (din spate), `sec`, `sec_dry` (fără lichide), `coil`, `tip`, `ext_mnt`, `sec_mnt`; rezervor `ext`, `below` (de dedesubt), `sec`, `unit`, `pump`, `filler`; senzor `ext`, `probe`, `unit`, `sec`, `tip`, `cell`. Un cadru nou = o linie în `SHOTS` (unghi, țintă, distanță, lățimea câmpului în mm) și `queue.sh`.

## Surse și ce e reconstruit

- Construcția sistemului VW (rezervor de plastic de circa 13 litri sub podea, gura de umplere lângă cea de motorină, clapeta antiretur, conducta de aerisire cu porțiune de expansiune, bușonul cu membrană, inelul magnetic, unitatea de alimentare cu senzorul de nivel cu ultrasunete G697 și tubul lui, senzorul de temperatură G685, încălzitorul PTC Z102, filtrul, modulul cu pompa V437 și pompa de retur V561, ambele cu solenoid și membrană; injectorul N474 cu două orificii, cămașă de răcire pe circuitul de joasă temperatură, comandă PWM, prins cu o clemă pe pâlnia de intrare; senzorul NOx cu unitatea lui de comandă): VW SSP 540 (sursa VW din `sursa/serie-adblue/note_surse.md`).
- Injectorul răcit cu lichid, cu racordul de AdBlue sus, contactul electric, intrarea și ieșirea lichidului de răcire pe flanșă: brevetele Bosch US 9194270 și US 9284871 (inserția de ghidare care face curgerea în U lângă vârf). Clema cu un șurub și garnitura: manualul de reparații Audi (exploded view N474).
- Senzorul NOx: sondă și unitate de comandă legate prin cablu, filet M20 × 1,5, cablu cu izolație din fibră țesută acoperită cu silicon, 5 pini, două găuri de prindere: Hella (fișa „NOx sensor”), Vemo, DT Spare Parts (hexagon 22 mm). Elementul plan de zirconiu cu două camere, barierele de difuzie, celula principală de pompare și celula de măsurare: brevetele NGK US 6071393, US 11579112.

Reconstruit, de confirmat cu poze din atelier sau cu piesa în mână: forma exactă a rezervorului și a unității (cotele sunt alese de mine, de tipul celor de pe Passat B8), forma încălzitorului (la VW e o piesă de aluminiu în jurul sorbului; aici e un inel cu nervuri), traseul țevii de umplere (scurtat), forma exactă a corpului injectorului și unghiul racordurilor, lungimea cablului senzorului (aici scurtat; în realitate 400–1000 mm), forma unității de comandă. Orificiile injectorului, camerele și electrozii elementului NOx sunt mărite ca să se vadă (în realitate orificiile au zecimi de milimetru, iar camerele sutimi). Culorile lichidelor sunt convenția filmelor.
