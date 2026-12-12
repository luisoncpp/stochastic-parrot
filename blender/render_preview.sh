#!/bin/bash
# Builds the take, renders every frame and muxes the song. Deletes nothing: both targets must be new.
# ./render_preview.sh <out.mp4> <new frames dir>
set -euo pipefail
BLENDER="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="${1:?output mp4}"
FRAMES="${2:?frames dir}"
if [ -e "$OUT" ] || [ -e "$FRAMES" ]; then
  echo "already exists, pick new names: $OUT / $FRAMES"
  exit 1
fi
mkdir -p "$FRAMES" "$(dirname "$OUT")"
"$BLENDER" -b --factory-startup --python-exit-code 1 -P "$HERE/build_drone_take.py" > "$FRAMES/build.log" 2>&1
"$BLENDER" -b "$HERE/scenes/drone_take.blend" -o "$FRAMES/####" -F PNG -a > "$FRAMES/render.log" 2>&1
read -r FIRST COUNT START LENGTH < <(cd "$HERE" && python -c \
  "import drone_take as t; n = t.END - t.START; print(t.START, n, t.START / 24, n / 24)" | tr -d '\r')
ffmpeg -v error -framerate 24 -start_number "$FIRST" -i "$FRAMES/%04d.png" -ss "$START" -t "$LENGTH" \
  -i "$HERE/../assets/stochastic.mp3" -map 0:v -map 1:a -c:v libx264 -crf 16 -pix_fmt yuv420p \
  -c:a aac -b:a 256k "$OUT"
echo "$OUT: $COUNT frames from $FIRST, song offset $START s"
