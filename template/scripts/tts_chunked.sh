#!/bin/bash
# tts_chunked.sh SID [SID...] : Kokoro drops words on long inputs, so speak each sentence separately (long sentences are
# also split at ';' and ':') and join with short gaps, then transcribe for word timings
# -> compose/assets/voice/SID.{wav,words.json}.  Run from Videos/compose (or COMPOSE=compose_short) after `source ../env.sh`.
# Voice and speed: VOICE (am_michael), SPEED (1.1). Gap between chunks: GAP (0.2 s).
set -euo pipefail
VOICE=${VOICE:-am_michael}; SPEED=${SPEED:-1.1}; GAP=${GAP:-0.2}
for S in "$@"; do
  [ -f assets/voice/$S.txt ] || { echo "missing assets/voice/$S.txt (run from the compose folder)"; exit 1; }
  T=${CLAUDE_JOB_DIR:-/tmp}/tmp/tts_$S; rm -rf "$T"; mkdir -p "$T"
  python3 - "$S" "$T" <<'PY'
import re, sys
s, t = sys.argv[1], sys.argv[2]
parts = []
for p in re.split(r'(?<=[.?!])\s+', open(f'assets/voice/{s}.txt').read().strip()):
    # sentences over ~22 words are cut at ';' or ':' so Kokoro does not drop words
    parts += re.split(r'(?<=[;:])\s+', p) if len(p.split()) > 22 else [p]
for i, p in enumerate(parts): open(f'{t}/{i:02d}.txt', 'w').write(p + '\n')
PY
  args=(); n=0
  for f in "$T"/*.txt; do
    npx hyperframes tts --text-file "$f" -v "$VOICE" -s "$SPEED" -o "${f%.txt}.wav" >"${f%.txt}.log" 2>&1 \
      || { echo "tts failed for $S chunk $(basename "$f"):"; cat "${f%.txt}.log"; exit 1; }
    args+=(-i "${f%.txt}.wav" -f lavfi -t "$GAP" -i anullsrc=r=24000:cl=mono); n=$((n+2))
  done
  ffmpeg -loglevel error -y "${args[@]}" -filter_complex "concat=n=$n:v=0:a=1" -ar 24000 -ac 1 assets/voice/$S.wav
  npx hyperframes transcribe assets/voice/$S.wav --json 2>"$T/tr.log" > "$T/tr.json" || { cat "$T/tr.log"; exit 1; }
  python3 - "$S" "$T" <<'PY'
import json, sys, shutil
s, t = sys.argv[1], sys.argv[2]
d = json.load(open(f'{t}/tr.json')); shutil.copy(d.get('transcriptPath') or d.get('path'), f'assets/voice/{s}.words.json')
w = json.load(open(f'assets/voice/{s}.words.json')); w = w['words'] if isinstance(w, dict) else w
n_txt = len(open(f'assets/voice/{s}.txt').read().split())
flag = '' if abs(len(w) - n_txt) <= 2 else '  <-- word count differs: listen, and fix captions in Sxx.cap.txt'
print(s, len(w), n_txt, round(w[-1]['end'], 2), flag, '|', ' '.join(x['text'] for x in w))
PY
done
