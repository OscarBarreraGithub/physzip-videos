"""The motion graphics style: render a video's HyperFrames composition and add its narration and captions.

Usage: PY -I styles/hyperframes/render.py videos/NAME             the mp4               (./video render NAME)
       PY -I styles/hyperframes/render.py --sheets videos/NAME    the contact sheets    (./video sheet NAME)
       PY -I styles/hyperframes/render.py --preview OUT.mp4       this style's three-second preview clip

The composition is videos/NAME/hyperframes/index.html. Before every run this copies what the page loads
into videos/NAME/hyperframes/lib/: the narration's timings and audio, the typeset equations, the fonts and
narrated.js. README.md in this folder says how the page is written.
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "engine"))
import gates  # noqa: E402
import mux  # noqa: E402

VERSION = "0.10.17"
ENV = dict(os.environ, HYPERFRAMES_NO_TELEMETRY="1")      # HyperFrames reports usage to its makers unless this is set


def hf(*args, **kw):
    if not shutil.which("npx"):
        raise SystemExit("Node is not installed. Run: ./video styles setup hyperframes")
    return subprocess.run(["npx", "--yes", f"hyperframes@{VERSION}", *args], env=ENV, **kw)


def timeline(folder):
    f = folder / "timeline.js"
    if not f.exists():
        raise SystemExit(f'no timeline.js in {folder}: run "./video voice {folder.name}" first')
    return json.loads(f.read_text().split("=", 1)[1].rstrip().rstrip(";"))


def prepare(folder):
    """Check the composition is there and fill its lib/ folder. Returns the composition folder."""
    comp = folder / "hyperframes"
    if not (comp / "index.html").exists():
        raise SystemExit(f"no {comp / 'index.html'}: in this style the pictures are one web page. styles/hyperframes/README.md shows how to write it")
    lib = comp / "lib"
    lib.mkdir(exist_ok=True)
    if (folder / "math.json").exists():
        subprocess.run(["node", str(ROOT / "engine" / "tex.mjs"), str(folder)], check=True, stdout=subprocess.DEVNULL)
    shutil.copy(folder / "timeline.js", lib)
    shutil.copy(folder / "audio" / "narration.wav", lib)
    shutil.copy(HERE / "narrated.js", lib)
    (lib / "math.js").write_text((folder / "math.js").read_text() if (folder / "math.js").exists() else "window.MATH = {};\n")
    for font in (ROOT / "engine" / "fonts").glob("*.ttf"):
        shutil.copy(font, lib)
    return comp


def moments(tl):
    """Late in each sentence, when what it names is on screen: the same moments the contact sheets show."""
    return [(cid, c["start"] + (c["end"] - c["start"]) * 0.92) for cid, c in tl["cues"].items()]


def check(comp, tl):
    """HyperFrames' own check at every sentence: lint, text off the frame or hidden, contrast. Returns the list of faults."""
    at = ",".join(f"{t:.2f}" for _, t in moments(tl))
    p = hf("check", "--json", "--no-cache", "--at", at, str(comp), capture_output=True, text=True)
    try:
        report = json.loads(p.stdout[p.stdout.index("{"):])
    except ValueError:
        raise SystemExit("HyperFrames did not run. Try: ./video styles setup hyperframes\n" + (p.stderr or p.stdout)[-600:])
    faults = []
    for part, body in report.items():
        if isinstance(body, dict):
            for f in body.get("findings", []):
                if f.get("severity") in ("error", "warning"):
                    when = f" at {f['time']:.1f} s" if isinstance(f.get("time"), (int, float)) else ""
                    faults.append(f"{part}{when}: {f.get('selector') or ''} {f.get('message') or f.get('code')}".strip())
    return faults


def checked(folder):
    tl = timeline(folder)
    comp = prepare(folder)
    faults = check(comp, tl)
    if faults:
        print(f"HyperFrames' check found {len(faults)} things in {comp / 'index.html'}:")
        for f in faults[:40]:
            print("  " + f)
    return tl, comp, faults


def sheets(folder):
    """One frame for every sentence, on the same contact sheets the other styles get."""
    tl, comp, faults = checked(folder)
    if faults:
        gates.record(folder, "sheets", False, f"HyperFrames' check found {len(faults)} faults; the first: {faults[0]}", "picture")
        return 1
    shots, frames = folder / "out" / "hyperframes-shots", folder / "out" / "hyperframes-frames"
    for d in (shots, frames):
        shutil.rmtree(d, ignore_errors=True)
    frames.mkdir(parents=True)
    ids = moments(tl)
    hf("snapshot", "--no-end", "--at", ",".join(f"{t:.2f}" for _, t in ids), "-o", str(shots), str(comp), check=True, stdout=subprocess.DEVNULL)
    pngs = sorted(shots.glob("frame-*.png"))
    if len(pngs) != len(ids):
        raise SystemExit(f"HyperFrames made {len(pngs)} frames for {len(ids)} sentences")
    for (cid, _), png in zip(ids, pngs):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(png), "-vf", "scale=960:540:flags=lanczos", "-q:v", "3", str(frames / f"{cid}.jpg")], check=True)
    r = subprocess.run(["node", str(ROOT / "engine" / "sheet.mjs"), str(folder)], env=dict(os.environ, FRAMES=str(frames)))
    for d in (shots, frames):
        shutil.rmtree(d, ignore_errors=True)
    n = len(ids)
    gates.record(folder, "sheets", r.returncode == 0, f"{n} sentences on {-(-n // 12)} sheets in out/sheets; HyperFrames' check of layout and contrast passed at every sentence; the sheets still have to be looked at", "picture")
    return r.returncode


def picture(comp, out, *more):
    p = hf("render", "--quiet", *more, "-o", str(out), str(comp))
    if p.returncode != 0 or not Path(out).exists():
        raise SystemExit("HyperFrames stopped; the message above says why")
    return out


def render(folder):
    tl, comp, faults = checked(folder)
    if faults:
        gates.record(folder, "render", False, f"HyperFrames' check found {len(faults)} faults; the first: {faults[0]}", "picture")
        return 1
    pic = picture(comp, folder / "out" / "hyperframes-picture.mp4")
    r = mux.finish(folder, pic, "motion graphics", tl["duration"], "the composition takes its length from the narration when index.html loads lib/narrated.js")
    pic.unlink(missing_ok=True)
    return r


def preview(out):
    """The same moment of the example that the other styles' previews show."""
    import styles
    a, b = styles.moment()
    ex = ROOT / "examples" / "pendulum"
    pic = picture(prepare(ex), ex / "out" / "hyperframes-clip.mp4", "--start", str(a), "--end", str(b))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(pic), "-vf", "scale=960:540:flags=lanczos",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "24", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", str(out)], check=True)
    pic.unlink(missing_ok=True)
    print(f"wrote {out} ({Path(out).stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    if sys.argv[1] == "--preview":
        sys.exit(preview(Path(sys.argv[2]).resolve()))
    if sys.argv[1] == "--sheets":
        sys.exit(sheets(Path(sys.argv[2]).resolve()))
    sys.exit(render(Path(sys.argv[1]).resolve()))
