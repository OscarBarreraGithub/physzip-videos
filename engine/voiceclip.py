"""Make and check the sample clip of each voice in voices/voices.json.

Usage: python engine/voiceclip.py [ID ...]        (./video voices [ID ...])

Every voice says the same line with its own name in it. The clip is then played to the speech
recogniser, and it passes only if every word of the line comes back. The result is written into
voices.json ("checked": true, the length, the pace), so the overview page and a reviewer of a
pull request can see that the clip was listened to.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check  # noqa: E402
import narrate  # noqa: E402
import tts  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
BOOK = ROOT / "voices" / "voices.json"


def main():
    from faster_whisper import WhisperModel
    book = json.loads(BOOK.read_text())
    want = set(sys.argv[1:])
    unknown = want - {v["id"] for v in book["voices"]}
    if unknown:
        raise SystemExit(f"no voice called {', '.join(sorted(unknown))} in voices/voices.json")
    model = WhisperModel(check.MODEL, device="cpu", compute_type="int8", cpu_threads=4)
    bad = 0
    for v in book["voices"]:
        if want and v["id"] not in want:
            continue
        text = book["line"].format(name=v["name"])
        spoken = narrate.fix(text, book.get("say", []) + v.get("say", []))
        e = tts.make(v["voice"], v.get("speed", 1.0))
        audio = e.say(spoken)
        audio = np.concatenate([np.zeros(int(0.15 * e.sr), np.float32), audio, np.zeros(int(0.25 * e.sr), np.float32)])
        out = ROOT / "voices" / "clips" / f"{v['id']}.mp3"
        out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(e.sr), "-ac", "1", "-i", "-", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                        "-ar", "44100", "-c:a", "libmp3lame", "-b:a", "64k", str(out)], input=audio.tobytes(), check=True)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(out), "-f", "f32le", "-ar", "16000", "-ac", "1", "-"], capture_output=True, check=True).stdout
        clip, table = np.frombuffer(raw, np.float32), book.get("heard", []) + v.get("heard", [])

        def listen(hint=None):
            segs, _ = model.transcribe(clip, language="en", beam_size=5, condition_on_previous_text=False, temperature=0.0, initial_prompt=hint)
            heard = " ".join(s.text.strip() for s in segs)
            # the recogniser likes to write a spoken address as an address: put the words back
            as_words = re.sub(r"\s*/\s*", " slash ", re.sub(r"(?<=\w)\.(?=\w)", " dot ", heard))
            return heard, check.compare(text, as_words, table)[1]

        heard, diffs = listen()
        if diffs:  # once more, knowing how the name is spelled; the rest of the line gets no help
            heard2, diffs2 = listen(f"Glossary: {v['name']}.")
            if not diffs2:
                heard, diffs = heard2, diffs2
        secs = len(audio) / e.sr
        v["seconds"], v["checked"] = round(secs, 1), not diffs
        v["wpm"] = round(len(text.split()) / ((secs - 0.4) / 60))
        print(f"{'ok ' if not diffs else 'BAD'} {v['id']:<10} {v['voice']:<18} {secs:.1f} s  heard: {heard}")
        for a, b in diffs:
            print(f"      '{a}' heard as '{b}'")
        bad += bool(diffs)
    BOOK.write_text(json.dumps(book, indent=2, ensure_ascii=False) + "\n")
    if bad:
        print(f"\n{bad} clip(s) were not heard as written. Add a respelling to the voice's \"say\" list, or, when only the recogniser's"
              ' spelling differs, to its "heard" list, and run this again.')
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
