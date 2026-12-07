#!/usr/bin/env bash
# Get HyperFrames ready for the motion graphics style. Run through: ./video styles setup hyperframes
# HyperFrames is fetched by npx the first time and kept in npm's cache. Nothing is installed system-wide.
set -u
V=0.10.17
export HYPERFRAMES_NO_TELEMETRY=1      # HyperFrames reports usage to its makers unless this is set
need="22.19"
have="$(node -p 'process.versions.node' 2>/dev/null || echo 0)"
if [ "$(printf '%s\n%s\n' "$need" "$have" | sort -V | head -1)" != "$need" ]; then
  echo "This style needs Node $need or newer, and this machine has ${have/#0/none}."
  echo "Install the current LTS from https://nodejs.org, then run this again."
  exit 1
fi
command -v ffmpeg >/dev/null || { echo "ffmpeg is missing: run ./setup.sh first"; exit 1; }
echo "fetching HyperFrames $V and checking this machine (the first run downloads it) ..."
npx --yes hyperframes@$V browser ensure >/dev/null 2>&1    # finds Chrome, or downloads one for rendering
out="$(npx --yes hyperframes@$V doctor 2>&1)"
if printf '%s' "$out" | grep -q "Required checks passed"; then
  echo "HyperFrames $V is ready. Usage reporting is off for every command this repository runs."
else
  printf '%s\n' "$out" | grep -E "✗|✖|Chrome|FFmpeg|Node" | head -12
  echo "HyperFrames is not ready. The lines above name what is missing."
  exit 1
fi
