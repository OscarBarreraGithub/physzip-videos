# 4. Voice

    ./video voice NAME      narrates the script sentence by sentence
    ./video check NAME      listens to the result

## Choosing a voice

`voices/voices.json` lists the voices with a sample of each. The default is `phonon:Russell` at pace
`tight`. Set `"voice"`, `"speed"` and `"pace"` in `video.json`. When the person is unsure, let them hear
the same lines in several voices:

    ./video audition NAME --lines 1-3 phonon:Russell phonon:Maeve kokoro:af_heart

If a voice sounds flat, change the voice. If it sounds slow, shorten the pauses (`pace`) before raising
the speed. A voice pushed beyond its natural speed sounds rushed.

## The two listening checks

An agent cannot hear. Two recognisers listen to every sentence.

**Words.** A speech recogniser writes down what it hears, and that is compared with the script. A
difference is either a mispronunciation or the recogniser's spelling. Read each one. For a real
mispronunciation, add a respelling to `"say"` in `video.json` (for example `["Majorana", "Mah-yo-rah-nah"]`),
or reword the sentence. For a spelling difference, add the pair to `"heard"`.

**Sounds.** A second recogniser writes the sounds it hears, and they are compared with a pronouncing
dictionary for every uncommon word and every term you list under `"ipa"`. This catches what the first
check cannot: a term the recogniser writes correctly although it was said wrongly. It found "quarks"
spoken as "corks" in a finished video.

    ./video terms NAME                    the terms held to exact sounds, with their targets
    ./video hear NAME 12.3                one sentence: sounds wanted and sounds heard, word by word
    ./video try NAME 12.3 quarks kworks qworks     hear respellings inside the real sentence

Names of people need care. Look up how a name is said, put the target under `"ipa"`, and respell until
the check passes.

## What these checks do not tell you

They compare words and sounds. They do not judge whether the voice is pleasant, natural or well paced.
Say so in the report, and ask the person to listen to the first thirty seconds before anything else.
