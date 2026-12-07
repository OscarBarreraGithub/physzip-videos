# Where the guidance comes from

The workflow of this repository is its own. Some of its rules were taken from other people's published
guidance, in our own words. This page names them. Read on 7 December 2026.

## Making explainer videos

| source | licence | what was taken |
|---|---|---|
| [paper2video](https://github.com/SunandBean/paper2video), `references/` | MIT | the rules on results and numbers; show where before how; label every mark; spell out abbreviations on screen |
| [HyperFrames](https://github.com/heygen-com/hyperframes), `skills/hyperframes/references/` | Apache-2.0 | reading time for words that are not spoken; cover the words and look again |
| [3brown1blue](https://github.com/AmitSubhash/3brown1blue), `rules/paper-explainer.md` | MIT | how to walk through an equation |
| [explainroo](https://github.com/vincentsch/explainroo), its documentation | MIT | read for comparison; its checks of a finished video match ours |
| [agent-video-toolkit](https://github.com/digitalsamba/claude-code-video-toolkit), `docs/timing.md` | MIT | read for comparison; see the note on pace below |
| [3Blue1Brown's FAQ](https://www.3blue1brown.com/faq/) and the [Summer of Math Exposition criteria](https://3blue1brown.com/blog/some1) | all rights reserved; cited only | motivation made clear in the first thirty seconds |

## Science for a general audience

| source | licence | what was taken |
|---|---|---|
| [KSJ Science Editing Handbook](https://ksjhandbook.org/), Knight Science Journalism at MIT | CC BY-NC-ND 4.0; cited only | the three questions for a comparison; rounding and familiar comparisons for numbers |
| [How to write an eLife digest](https://elifesciences.org/inside-elife/85518309/plain-language-summaries-how-to-write-an-elife-digest) | CC BY | everyday words with a technical sense |
| Somerville and Hassol, [Communicating the science of climate change](https://physicstoday.aip.org/features/communicating-the-science-of-climate-change), Physics Today 2011 | all rights reserved; cited only | no arithmetic left to the viewer; words the public hears differently |
| Shulman and others, reported by [Ohio State News](https://news.osu.edu/the-use-of-jargon-kills-peoples-interest-in-science-politics/) | cited only | replace a technical word before defining it |
| Rakedzon and others, [the De-Jargonizer](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0181742), PLoS ONE 2017 | CC BY | rare words kept under about 2% of the script |
| [GOV.UK clear language guidance](https://guidance.publishing.service.gov.uk/writing-to-gov-uk-standards/writing-guidelines/clear-language/) | Open Government Licence v3.0 | sentences of about 25 words at most |
| [Science Media Centre guidelines](https://www.sciencemediacentre.co.nz/coveringscience/guidelines-for-science-health-reporting/) | cited only | state the source and stage of the research |
| [wordfreq](https://github.com/rspeer/wordfreq) by Robyn Speer | Apache-2.0 code, CC BY-SA 4.0 data | the word frequencies the linter uses to find rare words |

## Advice we read and did not take

- An invented opening hook, a punchline shown first, or an invented concrete case. The script follows
  the paper (AGENTS.md, rule 4).
- Rhetorical questions, ellipses and bridges such as "building on what we saw" in the narration. The
  style rules of guide/2-script.md forbid them.

## An open question: pace

The default voice setting speaks at about 200 words a minute or more. Other makers recommend less:
130 to 160 words a minute for technical material, and they treat more than about 170 as a fault. The
pace here came from one person's feedback on one voice. If viewers find a video rushed, lower
`"speed"` in `video.json` (0.9 is ten percent slower), or set `"pace": "relaxed"` for longer pauses, and
cut words to fit.
