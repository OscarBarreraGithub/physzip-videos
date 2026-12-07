"""Cut a figure out of a page of the paper's PDF.

For papers that come as a PDF only, and for figures drawn inside the TeX (TikZ), which have no file of their own.

    PY -I engine/figure.py FOLDER                      the pages that carry a figure caption
    PY -I engine/figure.py FOLDER 12                   page 12 with a grid, to read the box off
    PY -I engine/figure.py FOLDER 12 x0 y0 x1 y1 [ID]  cut that box (fractions of the page) into paper/figures/ID.png
"""
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw


def page_png(pdf, page, dpi, out):
    p = subprocess.run(["pdftoppm", "-png", "-r", str(dpi), "-f", str(page), "-l", str(page), "-singlefile", str(pdf), str(out.with_suffix(""))],
                       capture_output=True)
    if p.returncode != 0 or not out.exists():
        raise SystemExit(f"could not draw page {page} of {pdf.name}: {p.stderr.decode(errors='replace').strip() or 'pdftoppm is missing'}")
    return Image.open(out).convert("RGB")


def captions(paper):
    txt = paper / "paper.txt"
    if not txt.exists():
        raise SystemExit(f"{txt} is missing; run ./video paper first")
    rows, page = [], 0
    for line in txt.read_text().splitlines():
        m = re.match(r"=== page (\d+) ===", line)
        if m:
            page = int(m.group(1))
        elif re.match(r"\s*(Figure|Fig\.|FIG\.)\s*\d+\s*[:.]", line):
            rows.append((page, re.sub(r"\s+", " ", line).strip()[:110]))
    return rows


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    folder = Path(sys.argv[1]).resolve()
    paper, name = folder / "paper", folder.name
    pdf = paper / "paper.pdf"
    if not pdf.exists():
        raise SystemExit(f"{pdf} is missing")
    args = sys.argv[2:]
    if not args:
        rows = captions(paper)
        print("\n".join(f"page {p}: {c}" for p, c in rows) or "no figure captions found in paper.txt; look through the pages yourself")
        print(f"\nlook at a page:  ./video figure {name} PAGE")
        return
    page = int(args[0])
    if len(args) == 1:
        out = paper / "pages" / f"p{page}.png"
        out.parent.mkdir(exist_ok=True)
        im = page_png(pdf, page, 110, out)
        d, (w, h) = ImageDraw.Draw(im), im.size
        for i in range(1, 20):
            major = i % 2 == 0
            col = (220, 60, 60) if major else (240, 170, 170)
            d.line([(w * i / 20, 0), (w * i / 20, h)], fill=col, width=1)
            d.line([(0, h * i / 20), (w, h * i / 20)], fill=col, width=1)
            if major:
                d.text((w * i / 20 + 3, 3), f"{i / 20:.1f}", fill=(200, 0, 0))
                d.text((3, h * i / 20 + 2), f"{i / 20:.1f}", fill=(200, 0, 0))
        im.save(out)
        print(f"{out}\nopen it, read the box around the figure off the grid (leave the caption out), then:\n"
              f"  ./video figure {name} {page} x0 y0 x1 y1 [ID]")
        return
    try:
        x0, y0, x1, y1 = (float(v) for v in args[1:5])
    except ValueError:
        raise SystemExit(__doc__)
    if not (0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1):
        raise SystemExit("the box is x0 y0 x1 y1 as fractions of the page, each between 0 and 1, with x0 < x1 and y0 < y1")
    figs = paper / "figures"
    figs.mkdir(exist_ok=True)
    fid = re.sub(r"[^\w.-]+", "_", args[5]) if len(args) > 5 else f"p{page}"
    out = figs / f"{fid}.png"
    full = page_png(pdf, page, 300, figs / f".{fid}-page.png")
    (figs / f".{fid}-page.png").unlink()
    w, h = full.size
    cut = full.crop((round(x0 * w), round(y0 * h), round(x1 * w), round(y1 * h)))
    box = ImageChops.difference(cut, Image.new("RGB", cut.size, (255, 255, 255))).getbbox()  # trim the white margin
    if box is None:
        raise SystemExit("that box is empty (all white). Look at the page again.")
    m = 12
    cut = cut.crop((max(0, box[0] - m), max(0, box[1] - m), min(cut.size[0], box[2] + m), min(cut.size[1], box[3] + m)))
    cut.save(out)
    listing = figs / "figures.md"
    old = listing.read_text() if listing.exists() else "# Figures\n\n"
    line = f"- `{out.name}` cut from page {page} of the PDF ({x0:g} {y0:g} {x1:g} {y1:g})\n"
    listing.write_text("".join(l for l in old.splitlines(True) if not l.startswith(f"- `{out.name}`")) + line)
    print(f"{out}  ({cut.size[0]} x {cut.size[1]} px)\nopen it and check that the whole figure is there and the caption is not.\n"
          f"in a scene:  asset('{fid}', 'paper/figures/{out.name}')  then  figure('{fid}', x, y, width)")


if __name__ == "__main__":
    main()
