"""Typographic covers (1200x630) for the French blog posts whose GoDaddy photos are not carried over.

    python3 -I fr/blog/make_covers.py <Newsreader.ttf> <PlusJakartaSans.ttf> fr/blog/build/posts.json fr/blog/covers <n> [<n> ...]

The fonts are the site's own (Google Fonts: Newsreader, Plus Jakarta Sans), as variable TTF files.
"""
import json
import math
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

serif_path, sans_path, posts_json, out_dir = sys.argv[1:5]
wanted = set(sys.argv[5:])
W, H = 1200, 630
INK = (15, 39, 48)
SEA = (24, 78, 92)
PAPER = (255, 254, 251)
SAND = (236, 214, 180)


def font(path, size, axes):
    f = ImageFont.truetype(path, size)
    vals = []
    for a in f.get_variation_axes():
        n = a["name"]
        key = n.decode() if isinstance(n, bytes) else n
        vals.append(axes.get(key, a["default"]))
    f.set_variation_by_axes(vals)
    return f


def sans(size, weight):
    return font(sans_path, size, {"Weight": weight})


def serif(size):
    return font(serif_path, size, {"Optical size": 72, "Weight": 400})


def spaced(d, xy, text, f, fill, gap):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f) + gap


def wrap(d, text, f, width):
    words, lines, cur = text.split(" "), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=f) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def cover(post, seed):
    img = Image.new("RGB", (W, H), INK)
    px = img.load()
    for y in range(H):
        for x in range(W):
            t = min(1.0, max(0.0, (x / W) * 0.55 + (y / H) * 0.75 - 0.15))
            px[x, y] = tuple(round(INK[i] + (SEA[i] - INK[i]) * t) for i in range(3))
    # sea lines across the lower right
    waves = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    wd = ImageDraw.Draw(waves)
    for k in range(6):
        base = 456 + k * 24
        amp = 7 + k * 1.5
        pts = []
        for x in range(640, W + 10, 6):
            ph = seed * 0.9 + k * 0.7
            pts.append((x, base + amp * math.sin(x / (70 + 6 * k) + ph)))
        wd.line(pts, fill=SAND + (40 + 10 * k,), width=2)
    # fade the lines in from the left, so they start softly and stay clear of the text
    fade = Image.new("L", (W, H), 0)
    fp = fade.load()
    for x in range(W):
        v = 0 if x < 640 else min(255, round(255 * (x - 640) / 220))
        for y in range(H):
            fp[x, y] = v
    r, g, b, a = waves.split()
    a = Image.composite(a, Image.new("L", (W, H), 0), fade)
    waves = Image.merge("RGBA", (r, g, b, a))
    img = Image.alpha_composite(img.convert("RGBA"), waves).convert("RGB")

    d = ImageDraw.Draw(img)
    x = 72
    d.text((x, 58), "swflimmobilier.com", font=sans(28, 600), fill=PAPER)
    spaced(d, (x, 100), "LE BLOG EN FRANÇAIS", sans(15, 600), SAND, 2.2)

    title = post["title"].replace(" :", " :").replace(" ?", " ?")
    # keep short words (also elided: "d’une", "qu’il") and numbers with the word after them, so no line ends on
    # "en", "de", "au", "d’une", "10"..., and keep place names whole
    short = "en|de|à|au|aux|le|la|les|du|des|et|ou|pour|sur|un|une|depuis|quand|on|ce|que|qui|sans|par|avec"
    title = re.sub(r"(?<!\S)((?:[dlnjsc]’|qu’)?(?:" + short + r")) ", "\\1\u00a0", title)
    title = re.sub(r"(?<!\S)(\d+) ", "\\1\u00a0", title)
    for name in ("Cape Coral", "Fort Myers", "Bonita Springs", "Marco Island"):
        title = title.replace(name, name.replace(" ", "\u00a0"))
    size = 70
    while True:
        f = serif(size)
        lines = wrap(d, title, f, W - 2 * x)
        if len(lines) <= 3 or size <= 48:
            break
        size -= 4
    line_h = round(size * 1.14)
    block = line_h * len(lines)
    top = 196 + max(0, (3 * round(70 * 1.14) - block) // 2) - 10
    spaced(d, (x, top - 40), post["category"].upper(), sans(16, 600), SAND, 1.8)
    for i, line in enumerate(lines):
        d.text((x - 3, top + i * line_h), line, font=f, fill=PAPER)
    d.text((x, 560), "Soline Jellerson, REALTOR®, Premiere Plus Realty Co.", font=sans(22, 400), fill=SAND)
    return img


posts = json.loads(Path(posts_json).read_text(encoding="utf-8"))["posts"]
out = Path(out_dir)
out.mkdir(parents=True, exist_ok=True)
for i, p in enumerate(posts):
    if p["n"] not in wanted:
        continue
    name = f"{p['n']}-{p['urlSlug']}.jpg"
    cover(p, i).save(out / name, "JPEG", quality=86, optimize=True, progressive=True)
    print(name)
