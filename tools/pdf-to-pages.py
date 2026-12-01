#!/usr/bin/env python3
"""Turn the report PDF into flipbook page images, then rebuild the manifest.

Usage:
    python3 tools/pdf-to-pages.py path/to/report.pdf
    python3 tools/pdf-to-pages.py path/to/report.pdf --only hd,thumbs

Each PDF page is rendered once at 300 dpi and saved three ways:
    assets/img/hd/      2481 px wide, loaded only while a page is zoomed in
    assets/img/         1489 px wide (~180 dpi), the pages you read
    assets/img/thumbs/   640 px wide, contents panel + scrubber preview
PDF page 1 becomes cover-front.webp, PDF pages 2..last page-001.webp, ...
The back cover (assets/img/cover-back.webp) is not in the PDF and is kept;
its hd/thumb copies are made from assets/img/hd/cover-back.webp if present.

Needs: pdftoppm (poppler-utils) and Pillow (pip install pillow).
"""
import argparse
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "assets" / "img"
OUT = {
    "hd": (IMG / "hd", 2481, 70),
    "pages": (IMG, 1489, 80),
    "thumbs": (IMG / "thumbs", 640, 72),
}


def page_count(pdf: Path) -> int:
    info = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True, check=True).stdout
    return int(next(l for l in info.splitlines() if l.startswith("Pages:")).split()[1])


def save_all(im: Image.Image, name: str, kinds) -> None:
    for kind in kinds:
        folder, width, quality = OUT[kind]
        out = im if im.width <= width else im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
        out.save(folder / name, quality=quality, method=6)


def convert(pdf: Path, n: int, tmp: Path, kinds) -> None:
    base = tmp / f"p{n}"
    subprocess.run(["pdftoppm", "-r", "300", "-f", str(n), "-l", str(n), "-singlefile", "-png", str(pdf), str(base)], check=True)
    png = base.with_suffix(".png")
    name = "cover-front.webp" if n == 1 else f"page-{n - 1:03d}.webp"
    save_all(Image.open(png).convert("RGB"), name, kinds)
    png.unlink()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf")
    ap.add_argument("--only", default="hd,pages,thumbs", help="comma list of: hd, pages, thumbs")
    args = ap.parse_args()
    kinds = [k.strip() for k in args.only.split(",") if k.strip()]
    for k in kinds:
        if k not in OUT:
            raise SystemExit(f"unknown kind: {k}")
        OUT[k][0].mkdir(parents=True, exist_ok=True)
        for old in OUT[k][0].glob("page-*.webp"):
            old.unlink()

    pdf = Path(args.pdf).resolve()
    total = page_count(pdf)
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor() as pool:
        list(pool.map(lambda n: convert(pdf, n, Path(tmp), kinds), range(1, total + 1)))

    # back cover: best source available
    src = IMG / "hd" / "cover-back.webp"
    if not src.exists():
        src = IMG / "cover-back.webp"
    if src.exists():
        save_all(Image.open(src).convert("RGB"), "cover-back.webp", [k for k in kinds if k != "pages"])
    print(f"Converted {total} PDF pages ({', '.join(kinds)}).")
    subprocess.run([sys.executable, str(ROOT / "tools" / "scan-pages.py")], check=True)


if __name__ == "__main__":
    main()
