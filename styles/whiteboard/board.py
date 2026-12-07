"""A whiteboard timed to the narration, drawn by handanim.

A video's pictures are one file, videos/NAME/whiteboard/scenes.py, with one function:

    from board import *

    def build(b):
        b.write("same time for every swing", 110, 120, at=b.cw("1.1", "same"), size=150, color=BLUE)
        b.draw(Line((1100, 80), (1820, 80)), at=0.2)
        b.moving(lambda t: pendulum(1300, 80, 560, 0.08 * math.cos(math.pi * t)), start=0, end=b.cs("2.1"))
        b.wipe(b.cs("2.1") - 0.4)                      # clean the board for the next section
        b.equation("period", 960, 420, height=300, at=b.cs("7.1"))

The frame is 1920 by 1080 with the origin at the top left. Sentence ids are the ones every other tool uses:
b.cs("3.2") is the start of a sentence, b.ce("3.2") its end, b.cw("3.2", "word") the moment a word is spoken.
Everything written stays until the next b.wipe(). Text that leaves the frame, or that lies over other text,
stops the build with the words and the time.

This file runs inside styles/whiteboard/.venv (./video styles setup whiteboard):
    python board.py videos/NAME --video OUT.mp4 [--from A --to B]
    python board.py videos/NAME --frames DIR         one jpg for every sentence
"""
import importlib.util
import json
import math  # noqa: F401  (scene files use it)
import re
import sys
from pathlib import Path

from handanim import *  # noqa: F401,F403  (scene files do `from board import *`)
from handanim import (CustomTimeDrawable, DrawableGroup, Eraser, FadeOutAnimation, FillStyle, Line, Circle, Scene,
                      SketchAnimation, StrokeStyle, Text, VectorSVG)

W, H, FPS = 1920, 1080, 30
BOARD = (0.985, 0.98, 0.965)
INK, BLUE, RED, GREEN = (0.13, 0.14, 0.17), (0.13, 0.31, 0.76), (0.80, 0.22, 0.16), (0.10, 0.50, 0.32)


def pen(color=INK, width=4):
    return StrokeStyle(color=color, width=width)


def pendulum(px, py, length, angle, color=RED, r=36):
    """A string from (px, py) and a weight on its end, at `angle` radians from straight down."""
    bx, by = px + length * math.sin(angle), py + length * math.cos(angle)
    return DrawableGroup([Line((px, py), (bx, by), stroke_style=pen()), Circle((bx, by), r, stroke_style=pen(color), fill_style=FillStyle(color=color, hachure_gap=8))])


