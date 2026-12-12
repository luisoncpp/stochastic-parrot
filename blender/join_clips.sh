#!/bin/bash
# Joins every clip of the film, in order, with the song. Decodes the clips in order and encodes once (no stream copy).
# ./join_clips.sh <film root> <out.mp4>   refuses an existing target, a missing clip or a clip with the wrong frame count.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="${1:?film root}"
OUT="${2:?output mp4}"
if [ -e "$OUT" ]; then echo "already exists, pick a new name: $OUT"; exit 1; fi
INPUTS=()
FILTER=""
N=0
for K in $(python "$HERE/clips.py" all "$ROOT"); do
  read -r FIRST END < <(python "$HERE/clips.py" span "$ROOT" "$K")
  FILE="$ROOT/clips/$(printf clip_%02d "$K").mov"
  [ -s "$FILE" ] || { echo "missing $FILE"; exit 1; }
  GOT="$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 "$FILE")"
  [ "$GOT" = "$((END - FIRST))" ] || { echo "$FILE has $GOT frames, expected $((END - FIRST))"; exit 1; }
  INPUTS+=(-i "$FILE")
  FILTER+="[$N:v]"
  N=$((N + 1))
done
ffmpeg -v error -y "${INPUTS[@]}" -i "$HERE/../assets/stochastic.mp3" \
  -filter_complex "${FILTER}concat=n=$N:v=1:a=0,tpad=stop_mode=clone:stop=2,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv[v]" \
  -map "[v]" -map "$N:a" -r 24 -c:v libx264 -preset slow -crf 17 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 256k -t 235.6 -movflags +faststart "$OUT"
echo "$OUT"
