#!/usr/bin/env python3
"""Moves Soline's regional posts from the southcapeflorida.com blog to the solinesellsswfl.com blog, then publishes the
new English posts, through GHL's API. Built Dec 15, 2026.

It runs on Eric's Mac from a private folder (swfl_blog_import/) next to API_Configs.py and soline_blog_sites.py: the
token stays in API_Configs, the blog ids come from the blog agent's own soline_blog_sites.py, and the script never
prints the token. Next to it: import_plan.json (from `python3 swfl/blog/build_blog.py package` in the repo).

    python swfl_blog_import/swfl_blog_import.py                     # offline: the plan
    python swfl_blog_import/swfl_blog_import.py --check             # read-only: backs up the posts, checks slugs,
                                                                    # redirect access and the new posts' covers
    python swfl_blog_import/swfl_blog_import.py --go --only <slug>  # moves that one post (the pilot)
    python swfl_blog_import/swfl_blog_import.py --go                # moves the rest, then publishes the new posts
    python swfl_blog_import/swfl_blog_import.py --copies            # the moved posts back on southcapeflorida.com,
                                                                    # marked as copies of the solinesellsswfl.com ones
    python swfl_blog_import/swfl_blog_import.py --verify            # read-only: both blogs and every address, live

GHL keeps a post's slug unique across the sub-account: a new post whose slug another post holds gets a number added
(seen Dec 15: ...-sellers-in-3537). So a move frees the address before the new post takes it, post by post:
  1. deletes the redirect solinesellsswfl.com/post/<slug> -> southcapeflorida.com (the first change: if GHL refuses
     it, nothing has changed);
  2. sets the southcapeflorida.com copy to draft under the spare slug moved-<its id>, freeing the address. The copy is
     kept, not deleted, and read back to confirm;
  3. publishes the post in the solinesellsswfl.com blog at the same address, with the same text, title, cover, date,
     author and tags, the canonical https://solinesellsswfl.com/post/<slug> and that blog's category;
  4. adds the redirect southcapeflorida.com/post/<slug> -> https://solinesellsswfl.com/post/<slug>;
  5. checks both addresses live.
Both addresses are down for the few seconds between steps 1 and 4. If step 2 or 3 doesn't take, the script puts
everything back as it was (copy published at its address, old redirect restored) and stops.

--copies (added Dec 15, once the move left southcapeflorida.com with 5 posts) publishes 34 of those drafts again on
southcapeflorida.com, each at a new address from the plan's cape_copies and with the solinesellsswfl.com post as its
canonical, so search engines count the solinesellsswfl.com post and readers find a full blog on both sites. The old
southcapeflorida.com addresses keep redirecting to solinesellsswfl.com.

Progress is kept in import_state.json, so a second run continues where the first stopped and never creates a post
twice. A request that may have reached GHL without an answer stays "requested" there, and the run stops until
someone checks GHL by hand.
"""
import json
import mimetypes
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from API_Configs import GHL_API_KEY, GHL_LOCATION_ID  # noqa: E402  (private config; the token stays there)
from soline_blog_sites import SOUTH_CAPE, SWFL  # noqa: E402  (the blogs' ids, from the blog agent's config)

BASE = "https://services.leadconnectorhq.com"
PLAN = json.loads((HERE / "import_plan.json").read_text(encoding="utf-8"))
STATE_FILE = HERE / "import_state.json"
BACKUP_FILE = HERE / "cape_posts_backup.json"
REDIRECTS_FILE = HERE / "redirects_backup.json"
RESULTS = HERE / "import_results.csv"
LOG = HERE / "import_log.txt"  # everything the script says, so Claude can read a run without a paste
CAPE, SW = SOUTH_CAPE.domain, SWFL.domain
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/131.0 Safari/537.36"}
assert (CAPE, SW) == ("southcapeflorida.com", "solinesellsswfl.com"), "soline_blog_sites.py has other domains"


class NoAccess(Exception):
    pass


