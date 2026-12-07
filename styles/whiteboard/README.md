# The whiteboard style

Handwriting and hand-drawn figures that appear on a whiteboard as the narrator speaks. The pictures are
drawn by [handanim](https://github.com/subroy13/handanim) (Subhrajyoty Roy, MIT), a Python library that
sketches shapes and text stroke by stroke with Cairo.

    ./video styles setup whiteboard      installs handanim into styles/whiteboard/.venv (once)

Set `"style": "whiteboard"` in `video.json`. The script, the review, the voice and the listening checks
are the same as for every style. The pictures are one file, `videos/NAME/whiteboard/scenes.py`, with a
function `build(b)`. `board.py` in this folder gives it the board and the narration's clock:

    b.write("the period", 110, 220, at=b.cw("4.1", "period") - 0.6, size=220, color=BLUE)    handwriting
    b.draw(Line((1080, 70), (1840, 70)), at=0.1)                    any handanim drawable, sketched
    b.equation("period", 960, 430, height=300, at=b.cs("7.1"))      an equation from math.json
    b.moving(lambda t: pendulum(1280, 70, 600, 0.08 * math.cos(math.pi * t)), start, end)    changes with time
    b.wipe(b.cs("2.1") - 0.45)                                      rub the board clean for the next section

The frame is 1920 by 1080 with the origin at the top left. `b.cs("3.1")` is the start of a sentence,
`b.ce("3.1")` its end, `b.cw("3.2", "word")` the moment a word is spoken. What is written stays until the
next `b.wipe()`. `examples/pendulum/whiteboard/scenes.py` is a complete example. Build it with
`STYLE=whiteboard ./video sheet pendulum` and `STYLE=whiteboard ./video render pendulum`.

## Things to know

- The handwriting has tall capitals and small lower-case letters, which come out about a quarter of
  `size` tall. Use 100 for body text and 170 or more for a heading. Under 70 is refused as too small.
- Writing takes time. Start a line a few tenths of a second before its word is spoken.
- Equations are typeset by MathJax and drawn symbol by symbol, so they are exact and they are not
  handwritten. handanim's own `Math` drops symbols such as pi and the root sign in its handwriting font.
  Do not use it.
- handanim ships one font, `backstay`, that is licensed for personal use only. `b.write` always uses
  `feasibly`, which is free for any use.

## What is checked

Before anything is drawn, the board checks every piece of text and every equation: off the frame, lying
over other text while both are on the board, or too small. A fault stops the build with the words and
the time. Then `./video sheet` makes one frame for each sentence on the usual contact sheets.

## Limits

- The check does not measure drawings. A figure that crosses text only shows on the contact sheets.
- It has been used for the example and for no full-length video yet. The example renders in about its
  own length on four cores.
