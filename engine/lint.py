"""Read a script the way a tired listener and a text-to-speech voice will, before any audio is made.

Usage: PY -I engine/lint.py videos/NAME        (./video lint NAME)    exits 1 when an error remains

Two kinds of finding:
  ERROR  has to change: something a voice cannot say (digits, symbols, brackets, "e.g."),
         a line that breaks the script format, or a phrasing reviewers of earlier videos rejected.
  warn   read the sentence again; change it, or leave it if it is right as it stands.
The rules and where they come from are in guide/2-script.md and lessons/shared.md.
It also reads the words drawn on screen (string literals in scenes/*.js) for the same phrasings.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # python -I leaves the script's folder off the import path
import gates  # noqa: E402
import narrate  # noqa: E402

# ---- phrasings -------------------------------------------------------------------------------
# Lines that announce that something is coming instead of saying it.
ANNOUNCE = [
    r"\bbut notice\b", r"\bnotice (that|what|how)\b", r"\bhere(?:'s| is) (the thing|where|why|what|how|the catch|the twist|the key)\b",
    r"\blet(?:'s| us) (dive|dig|unpack|break (it|this) down|take a (closer )?look|explore|start|begin|see)\b", r"\bdive in(to)?\b", r"\bdeep dive\b",
    r"\b(it )?turns out\b", r"\bthe (key|crucial|central|big) (insight|idea|point|takeaway) (is|here)\b", r"\bthe punchline\b",
    r"\bthe (short|long|simple|honest) answer\b", r"\bthe bottom line\b", r"\bthis is where (it|things) get\b", r"\bnow (comes|for) the\b",
    r"\bhere comes\b", r"\bspoiler\b", r"\bplot twist\b", r"\bthe (twist|catch|trick|secret|magic) (is|here)\b", r"\bso what\b",
    r"\bwhy does (this|that|it) matter\b", r"\bwhat does (this|that|it) (all )?mean\b", r"\blet that sink in\b", r"\bthink about that\b",
    r"\bmake no mistake\b", r"\bat (its|the|their) (core|heart)\b", r"\bin essence\b", r"\bit(?:'s| is) worth (noting|mentioning|pointing out)\b",
    r"\bkeep in mind\b", r"\bbuckle up\b", r"\bstay tuned\b", r"\bas we(?:'ll| will| shall) see\b", r"\bwe(?:'ll| will) (see|come back to|return to|get to)\b",
    r"\bin this video,? we\b", r"\bwithout further ado\b", r"\bthe real question\b", r"\bthe answer (is|may|might) surpris", r"\bbut wait\b",
    r"\band that(?:'s| is) (the|exactly the) (point|key|whole)\b", r"\bthat(?:'s| is) (it|right|all)\.", r"\bsimple as that\b", r"\bthink again\b",
]
# A promise of something to come. Say it where it belongs, or wait until then (checks/7-in-order.md).
FORWARD = [
    r"\bmore (on|about) (this|that|these|those|it) (later|below|shortly|soon|in a moment)\b", r"\blater in (this|the) video\b",
    r"\b(explained|defined|discussed|introduced|covered|described) (later|below|shortly|in a moment|further on)\b",
    r"\b(come|coming|comes) back to (this|that|it|these|them)\b", r"\bwe (return|will return|shall return) to (this|that|it)\b",
    r"\b(will|shall) (become|turn out to be|prove) (important|useful|crucial|relevant|essential) (later|below|shortly|soon)?\b",
    r"\bin a (moment|minute|bit)\b", r"\bas (will|we will) (be|become) (clear|shown|seen|explained)\b",
    r"\bhold (on to )?that thought\b", r"\bkeep (this|that) in mind for later\b",
]
# Praise for the subject. Say what it does and let the viewer judge.
HYPE = ("genius brilliant brilliantly stunning stunningly breathtaking mind-blowing incredible incredibly amazing amazingly astonishing "
        "astonishingly remarkable remarkably revolutionary revolutionize groundbreaking game-changing game-changer magical magic miraculous "
        "fascinating fascinatingly extraordinary extraordinarily spectacular jaw-dropping legendary awesome unbelievable unbelievably "
        "mind-bending staggering staggeringly ingenious ingeniously masterpiece wonderfully delightfully").split()
# Words that mark machine-written prose, and adverbs that tell the viewer how to feel.
TICS = ("delve delves delving tapestry testament landscape realm unlock unlocks unleash seamless seamlessly leverage leverages journey "
        "crucially importantly interestingly surprisingly notably ultimately fundamentally essentially basically simply obviously clearly "
        "elegant elegantly beautiful beautifully profound profoundly truly literally navigate navigating underscores intricate intricacies "
        "pivotal nuanced").split()
FILLER = ["of course", "in other words", "needless to say", "it is important to note", "as you know", "as we all know", "in fact", "just"]
# "It is not X, it is Y" and its relatives: a claim nobody made, set up to be knocked down.
NOT_X_BUT_Y = [
    r"\b(is|are|was|were)(n't| not)\b[^.?!]{1,90}?[,;:] ?(it|they|this|that|he|she)(?:'s|'re| is| are| was| were)\b",
    r"\b(does|do|did)(n't| not)\b[^.?!]{1,90}?[,;:] ?(it|they|this|that) [a-z]+s?\b[^.?!]{0,30}\binstead\b",
    r"\bnot (just|only|merely|simply)\b[^.?!]{1,90}?\bbut\b", r"\bnot because\b[^.?!]{1,90}?\bbut because\b",
    r"\b(isn't|is not|aren't|are not) (just|only|merely|simply|about)\b", r"\bmore than just\b", r"\bno longer just\b",
    r"\bnot [a-z]+, but\b", r"\bit(?:'s| is) not [^.?!,]{1,60}\. it(?:'s| is)\b",
]
ABBREV = r"\b(e\.g|i\.e|etc|vs|cf|fig|figs|eq|eqs|sec|ref|refs|approx|dr|prof|mr|mrs|ms|no|vol|al)\."
SYMBOLS = r"[0-9%$=+/^_\\~<>&@#*|°±×÷≈≠≤≥→←∞√∂∇∫∑πħ]|[Ͱ-Ͽ]"
# Words with two pronunciations. A voice picks one; the wrong one is a different word.
HETERONYMS = ("wind winds wound lead leads read live lives close closes tear tears bow bows minute present presents object objects "
              "record records content contents desert produce refuse row rows sow does bass dove polish wound resume separate "
              "estimate estimates approximate duplicate alternate moderate deliberate graduate associate coordinate coordinates "
              "invalid project projects subject subjects conduct contract contrast convert decrease increase permit rebel reject "
              "perfect use excuse house abuse learned read number "
              "axes bases conjugate degenerate multiply").split()  # the last five are common in physics
NEG_HEAD = r"\b(don't|doesn't|won't|isn't|aren't|can't|never)\b|^(what|why|how) .*\bnot\b|^(not|no)\b"


PAPER_TERMS = set()  # words on the lists above that are terms in this paper ("magic", "landscape"); main() fills it


def paper_terms(folder):
    """A listed word that the paper uses three times or more is one of its terms. Adverbs stay listed."""
    f = folder / "paper" / "paper.txt"
    if not f.exists():
        return set()
    seen = re.findall(r"[a-z][a-z\-]*", f.read_text(errors="replace").lower())
    return {w for w in set(HYPE) | set(TICS) if not w.endswith("ly") and seen.count(w) >= 3}


def words(s):
    return re.findall(r"[A-Za-z][A-Za-z'’\-]*", s)


def check_text(text, where, out, spoken=True):
    """Phrasing rules that apply to narration and to words drawn on screen."""
    low = text.lower().replace("’", "'")
    for pat in ANNOUNCE:
        m = re.search(pat, low)
        if m:
            out.append(("ERROR", where, f'announcing phrase "{m.group(0)}": say the thing itself'))
    for pat in FORWARD:
        m = re.search(pat, low)
        if m:
            out.append(("ERROR", where, f'forward reference "{m.group(0)}": say it where it belongs, or wait until then'))
    for pat in NOT_X_BUT_Y:
        m = re.search(pat, low)
        if m:
            out.append(("ERROR", where, f'"not X, it is Y" framing ("{m.group(0)[:60]}"): state what it is'))
            break
    toks = set(re.findall(r"[a-z][a-z\-]*", re.sub(r"\bsimply[- ](connected|laced)\b", " ", low))) - PAPER_TERMS
    for w in HYPE:
        if w in toks:
            out.append(("ERROR", where, f'hype word "{w}": describe what it does instead of praising it'))
    for w in TICS:
        if w in toks:
            out.append(("warn", where, f'"{w}" tells the viewer what to think; cut it or say something specific'))
    for f in FILLER:
        if re.search(r"\b" + re.escape(f) + r"\b", low):
            out.append(("warn", where, f'filler "{f}"'))
    if "—" in text or "–" in text or " -- " in text:
        out.append(("ERROR" if spoken else "warn", where, "dash used as punctuation: write two sentences or use a comma"))
    if spoken and re.search(r"\.\.\.|…", text):
        out.append(("ERROR", where, "ellipsis: voices read it unpredictably"))


def check_sentence(sent, nxt, where, out):
    """Rules for one spoken sentence."""
    n = len(words(sent))
    if re.search(ABBREV, sent, flags=re.I):
        out.append(("ERROR", where, f'abbreviation "{re.search(ABBREV, sent, flags=re.I).group(0)}": write the words (for example, that is, figure)'))
    m = re.search(SYMBOLS, sent)
    if m:
        out.append(("ERROR", where, f'"{m.group(0)}" cannot be read aloud reliably: write numbers and symbols as words ("ten to the minus five", "two pi over L")'))
    if re.search(r"[()\[\]{}]", sent):
        out.append(("ERROR", where, "brackets: a listener cannot hear them; make it a clause or a sentence"))
    if n <= 3:
        out.append(("ERROR", where, f'fragment of {n} words ("{sent}"): join it to a full sentence'))
    elif n > 45:
        out.append(("ERROR", where, f"{n} words in one sentence: split it"))
    elif n > 34:
        out.append(("warn", where, f"{n} words in one sentence: long for a listener; consider splitting"))
    if sent.rstrip().endswith("?"):
        if nxt is not None and len(words(nxt)) <= 7:
            out.append(("ERROR", where, f'question answered by a short punchline ("{nxt}"): make the statement directly'))
        else:
            out.append(("warn", where, "rhetorical question: keep it only if the viewer would really be asking it here"))
    if ":" in sent:
        tail = sent.split(":", 1)[1]
        out.append(("ERROR" if len(words(tail)) <= 7 else "warn", where, "colon reveal: say it as an ordinary sentence"))
    if ";" in sent:
        out.append(("warn", where, "semicolon: a voice cannot speak it; use two sentences"))
    if re.search(r"\b[B-HJ-Z]\b", sent):
        letters = sorted(set(re.findall(r"\b[B-HJ-Z]\b", sent)))
        out.append(("warn", where, f'single letter {", ".join(letters)}: voices often drop or slur a lone letter, most of all at the end of a sentence; the sound check will tell'))
    caps = sorted(set(re.findall(r"\b[A-Z]{2,}s?\b", sent)))
    if caps:
        out.append(("warn", where, f'{", ".join(caps)} in capitals: decide whether it is spelled out or said as a word, and respell it under "say" if the voice gets it wrong'))
    het = sorted({w.lower() for w in words(sent)} & set(HETERONYMS) - {"does", "use", "number", "live", "close", "present", "read", "separate", "house", "perfect", "increase", "decrease"})
    if het:
        out.append(("note", where, f'two pronunciations exist for: {", ".join(het)}. List the intended sounds under "ipa" if the wrong one would change the meaning'))


def general_audience(sections, out):
    """Level g: words a general audience rarely meets, and sentences long for a listener who is new to the subject.
    The 2% limit is the De-Jargonizer's (Rakedzon and others, PLoS ONE 2017); the 25 words are GOV.UK's."""
    from wordfreq import zipf_frequency
    rare, total = {}, 0
    for sec in sections:
        for num, line in sec["lines"]:
            for k, sent in enumerate(narrate.sentences(line), 1):
                ws = words(sent)
                total += len(ws)
                if len(ws) > 25:
                    out.append(("warn", f"{num}.{k}", f"{len(ws)} words in one sentence: for a general audience keep sentences to about 25 words"))
                for w in ws:
                    key = w.lower().strip("'’-")
                    if len(key) > 3 and zipf_frequency(key, "en") < 3.0:
                        rare.setdefault(key, f"{num}.{k}")
    for key, where in rare.items():
        out.append(("warn", where, f'"{key}" is a rare word: use an everyday word instead, or say what it means in the same sentence'))
    if total and len(rare) / total > 0.02:
        out.append(("warn", "script", f"{len(rare)} rare words in {total} ({100 * len(rare) / total:.1f}%): popular-science writing keeps this under about 2%"))


def scene_strings(folder):
    """String literals of three or more words in the scene files: the words drawn on screen."""
    found = []
    for f in sorted((folder / "scenes").glob("*.js")) if (folder / "scenes").exists() else []:
        src = re.sub(r"^\s*//.*$", "", f.read_text(), flags=re.M)
        for m in re.finditer(r"'((?:[^'\\\n]|\\.){8,})'|\"((?:[^\"\\\n]|\\.){8,})\"|`((?:[^`\\]|\\.){8,})`", src):
            s = next(g for g in m.groups() if g is not None)
            if len(words(s)) >= 3 and not re.search(r"[{}=;]|px |rgba", s):
                found.append((f.name, s))
    return found


def main():
    folder = Path(sys.argv[1]).resolve()
    cfg = json.loads((folder / "video.json").read_text()) if (folder / "video.json").exists() else {}
    text = (folder / "SCRIPT.md").read_text()
    out = []
    PAPER_TERMS.update(paper_terms(folder))
    header = text.split("\n---\n")[0]
    if text.count("\n---\n") < 2:
        out.append(("ERROR", "format", "SCRIPT.md needs: header, a line with only ---, the sections, a line with only ---, then notes"))
    if cfg.get("level") not in json.loads((Path(__file__).resolve().parent.parent / "guide" / "levels.json").read_text()):
        out.append(("ERROR", "video.json", 'no "level": ask the user whether the video is for level g, a, b or c (guide/1-background.md) and set it'))
    if cfg.get("mode") == "author":
        for name, why in (("AUTHOR.md", "the author's answers are"), ("OUTLINE.md", "the outline the author agreed to is")):
            f = folder / name
            if not f.exists() or "TODO" in f.read_text():
                out.append(("ERROR", name, f'the video is in author mode and {why} not written down yet (guide/5-your-own-paper.md)'))
    for field in ("Audience:", "Source:"):
        if field not in header:
            out.append(("warn", "header", f'no "{field}" line in the header: say who the video is for and what it is based on'))
    if re.search(r"\b(TODO|TBD|XXX|lorem)\b|<[^>]*>|\[\.\.\.\]", text.split("\n---\n")[1] if text.count("\n---\n") else text):
        out.append(("ERROR", "format", "placeholder text is still in the script"))
    for m in re.finditer(r"(\S*)[ \t]*\(pause\)", text, flags=re.I):
        if not m.group(1) or m.group(1)[-1] not in ".?!\"”":
            out.append(("ERROR", "format", f'"(pause)" after "{m.group(1)}": the mark goes after the end of a sentence'))
    sections, _ = narrate.parse_script(folder)
    nums = [n for sec in sections for n, _ in sec["lines"]]
    if nums != list(range(1, len(nums) + 1)):
        out.append(("ERROR", "format", f"lines must be numbered 1, 2, 3 ... without gaps or repeats (found {nums[:12]}{'...' if len(nums) > 12 else ''})"))
    total = 0
    for sec in sections:
        title = sec["title"]
        if re.search(NEG_HEAD, title.lower().replace("’", "'")):
            out.append(("warn", f'heading "{title}"', "a heading that defines the section by what it is not: name what the section shows"))
        check_text(title, f'heading "{title}"', out, spoken=False)
        if not sec["lines"]:
            out.append(("ERROR", f'heading "{title}"', "section has no numbered lines"))
        for num, line in sec["lines"]:
            sents = narrate.sentences(line)
            n = len(line.split())
            total += n
            if n > 95:
                out.append(("warn", f"line {num}", f"{n} words in one beat: the picture has to carry all of it; split the line"))
            check_text(line, f"line {num}", out)
            for k, s in enumerate(sents, 1):
                check_sentence(s, sents[k] if k < len(sents) else None, f"{num}.{k}", out)
    for fname, s in scene_strings(folder):
        check_text(s, f'on screen in {fname}: "{s[:50]}"', out, spoken=False)
    if cfg.get("level") == "g":
        general_audience(sections, out)

    # the same finding on the same line once
    seen, rows = set(), []
    for row in out:
        if row not in seen:
            seen.add(row); rows.append(row)
    for level, where, msg in rows:
        print(f"{level:5s}  {where:>7s}  {msg}")
    errors = sum(r[0] == "ERROR" for r in rows)
    warns = sum(r[0] == "warn" for r in rows)
    rate = {"relaxed": 185, "steady": 195, "tight": 208, "brisk": 220}.get(cfg.get("pace", "tight"), 200) * cfg.get("speed", 1.0)
    minutes = total / rate + 0.06
    summary = f"{errors} errors, {warns} warnings; {total} words in {len(nums)} lines and {len(sections)} sections, about {minutes:.1f} minutes at this pace"
    print(summary)
    if PAPER_TERMS:
        print(f"note: the paper uses {', '.join(sorted(PAPER_TERMS))} as its own terms, so the style lists leave them alone")
    want = cfg.get("minutes")
    if want and abs(minutes - want) > 0.2 * want:
        print(f"note: video.json asks for {want} minutes, which is about {round(want * rate)} words. Change the words, not the speed.")
    if errors:
        print("Fix every ERROR, then run lint again. Change only the sentences that are flagged.")
    gates.record(folder, "lint", errors == 0, summary, "script")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
