# The paper's own figures

A figure from the paper can go on screen as it is, with marks on it. Every figure from the paper
carries its figure number and the paper on screen (`credit`).

## Getting the figure

`./video paper` puts every figure the authors uploaded as a file into `paper/figures/`, with the
captions in `paper/figures/figures.md`. A figure that has no file (one drawn inside the TeX, or any
figure of a paper that came as a PDF only) is cut from the page:

    ./video figure NAME                               the pages that carry a figure caption
    ./video figure NAME 21                            page 21 with a grid over it; open the picture and read the box off
    ./video figure NAME 21 0.19 0.07 0.43 0.29 fig4   cut that box into paper/figures/fig4.png

The box is `x0 y0 x1 y1` in fractions of the page. White margins are trimmed. Open the result and
check that the whole figure is there and the caption is not.

## Showing it (Slate)

    asset('fig4', 'paper/figures/fig4.png');          // at the top of the scene file

    const f = figure('fig4', 1010, 190, 560, alpha, { credit: 'Figure 4 of arXiv:1905.08255 (Penington)' });

The figure sits on a white plate, because figures are drawn for white paper. The other styles show the
same PNG with their own image call.

- **One panel.** `crop: [0.5, 0, 1, 1]` shows the right half.
- **Wiping a plot in.** `reveal: [0, 0, f, 1]` shows the left fraction `f`. Drive `f` from 0 to 1 while
  the sentence describes the curve, and the plot fills in along its axis.
- **Marks.** `f.at(fx, fy)` is a point of the figure in the figure's own fractions. Put a circle on the
  point the sentence is about, an arrow to it, and a label beside it:

      const [x, y] = f.at(0.464, 0.26);
      circle(x, y, 26, COL.orange, a, 4);
      arrow(880, 330, x - 34, y, u, { color: COL.orange, lw: 3 });
      note('the quantum extremal surface', 870, 300, a, { color: COL.orange, align: 'right' });

  To find the fractions, render one still with the grid (`GRID=1 ./video stills NAME "3.1@0.9"`), look,
  and adjust. Do not guess them.
- **Several steps.** Bring marks in one at a time, each on the word that names it. A figure with four
  marks arriving over twenty seconds holds attention better than four figures.

## When to use the figure and when to redraw

Use the paper's figure when it is the result: a plot of data or of a computed curve, a phase diagram,
a diagram the authors drew with care. Redraw (diagrams.md) when the video has to build the picture in
steps, move something on it, or show it at a size where the paper's lettering cannot be read.

A figure with small lettering is shown large, or one panel at a time. If its axis labels still cannot
be read at 1080p, say in the narration what the axes are.

## From

`figure`, `./video figure` and this page are ours.
