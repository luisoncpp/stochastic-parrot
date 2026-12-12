#!/bin/bash
# Encodes clip k of the film from its rendered JPEG frames to ProRes 422 HQ (BT.709, intra-frame), once. Video only.
# ./encode_clip.sh <film root> <k>   writes <film root>/clips/clip_KK.mov. Refuses on a missing frame or a short clip.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="${1:?film root}"
K="${2:?clip number}"
read -r FIRST END < <(python "$HERE/clips.py" span "$ROOT" "$K")
COUNT=$((END - FIRST))
NAME="$(printf clip_%02d "$K")"
OUT="$ROOT/clips/$NAME.mov"
TMP="$ROOT/clips/$NAME.part.mov"
if [ -e "$OUT" ]; then echo "exists: $OUT"; exit 0; fi
for ((f = FIRST; f < END; f++)); do
  [ -s "$ROOT/frames/$(printf %05d $f).jpg" ] || { echo "missing frame $f"; exit 1; }
done
mkdir -p "$ROOT/clips"
ffmpeg -v error -y -framerate 24 -start_number "$FIRST" -i "$ROOT/frames/%05d.jpg" -frames:v "$COUNT" \
  -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv422p10le,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv" \
  -c:v prores_ks -profile:v 3 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv "$TMP"
GOT="$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 "$TMP")"
if [ "$GOT" != "$COUNT" ]; then rm -f "$TMP"; echo "$NAME has $GOT frames, expected $COUNT"; exit 1; fi
mv "$TMP" "$OUT"
echo "$OUT $COUNT frames"
