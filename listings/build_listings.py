"""Build the listing pages and the listing cards from listings.py.

    python3 listings/build_listings.py

Writes, for each listing whose page is on solinesellsswfl.com ("home": "swfl"):
  swfl/listing-<slug>.html   its page at solinesellsswfl.com/<slug>
  fr/listing-<slug>.html     its French twin at swflimmobilier.com/<slug>
and rewrites the cards between the "listings:start" and "listings:end" marks in:
  swfl/home.html                       Homes I'm representing: every listing
  fr/home.src.html and fr/home.html    Les biens que je représente: every listing (fr/build_fr.py doesn't run for now)
  site/home.html                       southcapeflorida.com: the listings outside Cape Coral

Each page body goes into one full-width Custom Code element in GHL, like the site's other pages (keep the
fonts-and-styles block first). The boat-route numbers come from listings/routes/<key>.json (route_map.py), so the
page agrees with the boat-time map. Each page pair also needs its hreflang pair in swfl/sw.js and fr/fr.js; the build
stops if one is missing.
"""
import json
import os
import re
import sys
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "swfl"))
sys.path.insert(0, HERE)
import build_pages as bp  # noqa: E402  the SWFL site's styles block, header, footer and icons
from listings import ASSETS, LISTINGS  # noqa: E402

EN_SITE, FR_SITE, CAPE_SITE = "https://solinesellsswfl.com", "https://swflimmobilier.com", "https://southcapeflorida.com"
NB = "&nbsp;"


def read(*p):
    return open(os.path.join(ROOT, *p), encoding="utf-8").read()


def write(rel, text):
    with open(os.path.join(ROOT, rel), "w", encoding="utf-8") as f:
        f.write(text)
    print(f"{rel}: {len(text):,} bytes")


# The French site's header and footer, as its subpages have them (links back to the home page's sections)
_fr = read("fr", "temps-en-bateau.html")
FR_STYLES = _fr[:_fr.index('<div class="sw sw-fr"')]
FR_HEADER = _fr[_fr.index('  <header class="sw-nav">'):_fr.index("  </header>") + len("  </header>")]
FR_FOOTER = _fr[_fr.index("  <footer"):_fr.index("  </footer>") + len("  </footer>")]

icon = bp.icon
ICONS = {
    "clock": icon("M3 12a9 9 0 1 0 18 0a9 9 0 0 0 -18 0", "M12 7v5l3 3"),
    "sun": icon("M8 12a4 4 0 1 0 8 0a4 4 0 1 0 -8 0",
                "M3 12h1m8 -9v1m8 8h1m-9 8v1m-6.4 -15.4l.7 .7m12.1 -.7l-.7 .7m0 11.4l.7 .7m-12.1 -.7l-.7 .7"),
    "anchor": icon("M12 9v12m-8 -8a8 8 0 0 0 16 0m1 0h-2m-14 0h-2", "M9 6a3 3 0 1 0 6 0a3 3 0 1 0 -6 0"),
    "pool": icon("M2 20a2.4 2.4 0 0 0 2 1a2.4 2.4 0 0 0 2 -1a2.4 2.4 0 0 1 2 -1a2.4 2.4 0 0 1 2 1a2.4 2.4 0 0 0 2 1"
                 "a2.4 2.4 0 0 0 2 -1a2.4 2.4 0 0 1 2 -1a2.4 2.4 0 0 1 2 1a2.4 2.4 0 0 0 2 1a2.4 2.4 0 0 0 2 -1",
                 "M15 12v-7.5a1.5 1.5 0 0 1 3 0", "M9 12v-7.5a1.5 1.5 0 0 0 -3 0", "M15 5l-6 0", "M9 10l6 0"),
}
ARROW_R = icon("M5 12l14 0", "M13 18l6 -6", "M13 6l6 6")
ARROW_L = icon("M19 12l-14 0", "M11 18l-6 -6", "M11 6l-6 6")


def small(svg, px):
    return svg.replace('width="24" height="24"', f'width="{px}" height="{px}"')


def money(n, lang):
    return f"${n:,}" if lang == "en" else f"{n:,}".replace(",", NB) + f"{NB}$"


