#!/usr/bin/env python3
"""Sync a project's images from _incoming/ to the site.

    python3 sync_project.py "VegNonVeg x Beats" Beats

Reads every _incoming/<prefix><number>.<ext>, orders them by that number, caps
the long edge, copies them into content/media/ named after the project, replaces
the project's attachment list, and rebuilds the HTML. Deleting, adding or
renumbering files in _incoming/ and rerunning is all it takes to rearrange a
project — the originals in _incoming/ are never modified.
"""

import glob
import json
import os
import re
import shutil
import subprocess
import sys

CAP = 1600          # long edge; keeps decoded memory inside what iOS Safari allows
ROOT = os.path.dirname(os.path.abspath(__file__))
INC = os.path.join(ROOT, "_incoming")
MEDIA = os.path.join(ROOT, "content/media")


def dims(path):
    out = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", path],
                         capture_output=True, text=True).stdout
    w = int([l for l in out.splitlines() if "pixelWidth" in l][0].split(":")[1])
    h = int([l for l in out.splitlines() if "pixelHeight" in l][0].split(":")[1])
    return w, h


def main(heading, prefix):
    slug = re.sub(r"[^A-Za-z0-9]+", "-", heading).strip("-")
    data_path = os.path.join(ROOT, "content/profileData.json")
    data = json.load(open(data_path))
    matches = [p for p in data["projects"] if p["heading"] == heading]
    if not matches:
        sys.exit(f"no project called {heading!r} in profileData.json")
    project = matches[0]

    for old in glob.glob(os.path.join(MEDIA, f"{slug}-*")):
        os.remove(old)

    pattern = re.compile(rf"{re.escape(prefix)}(\d+)\.(jpg|jpeg|png|gif|mp4)$", re.I)
    files = sorted(
        (int(m.group(1)), f, m.group(2).lower())
        for f in os.listdir(INC) if (m := pattern.match(f))
    )
    if not files:
        sys.exit(f"no files matching {prefix}<number>.<ext> in {INC}")

    # Two files sharing a number have no defined order between them, and the
    # mistake is invisible on the page — it just shows up twice in one slot.
    seen = {}
    for num, name, _ in files:
        seen.setdefault(num, []).append(name)
    clashes = {n: v for n, v in seen.items() if len(v) > 1}
    if clashes:
        for n, names in sorted(clashes.items()):
            print(f"  number {n} is used by: {', '.join(names)}")
        sys.exit("  renumber one of them so the order is unambiguous, then rerun")

    attachments = []
    for num, name, ext in files:
        dst_name = f"{slug}-{num}.{ext}"
        dst = os.path.join(MEDIA, dst_name)
        shutil.copy2(os.path.join(INC, name), dst)
        if ext == "mp4":
            w, h = 0, 0                      # videos are not resized here
        else:
            w, h = dims(dst)
            if max(w, h) > CAP:
                subprocess.run(["sips", "-Z", str(CAP), dst], capture_output=True, check=True)
                w, h = dims(dst)
        attachments.append({
            "type": "video" if ext == "mp4" else "image",
            "width": w, "height": h,
            "url": f"/content/media/{dst_name}",
        })

    previous = [a["url"].split("-")[-1].split(".")[0] for a in project["attachments"]]
    project["attachments"] = attachments
    json.dump(data, open(data_path, "w"), indent=1, ensure_ascii=False)

    now = [str(n) for n, _, _ in files]
    print(f"  {heading}: {len(previous)} -> {len(attachments)} images")
    print("  order:  ", ", ".join(now))
    dropped = [x for x in previous if x not in now]
    added = [x for x in now if x not in previous]
    if dropped: print("  dropped:", ", ".join(dropped))
    if added:   print("  added:  ", ", ".join(added))
    subprocess.run([sys.executable, os.path.join(ROOT, "build_static.py")], check=True)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
