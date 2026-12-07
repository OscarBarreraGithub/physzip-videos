"""Check pronunciation: compare the sounds actually spoken with the sounds the words should have.

Usage: PY -I engine/phonecheck.py videos/NAME                      every sentence of the narration  (./video check NAME)
       PY -I engine/phonecheck.py --terms videos/NAME              the words held to an exact target, with their targets
       PY -I engine/phonecheck.py --sentence videos/NAME 17.3      one sentence word by word, as it was heard
       PY -I engine/phonecheck.py --try videos/NAME 17.3 leptons lept-ons lep-tons
                                                                   how spellings of a word come out in sentence 17.3

A phoneme recogniser (wav2vec2, trained to write speech as IPA) transcribes each sentence into
sounds. Word-level speech recognition (check.py) cannot do this job: it writes "leptons" for a
voice that said "leptins", and "chiral" for one that said "shy-ral".

Four kinds of word:
  listed terms    words in voices/lexicon.json (the shared list of physics names and terms) and words
                  under "ipa" in video.json ("leptons": "lɛptɑnz", or a list of accepted forms).
                  video.json wins. Any difference from the listed sounds is reported.
  uncommon words  words that are rare in ordinary English (jargon). They are held to the
                  dictionary's sounds (espeak, US English). When the dictionary is wrong about a word,
                  list the word under "ipa" with the right sounds.
  names           an uncommon word with a capital in the middle of a sentence that is in neither list.
                  The dictionary only guesses at names, so the check fails until the name has been
                  looked up and listed under "ipa", with the dictionary's sounds if they are right.
  the rest        compared with the dictionary and reported only when far off.
Unstressed vowels are left out of every comparison, because fluent speech drops and merges them and the
recogniser cannot place them. A full vowel that goes missing ("leptons" said as "leptins") is still caught.
Fix a word with a respelling under "say" in video.json, found with --try, or reword the sentence.
A respelling that works in one sentence can fail in another, and each voice needs its own.
"""
import difflib
import json
import re
import sys
import unicodedata
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))  # python -I leaves the script's folder off the import path
import gates  # noqa: E402

MODEL = "facebook/wav2vec2-lv-60-espeak-cv-ft"
LEXICON = Path(__file__).resolve().parent.parent / "voices" / "lexicon.json"
RARE = 3.5  # words below this Zipf frequency (rarer than about three uses per million words) are checked strictly
STOP = set("the a an and as at of to in is it its or for that there their them you can has was be by on with from this these "
           "those so but not no does do how what where which who why if only one two both each own too".split())
# Sounds are compared after these steps, so that only differences a listener would call a
# mispronunciation remain. Two-letter vowels are kept whole first, so that "aɪ" does not lose its "ɪ".
WHOLE = [("aɪ", "A"), ("eɪ", "E"), ("ɔɪ", "O"), ("aʊ", "W"), ("oʊ", "o"), ("əʊ", "o"), ("iː", "I"), ("uː", "U")]
WEAK = "əɪᵻɐi"  # unstressed vowels: fluent speech drops, merges and moves them, and the recogniser cannot place them
# flaps, r-colouring, cot/caught, north/force, an unreleased p before t, a hard g after ng
MERGE = [("ɾ", "t"), ("ʌ", "ə"), ("ɚ", "r"), ("ɝ", "r"), ("ɜ", ""), ("ɹ", "r"), ("ɡ", "g"), ("ɒ", "ɑ"), ("ɔ", "ɑ"), ("u", "U"), ("ʊ", "U"),
         ("e", "ɛ"), ("a", "æ"), ("ɫ", "l"), ("or", "ɑr"), ("ft", "pt"), ("ŋg", "ŋ")]
PREFIX = {"anti": "ænt", "semi": "sɛm", "multi": "məlt"}  # said with "ee" or with "eye"; both are correct


def skeleton(symbols):
    """What is left of a word for comparison.

    Stress and length marks out, a doubled sound single, weak vowels out, equivalent sounds merged.
    A full vowel that turns weak ("leptons" said as "leptins") still shows, because the full vowel is missing.
    """
    s = re.sub(r"[ˈˌ.\-‿ ]", "", "".join(symbols))
    for a, b in WHOLE:
        s = s.replace(a, b)
    s = re.sub(r"(.)\1+", r"\1", s.replace("ː", ""))
    s = re.sub(f"[{WEAK}]", "", s)
    for a, b in MERGE:
        s = s.replace(a, b)
    return s


