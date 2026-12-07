"""The record of which checks a video has passed, kept in videos/NAME/out/gates.json.

Each check writes its result with a fingerprint of what it looked at, so a later edit to the
script, the narration or the scenes shows up as a stale result instead of a pass.
The Node tools (audit, sheets, render) write the same file through page.mjs.

Usage: PY -I engine/gates.py videos/NAME            the table; exits 1 unless every gate has passed and is current
       PY -I engine/gates.py videos/NAME --report   also write out/REPORT.md, the hand-over note to fill in
"""
import hashlib
import json
import re
import os
import sys
import time
from pathlib import Path

ENGINE = Path(__file__).resolve().parent
ORDER = ["lint", "review", "voice", "words", "sounds", "audit", "sheets", "render"]
WHAT = {"lint": "script style and speakability", "review": "the script, read against the paper by a second agent", "voice": "narration made", "words": "every sentence heard as written",
        "sounds": "pronunciation of terms", "audit": "layout of every frame", "sheets": "contact sheets made",
        "render": "the finished file"}
HOW = {"lint": "lint", "review": "review", "voice": "voice", "words": "check", "sounds": "check", "audit": "audit", "sheets": "sheet", "render": "render"}


def _sha(files, extra=""):
    h = hashlib.sha256()
    for f in files:
        if Path(f).exists():
            h.update(Path(f).read_bytes())
    h.update(extra.encode())
    return h.hexdigest()[:16]


def scenes(folder):
    return sorted((folder / "scenes").glob("*.js")) if (folder / "scenes").exists() else []


def fingerprint(folder, of):
    if of == "script":   # what lint reads: the script and the words drawn on screen
        return _sha([folder / "SCRIPT.md", *scenes(folder)])
    if of == "review":   # what the second reader read: the narration text, the level and the checks
        cfg = json.loads((folder / "video.json").read_text()) if (folder / "video.json").exists() else {}
        body = (folder / "SCRIPT.md").read_text().split("\n---\n")
        level = str(cfg.get("level"))      # a check that names its levels counts only for videos at those levels
        applies = lambda f: (lambda m: not m or level in [x.strip() for x in m.group(1).split(",")])(re.search(r"^Levels:\s*(.+)$", f.read_text(), re.M))
        return _sha([f for f in sorted((ENGINE.parent / "checks").glob("[0-9]*.md")) if applies(f)], (body[1] if len(body) > 1 else body[0]) + level)
    if of == "audio":    # what the listening checks read: the narration and the pronunciation settings
        cfg = json.loads((folder / "video.json").read_text()) if (folder / "video.json").exists() else {}
        return _sha([folder / "audio" / "narration.wav"], json.dumps([cfg.get("ipa"), cfg.get("say"), cfg.get("heard")], sort_keys=True))
    if of == "narration":
        return _sha([folder / "SCRIPT.md", folder / "audio" / "narration.wav"])
    # "picture": the same files, in the same order, as pictureHash in page.mjs
    return _sha([folder / "timeline.js", folder / "math.js", *scenes(folder), ENGINE / "lib.js", ENGINE / "player.js",
                 ENGINE.parent / "styles" / style_of(folder)[0] / "style.js", *sorted((folder / "manim").glob("*.py")), *sorted((folder / "hyperframes").glob("*.html")), *sorted((folder / "whiteboard").glob("*.py"))])


def record(folder, name, ok, summary, of, **extra):
    file = folder / "out" / "gates.json"
    file.parent.mkdir(parents=True, exist_ok=True)
    data = json.loads(file.read_text()) if file.exists() else {}
    data[name] = {"ok": bool(ok), "summary": summary, "when": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                  "of": of, "hash": fingerprint(folder, of), **extra}
    file.write_text(json.dumps(data, indent=1) + "\n")


def style_of(folder):
    cfg = json.loads((folder / "video.json").read_text()) if (folder / "video.json").exists() else {}
    name = os.environ.get("STYLE") or cfg.get("style") or "slate"
    f = ENGINE.parent / "styles" / name / "style.json"
    return name, (json.loads(f.read_text()) if f.exists() else {})


def order(folder):
    """The gates of this video. The layout audit reads canvas scenes, so a style drawn by another engine has none."""
    return [g for g in ORDER if g != "audit" or style_of(folder)[1].get("engine", "canvas") == "canvas"]


