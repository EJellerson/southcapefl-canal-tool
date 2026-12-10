"""Write solinesellsswfl.com's subpages (GHL Custom Code bodies) and the blog shell with the home page's header
and footer.

    python3 swfl/build_pages.py

The header and footer are cut from home.html, with its in-page links (#areas) turned into links back to
the home page (/#areas), so the menu stays the same everywhere. Writes boat-time.html, book.html,
privacy.html, terms.html and accessibility.html next to this script, and blog.js from blog.src.js.
links.html and open-house.html (Soline's link page and the open-house sign-in) have their own short footer
instead of the site's header and footer.
"""
import json
import os
import re
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
home = open(os.path.join(HERE, "home.html"), encoding="utf-8").read()
# Every page starts with home.html's fonts-and-styles block (see its comment), so each GHL page is drawn styled.
STYLES = home[:home.index('<div class="sw">')]
assert "sw.css" in STYLES and STYLES.rstrip().endswith("</script>"), "home.html must start with the styles block"
HEADER = home[home.index("  <header class=\"sw-nav\">"):home.index("  </header>") + len("  </header>")]
FOOTER = home[home.index("  <footer"):home.index("  </footer>") + len("  </footer>")]
HEADER = HEADER.replace('href="#top"', 'href="/"').replace('href="#boat-time"', 'href="/boat-time"')
HEADER = re.sub(r'href="#(\w[\w-]*)"', r'href="/#\1"', HEADER)
FOOTER = FOOTER.replace('href="#boat-time"', 'href="/boat-time"')
FOOTER = re.sub(r'href="#(\w[\w-]*)"', r'href="/#\1"', FOOTER)

CONTACT = ("Soline Jellerson, REALTOR®, Premiere Plus Realty Co., 3409 Pelican Landing Pkwy #1, "
           "Bonita Springs, FL 34134, (239) 412-9779, soline.jellerson@gmail.com")
UPDATED = "December 2, 2026"


def page(main, after=""):
    return f'<div class="sw">\n\n{HEADER}\n\n  <main>\n{main}\n  </main>\n\n{FOOTER}\n</div>\n{after}'


def intro(h1, lead, extra=""):
    return (f'    <section class="sw-sub">\n      <div class="sw-wrap">\n        <h1 class="sw-h1">{h1}</h1>\n'
            f'        <p class="sw-lead" style="margin-top: 18px">{lead}</p>\n{extra}      </div>\n    </section>\n')


def legal(h1, first, sections):
    body = "".join(f"<h2>{h}</h2>" + "".join(f"<p>{p}</p>" for p in ps) for h, ps in sections)
    return (f'    <section class="sw-sec" style="padding-top: 64px">\n      <div class="sw-wrap sw-legal-body">\n'
            f'        <h1 class="sw-h2">{h1}</h1>\n        <p style="margin-top: 14px">{first}</p>\n        {body}\n'
            f'      </div>\n    </section>\n')


