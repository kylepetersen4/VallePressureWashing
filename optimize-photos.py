#!/usr/bin/env python3
"""
Valle Pressure Washing - gallery photo optimizer

WHAT IT DOES
    Takes the photos you drop into  photos-in/  and turns them into
    properly sized, properly named web images in  img/  so the gallery
    on the site picks them up.

HOW TO USE
    1. Put your photos in the photos-in/ folder (jpg, jpeg, png or heic).
       They are used in filename order, so name them 01.jpg, 02.jpg ...
       if you want a particular order.
    2. Run:   python3 optimize-photos.py
    3. Reload index.html

THE BIG PHOTO AT THE TOP OF THE PAGE
    Name one file  hero.jpg  (or hero.png / hero.heic) and drop it in
    photos-in/ as well. It becomes the background of the header instead
    of the current trailer shot. It is kept out of the gallery.

    Use a landscape photo. If your subject is well off to one side, open
    index.html, search for  object-position  and nudge the first number:
    lower moves the crop left, higher moves it right.

    Photos that are missing simply do not appear. You can start with two
    and add more later. Run it again any time to redo the whole set.

IF PYTHON COMPLAINS ABOUT Pillow
    pip install pillow
"""

import os
import sys

try:
    from PIL import Image
except ImportError:
    sys.exit("Pillow is not installed. Run:  pip install pillow")

HERE   = os.path.dirname(os.path.abspath(__file__))
IN_DIR = os.path.join(HERE, "photos-in")
IMG    = os.path.join(HERE, "img")

THUMB_W, THUMB_Q = 620, 74     # what sits in the gallery grid
FULL_LONG, FULL_Q = 1500, 78   # what opens when a photo is clicked
MAX_PHOTOS = 9                 # matches the tiles in index.html

EXTS = (".jpg", ".jpeg", ".png", ".heic", ".webp")


def load(path):
    im = Image.open(path)
    try:                                   # honour the phone's rotation flag
        from PIL import ImageOps
        im = ImageOps.exif_transpose(im)
    except Exception:
        pass
    return im.convert("RGB")


def build_hero(path):
    """Crop to a 3:2 band and save as the header background."""
    im = load(path)
    target = 3 / 2
    w, h = im.size
    if w / h > target:                     # too wide, trim the sides
        nw = int(h * target)
        box = ((w - nw) // 2, 0, (w - nw) // 2 + nw, h)
    else:                                  # too tall, trim top and bottom,
        nh = int(w / target)               # biased up a little so a standing
        top = int((h - nh) * 0.42)         # person keeps their head
        box = (0, top, w, top + nh)
    im = im.crop(box)
    if im.width > 1400:
        im = im.resize((1400, round(im.height * 1400 / im.width)), Image.LANCZOS)
    out = os.path.join(IMG, "hero-rig.webp")
    im.save(out, "WEBP", quality=62, method=6)
    print(f"  ok  {os.path.basename(path)}  ->  img/hero-rig.webp  "
          f"({im.width}x{im.height}, {os.path.getsize(out)//1024} KB)   [header background]")


def main():
    os.makedirs(IN_DIR, exist_ok=True)
    os.makedirs(IMG, exist_ok=True)

    everything = sorted(
        f for f in os.listdir(IN_DIR)
        if f.lower().endswith(EXTS) and not f.startswith(".")
    )
    hero  = [f for f in everything if os.path.splitext(f)[0].lower() == "hero"]
    files = [f for f in everything if f not in hero]

    if not everything:
        print("No photos found in photos-in/")
        print("Drop some in and run this again.")
        return

    if hero:
        build_hero(os.path.join(IN_DIR, hero[0]))
        if not files:
            print("\nDone. Header background updated. Reload index.html to see it.")
            return
        print()

    if len(files) > MAX_PHOTOS:
        print(f"Found {len(files)} photos. Using the first {MAX_PHOTOS}.")
        print(f"To show more, add extra tiles in index.html.\n")
        files = files[:MAX_PHOTOS]

    for i, name in enumerate(files, start=1):
        stem = f"work-{i:02d}"
        try:
            im = load(os.path.join(IN_DIR, name))
        except Exception as exc:
            print(f"  !  skipped {name}: {exc}")
            continue

        thumb = im.copy()
        thumb.thumbnail((THUMB_W, THUMB_W * 3), Image.LANCZOS)
        thumb.save(os.path.join(IMG, f"{stem}.webp"), "WEBP",
                   quality=THUMB_Q, method=6)

        full = im.copy()
        full.thumbnail((FULL_LONG, FULL_LONG), Image.LANCZOS)
        full.save(os.path.join(IMG, f"{stem}-full.webp"), "WEBP",
                  quality=FULL_Q, method=6)

        kb = os.path.getsize(os.path.join(IMG, f"{stem}.webp")) // 1024
        print(f"  ok  {name}  ->  img/{stem}.webp  ({thumb.width}x{thumb.height}, {kb} KB)")

    print(f"\nDone. {len(files)} photo(s) ready. Reload index.html to see them.")


if __name__ == "__main__":
    main()
