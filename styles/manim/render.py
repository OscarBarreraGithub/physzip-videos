"""The Manim style: render a video's Manim scene and add its narration and captions.

Usage: PY -I styles/manim/render.py videos/NAME             the mp4               (./video render NAME)
       PY -I styles/manim/render.py --sheets videos/NAME    the contact sheets    (./video sheet NAME)
       PY -I styles/manim/render.py --preview OUT.mp4       this style's three-second preview clip

Manim runs from styles/manim/.venv, which ./video styles setup manim makes. The scene file is
videos/NAME/manim/scenes.py and its class is Video; narrated.py says how it is timed to the voice.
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


def manim_bin():
    local = HERE / ".venv" / "bin" / "manim"
    if local.exists():
        return str(local)
    if shutil.which("manim"):
        return shutil.which("manim")
    raise SystemExit("Manim is not installed for this style. Run: ./video styles setup manim")


def timeline(folder):
    f = folder / "timeline.js"
    if not f.exists():
        raise SystemExit(f'no timeline.js in {folder}: run "./video voice {folder.name}" first')
    return json.loads(f.read_text().split("=", 1)[1].rstrip().rstrip(";"))


def run_manim(folder, media, draft=False):
    scene = folder / "manim" / "scenes.py"
    if not scene.exists():
        raise SystemExit(f"no {scene}: in the Manim style the pictures are a Manim scene. styles/manim/README.md shows how to write it")
    env = dict(os.environ, PYTHONPATH=str(HERE) + os.pathsep + os.environ.get("PYTHONPATH", ""))
    size = ["-ql", "--fps", "10", "-r", "960,540"] if draft else ["-qh", "--fps", "30", "-r", "1920,1080"]
    shutil.rmtree(media, ignore_errors=True)
    p = subprocess.run([manim_bin(), "render", *size, "--media_dir", str(media), "--disable_caching", "--progress_bar", "none", "-v", "WARNING",
                        "-o", "picture.mp4", str(scene), "Video"], env=env, cwd=str(scene.parent))
    found = sorted(Path(media).rglob("picture.mp4"), key=lambda f: f.stat().st_mtime)
    if p.returncode != 0 or not found:
        raise SystemExit("Manim stopped; the message above names the line of scenes.py")
    return found[-1]


def render(folder):
    tl = timeline(folder)
    pic = run_manim(folder, folder / "out" / "manim-media")
    r = mux.finish(folder, pic, "Manim", tl["duration"], "end construct() with self.to_end()")
    shutil.rmtree(folder / "out" / "manim-media", ignore_errors=True)
    return r


def sheets(folder):
    """A quick small render, one frame from it for every sentence, and the same contact sheets the other styles get."""
    tl = timeline(folder)
    media, frames = folder / "out" / "manim-draft", folder / "out" / "manim-frames"
    pic = run_manim(folder, media, draft=True)
    shutil.rmtree(frames, ignore_errors=True)
    frames.mkdir(parents=True)
    for cid, c in tl["cues"].items():
        t = c["start"] + (c["end"] - c["start"]) * 0.92
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", str(pic), "-frames:v", "1", "-q:v", "3", str(frames / f"{cid}.jpg")], check=True)
    r = subprocess.run(["node", str(ROOT / "engine" / "sheet.mjs"), str(folder)], env=dict(os.environ, FRAMES=str(frames)))
    shutil.rmtree(media, ignore_errors=True)
    shutil.rmtree(frames, ignore_errors=True)
    n = len(tl["cues"])
    gates.record(folder, "sheets", r.returncode == 0, f"{n} sentences on {-(-n // 12)} sheets in out/sheets, from a quick render of the Manim scene; they still have to be looked at", "picture")
    return r.returncode


def preview(out):
    """The same moment of the example that the other styles' previews show."""
    sys.path.insert(0, str(ROOT / "engine"))
    import styles
    a, b = styles.moment()
    ex = ROOT / "examples" / "pendulum"
    pic = run_manim(ex, ex / "out" / "manim-media")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", str(pic), "-vf", "scale=960:540:flags=lanczos",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "24", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", str(out)], check=True)
    shutil.rmtree(ex / "out" / "manim-media", ignore_errors=True)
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
