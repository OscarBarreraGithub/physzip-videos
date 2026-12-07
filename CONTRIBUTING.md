# Contributing

This repository improves when someone makes a video, sees what is wrong with it, and writes that down.
You do not need to write code, and you do not need a GitHub account.

## The one rule

Nothing is sent from your machine unless you have read it and said yes. An agent prepares a
contribution as a file in `contributions/`, shows it to you, and asks. It sends only after your yes.
If you say no, nothing happens.

A contribution never contains your video, the text of the paper, or what the agent learned about you.
A paper-and-script pair names the paper, and for your own paper that tells readers you are an author.

## Two ways to send

**Publicly, as a GitHub issue.** Anyone can read it and reply. Your agent opens it, or gives you a link
that opens the issue already filled in, and you press Submit.

    ./video contribute send contributions/FILE.md --to github --user-said-yes

**Privately, to PhysZip.** It goes to the maintainers, who read it and publish what is useful. Use this
when you would like someone to look before it is public. The form on https://phys.zip/videos does the
same thing without an agent.

    ./video contribute send contributions/FILE.md --to physzip --user-said-yes

## What to contribute

**A lesson.** One remark about a video and the rule it suggests: "the script used a term two lines before
explaining it", "the voice read the equation aloud and nobody could follow". Your agent collects these in
`lessons/mine.md` as you work. `./video contribute lesson` prepares them.

**A check.** When a reader of the script could have caught the problem, the lesson belongs in `checks/` as
a question the second reader answers for every video. checks/README.md says how to write one.

**A paper and its script.** `./video contribute pair NAME` gathers the notes that map the paper to the
video, the outline, the script, the second reader's review and the feedback log. With enough of these
side by side, the common decisions show: what gets cut, what an introduction turns into, where authors
and agents disagree. They are most valuable when you wrote the paper, because then the changes you asked
for come from knowing the real motivation.

**A style or a voice.** These carry files, so they come as a pull request. styles/README.md and
voices/README.md say what a folder or an entry needs. Name the source and its licence in the credit.

**A fix to a tool.** A false alarm from the linter, the audit or the listening check is worth reporting
with the sentence that caused it.

## Pull requests

1. `./video selftest` passes.
2. `./video contribute changes` lists what you changed and checks it for private details.
3. Open the pull request with the template. One change in each pull request is easiest to review.

## For maintainers: the private route

`contribute.json` holds the address the private route posts to. It expects an endpoint that accepts

    POST /api/videos/contributions      Content-Type: application/json
    { "kind": "lesson" | "pair" | "changes" | "other", "title": "...", "body": "markdown",
      "contact": "optional", "consent": true, "via": "agent" | "form" }

and answers 201. It should refuse a body without `"consent": true`, limit the size (200 KB is ample) and
the rate, store what it receives where only maintainers can read it, and publish nothing by itself.
