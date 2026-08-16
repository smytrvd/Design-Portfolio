# Design Portfolio

Portfolio site for Saumya Trivedi, originally a [read.cv](https://read.cv) "Mexico City"
template export. It was a Next.js app; it is now plain HTML and CSS with no build
step, no dependencies, and no runtime.

The repo root is the web root, published by GitHub Pages exactly as it sits.

## Running it locally

Any static file server works. With Python:

```bash
python3 -m http.server 8000
```

Then open <http://localhost:8000>. The pages also open directly from disk
(`index.html`) — all asset paths are relative.

## Layout

```
index.html           Projects view
info.html            Info view (bio + contact links)
styles.css
script.js            Masonry columns for the project media
opengraph-image.png
content/
├── profileData.json The read.cv profile export — the source of all copy
├── media/           Project images and video
└── collaborators/
build_static.py      Regenerates the two HTML files from profileData.json
.nojekyll            Tells GitHub Pages to publish the files untouched
app/                 Original Next.js source, kept for reference; unused
```

## Editing

Copy, project order, links and media all come from `content/profileData.json`.
After editing it, regenerate the pages:

```bash
python3 build_static.py
```

The HTML it writes is plain and readable, so small one-off tweaks can also be made
directly in `index.html` / `info.html` — just note that rerunning the generator
overwrites them.

Design details live in `styles.css`, which keeps the original template's CSS
variables for color, spacing and type:

- The page background is pinned to `oklch(0.2 0.003 240)` on every screen; the
  device's light/dark preference is deliberately ignored, so the text and border
  colors are pinned alongside it.
- `--text-column` sets the project text column. It renders at 90% of that value
  while the image column is sized off the full value, so changing one does not
  move the other.
- Type is [Inter](https://fonts.google.com/specimen/Inter), loaded from Google
  Fonts, which means the pages want a network connection to render as designed.

`build_static.py` also holds a short `NO_BREAK` list of phrases joined with
non-breaking spaces ("art direction", "Indian Space") so line breaks never land
inside them.

## Notes

The original Next.js app in `app/` no longer runs as-is: its data now lives under
`content/` rather than `public/content/`. It is kept only as a reference for
the markup the template produced.
