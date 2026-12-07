# Voices

`voices.json` lists the voices offered by default. Each has a clip in `clips/` that says "This is the
NAME voice from phys dot zip slash video". Set `"voice"` in a video's `video.json` to the `voice` field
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

A voice from a new engine also needs a small class in `engine/tts.py`. Put CPU dependencies in
`requirements.txt` and optional GPU dependencies in `requirements-gpu.txt`.
Only voices whose licence allows this use, and never a clone of a real person's voice without their consent.

## GPU voices

This advanced setup is for people who request a GPU voice and have a compatible GPU. The standard
setup and its default narrator run on a CPU. `"planned"` in `voices.json` holds two
places for voices from larger models that need a GPU. The overview page shows each as a button with no
clip and says below the row that a GPU is required. The first is chosen and described below. The second is open. To fill a
place, on a machine with a GPU:

1. Run `./setup.sh` and `./video selftest` first, so the CPU voices and the checks work there. On Linux
   `./setup.sh` installs the CPU build of PyTorch. Install the CUDA build of `torch` and `torchaudio` into
   `.venv` afterwards, and confirm that `torch.cuda.is_available()` is true. If the compute nodes have no
   internet, download the weights on a login node first.
2. Wrap the model as a class in `engine/tts.py` beside `Pocket`, and add it to `ENGINES`. The class takes
   `(voice, speed)`, sets `self.sr`, and `say(text)` returns mono float32 samples. Import the model's
   package inside `__init__`, so a computer with no GPU still runs every other voice. List the package in
   a new `requirements-gpu.txt`, not in `requirements.txt`.
3. Move the entry from `"planned"` to `"voices"`, with the fields in "Adding a voice". Say in `about`
   that it needs a GPU. Use one of the model's stock voices.
4. `./video voices ID` makes the clip and checks it. Then `./video audition NAME phonon:Russell ENGINE:VOICE`
   reads the same lines of a video in both, to compare on physics sentences.
5. Run `./video overview` and commit the rebuilt `physzip/index.html` with the voice changes.
   [physics.mp4](https://phys.zip/video) serves the page from this repository’s `main` branch.

### The first place: Higgs Audio v2, smart voice

- The weights are `bosonai/higgs-audio-v2-generation-3B-base` with the tokenizer
  `bosonai/higgs-audio-v2-tokenizer`. The code and its usage notes (`README_V2.md`) are at
  https://github.com/boson-ai/higgs-audio. Its authors recommend a GPU with 24 GB of memory.
- In smart voice mode no reference audio is given, and the model chooses a voice from the text. The engine
  here reads one sentence at a time, so each sentence could come out in a different voice. Make four smart
  voice takes of one paragraph of physics, let the person choose one by ear, keep that take in
  `voices/refs/`, and give it as the reference audio for every sentence. The reference is the model's own
  output, so it is nobody's real voice.
- The code is under Apache 2.0. The weights are under the Boson Higgs Audio 2 Community License, which is
  built on the Meta Llama 3 Community License. Read the `LICENSE` in the model repository before adding the
  voice. It asks a project that uses the model to show a credit line that it gives word for word. Put that
  line in the credits of the main `README.md`, and show it to the person first.
- Higgs Audio v3 has a research and non-commercial licence. Stay on v2.
