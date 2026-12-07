"""The whiteboard style: draw a video's whiteboard scene with handanim and add its narration and captions.

Usage: PY -I styles/whiteboard/render.py videos/NAME             the mp4               (./video render NAME)
       PY -I styles/whiteboard/render.py --sheets videos/NAME    the contact sheets    (./video sheet NAME)
       PY -I styles/whiteboard/render.py --preview OUT.mp4       this style's three-second preview clip

handanim runs from styles/whiteboard/.venv, which ./video styles setup whiteboard makes. The scene file is
videos/NAME/whiteboard/scenes.py; board.py in this folder says how it is written and timed to the voice.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "engine"))
import gates  # noqa: E402
import mux  # noqa: E402


def board(folder, *args):
    """Run board.py in the style's own Python. It checks the layout before it draws anything."""
    py = HERE / ".venv" / "bin" / "python"
    if not py.exists():
        raise SystemExit("handanim is not installed for this style. Run: ./video styles setup whiteboard")
    if (folder / "math.json").exists():
        subprocess.run(["node", str(ROOT / "engine" / "tex.mjs"), str(folder)], check=True, stdout=subprocess.DEVNULL)
    p = subprocess.run([str(py), "-I", str(HERE / "board.py"), str(folder), *args], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    if p.returncode != 0:
        lines = [x for x in p.stderr.splitlines() if "it/s]" not in x]
        raise SystemExit("\n".join(lines[-25:]) or "handanim stopped without a message")


def duration(folder):
    return json.loads((folder / "timeline.js").read_text().split("=", 1)[1].rstrip().rstrip(";"))["duration"]


def render(folder):
    pic = folder / "out" / "whiteboard-picture.mp4"
    board(folder, "--video", str(pic))
    r = mux.finish(folder, pic, "whiteboard", duration(folder))
    pic.unlink(missing_ok=True)
    return r


def sheets(folder):
    """One frame for every sentence, on the same contact sheets the other styles get."""
    frames = folder / "out" / "whiteboard-frames"
    shutil.rmtree(frames, ignore_errors=True)
    board(folder, "--frames", str(frames))
    n = 0
    for png in frames.glob("*.png"):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(png), "-vf", "scale=960:540:flags=lanczos", "-q:v", "3", str(png.with_suffix(".jpg"))], check=True)
        n += 1
    r = subprocess.run(["node", str(ROOT / "engine" / "sheet.mjs"), str(folder)], env=dict(__import__("os").environ, FRAMES=str(frames)))
    shutil.rmtree(frames, ignore_errors=True)
    gates.record(folder, "sheets", r.returncode == 0, f"{n} sentences on {-(-n // 12)} sheets in out/sheets; the style's check of the text passed; the sheets still have to be looked at", "picture")
    return r.returncode


def preview(out):
    """The same moment of the example that the other styles' previews show."""
    import styles
    a, b = styles.moment()
    ex = ROOT / "examples" / "pendulum"
    pic = ex / "out" / "whiteboard-picture.mp4"
    board(ex, "--video", str(pic))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", str(pic), "-vf", "scale=960:540:flags=lanczos",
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
