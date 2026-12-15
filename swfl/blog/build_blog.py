"""The solinesellsswfl.com blog import (Dec 15, 2026): checks the new English posts in swfl/blog/posts/ and writes
the plan that swfl_blog_import.py runs on Eric's Mac.

    python3 swfl/blog/build_blog.py            # check the new posts, print a summary
    python3 swfl/blog/build_blog.py package    # also write swfl/blog/build/import_plan.json and preview.html

The plan has two parts:
- moves: Soline's regional posts that leave the southcapeflorida.com blog for this one, keeping their slugs (the
  35 regional posts of the 38 listed in swfl/blog.src.js, plus a Fort Myers post from Dec 2026);
- new_posts: English versions of Soline's own French posts from her old GoDaddy site (fr/blog/posts/39-50), one
  Markdown file each, with the header below. They go up with today's date;
- cape_copies: the moved posts that come back on southcapeflorida.com as copies marked with the solinesellsswfl.com
  canonical (34: all of the 38's moves but the Naples Halcyon post), each at a new address made from its label.

    ---
    src: <the French post they come from, fr/blog/posts/NN-...>
    slug: <URL slug>
    title: "<title>"
    description: "<meta description, 155 characters at most>"
    image: <cover image URL>
    image_alt: "<alt text>"
    ---
    <body in Markdown>

The contact paragraph is not in the posts: the build adds it at the end (CONTACT).
No ids in here: the script on Eric's Mac reads them from the blog agent's own config.
"""
import html as htmllib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
POSTS = HERE / "posts"
BUILD = HERE / "build"
ORIGIN = "https://solinesellsswfl.com"
CATEGORY = "Southwest Florida Areas"
FIELDS = ["src", "slug", "title", "description", "image", "image_alt"]
# copied into GHL's media library before the posts go up: this repo's GitHub Pages (the covers in swfl/blog/covers/)
# and GoDaddy's image CDN (Soline's own photos from her old site)
REHOST = ("ejellerson.github.io", "img1.wsimg.com")

CONTACT = (
    "For local advice on a specific home in Naples, Bonita Springs, Marco Island, Fort Myers or Cape Coral, talk "
    "with Soline, in English or French: call or text (239) 412-9779, email "
    "[soline.jellerson@gmail.com](mailto:soline.jellerson@gmail.com), or "
    "[book a time online](https://solinesellsswfl.com/book)."
)

# Of the 38 posts written before solinesellsswfl.com had its own blog, these 3 are about Cape Coral alone and stay
# on southcapeflorida.com; the other 35 move here (Eric, Dec 15).
CAPE_ONLY = [
    "comparing-cape-coral-off-water-homes-boat-trailer-storage-ramp-access-and-costs",
    "bimini-square-on-cape-coral-parkway-what-a-new-mixed-use-hub-could-mean-for-home-values-wa",
    "bimini-square-in-cape-coral-a-new-waterfront-hub-on-cape-coral-parkway",
]
# written for the Cape Coral blog after Dec 2: the Fort Myers one moves too, the two Cape Coral ones stay
LATER_MOVES = ["fort-myers-sellers-verify-your-enclosed-lanai-before-counting-it-as-living-area"]
LATER_KEEPS = [
    "before-you-list-in-cape-coral-does-your-dock-lift-and-seawall-have-a-complete-permit-file",
    "does-this-cape-coral-dock-fit-your-boating-schedule-check-the-route-before-you-tour",
]
PILOT = "halcyon-residences-naples-what-this-new-luxury-address-signals-for-swfl-buyers-sellers-in"


def archive():
    """The 38 posts listed in the ARCHIVE list of swfl/blog.src.js, in its order: slug -> its short label there.
    Only that list counts: the guides added later are in other lists of the same file."""
    src = (HERE.parent / "blog.src.js").read_text(encoding="utf-8")
    block = src[src.index("var ARCHIVE = ["):]
    return dict(re.findall(r"\['([a-z0-9\-]+)', '([^']+)'\]", block[:block.index("\n  ];")]))


def earlier_slugs():
    return list(archive())


# back on southcapeflorida.com as marked copies (Eric, Dec 15): every moved post of the 38 except this Naples one
COPY_SKIP = [PILOT]


def label_slug(label):
    s = label.lower().replace("\u2019", "").replace("'", "").replace("&", " and ")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def cape_copies(taken):
    """The moved posts republished on southcapeflorida.com, each at a new address made from its label (GHL keeps a
    slug unique across the sub-account, and the solinesellsswfl.com posts now hold the old ones)."""
    out, seen = [], set()
    for slug, label in archive().items():
        if slug in CAPE_ONLY or slug in COPY_SKIP:
            continue
        new = label_slug(label)
        if new in seen or new in taken or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", new) or len(new) > 90:
            raise SystemExit(f"cape copy address not usable: {new}")
        seen.add(new)
        out.append({"slug": slug, "cape_slug": new})
    return out


def plan_lists():
    old = earlier_slugs()
    if len(old) != 38 or any(s not in old for s in CAPE_ONLY + [PILOT]):
        raise SystemExit("swfl/blog.src.js no longer lists the 38 earlier posts as expected")
    moves = [PILOT] + [s for s in old if s not in CAPE_ONLY and s != PILOT] + LATER_MOVES
    return moves, CAPE_ONLY + LATER_KEEPS


