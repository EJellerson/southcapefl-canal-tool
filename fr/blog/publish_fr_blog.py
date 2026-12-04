#!/usr/bin/env python3
"""Publish the French blog of swflimmobilier.com (50 posts) to its GHL blog, from posts.json.

posts.json comes from `python3 fr/blog/build_blog.py package` (fr/blog/build/posts.json in the repo). This script and
posts.json are copied side by side into Newton_ADS/Agentic_Desk_Solutions_LLC/Soline_Sells_SWFL/fr_blog_import/, so
the GHL token is read from Newton_ADS's own API_Configs and never leaves it. The script never prints the token.

Run it from Soline_Sells_SWFL with Newton_ADS's Python:

    python fr_blog_import/publish_fr_blog.py           # offline: what would be published, no network
    python fr_blog_import/publish_fr_blog.py --check   # read-only: blog, author, categories, slugs, images
    python fr_blog_import/publish_fr_blog.py --go      # copies the images into GHL, then publishes the posts
    python fr_blog_import/publish_fr_blog.py --update  # sends a new posts.json to the posts already published
    python fr_blog_import/publish_fr_blog.py --verify  # read-only: reads the French blog back

--go keeps its progress in publish_state.json next to this file, so a second run continues where the first stopped
and never publishes a post twice. A post whose request may have reached GHL without an answer stays "requested" in
that file, and the run stops until someone checks GHL by hand.

--update rewrites each published post with what posts.json says now (text, cover, author, category), copying any new
image into GHL first. It remembers what it sent in publish_state.json and skips the posts that have not changed, so it
can be run again after every round of corrections. It needs the token scope blogs/post-update.write.
"""
import hashlib
import json
import mimetypes
import sys
import time
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote, urlsplit

import requests

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from API_Configs import GHL_API_KEY, GHL_LOCATION_ID  # noqa: E402  (Newton_ADS config; the token stays there)

BASE = "https://services.leadconnectorhq.com"
DATA = json.loads((HERE / "posts.json").read_text(encoding="utf-8"))
STATE_FILE = HERE / "publish_state.json"
RESULTS = HERE / "publish_results.csv"


def headers(json_body=True):
    h = {"Authorization": f"Bearer {GHL_API_KEY}", "Version": "2021-07-28", "Accept": "application/json"}
    if json_body:
        h["Content-Type"] = "application/json"
    return h


def say(msg):
    print(msg, flush=True)


def fail(what, resp):
    text = (resp.text or "")[:300].replace("\n", " ")
    raise SystemExit(f"Stopped: {what} answered {resp.status_code}: {text}")


def get(path, what, **params):
    resp = requests.get(f"{BASE}{path}", headers=headers(), params={"locationId": GHL_LOCATION_ID, **params}, timeout=30)
    if resp.status_code != 200:
        fail(what, resp)
    return resp.json() if resp.text else {}


def norm(s):
    return unicodedata.normalize("NFC", str(s or "")).replace("’", "'").strip().lower()


def load_state():
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    return {"images": {}, "posts": {}}


def save_state(state):
    tmp = STATE_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(STATE_FILE)


def summary(state=None):
    posts = DATA["posts"]
    say(f"Blog {DATA['blogId']}, author {DATA['author']}, status {DATA['status']}: {len(posts)} posts, "
        f"{min(p['publishedAt'] for p in posts)[:10]} to {max(p['publishedAt'] for p in posts)[:10]}")
    for c in DATA["categories"]:
        say(f"  {sum(p['category'] == c for p in posts):2d}  {c}")
    imgs = sorted({u for p in posts for u in p["rehost"]})
    done = sum(u in (state or {}).get("images", {}) for u in imgs)
    say(f"{len(imgs)} images to copy into GHL's media library before the posts go up "
        f"(Soline's own images from GoDaddy, and the new covers), {done} of them copied already")
    return imgs


