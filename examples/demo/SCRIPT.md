# phys.zip Videos: video script

Narration only. Source: this repository (README.md and AGENTS.md).
Level: a.
Audience: a physicist who uses a coding agent and has not seen this repository.
Each numbered line is one beat; the picture changes with its sentences.
Style: plain declarative sentences. See guide/2-script.md.

---

## The request

1. Give a coding agent this repository and an arXiv number.

## From paper to film

2. It reads the paper, writes a script that follows it, and narrates a video.
3. It draws Feynman and Penrose diagrams, lights up the terms of an equation, and marks the paper's own figures.

## The checks

4. A second agent checks the script against the paper, and a listening check tests the pronunciation.

## One correction, every video

5. If a video gets something wrong, you can contribute a fix to the open-source repository, where it is reviewed. For example, when one physicist says how Weyl is pronounced, every later video says it correctly.

## Tailored to the viewer

6. You can tailor the videos to your expertise level to quickly learn new papers, or create general-audience popular science videos based on your own work. (pause)

---

## Notes

- This is a forty-second introduction to the repository. It has no paper behind it. Its claims are the README's.
- The first sentence of line 5 was asked for by the person after the second cut: a mistake can be fixed for everyone through open-source contributions that are checked. CONTRIBUTING.md has the route: a contribution is a public GitHub issue or a pull request, and a pull request has to pass the self-test and is reviewed.
- The four frames of beat 3 are each drawn in the look of one of the repository's four styles (whiteboard, Manim, Slate, motion graphics), as the person asked. They are drawn by this video's own scene code to match the styles' preview clips. The narration does not mention styles.
- Line 6 is the person's own wording, given after the first cut. It replaced "The first cut is a draft, and every shared correction improves the next video." at their request. The levels (g, a, b, c) and the author's own paper (`--mine`) are steps 1 and 2 of AGENTS.md.
- The page and the figure on screen are from arXiv:1905.08255 (Penington), which was used to test the figure tools. The Feynman diagram and the equation are samples and are not from that paper.
- "Every later video says it correctly" holds once the correction is in voices/lexicon.json, because ./video check fails a voice that says a listed word with other sounds. Weyl is in that list ("vile"). A correction is shared only when the person says yes; the first sentence of line 5 ("you can contribute a fix") carries that. The second sentence is the person's wording ("For example, when one physicist says how Weyl is pronounced"), given after the third cut.
- The checks (beat 4) come after the drawing (beat 3) so that the listening check sits next to the Weyl example in beat 5. The script states no sequence of steps.
- The field (theoretical high-energy physics) and the repository's name are on screen with beat 1 and are not spoken.
- Round one of the review asked for the consent condition in 5.1, the first cut as a draft, the README's mechanism in the old line 6, "pronunciation" in 4.1, "script" introduced in 2.1, and the field. All six were taken. The draft sentence then left with the old line 6, as the person asked.
