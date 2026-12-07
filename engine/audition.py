"""Voice the same passage of a video's script with several voices so they can be compared by ear.

Usage: PY -I engine/audition.py videos/NAME [--lines 1-3] TAKE [TAKE ...]

A take is  voice-spec@speed[@pace]  for example  phonon:Miles@1.05  kokoro:af_heart@1.2@tight
(voice specs are described in tts.py). Each take is written to videos/NAME/out/audition/NN_name.mp3;
takes.json lists them with duration, words per minute and how much the pitch moves.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))  # python -I leaves the script's folder off the import path
import narrate  # noqa: E402
import tts  # noqa: E402


def pitch_spread(audio, sr):
    """Median pitch in Hz and its spread in semitones (a flat, monotone read has a small spread)."""
    try:
        import librosa
        f0, voiced, _ = librosa.pyin(audio, fmin=60, fmax=400, sr=sr, frame_length=2048)
        f0 = f0[voiced & ~np.isnan(f0)]
        return round(float(np.median(f0)), 1), round(float(np.std(12 * np.log2(f0 / np.median(f0)))), 2)
    except Exception:
        return None, None


def main():
    ap = argparse.ArgumentParser(description="Voice one passage with several voices.")
    ap.add_argument("folder", type=Path)
    ap.add_argument("--lines", default="1-3", help="script line numbers to read, such as 1-3")
    ap.add_argument("takes", nargs="+")
    a = ap.parse_args()
    folder = a.folder.resolve()
    lo, hi = (int(x) for x in a.lines.split("-"))
    cfg = json.loads((folder / "video.json").read_text()) if (folder / "video.json").exists() else {}

    sections, _ = narrate.parse_script(folder)
    passage = []
    for sec in sections:
        lines = [(n, line) for n, line in sec["lines"] if lo <= n <= hi]
        if lines:
            passage.append({"title": sec["title"], "lines": lines})
    words = sum(len(line.split()) for sec in passage for _, line in sec["lines"])

    out = folder / "out" / "audition"
    out.mkdir(parents=True, exist_ok=True)
    listing = []
    for i, take in enumerate(a.takes, 1):
        parts = take.split("@")
        spec, speed, pace = parts[0], float(parts[1]) if len(parts) > 1 else 1.0, parts[2] if len(parts) > 2 else "steady"
        engine = tts.make(spec, speed)
        audio, duration, *_ = narrate.build(folder, passage, engine, cfg, pace, lead=0.3, tail=0.5)
        name = f"{i:02d}_" + re.sub(r"[^\w.]+", "-", f"{spec}_{speed}_{pace}").strip("-")
        wav = out / f"{name}.wav"
        sf.write(wav, audio, engine.sr)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(wav), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                        "-ar", "48000", "-b:a", "128k", str(out / f"{name}.mp3")], check=True)
        wav.unlink()
        hz, spread = pitch_spread(audio, engine.sr)
        listing.append({"file": f"{name}.mp3", "voice": spec, "speed": speed, "pace": pace, "seconds": round(duration, 1),
                        "wpm": round(words / (duration - 0.8) * 60), "pitch_hz": hz, "pitch_spread_semitones": spread})
        print(f"{name}.mp3  {duration:5.1f}s  {listing[-1]['wpm']} wpm  pitch {hz} Hz, spread {spread} st")
    (out / "takes.json").write_text(json.dumps({"lines": a.lines, "words": words, "takes": listing}, indent=1))


if __name__ == "__main__":
    main()