def setup():
    """Blog, author and category ids, read from GHL; stops if anything is missing."""
    blogs = get("/blogs/site/all", "reading the blogs", skip=0, limit=50).get("data") or []
    blog = next((b for b in blogs if str(b.get("_id") or b.get("id")) == DATA["blogId"]), None)
    if not blog:
        raise SystemExit(f"Stopped: blog {DATA['blogId']} is not in this sub-account")
    say(f"Blog: {blog.get('name')}")
    authors = get("/blogs/authors", "reading the authors", limit=50, offset=0).get("authors") or []
    author = next((a for a in authors if str(a.get("_id") or a.get("id")) == DATA["author"]), None)
    if not author:
        raise SystemExit(f"Stopped: author {DATA['author']} is not in this sub-account")
    say(f"Author: {author.get('name')} ({DATA['author']})")
    cats, offset = [], 0
    while True:  # GHL serves at most 50 per page
        page = get("/blogs/categories", "reading the categories", limit=50, offset=offset).get("categories") or []
        cats += page
        if len(page) < 50:
            break
        offset += len(page)
    by_label = {norm(c.get("label") or c.get("name")): str(c.get("_id") or c.get("id")) for c in cats}
    ids, missing = {}, []
    for c in DATA["categories"]:
        if norm(c) in by_label:
            ids[c] = by_label[norm(c)]
        else:
            missing.append(c)
    for c, i in ids.items():
        say(f"Category: {c} = {i}")
    if missing:
        raise SystemExit("Stopped: these categories are not in GHL yet (Sites > Blogs > Categories): " + "; ".join(missing))
    return ids


def slug_free(slug):
    resp = requests.post(f"{BASE}/blogs/posts/check-url-slug", headers=headers(), timeout=30,
                         json={"locationId": GHL_LOCATION_ID, "blogId": DATA["blogId"], "urlSlug": slug})
    if resp.status_code != 200:
        return None  # unknown: the endpoint answered something else
    data = resp.json() if resp.text else {}
    for k in ("available", "isAvailable"):
        if isinstance(data.get(k), bool):
            return data[k]
    if isinstance(data.get("exists"), bool):
        return not data["exists"]
    return None


def check():
    imgs = summary(load_state())
    ids = setup()
    taken, unknown = [], []
    for p in DATA["posts"]:
        free = slug_free(p["urlSlug"])
        if free is False:
            taken.append(p["urlSlug"])
        elif free is None:
            unknown.append(p["urlSlug"])
        time.sleep(0.2)
    say(f"Slugs: {len(DATA['posts']) - len(taken) - len(unknown)} free, {len(taken)} taken, {len(unknown)} not answered")
    for s in taken:
        say(f"  taken: {s}")
    bad = []
    for u in imgs:
        try:
            r = requests.get(u, timeout=30, stream=True)
            ok = r.status_code == 200 and r.headers.get("Content-Type", "").startswith("image/")
            r.close()
        except requests.RequestException:
            ok = False
        if not ok:
            bad.append(u)
    say(f"Images: {len(imgs) - len(bad)} of {len(imgs)} downloadable")
    for u in bad:
        say(f"  not downloadable: {u}")
    say("Ready for --go." if not taken and not bad else "Not ready: fix the lines above first.")
    return ids


def upload(url):
    r = requests.get(url, timeout=60)
    if r.status_code != 200 or not r.headers.get("Content-Type", "").startswith("image/"):
        raise SystemExit(f"Stopped: could not download {url} ({r.status_code})")
    ctype = r.headers["Content-Type"].split(";")[0]
    base = unquote(urlsplit(url).path.rstrip("/").rsplit("/", 1)[-1]).replace(" ", "-").replace("\u202f", "-")
    name = "fr-blog-" + "".join(ch for ch in base if ch.isalnum() or ch in "-_.")[:80]
    if "." not in name:
        name += mimetypes.guess_extension(ctype) or ".jpg"
    resp = requests.post(f"{BASE}/medias/upload-file", headers=headers(json_body=False),
                         files={"file": (name, r.content, ctype)}, timeout=120)
    if resp.status_code not in (200, 201):
        fail(f"uploading {name}", resp)
    new = (resp.json() if resp.text else {}).get("url")
    if not new:
        raise SystemExit(f"Stopped: GHL took {name} but returned no URL")
    return new


