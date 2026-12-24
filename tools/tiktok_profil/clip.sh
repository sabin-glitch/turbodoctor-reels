#!/bin/bash
# Rulează pe GitHub Actions (.github/workflows/tiktok-clip.yml). Descarcă fără watermark clipurile din $URLS (doar de pe
# @turbodoctoroficial) și le aduce în H.264 yuv420p: Metricool nu publică automat HEVC, iar TikTok dă 1080p doar în HEVC.
# Le urcă pe branch-ul `tiktok-clipuri` (un singur commit, suprascris; Metricool copiază fișierul când se creează postarea)
# și scrie în log, pentru fiecare clip:  GATA <id> <secunde> <lățime>x<înălțime> <link>   sau   ESUAT <id sau URL> <motiv>
set -uo pipefail
TMP=$(mktemp -d); OUT=$(mktemp -d); FAIL=0; DATE=()
info() { ffprobe -v error -select_streams v:0 -show_entries "stream=$2" -of csv=p=0 "$1" | head -1 | tr -d ','; }

for URL in $(printf '%s' "${URLS:-}" | tr ',\n' '  '); do
  URL=${URL%%\?*}
  if ! [[ "$URL" =~ ^https://www\.tiktok\.com/@turbodoctoroficial/video/([0-9]{15,})$ ]]; then
    echo "ESUAT $URL nu e un clip de pe @turbodoctoroficial"; FAIL=1; continue
  fi
  ID=${BASH_REMATCH[1]}; IN="$TMP/$ID.mp4"
  if ! yt-dlp -q --no-warnings --no-playlist -S 'res,br,vcodec:h264' --merge-output-format mp4 -o "$TMP/$ID.%(ext)s" "$URL" || [ ! -s "$IN" ]; then
    echo "yt-dlp a eșuat pentru $ID, încerc tikwm (ca în sources/fetch.sh)"
    PLAY=$(curl -sS --max-time 60 "https://www.tikwm.com/api/?hd=1&url=$URL" | python3 -c 'import json,sys
d=json.load(sys.stdin).get("data") or {}; p=d.get("hdplay") or d.get("play") or ""
print(p if p.startswith("http") or not p else "https://www.tikwm.com"+p)' 2>/dev/null)
    [ -n "$PLAY" ] && curl -sSL --max-time 300 -o "$IN" "$PLAY"
  fi
  DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN" 2>/dev/null)
  if [ -z "$DUR" ]; then echo "ESUAT $ID nu s-a putut descărca"; FAIL=1; continue; fi
  CODEC=$(info "$IN" codec_name); PIX=$(info "$IN" pix_fmt)
  if [ "$CODEC" = h264 ] && [ "$PIX" = yuv420p ] && [ "$(stat -c %s "$IN")" -lt 95000000 ]; then
    ffmpeg -nostdin -v error -y -i "$IN" -map 0:v:0 -map 0:a:0? -c copy -movflags +faststart "$OUT/$ID.mp4"
  else
    # plafon de bitrate ca fișierul să rămână sub 100 MB (limita GitHub), oricât de lung e clipul
    MR=$(python3 -c "print(int(min(10000, 88*8192/float('$DUR')-160)))")
    ffmpeg -nostdin -v error -y -i "$IN" -map 0:v:0 -map 0:a:0? -c:v libx264 -preset medium -crf 18 -maxrate "${MR}k" -bufsize "$((MR * 2))k" \
      -profile:v high -pix_fmt yuv420p -g 60 -c:a aac -b:a 128k -ar 48000 -movflags +faststart "$OUT/$ID.mp4"
  fi
  D2=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT/$ID.mp4" 2>/dev/null)
  if [ "$(info "$OUT/$ID.mp4" codec_name)" != h264 ] || ! python3 -c "import sys; sys.exit(abs(float('${D2:-0}')-float('$DUR'))>1)"; then
    echo "ESUAT $ID conversia nu a ieșit"; rm -f "$OUT/$ID.mp4"; FAIL=1; continue
  fi
  echo "$ID: $CODEC -> h264, $(du -h "$OUT/$ID.mp4" | cut -f1)"
  DATE+=("$ID $(printf '%.0f' "$D2") $(info "$OUT/$ID.mp4" width)x$(info "$OUT/$ID.mp4" height)")
done

[ ${#DATE[@]} -gt 0 ] || { echo "niciun clip gata"; exit 1; }
cd "$OUT" && git init -q -b tiktok-clipuri && git add -A && \
  git -c user.name="github-actions" -c user.email="actions@github.com" commit -q -m "clipuri TikTok pentru repostare: ${#DATE[@]}" && \
  git push -q -f "https://x-access-token:${GITHUB_TOKEN}@github.com/${GITHUB_REPOSITORY}" tiktok-clipuri || { echo "ESUAT push"; exit 1; }
SHA=$(git rev-parse HEAD)
for L in "${DATE[@]}"; do echo "GATA $L https://raw.githubusercontent.com/${GITHUB_REPOSITORY}/$SHA/${L%% *}.mp4"; done
exit $FAIL
