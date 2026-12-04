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
    """The 38 English posts, in the order of swfl/blog.src.js (the French files are numbered the same way)."""
    src = (HERE.parent.parent / "swfl" / "blog.src.js").read_text(encoding="utf-8")
    return re.findall(r"\['([a-z0-9\-]+)', '", src)


def todo():
    done = {read_post(p)[0].get("src") for p in POSTS.glob("*.md")}
    left = [(i + 1, s) for i, s in enumerate(english_slugs()) if s not in done]
    for n, s in left:
        print(f"{n:02d} {s}")
    print(f"{len(left)} English posts left")


def main():
    if sys.argv[1:] == ["todo"]:
        return todo()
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
