#!/usr/bin/env bash
# Install everything a video needs, inside this folder: Python packages in .venv, MathJax in node_modules,
# and the voice and listening models in the Hugging Face cache. Safe to run again.
#   ./setup.sh           install and download the models (about 3 GB in all)
#   ./setup.sh --check   only report what is present
set -u
cd "$(dirname "$0")"
CHECK=0; [ "${1:-}" = "--check" ] && CHECK=1
ok=1
say() { printf '%-12s %s\n' "$1" "$2"; }
miss() { say "$1" "MISSING: $2"; ok=0; }

# --- programs that must already be on the machine ---
if command -v ffmpeg >/dev/null && command -v ffprobe >/dev/null; then say ffmpeg "$(ffmpeg -version | head -1 | cut -d' ' -f3)"
else miss ffmpeg "install it (macOS: brew install ffmpeg; Debian/Ubuntu: sudo apt-get install -y ffmpeg)"; fi
if command -v node >/dev/null && [ "$(node -p 'process.versions.node.split(".")[0]')" -ge 18 ]; then say node "$(node --version)"
else miss node "Node 18 or newer is needed (https://nodejs.org)"; fi
if command -v uv >/dev/null; then say uv "$(uv --version | cut -d' ' -f2)"
elif [ $CHECK = 0 ]; then
  echo "installing uv (Python package manager) for this user"
  curl -LsSf https://astral.sh/uv/install.sh | sh >/dev/null 2>&1; export PATH="$HOME/.local/bin:$PATH"
  command -v uv >/dev/null && say uv "$(uv --version | cut -d' ' -f2)" || miss uv "install it from https://docs.astral.sh/uv/"
else miss uv "run ./setup.sh"; fi
[ $ok = 1 ] || { echo "Install what is missing, then run ./setup.sh again. guide/0-setup.md says how to help a person through each one."; exit 1; }
free=$(df -Pk . 2>/dev/null | awk 'NR==2 {print int($4 / 1048576)}')
[ $CHECK = 0 ] && [ ! -x .venv/bin/python ] && [ -n "$free" ] && [ "$free" -lt 4 ] && say disk "note: about $free GB free here, and the first setup needs about 3 GB"

PY=.venv/bin/python
if [ $CHECK = 0 ]; then
  # --- Python packages ---
  [ -x $PY ] || uv venv -q --python 3.12 .venv || exit 1
  if [ "$(uname -s)" = "Linux" ]; then uv pip install -q --python $PY torch torchaudio --index-url https://download.pytorch.org/whl/cpu || exit 1
  else uv pip install -q --python $PY torch torchaudio || exit 1; fi
  uv pip install -q --python $PY -r requirements.txt || exit 1
  # --- MathJax; and a browser, unless Playwright is already installed for this machine ---
  npm install --silent --no-audit --no-fund || exit 1
  if ! node -e "require('playwright')" 2>/dev/null; then
    npm install --silent --no-audit --no-fund --no-save playwright || exit 1
    npx playwright install chromium || echo "note: if Chromium needs system libraries, run: npx playwright install --with-deps chromium"
  fi
fi

# --- report ---
[ -x $PY ] && say python "$($PY --version 2>&1 | cut -d' ' -f2) in .venv" || miss python "run ./setup.sh"
[ -d node_modules/mathjax-full ] && say mathjax ok || miss mathjax "run ./setup.sh"
if node -e "require('playwright')" 2>/dev/null; then
  if node -e "const {chromium}=require('playwright');chromium.launch().catch(()=>chromium.launch({channel:'chrome'})).then(b=>b.close()).then(()=>process.exit(0),()=>process.exit(1))" 2>/dev/null; then say browser "ok (headless Chromium starts)"
  else miss browser "Playwright is installed but no browser starts: npx playwright install --with-deps chromium"; fi
else miss browser "run ./setup.sh"; fi
if [ -x $PY ]; then
  # Loading each model downloads it on the first run (Phonon voice, speech recogniser, phoneme recogniser).
  [ $CHECK = 0 ] && echo "loading the voice and the two recognisers (the first run downloads about 1.8 GB) ..."
  if [ $CHECK = 0 ] || [ -d "${HF_HOME:-$HOME/.cache/huggingface}/hub/models--facebook--wav2vec2-lv-60-espeak-cv-ft" ]; then
    $PY -I - <<'PYEOF' 2>/dev/null && say models "ok (voice, word recogniser, sound recogniser)" || { say models "MISSING: could not load them; check that this machine can reach huggingface.co, then run ./setup.sh"; ok=0; }
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "engine")
import numpy as np, tts, phonecheck
from faster_whisper import WhisperModel
e = tts.make("phonon:Russell")
audio = e.say("Ready.")
assert len(audio) > e.sr * 0.2
WhisperModel("small.en", device="cpu", compute_type="int8")
rec = phonecheck.Recogniser()
assert rec.heard(audio, e.sr)
phonecheck.dictionary(["ready"]); phonecheck.uncommon("lepton")
PYEOF
  else miss models "run ./setup.sh to download them"; fi
fi
[ $ok = 1 ] && echo "ready. Try: ./video selftest" || { echo "not ready: see MISSING above"; exit 1; }
