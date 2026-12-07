"""Offer what you learned to everyone who uses this repository.

Usage: PY -I engine/contribute.py                      what there is to contribute
       PY -I engine/contribute.py lessons              print lessons/shared.md and lessons/mine.md (read before every script)
       PY -I engine/contribute.py lesson               prepare your own lessons (lessons/mine.md)
       PY -I engine/contribute.py changes              prepare the instruction files you changed, as a diff
       PY -I engine/contribute.py pair NAME            prepare one video's notes, outline, script, review and feedback log
       PY -I engine/contribute.py send FILE --to github|physzip --user-said-yes

Preparing writes one file into contributions/. That file is exactly what would be sent, and nothing is
sent by preparing it. Sending is a separate command, and it is run only after the person has read the
file and said yes. `--to github` opens a public issue. `--to physzip` sends it privately to the people
who maintain this repository, who read it and publish what is useful.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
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
    path.write_text(f"# {title}\n\nKind: {kind}\nContact (optional, for credit or questions): \n\n---\n\n{body.strip()}\n")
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
  2. Ask them: "May I send this? As a public GitHub issue, privately to PhysZip, or not at all."
  3. Only on a clear yes:   ./video contribute send {path.relative_to(ROOT)} --to github --user-said-yes
                      or:   ./video contribute send {path.relative_to(ROOT)} --to physzip --user-said-yes
They can also send it themselves with the form at {CFG['page']}.""")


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


def send(path, to, yes):
    path = Path(path) if Path(path).exists() else ROOT / path
    if not path.exists():
        raise SystemExit(f"no file {path}")
    if not yes:
        raise SystemExit(f"Not sent. Sending needs the person's yes.\nShow them {path} and ask whether it may be sent, and where. Then add --user-said-yes.")
    text = path.read_text()
    if "TODO" in text:
        raise SystemExit("The file still has a TODO in it. Finish it, show it again, then send.")
    title = text.splitlines()[0].lstrip("# ").strip()
    kind = (re.search(r"^Kind: (\w+)", text, re.M) or [None, "lesson"])[1]
    contact = (re.search(r"^Contact[^:]*:[ \t]*(.*)$", text, re.M) or [None, ""])[1].strip()
    body = text.split("\n---\n", 1)[-1].strip()
    if to == "github":
        label = {"lesson": "lesson", "pair": "paper-script-pair", "changes": "lesson"}.get(kind, "lesson")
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
        return
    if to == "physzip":
        data = json.dumps({"kind": kind, "title": title, "body": body, "contact": contact, "consent": True, "via": "agent"}).encode()
        url = os.environ.get("PHYSZIP_CONTRIBUTIONS_URL") or CFG["physzip"]
        req = urllib.request.Request(url, data=data, method="POST", headers={"Content-Type": "application/json", "User-Agent": "physzip-videos/0.1"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                print(f"Sent privately to PhysZip (HTTP {r.status}). It will be read before anything is published.")
        except urllib.error.HTTPError as e:
            print(f"PhysZip answered HTTP {e.code}, so this was not received." + (" The private route is not open yet." if e.code in (404, 405) else "") +
                  f"\nThe file is still at {path}. The person can use the form at {CFG['page']}, or it can go to GitHub with --to github.")
            sys.exit(1)
        except Exception as e:
            print(f"Could not reach PhysZip ({e}). Nothing was sent. The file is still at {path}.")
            sys.exit(1)
        return
    raise SystemExit("--to github or --to physzip")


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
    elif a[0] == "send" and len(a) > 1:
        to = sys.argv[sys.argv.index("--to") + 1] if "--to" in sys.argv and sys.argv.index("--to") + 1 < len(sys.argv) else ""
        send(a[1], to, "--user-said-yes" in sys.argv)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