def accepted(key, skel):
    """The skeletons that count as correct for a target."""
    out = {skel}
    for word, start in PREFIX.items():
        if key.startswith(word) and skel.startswith(start):
            rest = skel[len(start):].lstrip("A")
            out |= {start + rest, start + "A" + rest}
    return out


class Recogniser:
    def __init__(self):
        import torch
        from huggingface_hub import hf_hub_download
        from transformers import Wav2Vec2FeatureExtractor, Wav2Vec2ForCTC
        self.torch = torch
        self.fe = Wav2Vec2FeatureExtractor.from_pretrained(MODEL)
        self.model = Wav2Vec2ForCTC.from_pretrained(MODEL).eval()
        vocab = json.load(open(hf_hub_download(MODEL, "vocab.json")))
        self.id2tok = {i: t for t, i in vocab.items()}
        self.blank = vocab.get("<pad>", 0)
        self.vocab = sorted((t for t in vocab if not t.startswith("<")), key=len, reverse=True)

    def heard(self, audio, sr):
        """The sounds in a clip, as a list of IPA symbols."""
        if sr != 16000:
            audio = np.interp(np.arange(0, len(audio), sr / 16000), np.arange(len(audio)), audio).astype(np.float32)
        x = self.fe(audio, sampling_rate=16000, return_tensors="pt")
        with self.torch.no_grad():
            ids = self.model(x.input_values).logits[0].argmax(-1).tolist()
        out, prev = [], None
        for i in ids:
            if i != prev and i != self.blank:
                tok = self.id2tok[i]
                if not tok.startswith("<") and tok != "|":
                    out.append(tok)
            prev = i
        return out

    def split(self, ipa):
        """Cut an IPA string into the recogniser's symbols, longest match first."""
        ipa, out, i = re.sub(r"[ˈˌ.\-‿]", "", ipa), [], 0
        while i < len(ipa):
            for tok in self.vocab:
                if ipa.startswith(tok, i):
                    out.append(tok); i += len(tok); break
            else:
                i += 1
        return out


_tok = None


def dictionary(words):
    """IPA for each word of a sentence, from espeak's US English dictionary."""
    global _tok
    if _tok is None:
        from kokoro_onnx.tokenizer import Tokenizer
        _tok = Tokenizer()
    ipa = _tok.phonemize(" ".join(words), lang="en-us").split()
    if len(ipa) != len(words):  # espeak merged or split something: fall back to word by word
        ipa = [_tok.phonemize(w, lang="en-us").replace(" ", "") for w in words]
    return ipa


_freq = {}


def uncommon(key):
    """True for a word rare enough in ordinary English that a voice may never have met it."""
    if key not in _freq:
        from wordfreq import zipf_frequency
        parts = [p for p in re.split(r"[-'’]", key) if len(p) > 2 and p != "s"] or [key]
        _freq[key] = len(key) > 3 and min(zipf_frequency(p, "en") for p in parts) < RARE
    return _freq[key]


def split_words(text):
    return re.findall(r"[A-Za-z0-9À-ÖØ-öø-ɏ'’\-]+", text)


def plain(word):
    """The word without accents and with a straight apostrophe: Kähler -> Kahler."""
    return "".join(c for c in unicodedata.normalize("NFKD", word) if not unicodedata.combining(c)).replace("’", "'").strip("'-")


def key_of(word):
    return plain(word).lower()


def lookup(terms, word):
    """The accepted sounds of a word from the lists, or None. A plural or a possessive is matched from the singular."""
    exact, key = plain(word), key_of(word)
    for k in (exact, key):  # a key with a capital (Lie) matches that spelling only
        if k in terms:
            return terms[k]
    for end in ("'s", "s"):
        for k in (exact[:-len(end)], key[:-len(end)]):
            if key.endswith(end) and k in terms:
                return [x + ("s" if x[-1] in "ptkfθ" else "z") for x in terms[k]]
    return None


