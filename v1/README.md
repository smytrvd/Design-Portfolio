# Design Portfolio

Portfolio site for Saumya Trivedi — plain HTML and CSS. No build step, no
dependencies, no framework. Live at <https://smytrvd.com>.

The repo root is the web root, published by GitHub Pages exactly as it sits, so
pushing to `main` updates the live site.

## Running it locally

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
CNAME                Custom domain for GitHub Pages
.nojekyll            Tells GitHub Pages to publish the files untouched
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

Two flags the generator understands, both set per entry in `profileData.json`:

- `"hidden": true` on a project keeps it in the data but leaves it off the page.
  Set it back to `false` or delete the key to show it again.
- `"hidden": true` on a single attachment does the same for one image or video.
- `"fullWidth": true` on an attachment makes that item span the whole grid
  instead of sitting in one masonry column.

To rearrange a project's images, edit `_incoming/` and run the sync script with
the project's heading and the filename prefix:

```bash
python3 sync_project.py "VegNonVeg x Beats" Beats
```

## Design notes

Everything visual lives in `styles.css`:

- The page background is pinned to `oklch(0.2 0.003 240)` on every screen; the
  device's light/dark preference is deliberately ignored, so the text and border
  colors are pinned alongside it.
- `--text-column` sets the project text column. It renders at 90% of that value
  while the image column is sized off the full value, so changing one does not
  move the other.
- Type is [Inter](https://fonts.google.com/specimen/Inter), loaded from Google
  Fonts, so the pages want a network connection to render as designed.

`build_static.py` holds a short `NO_BREAK` list of phrases joined with
non-breaking spaces ("art direction", "Indian Space") so line breaks never land
inside them.
