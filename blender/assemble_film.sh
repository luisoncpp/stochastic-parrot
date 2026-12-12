#!/bin/bash
# Joins rendered film frames with the song, BT.709. Refuses existing targets and missing frames; deletes nothing.
# ./assemble_film.sh <frames dir> <out.mp4>
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
FRAMES="${1:?frames dir}"
OUT="${2:?output mp4}"
LAST=5653
if [ -e "$OUT" ]; then echo "already exists, pick a new name: $OUT"; exit 1; fi
MISSING=0
for ((f = 0; f <= LAST; f++)); do
  [ -s "$FRAMES/$(printf %05d $f).jpg" ] || { MISSING=$((MISSING + 1)); echo "missing frame $f"; }
done
if [ "$MISSING" -gt 0 ]; then echo "$MISSING frames missing"; exit 1; fi
ffmpeg -v error -framerate 24 -start_number 0 -i "$FRAMES/%05d.jpg" -i "$HERE/../assets/stochastic.mp3" \
  -map 0:v -map 1:a -vf "tpad=stop_mode=clone:stop=2,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" \
  -c:v libx264 -preset slow -crf 17 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 256k -t 235.6 -movflags +faststart "$OUT"
echo "$OUT"
