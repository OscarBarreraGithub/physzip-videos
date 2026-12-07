# The second look at the frames

This check is made on the pictures, after `./video sheet NAME` and before the render. The six script
checks read the words. Nothing else reads the pictures against the paper.

Start a second agent that has not seen the scenes being written. Give it the contact sheets in
`out/sheets/`, the script, and `paper/paper.tex`. Ask it to do this, in this order:

1. For each frame, say in one line what it shows, before reading the sentence that goes with it. Where
   that differs from what the sentence says, the picture does not carry the sentence.
2. Compare every equation on screen with the paper: each sign, each index and its position, each factor,
   each limit of an integral or a sum. Give the equation number or the line of `paper.tex`.
3. Check every arrow, mark and count. An arrow points at the thing the sentence names. Three things
   named are three things drawn.
4. Check that the picture and the voice use the same names and the same symbols for the same things, and
   that a colour means one thing throughout.
5. Check that every figure from the paper carries its figure number and the paper.
6. Say which frames could not be read at the size of the sheet. Look at those full size with
   `./video stills NAME "3.1@0.9"`.

Fix what it finds and make the sheets again. Write in the report who made this check and what it found.
If no second agent can be started, make the check yourself from the list and say so in the report.

Pass when every equation on screen is the paper's, and each frame shows what its sentence says.
