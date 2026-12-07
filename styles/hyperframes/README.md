# The motion graphics style

Bold type, flat colour and shapes that move with easing. The pictures are one web page, and
[HyperFrames](https://github.com/heygen-com/hyperframes) (HeyGen, Apache-2.0) renders it: it steps a
headless Chrome through the page frame by frame and encodes the frames with ffmpeg. Motion is written
with [GSAP](https://github.com/greensock/GSAP).

    ./video styles setup hyperframes      fetches HyperFrames and checks the machine (needs Node 22.19 or newer)

Set `"style": "hyperframes"` in `video.json`. The script, the review, the voice and the listening checks
are the same as for every style. The pictures are `videos/NAME/hyperframes/index.html`.
`examples/pendulum/hyperframes/index.html` is a complete example. Copy it and replace its scenes.
Build it with `STYLE=hyperframes ./video sheet pendulum` and `STYLE=hyperframes ./video render pendulum`.

## How the page is written

- One root element with `data-composition-id="main"`, 1920 by 1080. Each scene is a full-frame `<div>`
  inside it. The example shows and hides scenes from the timeline and sweeps a colour across at each change.
- The page loads three files from `lib/`, which the render step fills in on every run:
  `lib/timeline.js` (the narration's timings), `lib/math.js` (the equations of `math.json`, typeset by
  MathJax) and `lib/narrated.js`.
- `narrated.js` gives the page the narration's clock: `cs("3.1")` is the start of a sentence, `ce("3.1")`
  its end, `cw("3.2", "word")` the moment a word is spoken, `DURATION` the length. It sets the length of
  the composition from the narration. `<span data-math="period"></span>` becomes the typeset equation.
- All motion goes on one paused GSAP timeline registered as `window.__timelines["main"]`. Place every
  tween at a time taken from `cs`, `ce` or `cw`, so that a new narration moves the pictures with it.
- Motion has to be a function of the timeline's time. No `Math.random()`, no `Date.now()`, no CSS
  animations, no `setTimeout`. HyperFrames seeks to each frame and a frame must look the same every time.
- Do not build a CSS selector from a template string (`${id} .name`). HyperFrames' lint rejects it.
- An element that starts outside its parent on purpose, such as a line of text that rises into view,
  takes the attribute `data-layout-allow-overflow`.

## What is checked

`./video sheet` first runs HyperFrames' own check late in every sentence: text off the frame, text
hidden behind another element, text that overflows its box, and contrast below WCAG AA. An error or a
warning stops the sheets and is printed with the element and the time. Then it takes one frame for each
sentence and makes the same contact sheets as every style. Look at every sheet.

## Limits

- The layout audit does not read this style. HyperFrames' check looks at one moment in each sentence, so
  a fault between those moments would only show in the video.
- GSAP is loaded from its public CDN, so rendering needs a network connection.
- HyperFrames reports usage to its makers by default. Every command this repository runs sets
  `HYPERFRAMES_NO_TELEMETRY=1`, which turns that off. If you run `npx hyperframes` yourself, set it too.
- It has been used for the example and for no full-length video yet. The example renders in about twice
  its own length on four cores.
