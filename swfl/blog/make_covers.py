"""Typographic covers (1200x630) for the new English posts of the solinesellsswfl.com blog, in the style of the
French blog's covers (fr/blog/make_covers.py).

    python3 -I swfl/blog/make_covers.py <Newsreader.ttf> <PlusJakartaSans.ttf> swfl/blog/posts swfl/blog/covers <nn> [<nn> ...]

Each cover is named after its post's file (NN-slug.jpg). The fonts are the site's own (Google Fonts: Newsreader,
Plus Jakarta Sans), as variable TTF files.
"""
import math
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

serif_path, sans_path, posts_dir, out_dir = sys.argv[1:5]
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


def title_of(path):
    m = re.search(r'^title: "(.*)"$', path.read_text(encoding="utf-8"), re.M)
    return m.group(1)


def cover(title, seed):
    img = Image.new("RGB", (W, H), INK)
    px = img.load()
    for y in range(H):
        for x in range(W):
            t = min(1.0, max(0.0, (x / W) * 0.55 + (y / H) * 0.75 - 0.15))
            px[x, y] = tuple(round(INK[i] + (SEA[i] - INK[i]) * t) for i in range(3))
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
    d.text((x, 58), "solinesellsswfl.com", font=sans(28, 600), fill=PAPER)
    spaced(d, (x, 100), "SOUTHWEST FLORIDA WATERFRONT BLOG", sans(15, 600), SAND, 2.2)

    # keep short words with the word after them, so no line ends on "a", "the", "on"..., and keep place names whole
    short = "a|an|the|in|on|of|to|for|and|or|at|by|with|from"
    t = re.sub(r"(?<!\S)(" + short + r") ", "\\1\u00a0", title, flags=re.I)
    for name in ("Fort Myers", "Marco Island", "Fifth Avenue South", "Naples, Florida"):
        t = t.replace(name, name.replace(" ", "\u00a0"))
    size = 70
    while True:
        f = serif(size)
        lines = wrap(d, t, f, W - 2 * x)
        if len(lines) <= 3 or size <= 48:
            break
        size -= 4
    line_h = round(size * 1.14)
    block = line_h * len(lines)
    top = 196 + max(0, (3 * round(70 * 1.14) - block) // 2) - 10
    spaced(d, (x, top - 40), "SOUTHWEST FLORIDA AREAS", sans(16, 600), SAND, 1.8)
    for i, line in enumerate(lines):
        d.text((x - 3, top + i * line_h), line, font=f, fill=PAPER)
    d.text((x, 560), "Soline Jellerson, REALTOR®, Premiere Plus Realty Co.", font=sans(22, 400), fill=SAND)
    return img


out = Path(out_dir)
out.mkdir(parents=True, exist_ok=True)
for i, p in enumerate(sorted(Path(posts_dir).glob("*.md"))):
    if p.name[:2] not in wanted:
        continue
    name = p.stem + ".jpg"
    cover(title_of(p), i).save(out / name, "JPEG", quality=86, optimize=True, progressive=True)
    print(name)