def fill(text, lst, route, lang):
    vals = {"price": money(lst["price"], lang), "mls": lst.get("mls", ""),
            "minutes": str(round(route["minutes"])) if route else "", "pass": route["pass"] if route else ""}
    return re.sub(r"\{(price|mls|minutes|pass)\}", lambda m: vals[m.group(1)], text)


def route_of(lst):
    return json.load(open(os.path.join(HERE, "routes", lst["route"] + ".json"))) if lst.get("route") else None


def page_url(lst, lang):
    if lst["home"] == "cape":
        return f"{CAPE_SITE}/{lst['slug']}"
    return f"{EN_SITE if lang == 'en' else FR_SITE}/{lst['slug']}"


# ---------- cards ----------

def sw_card(lst, lang, pad=12):
    """A card in the regional sites' style (swfl/sw.css .sw-card), on the English (en) or French (fr) site."""
    c = lst["card"]
    t = c[lang]
    url = "/" + lst["slug"] if lst["home"] == "swfl" else page_url(lst, lang)     # a regional page is on the same site
    hreflang = ' hreflang="en"' if (lang == "fr" and lst["home"] == "cape") else ""
    i = " " * pad
    return (f'{i}<a class="sw-card" href="{url}"{hreflang}>\n'
            f'{i}  <img src="{ASSETS}{c["img"]}" alt="{escape(t["alt"], False)}" width="{c["w"]}" height="{c["h"]}" loading="lazy">\n'
            f'{i}  <div><h3>{t["title"]}</h3><p class="sw-price">{money(lst["price"], lang)}</p>'
            f'<p class="sw-small">{lst["address"]}, {lst["city"]}. {t["line"]}</p></div>\n'
            f'{i}</a>\n')


def cape_card(lst):
    """A card in southcapeflorida.com's style (site/cl.css .cl-card), for a listing outside Cape Coral."""
    c, route = lst["card"], route_of(lst)
    chips = "".join(f'<li class="cl-chip">{small(ICONS[k], 16)}{fill(text, lst, route, "en")}</li>' for k, text in c["cape"]["chips"])
    return (f'        <article class="cl-card cl-rv">\n'
            f'          <div class="cl-map">\n            <div class="cl-map-in">\n'
            f'              <img src="{ASSETS}{c["img"]}" alt="{escape(c["en"]["alt"], False)}" width="{c["w"]}" height="{c["h"]}" loading="lazy" style="object-fit: cover">\n'
            f'            </div>\n          </div>\n'
            f'          <div style="padding: 24px 24px 26px">\n'
            f'            <h3 style="font-size: 22px; line-height: 1.15">{c["en"]["title"]}</h3>'
            f'<p class="cl-num" style="font-size: 28px; line-height: 1; margin-top: 12px">{money(lst["price"], "en")}</p>'
            f'<p style="margin-top: 12px; font-weight: 600">{lst["address"]}, {lst["city"]} {lst["zip"]}</p>'
            f'<p style="margin-top: 2px; color: #44555C">{c["cape"]["line"]}</p><ul class="cl-chips" style="margin-top: 16px">{chips}</ul>\n'
            f'            <a class="cl-more" href="{page_url(lst, "en")}" style="margin-top: 20px; color: #0B6E7F">See the listing '
            f'{small(ARROW_R, 18)}</a>\n'
            f'          </div>\n        </article>\n')


def replace_block(rel, block):
    """Put block (whole lines) between the file's listings:start and listings:end marks."""
    text = read(rel)
    s = text.index("-->", text.index("<!-- listings:start")) + 3
    e = text.rfind("\n", 0, text.index("<!-- listings:end -->")) + 1
    new = text[:s] + "\n" + block + text[e:]
    if new != text:
        write(rel, new)
    else:
        print(f"{rel}: unchanged")


def build_cards():
    en = "".join(sw_card(x, "en") for x in LISTINGS)
    fr = "".join(sw_card(x, "fr") for x in LISTINGS)
    replace_block("swfl/home.html", f'          <div class="sw-cards">\n{en}          </div>\n')
    for rel in ("fr/home.src.html", "fr/home.html"):
        replace_block(rel, f'          <div class="sw-cards">\n{fr}          </div>\n')
    away = [x for x in LISTINGS if x["home"] != "cape"]
    cities = sorted({x["city"] for x in away})
    where = f"in {cities[0]}" if len(cities) == 1 else "elsewhere in Southwest Florida"
    cape = ("" if not away else
            f'      <div class="cl-also cl-rv">\n'
            f'        <h3 style="font-size: 26px; line-height: 1.15">Also listed by Soline {where}</h3>\n'
            f'        <p style="color: #44555C">On her Southwest Florida site</p>\n'
            f'      </div>\n'
            f'      <div class="cl-grid3">\n' + "".join(cape_card(x) for x in away) + '      </div>\n')
    replace_block("site/home.html", cape)