PAGES = {
    "boat-time.html": page(
        intro("How far is the Gulf from your dock?",
              "Search any waterfront address from Fort Myers and Sanibel down to Naples and Marco Island to see "
              "its route through the pass. Your email unlocks the boat time, the speed zones and every bridge.",
              '        <p class="sw-note">In Cape Coral? <a class="sw-tlink" style="display: inline" '
              'href="https://southcapeflorida.com/open-water">Use the Cape Coral map</a></p>\n') +
        '    <div class="sw-wrap" style="padding-bottom: 80px"><iframe id="scf-frame" class="sw-tool" '
        'src="https://ejellerson.github.io/southcapefl-canal-tool/swfl/tool/" title="Boat time to the Gulf"></iframe></div>'),
    "book.html": page(
        intro("Book a call with Soline",
              "A free 30-minute call about buying or selling on the water in Southwest Florida. Phone or video, in "
              "English or French.") +
        '    <div class="sw-wrap" style="padding-bottom: 80px"><iframe src="https://go.agenticdesksolutions.com/widget/bookings/'
        'soline-florida-consultation" class="sw-book-frame" title="Book a call with Soline" scrolling="no" '
        'id="sw-book-frame"></iframe></div>',
        '<script src="https://go.agenticdesksolutions.com/js/form_embed.js" type="text/javascript"></script>\n'),
    "privacy.html": page(legal("Privacy policy", f"Last updated {UPDATED}. This policy explains what solinesellsswfl.com "
                                                 "collects and how it is used.", [
        ("What we collect", ["When you fill in a form we collect what you enter: your name, email, phone number, a "
                             "property address and your message. When you use the boat-time map with your email, we "
                             "also record the addresses you check, so Soline can help with them. Like most websites, "
                             "we also collect basic usage data such as pages visited and device type through cookies "
                             "and similar tools."]),
        ("How we use it", ["To answer your questions, send the valuations and listings you ask for, arrange showings "
                           "and improve the site. We do not sell your personal information."]),
        ("Text messages", ["If you check the box to receive texts, Soline Jellerson may text you about your search or "
                           "property. Message frequency varies. Message and data rates may apply. Reply STOP to opt "
                           "out or HELP for help. Consent is not a condition of any purchase or service.",
                           "No mobile information will be shared with third parties or affiliates for marketing or "
                           "promotional purposes. Text messaging opt-in data and consent are never shared with any "
                           "third party."]),
        ("Who we share it with", ["Service providers that run this site and our customer database, email and "
                                  "texting, only to provide those services. We may also share information when the law "
                                  "requires it."]),
        ("Your choices", ["You can unsubscribe from emails with the link in any email, stop texts by replying STOP, or "
                          "ask us to update or delete your information by contacting us."]),
        ("Contact", [CONTACT]),
    ])),
    "terms.html": page(legal("Terms of use", f"Last updated {UPDATED}. By using solinesellsswfl.com you agree to these "
                                             "terms.", [
        ("Listing information", ["Property details come from the multiple listing service and other sources. They "
                                 "are deemed reliable but not guaranteed, and may change or be withdrawn without "
                                 "notice. Verify any detail that matters to you before relying on it."]),
        ("Boat times and bridge clearances", [
            "Boat times are estimates along a route through a marked pass to the Gulf. They use the state's posted "
            "manatee speed zones: 5 mph at idle speed, 6.5 mph at slow speed and in canals with no posted zone, the "
            "posted limit in faster zones, and the cruising speed you choose in open water. They leave out tides, "
            "weather, traffic and stops, and local zones and posted signs can be stricter.",
            "Bridge clearances come from the National Bridge Inventory where it publishes one, typically measured at "
            "mean high water, and are lower at high tide. Measure your boat and check the water depth before you "
            "buy."]),
        ("No professional advice", ["Nothing on this site is legal, tax, insurance or financial advice. Talk to the "
                                    "right professional for those questions."]),
        ("Links", ["Links to other websites are provided for convenience. We are not responsible for their content."]),
        ("Brokerage", ["Soline Jellerson is a licensed real estate agent with Premiere Plus Realty Co. Equal Housing "
                       "Opportunity."]),
        ("Contact", [CONTACT]),
    ])),
    "accessibility.html": page(legal("Accessibility", "We want everyone to be able to use solinesellsswfl.com.", [
        ("Our approach", ["We aim to meet the Web Content Accessibility Guidelines (WCAG) 2.1 at level AA: readable "
                          "contrast, keyboard access, labeled forms, text alternatives for images and respect for "
                          "reduced-motion settings."]),
        ("Need help?", ["If anything on the site is hard to use, or you would like information in another format, "
                        "contact Soline at (239) 412-9779 or soline.jellerson@gmail.com and she will help."]),
    ])),
}

