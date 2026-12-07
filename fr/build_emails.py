#!/usr/bin/env python3
"""Make Soline's review page for the French lead emails, from fr/emails.md.

    python3 fr/build_emails.py   ->  fr/blog/build/relecture-emails.html (gitignored, like the blog preview)

The page is in French, for Soline: each email with when it goes out, its subject and preview line, and its text with
French spacing. GHL merge fields show as readable placeholders.
"""
import html as htmllib
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "blog"))
from build_blog import BUILD, typography  # noqa: E402

# emails.md section heading -> (French title, when it is sent)
SECTIONS = {
    "Boat-time map leads: Email 1, their route (sent right away)": (
        "E-mail 1 de la carte : l’itinéraire",
        "Envoyé tout de suite, la première fois qu’une personne débloque le temps en bateau sur la carte. Vous "
        "recevez aussi une alerte et une tâche."),
    "Boat-time map leads: Email 2, next morning (only if no homes request and no call yet)": (
        "E-mail 2 de la carte : le lendemain matin",
        "Envoyé le lendemain entre 9 h et 11 h, seulement si la personne n’a encore demandé ni maisons ni rendez-vous."),
    "Homes like this: reply to the lead": (
        "Réponse à une demande « Des maisons comme celle-ci »",
        "Envoyé tout de suite après une demande de maisons sur la carte. Vous recevez aussi une alerte et une tâche."),
    "Website leads: reply to the contact and valuation forms": (
        "Réponse aux formulaires de contact et d’estimation",
        "Envoyé tout de suite après un message ou une demande d’estimation sur la page d’accueil. Vous recevez "
        "aussi une alerte et une tâche."),
}
PLACEHOLDERS = {
    "{{contact.boat_time_address}}": "[l’adresse consultée]",
    "{{contact.homes_request}}": "[la demande, par exemple : Maisons comme (adresse) : (temps en bateau et ponts). "
                                 "Budget : 1 à 2 M$. Chambres : 3+.]",
}


def sections(text):
    out, cur = [], None
    for line in text.splitlines():
        if line.startswith("## "):
            cur = {"title": line[3:].strip(), "lines": []}
            out.append(cur)
        elif cur is not None:
            cur["lines"].append(line)
    return out


def render(body):
    from markdown_it import MarkdownIt
    md = MarkdownIt("commonmark", {"html": False, "breaks": True})
    for k, v in PLACEHOLDERS.items():
        body = body.replace(k, v)
    body = body.replace("({{contact.boat_time_link}}) (button)", "(#bouton)")
    body = body.replace("({{contact.boat_time_link}})", "(#itineraire)")
    out = md.render(body)
    out = out.replace('<a href="#bouton">', '<a class="btn" href="#bouton">')
    return typography(out)


def main():
    parts = []
    for s in sections((HERE / "emails.md").read_text(encoding="utf-8")):
        if s["title"] not in SECTIONS:
            raise SystemExit(f"emails.md: unknown section {s['title']!r}")
        title, when = SECTIONS[s["title"]]
        text = "\n".join(s["lines"]).strip()
        subject = re.search(r"^Subject: (.+)$", text, re.M).group(1)
        preview = re.search(r"^Preview: (.+)$", text, re.M).group(1)
        body = re.sub(r"^(Subject|Preview): .+\n*", "", text, flags=re.M).strip()
        for k, v in PLACEHOLDERS.items():
            subject = subject.replace(k, v)
        parts.append(
            f'<section><h2>{htmllib.escape(title)}</h2><p class="when">{typography(htmllib.escape(when))}</p>'
            f'<p class="meta"><b>Objet :</b> {typography(htmllib.escape(subject))}<br>'
            f'<b>Aperçu :</b> {typography(htmllib.escape(preview))}</p>'
            f'<div class="mail">{render(body)}</div></section>')
        for bad in ("–", "—"):
            if bad in body:
                raise SystemExit(f"emails.md: dash in {s['title']!r}")
    intro = typography(
        '<p>Les e-mails que le site français enverra automatiquement aux personnes qui vous contactent. Ils partent '
        'de votre adresse e-mail habituelle, comme ceux du site anglais. Pour chaque correction, notez le titre '
        'de l’e-mail et la phrase à changer.</p><p>Entre crochets : ce que GHL remplace par les informations de la '
        'personne. Les liens mèneront à swflimmobilier.com une fois le site en ligne.</p>')
    page = (
        "<!DOCTYPE html><html lang=\"fr\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" "
        "content=\"width=device-width,initial-scale=1\"><meta name=\"robots\" content=\"noindex\">"
        "<title>Relecture des e-mails du site français</title><style>"
        "body{font:17px/1.6 Georgia,serif;color:#1f2a30;background:#f7f2ea;margin:0}"
        "main{max-width:720px;margin:0 auto;padding:24px 20px 80px}h1{font-size:1.6em;line-height:1.2}"
        "section{background:#fff;border-radius:10px;padding:24px 28px;margin:26px 0;"
        "box-shadow:0 1px 3px rgba(60,40,20,.12)}h2{font-size:1.2em;margin:0 0 .3em}"
        ".when,.meta{font:14px/1.5 system-ui,sans-serif;color:#5a6670}.meta{background:#f3efe8;padding:10px 12px;"
        "border-radius:6px}.mail{font:16px/1.6 Verdana,sans-serif}.mail p{margin:0 0 1em}"
        "a{color:#1d5f7a}.btn{display:inline-block;background:#0f6b75;color:#fff;font-weight:bold;"
        "text-decoration:none;padding:10px 20px;border-radius:4px}"
        "</style></head><body><main><h1>Relecture des e-mails du site français</h1>"
        + intro + "".join(parts) + "</main></body></html>")
    BUILD.mkdir(exist_ok=True)
    out = BUILD / "relecture-emails.html"
    out.write_text(page, encoding="utf-8")
    print(f"{out.relative_to(HERE.parent)}: {len(parts)} emails")


if __name__ == "__main__":
    main()
