"""Build physzip/index.html, the one-page tour of this repository.

Usage: PY -I engine/overview.py [OUT.html]        (./video overview)

The page is one file with the style clips and the voice clips inside it. It is built from
guide/levels.json, checks/, styles/ and voices/, so a new check, style or voice appears on the page when
this is run again. contribute.json holds its name and the link that goes into the prompt.

physzip/ is the folder phys.zip shows when this repository is connected as a zip. The page plays
physzip/demo.mp4 under the prompt when that file is there.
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


def demo():
    """The player for demo.mp4, with a still from the video shown until it is played. Empty when there is no demo."""
    clip = ROOT / "physzip" / "demo.mp4"
    if not clip.exists():
        return ""
    with tempfile.TemporaryDirectory() as tmp:
        still = Path(tmp) / "still.jpg"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", "3.6", "-i", str(clip), "-frames:v", "1",
                        "-vf", "scale=1280:-2", "-q:v", "5", str(still)], check=True)
        poster = uri(still, "image/jpeg")
    return ('<figure class="demo"><video controls playsinline preload="metadata" src="demo.mp4" '
            f'poster="{poster}" aria-label="A short video about this repository"></video>'
            '<figcaption class="metadata">Under a minute on what it does. An AI agent made this video with the repository, and the voice is synthetic.</figcaption></figure>')


def main():
    cfg = json.loads((ROOT / "contribute.json").read_text())
    levels = json.loads((ROOT / "guide" / "levels.json").read_text())
    lv = "".join(f'<div><dt>{e(v["name"])}</dt><dd>{e(v["wants"])}</dd></div>' for v in levels.values())
    cks = ""
    for cid, title, text in review.checks(None):
        m = re.search(r"Pass when (.+?)\s*$", text.strip(), re.S)
        line = re.sub(r"\s+", " ", m.group(1)) if m else title
        cks += f"<div><dt>{e(title)}</dt><dd>{e(line[:1].upper() + line[1:])}</dd></div>"
    sts, n = "", 0
    for i, s in enumerate(styles_mod.all_styles()):
        clip = s["home"] / "preview.mp4"
        if not clip.exists():
            print(f"skipping style {s['id']}: no preview.mp4 (./video styles preview {s['id']})")
            continue
        n += 1
        # one line about the look, and the people whose work it is built on
        look = re.split(r"[:.]", s["summary"])[0].strip() + "."
        others = ", ".join(f'<a href="{e(c["url"])}">{e(c["who"])}</a>' if c.get("url") else e(c["who"]) for c in s.get("credit", []) if c["who"] != "this repository")
        sts += (f'<figure class="style"><video muted loop playsinline preload="auto" src="{uri(clip, "video/mp4")}" aria-label="{e(s["name"])} style, three second clip"></video>'
                f'<figcaption><b>{e(s["name"])}</b>' + (" (default)" if i == 0 else "") + (" (experimental)" if s.get("status", "").startswith("Experimental") else "")
                + f'<p>{e(look)}</p>' + (f'<p class="metadata">Built on {others}</p>' if others else "") + '</figcaption></figure>')
    book = json.loads((ROOT / "voices" / "voices.json").read_text())
    vs, made = "", []
    for v in book["voices"]:
        clip = ROOT / "voices" / "clips" / f"{v['id']}.mp3"
        if not clip.exists() or not v.get("checked"):
            print(f"skipping voice {v['id']}: no checked clip (./video voices {v['id']})")
            continue
        vs += f'<button type="button" aria-pressed="false" title="{e(v["about"])}" data-src="{uri(clip, "audio/mpeg")}">{e(v["name"])}</button>'
        credit = f'<a href="{e(v["url"])}">{e(v["model"])}</a> by {e(v["by"])}'
        if credit not in made:
            made.append(credit)
    page = (ROOT / "engine" / "overview.template.html").read_text()
    for k, v in {"DEMO": demo(), "LEVELS": lv, "CHECKS": cks, "STYLES": sts, "VOICES": vs, "VOICECREDIT": "The voices are " + " and ".join(made) + ". They run on your own computer.", "GITHUB": cfg["github"],
                 "NAME": e(cfg["name"]), "LINK": e(cfg.get("page") or "https://github.com/" + cfg["github"])}.items():
        page = page.replace("{{" + k + "}}", v)
    out = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "physzip" / "index.html"
    out.write_text(page)
    print(f"wrote {out} ({out.stat().st_size / 1024:.0f} KB): {n} styles, {vs.count('<button')} voices")


if __name__ == "__main__":
    main()
