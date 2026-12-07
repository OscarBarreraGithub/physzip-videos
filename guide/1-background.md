# 1. Background: who the video is for

The same paper makes four different videos depending on who watches. The person says which one they
want. Ask once, at the start.

## The four levels

**g. General audience.** A curious person with no training in physics. They want the popular-science
account. The script is built from the paper's motivation and conclusions, in everyday language and
without equations. Every technical word is replaced by a plain one or explained with an everyday
comparison. A comparison may be added to explain a step. The order and the claims still come from the paper.

**a. Outside the subfield.** A first-year graduate student, or a researcher from another subfield. They
want an intuitive, high-level picture. The script is built mostly from the paper's motivation,
introduction and conclusions. The body of the paper appears as a short account of what was done and what
came out. Every term of the subfield is explained before it is used.

**b. In the subfield.** They know the field and have not read this paper. They want a self-contained
account of the whole of it. The script has a short motivation and then goes through the paper section
by section. The standard tools of the field are named and used without being taught. What is particular
to this paper is explained.

**c. Already has the idea.** They more or less know what the paper claims and want the mechanics. The
script is the paper itself: the setup, the key steps of the derivation or method, the results and their
limits. The motivation takes a few sentences.

At every level the video says what the paper did, what is new in it, and what to take away. An
introductory video that explains the field and never reaches the paper has failed.

The definitions the tools use are in `levels.json` in this folder.

## Tailored to one person

The person can say who they are instead of choosing a letter. Then:

1. Look them up, using public professional sources only: their institutional page, their papers, their
   listed position. Do not search for anything else.
2. Write two or three sentences in `video.json` under `"viewer"`: their position, the areas they have
   published in, and what in this paper lies outside those areas.
3. Write level b for that viewer. Skip what their own work shows they know. Build what they have not
   worked on.
4. Tell them what you assumed about them, in one sentence, so they can correct it.

What you found stays in the video folder. It is never part of a contribution.

## If nobody answers

Use level a, and say in the report that the level was assumed.