# ---------- pages ----------

TEXT = {
    "en": {
        "back": "All listings", "back_href": "/#listings", "photos": "photos", "plan_link": "Floor plan",
        "gal": "Photos of {addr}. Scroll sideways for more.", "prev": "Previous photo", "next": "Next photo",
        "about": "About this home", "facts": "Facts",
        "show_h": "See it in person", "show_p": "Private showings by appointment, in English or French.",
        "form_id": "swfl-showing", "form_name": "SWFL showing request",
        "name": "Name", "email": "Email", "phone": "Phone", "message": "Message", "msg": "I’d like to see {addr}.",
        "sms": "Text me about this home. Message and data rates may apply. Reply STOP to opt out. Consent is not required to buy.",
        "send": "Request a showing", "ok": "Thanks! Soline will reach out to set up a time.",
        "call": "Or call Soline at", "phone_href": "tel:+12394129779", "phone_txt": "(239) 412-9779",
        "ride_h": "The ride out",
        "ride_p": "About {min} minutes from this dock to the Gulf through {pass}, {mi} miles, most of it at slow speed.",
        "rows": [("Boat time to the Gulf", "{min} min"), ("Distance", "{mi} miles"), ("Pass", "{pass}"),
                 ("Slow-speed zone", "{slow_mi} miles, about {slow_min} min")],
        "ride_note": "Boat time is an estimate at the posted speed zones, with 25 mph where none is posted. Tide, traffic and weather change it.",
        "map_btn": "See it on the boat-time map", "map_href": "/boat-time?address=",
        "map_alt": "Boat route from {addr} to the Gulf through {pass}",
        "dock": "Dock", "gulf": "Gulf of Mexico",
        "plan_h": "Floor plan", "plan_p": "All three levels, with room sizes. Open it full size to zoom in.",
        "plan_alt": "Floor plan of all three levels of {addr}, with room dimensions",
        "plan_note": "Floor plan by Cubicasa. Measurements deemed reliable but not guaranteed.",
        "more_h": "More from Soline", "more_p": "Her other listings, in Southwest Florida.",
    },
    "fr": {
        "back": "Toutes les annonces", "back_href": "/#annonces", "photos": "photos", "plan_link": "Le plan",
        "gal": "Photos du {addr}. Faites défiler sur le côté pour en voir plus.", "prev": "Photo précédente",
        "next": "Photo suivante", "about": "Le bien", "facts": "En bref",
        "show_h": "Venir le visiter", "show_p": "Visites privées sur rendez-vous, en français ou en anglais.",
        "form_id": "fr-showing", "form_name": "FR showing request",
        "name": "Nom", "email": "E-mail", "phone": "Téléphone (avec l’indicatif du pays)", "message": "Message",
        "msg": "J’aimerais visiter le {addr}.",
        "sms": ("Envoyez-moi des SMS au sujet de ce bien. Des frais de messagerie et de données peuvent s’appliquer. "
                "Répondez STOP pour ne plus en recevoir. Ce consentement n’est pas requis pour acheter."),
        "send": "Demander une visite", "ok": "Merci&#8239;! Soline vous contacte pour fixer un rendez-vous.",
        "call": "Ou appelez Soline au", "phone_href": "tel:+12394129779", "phone_txt": "+1 (239) 412-9779",
        "ride_h": "Jusqu’au golfe en bateau",
        "ride_p": "Environ {min} minutes de ce ponton jusqu’au golfe par {pass}, sur {km}{nb}km, presque tout à vitesse réduite.",
        "rows": [("Temps jusqu’au golfe", "{min}{nb}min"), ("Distance", "{km}{nb}km ({mi_fr}{nb}milles)"), ("Passe", "{pass}"),
                 ("Zone à vitesse réduite", "{slow_km}{nb}km, environ {slow_min}{nb}min")],
        "ride_note": ("Estimation aux vitesses affichées, avec 25{nb}mph (40{nb}km/h) là où rien n’est affiché. La marée, "
                      "le trafic et la météo la font varier."),
        "map_btn": "Voir sur la carte des temps en bateau", "map_href": "/temps-en-bateau?address=",
        "map_alt": "L’itinéraire en bateau du {addr} jusqu’au golfe par {pass}",
        "dock": "Ponton", "gulf": "Golfe du Mexique",
        "plan_h": "Le plan", "plan_p": "Les trois niveaux, avec les dimensions des pièces (en pieds). Ouvrez-le en grand pour zoomer.",
        "plan_alt": "Plan des trois niveaux du {addr}, avec les dimensions des pièces",
        "plan_note": "Plan réalisé par Cubicasa. Mesures jugées fiables, mais non garanties.",
        "more_h": "Les autres biens de Soline", "more_p": "Ses autres annonces, en Floride du Sud-Ouest.",
    },
}