def judge(rec, text, audio, sr, terms):
    """One entry per word: (word, wanted, heard, kind, ok) with kind 'listed', 'name', 'uncommon' or 'plain'."""
    words = split_words(text)
    listed = {i: lookup(terms, w) for i, w in enumerate(words) if lookup(terms, w)}
    want = [listed[i][0] if i in listed else d for i, d in enumerate(dictionary(words))]
    exp, owner = [], []
    for wi, ipa in enumerate(want):
        for s in rec.split(ipa):
            exp.append(s); owner.append(wi)
    got = rec.heard(audio, sr)
    # weak vowels line up with one another, so that a heard "ʌ" for the word "a" stays with that word
    sm = difflib.SequenceMatcher(None, [skeleton([s]) or "ə" for s in exp], [skeleton([s]) or "ə" for s in got], autojunk=False)
    said = [[] for _ in words]  # the heard symbols that line up with each word
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            for k in range(i2 - i1):
                said[owner[i1 + k]].append(got[j1 + k])
        elif op in ("replace", "insert"):
            wi = owner[min(i1, len(owner) - 1)] if owner else 0
            said[wi].extend(got[j1:j2])
    out = []
    for wi, w in enumerate(words):
        key, heard, b = key_of(w), "".join(said[wi]), skeleton(said[wi])
        if wi in listed:
            good = set().union(*(accepted(key, skeleton(rec.split(x))) for x in listed[wi]))
            out.append((w, " or ".join(listed[wi]), heard, "listed", b in good))
        elif uncommon(key) and wi > 0 and w[0].isupper() and not w.isupper():
            out.append((w, want[wi], heard, "name", False))  # the dictionary guesses at names
        elif uncommon(key):
            out.append((w, want[wi], heard, "uncommon", b in accepted(key, skeleton(rec.split(want[wi])))))
        else:
            a = skeleton(rec.split(want[wi]))
            out.append((w, want[wi], heard, "plain", key in STOP or len(a) < 5 or difflib.SequenceMatcher(None, a, b).ratio() >= 0.5))
    return out


def table(cfg):
    """Word -> accepted sounds: the shared list in voices/lexicon.json, then this video's own "ipa" entries on top."""
    terms = {k: v["ipa"] for k, v in json.loads(LEXICON.read_text())["words"].items()} if LEXICON.exists() else {}
    terms.update({key_of(k): ([v] if isinstance(v, str) else list(v)) for k, v in cfg.get("ipa", {}).items()})
    return terms


def load(folder):
    cfg = json.loads((folder / "video.json").read_text()) if (folder / "video.json").exists() else {}
    terms = table(cfg)
    tl_path = folder / "timeline.js"
    if not tl_path.exists():
        raise SystemExit(f'no timeline.js in {folder}: run "./video voice {folder.name}" first')
    return cfg, terms, json.loads(tl_path.read_text().split("=", 1)[1].rstrip().rstrip(";"))


def show_terms(folder):
    cfg, terms, tl = load(folder)
    own = {key_of(k) for k in cfg.get("ipa", {})}
    seen = {}
    for cid, c in tl["cues"].items():
        words = split_words(c["text"])
        for wi, (w, d) in enumerate(zip(words, dictionary(words))):
            k, have = key_of(w), lookup(terms, w)
            if have or uncommon(k):
                src = ("video.json" if k in own else "lexicon") if have else "GUESS" if wi > 0 and w[0].isupper() and not w.isupper() else "dictionary"
                seen.setdefault(k, [" or ".join(have) if have else d, src, cid, 0])[3] += 1
    print(f"{'word':20s} {'sounds wanted':28s} {'from':11s} first in   uses")
    for k, (ipa, src, cid, n) in sorted(seen.items()):
        print(f"{k:20s} /{ipa + '/':27s} {src:11s} {cid:>8s}   {n}")
    print(f'{len(seen)} words are held to an exact target. "lexicon" rows come from voices/lexicon.json. Read the "dictionary" rows:\n'
          'where the dictionary has a term wrong, list the word under "ipa" in video.json with the right sounds, in the same\n'
          'symbols. A "GUESS" row is a name the dictionary does not know. Look up how it is said and list it; the check fails until then.')