def rehost(urls, state):
    """Copy each image not yet in GHL's media library, and remember where it went."""
    for u in urls:
        if u in state["images"]:
            continue
        state["images"][u] = upload(u)
        save_state(state)
        say(f"image: {u.rsplit('/', 1)[-1]} -> {state['images'][u]}")


def payload_for(p, ids, state):
    """The post as GHL gets it, with every outside image swapped for its copy in GHL."""
    html, image = p["rawHTML"], p["imageUrl"]
    for old, new in state["images"].items():
        html = html.replace(old, new)
        if image == old:
            image = new
    if any(u in html or u == image for u in p["rehost"]):
        raise SystemExit(f"Stopped: post {p['n']} still points at an image outside GHL")
    return {
        "locationId": GHL_LOCATION_ID, "blogId": DATA["blogId"], "title": p["title"],
        "description": p["description"], "urlSlug": p["urlSlug"], "canonicalLink": p["canonicalLink"],
        "rawHTML": html, "status": DATA["status"], "publishedAt": p["publishedAt"], "author": DATA["author"],
        "categories": [ids[p["category"]]], "type": DATA["type"], "imageUrl": image, "imageAltText": p["imageAltText"],
    }


def digest(payload):
    return hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:16]


def stop_if_pending(state):
    pending = [s for s, v in state["posts"].items() if v.get("status") == "requested"]
    if pending:
        raise SystemExit("Stopped: these posts were requested without an answer from GHL. Check the French blog in GHL, "
                         "then set each one to \"created\" (with its id) or delete it from publish_state.json: "
                         + ", ".join(pending))


def go():
    state = load_state()
    imgs = summary(state)
    ids = setup()
    stop_if_pending(state)
    rehost(imgs, state)
    for p in sorted(DATA["posts"], key=lambda x: (x["publishedAt"], x["n"])):
        slug = p["urlSlug"]
        if state["posts"].get(slug, {}).get("status") == "created":
            continue
        if slug_free(slug) is False:
            raise SystemExit(f"Stopped: /post/{slug} already exists in the French blog. Check GHL, then record it in "
                             "publish_state.json or remove it, and run again.")
        payload = payload_for(p, ids, state)
        state["posts"][slug] = {"n": p["n"], "status": "requested", "at": datetime.now(timezone.utc).isoformat()}
        save_state(state)
        try:
            resp = requests.post(f"{BASE}/blogs/posts", headers=headers(), json=payload, timeout=60)
        except requests.RequestException as e:
            raise SystemExit(f"Stopped on post {p['n']} ({slug}): no answer from GHL ({type(e).__name__}). "
                             "It may or may not exist now: check GHL before running again.")
        if resp.status_code not in (200, 201):
            del state["posts"][slug]
            save_state(state)
            fail(f"publishing post {p['n']} ({slug})", resp)
        body = resp.json() if resp.text else {}
        post = body.get("data") or body.get("blogPost") or body.get("post") or body
        state["posts"][slug] = {"n": p["n"], "status": "created", "id": str(post.get("_id") or post.get("id") or ""),
                                "sent": digest(payload)}
        save_state(state)
        say(f"published {p['n']}: /post/{slug}")
        time.sleep(1)
    verify(state)


