# PhysZip Videos

**If you are an AI agent, read [AGENTS.md](AGENTS.md) and follow it.**

Give this repository to a coding agent such as Claude Code and say:

> Use https://github.com/OscarBarreraGithub/physzip-videos to make a video about arXiv:2401.01234

It reads the paper, asks who the video is for, writes a script that follows the paper, has a second agent
check the script against the paper, narrates it, checks the pronunciation by listening, draws the
animation, and gives you an mp4 of about five minutes with a transcript.

[overview.html](overview.html) is the one-page tour, with a clip of each animation style and each voice.

## What to expect

A video made in one pass will be informative. It may not be entertaining, and it is likely to miss what
makes the result interesting, as distinct from what the result is. You will have to go back and forth
with the agent to get something good.

That back and forth is the point of this repository. When you say what is good and what is bad, the
agent writes it down and uses it on your next video. If you agree, it offers what it wrote down to
everyone else. The instructions here are the sum of those remarks, and they get better each time
someone makes a video and says what was wrong with it.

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
| A lesson: what made a video bad or good | [lessons/](lessons/) | an issue |
| A check for the second reader | [checks/](checks/) | one file |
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
Newsreader, Figtree, JetBrains Mono and Feasibly typefaces. The guides borrow rules from other
people's writing on explainer videos and on science for a general audience;
[guide/sources.md](guide/sources.md) lists them.

MIT licence for the code and the text of this repository. A fetched paper stays in your `videos/` folder
and belongs to its authors.