def table(folder):
    """[(gate, state, summary)] where state is pass, FAIL, STALE or not run."""
    file = folder / "out" / "gates.json"
    data = json.loads(file.read_text()) if file.exists() else {}
    rows = []
    for g in order(folder):
        r = data.get(g)
        if not r:
            rows.append((g, "not run", f"run: ./video {HOW[g]} {folder.name}"))
        elif r["hash"] != fingerprint(folder, r["of"]):
            rows.append((g, "STALE", f"its input changed after it ran; run: ./video {HOW[g]} {folder.name}"))
        else:
            rows.append((g, "pass" if r["ok"] else "FAIL", r["summary"]))
    return rows


def report(folder, rows):
    cfg = json.loads((folder / "video.json").read_text()) if (folder / "video.json").exists() else {}
    data = json.loads((folder / "out" / "gates.json").read_text()) if (folder / "out" / "gates.json").exists() else {}
    rev, (style, style_cfg) = data.get("review", {}), style_of(folder)
    out = [f"# {cfg.get('title', folder.name)}: hand-over report", "",
           "## What the tools checked", "", "| check | result | detail |", "|---|---|---|"]
    out += [f"| {g}: {WHAT[g]} | {state} | {summary.replace('|', '/')} |" for g, state, summary in rows]
    if rev.get("open"):
        out += ["", "## Findings of the second reader that are still open", "",
                "The script was changed for three rounds and these remained. They are for you to decide.", ""] + [f"- {f}" for f in rev["open"]]
    out += ["", "## What I looked at myself", "",
            "<!-- Which contact sheets and stills you opened, and what you changed because of them. -->", "",
            "## The second look at the frames", "",
            "<!-- Who compared the frames with the paper (checks/frames.md): a second agent, or you. What was found:",
            "     an equation that differed from the paper, an arrow at the wrong thing, a name that differed between voice and picture. -->", "",
            "## What nobody has checked", "",
            "- Nobody has listened to the narration. The checks compare words and sounds; they cannot judge whether the voice is pleasant, natural or well paced.",
            "- Nobody has watched the video in motion. The checks look at still frames.",
            *(["- The script was reviewed by the agent that wrote it, because no second agent could be started. That is a weaker review."] if "writer" in rev.get("reviewer", "") else []),
            *([f"- {style_cfg.get('unchecked') or 'The layout audit does not read this style.'}"] if style_cfg.get("engine", "canvas") != "canvas" else []),
            "<!-- Add: physics or maths you simplified and are unsure of, numbers you could not trace to the paper. -->", "",
            "## Weakest parts", "",
            "<!-- The two or three places you would improve first, by line number. -->", "",
            "## Choices a reviewer may want to change", "",
            f"- Level {cfg.get('level', '?')}" + (f", written for: {cfg['viewer']}" if cfg.get("viewer") else "") + ". The other levels are in guide/1-background.md.",
            f"- Style `{style}`. The others are in styles/.",
            f"- Voice `{cfg.get('voice', '?')}`, speed {cfg.get('speed', 1.0)}, pace `{cfg.get('pace', 'tight')}`. The others are in voices/.",
            "<!-- Add: what was left out of the paper, warnings kept on purpose (audit_allow). -->", "",
            "## Did the instructions have to change?", "",
            "<!-- If you changed a guide, a check, a lint rule, a style or a voice in this repository to make this video better,",
            "     list the change here and offer it to the user as a pull request (CONTRIBUTING.md). -->", ""]
    path = folder / "out" / "REPORT.md"
    if path.exists() and "<!--" not in path.read_text():
        path = folder / "out" / "REPORT.new.md"   # do not overwrite a report that has been filled in
    path.write_text("\n".join(out))
    return path


def main():
    folder = Path(sys.argv[1]).resolve()
    rows = table(folder)
    width = max(len(g) for g, _, _ in rows)
    for g, state, summary in rows:
        print(f"{g:<{width}}  {state:<8} {summary}")
    good = all(state == "pass" for _, state, _ in rows)
    print("every gate has passed" if good else "not finished: every gate must read pass before the video is delivered")
    if "--report" in sys.argv:
        print("wrote", report(folder, rows))
    sys.exit(0 if good else 1)


if __name__ == "__main__":
    main()
