#!/bin/bash
# Renders and encodes clips FIRST..LAST, one after another, each frame at full size with motion blur.
# Skips clips already encoded, so a batch can be stopped and resumed. Each clip's logs go to <film root>/logs.
# ./render_clips.sh <film root> <first clip> <last clip>
# BLENDER overrides the Blender executable. render_film.py skips frames that already exist.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(mkdir -p "${1:?film root}" && cd "$1" && pwd)"
FIRST_CLIP="${2:?first clip}"
LAST_CLIP="${3:?last clip}"
BLENDER="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.2/blender.exe}"
mkdir -p "$ROOT/frames" "$ROOT/logs"
for K in $(seq "$FIRST_CLIP" "$LAST_CLIP"); do
  NAME="$(printf clip_%02d "$K")"
  if [ -e "$ROOT/clips/$NAME.mov" ]; then echo "skip $NAME: already encoded"; continue; fi
  SHOTS="$(python "$HERE/clips.py" names "$ROOT" "$K")"
  echo "render $NAME: $SHOTS"
  bash "$HERE/tools/slot.sh" "$BLENDER" -b --factory-startup -P "$HERE/render_film.py" -- "$ROOT/frames" 1920 16 "$SHOTS" \
    > "$ROOT/logs/$NAME.render.log" 2>&1
  if grep -q "^FAILED" "$ROOT/logs/$NAME.render.log"; then echo "a shot failed in $NAME, see $ROOT/logs/$NAME.render.log"; exit 1; fi
  bash "$HERE/encode_clip.sh" "$ROOT" "$K" | tee "$ROOT/logs/$NAME.encode.log"
done
echo "done: clips $FIRST_CLIP to $LAST_CLIP"
