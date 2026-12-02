#!/bin/bash
# new_video.sh <paper folder> — create <paper folder>/Videos from the template (same structure for every paper).
# node_modules is a link to the shared tools installed by setup.sh, so nothing heavy is copied into the paper folder.
set -euo pipefail
TPL=$(cd "$(dirname "$0")" && pwd)
TOOLS=${PAPER_VIDEO_TOOLS:-$HOME/.cache/paper-video/tools}
PAPER=$(cd "${1:?usage: new_video.sh <paper folder>}" && pwd); DST="$PAPER/Videos"
[ -d "$TOOLS/node_modules" ] || { echo "run setup.sh first ($TOOLS/node_modules missing)"; exit 1; }
if [ -d "$DST" ] && [ -n "$(ls -A "$DST" 2>/dev/null)" ]; then echo "$DST already exists and is not empty: nothing done"; exit 1; fi
mkdir -p "$DST"; cp -r "$TPL/template/." "$DST/"
ln -sfn "$TOOLS/node_modules" "$DST/node_modules"
NAME=$(basename "$PAPER" | tr -cs 'A-Za-z0-9' '-' | sed 's/^-*//; s/-*$//' | tr 'A-Z' 'a-z')
printf '{\n  "id": "%s-video",\n  "name": "%s"\n}\n' "$NAME" "$(basename "$PAPER")" > "$DST/compose/meta.json"
chmod +x "$DST"/scripts/*.sh "$DST"/scripts/*.py
echo "created $DST"
echo "next: cd \"$DST\" && source env.sh   (then follow SCRIPT.md / the paper-video skill)"
