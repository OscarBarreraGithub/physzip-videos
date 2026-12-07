# Equations

What can be done with an equation on screen, and when each thing helps. All of it is optional.

At levels b and c the viewer already reads the paper's notation. Point at a term because the argument
turns on it. Do not point at it to say what a standard symbol means. Notation that the paper itself
introduces is explained once.

## Name the parts

Both styles can address one part of an equation by name. A named part can be coloured, framed, braced
or moved while the rest stays still. Name whole terms. Do not address a term by counting glyphs,
because the count changes when the equation does.

**Slate.** In `math.json`, wrap the part in `\part{name}{...}`:

    "action": "S = \\int d^4x \\, \\Big[ \\part{gauge}{-\\tfrac14 F_{\\mu\\nu}F^{\\mu\\nu}} + \\part{matter}{\\bar\\psi\\,(i\\gamma^\\mu D_\\mu - m)\\,\\psi} \\Big]"

In the scene, draw the whole equation quietly and the part on top of it:

    math('action', 960, 470, 84, COL.dim, a);
    const g = mathPart('action', 'gauge', 960, 470, 84, COL.orange, b);   // same place and size: it lies exactly over the term
    box(g.x - 12, g.y - 12, g.w + 24, g.h + 24, { stroke: COL.orange, alpha: b });
    note('the gauge field alone', g.cx, g.y + g.h + 70, b, { align: 'center', color: COL.orange });

`mathPart` returns the box of the part, `{x, y, w, h, cx, cy}`. With alpha 0 it draws nothing and still
returns the box, so an arrow or an underline can start from a term that is not lit.

**Manim.** Typst marks a part as `{{ content : name }}`:

    eq = MathTypst(r"S = integral d^4 x lr(bracket.l {{ -1/4 F_(mu nu) F^(mu nu) : gauge }} + {{ overline(psi)(i gamma^mu D_mu - m) psi : matter }} bracket.r)")
    gauge = eq.select("gauge")
    gauge.set_color(ACCENT)
    self.play(Create(SurroundingRectangle(gauge, buff=0.1, color=ACCENT)))
    brace = Brace(eq.select("matter"), DOWN, buff=0.1)
    label = brace.put_at_tip(Text("the electron and its coupling", font=SERIF, font_size=26))

A named part does not work inside literal square brackets `[ ]`. Write `bracket.l` and `bracket.r`, or
use parentheses. A name used twice selects both places, so give repeats their own names.
`skills/manim/README.md` lists the classes that need LaTeX and what to use in their place.

## Light up one term at a time

Show the whole equation, let it stand for about two seconds, then light the term that the sentence is
about and dim the rest. Start from what the viewer knows and end on what is new in the paper. Time each
term to the word that names it (`cw` in Slate, `self.at_word` in Manim).

This helps when the paper's result is a new term, a changed coefficient or a sign. It does not help
when the equation is only there to be recognised. Then show it whole and move on.

## A derivation, line by line

Use this at levels b and c, for the step the result rests on.

- One line for each spoken step. The line being spoken is bright and earlier lines are dimmed.
- Terms that do not change stay exactly where they are. Only what changes moves.
- What cancels is struck through before it goes.
- A short note beside a line says what was done, when the step is not obvious to this viewer.
- A condition sits under the line it belongs to, for example "at leading order in 1/N".
- Three or four lines fit on a frame at a readable size. A longer derivation is split. A result needed
  later can wait, small, in a corner.

In Manim, write the lines as one aligned object, `MathTypst(r"{{ E^2 : lhs }} &= p^2 + m^2 \ &= m^2")`,
and move parts between lines with `ReplacementTransform(old.select("x"), new.select("x"))`, with
`FadeIn` for what is new and `FadeOut` for what goes. `TransformMatchingTex` needs LaTeX and does not
run here. In Slate, give each line its own entry in `math.json`, use the same part names in each, and
place the lines with `mathSize`.

## Tie a symbol to its picture

When a quantity is new in the paper and the video also draws the thing it stands for, give both the
same colour, and let a copy of the symbol travel to the picture (`TransformFromCopy` in Manim; in Slate
an arrow from `mathPart(...).cx, .cy` to the object). After that the colour does the work.

Use it for the one or two quantities the argument turns on. A colour for every symbol is noise.

## Mark where exact becomes approximate

When a derivation passes from an exact statement to an approximate one, show it: the equals sign
becomes an approximation sign, and the condition appears beside it. The viewer should not have to
guess which lines hold exactly.

## Test the notation before the long render

Before drawing the whole video, render the two or three seconds that hold the paper's hardest notation
(a dense index expression, a nested fraction, an unusual accent) and look at the frame at full size:

    ./video stills NAME "7.2@0.9"

A fault in typesetting is cheap to find here and expensive to find after the render.

## Size

An equation that is read needs letters about 44 px high at 1080p, and its labels about 28 px. If it
does not fit at that size, split it or show the part that matters. Do not shrink it to fit.

## From

Named parts and aligned derivations in Typst: [awesome-skills/manim-skill](https://github.com/awesome-skills/manim-skill) (MIT).
Lighting one term at a time, braces on terms, conditions under a line: [AmitSubhash/3brown1blue](https://github.com/AmitSubhash/3brown1blue) (MIT).
A copy of the symbol travelling to its picture, and marking where exact becomes approximate: [HarleyCoops/Math-To-Manim](https://github.com/HarleyCoops/Math-To-Manim) (MIT).
Unchanged terms stay still, one line for each spoken step: [cymcymcymcym/notes-to-video](https://github.com/cymcymcymcym/notes-to-video), [ANRGUSC/proof2video](https://github.com/ANRGUSC/proof2video), [lucastononro/paper-videos](https://github.com/lucastononro/paper-videos), [agentic-loops-x/Reels-RSI](https://github.com/agentic-loops-x/Reels-RSI).
The notation test and the size floor: proof2video and Reels-RSI.
`\part` and `mathPart` in Slate are ours.
