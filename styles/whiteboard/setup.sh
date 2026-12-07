#!/usr/bin/env bash
# Install handanim for the whiteboard style into styles/whiteboard/.venv. Run through: ./video styles setup whiteboard
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"
export PATH="$HOME/.local/bin:$PATH"
command -v uv >/dev/null || { echo "uv is needed (https://docs.astral.sh/uv/): run ./setup.sh first"; exit 1; }
[ -x "$HERE/.venv/bin/python" ] || uv venv -q --python 3.12 "$HERE/.venv"
# handanim draws with Cairo. Its wheels cover Linux and macOS on common machines; where pip has to build
# pycairo, it needs the system packages named in the message below.
if ! uv pip install -q --python "$HERE/.venv/bin/python" "handanim>=1.1,<1.2"; then
  echo
  echo "handanim could not be installed. It usually means the Cairo headers are missing:"
  echo "  Debian or Ubuntu:  sudo apt-get install -y build-essential python3-dev libcairo2-dev pkg-config"
  echo "  macOS:             brew install cairo pkg-config"
  echo "Then run this again."
  exit 1
fi
"$HERE/.venv/bin/python" -I -c "
import importlib.metadata as m
from handanim import Scene, Text, SketchAnimation
s = Scene(width=320, height=180, fps=10)
s.add(SketchAnimation(start_time=0, duration=0.2), Text('ready', position=(20, 90), font_size=60, font_name='feasibly'))
assert s.render_frame(0.5).shape == (180, 320, 3)
print('handanim', m.version('handanim'), 'is ready in styles/whiteboard/.venv (one frame drawn)')"
