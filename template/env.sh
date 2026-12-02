# source env.sh  (from Videos/) before any command: toolchain on PATH, no telemetry, Kokoro's Python for TTS.
CONDA_ROOT=${CONDA_ROOT:-$(conda info --base 2>/dev/null || echo "$HOME/miniconda3")}
HF_ENV=$CONDA_ROOT/envs/hfvideo
export PATH="$HF_ENV/bin:$PATH"
export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1
export HYPERFRAMES_PYTHON="$HF_ENV/bin/python"
# Per-paper values used by sessions.mjs (URLs of the systems shown in the demos, documents to open). Example:
#   export APP1_URL=${APP1_URL:-http://localhost:5173/}
#   export APP1_CASE=${APP1_CASE:-<document id>}
[ -f "$(dirname "${BASH_SOURCE[0]}")/env.local.sh" ] && source "$(dirname "${BASH_SOURCE[0]}")/env.local.sh"
true
