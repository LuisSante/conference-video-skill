#!/bin/bash
# voice_samples.sh <Sxx> [voices…]  -> voice_samples/<voice>.wav of one scene, to choose the narrator (run from Videos/)
# Kokoro voices: male am_michael (clearest), bm_george (British, formal), am_adam; female bf_emma, af_heart, af_nova, bf_isabella
set -e
S=${1:-S02}; shift || true; VOICES=${*:-am_michael bm_george am_adam bf_emma af_heart}
mkdir -p voice_samples
for v in $VOICES; do npx hyperframes tts --text-file compose/assets/voice/$S.txt -v $v -s ${SPEED:-1.1} -o voice_samples/$v.wav >/dev/null 2>&1 && echo voice_samples/$v.wav; done
