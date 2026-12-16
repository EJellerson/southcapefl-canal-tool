"""Make a listing's web photos from the photographer's set, which stays off this repo.

    python3 listings/photos.py willet464 /path/to/photos [/path/to/floorplan.jpg]

The photos folder holds the set as delivered, each file name starting with its number in the set ("01_...jpg").
Writes, for the listing's key in listings.py:
  swfl/assets/listings/<key>-NN.webp     the page's photos, in its gallery order, 1600 px wide
  swfl/assets/listings/<key>-card.webp   the first photo for the listing cards, 800 px wide
  swfl/assets/listings/<key>-og.jpg      the first photo for social shares, 1200 x 630
  swfl/assets/listings/<key>-plan.webp   the floor plan for the page, 2000 px wide, and <key>-plan.jpg at full size
"""
import os
import sys

from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "swfl", "assets", "listings")
sys.path.insert(0, HERE)
from listings import LISTINGS  # noqa: E402


def load(path):
    im = Image.open(path)
    im = ImageOps.exif_transpose(im)
    return im.convert("RGB")


def fit_width(im, w):
    return im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)


def main(key, src, plan=None):
    lst = next(x for x in LISTINGS if x["key"] == key)
    files = {int(f.split("_")[0]): f for f in os.listdir(src) if f.lower().endswith(".jpg") and f.split("_")[0].isdigit()}
    os.makedirs(OUT, exist_ok=True)
    total = 0
    for i, (n, _, _) in enumerate(lst["photos"], 1):
        im = fit_width(load(os.path.join(src, files[n])), 1600)
        out = os.path.join(OUT, f"{key}-{i:02d}.webp")
        im.save(out, "WEBP", quality=74, method=6)
        total += os.path.getsize(out)
        if i == 1:
            first = load(os.path.join(src, files[n]))
            card = fit_width(first, 800)
            card.save(os.path.join(OUT, f"{key}-card.webp"), "WEBP", quality=70, method=6)
            og = fit_width(first, 1200)
            top = max(0, round((og.height - 630) * 0.2))    # keep the roofline
            og.crop((0, top, 1200, top + 630)).save(os.path.join(OUT, f"{key}-og.jpg"), "JPEG", quality=84, optimize=True, progressive=True)
    print(f"{len(lst['photos'])} photos, {total / 1e6:.1f} MB, {im.size[0]} x {im.size[1]}")
    if plan:
        p = load(plan)
        # trim the drawing's wide white margins, keeping a little air
        box = ImageOps.invert(p.convert("L")).point(lambda v: 255 if v > 24 else 0).getbbox()
        if box:
            m = round(0.02 * p.width)
            p = p.crop((max(0, box[0] - m), max(0, box[1] - m), min(p.width, box[2] + m), min(p.height, box[3] + m)))
        fit_width(p, 2000).save(os.path.join(OUT, f"{key}-plan.webp"), "WEBP", quality=82, method=6)
        p.save(os.path.join(OUT, f"{key}-plan.jpg"), "JPEG", quality=85, optimize=True, progressive=True)
        print("floor plan", p.size)


if __name__ == "__main__":
    main(*sys.argv[1:])
