# Skills

Techniques the agent can use. None of them is a rule.

A video has to follow the order of work in AGENTS.md and pass the checks in `checks/` and the gates of
`./video status`. Those test the result: true to the paper, follows the paper, right for this viewer,
pronounced correctly, readable. They never test whether a technique from this folder was used.

Read the page that fits the paper in front of you. Use what helps this paper and this viewer, and leave
the rest. A video that uses every technique here will be worse than one that uses two of them well.

The level decides what is explained. Nothing in this folder overrides it. A viewer in the field is not
told what a dagger means.

| page | what is in it |
|---|---|
| [equations.md](equations.md) | lighting up one term, derivations line by line, tying a symbol to its picture, marking where exact becomes approximate, a notation test before a long render |
| [diagrams.md](diagrams.md) | Feynman diagrams, Penrose and spacetime diagrams, index notation, flows; what to draw for a paper with few plots |
| [figures.md](figures.md) | the paper's own figures: cutting one out of the PDF, showing one panel, wiping a plot in, putting marks on it |
| [voice.md](voice.md) | pauses, respelling a name, letting the person hear the opening before the pictures are made |
| [manim/](manim/README.md) | the Manim style: equations with Typst, faults that several projects agree on, and reference files copied from three other projects |

## Where these come from

Agents read about a hundred public repositories that make videos from papers, drive Manim, or teach
scientific writing, looking for ideas worth having. Each page here is written by us and ends with the
repositories its ideas came from. `guide/sources.md` has the full list: what was taken, from which
repository, under which licence, and what was read and not taken.

Files copied from another project are in `manim/copied/`, unchanged, each beside its licence. Nothing in
this repository is fetched from another repository when a video is made.

## Adding a technique

Add it to the page it belongs to, or add a page. Say what it does and when it helps, in a few sentences,
with one short example. Say where it came from. If it only helps at some levels or in one style, say so.
CONTRIBUTING.md says how to send it.
