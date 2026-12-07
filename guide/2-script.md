# 2. The script

The script is written and reviewed before any audio or picture is made. A weak script cannot be rescued
by animation.

## Follow the paper

The authors already worked out an order, a motivation and a way of presenting the result. Use them.

- The sections of the script follow the sections of the paper. Leave parts out or shorten them according
  to the level. Do not reorder them.
- The motivation is the paper's motivation. Do not supply a different hook, a history the paper does not
  tell, or an application it does not mention.
- An analogy that is not in the paper may explain a term the viewer lacks. It may not carry the argument.
- Keep the paper's strength of claim. Where it models, estimates or conjectures, the script does not say
  it shows or proves.
- Every number comes from the paper, or is marked in the notes as computed or illustrative.

`NOTES.md` is where this is worked out: one row for each section of the paper, and what the video keeps
of it.

## Depth by level

| | level g | level a | level b | level c |
|---|---|---|---|---|
| motivation and introduction | most of the video | most of the video | a short opening | a few sentences |
| body of the paper | what was done, in one or two beats | what was done, in a few beats | section by section | the key steps, in detail |
| results and conclusions | what came out and why it matters | what came out and why it matters | each result | results and their limits |
| terms of the subfield | replaced by everyday words | explained before use | used | used |
| equations | none | few, on the picture | as needed | as needed |

## Results and numbers

- Before a result, say what is compared with what, and which direction is better.
- At most two numbers in a sentence. A third goes on the picture or in the next sentence.
- Say what a number was measured on, in the same sentence: which sample, which energy, which setting.
- Keep percent and percentage points apart, and say what a rate or a cost is per.

## For a general audience (level g)

- Open with the paper's own reason for the work, in a form the viewer cares about, inside the first
  thirty seconds.
- Replace a technical word with an everyday one. Explaining the word and then using it loses the viewer
  about as much as never explaining it. Keep the few terms the story cannot do without.
- Watch for everyday words with a technical sense: theory, uncertainty, error, positive, significant,
  model. The viewer hears the everyday sense.
- Round every number, and put a familiar thing beside a very large or very small one. The viewer does
  no arithmetic.
- An added comparison has to be true of both things, known to viewers anywhere, and removable without
  breaking the passage.
- Say once that this is one paper, and whether it is a preprint or published. Keep what it found apart
  from what might follow.

`./video lint` lists rare words and long sentences at this level, and `checks/6-general-audience.md`
is the second reader's check. guide/sources.md says where these rules come from.

## Format

    # Title: video script

    Narration only. Source: arXiv:2401.01234 (First Author and others).
    Level: b.
    Audience: one sentence on who is watching and what they know.

    ---

    ## Section title

    1. The first beat. Two to four sentences. The picture changes with its sentences.
    2. The second beat.

    ---

    ## Notes

    Not spoken: what was left out, where each claim is in the paper.

A numbered line is a beat: one idea and one picture. Sentences are numbered inside it, so the third
sentence of line 12 is `12.3` everywhere in the tools.

## Style

Plain declarative sentences that a person would say aloud. `./video lint NAME` checks the following and
gives the line for each.

- No sentence that announces the next one. Say the thing.
- No question followed by a short answer for effect.
- No "it is not X, it is Y". Say what it is.
- No dramatic fragments, no colon before a reveal, no dashes, no ellipses.
- No praise words for the result or the authors.
- Nothing the voice cannot say: digits, symbols, Greek letters, brackets, abbreviations with periods.
  Write "ten to the minus five", "the field strength F".
- Sentences under about thirty-five words. Beats under about ninety.
- Read an equation aloud only when a listener could follow it by ear. Otherwise the picture shows it and
  the narration says what it means.

About 1,000 words make five minutes at the default pace. Reach the length by choosing what to cover.
Do not compress an argument to fit: cut a topic instead.

## The second reader

A second agent reads the paper and the script and answers every file in `checks/`. See checks/README.md.
