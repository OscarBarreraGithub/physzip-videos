# Voices

`voices.json` lists the voices offered by default. Each has a clip in `clips/` that says "This is the
NAME voice from phys dot zip slash videos". Set `"voice"` in a video's `video.json` to the `voice` field
of the one you want, for example `"phonon:Maeve"`.

All of them run on a CPU with no account. The models are Phonon 31M by Gradium and Kokoro-82M by hexgrad,
both under the Apache 2.0 licence. `engine/tts.py` shows how an engine is wrapped.

## How physics words are said

`lexicon.json` is the shared list of names and terms with the sounds they must have: Weyl, 't Hooft,
Schwarzschild, eigenvalue, lepton, and about a hundred more. `./video check` holds every voice to it.
A model wrote the first entries, and no physicist has gone through all of them. If an entry is wrong,
or a name you needed is missing, correct the file and send the change: one correction fixes the word in
every later video. `./video contribute sounds NAME` prepares the entries a video added.

## Adding a voice

1. Add an entry to `voices.json`: `id`, `name`, `voice` (engine and voice name), `speed`, `pace`, a short
   `about`, and the `model`, `by`, `url` and `licence` of the model it comes from.
2. `./video voices ID` makes its clip and plays it to the speech recogniser. The clip passes only if every
   word of the line is heard. If the name is not heard, add a respelling for it under `"say"` in the entry.
3. `./video overview` puts it on the overview page.
4. Send a pull request with the entry and the clip.

A voice from a new engine also needs a small class in `engine/tts.py` and its package in `requirements.txt`.
Only voices whose licence allows this use, and never a clone of a real person's voice without their consent.
