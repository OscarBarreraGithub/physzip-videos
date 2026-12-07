# Manim

Notes for the Manim style (`styles/manim/`). The first two sections are ours. The third is an index of
reference files copied from three other projects.

This install has Typst and no LaTeX. Anything written with `MathTex` or `Tex` in another project's
examples has to be rewritten with `MathTypst` or `Text` before it runs here.

## What needs LaTeX, and what to use in its place

| does not run here | use |
|---|---|
| `MathTex`, `Tex` | `MathTypst(r"...")` for mathematics, `Text(..., font=SERIF)` for words |
| `TransformMatchingTex` | `ReplacementTransform(a.select("x"), b.select("x"))` for each part that stays, `FadeIn` and `FadeOut` for the rest |
| `get_part_by_tex`, `set_color_by_tex`, `index_labels` | named parts: `{{ content : name }}` and `eq.select("name")` |
| `Brace.get_tex`, `Brace.get_text` | `brace.put_at_tip(MathTypst(...))` or `BraceText(part, "words")` |
| `DecimalNumber` | a `Text` or `MathTypst` rebuilt inside `always_redraw` |
| `Axes(include_numbers=True)` | `Axes(...)` without numbers, with tick labels written as `Text` |
| `Matrix` | `MathTypst(r"mat(a, b; c, d)")` |

`TransformMatchingShapes` runs, but it pairs glyphs by shape and equal letters can swap places. Use it
for loose morphs only. A named part does not work inside literal square brackets; write `bracket.l`
and `bracket.r`. `skills/equations.md` has the equation techniques with code that was run here.

## Faults that several projects found

Each row is a fault that at least three of the Manim projects we read report, with the fix they agree on.

| fault | fix |
|---|---|
| A term addressed by its index breaks when the equation changes | named parts |
| After `Transform(a, b)` the object on screen is still `a` | `ReplacementTransform`, and pass the object that is on screen |
| Two `.animate` on one object in one `play`: one is lost | chain them on one `.animate`, or use two plays |
| `.animate.rotate` shrinks the object through the middle | `Rotate(mob, angle)` |
| An updater keeps running into later beats | `clear_updaters()`; freeze a copy before transforming an `always_redraw` object |
| Text does not wrap, and `scale_to_fit_width` can enlarge it | break lines by hand; fit by shrinking only, to at most about 12 units wide |
| Shrinking text to make a full frame fit | take something off the frame, or split the scene |
| `Write` on small text shows broken strokes | `FadeIn(shift=UP * 0.2)` |
| A label over a line cannot be read | `BackgroundRectangle`, `set_z_index` |
| Old and new text cross during a swap | old out, then new in; look at the middle of the transition |
| A dimmed object still takes space, and `set_opacity` fills an outline | remove what is finished; `set_stroke(opacity=...)` for outlines |
| The default `run_time` of one second surprises | give `run_time` every time |
| A render that finished is taken as correct | look at the contact sheets: `./video sheet NAME` |
| A different picture on each run | seed anything random; no clock time in a scene |
| Text tilts in a 3D scene | `add_fixed_in_frame_mobjects`, also for the target of a transform |
| Slow renders | few objects, little 3D; time grows with the number of frames |

The projects do not agree on whether to stack the lines of a derivation or to change one line in
place. Stack them when the viewer has to see the earlier line again.

## Reference files copied from other projects

They are in `copied/`, unchanged, each folder with the project's `LICENSE` and a `SOURCE.md` that gives
the repository, the commit and the original paths. They are reference to consult. They are written for
other setups, so read each with the note beside it.

**[awesome-skills/manim-skill](https://github.com/awesome-skills/manim-skill)**, MIT, `copied/awesome-skills--manim-skill/`

| file | what to use | what to skip |
|---|---|---|
| `mobjects.md` | named Typst parts and `select`, aligning on the equals sign, graphs and tables without TeX | the "TeX" block under "Math backends" |
| `animations.md` | `Transform` against `ReplacementTransform`, the table "Formula correspondence" | `TransformMatchingTex`, `DecimalNumber` |
| `animation-recipes.md` | a continuous state, carrying a visual anchor across scenes, keeping the clock apart from the motion curve | the timing table is a starting range only |
| `typst_derivation.py` | a subtract-and-cancel derivation written with `MathTypst` | its captions teach school algebra; take the technique. We have not run this file |

**[AmitSubhash/3brown1blue](https://github.com/AmitSubhash/3brown1blue)**, MIT, `copied/AmitSubhash--3brown1blue/`

| file | what to use | what to skip |
|---|---|---|
| `troubleshooting.md` | "Animation errors", "Silent bugs", "Rendering issues", "3D issues" | "LaTeX errors" and the items that name `MathTex`; "Production Audit Failures", which is that project's house rules |
| `decorations.md` | the catalogue of frames, crosses, underlines, braces and arrows | every equation example uses `MathTex`; rewrite with named parts |

Three more files of this project were read and not copied. `domains/physics.md` fixes layouts and a
palette and tells the video to define every subscript. `audiences/graduate.md` requires an invented
misconception scene and reorders the paper. `rules/equation-derivations.md` is LaTeX throughout.

**[HarleyCoops/Math-To-Manim](https://github.com/HarleyCoops/Math-To-Manim)**, MIT, `copied/HarleyCoops--Math-To-Manim/`

One worked plan for a Physical Review Letters paper on the Casimir effect. Read it as an example of
planning a physics paper, not as a method.

| file | what to use | what to skip |
|---|---|---|
| `camera_grammar.md` | "Rule 3: Approximation gates"; patterns A to D: symbol to geometry, an integral as a sweep, a sum as weighted links, cancelling powers | its fixed palette and fixed seven-step sequence; the count-up in pattern C |
| `equation_ledger.md` | each equation with its place in the paper, clean TeX, what it maps to on screen, and its caveat | "Plain meaning" explains every symbol, which is wrong for a viewer in the field |
| `assumptions.md` | each assumption with its place in the paper and its wording on screen | it puts every caveat on screen; keep the ones the claim needs |