class Board:
    def __init__(self, folder):
        self.folder = Path(folder)
        f = self.folder / "timeline.js"
        if not f.exists():
            raise SystemExit(f'no timeline.js in {self.folder}: run "./video voice {self.folder.name}" first')
        self.tl = json.loads(f.read_text().split("=", 1)[1].rstrip().rstrip(";"))
        self.duration = self.tl["duration"]
        m = self.folder / "math.js"
        self.math = json.loads(m.read_text().split("=", 1)[1].rstrip().rstrip(";")) if m.exists() else {}
        self.scene = Scene(width=W, height=H, fps=FPS, background_color=BOARD)
        self.on = []        # what is on the board now: (drawable, time it appeared, label or None)
        self.texts = []     # (label, bbox, from, to) of every piece of text, for the layout check
        self.faults = []

    # ---- the narration's clock ----
    def cue(self, cid):
        if cid not in self.tl["cues"]:
            raise SystemExit(f"no sentence {cid} in the narration")
        return self.tl["cues"][cid]

    def cs(self, cid):
        return self.cue(cid)["start"]

    def ce(self, cid):
        return self.cue(cid)["end"]

    def cw(self, cid, word, nth=1):
        c = self.cue(cid)
        toks = re.findall(r"[A-Za-z0-9'’]+", c["text"])
        hits = [i for i, t in enumerate(toks) if t.lower() == str(word).lower()]
        if len(hits) < nth:
            raise SystemExit(f'sentence {cid} has no word "{word}": {c["text"]}')
        i = hits[nth - 1]
        if c.get("w") and i < len(c["w"]):
            return c["w"][i]
        return c["start"] + (c["end"] - c["start"]) * sum(len(t) + 1 for t in toks[:i]) / sum(len(t) + 1 for t in toks)

    # ---- drawing ----
    def _keep(self, d, at, label=None):
        box = d.get_bbox()
        if label is not None:
            if box.min_x < 0 or box.min_y < 0 or box.max_x > W or box.max_y > H:
                self.faults.append(f'at {at:.1f} s, off the frame: "{label}"')
            self.texts.append([label, box, at, self.duration])
        self.on.append((d, at, len(self.texts) - 1 if label is not None else None))
        return d

    def draw(self, drawable, at, duration=0.8):
        """Sketch any handanim drawable at time `at`."""
        self.scene.add(SketchAnimation(start_time=max(0, at), duration=duration), drawable)
        return self._keep(drawable, at)

    def write(self, text, x, y, at, size=100, color=INK, anchor="left", duration=None):
        """Handwriting. (x, y) is the top left corner of the words, or the middle of their top edge with anchor="center".
        The small letters come out about a quarter of `size` tall: 100 is body text, 170 a heading, and under 70 is too small."""
        d = Text(text, position=(0, 0), font_size=size, font_name="feasibly", stroke_style=pen(color, max(3, size / 28)))
        box = d.get_bbox()
        d = d.translate(x - ((box.min_x + box.max_x) / 2 if anchor == "center" else box.min_x), y - box.min_y)
        if size < 70:
            self.faults.append(f'at {at:.1f} s, too small to read (size {size}): "{text}"')
        self.scene.add(SketchAnimation(start_time=max(0, at), duration=duration or min(1.4, 0.3 + 0.035 * len(text))), d)
        return self._keep(d, at, text)

    def equation(self, name, x, y, height, at, color=INK, duration=1.4):
        """An equation from math.json, typeset by MathJax and drawn symbol by symbol, centred on (x, y)."""
        if name not in self.math:
            raise SystemExit(f"no equation called {name} in math.json")
        svg = re.sub(r"<rect\b[^>]*?/?>(</rect>)?", _rect_as_path, self.math[name]["svg"])     # handanim misdraws <rect>
        d = VectorSVG.from_svg_string(svg, position=(0, 0), stroke_style=pen(color, 0.6), fill_style=FillStyle(color=color, fill_pattern="solid"))
        box = d.get_bbox()
        k = height / (box.max_y - box.min_y)
        d = d.scale(k, k).center_at(x, y)
        self.scene.add(SketchAnimation(start_time=max(0, at), duration=duration), d)
        return self._keep(d, at, f"equation {name}")

    def moving(self, fn, start, end):
        """A drawing that changes with time: fn(t) returns a drawable, t in seconds of narration. It is gone after `end`."""
        last = end - 0.5 / FPS
        self.scene.add(CustomTimeDrawable(lambda t, progress: fn(t) if t < last else DrawableGroup([]), duration=end - start, start_time=start))

    def wipe(self, at, duration=0.5):
        """Clean the board: everything drawn so far is rubbed out, ending at `at` + duration."""
        if self.on:
            self.scene.add(SketchAnimation(start_time=at, duration=duration), Eraser([d for d, _, _ in self.on], background_color=BOARD))
            for d, _, i in self.on:
                self.scene.add(FadeOutAnimation(start_time=at + duration * 0.6, duration=duration * 0.4), d)
                if i is not None:
                    self.texts[i][3] = at
        self.on = []

    def check(self):
        live = [t for t in self.texts]
        for i, (a, ba, a0, a1) in enumerate(live):
            for b, bb, b0, b1 in live[i + 1:]:
                if min(a1, b1) - max(a0, b0) > 0.2 and min(ba.max_x, bb.max_x) - max(ba.min_x, bb.min_x) > 6 and min(ba.max_y, bb.max_y) - max(ba.min_y, bb.min_y) > 6:
                    self.faults.append(f'at {max(a0, b0):.1f} s, "{a}" lies over "{b}"')
        if self.faults:
            raise SystemExit("the layout check found:\n" + "\n".join("  " + f for f in self.faults))


def _rect_as_path(m):
    a = dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(0)))
    x, y, w, h = (float(a.get(k, 0)) for k in ("x", "y", "width", "height"))
    return f'<path d="M{x} {y}h{w}v{h}h{-w}Z"/>'


def main(argv):
    folder = Path(argv[0]).resolve()
    src = folder / "whiteboard" / "scenes.py"
    if not src.exists():
        raise SystemExit(f"no {src}: in the whiteboard style the pictures are one Python file. styles/whiteboard/README.md shows how to write it")
    spec = importlib.util.spec_from_file_location("scenes", src)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    b = Board(folder)
    mod.build(b)
    b.check()
    if argv[1] == "--frames":
        out = Path(argv[2])
        out.mkdir(parents=True, exist_ok=True)
        for cid, c in b.tl["cues"].items():
            b.scene.render_frame(c["start"] + (c["end"] - c["start"]) * 0.92, out / f"{cid}.png")
    else:
        b.scene.render(argv[2], max_length=b.duration, workers=4)


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    if len(sys.argv) < 4:
        raise SystemExit(__doc__)
    import board  # so that scene files and this file share one module
    board.main(sys.argv[1:])
