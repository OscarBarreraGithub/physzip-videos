"""Start a video folder from template/.

Usage: PY -I engine/new.py NAME ["Title"]        (./video new NAME "Title")   -> videos/NAME

Existing files are never overwritten, so it is safe to run on a folder that is already in use.
"""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def scaffold(folder, meta):
    """Copy the template into `folder`, filling in what is known about the source."""
    authors = meta.get("authors", [])
    by = authors[0] if len(authors) == 1 else " and ".join(authors) if len(authors) == 2 else (authors[0] + " and others" if authors else "")
    source = f"arXiv:{meta['arxiv']}{meta.get('version', '')}" if meta.get("arxiv") else meta.get("source", "")
    fill = {"{{TITLE}}": meta.get("title", folder.name), "{{AUTHORS}}": by, "{{SOURCE}}": source}
    made = []
    for src in sorted((ROOT / "template").rglob("*")):
        dst = folder / src.relative_to(ROOT / "template")
        if src.is_dir():
            dst.mkdir(parents=True, exist_ok=True)
        elif src.name in ("AUTHOR.md", "OUTLINE.md") and meta.get("mode") != "author":
            continue
        elif not dst.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            text = src.read_text()
            if src.name == "video.json":   # JSON: fill in through the parser so that quotes in a title stay valid
                cfg = json.loads(text)
                cfg.update(title=fill["{{TITLE}}"], authors=by, source=source, mode=meta.get("mode", "reader"))
                text = json.dumps(cfg, indent=2, ensure_ascii=False) + "\n"
            else:
                for k, v in fill.items():
                    text = text.replace(k, v)
            dst.write_text(text)
            made.append(str(dst.relative_to(folder)))
    if made:
        print(f"started {folder}: " + ", ".join(made))
    return made


def main():
    if len([a for a in sys.argv[1:] if not a.startswith('--')]) < 1:
        raise SystemExit(__doc__)
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    name = args[0]
    folder = Path(name).resolve() if "/" in name.strip("/") else ROOT / "videos" / name
    scaffold(folder, {"title": args[1] if len(args) > 1 else name, "mode": "author" if "--mine" in sys.argv else "reader"})
    print(f"next: write {folder / 'SCRIPT.md'} (guide/2-script.md), then ./video lint {folder.name}")


if __name__ == "__main__":
    main()