# /links and /open-house. The street-sign QR code and Soline's Instagram bio open /links; the open-house door QR
# code opens /open-house. Both read her Google Sheet "Soline's links page (solinesellsswfl.com/links)", with two
# tabs published to the web as CSV; sw.js does the reading. LINKS is the page's own copy of the Sheet's first rows:
# it shows whenever the Sheet can't be read, and to visitors without JavaScript.
PUBLISHED = ("https://docs.google.com/spreadsheets/d/e/2PACX-1vTfii_onT6AhUxQS_WLhg_-XzSGx2WekGYo-881vKPgSeA3QwBoAVF4V0RDqHVfYX"
             "_SujfKMKld37pB/pub")   # File > Share > Publish to web: the Links and Open house tabs, as CSV (Dec 9)
LINKS_CSV = PUBLISHED + "?gid=0&single=true&output=csv"
OPEN_HOUSE_CSV = PUBLISHED + "?gid=1&single=true&output=csv"
LINKS = [  # button text, link, small line
    ("My listings", "https://solinesellsswfl.com/#listings", "Homes I’m representing"),
    ("How far by boat is your home?", "https://solinesellsswfl.com/boat-time", "Time to the Gulf, speed zones and bridges"),
    ("Book a free 30-minute call", "https://solinesellsswfl.com/book", "Phone or video, in English or French"),
    ("What’s my home worth?", "https://solinesellsswfl.com/#selling", "A private valuation"),
    ("Start a private home search", "https://solinesellsswfl.com/#talk", "New homes sent to you as they list"),
    ("En français : swflimmobilier.com", "https://swflimmobilier.com/", "Pour les acheteurs francophones"),
]
AREAS = [("Naples", "naples"), ("Bonita Springs", "bonita-springs"), ("Marco Island", "marco-island"),
         ("Fort Myers", "fort-myers"), ("Estero", "estero"), ("Fort Myers Beach", "fort-myers-beach"),
         ("Sanibel and Captiva", "sanibel")]
FACE = "https://ejellerson.github.io/southcapefl-canal-tool/swfl/assets/soline-headshot.webp"  # 210 x 210, cut from site/assets/luxury-portrait.webp (the white suit)


