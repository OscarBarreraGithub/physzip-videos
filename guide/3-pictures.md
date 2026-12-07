# 3. Pictures

A video is a list of scenes drawn on a 1920 by 1080 canvas, timed from the narration. Each section of the
script has a file in `videos/NAME/scenes/`. Files load in name order; `00_shared.js` holds helpers.
`examples/pendulum/scenes/` is a complete small example.

## A scene

    {
      scene(1, 1, t => {                       // drawn during section 1 (sections count from 0)
        const a = appear(t, cs('2.1') - 0.4);  // fades in just before sentence 2.1
        math('period', 960, 500, 110, COL.ink, a);
        note('for small swings', 960, 760, appear(t, cw('2.2', 'small') - 0.3), { align: 'center' });
      });
    }

`t` is the time in seconds. `cs('2.1')` and `ce('2.1')` are the start and end of a sentence, and
`cw('2.2', 'small')` is the moment the word "small" is spoken in sentence 2.2, measured from the audio.

## Rules

- **Each thing appears on the word that names it.** Use `cw`. A picture that arrives early gives the
  point away, and one that arrives late is not looked at.
- **One idea on screen at a time.** At most about twelve pieces of text, usually far fewer.
- **Frame 0 is the thumbnail.** Start with the title card, not an empty frame.
- **Say it plainly before showing the equation.** Then show the equation and point at its parts.
- **Keep one example and one set of colours through the video.** A colour means the same thing in every scene.
- **Keep inside `SAFE`** (120 to 1800 across, 150 to 1010 down). Use `mathSize(id, size)` to place labels
  around an equation.
- **On-screen words follow the script's style rules.** The linter reads them too.
- **Something should move at least every five seconds.**

## Drawing functions (engine/lib.js)

| | |
|---|---|
| timing | `cs ce cw`, `appear(t, at, dur)`, `seg(t, a, b)`, `eio`, `lerp`, `clamp`, `pulse` |
| text | `text`, `note` (italic remark), `kicker` (small capitals label), `wrap`, `paperCard` (title card) |
| mathematics | `math(id, x, y, size, color, alpha)` for an entry of `math.json`, `mathSize` |
| shapes | `lineP`, `arrow`, `curveP`, `poly`, `circle`, `dot`, `box`, `card`, `chip`, `tick`, `cross` |
| graphs | `graph({x, y, w, h, x0, x1, y0, y1})`, `axes`, `plot` |
| images | `asset(id, src)`, `image(id, x, y, w)` for a figure from the paper, when its licence allows |

Equations go in `math.json` as TeX. The paper's own macros can go in its `_preamble` entry.

## Looking at the result

You cannot watch the video, so two tools look for you.

    ./video sheet NAME       one frame for every sentence, twelve to a sheet. Open every sheet.
    ./video audit NAME       measures four frames a second

The audit reports text off the frame, text over other text, text too small or too faint to read, text
shown for less time than it takes to read, a screen that is empty or unchanged for too long, and too
much text at once. Fix every error. A warning that is intended can be listed in `audit_allow` in `video.json`.

    ./video stills NAME "3.1@0.9,7.2@0.5"     full-size frames (GRID=1 adds a coordinate grid)

## Styles

`"style"` in `video.json` picks the look. The same scene files work in the four canvas styles. The Manim
style has its own scene file. See styles/README.md.
