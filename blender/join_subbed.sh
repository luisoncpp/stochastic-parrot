#!/bin/bash
# Joins every clip of the film with the song, as join_clips.sh does, and lays the subtitle frames over it.
# ./join_subbed.sh <film root> <subtitle frames dir> <out.mp4>
# The subtitle frames are Remotion's transparent PNGs (video/render-subtitles.mjs), one per film frame, named 0000.png on.
# Clips and frames are only read. Refuses an existing target, a missing clip or a clip with the wrong frame count.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="${1:?film root}"
SUBS="${2:?subtitle frames dir}"
OUT="${3:?output mp4}"
if [ -e "$OUT" ]; then echo "already exists, pick a new name: $OUT"; exit 1; fi
[ -s "$SUBS/0000.png" ] || { echo "no subtitle frames in $SUBS"; exit 1; }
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
# Film and subtitles meet in 10-bit 4:4:4 BT.709 (the PNGs are converted with the same matrix), then leave as join_clips.sh does.
FILTER+="concat=n=$N:v=1:a=0,format=yuv444p10le[film];"
FILTER+="[$N:v]format=rgba,scale=out_color_matrix=bt709:out_range=tv,format=yuva444p10le[subs];"
FILTER+="[film][subs]overlay=format=yuv444p10:eof_action=pass,tpad=stop_mode=clone:stop=2,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,"
FILTER+="setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv[v]"
ffmpeg -v error -y "${INPUTS[@]}" -framerate 24 -start_number 0 -i "$SUBS/%04d.png" -i "$HERE/../assets/stochastic.mp3" \
  -filter_complex "$FILTER" \
  -map "[v]" -map "$((N + 1)):a" -r 24 -c:v libx264 -preset slow -crf 17 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 256k -t 235.6 -movflags +faststart "$OUT"
echo "$OUT"
