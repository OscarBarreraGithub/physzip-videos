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

These hold for every video. The audit and the second look at the frames test them.

- **Each thing appears on the word that names it.** Use `cw`. A picture that arrives early gives the
  point away, and one that arrives late is not looked at.
- **One idea on screen at a time.** At most about twelve pieces of text, usually far fewer.
- **Frame 0 is the thumbnail.** Start with the title card, not an empty frame.
- **Everything can be read.** Keep inside `SAFE` (120 to 1800 across, 150 to 1010 down). An equation
  that is read has letters about 44 px high and labels about 28 px. If it does not fit, split it or show
  the part that matters. Do not shrink it to fit.
- **Words that are shown and not spoken need time to be read:** half a second, and three tenths of a
  second for each word.
- **An equation stands still while it is read.** Movement is the action the sentence names. Nothing
  drifts or pulses to keep the frame busy.
- **A colour means the same thing in every scene, and so does a symbol.**
- **Every equation and every number on screen is the paper's.** Compare each one with `paper/paper.tex`
  sign for sign, index for index. A number that is drawn is in the notes with its source.
- **On-screen words follow the script's style rules.** The linter reads them too.
- **A figure from the paper carries its figure number and the paper** (`credit`).
- **The last frame is the paper's card:** title, authors, arXiv number and version, and one line that
  says who made the video. `paperCard(alpha, { note: 'A machine-made explainer. The authors of the paper
  did not make it. The voice is synthetic.' })`. When an author directed the video, say that instead.

## Techniques

Ways of drawing that help some papers and some viewers. They are in `skills/`, and the choice among them
is yours: `skills/equations.md` for lighting up a term or walking through a derivation,
`skills/diagrams.md` for Feynman and Penrose diagrams, `skills/figures.md` for the paper's own figures,
`skills/manim/` for the Manim style. A few more that are often useful:

- Show where before how. Before a mechanism, show which part of the whole picture it belongs to.
- At levels g and a, say a thing plainly before showing its equation.
- Spell out on screen an abbreviation this viewer may not know, the first time it is spoken. That costs
  no narration time.
- Cover the words and look again. If the pictures alone no longer tell the story, the scene is only
  decorated text.

The level decides what is explained. A viewer in the field is not shown what a standard symbol means.

## Drawing functions (engine/lib.js)

| | |
|---|---|
| timing | `cs ce cw`, `appear(t, at, dur)`, `seg(t, a, b)`, `eio`, `lerp`, `clamp`, `pulse` |
| text | `text`, `note` (italic remark), `kicker` (small capitals label), `wrap`, `paperCard` (title card) |
| mathematics | `math(id, x, y, size, color, alpha)` for an entry of `math.json`, `mathSize`; `mathPart(id, part, x, y, size, color, alpha)` for one named part, written `\\part{name}{...}` in `math.json` |
| shapes | `lineP`, `arrow`, `curveP`, `poly`, `circle`, `dot`, `box`, `card`, `chip`, `tick`, `cross` |
| graphs | `graph({x, y, w, h, x0, x1, y0, y1})`, `axes`, `plot` |
| particle lines | `propagator(kind, ax, ay, bx, by, u)` with kind `fermion`, `photon`, `gluon`, `scalar`, `ghost`, `plain` or `double`; `bend` makes the two halves of a loop; `vertex`, `blob` |
| spacetime | `nullGrid(cx, cy, s)` turns null coordinates (u, v) into screen points for a Penrose diagram; `region` fills an area, `wavy` draws a singularity |
| the paper's figures | `asset(id, src)`, then `figure(id, x, y, w, alpha, {crop, reveal, credit})`. It returns `at(fx, fy)`, which places a mark at a point of the figure |
| other pictures | `image(id, x, y, w)` |
| decoration | `decor(() => { ... })` draws something that is part of the picture and is not there to be read (a thumbnail, a frame in the distance). The audit leaves its text out |

Equations go in `math.json` as TeX. The paper's own macros can go in its `_preamble` entry.

Every line function takes a fraction `u` from 0 to 1 and draws that much of the line, so a diagram can be
drawn one line at a time as the narration names each part.

A figure from the paper is in `paper/figures/` when the authors uploaded it as a file. A figure that has
no file (one drawn inside the TeX, or any figure of a paper that came as a PDF only) is cut from the page:

    ./video figure NAME                     the pages that carry a figure caption
    ./video figure NAME 12                  page 12 with a grid, to read the box off
    ./video figure NAME 12 0.2 0.1 0.8 0.4 fig3     cut that box into paper/figures/fig3.png

`reveal: [0, 0, f, 1]` shows the left fraction `f` of a figure, which wipes a plot in along its axis.
`crop` shows one panel. Marks go on top with `at`: a circle on the point being discussed, an arrow, a
label. Every figure from the paper carries its figure number and the paper in `credit`.

## Looking at the result

You cannot watch the video, so two tools look for you.

    ./video sheet NAME       one frame for every sentence, twelve to a sheet. Open every sheet.
    ./video audit NAME       measures four frames a second

The audit reports text off the frame, text over other text, text too small or too faint to read, text
shown for less time than it takes to read, a screen that is empty or unchanged for too long, and too
much text at once. Fix every error. A warning that is intended can be listed in `audit_allow` in `video.json`.

    ./video stills NAME "3.1@0.9,7.2@0.5"     full-size frames (GRID=1 adds a coordinate grid)

## Styles

`"style"` in `video.json` picks the look. Everything above is for Slate, the default. The Manim, motion
graphics and whiteboard styles are each written in another project's tool, with their own scene file
and their own checks. See styles/README.md.
