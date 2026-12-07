# The demo video

The [physics.mp4 overview](https://physzip.com/video) plays the 53-second captioned film in [physzip/demo.mp4](../../physzip/demo.mp4). The published narration uses Higgs Audio v2. The script, scene drawings and original gallery of 24 illustrations are in this directory. The example configuration uses Russell so a fresh narration can be made on a CPU.

To render your own version with the example voice or another installed voice, run the following from the repository root.

```sh
./video lint demo
./video review demo
./video voice demo
./video check demo
./video audit demo
./video sheet demo
./video render demo
./video status demo
```

For an approved replacement, preserve the audio and subtitle tracks when encoding the web copy. PhysZip plays clips up to 12 MiB inline. Put the finished file at `physzip/demo.mp4` and run `./video overview` to refresh the poster and duration. Publish both the movie and the generated `physzip/index.html` together.
