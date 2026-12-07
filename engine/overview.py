"""Build physzip/index.html, the one-page tour of this repository.

Usage: PY -I engine/overview.py [OUT.html]        (./video overview)

The page is one file with the style clips and the voice clips inside it. It is built from styles/ and
voices/, so a new style or voice appears on the page when this is run again. contribute.json holds its
name, the link that goes into the prompt, and the address behind "Have an idea for the site?" at the top.

physzip/ is the folder phys.zip shows when this repository is connected as a zip. When physzip/demo.mp4
is there, the page plays it under the prompt. phys.zip shows a page inside a frame that has no network.
Its viewer either carries the video inside the page, or takes it out and puts its own play button after
the <video>, which fetches the whole file when it is pressed. The page's script handles both, so do not
put another element between the <video> and the page's own button. A video that is only linked
(rel="enclosure") opens on a page of its own. Read https://physzip.com/guide/artifact-style.md
("Video and first load") before changing how the page carries video.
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
    secs = round(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(clip)],
                                      capture_output=True, text=True, check=True).stdout))
    # The button is shown by the page's script, which also hides the browser's own controls until the video plays.
    # On phys.zip the viewer adds its own play button after the video, and the script gives that one the label.
    return ('<figure class="demo"><div class="player"><video controls playsinline preload="none" src="demo.mp4" '
            f'poster="{poster}" aria-label="A short video about this repository"></video>'
            f'<button type="button" id="play" hidden><span>Play the video ({secs} seconds)</span></button></div>'
            '<figcaption class="metadata">Made entirely by Fable 5.2 using this repository.</figcaption></figure>')


def cloud():
    """The screenshot of a cloud environment for the tip at the end of the page."""
    shot = ROOT / "engine" / "overview.cloud.png"
    if not shot.exists():
        return ""
    return (f'<figure class="shot"><img src="{uri(shot, "image/png")}" width="1022" height="832" '
            'alt="The settings of a cloud environment named physzip-videos, with the repository attached to it">'
            '<figcaption class="metadata">A cloud environment with the repository attached.</figcaption></figure>')


def idea(address):
    """The line at the top that gives the address to write to. Empty when contribute.json has no contact.

    phys.zip's viewer removes the href of every link that leaves the page, so a mailto link would do
    nothing there. The button shows the address instead, and the two halves are joined only when it is pressed.
    """
    if "@" not in address:
        return ""
    user, host = address.split("@", 1)
    return (f'<p class="idea metadata"><button type="button" id="idea" aria-expanded="false" data-u="{e(user)}" data-d="{e(host)}">Have an idea for the site?'
            '<svg viewBox="0 0 20 16" width="20" height="16" aria-hidden="true"><rect x="1" y="1" width="18" height="14" rx="2"/><path d="M1.5 2.5 10 9l8.5-6.5"/></svg>'
            '</button><span id="mail" role="status"></span></p>')


def main():
    cfg = json.loads((ROOT / "contribute.json").read_text())
    link = cfg.get("page") or "https://github.com/" + cfg["github"]
    sts, n = "", 0
    for i, s in enumerate(styles_mod.all_styles()):
        clip = s["home"] / "preview.mp4"
        if not clip.exists():
            print(f"skipping style {s['id']}: no preview.mp4 (./video styles preview {s['id']})")
            continue
        n += 1
        # one line about the look; the credits are in the README
        look = re.split(r"[:.]", s["summary"])[0].strip() + "."
        sts += (f'<figure class="style"><video muted loop playsinline preload="auto" src="{uri(clip, "video/mp4")}" aria-label="{e(s["name"])} style, three second clip"></video>'
                f'<figcaption>{e(s["name"])}' + (" (default)" if i == 0 else "") + (" (experimental)" if s.get("status", "").startswith("Experimental") else "")
                + f'. {e(look)}</figcaption></figure>')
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
    held = [v["name"] for v in book.get("planned", [])]       # places held for voices that are not built yet
    vs += "".join(f'<button type="button" class="tbd" aria-pressed="false">{e(x)}</button>' for x in held)
    needs = f" GPU required for {' and '.join(e(x) for x in held)}." if held else ""
    page = (ROOT / "engine" / "overview.template.html").read_text()
    for k, v in {"IDEA": idea(cfg.get("contact", "")), "DEMO": demo(), "CLOUD": cloud(), "STYLES": sts, "VOICES": vs, "VOICECREDIT": "The voices are " + " and ".join(made) + ". They run on your own computer." + needs, "GITHUB": cfg["github"],
                 "NAME": e(cfg["name"]), "LINK": e(link), "SHORT": e(re.sub(r"^https?://", "", link))}.items():
        page = page.replace("{{" + k + "}}", v)
    out = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "physzip" / "index.html"
    out.write_text(page)
    print(f"wrote {out} ({out.stat().st_size / 1024:.0f} KB): {n} styles, {vs.count('data-src')} voices, {len(held)} held")


if __name__ == "__main__":
    main()
