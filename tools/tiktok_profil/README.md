# Repostare TikTok → YouTube, Facebook, Instagram

Cerută de Sabin pe 24.12.2026: orice clip nou de pe TikTok @turbodoctoroficial care nu e deja pe celelalte rețele se postează acolo automat, imediat ce e găsit, fără aprobare și fără să aștepte ora de vârf.

1. **Ce e nou:** `.github/workflows/tiktok-profil.yml` rulează la minutele 7 și 37 și scrie ultimele 30 de clipuri de pe profil în `profil.json`, pe branch-ul `tiktok-profil` (un singur commit, suprascris). Sursa: yt-dlp, iar dacă nu răspunde, tikwm.com, ca în `sources/fetch.sh`.
2. **Ce lipsește:** sarcina programată din Claude „Repostare TikTok pe YouTube, Facebook și Instagram (la 2 ore)” rulează `compara.py` pe `profil.json` și pe postările din planificatorul Metricool (`getScheduledPosts`). Un clip pus prin Metricool se recunoaște după ID-ul TikTok din planificator și se sare.
3. **Fișierul:** pentru un clip pus direct din telefon, sarcina pornește `.github/workflows/tiktok-clip.yml` (`clip.sh`): descarcă fără watermark, convertește în H.264 (Metricool nu publică automat HEVC, iar TikTok dă 1080p doar în HEVC) și urcă pe branch-ul `tiktok-clipuri`. Linkul e în log, pe rândul `GATA <id> <secunde> <lățime>x<înălțime> <link>`.
4. **Postarea:** un `createScheduledPost` pe rețelele care lipsesc, cu descrierea de pe TikTok neschimbată și cu eticheta YouTube `tiktok-<ID>`, după care se recunoaște la rulările următoare. Cine repostează manual un clip de pe TikTok prin Metricool păstrează descrierea neschimbată sau pune aceeași etichetă, altfel poate ieși dublat.

Pornire manuală: `gh api -X POST repos/sabin-glitch/turbodoctor-reels/actions/workflows/tiktok-profil.yml/dispatches -f ref=main`, respectiv `…/tiktok-clip.yml/dispatches -f ref=main -f "inputs[urls]=<URL1> <URL2>"`. Dacă profilul nu se poate citi, `compara.py` acceptă și lista TikTok din Metricool, care se reîmprospătează doar noaptea.
