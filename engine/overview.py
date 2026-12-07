"""Build overview.html, the one-page tour of this repository.

Usage: PY -I engine/overview.py [OUT.html]        (./video overview)

The page is one self-contained file: the style clips and the voice clips are inside it, so the same file
works in the repository, as index.html on a web host, and opened from disk. It is built from the files
people contribute to (guide/levels.json, checks/, styles/, voices/), so a new check, style or voice
appears on the page when this is run again.
"""
import base64
import html
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import review  # noqa: E402
import styles as styles_mod  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
e = html.escape


def uri(path, mime):
    return f"data:{mime};base64," + base64.b64encode(Path(path).read_bytes()).decode()


def main():
    cfg = json.loads((ROOT / "contribute.json").read_text())
    levels = json.loads((ROOT / "guide" / "levels.json").read_text())
    lv = "".join(f'<div><dt><code>{k}</code>&ensp;{e(v["name"])}</dt><dd>{e(v["viewer"])} <span class="metadata">{e(v["wants"])}</span></dd></div>' for k, v in levels.items())
    cks = ""
    for cid, title, text in review.checks(None):
        m = re.search(r"Pass when (.+?)\s*$", text.strip(), re.S)
        line = re.sub(r"\s+", " ", m.group(1)) if m else ""
        cks += f"<li><b>{e(title)}.</b> {e(line[:1].upper() + line[1:])}</li>"
    sts, names = "", []
    all_styles = styles_mod.all_styles()
    for i, s in enumerate(all_styles):
        clip = s["home"] / "preview.mp4"
        if not clip.exists():
            print(f"skipping style {s['id']}: no preview.mp4 (./video styles preview {s['id']})")
            continue
        names.append(s["name"])
        credit = "; ".join(f'{e(c["what"])}: ' + (f'<a href="{e(c["url"])}">{e(c["who"])}</a>' if c.get("url") else e(c["who"])) for c in s.get("credit", []))
        # the page marks the default itself, and shows only the first sentence of a limited style's status
        summary = s["summary"].replace(" The default.", "")
        status = " ".join(re.split(r"(?<=\.)\s+", s.get("status", ""))[:1]) if s.get("limited") else ""
        sts += (f'<figure class="style"><video muted loop playsinline preload="auto" src="{uri(clip, "video/mp4")}" aria-label="{e(s["name"])} style, three second clip"></video>'
                f'<figcaption><b>{e(s["name"])}</b>' + (' <span class="metadata">the default</span>' if i == 0 else "") + f'<p>{e(summary)}</p>'
                + (f'<p class="notice">{e(status)}</p>' if status else "") + f'<p class="metadata">{credit}</p></figcaption></figure>')
    book = json.loads((ROOT / "voices" / "voices.json").read_text())
    vs = ""
    for v in book["voices"]:
        clip = ROOT / "voices" / "clips" / f"{v['id']}.mp3"
        if not clip.exists() or not v.get("checked"):
            print(f"skipping voice {v['id']}: no checked clip (./video voices {v['id']})")
            continue
        vs += (f'<li class="voice"><button type="button" aria-pressed="false" aria-label="Play the {e(v["name"])} voice" data-src="{uri(clip, "audio/mpeg")}">Play</button>'
               f'<div><b>{e(v["name"])}</b>' + (' <span class="metadata">the default</span>' if v["id"] == book.get("default") else "") + f'&ensp;{e(v["about"].replace(" The default.", ""))} '
               f'<span class="metadata"><code>{e(v["voice"])}</code> &middot; <a href="{e(v["url"])}">{e(v["model"])}</a> by {e(v["by"])}, {e(v["licence"])}</span></div></li>')
    example = ""
    mp4 = ROOT / "examples" / "pendulum" / "out" / "pendulum.mp4"
    if mp4.exists():
        with tempfile.TemporaryDirectory() as tmp:
            small, poster = Path(tmp) / "e.mp4", Path(tmp) / "p.jpg"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(mp4), "-map", "0:v", "-map", "0:a", "-vf", "scale=960:540:flags=lanczos", "-c:v", "libx264", "-preset", "slow",
                            "-crf", "30", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "64k", "-ac", "1", "-movflags", "+faststart", str(small)], check=True)
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "0", "-i", str(mp4), "-frames:v", "1", "-vf", "scale=960:540", "-q:v", "5", str(poster)], check=True)
            dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)], capture_output=True, text=True).stdout or 0)
            example = (f'<figure class="example"><video controls preload="metadata" poster="{uri(poster, "image/jpeg")}" src="{uri(small, "video/mp4")}"></video>'
                       f'<figcaption class="metadata">A {int(dur)}-second example in the default style and voice.</figcaption></figure>')
    credits = ("The animation styles and voices build on other people's work: Manim by Grant Sanderson (3Blue1Brown) and the Manim Community, rough.js and the Excalidraw look, "
               "MathJax, Typst, Phonon by Gradium, Kokoro by hexgrad, faster-whisper, the wav2vec2 phoneme models from Facebook AI, eSpeak NG, "
               "and the Newsreader, Figtree, Caveat and JetBrains Mono typefaces. Each style and voice names its sources and their licences.")
    page = (ROOT / "engine" / "overview.template.html").read_text()
    for k, v in {"LEVELS": lv, "CHECKS": cks, "STYLES": sts, "VOICES": vs, "EXAMPLE": example, "CREDITS": e(credits), "GITHUB": cfg["github"], "PHYSZIP": cfg["physzip"],
                 "NSTYLES": {3: "three", 4: "four", 5: "five", 6: "six", 7: "seven"}.get(len(names), str(len(names))), "DEFAULTSTYLE": names[0] if names else "",
                 "NVOICES": {3: "three", 4: "four", 5: "five", 6: "six", 7: "seven"}.get(vs.count('class="voice"'), str(vs.count('class="voice"')))}.items():
        page = page.replace("{{" + k + "}}", v)
    out = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "overview.html"
    out.write_text(page)
    print(f"wrote {out} ({out.stat().st_size / 1024:.0f} KB): {len(names)} styles, {vs.count('class=\"voice\"')} voices" + (", with the example video" if example else ""))


if __name__ == "__main__":
    main()
