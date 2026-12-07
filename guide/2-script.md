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
- Keep the paper's strength of claim, in both directions. Where it models, estimates or conjectures, the
  script does not say it shows or proves. Where it proves, derives or computes, the script does not say it
  studies, explores or suggests.
- A condition travels with its claim: the regime, the order of approximation, the gauge, the assumption.
  It is in the sentence that makes the claim, or on screen with it. A bound stays a bound.
- Every number comes from the paper, or is marked in the notes as computed or illustrative.
- One name for one thing, and it is the paper's name. A symbol keeps one meaning.
- A step the paper skips and the script fills in is marked in the notes as ours, so the second reader checks it.
- Keep the paper's order without giving a tour of it. The subject of a sentence is the physics. "The
  authors" appears where it marks how strong a claim is.
- A joining word ("so", "therefore", "because") stands only where the paper makes that link.
- Where the script says why the work matters, it gives a consequence: what can now be said, computed or
  excluded.

`NOTES.md` is where this is worked out: one row for each section of the paper, and what the video keeps
of it.

## In order

Plan the order before writing a sentence. In `NOTES.md`, each row of the section table says what the
viewer has after it. Then write so that the script can be followed in one pass:

- A beat uses only what earlier beats gave, and what this viewer already knows.
- Nothing is promised for later. If a thing matters at minute three, it is introduced at minute three.
- Nothing is taken up a second time to add what was missed the first time.

The paper's own order usually gives this. When a draft jumps back and forth, look for the place where it
left the paper's order. `checks/7-in-order.md` is the second reader's check, and `./video lint` rejects
phrases such as "more on this later".

## Depth by level

| | level g | level a | level b | level c |
|---|---|---|---|---|
| motivation and introduction | most of the video | most of the video | a short opening | a few sentences |
| body of the paper | what was done, in one or two beats | what was done, in a few beats | section by section | the key steps, in detail |
| results and conclusions | what came out and why it matters | what came out and why it matters | each result | results and their limits |
| terms of the subfield | replaced by everyday words | explained before use | used | used |
| equations | none | few, on the picture | as needed | as needed |

At levels b and c the names, symbols and standard methods of the viewer's field are used without comment.
What the paper itself introduces or changes is explained once. Explaining what the viewer already knows
is a fault, and the second reader looks for it.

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
sentence of line 12 is `12.3` everywhere in the tools. `(pause)` after a sentence leaves about a second
of silence there.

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

## Techniques

Everything above is required. Ways of writing that help some papers and some viewers are in `skills/`,
and the choice among them is yours.

## The second reader

A second agent reads the paper and the script and answers every file in `checks/`. See checks/README.md.
