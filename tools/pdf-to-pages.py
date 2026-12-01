#!/usr/bin/env python3
"""Turn the report PDF into flipbook page images, then rebuild the manifest.

Usage:
    python3 tools/pdf-to-pages.py path/to/report.pdf

PDF page 1          -> assets/img/cover-front.webp
PDF pages 2..last   -> assets/img/page-001.webp, page-002.webp, ...
Every page also gets a small thumbnail in assets/img/thumbs/.
The back cover (assets/img/cover-back.webp) is not in the PDF and is kept.

Needs: pdftoppm (poppler-utils) and Pillow (pip install pillow).
"""
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "assets" / "img"
THUMBS = IMG / "thumbs"
DPI = "180"          # ~1490 x 2105 px for A4: sharp text, ~200-300 KB per page
QUALITY = 80
THUMB_BOX = (400, 566)


def page_count(pdf: Path) -> int:
    info = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True, check=True).stdout
    return int(next(l for l in info.splitlines() if l.startswith("Pages:")).split()[1])


def convert(pdf: Path, n: int, tmp: Path) -> None:
    base = tmp / f"p{n}"
    subprocess.run(["pdftoppm", "-r", DPI, "-f", str(n), "-l", str(n), "-singlefile", "-png", str(pdf), str(base)], check=True)
    png = base.with_suffix(".png")
    im = Image.open(png).convert("RGB")
    name = "cover-front.webp" if n == 1 else f"page-{n - 1:03d}.webp"
    im.save(IMG / name, quality=QUALITY, method=6)
    im.thumbnail(THUMB_BOX)
    im.save(THUMBS / name, quality=72, method=6)
    png.unlink()


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    pdf = Path(sys.argv[1]).resolve()
    total = page_count(pdf)
    THUMBS.mkdir(parents=True, exist_ok=True)
    for old in list(IMG.glob("page-*.webp")) + list(THUMBS.glob("page-*.webp")):
        old.unlink()
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor() as pool:
        list(pool.map(lambda n: convert(pdf, n, Path(tmp)), range(1, total + 1)))
    back = IMG / "cover-back.webp"
    if back.exists():
        im = Image.open(back).convert("RGB")
        im.thumbnail(THUMB_BOX)
        im.save(THUMBS / "cover-back.webp", quality=72, method=6)
    print(f"Converted {total} PDF pages (1 cover + {total - 1} content pages).")
    subprocess.run([sys.executable, str(ROOT / "tools" / "scan-pages.py")], check=True)


if __name__ == "__main__":
    main()