def route_text(s, route, lang):
    mi = route["miles"]
    slow = route["by_class"].get("slow", {"miles": 0, "minutes": 0})
    vals = {"min": str(round(route["minutes"])), "pass": route["pass"], "mi": f"{mi:.1f}",
            "mi_fr": f"{mi:.1f}".replace(".", ","), "km": f"{mi * 1.609344:.1f}".replace(".", ","),
            "slow_mi": f"{slow['miles']:.1f}", "slow_km": f"{slow['miles'] * 1.609344:.1f}".replace(".", ","),
            "slow_min": str(round(slow["minutes"])), "nb": NB}
    return re.sub(r"\{(\w+)\}", lambda m: vals[m.group(1)], s)


def page(lst, lang):
    T, P, route = TEXT[lang], lst[lang], route_of(lst)
    key, addr = lst["key"], lst["address"]
    base = f"{ASSETS}swfl/assets/listings/{key}"
    twin = page_url(lst, "fr" if lang == "en" else "en")
    if lang == "en":
        header = bp.HEADER.replace('href="https://swflimmobilier.com/" lang="fr"', f'href="{twin}" lang="fr"')
        styles, footer, wrap = bp.STYLES, bp.FOOTER, '<div class="sw">'
    else:
        header = FR_HEADER.replace('href="https://solinesellsswfl.com/" lang="en"', f'href="{twin}" lang="en"')
        styles, footer, wrap = FR_STYLES, FR_FOOTER, '<div class="sw sw-fr" lang="fr">'
    pre = "sw-l"                                   # ids on this page

    photos = []
    for i, (n, alt_en, alt_fr) in enumerate(lst["photos"], 1):
        alt = alt_en if lang == "en" else alt_fr
        lazy = "" if i <= 2 else ' loading="lazy"'
        prio = ' fetchpriority="high"' if i == 1 else ""
        photos.append(f'<img src="{base}-{i:02d}.webp" alt="{escape(alt, False)}" width="1600" height="1066"{lazy}{prio}>')
    gallery = (
        f'      <div class="sw-gal" data-gal>\n'
        f'        <div class="sw-gal-track" tabindex="0" role="region" aria-label="{T["gal"].format(addr=addr)}">{"".join(photos)}</div>\n'
        f'        <button type="button" class="sw-gal-btn sw-gal-prev" aria-label="{T["prev"]}">{ARROW_L}</button>\n'
        f'        <button type="button" class="sw-gal-btn sw-gal-next" aria-label="{T["next"]}">{ARROW_R}</button>\n'
        f'      </div>\n'
        f'      <div class="sw-wrap sw-gal-foot"><p>{len(photos)} {T["photos"]}</p>'
        + (f'<a class="sw-tlink" href="#{pre}plan">{T["plan_link"]} {small(ARROW_R, 18)}</a>' if lst.get("floorplan") else "")
        + '</div>\n')

    chips = "".join(f'<li>{small(ICONS[k], 18)}{fill(t, lst, route, lang)}</li>' for k, t in P["chips"])
    body = "".join(f'\n          <h3>{h}</h3>\n          <p>{p}</p>' for h, p in P["sections"])
    facts = "".join(f'<div><dt>{k}</dt><dd>{fill(v, lst, route, lang)}</dd></div>' for k, v in P["facts"])
    status = f'{lst["status"][lang]}, MLS{"#" if lang == "en" else NB + "n°"} {lst["mls"]}'
    place = f'{addr}, {lst["city"]}, FL {lst["zip"]}'

    form = (
        f'          <form class="sw-form sw-lead" id="{T["form_id"]}" name="{T["form_name"]}">\n'
        f'            <div class="sw-fields sw-form">\n'
        f'              <input type="hidden" name="listing" value="{addr}, {lst["city"]}">\n'
        f'              <div><label class="sw-label" for="{pre}n">{T["name"]}</label><input id="{pre}n" name="name" class="sw-input" type="text" autocomplete="name" required></div>\n'
        f'              <div><label class="sw-label" for="{pre}e">{T["email"]}</label><input id="{pre}e" name="email" class="sw-input" type="email" autocomplete="email" required></div>\n'
        f'              <div><label class="sw-label" for="{pre}p">{T["phone"]}</label><input id="{pre}p" name="phone" class="sw-input" type="tel" autocomplete="tel"></div>\n'
        f'              <div><label class="sw-label" for="{pre}m">{T["message"]}</label><textarea id="{pre}m" name="message" class="sw-input">{T["msg"].format(addr=addr)}</textarea></div>\n'
        f'              <label class="sw-check"><input type="checkbox" name="sms_consent" value="yes"><span>{T["sms"]}</span></label>\n'
        f'              <button type="submit" class="sw-btn">{T["send"]}</button>\n'
        f'            </div>\n'
        f'            <p class="sw-ok" role="status">{T["ok"]}</p>\n'
        f'          </form>\n')

    ride = ""
    if route:
        W, H = route["viewbox"]
        rows = "".join(f'<div><span>{route_text(a, route, lang)}</span><span>{route_text(b, route, lang)}</span></div>' for a, b in T["rows"])
        gx = max(route["gulf_label"][0], 16) if route.get("gulf_label") else None
        sea = (f'<span class="sw-tag sw-tag-sea" style="left: {gx}%; top: {route["gulf_label"][1]}%">{T["gulf"]}</span>'
               if gx else "")
        ride = (
            f'    <section class="sw-sec sw-paper" aria-labelledby="{pre}ride">\n'
            f'      <div class="sw-wrap sw-lroute">\n'
            f'        <div class="sw-lmap" style="aspect-ratio: {W} / {H}">\n'
            f'          <img src="{base}-route.svg" alt="{T["map_alt"].format(addr=addr, **{"pass": route["pass"]})}" width="{W}" height="{H}" loading="lazy">\n'
            f'          <svg viewBox="0 0 {W} {H}" aria-hidden="true"><path class="sw-draw" pathLength="1" d="{route["route_d"]}" fill="none" stroke="#0B6E7F" stroke-width="{route["stroke"]}" stroke-linecap="round" stroke-linejoin="round"></path></svg>\n'
            f'          <span class="sw-pin" style="left: {route["dock"][0]}%; top: {route["dock"][1]}%"></span>'
            f'<span class="sw-pin sw-pin-end" style="left: {route["exit"][0]}%; top: {route["exit"][1]}%"></span>\n'
            f'          <span class="sw-tag" style="left: {route["dock"][0]}%; top: {route["dock"][1]}%">{T["dock"]}</span>'
            f'<span class="sw-tag sw-tag-w" style="left: {route["exit"][0]}%; top: {route["exit"][1]}%">{route["pass"]}</span>{sea}\n'
            f'        </div>\n'
            f'        <div>\n'
            f'          <h2 id="{pre}ride" class="sw-h2">{T["ride_h"]}</h2>\n'
            f'          <p class="sw-lead" style="margin-top: 18px">{route_text(T["ride_p"], route, lang)}</p>\n'
            f'          <div class="sw-lstats">{rows}</div>\n'
            f'          <p class="sw-note">{route_text(T["ride_note"], route, lang)}</p>\n'
            f'          <a class="sw-btn" href="{T["map_href"]}{addr.replace(" ", "%20")}" style="margin-top: 28px">{T["map_btn"]}</a>\n'
            f'        </div>\n'
            f'      </div>\n'
            f'    </section>\n')

    plan = ""
    if lst.get("floorplan"):
        from PIL import Image                      # the floor plan's size, as photos.py trimmed it
        pw, ph = Image.open(os.path.join(ROOT, "swfl", "assets", "listings", f"{key}-plan.webp")).size
        plan = (
            f'    <section id="{pre}plan" class="sw-sec" aria-labelledby="{pre}plan-h">\n'
            f'      <div class="sw-wrap">\n'
            f'        <h2 id="{pre}plan-h" class="sw-h2">{T["plan_h"]}</h2>\n'
            f'        <p class="sw-lead" style="margin-top: 16px">{T["plan_p"]}</p>\n'
            f'        <a class="sw-plan" href="{base}-plan.jpg" target="_blank" rel="noopener"><img src="{base}-plan.webp" alt="{T["plan_alt"].format(addr=addr)}" width="{pw}" height="{ph}" loading="lazy"></a>\n'
            f'        <p class="sw-plan-note">{T["plan_note"]}</p>\n'
            f'      </div>\n'
            f'    </section>\n')

    others = [x for x in LISTINGS if x is not lst]
    more = (
        f'    <section class="sw-sec sw-paper" aria-labelledby="{pre}more">\n'
        f'      <div class="sw-wrap">\n'
        f'        <h2 id="{pre}more" class="sw-h2">{T["more_h"]}</h2>\n'
        f'        <p class="sw-lead" style="margin-top: 16px">{T["more_p"]}</p>\n'
        f'        <div class="sw-cards">\n' + "".join(sw_card(x, lang, 10) for x in others)
        + '        </div>\n      </div>\n    </section>\n') if others else ""

    main = (
        f'    <section class="sw-lpage">\n'
        f'      <div class="sw-wrap">\n'
        f'        <a class="sw-tlink sw-lback" href="{T["back_href"]}">{small(ARROW_L, 18)} {T["back"]}</a>\n'
        f'        <div class="sw-lhead">\n'
        f'          <div>\n            <h1 class="sw-h1">{P["h1"]}</h1>\n            <p class="sw-laddr">{place}</p>\n          </div>\n'
        f'          <div>\n            <p class="sw-lprice">{money(lst["price"], lang)}</p>\n            <p class="sw-lstatus">{status}</p>\n          </div>\n'
        f'        </div>\n'
        f'      </div>\n'
        f'{gallery}'
        f'    </section>\n'
        f'    <section class="sw-sec sw-lsec">\n'
        f'      <div class="sw-wrap sw-ldetail">\n'
        f'        <div class="sw-lbody">\n'
        f'          <ul class="sw-lchips">{chips}</ul>\n'
        f'          <h2>{T["about"]}</h2>\n'
        f'          <p class="sw-lintro">{P["intro"]}</p>{body}\n'
        f'          <h2>{T["facts"]}</h2>\n'
        f'          <dl class="sw-facts">{facts}</dl>\n'
        f'          <p class="sw-fine">{P["fine"]}</p>\n'
        f'        </div>\n'
        f'        <aside class="sw-lform" aria-labelledby="{pre}show">\n'
        f'          <h2 id="{pre}show">{T["show_h"]}</h2>\n'
        f'          <p>{T["show_p"]}</p>\n'
        f'{form}'
        f'          <p class="sw-lcall">{T["call"]} <a href="{T["phone_href"]}">{T["phone_txt"]}</a></p>\n'
        f'        </aside>\n'
        f'      </div>\n'
        f'    </section>\n'
        f'{ride}{plan}{more}')
    return f'{styles}{wrap}\n\n{header}\n\n  <main>\n{main}  </main>\n\n{footer}\n</div>\n'


def check_hreflang(lst):
    pair = f"['{EN_SITE}/{lst['slug']}', '{FR_SITE}/{lst['slug']}']"
    for rel in ("swfl/sw.js", "fr/fr.js"):
        assert pair in read(rel), f"{rel}: add {pair} to HREFLANG"


if __name__ == "__main__":
    build_cards()
    for lst in LISTINGS:
        if lst["home"] != "swfl":
            continue
        check_hreflang(lst)
        write(f"swfl/listing-{lst['slug']}.html", page(lst, "en"))
        write(f"fr/listing-{lst['slug']}.html", page(lst, "fr"))
