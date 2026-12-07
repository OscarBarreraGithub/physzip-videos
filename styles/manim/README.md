# The Manim style

The look of 3Blue1Brown's videos: mathematical objects that are written on, moved and transformed. The
pictures are drawn by [Manim Community Edition](https://github.com/ManimCommunity/manim), which grew out
of the [Manim](https://github.com/3b1b/manim) that Grant Sanderson wrote for 3Blue1Brown. Equations are
typeset with [Typst](https://github.com/typst/typst), so no LaTeX installation is needed.

    ./video styles setup manim      installs Manim into styles/manim/.venv (once)

Set `"style": "manim"` in `video.json`. The script, the review, the voice and the listening checks are
the same as for every style. The pictures are one Manim scene, `videos/NAME/manim/scenes.py`, with a
class `Video(Narrated)`. `narrated.py` in this folder gives it the narration's clock:

    self.at("3.1", lead=0.4)                  hold until 0.4 s before sentence 3.1
    self.at_word("3.2", "square", lead=0.3)   hold until just before a word is spoken
    self.clock()                              the narration time, inside always_redraw
    self.to_end()                             hold the last picture to the end

`examples/pendulum/manim/scenes.py` is a complete example. Build it with `STYLE=manim ./video sheet pendulum`
and `STYLE=manim ./video render pendulum`.

## Limits

- The layout audit does not read Manim scenes. The adapter does one check of its own: text that reaches
  past the edge of the frame stops the render, with the text and the time. Text that overlaps other text,
  or that is too small, shows only on the contact sheets, so look at every sheet. The report says this.
- If an animation runs past the next cue by more than 0.3 s, the render stops and names the cue.
- It has been used for the example and for no full-length video yet.