def say(msg):
    print(msg, flush=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(msg + "\n")


def headers(version="2021-07-28", json_body=True):
    h = {"Authorization": f"Bearer {GHL_API_KEY}", "Version": version, "Accept": "application/json"}
    if json_body:
        h["Content-Type"] = "application/json"
    return h


def fail(what, resp):
    text = (resp.text or "")[:300].replace("\n", " ")
    raise SystemExit(f"Stopped: {what} answered {resp.status_code}: {text}")


def call(method, path, what, version="2021-07-28", ok=(200, 201), params=None, body=None, soft=False):
    params = {"locationId": GHL_LOCATION_ID, **(params or {})}
    for attempt in range(3):
        try:
            resp = requests.request(method, f"{BASE}{path}", headers=headers(version), params=params, json=body,
                                    timeout=60)
        except requests.RequestException as e:
            if method == "GET" and attempt < 2:
                time.sleep(3)
                continue
            raise SystemExit(f"Stopped: {what}: no answer from GHL ({type(e).__name__})")
        if resp.status_code == 429 and attempt < 2:
            time.sleep(10)
            continue
        break
    if resp.status_code in (401, 403) and soft:
        raise NoAccess(f"{resp.status_code}: {(resp.text or '')[:200]}")
    if resp.status_code not in ok:
        fail(what, resp)
    return resp.json() if resp.text else {}


# ---------- reading GHL ----------

def blog_posts(blog_id, status):
    rows, offset = [], 0
    while True:
        page = call("GET", "/blogs/posts/all", "reading a blog's posts",
                    params={"blogId": blog_id, "status": status, "limit": 50, "offset": offset})
        page = page.get("blogs") or page.get("blogPosts") or page.get("data") or []
        rows += page
        if len(page) < 50:
            break
        offset += len(page)
    return rows


def by_slug(rows):
    return {r.get("urlSlug"): r for r in rows if r.get("urlSlug")}


def ref_id(value):
    """GHL gives a post's author and categories as plain ids from some endpoints and as objects from others."""
    if isinstance(value, dict):
        value = value.get("_id") or value.get("id")
    return str(value) if value else None


def tag_list(tags):
    """Tags as the plain strings the create and update endpoints take, whichever shape GHL returned them in."""
    out = []
    for t in tags or []:
        if isinstance(t, dict):
            t = t.get("name") or t.get("label") or t.get("tag") or t.get("title")
        if isinstance(t, str) and t.strip():
            out.append(t.strip())
    return out


def post_by_id(post_id, missing_ok=False):
    """A post with its text. GHL's single-post read finds published posts only: for a draft it answers 404
    ("Blog not found for id", seen Dec 15)."""
    body = call("GET", f"/blogs/posts/post/{post_id}", "reading a post", version="2023-02-21",
                ok=(200, 201, 404) if missing_ok else (200, 201))
    post = body.get("blogPost") or body.get("data") or body
    if not isinstance(post, dict) or not post.get("rawHTML"):
        if missing_ok:
            return None
        raise SystemExit(f"Stopped: GHL returned post {post_id} without its text")
    return post


def find_post(blog_id, post_id):
    """A post's current status and slug, from its blog's post lists, which show drafts too. {} if GHL lists it
    under neither status (or won't list a status)."""
    for status in ("PUBLISHED", "DRAFT"):
        offset = 0
        while True:
            page = call("GET", "/blogs/posts/all", "reading a blog's posts", ok=(200, 201, 400, 404, 422),
                        params={"blogId": blog_id, "status": status, "limit": 50, "offset": offset})
            rows = page.get("blogs") or page.get("blogPosts") or page.get("data") or []
            if not isinstance(rows, list):
                break
            for r in rows:
                if str(r.get("_id") or r.get("id")) == str(post_id):
                    return dict(r, status=r.get("status") or status)
            if len(rows) < 50:
                break
            offset += len(rows)
    return {}


def category_id(label):
    cats, offset = [], 0
    while True:
        page = call("GET", "/blogs/categories", "reading the categories", params={"limit": 50, "offset": offset})
        page = page.get("categories") or []
        cats += page
        if len(page) < 50:
            break
        offset += len(page)
    for c in cats:
        if (c.get("label") or c.get("name") or "").strip().lower() == label.strip().lower():
            return str(c.get("_id") or c.get("id"))
    raise SystemExit(f"Stopped: no category {label!r} in GHL")


SLUG_NOTE = []


def slug_free_in_blog(blog_id, slug):
    try:
        data = call("POST", "/blogs/posts/check-url-slug", "checking a slug", soft=True,
                    body={"locationId": GHL_LOCATION_ID, "blogId": blog_id, "urlSlug": slug})
    except (NoAccess, SystemExit) as e:
        if not SLUG_NOTE:
            SLUG_NOTE.append(str(e)[:240])
        return None
    for k in ("available", "isAvailable"):
        if isinstance(data.get(k), bool):
            return data[k]
    if isinstance(data.get("exists"), bool):
        return not data["exists"]
    if not SLUG_NOTE:
        SLUG_NOTE.append(f"answer with keys {sorted(data)}")
    return None


def slug_used_in_location(slug):
    try:
        data = call("GET", "/blogs/posts/url-slug-exists", "checking a slug", soft=True, params={"urlSlug": slug})
    except (NoAccess, SystemExit):
        return None
    return data.get("exists") if isinstance(data.get("exists"), bool) else None


# ---------- redirects ----------

def all_redirects():
    """Every URL redirect in the sub-account, read 20 at a time (GHL's limit). Stops on an answer it doesn't
    recognize: a list misread as empty would leave the old redirects in place and send moved posts in a loop."""
    rows, offset, total = [], 0, None
    for _ in range(100):
        page = call("GET", "/funnels/lookup/redirect/list", "reading the URL redirects", soft=True,
                    params={"limit": 20, "offset": offset})
        data = page.get("data")
        if isinstance(data, dict) and isinstance(data.get("data"), list):
            chunk, total = data["data"], data.get("count", total)
        elif isinstance(data, list):
            chunk, total = data, page.get("count", page.get("total", total))
        else:
            inner = f" / data: {sorted(data)}" if isinstance(data, dict) else ""
            raise SystemExit(f"Stopped: GHL listed the URL redirects in a shape this script doesn't know "
                             f"(keys: {sorted(page)}{inner})")
        if chunk and not all(isinstance(r, dict) and r.get("domain") and r.get("path") for r in chunk):
            raise SystemExit(f"Stopped: a URL redirect came back without a domain or path (fields: {sorted(chunk[0])})")
        rows += chunk
        offset += len(chunk)
        if len(chunk) < 20 or (isinstance(total, int) and offset >= total):
            break
    else:
        raise SystemExit("Stopped: more than 2,000 URL redirects listed; check the list in GHL")
    if isinstance(total, int) and total != len(rows):
        raise SystemExit(f"Stopped: GHL says there are {total} URL redirects but listed {len(rows)}")
    return rows


def bare(domain):
    return (domain or "").lower().removeprefix("https://").removeprefix("http://").strip("/").removeprefix("www.")


def norm_path(path):
    return "/" + (path or "").split("?")[0].strip("/").lower()


def stored_domain(rows, domain):
    """The domain spelled the way GHL stores this site's own page redirects, for new ones. The catch-all rows
    (path *, such as www.southcapeflorida.com -> southcapeflorida.com) don't count: they name the www host."""
    for r in rows or []:
        if bare(r.get("domain")) == domain and (r.get("path") or "").strip() not in ("*", "/*") and r.get("action") != "all":
            return r["domain"]
    return domain


def redirect_for(rows, domain, path):
    for r in rows:
        if bare(r.get("domain")) == domain and norm_path(r.get("path") or r.get("pathLowercase")) == norm_path(path):
            return r
    return None


def delete_redirect(rid):
    call("DELETE", f"/funnels/lookup/redirect/{rid}", "deleting a URL redirect", soft=True)


def create_redirect(domain, path, target, rows=None):
    body = call("POST", "/funnels/lookup/redirect", "adding a URL redirect", soft=True,
                body={"locationId": GHL_LOCATION_ID, "domain": stored_domain(rows, domain), "path": path,
                      "target": target, "action": "url"})
    data = body.get("data") or body
    return str(data.get("id") or data.get("_id") or ""), data.get("type")


# ---------- live checks ----------

CANON = re.compile(r'<link[^>]*rel="canonical"[^>]*>', re.I)


def live(url):
    try:
        r = requests.get(url, headers=UA, timeout=30, allow_redirects=False)
    except requests.RequestException as e:
        return None, "", f"no answer ({type(e).__name__})"
    canon = ""
    if r.status_code == 200:
        tag = CANON.search(r.text or "")
        m = re.search(r'href="([^"]+)"', tag.group(0)) if tag else None
        canon = m.group(1) if m else ""
    return r.status_code, r.headers.get("Location", ""), canon


REDIRECT_CODES = (301, 302, 307, 308)


def moved_ok(slug, tries=8, wait=10):
    """The new address shows the post with its own canonical, and the old one sends visitors there."""
    new, old = f"https://{SW}/post/{slug}", f"https://{CAPE}/post/{slug}"
    for i in range(tries):
        s1, _, canon = live(new)
        s2, loc, _ = live(old)
        good_new = s1 == 200 and canon.rstrip("/") == new
        good_old = s2 in REDIRECT_CODES and loc.rstrip("/") == new
        if good_new and good_old:
            kind = "" if s2 in (301, 308) else " (a temporary redirect: GHL chose it, not this script)"
            return True, f"{SW} 200, canonical ok; {CAPE} {s2} -> {SW}{kind}"
        if i < tries - 1:
            time.sleep(wait)
    return False, f"{SW}: {s1} canonical {canon or '-'}; {CAPE}: {s2} -> {loc or '-'}"


# ---------- state ----------

def load_state():
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    return {"moves": {}, "new": {}, "images": {}}


def save_state(state):
    tmp = STATE_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(STATE_FILE)


def stop_if_pending(state):
    pending = [s for part in ("moves", "new") for s, v in state[part].items() if v.get("pending")]
    if pending:
        raise SystemExit("Stopped: GHL never answered these requests: " + ", ".join(pending) + ". Check the "
                         "solinesellsswfl.com blog in GHL; then record the post id under that slug in "
                         "import_state.json (or delete the entry if the post isn't there) and run again.")


def backup(posts):
    old = json.loads(BACKUP_FILE.read_text(encoding="utf-8")) if BACKUP_FILE.exists() else {}
    old.update(posts)
    BACKUP_FILE.write_text(json.dumps(old, ensure_ascii=False, indent=1), encoding="utf-8")


# ---------- the offline summary ----------

def summary(state=None):
    state = state or load_state()
    moves, new = PLAN["moves"], PLAN.get("new_posts", [])
    done = sum(state["moves"].get(s, {}).get("done", False) for s in moves)
    say(f"Moves from {CAPE} to {SW}: {len(moves)} posts, {done} done. Staying on {CAPE}: {len(PLAN['keep'])}.")
    say(f"New English posts for {SW}: {len(new)}, "
        f"{sum(bool(state['new'].get(p['urlSlug'], {}).get('id')) for p in new)} published.")
    for p in new:
        say(f"  /post/{p['urlSlug']}  {p['title']}")


# ---------- --check ----------

def check():
    blogs = call("GET", "/blogs/site/all", "reading the blogs", params={"skip": 0, "limit": 50}).get("data") or []
    names = {str(b.get("_id") or b.get("id")): b.get("name") for b in blogs}
    for site in (SOUTH_CAPE, SWFL):
        if site.blog_id not in names:
            raise SystemExit(f"Stopped: the {site.domain} blog ({site.blog_id}) is not in this sub-account")
        say(f"Blog for {site.domain}: {names[site.blog_id]}")
    cat = category_id(PLAN["category"])
    say(f"Category for {SW}: {PLAN['category']}")

    cape = by_slug(blog_posts(SOUTH_CAPE.blog_id, "PUBLISHED"))
    missing = [s for s in PLAN["moves"] + PLAN["keep"] if s not in cape]
    extra = [s for s in cape if s not in PLAN["moves"] + PLAN["keep"]]
    say(f"{CAPE} blog: {len(cape)} published posts; {len(PLAN['moves'])} to move, {len(PLAN['keep'])} to keep")
    for s in missing:
        say(f"  not published there (already moved, or renamed): {s}")
    for s in extra:
        say(f"  in that blog but not in the plan (stays where it is): {s}")

    out, authors, author_names, words = {}, {}, {}, 0
    for s in PLAN["moves"]:
        if s not in cape:
            continue
        p = post_by_id(cape[s].get("_id") or cape[s].get("id"))
        out[s] = p
        a = ref_id(p.get("author"))
        authors[a] = authors.get(a, 0) + 1
        if isinstance(p.get("author"), dict) and p["author"].get("name"):
            author_names[a] = p["author"]["name"]
        words += len(re.sub(r"<[^>]+>", " ", p["rawHTML"]).split())
        time.sleep(0.2)
    backup(out)
    say(f"Backed up {len(out)} posts with their full text to {BACKUP_FILE.name} ({words} words); authors: "
        + ", ".join(f"{author_names.get(a, 'no name given')} ({a}) x{n}" for a, n in authors.items()))
    if None in authors:
        say(f"  {authors[None]} of them have no author; the moved copies will show the blog's default author")

    swfl = by_slug(blog_posts(SWFL.blog_id, "PUBLISHED"))
    say(f"{SW} blog: {len(swfl)} published posts")
    clash, unsure, loc_used = [], [], 0
    for s in PLAN["moves"] + [p["urlSlug"] for p in PLAN.get("new_posts", [])]:
        if s in swfl:
            clash.append(s)
            continue
        free = slug_free_in_blog(SWFL.blog_id, s)
        if free is False:
            clash.append(s)
        elif free is None:
            unsure.append(s)
        if slug_used_in_location(s):
            loc_used += 1
        time.sleep(0.2)
    say(f"Slugs: {len(clash)} already taken in the {SW} blog, {len(unsure)} unknown; "
        f"{loc_used} in use somewhere in the sub-account (the {CAPE} copies)")
    for s in clash:
        say(f"  taken: {s}")
    if unsure and SLUG_NOTE:
        say(f"  the per-blog check gave no yes or no ({SLUG_NOTE[0]}); Newton_ADS treats that as free too")

    try:
        rows = all_redirects()
    except NoAccess as e:
        say(f"Redirect API: no access ({e}). The redirects will be changed by hand in GHL.")
        rows = None
    if rows is not None:
        REDIRECTS_FILE.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
        doms = {}
        for r in rows:
            doms[r.get("domain")] = doms.get(r.get("domain"), 0) + 1
        say("Redirects by domain: " + ", ".join(f"{d} x{n}" for d, n in sorted(doms.items(), key=lambda x: -x[1])))
        ex = next((r for r in rows if bare(r.get("domain")) == SW and "/post/" in norm_path(r.get("path"))), None)
        if ex:
            say(f"  one as GHL stores it: domain {ex.get('domain')!r}, path {ex.get('path')!r}, "
                f"target {ex.get('target')!r}, action {ex.get('action')!r}, type {ex.get('type')!r}")
        have_sw = [s for s in PLAN["moves"] if redirect_for(rows, SW, f"/post/{s}")]
        have_cape = [s for s in PLAN["moves"] if redirect_for(rows, CAPE, f"/post/{s}")]
        types = {(redirect_for(rows, SW, f"/post/{s}") or {}).get("type") for s in have_sw}
        say(f"Redirect API: works. {len(rows)} redirects backed up to {REDIRECTS_FILE.name}. "
            f"{len(have_sw)} of the moves have a {SW} -> {CAPE} redirect (type {', '.join(map(str, types))}); "
            f"{len(have_cape)} already have a {CAPE} -> {SW} one.")
        blocked = [p["urlSlug"] for p in PLAN.get("new_posts", []) if redirect_for(rows, SW, f"/post/{p['urlSlug']}")]
        say(f"New posts whose {SW} address already redirects somewhere (would hide the post): {len(blocked)}")
        for s in blocked:
            say(f"  delete the redirect {SW}/post/{s} before --go")

    for p in PLAN.get("new_posts", []):
        for u in p["rehost"]:
            r = requests.get(u, timeout=30, headers=UA)
            ok = r.status_code == 200 and r.headers.get("Content-Type", "").startswith("image/")
            say(f"  cover {'ok' if ok else 'MISSING'}: {u.rsplit('/', 1)[-1]}")
    say("Nothing was changed. If the above looks right: --go --only " + PLAN["moves"][0])
    return cat


# ---------- --go ----------

def move_payload(src, cat, slug):
    payload = {
        "locationId": GHL_LOCATION_ID, "blogId": SWFL.blog_id, "title": src.get("title"),
        "description": src.get("description") or "", "urlSlug": slug,
        "canonicalLink": f"https://{SW}/post/{slug}", "rawHTML": src["rawHTML"], "status": "PUBLISHED",
        "publishedAt": src.get("publishedAt"), "categories": [cat], "type": "manual",
        "imageUrl": src.get("imageUrl") or "", "imageAltText": src.get("imageAltText") or "",
    }
    if ref_id(src.get("author")):
        payload["author"] = ref_id(src.get("author"))
    if tag_list(src.get("tags")):
        payload["tags"] = tag_list(src.get("tags"))
    return payload


def draft_payload(src, slug=None):
    """The southcapeflorida.com copy as it is, set to draft (under another slug if one is given)."""
    keep = ("title", "description", "urlSlug", "canonicalLink", "rawHTML", "publishedAt", "imageUrl", "imageAltText")
    body = {k: src[k] for k in keep if src.get(k) not in (None, "")}
    if ref_id(src.get("author")):
        body["author"] = ref_id(src.get("author"))
    cats = [c for c in (ref_id(c) for c in src.get("categories") or []) if c]
    if cats:
        body["categories"] = cats
    if tag_list(src.get("tags")):
        body["tags"] = tag_list(src.get("tags"))
    body.update({"locationId": GHL_LOCATION_ID, "blogId": SOUTH_CAPE.blog_id, "status": "DRAFT"})
    if slug:
        body["urlSlug"] = slug
    return body


def create_post(payload, state, part, key):
    """Creates a post and records it in the state file; returns its id and the slug GHL gave it."""
    state[part].setdefault(key, {})["pending"] = datetime.now(timezone.utc).isoformat()
    save_state(state)
    try:
        resp = requests.post(f"{BASE}/blogs/posts", headers=headers(), json=payload, timeout=60)
    except requests.RequestException as e:
        raise SystemExit(f"Stopped on {key}: no answer from GHL ({type(e).__name__}). The post may or may not exist "
                         f"now: check the {SW} blog in GHL before running again.")
    state[part][key].pop("pending", None)
    save_state(state)
    if resp.status_code not in (200, 201):
        fail(f"creating /post/{key}", resp)
    body = resp.json() if resp.text else {}
    post = body.get("data") or body.get("blogPost") or body.get("post") or body
    new_id = str(post.get("_id") or post.get("id") or "")
    got = post.get("urlSlug") or key
    if not new_id:
        raise SystemExit(f"Stopped: GHL created /post/{key} but returned no id. Find it in the {SW} blog and tell Claude.")
    state[part][key].update({"id": new_id, "slug": got})
    save_state(state)
    return new_id, got


def put_post(post_id, body, what):
    """Updates a post, then reads back its status and slug: GHL can accept an update without applying all of it."""
    call("PUT", f"/blogs/posts/{post_id}", what, body=body)
    return find_post(body["blogId"], post_id)


def status_of(post):
    return (post.get("status") or "").upper()


def source(slug, st):
    """The southcapeflorida.com post as it was: read fresh while that copy is untouched, else from the backup."""
    if not st.get("drafted"):
        src = post_by_id(st["cape_id"], missing_ok=True)  # None once it's a draft
        if src and src.get("urlSlug") == slug and status_of(src) == "PUBLISHED":
            backup({slug: src})
            return src
    return json.loads(BACKUP_FILE.read_text(encoding="utf-8"))[slug]


def put_back(slug, st, src, rows, state, why):
    """Undoes steps 1 and 2 for a post whose move can't finish, then stops: the copy is published again at its
    address and the old redirect is back, as before the run."""
    notes = []
    if st.get("drafted"):
        body = draft_payload(src)
        body["status"] = "PUBLISHED"
        back = put_post(st["cape_id"], body, f"publishing the {CAPE} copy of /post/{slug} again")
        if status_of(back) == "PUBLISHED" and back.get("urlSlug") == slug:
            st.update({"drafted": False, "cape_slug_now": None})
            notes.append(f"the {CAPE} copy is published again at its address")
        else:
            if status_of(back) == "PUBLISHED":
                put_post(st["cape_id"], draft_payload(src, st.get("cape_slug_now") or f"moved-{st['cape_id'].lower()}"),
                         f"setting the {CAPE} copy of /post/{slug} back to draft")
            notes.append(f"the {CAPE} copy could NOT be put back at its address (GHL gave it /post/{back.get('urlSlug')}), "
                         f"so it stays a draft: publish it again at /post/{slug} in GHL")
    if st.get("sw_redirect_gone"):
        create_redirect(SW, f"/post/{slug}", f"https://{CAPE}/post/{slug}", rows)
        st["sw_redirect_gone"] = False
        notes.append(f"the redirect {SW}/post/... -> {CAPE} is back")
    save_state(state)
    raise SystemExit(f"Stopped on /post/{slug}: {why}. Put back as it was: {'; '.join(notes) or 'nothing had changed'}. "
                     "Tell Claude.")


def move(slug, cape_ids, cat, rows, state):
    st = state["moves"].setdefault(slug, {})
    if st.get("done"):
        return "already moved"
    if not st.get("cape_id"):
        if slug not in cape_ids:
            raise SystemExit(f"Stopped: /post/{slug} is not a published post of the {CAPE} blog")
        st["cape_id"] = cape_ids[slug]
        save_state(state)
    src = source(slug, st)

    # 1. the old redirect goes first: the first change, so a refusal here changes nothing
    if not st.get("sw_redirect_gone"):
        r = redirect_for(rows, SW, f"/post/{slug}")
        if r:
            try:
                delete_redirect(r.get("id") or r.get("_id"))
            except NoAccess as e:
                raise SystemExit(f"Stopped: GHL refused to delete a URL redirect ({e}). Nothing was changed. The "
                                 "token needs the funnels/redirect.write scope.")
            rows.remove(r)
            say(f"  1. deleted the redirect {SW}/post/... -> {CAPE}")
        st["sw_redirect_gone"] = True
        save_state(state)

    # 2. free the address: the copy goes to draft under a spare slug, kept for an undo
    if not st.get("drafted"):
        spare = f"moved-{st['cape_id'].lower()}"
        back = put_post(st["cape_id"], draft_payload(src, spare), f"setting the {CAPE} copy of /post/{slug} to draft")
        if back:
            freed = status_of(back) == "DRAFT" and back.get("urlSlug") == spare
            seen = f"read back: {status_of(back)} at /post/{back.get('urlSlug')}"
        else:
            # not in the blog's lists: no longer published, and GHL counts the address as free
            freed = post_by_id(st["cape_id"], missing_ok=True) is None and slug_used_in_location(slug) is False
            seen = "the address reads as free" if freed else "the copy reads as unchanged"
        if not freed:
            put_back(slug, st, src, rows, state, f"GHL didn't apply the draft ({seen})")
        st.update({"drafted": True, "cape_slug_now": spare})
        save_state(state)
        say(f"  2. set the {CAPE} copy to draft as /post/{spare}, freeing the address ({seen})")

    # 3. the post at the same address on solinesellsswfl.com
    if not st.get("id") or st.get("slug") != slug or not st.get("published"):
        payload = move_payload(src, cat, slug)
        if not st.get("id"):
            new_id, got = create_post(payload, state, "moves", slug)
            published, what = True, f"published it in the {SW} blog"
        else:
            # made before the address was free (GHL numbered its slug): it takes the planned slug now
            payload.pop("type", None)
            old = st.get("slug")
            back = put_post(st["id"], payload, f"giving the {SW} copy of /post/{slug} its address")
            got, published = back.get("urlSlug"), status_of(back) == "PUBLISHED"
            st["slug"] = got
            what = f"gave the {SW} copy its address (it was /post/{old})"
        for attempt in range(3):
            if got == slug and published:
                break
            time.sleep(5)  # GHL may still count the freed address as taken for a moment
            retry = move_payload(src, cat, slug)
            retry.pop("type", None)
            back = put_post(st["id"], retry, f"giving the {SW} copy of /post/{slug} its address")
            got, published = back.get("urlSlug"), status_of(back) == "PUBLISHED"
            st["slug"] = got
            save_state(state)
            if got == slug and published:
                what += f" (address taken on try {attempt + 2})"
        if got != slug or not published:
            draft = move_payload(src, cat, got or slug)
            draft.pop("type", None)
            draft["status"] = "DRAFT"
            now = status_of(put_post(st["id"], draft, f"setting the {SW} copy of /post/{slug} to draft"))
            put_back(slug, st, src, rows, state, f"GHL put the new post at /post/{got} instead, so it was set to draft "
                                                 f"(read back: {now}{'' if now == 'DRAFT' else ': set it to draft in GHL'})")
        st["published"] = True
        save_state(state)
        say(f"  3. {what}")

    # 4. the old address sends visitors to the new one
    if not st.get("cape_redirect"):
        r = redirect_for(rows, CAPE, f"/post/{slug}")
        if r:
            st["cape_redirect"] = str(r.get("id") or r.get("_id"))
        else:
            try:
                rid, kind = create_redirect(CAPE, f"/post/{slug}", f"https://{SW}/post/{slug}", rows)
            except NoAccess as e:
                raise SystemExit(f"Stopped: GHL refused to add a URL redirect ({e}). The post is live at "
                                 f"https://{SW}/post/{slug}; add the redirect {CAPE}/post/{slug} -> that address by "
                                 "hand in GHL (Settings > Domains & URL Redirects), then tell Claude.")
            st.update({"cape_redirect": rid, "cape_redirect_type": kind})
            say(f"  4. added the redirect {CAPE}/post/... -> {SW}")
        save_state(state)

    # 5. both addresses, live
    ok, how = moved_ok(slug)
    st.update({"checked": how, "done": ok})
    save_state(state)
    if not ok:
        raise SystemExit(f"Stopped: /post/{slug} doesn't check out live yet: {how}")
    return f"5. live: {how}"


def go(only=None):
    state = load_state()
    stop_if_pending(state)
    cat = category_id(PLAN["category"])
    cape_ids = {s: str(r.get("_id") or r.get("id")) for s, r in by_slug(blog_posts(SOUTH_CAPE.blog_id, "PUBLISHED")).items()}
    try:
        rows = all_redirects()
    except NoAccess as e:
        raise SystemExit(f"Stopped: the move needs GHL's redirect API, which refused ({e}). Nothing was changed.")
    slugs = [only] if only else PLAN["moves"]
    if only and only not in PLAN["moves"]:
        raise SystemExit(f"Stopped: {only} is not one of the moves in import_plan.json")
    if not any(redirect_for(rows, SW, f"/post/{s}") or state["moves"].get(s, {}).get("sw_redirect_gone")
               for s in PLAN["moves"]):
        raise SystemExit(f"Stopped: the redirect list holds none of the {SW}/post/... redirects the moves replace; "
                         "run --check and show Claude the log")
    for i, slug in enumerate(slugs, 1):
        say(f"[{i}/{len(slugs)}] /post/{slug}")
        say(f"  {move(slug, cape_ids, cat, rows, state)}")
        time.sleep(1)
    if only:
        say(f"\nPilot done. Check https://{SW}/post/{only} and https://{CAPE}/post/{only}, then run --go.")
        return
    publish_new(state, cat)
    verify(state)


# ---------- the new English posts ----------

def upload(url, stem):
    """Copies an image into GHL's media library, named after the post it belongs to."""
    r = requests.get(url, timeout=60, headers=UA)
    if r.status_code != 200 or not r.headers.get("Content-Type", "").startswith("image/"):
        raise SystemExit(f"Stopped: could not download {url} ({r.status_code})")
    ctype = r.headers["Content-Type"].split(";")[0].strip().lower()
    ext = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}.get(ctype) \
        or mimetypes.guess_extension(ctype) or ".jpg"
    name = f"swfl-blog-{stem}{ext}"
    resp = requests.post(f"{BASE}/medias/upload-file", headers=headers(json_body=False),
                         files={"file": (name, r.content, ctype)}, timeout=120)
    if resp.status_code not in (200, 201):
        fail(f"uploading {name}", resp)
    new = (resp.json() if resp.text else {}).get("url")
    if not new:
        raise SystemExit(f"Stopped: GHL took {name} but returned no URL")
    return new


