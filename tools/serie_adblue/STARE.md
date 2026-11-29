# Starea producției AdBlue (29.11.2026) — notițe de lucru

Cerere: Sabin, 29.11 15:17: „poti da drumul sa faci videoclipurile” = filmul lung + 17 episoade, 9:16, vocea „Sabin”.
Credite ElevenLabs: plan pro, ~790k disponibile (verificat 29.11).

## Vocea (266 de rânduri, vo/lines.json; filme: 'L' + '1'..'17')
- Flow zCKbdQBRenR06Seq6h00, 20 de noduri tts (vo_batch.py N tipărește update-urile lotului N = rândurile 20N..20N+19), eleven_v4, vocea e deja pe noduri.
- Pe lot: creative_update_flow_nodes → creative_run_flow_nodes (generations_count=1) → python3 vo_gens.py NN "<gen ids>" (în ordine)
  → creative_execute_sandbox cu generation_id-urile (sloturi fixe de 16 s, ieșire $OUT/sdbNN.wav) → asset id în vo/packs.json['assets']
  → creative_get_available_assets(asset_ids) → ./vo_fetch.sh "adbsdbNN=<preview_url>" → după ~2 min:
  curl https://raw.githubusercontent.com/sabin-glitch/turbodoctor-reels/sources/adbsdbNN.mp4 (e MP3) → vo/raw/sdbNN.mp3
- Loturi: 0..13 (lotul 13 are 6 rânduri). Starea e în vo/packs.json (gens, assets).
- Apoi vo_split.py (sloturi fixe) + ASR Parakeet.
- 29.11 ~16:10: toate cele 14 loturi generate și împachetate (assets în vo/packs.json); pachetele 00–03 aduse în vo/raw,
  04–13 cerute prin fetch-sources (ia-le cu: git fetch --depth 1 origin sources; git show FETCH_HEAD:adbsdbNN.mp4 > vo/raw/sdbNN.mp3).
- Vocea: gata, 266 de rânduri în vo/takes (ASR: toate ≥ 0,88), vo/meas.json, vo/asr.json.
## Imaginea
- Plăci noi în tools/blender_adblue: ansamblul 'ans' (ext, sec, exh, exh_ext, mix, mix_dep, scr, doc), motorul (out/mot_A_motor.png,
  out/mot_D_cilindru.png scoase din webm-urile ramurii claude/motor-4-cilindri).
- Montaj: comp/film.py (FILM=L|1..17), comp/shots.py (alegerea plăcii din descrierea rândului + OVR), vo_film.py, render_film.sh N|L
  -> final/TurboDoctor_AdBlue_*.mp4 + coperta. Probă: FILM=1 python3 film.py --png 3,20 ; --list.
