#!/usr/bin/env bash
# Waits for one of SLOTS Blender slots (6 GB GPU), then runs the command in it: bash tools/slot.sh blender -b ...
SLOTS=${SLOTS:-3}; ROOT="${TEMP:-/tmp}/stochastic_slots"; mkdir -p "$ROOT"
while :; do
  for k in $(seq 1 "$SLOTS"); do
    d="$ROOT/$k"
    if mkdir "$d" 2>/dev/null; then echo $$ > "$d/pid"; trap 'rm -rf "$d"' EXIT; trap 'exit 130' INT TERM; "$@"; exit $?; fi
    pid=$(cat "$d/pid" 2>/dev/null); [ -n "$pid" ] && ! kill -0 "$pid" 2>/dev/null && rm -rf "$d"
  done
  sleep 2
done
