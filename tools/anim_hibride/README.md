# Reel „De ce cedează turbinele hibride?”: filmare + explicație schematică pe vocea lui Sabin (29.12.2026)

Cerut de Sabin pe 29.12.2026 pentru un reel deja publicat (răspuns la comentariul lui Onofrei Narcis): primele 10–20 s rămân filmarea lui,
apoi totul devine „videoclip explicativ schematic” care arată ce explică vocea lui (roata compresor mai mare, forța mai mare pe ax și pe lagăre, limita, durata de viață).
**Stare: trimis spre aprobare pe 29.12.2026; trece pe `main` după „da”.**

## Cum e făcut

- Filmarea rămâne întreagă până la `T0 = 15,55 s` (pauza dintre „…în acea turbină.” și „Trebuie avut în vedere…”). De la `T0` încolo, cadrele din `frames_base/`
  sunt randate de `hyb_scene.py` (skia), direct pe cuvintele din `out/timeline.json`; vocea originală merge mai departe neschimbată.
- Imaginea turbinei: straturile Blender din `tools/blender_turbo_lagare` (`tar xf layers.tar`, varianta A) prin `comp.py` (camera, proiecția, particulele de aer și gaze).
- **Roata supradimensionată** (`hyb_core.py`): silueta roții compresor (corp de revoluție proiectat) decupată din cadrele buclei `LC_*`, mărită cu `HK = 1,17`
  în jurul feței din spate a roții; sub ea, buzunarul „alezat” al carcasei. Conturul stock rămâne punctat, conturul alezat e roșu.
- `hyb_ui.py`: titluri, etichete cu linie, contoare (FORȚĂ PE AX / AER COMPRIMAT cu „PROIECTAT” și „LIMITĂ”), cadrane (BOOST / TURBINA), săgeți de încărcare,
  încălzire, scântei, comparația roților văzute din față (stock 6 + 6 palete, hibrid 11 palete, ca în poza arătată de Sabin în clip), balanța de la final.
- Scenele (toate momentele sunt cuvinte din voce): ce se modifică și ce rămâne → axul gândit pentru o anumită forță și un anumit aer → roata supradimensionată,
  limitele maxime → stock vs. hibrid (mai mare, mai multe palete) → boost mai mare pe moment → turbina la limită → durata de viață → „normal la tuning”.
- În `reel.js` (`pipeline/examples/reel_turbine_hibride_schema_dupa_filmare.js`) rămân doar: cardul `comment` care acoperă stickerul TikTok ars în filmare
  (fără poza omului; `w`, `compact`, `outD`), chip-urile și inelele de pe piesa reală, trecerea (`xray` + `flash`), `bgFix` pe partea schematică, subtitrările și sunetele.

## Pași

```bash
cd tools/blender_turbo_lagare && tar xf layers.tar && pip install --break-system-packages skia-python
# în folderul reel-ului: transcriere, out/curated.json, build_timeline.py, retime.py, extract_frames.py (cadrele filmării), track_point.py pentru inel
cd tools/anim_hibride
REEL=/home/claude/reels/<slug> python3 hyb_scene.py --png 16.6,23,29.9,41.9,50.2      # probe în proof/
REEL=/home/claude/reels/<slug> python3 hyb_scene.py --frames /home/claude/reels/<slug>  # scrie frames_base/ de la T0 până la final (~6 min)
bash render_par.sh <slug> <Nume_Fisier> 4
```

## Ce e al meu, nu vorbele lui Sabin (de confirmat cu el)

Săgețile de încărcare (roata apasă pe ax, lagărele o preiau), încălzirea lagărelor și a axului la limită, etichetele LAGĂRE / LAGĂRUL AXIAL / AXUL,
contoarele fără cifre și bara „durata de viață” a hibridului care scade la aproximativ o treime (ilustrativ, fără valori).