def icon(*paths):  # Tabler icons (outline, 24 px grid), as everywhere on the site
    return ('<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            + "".join(f'<path d="{p}"></path>' for p in paths) + '</svg>')


REACH = [  # label, link, icon
    ("Instagram", "https://www.instagram.com/solinesellsswfl/", icon(
        "M3 7a4 4 0 0 1 4 -4h10a4 4 0 0 1 4 4v10a4 4 0 0 1 -4 4h-10a4 4 0 0 1 -4 -4l0 -10",
        "M8.5 12a3.5 3.5 0 1 0 7 0a3.5 3.5 0 0 0 -7 0", "M17 7v.01")),
    ("Email", "mailto:soline.jellerson@gmail.com", icon(
        "M3 7a2 2 0 0 1 2 -2h14a2 2 0 0 1 2 2v10a2 2 0 0 1 -2 2h-14a2 2 0 0 1 -2 -2v-10", "M3 7l9 6l9 -6")),
    ("Call", "tel:+12394129779", icon(
        "M5 4h4l2 5l-2.5 1.5a11 11 0 0 0 5 5l1.5 -2.5l5 2v4a2 2 0 0 1 -2 2a16 16 0 0 1 -15 -15a2 2 0 0 1 2 -2")),
    ("Text", "sms:+12394129779", icon(
        "M8 9h8", "M8 13h6",
        "M18 4a3 3 0 0 1 3 3v8a3 3 0 0 1 -3 3h-5l-5 3v-3h-2a3 3 0 0 1 -3 -3v-8a3 3 0 0 1 3 -3h12")),
    ("WhatsApp", "https://wa.me/12394129779", icon(
        "M3 21l1.65 -3.8a9 9 0 1 1 3.4 2.9l-5.05 .9",
        "M9 10a.5 .5 0 0 0 1 0v-1a.5 .5 0 0 0 -1 0v1a5 5 0 0 0 5 5h1a.5 .5 0 0 0 0 -1h-1a.5 .5 0 0 0 0 1")),
]
CHEVRON = icon("M9 6l6 6l-6 6").replace('width="24" height="24"', 'width="20" height="20"')
EHO = ('<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" '
       'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 11l9 -7l9 7"></path>'
       '<path d="M5 10v10h14v-10"></path><path d="M9 13.5h6"></path><path d="M9 16.5h6"></path></svg>')
LK_FOOT = (
    '  <footer class="sw-lk-foot">\n    <div class="sw-lk-foot-in">\n'
    '      <span class="sw-lk-ppr" aria-hidden="true"></span>\n'
    '      <p>Soline Jellerson, REALTOR®, Premiere Plus Realty Co., (239) 412-9779, 3409 Pelican Landing Pkwy #1, '
    'Bonita Springs, FL 34134</p>\n'
    f'      <p class="sw-lk-eho">{EHO}Equal Housing Opportunity</p>\n'
    '      <ul class="sw-lk-legal"><li><a href="/">Full website</a></li><li><a href="/privacy">Privacy</a></li>'
    '<li><a href="/terms">Terms</a></li><li><a href="/accessibility">Accessibility</a></li>'
    '<li><a href="https://deja-vu-marketing.com/">Site by Deja Vu Marketing</a></li></ul>\n'
    '    </div>\n  </footer>')
SMS_CONSENT = ("Text me about my search. Message and data rates may apply. Reply STOP to opt out. Consent is not "
               "required to work with me.")


def hub(main, data):
    return f'<div class="sw sw-lk"{data}>\n  <main class="sw-lk-in">\n{main}\n  </main>\n\n{LK_FOOT}\n</div>\n'


def link_item(text, href, small):
    small = f"<small>{small}</small>" if small else ""
    return f'        <li><a class="sw-lk-item" href="{href}"><span><b>{text}</b>{small}</span>{CHEVRON}</a></li>'


LINKS_PAGE = hub(
    '    <div class="sw-lk-me">\n'
    f'      <img class="sw-lk-face" src="{FACE}" alt="Soline Jellerson" width="210" height="210" fetchpriority="high">\n'
    '      <h1 class="sw-lk-name">Soline Jellerson</h1>\n'
    '      <p class="sw-lk-role">REALTOR® with Premiere Plus Realty Co.</p>\n'
    '      <p class="sw-lk-tag">Waterfront homes across Southwest Florida, in English or French.</p>\n'
    '      <ul class="sw-lk-icons" aria-label="Reach Soline">\n'
    + "".join(f'        <li><a href="{href}">{svg}<span>{label}</span></a></li>\n' for label, href, svg in REACH) +
    '      </ul>\n    </div>\n\n'
    '    <section class="sw-lk-sec sw-lk-oh" aria-labelledby="sw-lk-oh-h" hidden>\n'
    '      <h2 id="sw-lk-oh-h" class="sw-lk-h">Open house</h2>\n'
    '      <ul class="sw-lk-ohs"></ul>\n    </section>\n\n'
    '    <ul class="sw-lk-list" aria-label="Links">\n'
    + "\n".join(link_item(*row) for row in LINKS) + '\n    </ul>\n\n'
    '    <section class="sw-lk-sec" aria-labelledby="sw-lk-boat-h">\n'
    '      <h2 id="sw-lk-boat-h" class="sw-lk-h">Boat time to the Gulf, by area</h2>\n'
    '      <p class="sw-lk-p">Pick an area to see its routes to the Gulf, the speed zones and every bridge.</p>\n'
    '      <ul class="sw-lk-areas">\n'
    + "".join(f'        <li><a class="sw-chip" href="/boat-time?area={key}">{name}</a></li>\n' for name, key in AREAS) +
    '        <li><a class="sw-chip" href="https://southcapeflorida.com/open-water">Cape Coral</a></li>\n'
    '      </ul>\n    </section>',
    f' data-links-csv="{escape(LINKS_CSV)}" data-open-house-csv="{escape(OPEN_HOUSE_CSV)}"')

OPEN_HOUSE_PAGE = hub(
    '    <div class="sw-lk-me">\n'
    f'      <img class="sw-lk-face" src="{FACE}" alt="Soline Jellerson" width="210" height="210" fetchpriority="high">\n'
    '      <h1 class="sw-lk-name">Welcome to the open house</h1>\n'
    '      <p class="sw-oh-at" hidden></p>\n'
    '      <p class="sw-lk-role">Soline Jellerson, REALTOR® with Premiere Plus Realty Co.</p>\n'
    '    </div>\n\n'
    '    <form class="sw-lead sw-oh-form" id="swfl-open-house" name="SWFL open house">\n'
    '      <div class="sw-fields sw-oh-fields">\n'
    '        <div class="sw-oh-pick" hidden><label class="sw-label" for="sw-oh-h">Which home are you visiting?</label>'
    '<select id="sw-oh-h" class="sw-input"></select></div>\n'
    '        <input class="sw-sr" name="open_house_address" type="text" tabindex="-1" aria-hidden="true" autocomplete="off" readonly>\n'
    '        <div><label class="sw-label" for="sw-oh-n">Name</label><input id="sw-oh-n" name="name" class="sw-input" '
    'type="text" autocomplete="name" required></div>\n'
    '        <div><label class="sw-label" for="sw-oh-e">Email</label><input id="sw-oh-e" name="email" class="sw-input" '
    'type="email" autocomplete="email" required></div>\n'
    '        <div><label class="sw-label" for="sw-oh-p">Phone <span class="sw-opt">(optional)</span></label>'
    '<input id="sw-oh-p" name="phone" class="sw-input" type="tel" autocomplete="tel"></div>\n'
    f'        <label class="sw-check" hidden><input type="checkbox" name="sms_consent" value="yes"><span>{SMS_CONSENT}</span></label>\n'
    '        <div><label class="sw-label" for="sw-oh-a">Are you working with a real estate agent?</label>'
    '<select id="sw-oh-a" name="working_with_agent" class="sw-input" required><option value="">Choose one</option>'
    '<option>No</option><option>Yes</option></select></div>\n'
    '        <button type="submit" class="sw-btn">Sign in</button>\n'
    '        <p class="sw-lk-fine">Soline uses this to follow up about the home. <a href="/privacy">Privacy policy</a></p>\n'
    '      </div>\n'
    '      <div class="sw-ok" role="status">\n'
    '        <p class="sw-lk-h">Thank you for signing in.</p>\n'
    '        <p class="sw-lk-p">Enjoy the visit. Soline is happy to answer any question about the home.</p>\n'
    f'        <a class="sw-lk-item" href="/links"><span><b>See all of Soline’s listings</b></span>{CHEVRON}</a>\n'
    '      </div>\n'
    '    </form>',
    f' data-open-house-csv="{escape(OPEN_HOUSE_CSV)}"')

PAGES["links.html"] = LINKS_PAGE
PAGES["open-house.html"] = OPEN_HOUSE_PAGE


def blog_js():
    src = open(os.path.join(HERE, "blog.src.js"), encoding="utf-8").read()
    assert "__HEADER__" in src and "__FOOTER__" in src
    return (src.replace("__HEADER__", json.dumps(HEADER, ensure_ascii=False))
               .replace("__FOOTER__", json.dumps(FOOTER, ensure_ascii=False))
               .replace("   Source file: build_pages.py fills in the header and footer from home.html and writes blog.js. */",
                        "   Generated by build_pages.py from blog.src.js: edit that file, then run the script. */"))


if __name__ == "__main__":
    for name, html in {**PAGES, "blog.js": blog_js()}.items():
        if name.endswith(".html"):
            html = STYLES + html
        with open(os.path.join(HERE, name), "w", encoding="utf-8") as f:
            f.write(html)
        print(f"{name}: {len(html):,} bytes")
