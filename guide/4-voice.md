# 4. Voice

    ./video voice NAME      narrates the script sentence by sentence
    ./video check NAME      listens to the result

## Choosing a voice

`voices/voices.json` lists the voices with a sample of each. The default is `phonon:Russell` at pace
`tight`. Set `"voice"`, `"speed"` and `"pace"` in `video.json`. When the person is unsure, let them hear
the same lines in several voices:

    ./video audition NAME --lines 1-3 phonon:Russell phonon:Maeve kokoro:af_heart

During an audition, try another voice if the first one sounds flat. If it sounds slow, try shorter
pauses before raising the speed.

## Matching an approved performance

Use the recording the person chose as the reference. Reuse the take when the words still fit and time
the pictures to it. For new words, check the speaker sample and model, the performance direction, how
much text was recorded in one take, pacing and pauses, and any tone processing. A continuous read gives
the speaker a chance to carry a thought across sentences. Cutting each sentence separately can change
that phrasing even with the same speaker and speed setting.

If the person hears a difference, compare those settings with the approved take and tell them what
changed. A pronunciation check can confirm the words. The listener judges the delivery.

## The two listening checks

An agent cannot hear. Two recognisers listen to every sentence.

**Words.** A speech recogniser writes down what it hears, and that is compared with the script. A
difference is either a mispronunciation or the recogniser's spelling. Read each one. For a real
mispronunciation, add a respelling to `"say"` in `video.json` (for example `["Majorana", "Mah-yo-rah-nah"]`),
or reword the sentence. For a spelling difference, add the pair to `"heard"`.

**Sounds.** A second recogniser writes the sounds it hears. They are compared with the shared list of
physics names and terms in `voices/lexicon.json` (Weyl is "vile", an eigenvalue has a hard g), with the
terms you list under `"ipa"` in `video.json`, and with a pronouncing dictionary for every other uncommon
word. This catches what the first check cannot: a term the recogniser writes correctly although it was
said wrongly. It found "quarks" spoken as "corks" in a finished video.

    ./video terms NAME                    the terms held to exact sounds, with their targets
    ./video hear NAME 12.3                one sentence: sounds wanted and sounds heard, word by word
    ./video try NAME 12.3 quarks kworks qworks     hear respellings inside the real sentence

Names of people need care. The dictionary guesses at a name it does not know, so the check fails on
every name that is in neither list (a `NAME` line). Look up how the name is said, put the sounds under
`"ipa"`, and respell until the check passes. If the dictionary's guess is right, list the guess.

A pronunciation you had to look up is worth sharing: the next video that says the word then gets it
right at the first try. `./video contribute sounds NAME` prepares your entries for `voices/lexicon.json`.
Like every contribution, it is sent only after the person has read it and said yes.

## What these checks do not tell you

They compare words and sounds. They do not judge whether the voice is pleasant, natural or well paced.
Say so in the report, and ask the person to listen to the first thirty seconds before anything else.
