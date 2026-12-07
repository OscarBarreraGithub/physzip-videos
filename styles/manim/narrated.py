"""Time a Manim scene to a video's narration.

In the Manim style the pictures of a video are one Manim scene, videos/NAME/manim/scenes.py:

    from narrated import *

    class Video(Narrated):
        folder = __file__                          # the video folder is found from this file's place

        def construct(self):
            title = Text("Why a pendulum keeps time", font=SERIF)
            self.add(title)                        # on screen in frame 0
            self.at("1.2")                         # hold until sentence 1.2 starts
            self.play(FadeOut(title), run_time=0.5)
            eq = MathTypst("T = 2 pi sqrt(L / g)")
            self.at_word("3.2", "two", lead=0.3)   # hold until 0.3 s before the word "two" of sentence 3.2
            self.play(Write(eq), run_time=1.2)
            self.to_end()                          # hold the last picture to the end of the narration

`./video render NAME` renders the class called Video and adds the narration and the captions.
Sentence ids are the ones every other tool uses: cs("3.2") is the start of a sentence, ce("3.2") its end,
cw("3.2", "word") the moment a word is spoken. self.clock() is the narration time inside an updater.

Text that reaches past the edge of the frame stops the render at the end, with the text and the time.

at() and at_word() will not go back in time. When an animation has run more than `late` seconds past the
next cue, the render stops and names the cue, so that the picture cannot drift behind the voice unnoticed.
"""
import json
import re
from pathlib import Path

import manimpango
from manim import *  # noqa: F401,F403  (scene files do `from narrated import *`)
from manim import Scene, ValueTracker, config

config.frame_rate = 30
config.pixel_width, config.pixel_height = 1920, 1080
config.background_color = "#101014"

# colours by role, after the 3Blue1Brown palette: what is pointed at, the result, a second thing, quiet text
ACCENT, KEY, SECOND, QUIET = "#58C4DD", "#FFFF00", "#83C167", "#8a8a8a"
SERIF, SANS = "Newsreader", "Figtree"
for _f in sorted((Path(__file__).resolve().parent.parent.parent / "engine" / "fonts").glob("*.ttf")):
    manimpango.register_font(str(_f))   # the fonts the other styles use, so that a Manim video matches them


class Narrated(Scene):
    folder = None   # set to __file__ in the scene file
    _tl = None

    def setup(self):
        self._clock = ValueTracker(0)
        self._clock.add_updater(lambda m, dt: m.increment_value(dt))
        self.add(self._clock)

    def play(self, *args, **kwargs):
        super().play(*args, **kwargs)
        self._off_frame()

    def _off_frame(self):
        """Note any text that reaches past the edge of the frame. to_end() stops the render if there was any."""
        half_w, half_h = config.frame_width / 2 + 0.02, config.frame_height / 2 + 0.02
        kinds = tuple(k for k in (globals().get(n) for n in ("Text", "MarkupText", "MathTypst", "Typst", "MathTex", "Tex")) if k)
        stack = list(self.mobjects)
        while stack:
            m = stack.pop()
            if not isinstance(m, kinds):
                stack.extend(m.submobjects)
                continue
            if m.width and (m.get_left()[0] < -half_w or m.get_right()[0] > half_w or m.get_bottom()[1] < -half_h or m.get_top()[1] > half_h):
                name = str(getattr(m, "original_text", "") or getattr(m, "text", "") or type(m).__name__)[:60]
                getattr(self, "_off", None) is None and setattr(self, "_off", {})
                self._off.setdefault(name, self.now)

    def clock(self):
        """Narration time in seconds, for use inside always_redraw and other updaters."""
        return self._clock.get_value()

    @property
    def tl(self):
        if Narrated._tl is None:
            start = Path(self.folder).resolve()
            home = next((p for p in [start, *start.parents] if (p / "timeline.js").exists()), None)
            if home is None:
                raise SystemExit('no timeline.js above the scene file: run "./video voice NAME" first')
            Narrated._tl = json.loads((home / "timeline.js").read_text().split("=", 1)[1].rstrip().rstrip(";"))
        return Narrated._tl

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
        hits = [i for i, t in enumerate(toks) if t.lower() == word.lower()]
        if len(hits) < nth:
            raise SystemExit(f'sentence {cid} has no word "{word}"' + (f" #{nth}" if nth > 1 else "") + f": {c['text']}")
        i = hits[nth - 1]
        if c.get("w"):
            return c["w"][i]
        before, total = sum(len(t) + 1 for t in toks[:i]), sum(len(t) + 1 for t in toks)
        return c["start"] + (c["end"] - c["start"]) * before / total

    @property
    def now(self):
        return self.renderer.time

    def until(self, t, what="", late=0.3):
        """Hold the picture until narration time t."""
        gap = t - self.now
        if gap < -late:
            raise SystemExit(f"the picture is {-gap:.2f} s behind the narration at {what or f'{t:.2f} s'}: shorten what comes before it")
        if gap > 1 / config.frame_rate:
            self.wait(gap)

    def at(self, cid, lead=0.0, late=0.3):
        self.until(self.cs(cid) - lead, f"sentence {cid}", late)

    def at_word(self, cid, word, lead=0.0, nth=1, late=0.3):
        self.until(self.cw(cid, word, nth) - lead, f'"{word}" in sentence {cid}', late)

    def to_end(self):
        self.until(self.tl["duration"], "the end")
        off = getattr(self, "_off", None)
        if off:
            raise SystemExit("text runs off the frame (the frame is 14.2 wide and 8 high, centred on zero):\n" +
                             "\n".join(f'  at {t:.1f} s: "{name}"' for name, t in sorted(off.items(), key=lambda kv: kv[1])))