def read_post(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n(.*)\Z", text, re.S)
    if not m:
        raise ValueError(f"{path.name}: no header")
    meta = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        v = v.strip()
        if len(v) >= 2 and v[0] == v[-1] == '"':
            v = v[1:-1]
        meta[k.strip()] = v
    return meta, m.group(2).strip() + "\n"


def check(path, meta, body, seen, taken):
    errs = []
    for f in FIELDS:
        if not meta.get(f):
            errs.append(f"missing {f}")
    slug = meta.get("slug", "")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
        errs.append(f"slug not plain ASCII: {slug!r}")
    if len(slug) > 70:
        errs.append(f"slug too long ({len(slug)})")
    if slug in seen:
        errs.append(f"slug repeats {seen[slug]}")
    if slug in taken:
        errs.append("slug is one of the moved or earlier posts")
    seen[slug] = path.name
    if len(meta.get("title", "")) > 95:
        errs.append(f"title over 95 characters ({len(meta['title'])})")
    if not 70 <= len(meta.get("description", "")) <= 155:
        errs.append(f"description is {len(meta.get('description', ''))} characters (70 to 155)")
    text = " ".join(meta.get(f, "") for f in ("title", "description", "image_alt")) + body
    if "—" in text or "–" in text:
        errs.append("an em or en dash")
    if re.search(r"\]\((?!https://|mailto:)", body):
        errs.append("a link that isn't https")
    if re.search(r"[àâçéèêëîïôûùüÿœæ«»]", body.replace("Médiamétrie", "")):
        errs.append("French characters left in the body")
    if "soline.jellerson@" in body or "412-9779" in body:
        errs.append("contact details in the body (the build adds them)")
    return errs


def render(body):
    from markdown_it import MarkdownIt
    md = MarkdownIt("commonmark", {"html": False}).enable("table")
    if "\n## Sources" in "\n" + body:
        head, _, tail = ("\n" + body).partition("\n## Sources")
        body = head.strip() + "\n\n" + CONTACT + "\n\n## Sources" + tail
    else:
        body = body.rstrip() + "\n\n" + CONTACT + "\n"
    return md.render(body).replace("<img ", '<img loading="lazy" ').strip()


def new_posts(taken):
    files = sorted(POSTS.glob("*.md"))
    seen, out, bad = {}, [], 0
    for p in files:
        meta, body = read_post(p)
        errs = check(p, meta, body, seen, taken)
        if errs:
            bad += 1
            print(f"{p.name}: " + "; ".join(errs))
            continue
        raw = render(body)
        srcs = [htmllib.unescape(s) for s in re.findall(r'<img [^>]*src="([^"]+)"', raw)]
        out.append({
            "n": p.name[:2], "file": p.name, "src": meta["src"], "title": meta["title"],
            "description": meta["description"], "urlSlug": meta["slug"],
            "canonicalLink": f"{ORIGIN}/post/{meta['slug']}", "imageUrl": meta["image"],
            "imageAltText": meta["image_alt"], "rawHTML": raw,
            "rehost": sorted({u for u in srcs + [meta["image"]] if any(h in u for h in REHOST)}),
            "words": len(body.split()),
        })
    return out, bad


def preview(posts):
    parts = [f'<article><p class="meta">/post/{x["urlSlug"]} · from {htmllib.escape(x["src"])} · {x["words"]} words</p>'
             f'<img class="cover" src="{htmllib.escape(x["imageUrl"])}" alt="{htmllib.escape(x["imageAltText"])}">'
             f'<h1>{htmllib.escape(x["title"])}</h1><p class="desc">{htmllib.escape(x["description"])}</p>'
             f'{x["rawHTML"]}</article>' for x in posts]
    page = ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>New SWFL posts, preview</title>'
            '<style>body{font:17px/1.6 Georgia,serif;max-width:760px;margin:40px auto;padding:0 20px;color:#0F2730}'
            'article{border-bottom:2px solid #ddd;padding:24px 0 40px}.meta{font:13px sans-serif;color:#667}'
            '.cover{width:100%;border-radius:8px}.desc{font-style:italic;color:#445}h1{line-height:1.15}'
            'img{max-width:100%}</style></head><body>' + "".join(parts) + "</body></html>")
    (BUILD / "preview.html").write_text(page, encoding="utf-8")


def main():
    moves, keep = plan_lists()
    posts, bad = new_posts(set(earlier_slugs()) | set(moves) | set(keep))
    print(f"{len(moves)} posts to move (pilot: {moves[0][:60]}...), {len(keep)} staying on southcapeflorida.com, "
          f"{len(posts)} new posts, {bad} with problems")
    if bad:
        return 1
    if sys.argv[1:] == ["package"]:
        BUILD.mkdir(exist_ok=True)
        copies = cape_copies(set(moves) | set(keep) | {p["urlSlug"] for p in posts})
        plan = {"category": CATEGORY, "moves": moves, "keep": keep,
                "new_posts": [{k: v for k, v in p.items() if k != "words"} for p in posts],
                "cape_copies": copies}
        (BUILD / "import_plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
        preview(posts)
        print(f"build/import_plan.json and build/preview.html written; "
              f"{len({u for p in posts for u in p['rehost']})} images to copy into GHL")
    return 0


if __name__ == "__main__":
    sys.exit(main())
