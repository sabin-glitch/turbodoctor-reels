# Reel TikTok „Lagăre sau rulmenți?” (turbina clasică vs. turbina ball bearing) · 5.12.2026

Reel 9:16 (1080×1920, 30 fps, aprox. 1:56) care compară turbina cu lagăre hidrodinamice (bucșe flotante sau lagăr fix) cu turbina cu rulmenți (ball bearing): cum lucrează fiecare în interior, ce câștigi cu rulmenții (răspuns) și ce pierzi (cost, reparație, sensibilitate la impurități și la căldură).

**Stare:** previzualizare cu voce de test (Piper, local). Nepublicat: așteaptă confirmarea lui Sabin; după aceea se pune vocea „Sabin” (ElevenLabs) și se randează din nou pe duratele ei.

## Fișiere

- `script.py` – cele 17 rânduri (text rostit, text pe ecran, sursă) și lista surselor.
- `film.py` – montajul (skia) peste straturile Blender din `../blender_turbo_lagare/out` (variantele A lagăre flotante, B lagăr fix, C cartuș cu rulmenți); câte o scenă pe rând (`SHOTS`).
- `ttsgen.py` – vocea de test, generată local cu Piper (vocea românească „mihai”); nu folosește ElevenLabs. `vo/durs.json` = duratele rândurilor (cronologia filmului iese din ele).

## Cum se reface

```
cd ../blender_turbo_lagare && tar xf layers.tar --exclude='*.json' && tar xf layers_C.tar --exclude='*.json'   # straturile randate (A, B și C)
cd ../film_lagare_vs_rulmenti
python3 ttsgen.py                         # vo/rNN.wav + vo/durs.json (voce de test)
python3 film.py --info                    # cronologia
python3 film.py --row 7 0.4 proba.png     # un cadru: rândul 7, la 40%
python3 film.py --out film.mp4            # imaginea (aprox. 12 min pe 2 nuclee)
python3 film.py --audio vo.wav            # vocea pe cronologie
ffmpeg -i film.mp4 -i vo.wav -c:v copy -af loudnorm=I=-16:TP=-1.5 -c:a aac -b:a 192k final.mp4
```

Pentru vocea finală: fișierele `vo/rNN.wav` se înlocuiesc cu rândurile rostite de vocea „Sabin”, `vo/durs.json` cu duratele lor, apoi se randează din nou.

## Ce este simulat / schematic (marcat pe ecran)

- Particula dintre bilă și calea de rulare și urma lăsată, uleiul ars pe rulment la oprirea la cald: **STARE SIMULATĂ** (desenate peste randare).
- Graficul „presiune în timp” cu cele două curbe: **GRAFIC SCHEMATIC, CURBE ILUSTRATIVE**; doar valoarea „≈15% mai repede” este din Garrett.
- Barele de cost sunt ilustrative, nu prețuri.
- Jocurile din model sunt mărite, ca peliculele de ulei să se vadă.

## Surse

- Garrett, „Turbocharger Bearing Systems” – bucșele flotante se rotesc la aproximativ jumătate din turația axului; lagărul semi-flotant nu se rotește; lagăr axial separat.
- Garrett Motion, „Ball Bearing Turbochargers” (7.07.2018), https://www.garrettmotion.com/news/newsroom/article/garrett-motion-ball-bearing-turbochargers/ – lagărele hidrodinamice sunt foarte fiabile și cer ulei curat; cartușul cu rulmenți absoarbe mult mai puțină putere; bile ceramice; căldura de după oprire oxidează uleiul pe rulment.
- Garrett, „Turbo Tech 101”, https://www.garrettmotion.com/wp-content/uploads/2019/10/GAM_Turbo-Tech-101_BASIC.pdf – cartuș cu rulmenți cu contact unghiular la ambele capete; elimină lagărul axial; răspuns cu aproximativ 15% mai rapid; mai puțin ulei (restrictor); mai tolerant la ungere la limită.
- Brevete: US 9068473 și US 9068598 (cartuș suspendat într-un film de ulei de amortizare, restrictor pe alimentare), US 5145334 (știft de poziționare a cartușului).

## De confirmat cu Sabin

- „Costă mult mai mult” – fără cifră; dacă vrea un raport de preț, îl dă el.
- „La reparație nu se recondiționează: se înlocuiește complet” – cunoștință generală, fără sursă de producător.
- „O particulă prinsă între bilă și calea de rulare lasă o urmă” – cunoștință generală despre rulmenți.
- Construcția cartușului din model (vezi `../blender_turbo_lagare/README.md`, secțiunea C).