def publish_new(state, cat):
    posts = PLAN.get("new_posts", [])
    if not posts:
        return
    author = PLAN.get("author") or most_common_author()
    start = datetime.now(timezone.utc).replace(microsecond=0)
    for i, p in enumerate(posts):
        slug = p["urlSlug"]
        if state["new"].get(slug, {}).get("id"):
            continue
        for k, u in enumerate(p["rehost"]):
            if u not in state["images"]:
                state["images"][u] = upload(u, slug + (f"-{k + 1}" if k else ""))
                save_state(state)
        html, image = p["rawHTML"], p["imageUrl"]
        for old, new in state["images"].items():
            html = html.replace(old, new)
            image = new if image == old else image
        when = (start - timedelta(minutes=len(posts) - i)).isoformat().replace("+00:00", ".000Z")
        payload = {
            "locationId": GHL_LOCATION_ID, "blogId": SWFL.blog_id, "title": p["title"], "description": p["description"],
            "urlSlug": slug, "canonicalLink": f"https://{SW}/post/{slug}", "rawHTML": html, "status": "PUBLISHED",
            "publishedAt": when, "author": author, "categories": [cat], "type": "manual",
            "imageUrl": image, "imageAltText": p["imageAltText"],
        }
        create_post(payload, state, "new", slug)
        s, _, canon = live(f"https://{SW}/post/{slug}")
        say(f"published /post/{slug}: live {s}, canonical {'ok' if canon.rstrip('/') == f'https://{SW}/post/{slug}' else canon or '-'}")
        time.sleep(1)


