# Filmele lungi explicative (seria de 10, pornită pe 5.12.2026)

Zece filme de 6–7 minute, landscape 1920×1080, pe scripturile din documentul Claude „10 filme lungi explicative” (câte o filă pe film).
Stare la 6.12.2026: **filmele 3 (presiunea din rampă) și 4 (simptome injector defect) și 6 (motorina din ulei) sunt montate ca previzualizare, cu voce de test**; celelalte șapte nu sunt începute. Filmul 6 folosește și planșele `blender_dpf/layers.tar` (T1_sec, TB_sec, ca `dpf_*.png`) și bucla `C_pompa_ulei` (60 de cadre). `f04.py` refolosește modelele din `f03.py`; vocea filmului 4 este generată cu `LS=1.12` (mai rar).

## Fișiere
- `scripturi/fNN.md` – fila filmului, exportată din document (tabel: # | Text rostit | Imagine | Pe ecran | Sursa); `sc.py` o citește.
- `ttsgen.py` – vocea de test, locală (Piper, vocea „mihai”); nu folosește ElevenLabs. `vo/fNN/durs.json` = duratele; fișierele .wav nu sunt în depozit (se refac în 1 minut).
- `flk.py` – motorul comun de montaj (peste trusa din `tools/film_vnt`): cronologia din duratele vocii, cartoane de capitol, subtitrare, planșe ortografice în milimetri (`PV`),
  buclele motorului (`loop`), schema circuitului de motorină (`circuit`), panouri (`meter`, `screen`, `curve`, `steps`, `tubes`), efecte (`dots`, `bubbles`).
- `fNN.py` – cadrele unui film: câte o funcție pe rând, cu `@F.shot(n, mod, flags)`. `python3 fNN.py still|seg|audio|info`.
- `sheet.py` – planșe de control (12 cadre pe planșă); `rf.sh` – coada de segmente.
- `blender/rampa.py` – planșa rampei (din `blender_motor4/out/motor4.blend`, ramura `claude/motor-4-cilindri`); `planse/rp.png` + `rp.json`.
- `planse/cri2_straturi.tar` – straturile injectorului CRI2 randate din `tools/blender_cri2` (camerele full, valve, nozzle; head și guide nu sunt randate).
- Rezervorul, pompa din rezervor și filtrul de motorină: `tools/blender_rezervor/` (model nou, cu planșele în `out/`).

## Cum se reface filmul 3
1. Planșele se pun într-un dosar (`PLATES`, implicit `/home/claude/fl/pl`): `rp.png`, `rp.json`, `rez_<plan>_<strat>.png` + `rez_info.json` (din `blender_rezervor/out`),
   `cri_<cameră>_<strat>.png` (din arhivă), `loops/<plan>/NNN.png` (cadrele buclelor `*_alfa.webm` ale motorului, scoase cu `ffmpeg -c:v libvpx-vp9 -i … -pix_fmt rgba`).
2. `python3 ttsgen.py 3` → vocea de test. 3. `./rf.sh 3 "1:3 4:7 8:11 12:15 16:21 22:25 26:29 30:35"` → segmentele; `concat -c copy`; `python3 f03.py audio a.wav`.

## Ce este desenat la montaj (marcat pe ecran)
Stările de defect (sita și filtrul înfundate, parafina, aerul tras, dozatorul blocat, pilitura, regulatorul și bila care nu etanșează, condensul) = STARE SIMULATĂ;
schema circuitului, regulatorul în secțiune, injectorul piezo, standul, eprubetele = DESEN SCHEMATIC; presiunile de pe panouri și graficele = VALORI ILUSTRATIVE.

## Varianta 2 a montajului (6.12.2026): camera, strălucire, reflector, sincronizare cu vocea
Cerută de Sabin („efect wow explicativ”), după analiza celor trei previzualizări (`analiza.py` măsoară, pe rând, cât din scenă se mișcă între două cadre).
Toate sunt în `flk.py` și se aplică oricărui film; `FX=0` le oprește.
- **Camera scenei** (`clip`): zoom lent pe durata rândului (`zoom=(de la, până la)`), punct de `focus`, tremur (`shake`). Etichetele (`lab`) urmăresc camera prin `cam_pt`.
- **Strălucire**: `stream` are un strat aditiv estompat; `glowdraw` face la fel pentru straturile de lichid (motorina din injector).
- **Reflector**: orice `ring` desenat într-o scenă întunecă restul scenei și lasă luminată doar piesa.
- **Sincronizare cu vocea**: `lab` și `facts` apar când vocea le rostește primul cuvânt important (`spoken_u`: potrivire pe rădăcină, timp socotit după poziția cuvântului în frază).
  La vocea finală se pot pune timpii reali ai cuvintelor (unealta `vo_whisper.py` din filmele pentru clienți).
- **Harta → piesa** (`locate`): la fiecare „loc” din filmul 3, harta drumului motorinei apare o secundă și camera intră în nodul ei.
- **Injectorul deschis și coborârea în detaliu** (`f03.injfull`, `f03.dive`): injectorul întreg, culcat, se deschide în secțiune cu o tăietură care înaintează;
  apoi camera intră în supapa de comandă sau în duză și îl ridică în picioare (camerele full, valve, nozzle au aceeași axă, deci trecerea este un zoom exact).
- `f03.six` (cele șase locuri, fiecare cu piesa lui 3D), `rettest` (testul de retur pe cele patru injectoare), `alarm` (chenar roșu la avarie), `inj(cyc=1)` (bobina și bila în ciclu).
Randarea unui film durează acum 13–17 minute pe 2 nuclee (`rall.sh "3 4 6"`).
