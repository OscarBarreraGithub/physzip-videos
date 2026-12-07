"""Offer what you learned to everyone who uses this repository.

Usage: PY -I engine/contribute.py                      what there is to contribute
       PY -I engine/contribute.py lessons              print lessons/shared.md and lessons/mine.md (read before every script)
       PY -I engine/contribute.py lesson               prepare your own lessons (lessons/mine.md)
       PY -I engine/contribute.py changes              prepare the instruction files you changed, as a diff
       PY -I engine/contribute.py pair NAME            prepare one video's notes, outline, script, review and feedback log
       PY -I engine/contribute.py sounds NAME          prepare the pronunciations a video added, for voices/lexicon.json
       PY -I engine/contribute.py send FILE --user-said-yes

Preparing writes one file into contributions/. That file is exactly what would be sent, and nothing is
sent by preparing it. Sending is a separate command, and it is run only after the person has read the
file and said yes. It opens a public issue on the GitHub repository.
"""
import json
import re
import shutil
import subprocess
import sys
import time
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "contribute.json").read_text())
OUT = ROOT / "contributions"
MINE = ROOT / "lessons" / "mine.md"
PRIVATE = [(r"[\w.+-]+@[\w-]+\.[\w.]+", "an email address"), (r"/(?:home|Users)/[\w.-]+", "a path on your machine"),
           (r"\b(?:sk|ghp|gho|xox[abp])[-_][A-Za-z0-9_-]{16,}", "something that looks like a key or token")]
PAIR = [("NOTES.md", "Notes: how the paper maps to the video"), ("AUTHOR.md", "What the author wanted"), ("OUTLINE.md", "Outline"),
        ("SCRIPT.md", "Script"), ("REVIEW.md", "Review by the second reader"), ("FEEDBACK.md", "What was said about the video, and what changed")]


def mine():
    if not MINE.exists():
        MINE.write_text("# My lessons\n\nWhat I learned on my own videos. An agent reads this before every script, after lessons/shared.md.\n"
                        "One entry for each lesson: what was wrong, and what to do next time.\n\n")
    return MINE.read_text()


def git(*a):
    return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True).stdout


def changed():
    if not (ROOT / ".git").exists():
        return []
    files = [l[3:].strip().strip('"').split(" -> ")[-1] for l in git("status", "--porcelain", "--untracked-files=all").splitlines()]
    return [f for f in files if not f.startswith(("videos/", "contributions/", "lessons/mine.md"))]


def entries(text):
    return [e.strip() for e in re.split(r"\n(?=- |\#\#\# )", text.split("\n\n", 2)[-1]) if e.strip().startswith(("- ", "### "))]


def write(kind, title, body, note=""):
    OUT.mkdir(exist_ok=True)
    path = OUT / f"{time.strftime('%Y-%m-%d-%H%M')}-{kind}.md"
    path.write_text(f"# {title}\n\nKind: {kind}\n\n---\n\n{body.strip()}\n")
    print(f"Prepared {path.relative_to(ROOT)} ({len(body.split())} words). Nothing has been sent.\n")
    for pat, what in PRIVATE:
        hits = sorted({h for h in re.findall(pat, body) if "noreply" not in h and "example" not in h})
        if hits:
            print(f"  Look at this before sharing: it contains {what}: {', '.join(hits[:4])}")
    if note:
        print("  " + note)
    print(f"""
Next:
  1. Show the person the file, or read it to them. It is exactly what would be sent.
  2. Ask them: "May I open this as a public GitHub issue?"
  3. Only on a clear yes:   ./video contribute send {path.relative_to(ROOT)} --user-said-yes""")


def overview():
    own, files = entries(mine()), changed()
    vids = [d.name for d in sorted((ROOT / "videos").glob("*")) if (d / "SCRIPT.md").exists()] if (ROOT / "videos").exists() else []
    logged = [v for v in vids if (ROOT / "videos" / v / "FEEDBACK.md").exists() and "### " in re.sub(r"<!--.*?-->", "", (ROOT / "videos" / v / "FEEDBACK.md").read_text(), flags=re.S)]
    print("What there is to contribute:\n")
    print(f"  lessons    {len(own)} of your own in lessons/mine.md" + ("      ./video contribute lesson" if own else ""))
    print(f"  changes    {len(files)} instruction files changed" + ("              ./video contribute changes" if files else ""))
    for f in files[:12]:
        print(f"               {f}")
    print(f"  pairs      {len(vids)} videos, {len(logged)} with a feedback log" + ("      ./video contribute pair NAME" if vids else ""))
    for v in vids[:12]:
        print(f"               {v}" + ("  (has feedback)" if v in logged else ""))
    said = {v: new_sounds(ROOT / "videos" / v) for v in vids if (ROOT / "videos" / v / "video.json").exists()}
    said = {v: n for v, n in said.items() if n}
    print(f"  sounds     {sum(len(n) for n in said.values())} pronunciations the shared list lacks" + ("      ./video contribute sounds NAME" if said else ""))
    for v, n in list(said.items())[:12]:
        print(f"               {v}: {', '.join(sorted(n))}")
    print("\nNothing is sent until the person has read the prepared file and said yes.")


def lesson():
    own = entries(mine())
    if not own:
        raise SystemExit("lessons/mine.md has no entries yet. Write one for each thing the person said about a video that would help the next video.")
    write("lesson", f"{len(own)} lesson{'s' if len(own) > 1 else ''} from making videos", "\n\n".join(own))


