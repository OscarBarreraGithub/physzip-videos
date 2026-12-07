# 5. A video of your own paper

When the person wrote the paper, they know things the paper does not say: why the work was done, what
surprised them, what readers get wrong. The video should use that. So the agent asks, and the script is
written together.

    ./video paper 2401.01234 NAME --mine

This adds two files to the video folder and sets `"mode": "author"`.

## The steps

1. **Read the paper first.** Come to the conversation knowing it.
2. **Ask the questions in `AUTHOR.md`**, a few at a time: what should a viewer remember, why was the work
   done, what is new that people did not expect, who is it for, which one figure or result would they
   show, what is usually misunderstood, what may be left out. Write the answers down in their words.
3. **Draft `OUTLINE.md`.** One line for each beat: what it says and the picture. Start from the paper's
   order and from the answers. Keep it to a page.
4. **Go back and forth on the outline.** Show it. Change it as they say. The author may move things, drop
   a section, or open with a different motivation from the paper's introduction. Record each such
   decision and its reason at the end of `AUTHOR.md`.
5. **Write the script when they say the outline is right**, then show them the script before any audio.
6. **The second reader still runs.** Authors assume more background than anyone, and the reader stands in
   for the viewer. It is told that the order and motivation are the author's choice.
7. **Then voice, pictures and render**, as for any video.

`./video lint` will not pass in this mode until `AUTHOR.md` and `OUTLINE.md` are filled in.

## Why the record matters

At the end there is a paper and a script, and between them a record of how one became the other: what
was kept, what was cut, what the author changed and why. That record is useful to other people making
videos, and many of them side by side show what good videos have in common.

If the author agrees, `./video contribute pair NAME` prepares it for sharing. It contains the notes, the
answers, the outline, the script, the review and the feedback log. It names the paper and so its authors.
It does not contain the paper's text or the video. It is sent only after the author has read it and said yes.
