#!/bin/bash
# setup.sh — install everything the paper-video kit needs, once per machine (safe to re-run: it skips what is there).
#   git clone https://github.com/<user>/conference-video-skill.git ~/conference-video-skill && bash ~/conference-video-skill/setup.sh        (Linux or macOS; needs git and curl)
# Keep the clone where it is: the skill is a link into it, so `git pull` updates the skill too.
# Installs: Miniconda (if no conda), conda env hfvideo (Python 3.11, Node 22, ffmpeg), Kokoro TTS deps, shared Node tools
# (HyperFrames, Playwright + Chromium) in ~/.cache/paper-video/tools, the Parakeet transcription model, the HyperFrames
# skills, and the paper-video skill for Claude Code (~/.claude/skills/paper-video -> this folder's skill/).
set -euo pipefail
TPL=$(cd "$(dirname "$0")" && pwd)
TOOLS=${PAPER_VIDEO_TOOLS:-$HOME/.cache/paper-video/tools}
say() { printf '\n\033[1m== %s\033[0m\n' "$*"; }

for c in curl git; do command -v $c >/dev/null || { echo "missing $c: install it first"; exit 1; }; done

say "conda"
if ! command -v conda >/dev/null 2>&1 && [ ! -x "$HOME/miniconda3/bin/conda" ] && [ ! -x "$HOME/anaconda3/bin/conda" ]; then
  case "$(uname -s)-$(uname -m)" in
    Linux-x86_64) MC=Linux-x86_64 ;; Linux-aarch64) MC=Linux-aarch64 ;;
    Darwin-arm64) MC=MacOSX-arm64 ;; Darwin-x86_64) MC=MacOSX-x86_64 ;;
    *) echo "unsupported system $(uname -s)-$(uname -m): install conda by hand, then re-run"; exit 1 ;;
  esac
  curl -fsSL -o /tmp/miniconda.sh "https://repo.anaconda.com/miniconda/Miniconda3-latest-$MC.sh"
  bash /tmp/miniconda.sh -b -p "$HOME/miniconda3" && rm /tmp/miniconda.sh
fi
CONDA=$(command -v conda || ls "$HOME"/miniconda3/bin/conda "$HOME"/anaconda3/bin/conda 2>/dev/null | head -1)
CONDA_ROOT=$("$CONDA" info --base); HF_ENV=$CONDA_ROOT/envs/hfvideo
echo "conda at $CONDA_ROOT"

say "env hfvideo (Python 3.11, Node >= 22.19, ffmpeg)"
if [ ! -d "$HF_ENV" ]; then
  "$CONDA" create -y -n hfvideo -c conda-forge python=3.11 "nodejs>=22.19" ffmpeg
fi
"$HF_ENV/bin/node" -e 'const [a,b]=process.versions.node.split(".").map(Number); if (a<22||(a===22&&b<19)) {console.error("Node "+process.versions.node+" < 22.19"); process.exit(1)}'
"$HF_ENV/bin/python" -m pip install -q --upgrade kokoro-onnx soundfile numpy pillow pyyaml
# paper readers: poppler (PDF text, figures at 300 dpi) and pandoc (Word)
for b in pdftotext pandoc; do [ -x "$HF_ENV/bin/$b" ] || NEED=1; done
[ -n "${NEED:-}" ] && "$CONDA" install -y -n hfvideo -c conda-forge poppler pandoc
export PATH="$HF_ENV/bin:$PATH" HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1 HYPERFRAMES_PYTHON="$HF_ENV/bin/python"

say "Node tools in $TOOLS (HyperFrames, Playwright, Chromium)"
mkdir -p "$TOOLS"; cp "$TPL/template/package.json" "$TOOLS/package.json"
(cd "$TOOLS" && npm install --no-audit --no-fund --silent && npx playwright install chromium)

say "Parakeet (word timings) and Kokoro voice model"
(cd "$TOOLS" && npx hyperframes models install parakeet)
(cd "$TOOLS" && echo "Setup test." > /tmp/pv_tts.txt && npx hyperframes tts --text-file /tmp/pv_tts.txt -v am_michael -o /tmp/pv_tts.wav >/dev/null && rm -f /tmp/pv_tts.*) \
  && echo "Kokoro OK"

say "HyperFrames skills for Claude"
(cd "$TOOLS" && npx hyperframes skills update) || echo "(skills update failed: run 'npx hyperframes skills' later)"

say "paper-video skill"
mkdir -p "$HOME/.claude/skills"
ln -sfn "$TPL/skill" "$HOME/.claude/skills/paper-video"
ls -l "$HOME/.claude/skills/paper-video"

say "pv command"
mkdir -p "$HOME/.local/bin"; ln -sfn "$TPL/pv" "$HOME/.local/bin/pv"
case ":$PATH:" in *":$HOME/.local/bin:"*) echo "pv -> $TPL/pv" ;; *) echo "pv linked in ~/.local/bin (add it to PATH: export PATH=\"\$HOME/.local/bin:\$PATH\")" ;; esac

say "done"
echo "Optional: the Figma connector in Claude (claude.ai → Settings → Connectors → Figma), only if you design the scenes in Figma instead of HTML."
echo "Check:      pv doctor"
echo "New video:  pv new <paper folder>      or in Claude Code: /paper-video new <paper folder>"