def changes():
    files = changed()
    if not files:
        raise SystemExit("No instruction file has changed. (Videos in videos/ are never part of this.)")
    diff = git("diff", "HEAD", "--", *files)
    new = [f for f in files if (ROOT / f).is_file() and not git("ls-files", "--", f).strip()]
    body = "Files changed: " + ", ".join(files) + "\n\nWhy: TODO one or two sentences on what was wrong with the video and what this fixes.\n\n```diff\n" + diff.strip() + "\n```\n"
    for f in new:
        if (ROOT / f).suffix in (".md", ".json", ".py", ".js", ".mjs", ".txt", ".yml", ""):
            body += f"\nNew file `{f}`:\n\n````\n{(ROOT / f).read_text(errors='ignore').strip()}\n````\n"
        else:
            body += f"\nNew file `{f}` is not text and is not included here. A pull request can carry it (CONTRIBUTING.md).\n"
    write("changes", "Changes to the instructions", body, "Fill in the line that starts with Why before showing it.")


def pair(name):
    folder = next((d for d in (ROOT / "videos" / name, ROOT / "examples" / name, Path(name)) if (d / "SCRIPT.md").exists()), None)
    if not folder:
        raise SystemExit(f"no video called {name}")
    cfg = json.loads((folder / "video.json").read_text())
    keep = {k: cfg.get(k) for k in ("title", "authors", "source", "mode", "level", "minutes", "style", "voice", "pace") if cfg.get(k) not in (None, "")}
    body = "A paper and the video script made from it.\n\n```json\n" + json.dumps(keep, indent=2, ensure_ascii=False) + "\n```\n"
    for f, title in PAIR:
        if (folder / f).exists():
            body += f"\n## {title} ({f})\n\n````markdown\n{(folder / f).read_text().strip()}\n````\n"
    write("pair", f"Paper and script: {cfg.get('title', name)}", body,
          "This names the paper" + (", and it says the person is one of its authors" if cfg.get("mode") == "author" else "") +
          ". It leaves out the paper's text, the audio, the video and the description of the viewer. Make sure the person knows that.")


def find(name):
    folder = next((d for d in (ROOT / "videos" / name, ROOT / "examples" / name, Path(name)) if (d / "video.json").exists()), None)
    if not folder:
        raise SystemExit(f"no video called {name}")
    return folder


def new_sounds(folder):
    """The "ipa" entries of a video that the shared list does not have, or has differently."""
    have = json.loads((ROOT / "voices" / "lexicon.json").read_text())["words"]
    own = json.loads((folder / "video.json").read_text()).get("ipa", {})
    out = {}
    for word, ipa in own.items():
        ipa = [ipa] if isinstance(ipa, str) else list(ipa)
        key = word if word in have else word.lower()
        if set(ipa) - set(have.get(key, {}).get("ipa", [])):
            out[key] = ipa
    return out


def sounds(name):
    new = new_sounds(find(name))
    if not new:
        raise SystemExit('This video lists no pronunciation that voices/lexicon.json lacks. Entries go under "ipa" in video.json.')
    rows = "\n".join(f'  "{w}": {{"ipa": {json.dumps(ipa, ensure_ascii=False)}, "like": "TODO a plain hint, for example vile"}},' for w, ipa in sorted(new.items()))
    write("sounds", f"How to say {', '.join(sorted(new)[:6])}" + (" and others" if len(new) > 6 else ""),
          "For voices/lexicon.json. Each was looked up, and a voice was checked against it.\n\nSource for each: TODO where you found how it is said.\n\n```\n" + rows + "\n```\n",
          "This holds only the words and their sounds. Fill in the hints and the source before showing it.")


def send(path, yes):
    path = Path(path) if Path(path).exists() else ROOT / path
    if not path.exists():
        raise SystemExit(f"no file {path}")
    if not yes:
        raise SystemExit(f"Not sent. Sending needs the person's yes.\nShow them {path} and ask whether it may be opened as a public GitHub issue. Then add --user-said-yes.")
    text = path.read_text()
    if "TODO" in text:
        raise SystemExit("The file still has a TODO in it. Finish it, show it again, then send.")
    title = text.splitlines()[0].lstrip("# ").strip()
    kind = (re.search(r"^Kind: (\w+)", text, re.M) or [None, "lesson"])[1]
    body = text.split("\n---\n", 1)[-1].strip()
    label = {"lesson": "lesson", "pair": "paper-script-pair", "changes": "lesson", "sounds": "pronunciation"}.get(kind, "lesson")
    if shutil.which("gh"):
        r = subprocess.run(["gh", "issue", "create", "-R", CFG["github"], "--title", title, "--body-file", "-"], input=body, text=True, capture_output=True)
        if r.returncode == 0:
            print("Opened", r.stdout.strip())
            return
        print("gh could not open the issue:", (r.stderr or r.stdout).strip().splitlines()[-1] if (r.stderr or r.stdout).strip() else "no message")
    url = f"https://github.com/{CFG['github']}/issues/new?" + urllib.parse.urlencode({"title": title, "labels": label, "body": body})
    if len(url) < 7000:
        print("Give the person this link. It opens the issue filled in, and they press Submit:\n\n" + url)
    else:
        print(f"It is too long for a link. Ask the person to open https://github.com/{CFG['github']}/issues/new/choose and paste the contents of {path}.")


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if not a:
        return overview()
    if a[0] == "lessons":
        print((ROOT / "lessons" / "shared.md").read_text().strip() + "\n\n" + mine().strip())
    elif a[0] == "lesson":
        lesson()
    elif a[0] == "changes":
        changes()
    elif a[0] == "pair" and len(a) > 1:
        pair(a[1])
    elif a[0] == "sounds" and len(a) > 1:
        sounds(a[1])
    elif a[0] == "send" and len(a) > 1:
        send(a[1], "--user-said-yes" in sys.argv)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
