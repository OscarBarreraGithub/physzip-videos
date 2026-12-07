"""The animation styles in styles/.

Usage: PY -I engine/styles.py                   list them, with what each needs and who made it
       PY -I engine/styles.py preview [ID ...]  make the three-second preview clip of each style again
       PY -I engine/styles.py setup ID          install what a style needs that ./setup.sh does not install

A style is a folder with a style.json. The preview shows the same moment of examples/pendulum in every
style, so the clips can be compared side by side on the overview page.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def moment():
    """(start, end) of the three seconds every preview shows: the summary of the pendulum example, as its two notes come in."""
    tl = json.loads((ROOT / "examples" / "pendulum" / "timeline.js").read_text().split("=", 1)[1].rstrip().rstrip(";"))
    last = tl["cues"][sorted(tl["cues"], key=lambda k: [int(x) for x in k.split(".")])[-1]]
    return round(last["start"] - 2.3, 1), round(last["start"] + 0.9, 1)


def all_styles():
    out = []
    for f in sorted((ROOT / "styles").glob("*/style.json")):
        out.append({"id": f.parent.name, "home": f.parent, **json.loads(f.read_text())})
    order = json.loads((ROOT / "styles" / "order.json").read_text()) if (ROOT / "styles" / "order.json").exists() else []
    return sorted(out, key=lambda s: (order.index(s["id"]) if s["id"] in order else len(order), s["id"]))


def main():
    args = sys.argv[1:]
    styles = all_styles()
    if not args:
        for s in styles:
            print(f"{s['id']:<10} {s['name']}: {s['summary']}")
            if s.get("status"):
                print(f"{'':<10} Status: {s['status']}")
            for c in s.get("credit", []):
                print(f"{'':<10} {c['what']}: {c['who']}" + (f", {c['url']}" if c.get("url") else "") + (f" ({c['licence']})" if c.get("licence") else ""))
            print()
        print('Choose one with "style" in a video\'s video.json. How to add your own: styles/README.md')
        return
    pick = [s for s in styles if not args[1:] or s["id"] in args[1:]]
    if args[0] == "setup":
        for s in pick:
            script = s["home"] / "setup.sh"
            if script.exists():
                sys.exit(subprocess.run(["bash", str(script)]).returncode)
            print(f"{s['id']} needs nothing beyond ./setup.sh")
        return
    if args[0] == "preview":
        ex = ROOT / "examples" / "pendulum"
        if not (ex / "timeline.js").exists():
            raise SystemExit("the example has no narration yet: run ./video voice pendulum first")
        for s in pick:
            out = s["home"] / "preview.mp4"
            if s.get("engine", "canvas") == "canvas":
                subprocess.run(["node", str(ROOT / "engine" / "tex.mjs"), str(ex)], check=True, stdout=subprocess.DEVNULL)
                r = subprocess.run(["node", str(ROOT / "engine" / "render.mjs"), str(ex), str(out)], env=dict(os.environ, STYLE=s["id"], CLIP="%s-%s" % moment()))
            else:
                r = subprocess.run([sys.executable, "-I", str(s["home"] / "render.py"), "--preview", str(out)])
            if r.returncode:
                sys.exit(r.returncode)
        return
    raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
