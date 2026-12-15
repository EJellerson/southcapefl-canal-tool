"""French blog for swflimmobilier.com: checks the posts in fr/blog/posts/ and builds the files used to load them
into the French GHL blog.

    python3 fr/blog/build_blog.py            # check every post, print a summary

Each post is a Markdown file with a short header:

    ---
    src: <English slug on southcapeflorida.com, or the GoDaddy /f/ path for Soline's French posts>
    slug: <French URL slug>
    title: "<French title>"
    description: "<French meta description, 155 characters at most>"
    date: <YYYY-MM-DD, the original post's date>
    category: <one of CATEGORIES>
    image: <featured image URL>
    image_alt: "<French alt text>"
    ---
    <body in Markdown, ending with a "## Sources" list when the original had one>

The contact paragraph is not in the posts: the build adds it (CONTACT) before "## Sources", so it can change in one place.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
POSTS = HERE / "posts"

CATEGORIES = [
    "Inondations, assurance et ouragans",
    "Copropriétés, HOA et charges",
    "Prix et négociation",
    "Bord de l’eau, inspections et neuf",
    "Nouveaux lieux à connaître",
    "Quartiers et art de vivre",
    "Acheteurs et vendeurs étrangers",
]

CONTACT = (
    "Pour un avis local sur un bien précis à Naples, Bonita Springs, Marco Island, Fort Myers ou Cape Coral, "
    "parlez-en avec Soline, en français : appel ou WhatsApp au +1 (239) 412-9779, e-mail "
    "[soline.jellerson@gmail.com](mailto:soline.jellerson@gmail.com), ou "
    "[prenez rendez-vous en ligne](https://swflimmobilier.com/rendez-vous)."
)

FIELDS = ["src", "slug", "title", "description", "date", "category", "image", "image_alt"]

# Names that contain English words on purpose (the English-words check skips them).
PROPER_NAMES = ["Matanzas on the Bay"]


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


def check(path, meta, body, seen):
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
    seen[slug] = path.name
    if len(meta.get("title", "")) > 95:
        errs.append(f"title {len(meta['title'])} characters")
    if not 70 <= len(meta.get("description", "")) <= 160:
        errs.append(f"description {len(meta.get('description', ''))} characters")
    if not re.fullmatch(r"\d{4}-\d\d-\d\d", meta.get("date", "")):
        errs.append(f"bad date {meta.get('date')!r}")
    if meta.get("category") not in CATEGORIES:
        errs.append(f"unknown category {meta.get('category')!r}")
    if not meta.get("image", "").startswith("https://"):
        errs.append("image is not an https URL")
    prose = re.sub(r"\]\([^)]*\)", "]", body.split("## Sources")[0])
    for name in PROPER_NAMES:
        prose = prose.replace(name, "")
    if re.search(r"\b(the|and|with|your|buyers|sellers)\b", prose):
        errs.append("English words left in the body")
    if re.search(r"813[ .-]?465|cdn-cgi|email-protection", body):
        errs.append("old contact details or GHL email-protection link in the body")
    if "—" in body or "–" in body:
        errs.append("em or en dash in the body")
    return errs


def english_slugs():
    """The 38 English posts, in the order of the ARCHIVE list in swfl/blog.src.js (the French files are numbered the
    same way). Only that list counts: the guides written later are in other lists of the same file."""
    src = (HERE.parent.parent / "swfl" / "blog.src.js").read_text(encoding="utf-8")
    block = src[src.index("var ARCHIVE = ["):]
    return re.findall(r"\['([a-z0-9\-]+)', '", block[:block.index("\n  ];")])


def todo():
    done = {read_post(p)[0].get("src") for p in POSTS.glob("*.md")}
    left = [(i + 1, s) for i, s in enumerate(english_slugs()) if s not in done]
    for n, s in left:
        print(f"{n:02d} {s}")
    print(f"{len(left)} English posts left")


# ---------- the package the publisher reads (fr/blog/build/posts.json) and a preview page for review ----------

BLOG_ID = "AnlLOhYJpdcHJ7EIiMQl"          # "Blog immobilier en Floride du Sud-Ouest | Soline Jellerson", made Dec 4
AUTHOR_ID = "6b132bddb23865483f433b96"    # Soline Jellerson with the French bio, made Dec 4 (the English blogs use
                                          # their own entry, same name and photo, English bio)
ORIGIN = "https://swflimmobilier.com"
# copied into GHL's media library before the posts go up: GoDaddy's image CDN (Soline's own images from her old
# site) and this repo's GitHub Pages (the covers in fr/blog/covers/)
REHOST = ("img1.wsimg.com", "ejellerson.github.io")
BUILD = HERE / "build"


def typography(html):
    """French spacing in the text between tags: no-break spaces before : ; ! ?, inside « », in numbers and amounts."""
    parts = re.split(r"(<[^>]+>)", html)
    for i, t in enumerate(parts):
        if t.startswith("<"):
            continue
        t = re.sub(r"(\d) (?=\d{3}(?!\d))", "\\1\u202f", t)
        t = re.sub(r"(\d) ([$€])", "\\1\u00a0\\2", t)
        t = re.sub(r"(\d) %", "\\1\u202f%", t)
        t = t.replace(" :", "\u00a0:").replace(" ;", "\u202f;").replace(" !", "\u202f!").replace(" ?", "\u202f?")
        t = t.replace("« ", "«\u00a0").replace(" »", "\u00a0»")
        parts[i] = t
    return "".join(parts)


def render(body):
    from markdown_it import MarkdownIt
    md = MarkdownIt("commonmark", {"html": False}).enable("table")
    if "\n## Sources" in "\n" + body:
        head, _, tail = ("\n" + body).partition("\n## Sources")
        body = head.strip() + "\n\n" + CONTACT + "\n\n## Sources" + tail
    else:
        body = body.rstrip() + "\n\n" + CONTACT + "\n"
    html = md.render(body).replace("<img ", '<img loading="lazy" ')
    return typography(html).strip()


def package():
    import html as htmllib
    import json
    posts = []
    for p in sorted(POSTS.glob("*.md")):
        meta, body = read_post(p)
        raw = render(body)
        srcs = [htmllib.unescape(s) for s in re.findall(r'<img [^>]*src="([^"]+)"', raw)]
        rehost = sorted({u for u in srcs + [meta["image"]] if any(h in u for h in REHOST)})
        posts.append({
            "n": p.name[:2], "file": p.name, "src": meta["src"],
            "title": meta["title"], "description": meta["description"], "urlSlug": meta["slug"],
            "canonicalLink": f"{ORIGIN}/post/{meta['slug']}",
            "publishedAt": meta["date"] + "T12:00:00.000Z",
            "category": meta["category"],
            "imageUrl": meta["image"], "imageAltText": meta["image_alt"],
            "rawHTML": raw, "rehost": rehost,
        })
    out = {"blogId": BLOG_ID, "author": AUTHOR_ID, "status": "PUBLISHED", "type": "manual",
           "categories": CATEGORIES, "posts": posts}
    BUILD.mkdir(exist_ok=True)
    (BUILD / "posts.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    preview(posts)
    n_img = len({u for x in posts for u in x["rehost"]})
    print(f"build/posts.json: {len(posts)} posts, {n_img} images to copy into GHL; build/preview.html")


PREVIEW_BASE = "https://go.agenticdesksolutions.com/preview/"   # GHL previews, readable without a login
BLOG_PREVIEW = PREVIEW_BASE + "UeoM1muvewdQnyY2L9en/post-preview/"
SITE_PAGES = [  # the French website's pages in GHL, path on swflimmobilier.com and preview id
    ("Accueil", "/", "Y2syDdgOUmgjmsnQGqrv"),
    ("Temps en bateau", "/temps-en-bateau", "2uZRytz7oCJy0ZIVzAub"),
    ("Rendez-vous", "/rendez-vous", "WxUYEBT9OS4mcYIMTAcx"),
    ("Politique de confidentialité", "/politique-de-confidentialite", "Xqgxz4YeUQpUxplziOyA"),
    ("Mentions légales", "/mentions-legales", "0RlOGhvTdt2gRxfcVmza"),
    ("Accessibilité", "/accessibilite", "Ob5LVPEb8o3v1YLmnGGD"),
]
TO_CHECK = [  # questions for Soline, shown at the top of the review page
    ("39", "le paragraphe « South Seas » parle des eaux de Clam Bay, or Clam Bay se trouve à Naples. "
           "À confirmer ou à corriger."),
]


def preview(posts):
    """The review page for Soline: the site's pages (links to their GHL previews), then every post as it will read,
    each with a link to its GHL preview. Images show from their current hosts."""
    import html as htmllib
    toc, arts = [], []
    for c in CATEGORIES:
        items = [x for x in posts if x["category"] == c]
        toc.append(f"<h3>{htmllib.escape(c)} ({len(items)})</h3><ol>" + "".join(
            f'<li><a href="#p{x["n"]}">{htmllib.escape(x["title"])}</a> <small>{x["publishedAt"][:10]}</small></li>'
            for x in items) + "</ol>")
    for x in posts:
        arts.append(
            f'<article id="p{x["n"]}"><p class="meta">{x["n"]} · {htmllib.escape(x["category"])} · {x["publishedAt"][:10]}'
            f' · /post/{x["urlSlug"]} · <a href="{BLOG_PREVIEW}{x["urlSlug"]}">aperçu dans GHL</a></p>'
            f'<h1>{htmllib.escape(x["title"])}</h1>'
            f'<p class="desc">{htmllib.escape(x["description"])}</p>'
            f'<img class="cover" src="{htmllib.escape(x["imageUrl"])}" alt="{htmllib.escape(x["imageAltText"])}" loading="lazy">'
            f'{x["rawHTML"]}<p class="top"><a href="#sommaire">Sommaire</a></p></article>')
    pages = "".join(f'<li><a href="{PREVIEW_BASE}{pid}">{htmllib.escape(name)}</a> <small>{path}</small></li>'
                    for name, path, pid in SITE_PAGES)
    checks = "".join(f'<li><a href="#p{n}">Article {n}</a> : {htmllib.escape(text)}</li>' for n, text in TO_CHECK)
    intro = typography(
        '<div class="note"><p>Tout ce qui suit sera public quand le site passera chez GHL : les pages du site, puis les '
        '50 articles du blog tels qu’ils seront publiés. Pour chaque correction, notez la page ou le numéro de '
        'l’article, et la phrase à changer.</p><p>Dans les aperçus GHL, les liens entre les pages ne mènent nulle '
        'part (ouvrez chaque page depuis son lien ci-dessous), et les dates et quelques mots du modèle de blog '
        '(« Read more », « Back to Blog ») sont encore en anglais : ils passeront en français au lancement.</p></div>'
        f'<h2>Les pages du site</h2><ol>{pages}</ol>'
        f'<h2>À vérifier en particulier</h2><ul>{checks}</ul>'
        '<h2>Les 50 articles du blog</h2><p>Les 38 articles anglais réécrits en français (01 à 38) et les 12 articles '
        'de l’ancien site GoDaddy (39 à 50). Le paragraphe de contact en fin d’article est le même partout.</p>')
    page = ("<!DOCTYPE html><html lang=\"fr\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            "<meta name=\"robots\" content=\"noindex\"><title>Relecture du site français : pages et articles</title><style>"
            "body{font:17px/1.6 Georgia,serif;color:#1f2a30;background:#f7f2ea;margin:0}"
            "main{max-width:760px;margin:0 auto;padding:24px 20px 80px}"
            "article{background:#fff;border-radius:10px;padding:28px 32px;margin:28px 0;box-shadow:0 1px 3px rgba(60,40,20,.12)}"
            "h1{font-size:1.6em;line-height:1.2;margin:.2em 0 .4em}h2{font-size:1.25em;margin-top:1.6em}h3{font-size:1.08em}"
            ".meta,.desc,small{font:13px/1.5 system-ui,sans-serif;color:#5a6670}.desc{font-size:15px;font-style:italic}"
            "img{max-width:100%;height:auto;border-radius:6px}.cover{margin:8px 0 12px}"
            "table{border-collapse:collapse;font-size:15px}td,th{border:1px solid #d8d0c4;padding:6px 8px}"
            "a{color:#1d5f7a}.top{font:13px system-ui,sans-serif;text-align:right}"
            ".note{background:#fff;border-left:4px solid #1d5f7a;padding:12px 18px;border-radius:6px}"
            "</style></head><body><main><h1 id=\"sommaire\">Relecture du site français swflimmobilier.com</h1>"
            + intro + "".join(toc) + "".join(arts) + "</main></body></html>")
    (BUILD / "preview.html").write_text(page, encoding="utf-8")


def main():
    if sys.argv[1:] == ["todo"]:
        return todo()
    if sys.argv[1:] == ["package"]:
        if main_check():
            return 1
        return package()
    return main_check()


def main_check():
    files = sorted(POSTS.glob("*.md"))
    seen, bad, words = {}, 0, 0
    for p in files:
        meta, body = read_post(p)
        errs = check(p, meta, body, seen)
        words += len(body.split())
        if errs:
            bad += 1
            print(f"{p.name}: " + "; ".join(errs))
    print(f"{len(files)} posts, {bad} with problems, {words} words")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
