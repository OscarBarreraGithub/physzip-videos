# Lessons

Reviewed lessons to read before writing a script. For private notes and proposals, follow the
[PhysZip lessons guide](https://physzip.com/guide/lessons.md). Maintainers review approved proposals
in [.github/physzip-lessons/inbox/](../.github/physzip-lessons/inbox/) before adding guidance here.

Each entry: what was wrong, what to do, and where the rule now lives (if a tool enforces it).

## Script

- **The viewer could retell the example and still miss the paper.** Before recording, say in a few sentences
  what question the authors asked, why it mattered, and what the evidence establishes. Try replacing the
  example with another from the paper. The question should survive the swap.
- **The familiar opening used up the explanation.** Keep the sentence that tells a newcomer why the example
  tests the authors’ idea. If time is tight, shorten the analogy or cut a second result.
- **A clear retelling passed review for the wrong reason.** Ask a reader who has only the narration what
  question the film answered. Compare their answer with the paper’s introduction and conclusion. Captions,
  runtime and layout have their own checks. Report whether a person or an agent did the reading.
  [Second-reader check](../checks/3-what-the-paper-did.md)
- **The script announced what it was about to say.** Lines such as "But notice what that argument does not say"
  were heard as machine writing. Say the thing. Enforced by `./video lint`.
- **A result was presented as a pattern that happens to fit.** The script said that a structure "matches" an
  observation and moved on. The viewer wanted the mechanism. When the paper gives a reason, the script gives
  the reason; when the paper does not, the script says that the reason is open.
- **A claim was stated and never shown.** "The levels shift in a background field" needed the short piece of
  mathematics that shows the shift. One worked step on screen is worth more than three sentences that assert it.
- **The script was shortened until steps were missing.** Do not condense to hit a length. Cut a whole topic
  before cutting the middle of an argument. Checked by the second reader (checks/2-lost-in-the-cutting.md).
- **The video explained the field and not the paper.** Even an introductory video says what this paper did,
  what is new and what to take from it. Checked by the second reader (checks/3-what-the-paper-did.md).
- **The agent invented its own story.** The paper already has an order and a motivation. Use them.
  Checked by the second reader (checks/4-follows-the-paper.md).
- **A revision changed more than was asked.** When the person asks for one change, make that change and leave
  the rest of the script as it was.

## Voice

- **The same speaker sounded different in the revision.** Use the approved take as the reference for the
  delivery. Changing the direction, recording one sentence at a time, or shortening pauses can all be
  audible. [Matching an approved performance](../guide/4-voice.md#matching-an-approved-performance)
- **The first voice was slow and flat.** The default is now a livelier voice at a tighter pace
  (`phonon:Russell`, pace `tight`). Offer two or three voices with `./video audition` when the person is unsure.
- **Faster is not the fix for flat.** A voice pushed past its natural speed was "going too fast". During an
  audition, try a different voice or pause length before changing speed.
- **Terms were mispronounced, and the agent could not hear it.** "Leptons" came out wrong in the first seconds
  of a video. Every narration is now listened to twice by tools: once for the words, once for the sounds of
  each term (`./video check`). The second check found "quarks" spoken as "corks" in a finished video.

## Pictures

- **Text ran into other text.** An agent cannot watch the video. The layout of every frame is measured
  (`./video audit`) and one frame per sentence is put on contact sheets to look at (`./video sheet`).
- **The picture changed before or after the word.** Things appear on the word that names them
  (`cw("3.2", "word")`), using measured word times.

## Working with the person

- **The viewer had to watch another cut to correct the premise.** When someone says the film misses the
  point, discuss the corrected premise in words first. Give them a chance to correct that reading before
  spending their time on another render.
- **A one-pass video is a draft.** It is usually accurate and dull, and it tends to miss why the result is
  interesting. Say so when handing it over, and ask what is missing.
