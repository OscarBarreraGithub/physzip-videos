# Animation styles

`"style"` in a video's `video.json` picks one. `./video styles` lists them with their credits, and each
folder has a three-second `preview.mp4` of the same moment of the pendulum example.

| id | look | drawn by |
|---|---|---|
| `slate` | dark background, white serif type, soft glow. The default. | the canvas engine |
| `paper` | off-white page, ink lines, two accent colours, no glow | the canvas engine |
| `sketch` | hand-drawn lines that wobble, hatched fills, handwriting | the canvas engine with rough.js |
| `manim` | the mathematical animation look of 3Blue1Brown: objects are written, moved and transformed | Manim Community Edition |
| `presenter` | Slate with a drawn presenter in the corner whose mouth follows the voice | the canvas engine |

The styles build on other people's work. Each `style.json` names what was used, who made it, where it
lives and its licence. `./video styles setup ID` installs what a style needs, so one repository is
enough: `sketch` needs nothing extra, and `manim` installs Manim into `styles/manim/.venv`.

The presenter is a drawing moved by the loudness of the voice. A photoreal talking head needs a GPU
model or a paid service and is not included.

## Adding a style

A style is a folder here with:

- `style.json`: `name`, `summary`, `engine` (`canvas`, or the name of another engine), `status` if it has
  limits, and `credit`, a list of `{what, who, url, licence}` for everything it borrows.
- For a canvas style, `style.js`. It runs after `engine/lib.js` and changes what it needs: the colours in
  `COL`, the settings in `STYLE`, the font stacks, or a drawing function such as `lineP`. `styles/paper/style.js`
  is the shortest example and `styles/sketch/style.js` replaces the drawing functions.
- Fonts in `fonts/`, with a licence that allows redistribution.
- For another engine, a `render.py` that takes a video folder and writes `out/NAME.mp4`, as
  `styles/manim/render.py` does.

Then:

    ./video styles preview ID       makes preview.mp4 from the pendulum example
    STYLE=ID ./video sheet pendulum       look at every sentence in the new style
    ./video overview                puts it on the overview page

Add the id to `order.json` and send a pull request with the folder.
