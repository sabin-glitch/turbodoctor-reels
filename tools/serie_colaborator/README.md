# Seria de 30 de clipuri montate de un colaborator (12.12.2026)

Rețeta pilotului aprobat („Ai schimbat pompa. Pilitura a rămas”) aplicată pe celelalte 29 de clipuri. Trimise lui Sabin spre aprobare, **încă neaprobate**.
Scripturile presupun folderul de lucru `/home/claude/work` (`in/vNN.mp4` = clipurile primite, care nu se urcă în repo).

1. `detect_collab.py in/vNN.mp4 cfg/vNN.json` – găsește tranziția lor de final, tranzițiile colorate („scurgere de lumină”), insigna rotundă și tăieturile.
2. `clean_collab.py in/vNN.mp4 cfg/vNN.json clean/vNN_clean_noaudio.mp4 clean/vNN_audio.wav` – scoate subtitrările arse, insigna (cadru curat aliniat cu ECC) și tranzițiile (stop-cadru + tăietură), fără crop sau reordonare.
3. `fix_tail.py NN` – vocea trece ~0,3 s peste tranziția lor de final: ultimul cadru curat se ține până se termină ultimul cuvânt.
4. `prep_clip.sh NN` – folderul reel-ului (`TD_FPS=25`), transcriere, ferestre pe propoziții (`auto_wins.py`, din punctuația Parakeet). `capstrip.sh NN` face o planșă cu subtitrările lor arse, bună pentru cuvintele neclare.
5. `spec/cNN.txt` (o propoziție pe fereastră, fidel) + `spec/cNN.js` (hook, etape, carduri) → `mkreel.py NN` scrie `reel.js` din `prelude.js`: titlurile și cardurile se opresc înaintea tăieturilor lor, subtitrarea nu clipește pe cadrul nou, titlurile puse pe cuvinte păstrează doar bubuitura joasă.
6. `run_clip.sh NN` – `render.py --prep`, `finish.sh`, planșă de control, LUFS și verificare ASR pe propoziții (sursă față de mix, `asr_clip.py`). `remix_clip.sh NN` reface doar sunetul.

Compozitor: `kin` primește `ig` / `gg` (câștigul impactului și al glitch-ului), ca un cuvânt cinetic pus pe un cuvânt rostit să nu-l acopere.