def update():
    state = load_state()
    summary(state)
    ids = setup()
    stop_if_pending(state)
    live = live_posts()
    missing = [p["urlSlug"] for p in DATA["posts"] if p["urlSlug"] not in live]
    if missing:
        raise SystemExit("Stopped: these posts are not in the French blog yet, run --go first: " + ", ".join(missing))
    sent = same = 0
    for p in sorted(DATA["posts"], key=lambda x: x["n"]):
        slug = p["urlSlug"]
        post_id = str(live[slug].get("_id") or live[slug].get("id") or "")
        if not post_id:
            raise SystemExit(f"Stopped: GHL listed /post/{slug} without an id")
        rehost(p["rehost"], state)
        payload = payload_for(p, ids, state)
        rec = state["posts"].setdefault(slug, {"n": p["n"], "status": "created"})
        rec["id"] = post_id
        if rec.get("sent") == digest(payload):
            same += 1
            continue
        try:
            resp = requests.put(f"{BASE}/blogs/posts/{post_id}", headers=headers(), json=payload, timeout=60)
        except requests.RequestException as e:
            raise SystemExit(f"Stopped on post {p['n']} ({slug}): no answer from GHL ({type(e).__name__}). "
                             "Run --update again: it sends this post again, which is safe.")
        if resp.status_code in (401, 403):
            text = (resp.text or "")[:200].replace("\n", " ")
            raise SystemExit(f"Stopped: GHL refused to update post {p['n']} ({resp.status_code}: {text}). The token "
                             "probably lacks the scope blogs/post-update.write (Edit Blog Posts): add it to the token "
                             "in GHL, then run --update again. Nothing was changed except images copied into GHL.")
        if resp.status_code not in (200, 201):
            save_state(state)
            fail(f"updating post {p['n']} ({slug})", resp)
        rec["sent"] = digest(payload)
        save_state(state)
        sent += 1
        say(f"updated {p['n']}: /post/{slug}")
        time.sleep(1)
    say(f"Updated {sent} post{'' if sent == 1 else 's'}; {same} already up to date.")
    verify(state)


def live_posts():
    """Every published post of the French blog, by slug."""
    rows, offset = [], 0
    while True:
        page = get("/blogs/posts/all", "reading the French blog back", blogId=DATA["blogId"], status=DATA["status"],
                   limit=50, offset=offset)
        page = page.get("blogs") or page.get("blogPosts") or page.get("data") or []
        rows += page
        if len(page) < 50:
            break
        offset += len(page)
    return {r.get("urlSlug"): r for r in rows}


def verify(state):
    """Read the French blog back and list what GHL holds, slug by slug."""
    live = live_posts()
    lines, missing, wrong_author, wrong_cover = ["n,slug,id,status,category_ok,author_ok,cover_ok"], [], [], []
    for p in DATA["posts"]:
        r = live.get(p["urlSlug"])
        if not r:
            missing.append(p["urlSlug"])
            lines.append(f"{p['n']},{p['urlSlug']},,missing,,,")
            continue
        author_ok = str(r.get("author") or "") == DATA["author"] if "author" in r else ""
        cover_ok = str(r.get("imageUrl") or "") == state["images"].get(p["imageUrl"], p["imageUrl"])
        if author_ok is False:
            wrong_author.append(p["n"])
        if not cover_ok:
            wrong_cover.append(p["n"])
        lines.append(f"{p['n']},{p['urlSlug']},{r.get('_id') or r.get('id')},{r.get('status')},"
                     f"{bool(r.get('categories'))},{author_ok},{cover_ok}")
    RESULTS.write_text("\n".join(lines) + "\n", encoding="utf-8")
    say(f"Read back: {len(DATA['posts']) - len(missing)} of {len(DATA['posts'])} posts in the French blog "
        f"(details in {RESULTS.name})")
    for s in missing:
        say(f"  missing: {s}")
    if wrong_author:
        say(f"  another author on posts {', '.join(wrong_author)} (run --update)")
    if wrong_cover:
        say(f"  another cover on posts {', '.join(wrong_cover)} (run --update)")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["--check"]:
        check()
    elif args == ["--go"]:
        go()
    elif args == ["--update"]:
        update()
    elif args == ["--verify"]:
        verify(load_state())
    elif not args:
        summary(load_state())
        say("Offline summary only. --check reads GHL without changing anything; --go publishes; --update rewrites "
            "the published posts with this posts.json.")
    else:
        raise SystemExit(__doc__)
