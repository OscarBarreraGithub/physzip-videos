"""Voice a video's SCRIPT.md sentence by sentence and write the timeline its visuals animate to.

Usage: PY -I engine/narrate.py videos/NAME [--voice SPEC] [--speed X] [--pace NAME]     (./video voice NAME)

Settings come from videos/NAME/video.json and can be overridden on the command line:
  voice   voice spec, see tts.py            speed   speaking rate
  pace    relaxed | steady | tight | brisk  say     spellings that steer pronunciation,
                                                    {"*": [[from, to], ...], "kokoro": [...], ...}
Outputs, all inside the video's folder:
  audio/narration.wav   the whole narration with pauses
  timeline.js           window.TL = {duration, sections, lines, cues, ...}
  out/captions.srt      one caption per sentence
  TRANSCRIPT.md         the narration with timestamps, for review notes
Sentences are cached by voice, speed and text in audio/cache, so re-running after an
edit only re-voices the sentences that changed.
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))  # python -I leaves the script's folder off the import path
import gates  # noqa: E402
import tts  # noqa: E402

LEAD, TAIL = 0.8, 3.0
# pauses in seconds: between sentences, between numbered lines, between sections
PACES = {"relaxed": (0.22, 0.5, 1.1), "steady": (0.18, 0.42, 0.95), "tight": (0.14, 0.34, 0.8), "brisk": (0.1, 0.26, 0.62)}


def parse_script(folder):
    text = (folder / "SCRIPT.md").read_text()
    parts = text.split("\n---\n")
    if len(parts) < 2:
        raise SystemExit("SCRIPT.md needs a header, a line with only ---, then the sections (see guide/2-script.md)")
    body = parts[1]  # between the first and second rule
    sections, section = [], None
    for raw in body.splitlines():
        line = raw.strip()
        if line.startswith("## "):
            section = {"title": line[3:].strip(), "lines": []}
            sections.append(section)
        m = re.match(r"^(\d+)\.\s+(.*\S)\s*$", line)
        if m and section is not None:
            spoken, after = split_pauses(m.group(2))
            section["lines"].append((int(m.group(1)), spoken))
            if after:
                section.setdefault("pauses", {})[int(m.group(1))] = after
    return sections, hashlib.sha256(text.encode()).hexdigest()


def fix(s, table):
    for a, b in table:
        s = s.replace(a, b)
    return s


def sentences(text):
    return [s.strip() for s in re.split(r'(?<=[.?!])\s+(?=[A-Z"“])', text) if s.strip()]


PAUSE, PAUSE_SECONDS = re.compile(r"\s*\(pause\)\s*", re.I), 0.9


def split_pauses(line):
    """A line with its (pause) marks taken out, and the numbers of the sentences that a mark follows.

    "(pause)" after a sentence in SCRIPT.md adds a silence there: time to read an equation or take in a result."""
    chunks, after, k = PAUSE.split(line), set(), 0
    for c in chunks[:-1]:
        k += len(sentences(c))
        after.add(k)
    return " ".join(c for c in chunks if c).strip(), after


def say_table(cfg, engine):
    say = cfg.get("say", {})
    return say.get("*", []) + say.get(engine.name, [])


def voiced(folder, engine, text, table):
    """One sentence as (audio, cache key), from the cache when this voice has said it before."""
    cache = folder / "audio" / "cache"
    cache.mkdir(parents=True, exist_ok=True)
    spoken = fix(text, table)
    key = hashlib.sha1(f"{engine.key}|{spoken}".encode()).hexdigest()[:16]
    path = cache / (key + ".wav")
    if not path.exists():
        sf.write(path, engine.say(spoken), engine.sr)
    audio, _ = sf.read(path, dtype="float32")
    return audio, key


def word_times(folder, key, start):
    """When each word of a cached sentence starts, if check.py has measured it; None otherwise."""
    path = folder / "audio" / "cache" / (key + ".words.json")
    if not path.exists():
        return None
    return [round(start + x, 3) for x in json.loads(path.read_text())["w"]]


def build(folder, sections, engine, cfg, pace="steady", lead=LEAD, tail=TAIL):
    """Voice the sections; return (audio, duration, section list, line times, sentence cues)."""
    gap_sentence, gap_line, gap_section = PACES[pace]
    sr, table, typos = engine.sr, say_table(cfg, engine), cfg.get("typos", [])
    parts, t = [np.zeros(int(sr * lead), np.float32)], lead
    out_sections, cues, lines_out = [], {}, {}

    def pause(seconds):
        nonlocal t
        parts.append(np.zeros(int(sr * seconds), np.float32))
        t += seconds

    for si, sec in enumerate(sections):
        if si > 0:
            pause(gap_section - gap_line)
        sec_start = t
        for li, (num, line) in enumerate(sec["lines"]):
            if li > 0:
                pause(gap_line - gap_sentence)
            line_start = t
            for k, sent in enumerate(sentences(fix(line, typos)), 1):
                if k > 1 or li > 0:
                    pause(gap_sentence)
                audio, key = voiced(folder, engine, sent, table)
                cue = {"start": round(t, 3), "end": round(t + len(audio) / sr, 3), "text": sent, "k": key}
                w = word_times(folder, key, t)
                if w:
                    cue["w"] = w
                cues[f"{num}.{k}"] = cue
                parts.append(audio)
                t += len(audio) / sr
                if k in sec.get("pauses", {}).get(num, ()):
                    pause(PAUSE_SECONDS)
            lines_out[num] = {"start": round(line_start, 3), "end": round(t, 3)}
        out_sections.append({"title": sec["title"], "start": round(sec_start, 3), "end": round(t, 3),
                             "lines": [n for n, _ in sec["lines"]]})
    parts.append(np.zeros(int(sr * tail), np.float32))
    narration = np.concatenate(parts)
    return narration, len(narration) / sr, out_sections, lines_out, cues


def stamp(s):
    ms = int(round(s * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def clock(s):
    return f"{int(s) // 60}:{int(s) % 60:02d}"


def transcript(cfg, sections, out_sections, lines_out, duration, spec, speed):
    words = sum(len(line.split()) for sec in sections for _, line in sec["lines"])
    md = [f"# {cfg.get('title', 'Transcript')}: transcript", "",
          f"Narration as voiced, {clock(duration)} long, {words} words. Voice: `{spec}` at speed {speed}.",
          "Each numbered line is one beat of the video, with the time it starts.",
          "To annotate, write under a line or refer to it by number.", ""]
    for sec, out in zip(sections, out_sections):
        md += [f"## {sec['title']}  ({clock(out['start'])})", ""]
        for num, line in sec["lines"]:
            md += [f"**{num}.** `{clock(lines_out[num]['start'])}` {fix(line, cfg.get('typos', []))}", ""]
    return "\n".join(md)


def main():
    ap = argparse.ArgumentParser(description="Voice a video's SCRIPT.md and write its timeline.")
    ap.add_argument("folder", type=Path)
    ap.add_argument("--voice")
    ap.add_argument("--speed", type=float)
    ap.add_argument("--pace", choices=PACES)
    a = ap.parse_args()
    folder = a.folder.resolve()
    cfg = json.loads((folder / "video.json").read_text()) if (folder / "video.json").exists() else {}
    spec = a.voice or cfg.get("voice", "phonon:Russell")
    speed = a.speed or cfg.get("speed", 1.0)
    pace = a.pace or cfg.get("pace", "tight")

    sections, sha = parse_script(folder)
    if not sections or not any(sec["lines"] for sec in sections):
        raise SystemExit("SCRIPT.md has no numbered lines under a ## heading between the two --- rules")
    engine = tts.make(spec, speed)
    narration, duration, out_sections, lines_out, cues = build(folder, sections, engine, cfg, pace)

    (folder / "audio").mkdir(exist_ok=True)
    sf.write(folder / "audio" / "narration.wav", narration, engine.sr)
    # how loud the voice is, fifteen times a second, for anything that moves with the voice (the Presenter style)
    hop = engine.sr // 15
    rms = np.sqrt(np.array([np.mean(narration[i:i + hop] ** 2) for i in range(0, len(narration), hop)]))
    env = np.clip(rms / (np.percentile(rms, 95) + 1e-9), 0, 1)
    tl = {"title": cfg.get("title", ""), "authors": cfg.get("authors", ""), "source": cfg.get("source", ""), "voice": spec, "speed": speed, "pace": pace, "duration": round(duration, 3),
          "sha": sha, "sections": out_sections, "lines": lines_out, "cues": cues, "envHz": 15, "env": [round(float(x), 2) for x in env]}
    (folder / "timeline.js").write_text("window.TL = " + json.dumps(tl, indent=1, ensure_ascii=False) + ";\n")

    srt = [f"{i}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c['text']}\n" for i, c in enumerate(cues.values(), 1)]
    (folder / "out").mkdir(exist_ok=True)
    (folder / "out" / "captions.srt").write_text("\n".join(srt))
    (folder / "TRANSCRIPT.md").write_text(transcript(cfg, sections, out_sections, lines_out, duration, spec, speed))

    words = sum(len(line.split()) for sec in sections for _, line in sec["lines"])
    wpm = round(words / (duration - LEAD - TAIL) * 60)
    summary = f"{clock(duration)} long, {words} words at {wpm} words a minute, {len(cues)} sentences, voice {spec} x{speed}, pace {pace}"
    print(summary)
    for s in out_sections:
        print(f"  {clock(s['start']):>5} to {clock(s['end']):>5}  lines {s['lines'][0]:>2}-{s['lines'][-1]:<2}  {s['title']}")
    want = cfg.get("minutes")
    if want and abs(duration / 60 - want) > 0.15 * want:
        print(f"note: the target in video.json is {want} minutes; this is {duration / 60:.1f}. Cut or add words rather than changing the speed.")
    gates.record(folder, "voice", True, summary, "narration")
    print("next: ./video check", folder.name)


if __name__ == "__main__":
    main()