def most_common_author():
    data = json.loads(BACKUP_FILE.read_text(encoding="utf-8"))
    counts = {}
    for p in data.values():
        a = ref_id(p.get("author"))
        if a:
            counts[a] = counts.get(a, 0) + 1
    if not counts:
        raise SystemExit("Stopped: none of the backed-up posts names an author; put \"author\" in import_plan.json")
    return max(counts, key=counts.get)


# ---------- --copies: the moved posts back on southcapeflorida.com, marked as copies ----------

def copy_ok(new, slug, tries=8, wait=10):
    """The copy shows on southcapeflorida.com and names the solinesellsswfl.com post as the original."""
    url, original = f"https://{CAPE}/post/{new}", f"https://{SW}/post/{slug}"
    for i in range(tries):
        s1, _, canon = live(url)
        if s1 == 200 and canon.rstrip("/") == original:
            return True, f"{CAPE} 200, canonical {SW}/post/..."
        if i < tries - 1:
            time.sleep(wait)
    return False, f"{CAPE}: {s1} canonical {canon or '-'}"


def copies():
    """Publishes each southcapeflorida.com draft again at its new address, with the solinesellsswfl.com post as its
    canonical, so Google treats it as a copy of that post (Eric, Dec 15). Its old address keeps redirecting."""
    state = load_state()
    stop_if_pending(state)
    plan = PLAN.get("cape_copies") or []
    if not plan:
        raise SystemExit("Stopped: import_plan.json has no cape_copies")
    saved = json.loads(BACKUP_FILE.read_text(encoding="utf-8"))
    state.setdefault("copies", {})
    for i, c in enumerate(plan, 1):
        slug, new = c["slug"], c["cape_slug"]
        cp = state["copies"].setdefault(slug, {})
        say(f"[{i}/{len(plan)}] {CAPE}/post/{new}")
        if cp.get("done"):
            say("  already published")
            continue
        mv = state["moves"].get(slug, {})
        if not mv.get("done") or not mv.get("cape_id"):
            raise SystemExit(f"Stopped: /post/{slug} hasn't been moved, so it has no copy to publish")
        src = saved[slug]
        if not cp.get("published"):
            if slug_used_in_location(new) and find_post(SOUTH_CAPE.blog_id, mv["cape_id"]).get("urlSlug") != new:
                raise SystemExit(f"Stopped: another post already uses /post/{new}. Nothing was changed for this one; "
                                 "tell Claude.")
            body = draft_payload(src, new)
            body.update({"status": "PUBLISHED", "canonicalLink": f"https://{SW}/post/{slug}"})
            back = put_post(mv["cape_id"], body, f"publishing the {CAPE} copy of /post/{slug} as /post/{new}")
            if status_of(back) != "PUBLISHED" or back.get("urlSlug") != new:
                if status_of(back) == "PUBLISHED":
                    spare = mv.get("cape_slug_now") or f"moved-{mv['cape_id'].lower()}"
                    put_post(mv["cape_id"], draft_payload(src, spare), f"setting the {CAPE} copy back to draft")
                    why = f"GHL put the copy at /post/{back.get('urlSlug')} instead of /post/{new}, so it went back to draft"
                else:
                    why = f"GHL didn't apply it: the copy is still {status_of(back) or 'unlisted'} at /post/{back.get('urlSlug')}"
                raise SystemExit(f"Stopped: {why}. Tell Claude.")
            cp.update({"published": True, "cape_slug": new})
            save_state(state)
            say(f"  published again, marked as a copy of the {SW} post")
        ok, how = copy_ok(new, slug)
        cp.update({"checked": how, "done": ok})
        save_state(state)
        if not ok:
            raise SystemExit(f"Stopped: {CAPE}/post/{new} doesn't check out live yet: {how}")
        say(f"  live: {how}")
        time.sleep(1)
    n = len(blog_posts(SOUTH_CAPE.blog_id, "PUBLISHED"))
    say(f"{CAPE} blog now has {n} published posts ({sum(bool(v.get('done')) for v in state['copies'].values())} "
        f"of them copies marked with their {SW} original).")