def try_spellings(folder, cid, word, cands):
    import narrate
    import tts
    cfg, terms, tl = load(folder)
    if cid not in tl["cues"]:
        raise SystemExit(f"no sentence {cid} in the timeline")
    text = tl["cues"][cid]["text"]
    if not re.search(r"(?<![A-Za-z])" + re.escape(word) + r"(?![A-Za-z])", text):
        raise SystemExit(f'sentence {cid} has no word "{word}": {text}')
    engine = tts.make(cfg.get("voice", "phonon:Russell"), cfg.get("speed", 1.0))
    table = narrate.say_table(cfg, engine)
    rec = Recogniser()
    forced = dict(terms)
    forced.setdefault(key_of(word), lookup(terms, word) or [dictionary([word])[0]])
    print(f"sentence {cid}: {text}\nwanted /{' or '.join(forced[key_of(word)])}/")
    for cand in [None] + cands:
        spoken = narrate.fix(text, table) if cand is None else narrate.fix(re.sub(r"(?<![A-Za-z])" + re.escape(word) + r"(?![A-Za-z])", cand, text), table)
        res = [r for r in judge(rec, text, engine.say(spoken), engine.sr, forced) if key_of(r[0]) == key_of(word)]
        for w, want, heard, kind, ok in res[:1]:
            print(f"  {'as it is now' if cand is None else cand:18s} heard /{heard}/  {'ok' if ok else 'off'}")
    print(f'To use a spelling, add ["{word}", "SPELLING"] to "say" -> "{engine.name}" in video.json, then voice and check again.\n'
          'Use a longer phrase on both sides to change this sentence only.')


def show_sentence(folder, cid):
    """Every word of one sentence of the narration as it was heard."""
    cfg, terms, tl = load(folder)
    if cid not in tl["cues"]:
        raise SystemExit(f"no sentence {cid} in the timeline")
    c = tl["cues"][cid]
    audio, sr = sf.read(folder / "audio" / "narration.wav", dtype="float32")
    clip = audio[max(0, int((c["start"] - 0.1) * sr)): int((c["end"] + 0.1) * sr)]
    rec = Recogniser()
    print(f"sentence {cid}: {c['text']}\nall the sounds heard: {' '.join(rec.heard(clip, sr))}")
    for w, want, heard, kind, ok in judge(rec, c["text"], clip, sr, terms):
        print(f"  {w:18s} {kind:9s} wanted /{want}/  heard /{heard}/  {'' if ok else '<-- off'}")


def main():
    if sys.argv[1] == "--sentence":
        return show_sentence(Path(sys.argv[2]).resolve(), sys.argv[3])
    if sys.argv[1] == "--terms":
        return show_terms(Path(sys.argv[2]).resolve())
    if sys.argv[1] == "--try":
        return try_spellings(Path(sys.argv[2]).resolve(), sys.argv[3], sys.argv[4], sys.argv[5:])
    folder = Path(sys.argv[1]).resolve()
    cfg, terms, tl = load(folder)
    rec = Recogniser()
    audio, sr = sf.read(folder / "audio" / "narration.wav", dtype="float32")
    counts = {"listed": 0, "name": 0, "uncommon": 0, "plain": 0}
    checked = set()
    for cid, c in tl["cues"].items():
        clip = audio[max(0, int((c["start"] - 0.1) * sr)): int((c["end"] + 0.1) * sr)]
        for w, want, heard, kind, ok in judge(rec, c["text"], clip, sr, terms):
            if kind != "plain":
                checked.add(key_of(w))
            if not ok:
                counts[kind] += 1
                if kind == "name":
                    print(f"{cid:>5}  NAME     {w:16s} no listed sounds. The dictionary guesses /{want}/  heard /{heard}/")
                    continue
                label = {"listed": "TERM    ", "uncommon": "uncommon", "plain": "word    "}[kind]
                print(f"{cid:>5}  {label} {w:16s} wanted /{want}/  heard /{heard}/")
    bad = sum(counts.values())
    summary = (f"{counts['listed']} listed terms and {counts['uncommon']} uncommon words off target, {counts['name']} names with no listed sounds, "
               f"{counts['plain']} other words far from the dictionary; {len(checked)} distinct terms held to exact sounds in {len(tl['cues'])} sentences")
    print(summary)
    if counts["name"]:
        print('A NAME line is a name that is in neither voices/lexicon.json nor "ipa" in video.json. Look up how it is said (the person,\n'
              'a recorded talk, an encyclopedia), then list it under "ipa" in video.json. If the guess is right, list the guess.\n'
              f'"./video contribute sounds {folder.name}" prepares your entries for the shared list.')
    if bad - counts["name"]:
        print(f'For each line: try respellings with "./video try {folder.name} SENTENCE WORD spelling1 spelling2", or reword.\n'
              'If the voice is right and the target is wrong (a name the dictionary does not know), put the right sounds under "ipa".')
    gates.record(folder, "sounds", bad == 0, summary, "audio")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
