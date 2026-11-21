#!/usr/bin/env python3
"""Generate a vanilla HTML/CSS version of the read.cv Next.js site.

Reads content/profileData.json and writes index.html + info.html.
Mirrors what the original Next.js app/page.js rendered: a projects view and an
info view. Run it after editing profileData.json:

    python3 build_static.py
"""

import html
import json
import os
import shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
# The repo root is the web root: GitHub Pages publishes it as-is.
OUT = ROOT

with open(os.path.join(OUT, "content/profileData.json")) as f:
    cv = json.load(f)

g = cv["general"]
contact = cv["contact"]

# page.js: combineCollections(cv.projects, cv.sideProjects) filtered to those with
# attachments. A project with "hidden": true is kept in the data but left off the
# page — set it back to false (or remove the key) to show it again.
def visible(project):
    """Attachments minus any marked "hidden": true — kept in the data, left off
    the page, so they can be brought back by flipping the flag."""
    return [a for a in project["attachments"] if not a.get("hidden")]


projects = [
    p for p in (cv["projects"] + cv["sideProjects"])
    if visible(p) and not p.get("hidden")
]


def esc(s):
    return html.escape(s or "", quote=True)


def versioned(name):
    """Append a content hash so a changed stylesheet or script is never served
    from a stale cache after a deploy."""
    import hashlib
    path = os.path.join(OUT, name)
    if not os.path.exists(path):
        return name
    digest = hashlib.md5(open(path, "rb").read()).hexdigest()[:8]
    return "%s?v=%s" % (name, digest)


# Terms that read badly when a line break lands inside them. Joined with
# non-breaking spaces so they wrap as one unit. The profile's own data already
# does this for "NFT marketplace"; these are the remaining cases in the copy.
NO_BREAK = [
    "art direction",
    # Just the head of the org name, not all four words: gluing the whole thing
    # makes a run so wide it owns its line, which strands the words before it.
    "Indian Space",
    # A product name reads badly split across lines.
    "VegNonVeg x Beats",
    # Long enough that the run will not fit after "Kafeel,", so it moves down
    # as a unit rather than leaving "as" stranded at the end of the line.
    "as an extension",
]


def glue(text):
    for phrase in NO_BREAK:
        text = text.replace(phrase, phrase.replace(" ", " "))
    return text


def rich_text(text):
    """readcv's <RichText> stand-in: blank-line separated blocks become paragraphs."""
    blocks = [b.strip() for b in (text or "").split("\n\n") if b.strip()]
    return "\n        ".join(
        "<p>%s</p>" % esc(glue(b)).replace("\n", "<br>") for b in blocks
    )


def media_item(att, link):
    aspect = "%s / %s" % (att["width"], att["height"])
    # JSON stores server-absolute paths; relative keeps the pages openable from disk too.
    # The content hash means replacing an image without renaming it still reaches
    # visitors, instead of being masked by a cached copy of the old one.
    src = esc(versioned(att["url"].lstrip("/")))
    if att["type"] == "image":
        inner = '<img loading="lazy" src="%s" alt="">' % src
    else:
        inner = (
            # autoplay keeps the browser's own behaviour as the baseline;
            # script.js additionally pauses whatever scrolls out of view so the
            # page never holds more simultaneous decoders than iOS will give.
            '<video src="%s" autoplay muted playsinline loop preload="auto"></video>'
            % src
        )
    attrs = (
        'class="media" style="aspect-ratio: %s" data-w="%s" data-h="%s"%s'
        % (aspect, att["width"], att["height"],
           ' data-full="1"' if att.get("fullWidth") else "")
    )
    # Media is never a link: the project heading carries the outbound link, and
    # wrapping every image in an anchor made the whole grid clickable.
    return "<div %s>%s</div>" % (attrs, inner)


def project_block(p, last):
    url = p.get("url")
    heading = esc(p["heading"])
    if url:
        heading_html = (
            '<h2><a href="%s" target="_blank" rel="noopener noreferrer">%s</a></h2>'
            % (esc(url), heading)
        )
    else:
        heading_html = "<h2>%s</h2>" % heading

    parts = [heading_html, "<p>%s</p>" % esc(p.get("year"))]
    if p.get("description"):
        parts.append(rich_text(p["description"]))

    collabs = p.get("collaborators") or []
    if collabs:
        links = []
        for i, c in enumerate(collabs):
            punct = ", " if i < len(collabs) - 1 else "."
            links.append(
                '<a href="%s" target="_blank" rel="noopener noreferrer">%s</a>%s'
                % (esc(c["profileURL"]), esc(c["displayName"]), punct)
            )
        parts.append("<p>In collaboration with&nbsp;%s</p>" % "".join(links))

    items = "\n          ".join(media_item(a, url) for a in visible(p))

    block = """      <div class="project">
        <div class="projectInfo">
          %s
        </div>
        <div class="attachments">
          <div class="masonry">
          %s
          </div>
        </div>
      </div>""" % (
        "\n          ".join(parts),
        items,
    )
    if not last:
        block += "\n      <hr>"
    return block


def page(title, body, extra_head=""):
    return """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>%s</title>
  <meta name="description" content="%s">
  <meta property="og:title" content="%s">
  <meta property="og:description" content="%s">
  <meta property="og:image" content="opengraph-image.png">
  <meta property="og:type" content="website">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:ital,opsz,wght@0,14..32,100..900;1,14..32,100..900&amp;display=swap">
  <link rel="stylesheet" href="%s">
  <link rel="icon" href="data:,">%s
</head>
<body>
  <div class="container">
    <div class="navigation">
      <h1><a class="infoToggle" href="index.html">%s</a></h1>
      <a class="infoToggle" href="info.html">Info</a>
    </div>
%s
  </div>
</body>
</html>
""" % (
        esc(title),
        esc(g.get("about") or g.get("byline")),
        esc(title),
        esc(g.get("about") or g.get("byline")),
        versioned("styles.css"),
        extra_head,
        esc(g["displayName"]),
        body,
    )


site_title = "%s - Portfolio" % g["displayName"]

# --- index.html (projects view) ---
projects_html = "\n".join(
    project_block(p, i == len(projects) - 1) for i, p in enumerate(projects)
)
index_body = '    <div class="projects">\n%s\n    </div>' % projects_html
index_html = page(
    site_title, index_body,
    extra_head='\n  <script src="%s" defer></script>' % versioned("script.js"),
)

# --- info.html ---
info_parts = []
about = g.get("about") or g.get("byline")
if about:
    info_parts.append(rich_text(about))
if contact:
    links = ", ".join(
        '<a href="%s" target="_blank" rel="noopener noreferrer">%s</a>'
        % (esc(c["url"]), esc(c["platform"]))
        for c in contact
    )
    info_parts.append("<p>%s</p>" % links)
info_body = '    <div class="information">\n        %s\n    </div>' % "\n        ".join(
    info_parts
)
info_html = page(site_title, info_body)

os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "index.html"), "w") as f:
    f.write(index_html)
with open(os.path.join(OUT, "info.html"), "w") as f:
    f.write(info_html)
og_source = os.path.join(ROOT, "app/opengraph-image.png")
og_target = os.path.join(OUT, "opengraph-image.png")
if os.path.exists(og_source) and not os.path.exists(og_target):
    shutil.copy(og_source, og_target)

print("projects:", len(projects))
print("wrote", os.path.join(OUT, "index.html"), os.path.getsize(os.path.join(OUT, "index.html")), "bytes")
print("wrote", os.path.join(OUT, "info.html"), os.path.getsize(os.path.join(OUT, "info.html")), "bytes")
