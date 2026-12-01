# MCMC Licensing 2025 — Interactive Flipbook

Interactive digital report flipbook built with **StPageFlip** (open-source, MIT license).

## Project structure
```
mcmc-flipbook/
├── index.html                 # landing page (3D book hero)
├── reader.html                # flipbook reader (the actual page-flip)
├── css/
│   ├── style.css              # all styles
│   └── fonts.css              # self-hosted font (Figtree)
├── js/
│   ├── pages.js               # AUTO-GENERATED page manifest (run tools/scan-pages.py)
│   ├── toc-data.js            # table of contents (chapters + sections, from the PDF)
│   ├── main.js                # flipbook logic (reads the manifest)
│   ├── reader-sound.js        # page-turn sound (Web Audio)
│   └── vendor/
│       └── page-flip.browser.js   # StPageFlip library (v2.0.7, MIT)
├── tools/
│   ├── pdf-to-pages.py        # converts the report PDF into hd / page / thumbnail images
│   └── scan-pages.py          # scans assets/img/ and regenerates js/pages.js
└── assets/
    ├── img/                   # covers + content pages
    └── landing/               # spine asset for the 3D hero
```

## Page naming convention
```
assets/img/cover-front.webp    # front cover (fixed name)
assets/img/cover-back.webp     # back cover  (fixed name)
assets/img/page-001.webp       # content pages, numbered sequentially
assets/img/page-002.webp
assets/img/page-NNN.webp
```

The page count is **derived from the images themselves** — no hardcoded list.
Blank pages (the inside of the back cover) are inserted automatically, so the
back cover always closes over empty space.

## Update the content from the PDF (recommended)
```bash
python3 tools/pdf-to-pages.py path/to/MCMC-Industry-Performance-Report-2025.pdf
```
PDF page 1 becomes the front cover, every other PDF page becomes a content page
(`page-001.webp`, …). Each page is saved three ways: `assets/img/hd/` (300 dpi,
loaded only while zoomed in), `assets/img/` (1489 px, the pages you read) and
`assets/img/thumbs/` (640 px, contents panel and scrubber preview).
`--only hd,thumbs` regenerates just some of them.
The back cover (`cover-back.webp`) is not in the PDF and is kept as is.
Needs `pdftoppm` (poppler-utils) and Pillow.

The current edition holds the full report: 1 front cover, 236 content pages,
2 automatic blank pages and the back cover (240 reader pages).

## How to add / replace pages by hand
1. Drop page images into `assets/img/`, named sequentially (`page-001.webp`,
   `page-002.webp`, …).
2. Regenerate the manifest:
   ```bash
   python3 tools/scan-pages.py
   ```
3. Done. The cover, back cover and blank pages are handled automatically.

The Contents panel is built from `js/toc-data.js`: the chapters and sections of
the report's own Contents page, each with its printed page number (printed page
n sits on PDF page n + 6). Chapter openers use their PDF page number instead.
If the PDF changes, update the numbers there.

## Features
- Realistic 3D page-flip (StPageFlip): inner pages bend like paper, front/back covers turn as stiff hard covers
- Control bar: thumbnails · contents · prev · page scrubber (with preview) · next · zoom · sound · fullscreen
- Page-turn sound (`assets/sounds/page-turn.mp3`), mute setting remembered per browser
- Simple fullscreen: only the book and the control bar (on iPhone, where Safari has no element fullscreen, the reader covers the screen itself)
- Phones held upright: 1 page, printed on one side (the back of a turning sheet is plain paper); previous page plays the forward curl backwards
- Phones held sideways: 2-page spread with the real book turn, like desktop
- Pinch to zoom on touch screens (one finger pans, double tap returns to fit); +/− buttons, keys and drag-to-pan on desktop
- Phones held upright: a slim bar (prev / scrubber / page / next) plus a round menu button for thumbnails, contents, sound and full screen
- Phones held sideways: arrows beside the page and a floating menu button
- High-resolution scans swap in while zoomed past 130%
- Responsive: 1 page on upright phones, 2-page spread on sideways phones, tablets and desktop
- Soft, realistic shadows: drop shadow under the book, fold shadow while turning, gutter shading at the spine
- Front & back cover close on the outside (single page, centered)
- Contents panel: the report's chapters and sections with page numbers, current section highlighted
- Thumbnails panel: grid of every page
- Zoom in/out and fullscreen mode
- Lazy image loading: only the pages around the reader are downloaded; thumbnails for the panel
- Self-contained — no CDN or external dependencies

## Run locally
```bash
python3 -m http.server 8000
# landing page:  http://localhost:8000/index.html
# flipbook:      http://localhost:8000/reader.html
```

## Deploy
- **Netlify**: upload this folder (drag & drop); root is `index.html`.
- **MCMC server**: place this entire folder in the `/ipr/2025/` subdirectory.
  - The flipbook becomes a sub-page: `https://mcmc.gov.my/ipr/2025/`
  - Safe: it lives in its own folder and does not touch the 2024 code.

## QA
Before release, work through [`QA-CHECKLIST.md`](QA-CHECKLIST.md) once every page
has been uploaded.

## Embed into another page (optional)
```html
<iframe src="/ipr/2025/reader.html" width="100%" height="800" style="border:0"></iframe>
```
The iframe isolates the flipbook's CSS/JS from the parent page — no conflicts.