# ---------- --verify ----------

def verify(state=None):
    state = state or load_state()
    swfl = by_slug(blog_posts(SWFL.blog_id, "PUBLISHED"))
    cape = by_slug(blog_posts(SOUTH_CAPE.blog_id, "PUBLISHED"))
    lines, bad = ["slug,in_swfl_blog,still_published_on_cape,swfl_status,swfl_canonical_ok,cape_status,cape_target_ok"], []
    for slug in PLAN["moves"] + [p["urlSlug"] for p in PLAN.get("new_posts", [])]:
        new = f"https://{SW}/post/{slug}"
        s1, _, canon = live(new)
        moved = slug in PLAN["moves"]
        s2, loc, _ = live(f"https://{CAPE}/post/{slug}") if moved else ("", "", "")
        row = [slug, slug in swfl, slug in cape, s1, canon.rstrip("/") == new, s2, (loc.rstrip("/") == new) if moved else ""]
        lines.append(",".join(map(str, row)))
        if not (row[1] and not row[2] and s1 == 200 and row[4] and (not moved or (s2 in REDIRECT_CODES and row[6]))):
            bad.append(f"{slug}: {row[1:]}")
    RESULTS.write_text("\n".join(lines) + "\n", encoding="utf-8")
    say(f"Verified {len(lines) - 1} addresses: {len(lines) - 1 - len(bad)} right (details in {RESULTS.name})")
    for b in bad:
        say(f"  not right yet: {b}")
    say(f"{SW} blog now has {len(swfl)} published posts; {CAPE} has {len(cape)}.")


def main(args):
    if args == ["--check"]:
        check()
    elif args[:1] == ["--go"] and len(args) in (1, 3) and (len(args) == 1 or args[1] == "--only"):
        go(args[2] if len(args) == 3 else None)
    elif args == ["--copies"]:
        copies()
    elif args == ["--verify"]:
        verify()
    elif not args:
        summary()
        say("Offline summary only. --check reads GHL without changing anything; --go --only <slug> moves one post; "
            "--go moves the rest and publishes the new posts; --verify checks everything live.")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    argv = sys.argv[1:]
    say(f"\n=== {datetime.now().astimezone().strftime('%Y-%m-%d %H:%M %Z')}: swfl_blog_import.py {' '.join(argv)}")
    try:
        main(argv)
    except SystemExit as e:
        if isinstance(e.code, str):
            with LOG.open("a", encoding="utf-8") as f:  # the stop message too, so the log tells the whole run
                f.write(e.code + "\n")
        raise
