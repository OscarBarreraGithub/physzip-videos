# Animation styles

`"style"` in a video's `video.json` picks one. `./video styles` lists them with their credits, and each
folder has a three-second `preview.mp4` of the same moment of the pendulum example.

| id | look | drawn by |
|---|---|---|
| `slate` | light drawings on a dark ground, serif type. The default. | the canvas engine of this repository |
| `manim` | the mathematical animation look of 3Blue1Brown: objects are written, moved and transformed | [Manim Community Edition](https://github.com/ManimCommunity/manim) |
| `hyperframes` | motion graphics: bold type, flat colour, shapes that move with easing | [HyperFrames](https://github.com/heygen-com/hyperframes) |
| `whiteboard` | handwriting and hand-drawn figures written on a whiteboard | [handanim](https://github.com/subroy13/handanim) |

Each style other than Slate is another project's tool, used as its makers publish it. The style folder
holds a small adapter that times it to the narration, and `style.json` names the project, its makers
and its licence. `./video styles setup ID` installs the tool, so this repository is the only one a
person has to fetch.

Slate is the only style that has made full-length videos and that the layout audit reads. The other
three have made the one-minute example. Each has a README that says what is checked in it.

There is no presenter or avatar style. The open projects that animate a talking face need a GPU, or
forbid commercial use, or ship model weights without a licence. Rhubarb Lip Sync (MIT) gives mouth
shapes from audio on a CPU, and a style built on it would still need a character to be drawn.

## Adding a style

A style is a folder here with:

- `style.json`: `name`, `summary`, `engine` (`canvas`, or the name of the tool that draws it), `status`,
  `unchecked` (one sentence for the report on what no tool checked), and `credit`, a list of
  `{what, who, url, licence}` for everything it borrows.
- For a canvas style, `style.js`. It runs after `engine/lib.js` and changes what it needs: the colours in
  `COL`, the settings in `STYLE`, the font stacks, or a drawing function such as `lineP`.
- For another tool, a `render.py` that takes `videos/NAME` and writes `out/NAME.mp4`, takes
  `--sheets videos/NAME` and writes one frame for each sentence, and takes `--preview OUT.mp4`.
  `styles/whiteboard/render.py` is the shortest example. `engine/mux.py` adds the narration and the
  captions and checks the finished file. A `setup.sh` installs the tool.
- A complete example in `examples/pendulum/ID/`, so that the next person has something to copy.

Then:

    ./video styles preview ID             makes preview.mp4 from the pendulum example
    STYLE=ID ./video sheet pendulum       look at every sentence in the new style
    ./video overview                      puts it on the overview page

Add the id to `order.json` and send a pull request with the folder.
