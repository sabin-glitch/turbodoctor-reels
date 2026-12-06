# Avantajele recondiționării · 4 filme de promovare (6.12.2026)

Patru filme verticale (9:16, 1080×1920, 30 fps, câte ~2:40), pentru reclame: turbina, injectoarele, pompa de înaltă presiune, filtrul de particule.
Cererea lui Sabin din 6.12.2026: recondiționarea rezolvă problema la 30–40% din prețul piesei noi (curățarea filtrului, la 5–10%), fiindcă piesele de uzură se înlocuiesc cu piese noi, iar carcasa se păstrează; piesa distrusă cu adevărat nu se recondiționează; 8–9 din 10 se pot recondiționa. Primele ~30 de secunde spun tot mesajul („Pe scurt”), restul explică („Pe lung”).

Scripturile: https://claude.ai/artifact/HPguD4EBLQNZjCUKgwpu2u · nota proiectului: `memorie/promo-reconditionare-4-filme.md`.

## Fișiere

| Fișier | Ce face |
|---|---|
| `script.py` | sursa unică a textelor: pe rând (text rostit, text pe ecran, sursa), capitolele, rostirea cifrelor pentru vocea de test (`FON`) |
| `pk.py` | motorul de montaj (skia-python): straturi, vederi, etichete, bare de preț, ștampile, pictograme, titlul de pe ecran, subtitrări, cartonul de final (cu telefon, fiind reclamă plătită), cronologia din duratele vocii |
| `f_turbina.py`, `f_injectoare.py`, `f_pompa.py`, `f_dpf.py` | scenele, câte o funcție pe rând (`SC = {rând: funcție}`) |
| `fk.py` | trusa de desen (copie din `blender_turbo_lagare/comp`) |
| `ttsgen.py` | vocea de test, locală (Piper „mihai”); nu folosește ElevenLabs |
| `render.sh`, `fr.py` | randarea unui film (două procese, lipire, voce la −15 LUFS); planșă cu cadre alese |
| `blender/rl.py` + `fin_*.json` | randarea pieselor ca straturi separate (fundal transparent) din `.blend`-urile existente |
| `planse_noi.tar` | toate straturile noi randate în Blender (se despachetează în dosarul planșelor) |
| `vo/<film>/durs.json` | duratele rândurilor cu vocea de test (wav-urile se refac cu `ttsgen.py`) |

## Straturile noi din Blender (`planse_noi.tar`)

- `turbo/new/`: `hc`, `ht` (carcasa compresorului, carcasa de evacuare, jumătățile din spate), `vnt` (inelul de palete), `core` (miezul în secțiune), `coreW`, `vntW`, `hcW`, `htW` (piesele întregi), `act` (actuatorul). Camera `cam_main` din `blender_turbo_lagare/out/turbo.blend`, 1620×1620 (75%).
- `cri/new/`: `body` (corpul, 1080×1920), `noz2` (duza cu acul, 200%), `valveV` (supapa de control, din `cam_valve`). Din `blender_cri2/injector_bosch_cri2.blend`.
- `pump/new/`: pompa tip CP4.1 din `blender_motor4/out/motor4.blend`, singură, în secțiune (decupaj din `CAM_B_pompa_inalta`, 150%): `all`, `housing`, `shaft`, `tappet` (tachetul cu rolă, arcul și pistonașul), `head` (capul hidraulic cu supapele), `run_000…170` (un ciclu de pompare, 18 cadre, cu motorina colorată).
- `dpf/new/`: `sh` (carcasa), `doc`, `dpf` (miezul filtrului), `acc` (senzorii). Camera `cam_main` din `blender_dpf/out/dpf.blend`, 2160×2160.
- `turbo/ext.png`, `dpf/ext.png` (exteriorul întreg, compus), `turbo/oil_T3.png` (uleiul de pe prim-planul lagărelor).

## Refacere

```
pip install --break-system-packages bpy skia-python piper-tts soundfile opencv-python-headless
# planșele: PLATES=<dosar> cu turbo/out (blender_turbo_lagare/layers.tar), dpf/out (blender_dpf/layers.tar),
#           cri/ (filme_lungi/planse/cri2_straturi.tar, ramura claude/filme-lungi) și planse_noi.tar despachetat peste ele
python3 blender/rl.py blender/fin_turbo.json        # (opțional) randează din nou straturile; căile din json sunt cele din sesiune
TTS_MODEL=<vits-piper-ro_RO-mihai-medium> python3 ttsgen.py all
PLATES=<dosar> python3 pk.py turbina sheet 0.8 planșa.jpg     # un cadru pe rând, pentru control
./render.sh turbina TurboDoctor_Promo_Reconditionare_1_Turbina_v1.mp4
```
Fonturile se iau din `assets/fonts` (calea e în `fk.py`). Pentru vocea lui Sabin: se pun `vo/<film>/rNN.wav` + `durs.json` noi și se randează din nou.

## Ce este simulat sau schematic (marcat pe ecran)

Uzura (roșu), calamina, fisurile, pilitura, funinginea și cenușa de pe miezul filtrului, jetul duzei: desenate peste model (STARE SIMULATĂ). Bancul de calibrare, standul de injectoare, bancul de pompe, aparatul de curățare, canalele filtrului, sistemul de alimentare: DESEN SCHEMATIC. Codul de calibrare din filmul injectoarelor este inventat (COD ILUSTRATIV). Barele „cordierită / carbură de siliciu” sunt o comparație ilustrativă, fără cifre.
