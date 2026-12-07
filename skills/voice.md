# Voice

Things that can be done with the narration beyond the defaults. guide/4-voice.md has the method for
choosing a voice and for the listening checks, which are not optional.

## A pause

Write `(pause)` after a sentence in `SCRIPT.md`, and the narration leaves about a second of silence
there:

    7. The entropy then follows the Page curve. (pause) After the Page time it falls.

Use it after an equation appears, so the viewer can read it, and after the main result. A pause after
every sentence makes the video slow. `./video lint` rejects a mark that is not at the end of a sentence.

## Let the person hear the opening first

The pictures take the longest to make, and they are timed to the audio. Before drawing, play the
person the first half minute:

    ./video audition NAME --lines 1-3 phonon:Russell phonon:Maeve kokoro:af_heart

They choose a voice and a speed, and say if the opening sounds wrong. Changing either after the
pictures are drawn means timing every scene again.

## A name the voice gets wrong

Look up how the person says their own name, or how the field says the term. Put the target sounds
under `"ipa"` in `video.json`, then try spellings inside the real sentence until the check passes:

    ./video try NAME 12.3 Majorana "Mah-yo-rah-nah" "My-oh-rah-na"

A spelling that works for one voice may not work for another, so the respelling is stored for each voice.

## Reading an expression aloud

When an expression is read aloud, a listener should be able to write it back from the sentence alone:
"a over the quantity b plus c", "the trace of rho log rho". If that cannot be done in one breath, the
picture shows the expression and the narration says what it means.

## From

The pause mark: [manoletre/explainer-video](https://github.com/manoletre/explainer-video), [Lunamos/paper2video](https://github.com/Lunamos/paper2video), [ANRGUSC/proof2video](https://github.com/ANRGUSC/proof2video), [vincentsch/explainroo](https://github.com/vincentsch/explainroo).
Hearing the opening before the pictures: [lucastononro/paper-videos](https://github.com/lucastononro/paper-videos).
An expression that can be written back: [ultrasaurus/math-to-speech](https://github.com/ultrasaurus/math-to-speech).
