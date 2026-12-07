# Where the guidance comes from

The workflow of this repository is its own. Many of its rules, checks and techniques were taken from
other people's published work. This page names every source.

Agents read about a hundred public repositories, looking for ideas worth having: projects that make
videos from papers, skills that drive Manim, tools for speech, and skills for scientific writing and
review. For each repository they reported what it does well, what it forces, and its licence. A person
then chose what to take. Read in December 2026.

What "taken" means here:

- **An idea** is written in our own words in a guide, a check or a page of `skills/`. The table says
  where it came from and where it went.
- **A file** is copied unchanged into `skills/manim/copied/`, beside its licence and a record of its
  commit. Only projects under the MIT, Apache-2.0 or BSD licences are copied from.
- **A project with no licence, or one that forbids reuse,** is read for what it does. Nothing is
  copied from it. It is listed below so that the idea is still credited.

Nothing is fetched from any of these repositories when a video is made.

## Files copied

| repository | licence | files | where |
|---|---|---|---|
| [awesome-skills/manim-skill](https://github.com/awesome-skills/manim-skill) | MIT | `mobjects.md`, `animations.md`, `animation-recipes.md`, `typst_derivation.py` | `skills/manim/copied/awesome-skills--manim-skill/` |
| [AmitSubhash/3brown1blue](https://github.com/AmitSubhash/3brown1blue) | MIT | `troubleshooting.md`, `decorations.md` | `skills/manim/copied/AmitSubhash--3brown1blue/` |
| [HarleyCoops/Math-To-Manim](https://github.com/HarleyCoops/Math-To-Manim) | MIT | `camera_grammar.md`, `equation_ledger.md`, `assumptions.md` | `skills/manim/copied/HarleyCoops--Math-To-Manim/` |

`skills/manim/README.md` says what to use in each file and what to skip.

## Ideas taken: pictures, equations and Manim

| repository | licence | what was taken | where it went |
|---|---|---|---|
| [awesome-skills/manim-skill](https://github.com/awesome-skills/manim-skill) | MIT | named parts of a Typst equation; aligned derivations; moving parts between lines by name | `skills/equations.md`, `skills/manim/` |
| [AmitSubhash/3brown1blue](https://github.com/AmitSubhash/3brown1blue) | MIT | how to walk through an equation; a brace on a term; a condition under its line; several rows of the faults table | `skills/equations.md`, `skills/manim/` |
| [HarleyCoops/Math-To-Manim](https://github.com/HarleyCoops/Math-To-Manim) | MIT | a copy of the symbol travels to its picture; mark where exact becomes approximate | `skills/equations.md` |
| [cymcymcymcym/notes-to-video](https://github.com/cymcymcymcym/notes-to-video) | MIT | in a derivation, terms that do not change stay still | `skills/equations.md` |
| [ANRGUSC/proof2video](https://github.com/ANRGUSC/proof2video) | BSD-3-Clause | test the hardest notation before the long render; a size floor for equations; a step the video fills in is marked as ours | `skills/equations.md`, `guide/3-pictures.md`, `checks/5` |
| [agentic-loops-x/Reels-RSI](https://github.com/agentic-loops-x/Reels-RSI) | Apache-2.0 | never shrink an equation to fit; one line for each spoken step | `guide/3-pictures.md`, `skills/equations.md` |
| [lucastononro/paper-videos](https://github.com/lucastononro/paper-videos) | MIT | the person hears the opening before the pictures are made | `skills/voice.md` |
| [DjoFE2021/paper-motion-video](https://github.com/DjoFE2021/paper-motion-video) | MIT | what to draw for a paper with few plots; movement is the action the sentence names | `skills/diagrams.md`, `guide/3-pictures.md` |
| [manoletre/explainer-video](https://github.com/manoletre/explainer-video) | MIT | a pause mark in the script; nothing drifts to keep the frame busy | `skills/voice.md`, `guide/3-pictures.md` |
| [digitalsamba/claude-code-video-toolkit](https://github.com/digitalsamba/claude-code-video-toolkit), `docs/timing.md` | MIT | the same rule on movement; see the note on pace below | `guide/3-pictures.md` |
| [SunandBean/paper2video](https://github.com/SunandBean/paper2video), `references/` | MIT | the rules on results and numbers; show where before how; spell out abbreviations on screen; the closing card that says who made the video | `guide/2-script.md`, `guide/3-pictures.md` |
| [HyperFrames](https://github.com/heygen-com/hyperframes), `skills/hyperframes/references/` | Apache-2.0 | reading time for words that are not spoken; cover the words and look again | `guide/3-pictures.md` |
| [vincentsch/explainroo](https://github.com/vincentsch/explainroo) | MIT | read for comparison; its checks of a finished video match ours | |
| [3Blue1Brown's FAQ](https://www.3blue1brown.com/faq/) and the [Summer of Math Exposition criteria](https://3blue1brown.com/blog/some1) | all rights reserved; cited only | motivation made clear in the first thirty seconds | `guide/2-script.md` |

The faults table in `skills/manim/README.md` lists only faults that at least three projects report. It
draws on the three above and on [adithya-s-k/manim_skill](https://github.com/adithya-s-k/manim_skill) (MIT),
[iart-ai/manim-skills](https://github.com/iart-ai/manim-skills) (MIT),
[bassimeledath/manimate](https://github.com/bassimeledath/manimate) (MIT),
[horse-3903/manim-skill](https://github.com/horse-3903/manim-skill) (MIT),
[Hmzbo/animation-skills](https://github.com/Hmzbo/animation-skills) (MIT),
[Yusuke710/manim-skill](https://github.com/Yusuke710/manim-skill) (MIT),
[Alexzcoder/manim-skill](https://github.com/Alexzcoder/manim-skill) (MIT),
[DominikPeters/manim-skill](https://github.com/DominikPeters/manim-skill) (MIT),
[do-gongil/manimgl-skill](https://github.com/do-gongil/manimgl-skill) (MIT),
[raxetul/manim-skill](https://github.com/raxetul/manim-skill) (MIT) and
[vumichien/manim-skill](https://github.com/vumichien/manim-skill) (Apache-2.0).

## Ideas taken: the script and the second reader

| repository | licence | what was taken | where it went |
|---|---|---|---|
| [SunandBean/paper2video](https://github.com/SunandBean/paper2video) | MIT | a condition travels with its claim; one name for one thing; the faults a reader looks for in the truth check | `checks/5`, `guide/2-script.md` |
| [xixi-cc/paper-to-video-skills](https://github.com/xixi-cc/paper-to-video-skills) | MIT | a condition travels with its claim | `checks/5` |
| [Lunamos/paper2video](https://github.com/Lunamos/paper2video), [Xingzhenqiu/paper-to-video-skill](https://github.com/Xingzhenqiu/paper-to-video-skill) | MIT | scope widened, settings mixed, an outside statement given as the paper's | `checks/5` |
| [showlab/Paper2Video](https://github.com/showlab/Paper2Video), [showlab/Code2Video](https://github.com/showlab/Code2Video) | MIT | questions written from the paper and answered from the script alone | `checks/3` |
| [TIGER-AI-Lab/TheoremExplainAgent](https://github.com/TIGER-AI-Lab/TheoremExplainAgent) | MIT | at levels b and c a claim comes with the reason it holds | `checks/3` |
| [makefinks/manim-generator](https://github.com/makefinks/manim-generator) | MIT | a later round of review lists only what is new or not yet fixed | the reviewer's brief |
| [Rimagination/good-story](https://github.com/Rimagination/good-story) | MIT | a claim is not weakened either; "why it matters" is a consequence; the paper's order without a tour of it | `checks/3`, `checks/4`, `checks/5` |
| [ChenXiangYpily1234/paper-storycraft-skills](https://github.com/ChenXiangYpily1234/paper-storycraft-skills) | MIT | two beats that can change places have lost their link | `checks/2` |
| [LucaMoresca/improve-science-writing](https://github.com/LucaMoresca/improve-science-writing) | MIT | every joining word is a link the paper makes; the opening promises no more than the paper delivers; what the viewer has after each section | `checks/4`, `template/NOTES.md` |
| [Coflazo/neilization](https://github.com/Coflazo/neilization) | MIT | define only what this viewer needs; an importance word with nothing behind it is cut | `checks/1`, `checks/3` |
| [wp-a/paper-refine](https://github.com/wp-a/paper-refine) | MIT | the truth check runs both ways; no caveat the paper does not state; "the paper does not say" is not "nobody knows"; a paper's own terms are exempt from style word lists | `checks/5`, the linter |
| [labarba/sciwrite](https://github.com/labarba/sciwrite) | CC BY 4.0 | the words of the field are not jargon to a reader in the field | `checks/1` |
| [jjfroehlich/agent-handbook-for-life-science-research](https://github.com/jjfroehlich/agent-handbook-for-life-science-research) | MIT | an expert wants little motivation and the detail that separates this result from the alternatives | `checks/1`, `guide/2-script.md` |
| [pradyumnasagar/open-research-skills](https://github.com/pradyumnasagar/open-research-skills) | MIT | the test that a colleague could repeat the result in the field's terms | `checks/1` |
| [mengysun/scicomm-skills](https://github.com/mengysun/scicomm-skills) | MIT | a term whose explanation was in a part that was cut | `checks/2` |
| [stchakwdev/research-writing-skill](https://github.com/stchakwdev/research-writing-skill) | Apache-2.0 | questions for the author: what was hard, what did you expect, what is the first objection | `template/AUTHOR.md` |
| [dvdsosa/scientific-writing-skills](https://github.com/dvdsosa/scientific-writing-skills) | MIT | the author states the finding in their own words first | `template/AUTHOR.md` |
| [toddmaustin/research-prompts](https://github.com/toddmaustin/research-prompts) | Apache-2.0 | a note on why the work matters cites the paper or is marked as our reading | `template/NOTES.md` |

The check `checks/7-in-order.md` (nothing used before it is introduced, nothing promised for later) came
from a person using this repository.

## Ideas taken: voice

| repository | licence | what was taken | where it went |
|---|---|---|---|
| [NVIDIA-NeMo/Speech](https://github.com/NVIDIA-NeMo/Speech) | Apache-2.0 | words with two readings, extended with five from physics | the linter |
| [ultrasaurus/math-to-speech](https://github.com/ultrasaurus/math-to-speech) | MIT or Apache-2.0 | an expression read aloud can be written back from the sentence | `skills/voice.md` |
| [Lunamos/paper2video](https://github.com/Lunamos/paper2video), [ANRGUSC/proof2video](https://github.com/ANRGUSC/proof2video), [vincentsch/explainroo](https://github.com/vincentsch/explainroo) | MIT, BSD-3-Clause, MIT | a pause after an equation or a result | `skills/voice.md` |

## Read for ideas only

These state no licence, or a licence that forbids reuse. We read what they do and wrote our own
version. No text or code of theirs is in this repository.

| repository | licence | idea |
|---|---|---|
| [OpenSenseNova/SenseNova-6.8-Code2Video](https://github.com/OpenSenseNova/SenseNova-6.8-Code2Video) | none stated | a size floor for text; a second look at rendered frames |
| [rajshah6/arXivisual](https://github.com/rajshah6/arXivisual) | none stated | a second look at rendered frames |
| [AIGeeksGroup/PresentAgent](https://github.com/AIGeeksGroup/PresentAgent) | none stated | one name for one thing |
| [logan-gatlin/manim-skill](https://github.com/logan-gatlin/manim-skill) | none stated | named Typst parts; reading time |
| [getCurrentThread/manimgl-skill](https://github.com/getCurrentThread/manimgl-skill) | none stated | what to look for in a frame |
| [Vincentwei1021/anything2explainer](https://github.com/Vincentwei1021/anything2explainer) | PolyForm Noncommercial | the faults a reader looks for |
| [shichengf/ClaudeSkill](https://github.com/shichengf/ClaudeSkill) | none stated | a claim is not weakened; a condition is stated once, where it applies |
| [Max-astro/paper-explainer-skill](https://github.com/Max-astro/paper-explainer-skill) | none stated | teach what this reader needs and skip what they know |
| [neu-data/Scientific-communication](https://github.com/neu-data/Scientific-communication) | all rights reserved | size, scope, direction and certainty do not change between paper and script |
| [Landau1994/codex-writing-skills](https://github.com/Landau1994/codex-writing-skills) | none stated | keep the paper's quantifiers |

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

## Software this repository runs

The animation engines, the voices and the listening tools are other people's work. README.md lists
them, each style names its sources and licences in its `style.json`, and each voice in
`voices/voices.json`.

## Advice we read and did not take

- An invented opening hook, a punchline shown first, an invented concrete case, a reordered paper. The
  script follows the paper (AGENTS.md, rule 4).
- Story templates: a fixed arc of six steps, "and, but, therefore", a required tension. A construction
  or a chain of implications does not fit them.
- Rhetorical questions, ellipses and bridges such as "building on what we saw" in the narration. The
  style rules of guide/2-script.md forbid them.
- "Define every symbol" and a legend that stays on screen. That talks down to a viewer in the field.
  The level decides what is explained.
- Pipelines of several agents (planner, storyboarder, coder, critic). One project tested this, and
  viewers preferred the video built by a single agent 18 times out of 20.
- Fixed layouts, fixed palettes, banned classes, scores out of 100, quotas and retry budgets. They were
  written for weaker models and make every video look the same.
- A fixed order of introduction, related work, method and experiments. A theory paper has no such parts.
- Anything that needs a GPU or a paid service: talking heads, cloned voices, hosted speech.
- A general pronouncing dictionary as the physics lexicon. The ones we checked lack half the
  vocabulary of high-energy theory and have several names wrong.
- Moving the Manim style to LaTeX. Typst does what the equation work needs.

## An open question: pace

The default voice setting speaks at about 200 words a minute or more. Other makers recommend less:
130 to 160 words a minute for technical material, and they treat more than about 170 as a fault. The
pace here came from one person's feedback on one voice. If viewers find a video rushed, lower
`"speed"` in `video.json` (0.9 is ten percent slower), or set `"pace": "relaxed"` for longer pauses, and
cut words to fit.
