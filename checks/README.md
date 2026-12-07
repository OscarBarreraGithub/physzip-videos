# The checks a second reader makes

After the script is written and before any audio or picture is made, a second agent reads the paper and
the script and answers every check in this folder. It has not seen the writer's notes. The video cannot
be delivered until each check reads pass for the script as it stands (`./video review NAME`).

`frames.md` is a different check. It is made later, on the pictures, by a second agent that looks at the
contact sheets. AGENTS.md, step 7, says when.

Each numbered file is one check of the script. The first line is its title. The text says what to look for, what counts as a
finding, and when to pass.

## Adding a check

When a video came out badly for a reason a reader of the script could have caught, write that reason
down as a check:

1. Add a file here, named with the next number and a short name, for example `8-one-example-throughout.md`.
2. Say what to look for, what a finding is, and end with a sentence that starts with "Pass when".
3. To apply it only at some levels, add a line `Levels: a, b` under the title.
4. Run `./video review pendulum` to see it appear in the brief, then send it as a pull request (CONTRIBUTING.md).

Keep a check to one question. A check that asks for "overall quality" gives the reader nothing to look for.
