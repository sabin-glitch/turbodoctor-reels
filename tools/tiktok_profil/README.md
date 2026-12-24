# Repostare TikTok → YouTube, Facebook, Instagram

Cerută de Sabin pe 24.12.2026: orice clip nou de pe TikTok @turbodoctoroficial care nu e deja pe celelalte rețele se postează acolo automat, imediat ce e găsit, fără aprobare.

1. `.github/workflows/tiktok-profil.yml` rulează la fiecare jumătate de oră (minutele 7 și 37) și scrie ultimele 30 de clipuri de pe profil în `profil.json`, pe branch-ul `tiktok-profil` (un singur commit, suprascris). Sursa: yt-dlp, iar dacă nu răspunde, tikwm.com, ca în `sources/fetch.sh`.
2. Sarcina programată din Claude „Repostare TikTok pe YouTube, Facebook și Instagram (la 2 ore)” citește `profil.json` și rulează `compara.py` cu postările din planificatorul Metricool (`getScheduledPosts`).
3. Un clip pus prin Metricool se recunoaște după ID-ul TikTok din planificator și se sare. Un clip pus direct din telefon se descarcă prin `fetch-sources` și se postează pe rețelele care lipsesc.
4. Repostările au eticheta YouTube `tiktok-<ID>`; după ea se recunosc la rulările următoare. Cine repostează manual un clip de pe TikTok prin Metricool păstrează descrierea neschimbată sau pune aceeași etichetă, altfel poate ieși dublat.

Rezervă: dacă `profil.json` e mai vechi de 100 de minute, workflow-ul se repornește cu `gh api -X POST repos/sabin-glitch/turbodoctor-reels/actions/workflows/tiktok-profil.yml/dispatches -f ref=main`. Dacă tot nu merge, `compara.py` acceptă și lista TikTok din Metricool, care se reîmprospătează doar noaptea.
