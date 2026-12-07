#!/usr/bin/env bash
# Install Manim for the Manim style into styles/manim/.venv. Run through: ./video styles setup manim
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"
command -v uv >/dev/null || { echo "uv is needed (https://docs.astral.sh/uv/): run ./setup.sh first"; exit 1; }
[ -x "$HERE/.venv/bin/python" ] || uv venv --python 3.12 "$HERE/.venv"
# Manim Community Edition draws text with Pango and Cairo. Their wheels cover Linux and macOS on common machines;
# where pip has to build them, it needs the system packages named in the message below.
# MathTypst sets the equations and needs the typst package, which Manim does not install by itself.
if ! uv pip install --python "$HERE/.venv/bin/python" "manim>=0.22,<0.23" "typst>=0.14"; then
  echo
  echo "Manim could not be installed. It usually means Cairo or Pango headers are missing:"
  echo "  Debian or Ubuntu:  sudo apt-get install -y build-essential python3-dev libcairo2-dev libpango1.0-dev pkg-config"
  echo "  macOS:             brew install cairo pango pkg-config"
  echo "Then run this again."
  exit 1
fi
# Manim writes a media folder where it runs, so the test runs in a folder that is thrown away.
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT; cd "$TMP"
"$HERE/.venv/bin/python" -c "
import manim
assert hasattr(manim, 'MathTypst'), 'this Manim has no MathTypst'
manim.MathTypst('T = 2 pi sqrt(L / g)')
manim.Text('text')
print('Manim', manim.__version__, 'is ready in styles/manim/.venv (text and equations both set)')"
