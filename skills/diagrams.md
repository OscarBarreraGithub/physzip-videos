# Diagrams of our field

No repository we read says anything about Feynman diagrams, Penrose diagrams or index notation. This
page is ours. It is short and it grows from lessons: when a physicist corrects a diagram in a video,
the correction belongs here.

Follow the paper's conventions. If the paper draws time upward, or uses a dashed line for a ghost, the
video does the same. Use the paper's labels.

The functions below are for Slate. The frames in this page's examples were drawn and looked at.

## Feynman diagrams

    propagator(kind, ax, ay, bx, by, u, { label, side, bend, color, arrow })

`kind` is `fermion` (a line with an arrow), `photon` (wavy), `gluon` (curly), `scalar` (dashed),
`ghost` (dotted), `plain`, or `double`. `u` runs from 0 to 1 and draws that much of the line.
`vertex(x, y)` is a dot and `blob(x, y, r)` is a hatched disc for a sum of diagrams.

Electron and muon exchanging a photon:

    propagator('fermion', 180, 280, 330, 380, u, { label: 'e' });   propagator('fermion', 330, 380, 480, 280, u);
    propagator('photon',  330, 380, 330, 560, u, { label: 'γ', side: -1 });
    propagator('fermion', 180, 660, 330, 560, u, { label: 'μ', side: -1 });   propagator('fermion', 330, 560, 480, 660, u);
    vertex(330, 380); vertex(330, 560);

A loop is two lines between the same points with `bend` (in pixels, to the left of the direction of
travel). A self-energy is a straight fermion line and a photon bent over it:

    propagator('fermion', 740, 470, 980, 470, u, { label: 'p − k', side: -1 });
    propagator('photon',  740, 470, 980, 470, u, { bend: 120, label: 'k' });

A closed fermion loop is two bent lines, one each way:

    propagator('fermion', 1380, 470, 1580, 470, u, { bend: 100 });   propagator('fermion', 1580, 470, 1380, 470, u, { bend: 100 });

Things that have worked:

- Draw a diagram one line at a time, each on the word that names it: the external legs, then what is
  exchanged, then the loop. Give each line its own `u`.
- In a sum of diagrams, draw them side by side at one size, with the signs and factors between them
  typeset by `math()`.
- A momentum label goes on the side away from the other lines (`side: -1` flips it).
- The line returns its path, so a mark can sit on it: `const p = propagator(...); dot(...p.at(0.5), 5, COL.orange)`.

## Penrose and spacetime diagrams

    const g = nullGrid(cx, cy, s);      // g(u, v) is a point on screen; light rays run at 45 degrees

Work the diagram out in null coordinates first, then draw it. Each boundary is a simple line: `u = v`
is the origin `r = 0`, constant `u` or constant `v` is a null boundary, and `u + v = constant` is a
horizontal line such as a spacelike singularity. `region(points, fill)` shades an area and
`wavy(x0, y0, x1, y1)` draws a singularity.

An evaporating black hole:

    const g = nullGrid(820, 990, 420), C = 1.28, D = 0.36;
    const im = g(0, 0), i0 = g(0, 1), ip = g(1 - D, 1);                       // past timelike, spatial and future timelike infinity
    const s0 = g(C / 2, C / 2), s1 = g((C - D) / 2, (C + D) / 2), h0 = g((C - D) / 2, (C - D) / 2);
    region([h0, s1, s0], 'rgba(242,149,63,0.16)');                            // the interior
    lineP(...im, ...s0); lineP(...s1, ...ip);                                 // r = 0, before and after the evaporation
    lineP(...im, ...i0); lineP(...i0, ...ip);                                 // past and future null infinity
    wavy(...s0, ...s1, 1, { color: COL.orange });                             // the singularity
    lineP(...h0, ...s1, 1, { color: COL.cyan, dash: [10, 8] });               // the horizon
    arrow(...g(0.18, 0.18), ...g(0.18, 1), 1, { color: COL.dim });            // an outgoing ray that escapes

A flat spacetime diagram needs no helper: a light cone is two `lineP` at 45 degrees and a worldline is
a `curveP`.

Things that have worked:

- Draw the boundaries first, then the horizon, then the rays or surfaces the sentence is about.
- When the paper has this diagram as a figure, consider showing the paper's figure with marks on it
  (figures.md). Redraw it only when the video needs to build it in steps or move something on it.

## Index notation

A single index can be a named part (equations.md), so the two indices of a contraction can light up
together:

    "contract": "F_{\\part{lo}{\\mu}\\nu}\\,F^{\\part{up}{\\mu}\\nu}"

    math('contract', 960, 800, 110, COL.dim);
    mathPart('contract', 'lo', 960, 800, 110, COL.orange, a);   mathPart('contract', 'up', 960, 800, 110, COL.orange, a);

Use it when the argument is about which indices are summed or how many index loops there are, as in
large-N counting. A viewer at level b or c does not need the summation convention shown to them.

## Flows

A renormalisation group flow is a `graph()` with the couplings on its axes, fixed points as labelled
dots, and trajectories as curves with arrows. Say on screen which way the arrows point, toward the
infrared or the ultraviolet, because both conventions are in use.

## A paper with few plots

Most theory papers have few figures. Then:

- Draw the object the results are about: the geometry, the lattice, the diagram, the spectrum.
- Show results that differ by assumption as a small table of cases.
- Decide for each section whether anything needs drawing. A section that is an argument may need only
  its key equation and the one term that changes.
- Use a worked case only if it is the paper's own.

## From

The drawing functions and this page are ours. The advice for a paper with few plots is from
[DjoFE2021/paper-motion-video](https://github.com/DjoFE2021/paper-motion-video), [ANRGUSC/proof2video](https://github.com/ANRGUSC/proof2video)
and [SunandBean/paper2video](https://github.com/SunandBean/paper2video).
