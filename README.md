# physics.mp4

**If you are an AI agent, read [AGENTS.md](AGENTS.md) and follow it.**

Give this repository to a coding agent such as Claude Code and say:

> Use https://github.com/OscarBarreraGithub/physzip-videos to make a video about arXiv:2401.01234

It reads the paper, asks who the video is for, writes a script that follows the paper, has a second agent
check the script against the paper, narrates it, checks the pronunciation by listening, draws the
animation, and gives you an mp4 of about five minutes with a transcript.

[physzip/index.html](physzip/index.html) is the one-page tour, with a clip of each animation style and each voice.
It is the page phys.zip shows for this repository. Before changing it, read
phys.zip's guide for pages: https://physzip.com/guide/artifact-style.md

It is made for theoretical high-energy physics and maintained by the people who use it. It draws
equations with single terms lit up, Feynman diagrams, Penrose diagrams, and the paper's own figures with
marks on them. Everything runs on a laptop, without a GPU.

## What to expect

A video made in one pass will be informative. It may not be entertaining, and it is likely to miss what
makes the result interesting, as distinct from what the result is. You will have to go back and forth
with the agent to get something good.

If a correction would help on the next video, your agent can ask to keep a short private note.
You decide separately whether to share a de-personalized lesson. You see the entire proposed Markdown
before it goes to GitHub.

## How a video is made

1. **Background.** You say who the video is for: (g) a general audience, (a) outside the subfield,
   (b) in the subfield, or (c) already familiar with the idea. Or you say who you are and the agent
   pitches it to you.
   [guide/1-background.md](guide/1-background.md)
2. **Script.** The script follows the paper's own order and motivation. A second agent then reads the
   paper and the script and answers a list of checks: is background assumed that the viewer lacks, did
   the cutting lose a step, does the video say what the paper did and what is new.
   [guide/2-script.md](guide/2-script.md), [checks/](checks/)
3. **Voice.** Every sentence is listened to by a speech recogniser, and every technical term is compared
   sound by sound with a pronouncing dictionary. [guide/4-voice.md](guide/4-voice.md), [voices/](voices/)
4. **Pictures.** Four animation styles, three of them built on other people's tools: Manim, HyperFrames
   and handanim. In the default style the layout of every frame is measured.
   [guide/3-pictures.md](guide/3-pictures.md), [styles/](styles/)

If you wrote the paper, say so. The agent then asks what you want the video to do, drafts an outline,
and works on the script with you. [guide/5-your-own-paper.md](guide/5-your-own-paper.md)

## What you can add

| what | where | how |
|---|---|---|
| A lesson: what made a video bad or good | [lesson inbox](.github/physzip-lessons/inbox/) | one approved Markdown file |
| A check for the second reader | [checks/](checks/) | one file |
| A technique for pictures, equations or voice | [skills/](skills/) | a few sentences on a page |
| A paper and the script made from it | | `./video contribute pair NAME` |
| An animation style | [styles/](styles/) | a folder |
| A voice | [voices/](voices/) | an entry and a clip |

Nothing is sent from your machine unless you say yes after reading it. [CONTRIBUTING.md](CONTRIBUTING.md)

## Requirements

macOS or Linux, ffmpeg, Node 18 or newer, and about 3 GB of disk for the models. `./setup.sh` installs
the rest into this folder. Everything runs on a CPU; no account or API key is needed.
`./video selftest` builds a one-minute example and requires every check to pass.

Your agent does the setup for you. If something on your computer is missing, it tells you in plain
words what to do, one step at a time. [guide/0-setup.md](guide/0-setup.md)

## Credits

The animation styles and the voices come from other people's work. Each style names its sources in its
`style.json`, and each voice in `voices/voices.json`. In short: Manim (3Blue1Brown and the Manim
Community), HyperFrames (HeyGen), GSAP, handanim (Subhrajyoty Roy), MathJax, Typst, Phonon (Gradium),
Kokoro (hexgrad), faster-whisper, wav2vec2 phoneme models (Facebook AI), eSpeak NG, wordfreq, and the
Newsreader, Figtree, JetBrains Mono and Feasibly typefaces. Agents read about a
hundred public repositories for ideas worth having, and a person chose what to take.
[guide/sources.md](guide/sources.md) names every source, its licence and what was taken. The few files
copied from other projects are in `skills/manim/copied/`, each beside its licence.

The Sunlight demo voice and its preview use [Higgs Audio v2 by Boson AI](https://huggingface.co/bosonai/higgs-tts-2-3b-base).

> Built with Higgs Materials licensed from Boson AI USA, Inc., Copyright Boson AI USA, Inc., All Rights Reserved and Meta Llama 3 licensed under the Meta Llama 3 Community License, Copyright Meta Platforms, Inc., All Right Reserved". based on Meta Llama 3

Each animation style is built on:

- **Slate:** [Production Type; Erik Kennedy; JetBrains](https://fonts.google.com), [MathJax](https://github.com/mathjax/MathJax-src)
- **Manim:** [Manim Community Edition](https://github.com/ManimCommunity/manim), [Grant Sanderson (3Blue1Brown)](https://github.com/3b1b/manim), [Typst](https://github.com/typst/typst)
- **Motion graphics:** [HyperFrames by HeyGen](https://github.com/heygen-com/hyperframes), [GSAP by GreenSock](https://github.com/greensock/GSAP), [Erik Kennedy](https://fonts.google.com/specimen/Figtree), [MathJax](https://github.com/mathjax/MathJax-src)
- **Whiteboard:** [handanim by Subhrajyoty Roy](https://github.com/subroy13/handanim), [Single Line Studio (Ali Hamidi)](https://www.fontspace.com/feasibly-single-line-font-f89298), [MathJax](https://github.com/mathjax/MathJax-src)

MIT licence for the code and the text of this repository. A fetched paper stays in your `videos/` folder
and belongs to its authors.
