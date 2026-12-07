"""Listen to the narration with speech recognition: report where it differs from the script,
and measure when each word is spoken.

Usage: PY -I engine/check.py videos/NAME              the narration against the script   (./video check NAME)
       PY -I engine/check.py videos/NAME FILE.mp3 ... audition takes against their passage

Each sentence is transcribed and compared word by word with what was meant to be said. This catches
dropped, added and garbled words. It cannot judge how natural a voice sounds, and it cannot tell
"leptons" from "leptins": phonecheck.py does that.

The recogniser spells some names its own way. When a difference is only a spelling, accept it under
"heard" in video.json as [what the recogniser wrote, what the script says], with a sentence id to
limit it to one sentence:  "heard": [["Klinkhammer", "Klinkhamer"], ["match", "matched", "41.3"]]

The word times it measures are kept with each cached sentence and written into timeline.js, where
scenes read them with cw('12.3', 'word').
"""
import difflib
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))  # python -I leaves the script's folder off the import path
import gates  # noqa: E402

MODEL = "small.en"
PAD = 0.15  # seconds of audio kept either side of a sentence
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "- - twenty thirty forty fifty sixty seventy eighty ninety".split()


def number(n):
    """An integer the way it is said: 160 -> one hundred sixty."""
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + ("" if n % 10 == 0 else " " + ONES[n % 10])
    if n < 1000:
        return ONES[n // 100] + " hundred" + ("" if n % 100 == 0 else " " + number(n % 100))
    for size, name in ((10 ** 12, "trillion"), (10 ** 9, "billion"), (10 ** 6, "million"), (1000, "thousand")):
        if n >= size:
            return number(n // size) + " " + name + ("" if n % size == 0 else " " + number(n % size))


def spell(text):
    """Digits and signs the recogniser writes, turned back into the words that were spoken."""
    text = text.replace("%", " percent ").replace("’", "'")
    text = re.sub(r"(?<=\d),(?=\d{3}\b)", "", text)
    text = re.sub(r"(\d+)\.(\d+)", lambda m: number(int(m.group(1))) + " point " + " ".join(ONES[int(d)] for d in m.group(2)), text)
    return re.sub(r"\d+", lambda m: number(int(m.group(0))) if len(m.group(0)) < 16 else m.group(0), text)


def tokens(s):
    """The same split into words that cw() in lib.js uses."""
    return re.findall(r"[A-Za-z0-9'’]+", s)


def norm(tok):
    return tok.lower().replace("’", "'").strip("'")


def accept(heard, table, cid=""):
    """Apply the "heard" entries of video.json: [recogniser's spelling, script's word] or [.., .., sentence id]."""
    for entry in table:
        if len(entry) > 2 and entry[2] != cid:
            continue
        heard = re.sub(r"(?<![A-Za-z])" + re.escape(entry[0]) + r"(?![A-Za-z])", entry[1], heard, flags=re.I)
    return heard


def plain(text):
    """Words for comparison: lower case, numbers spelled out, and the optional "and" of "one hundred and six" dropped."""
    toks = [norm(t) for t in tokens(spell(text))]
    return [t for i, t in enumerate(toks) if not (t == "and" and i and toks[i - 1] in ("hundred", "thousand", "million", "billion"))]


def compare(expected, heard, table=(), cid=""):
    a, b = plain(expected), plain(accept(heard, table, cid))
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    diffs = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        # "anti leptons" for "antileptons" is the same speech written differently
        if op != "equal" and "".join(a[i1:i2]).replace("'", "") != "".join(b[j1:j2]).replace("'", ""):
            diffs.append((" ".join(a[i1:i2]) or "(nothing)", " ".join(b[j1:j2]) or "(nothing)"))
    return sm.ratio(), diffs


def glossary(text, terms):
    """The sentence's rare words, given to the recogniser so that it spells them the way the script does."""
    import phonecheck
    rare = [w for w in phonecheck.split_words(text) if phonecheck.lookup(terms, w) or phonecheck.uncommon(phonecheck.key_of(w))]
    return ", ".join(dict.fromkeys(rare))


def align(expected, heard_words, length):
    """Start time of every word of `expected`, from the recogniser's [(word, start)] list.

    Words the recogniser got are placed where it heard them; the others are spread between
    their neighbours in proportion to their length.
    """
    exp = tokens(expected)
    got = [(norm(t), start) for word, start in heard_words for t in tokens(spell(word))]
    sm = difflib.SequenceMatcher(None, [norm(t) for t in exp], [g for g, _ in got], autojunk=False)
    times = [None] * len(exp)
    for i, j, n in sm.get_matching_blocks():
        for k in range(n):
            times[i + k] = got[j + k][1]
    # fill the gaps: anchors at both ends, then letters decide how the time is shared
    anchors = [(-1, 0.0)] + [(i, t) for i, t in enumerate(times) if t is not None] + [(len(exp), length)]
    for (i0, t0), (i1, t1) in zip(anchors, anchors[1:]):
        gap = exp[i0 + 1:i1]
        if not gap:
            continue
        first = len(exp[i0]) if i0 >= 0 else 0
        total = first + sum(len(w) + 1 for w in gap)
        run = first
        for k, w in enumerate(gap):
            times[i0 + 1 + k] = t0 + (t1 - t0) * run / total
            run += len(w) + 1
    out, last = [], 0.0
    for t in times:  # never backwards
        last = max(last, min(max(t, 0.0), length))
        out.append(round(last, 3))
    return out


def main():
    from faster_whisper import WhisperModel
    folder = Path(sys.argv[1]).resolve()
    cfg = json.loads((folder / "video.json").read_text()) if (folder / "video.json").exists() else {}
    table = cfg.get("heard", [])
    import phonecheck
    terms = phonecheck.table(cfg)
    model = WhisperModel(MODEL, device="cpu", compute_type="int8", cpu_threads=4)

    def hear(audio=None, path=None, hint=None):
        """(text, [(word, start seconds)]) for a clip."""
        if path:  # decode with ffmpeg to the 16 kHz mono the recogniser wants
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ar", "16000", "-ac", "1", "-"],
                                 capture_output=True, check=True).stdout
            audio = np.frombuffer(raw, np.float32)
        segs, _ = model.transcribe(audio, language="en", beam_size=5, condition_on_previous_text=False, word_timestamps=True,
                                   initial_prompt=hint)
        segs = list(segs)
        return " ".join(s.text.strip() for s in segs), [(w.word, w.start) for s in segs for w in (s.words or [])]

    if len(sys.argv) > 2:  # audition takes: compare each file with the passage text
        takes = json.loads((folder / "out" / "audition" / "takes.json").read_text())
        import narrate
        lo, hi = (int(x) for x in takes["lines"].split("-"))
        text = " ".join(line for sec in narrate.parse_script(folder)[0] for n, line in sec["lines"] if lo <= n <= hi)
        for f in sys.argv[2:]:
            ratio, diffs = compare(text, hear(path=str(f))[0], table)
            print(f"{Path(f).name}: match {ratio:.3f}; " + "; ".join(f"'{a}' heard as '{b}'" for a, b in diffs))
        return

    tl_path = folder / "timeline.js"
    if not tl_path.exists():
        raise SystemExit(f'no timeline.js in {folder}: run "./video voice {folder.name}" first')
    tl = json.loads(tl_path.read_text().split("=", 1)[1].rstrip().rstrip(";"))
    audio, sr = sf.read(folder / "audio" / "narration.wav", dtype="float32")
    bad = 0
    for cid, c in tl["cues"].items():
        a = max(0, int((c["start"] - PAD) * sr))
        clip = audio[a: int((c["end"] + PAD) * sr)]
        clip16 = np.interp(np.arange(0, len(clip), sr / 16000), np.arange(len(clip)), clip).astype(np.float32)
        heard, heard_words = hear(clip16)
        ratio, diffs = compare(c["text"], heard, table, cid)
        hint = glossary(c["text"], terms) if diffs else ""
        if hint:  # listen once more, this time knowing how the sentence's rare words are spelled
            heard2, words2 = hear(clip16, hint="Glossary: " + hint + ".")
            ratio2, diffs2 = compare(c["text"], heard2, table, cid)
            if len(diffs2) < len(diffs):
                heard_words, ratio, diffs = words2, ratio2, diffs2
        if diffs:
            bad += 1
            print(f"{cid:>5}  match {ratio:.2f}  " + "; ".join(f"'{x}' heard as '{y}'" for x, y in diffs))
        # word times, relative to the start of the sentence
        offset = c["start"] - a / sr
        rel = align(c["text"], [(w, s - offset) for w, s in heard_words], c["end"] - c["start"])
        c["w"] = [round(c["start"] + x, 3) for x in rel]
        if c.get("k"):
            (folder / "audio" / "cache" / (c["k"] + ".words.json")).write_text(json.dumps({"w": rel}))
    tl_path.write_text("window.TL = " + json.dumps(tl, indent=1, ensure_ascii=False) + ";\n")
    total = len(tl["cues"])
    summary = f"{total - bad} of {total} sentences heard exactly as written"
    print(summary + (f"; {bad} with the differences listed above" if bad else "") + "; word times written to timeline.js")
    if bad:
        print('For each difference: reword the sentence, respell the word under "say", or, if the recogniser only\n'
              'spelled a correct word its own way, accept it under "heard" in video.json. Then run voice and check again.')
    gates.record(folder, "words", bad == 0, summary, "audio")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
