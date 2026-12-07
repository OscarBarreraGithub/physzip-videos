# Contributing

This repository improves when someone makes a video, sees what is wrong with it, and writes that down.
You do not need to write code.

## The one rule

Nothing is sent from your machine unless you have read it and said yes. An agent shows you the full proposed contribution and asks where it may be sent. It sends only after your yes.
If you say no, nothing happens.

A contribution never contains your video, the text of the paper, or what the agent learned about you.
A paper-and-script pair names the paper, and for your own paper that tells readers you are an author.

## How to send

Pronunciations, tool changes and paper-and-script examples can be sent as GitHub issues. Your agent opens it, or gives you a link
that opens the issue already filled in, and you press Submit.

    ./video contribute send contributions/FILE.md --user-said-yes

A contribution is reviewed before it goes into the repository. A maintainer reviews the proposal, and a
pronunciation is checked against its source before it joins the shared list.

## What to contribute

**A lesson.** The agent asks before keeping a private note. For a lesson that would help others, it
shows the complete de-personalized Markdown, names the repository and audience, and asks separately
before adding that one file to [the lesson inbox](.github/physzip-lessons/inbox/). The
[PhysZip lessons guide](https://physzip.com/guide/lessons.md) sets out the choices and when to ask again.

**A pronunciation.** A name or a term the voice got wrong, with the right sounds. `voices/lexicon.json`
is the shared list, and every video's voice is held to it, so one correction fixes the word for everyone.
`./video contribute sounds NAME` prepares the entries a video added.

**A check.** When a reader of the script could have caught the problem, the lesson belongs in `checks/` as
a question the second reader answers for every video. checks/README.md says how to write one.

**A paper and its script.** `./video contribute pair NAME` gathers the notes that map the paper to the
video, the outline, the script and the second reader's review. With enough of these
side by side, the common decisions show: what gets cut, what an introduction turns into, where authors
and agents disagree. They are most valuable when you wrote the paper, because then the changes you asked
for come from knowing the real motivation.

**A style or a voice.** These carry files, so they come as a pull request. styles/README.md and
voices/README.md say what a folder or an entry needs. Name the source and its licence in the credit.

**A drawing technique.** A way to draw one kind of picture well: a diagram your subfield uses, or a kind
of plot. It is a few sentences and one short example on a page in `skills/`, with code where the drawing
needs it. Every agent reads those pages, so one good technique improves that picture in everyone's
videos. skills/README.md says what a page needs.

**A fix to a tool.** A false alarm from the linter, the audit or the listening check is worth reporting
with the sentence that caused it.

## Pull requests

1. `./video selftest` passes.
2. `./video contribute changes` lists what you changed and checks it for private details.
3. Open the pull request with the template. One change in each pull request is easiest to review.
