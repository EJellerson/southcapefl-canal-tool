"""Write solinesellsswfl.com's subpages (GHL Custom Code bodies) and the blog shell with the home page's header
and footer.

    python3 swfl/build_pages.py

The header and footer are cut from home.html, with its in-page links (#areas) turned into links back to
the home page (/#areas), so the menu stays the same everywhere. Writes boat-time.html, book.html,
privacy.html, terms.html and accessibility.html next to this script, and blog.js from blog.src.js.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
home = open(os.path.join(HERE, "home.html"), encoding="utf-8").read()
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

def blog_js():
    src = open(os.path.join(HERE, "blog.src.js"), encoding="utf-8").read()
    assert "__HEADER__" in src and "__FOOTER__" in src
    return (src.replace("__HEADER__", json.dumps(HEADER, ensure_ascii=False))
               .replace("__FOOTER__", json.dumps(FOOTER, ensure_ascii=False))
               .replace("   Source file: build_pages.py fills in the header and footer from home.html and writes blog.js. */",
                        "   Generated by build_pages.py from blog.src.js: edit that file, then run the script. */"))


if __name__ == "__main__":
    for name, html in {**PAGES, "blog.js": blog_js()}.items():
        with open(os.path.join(HERE, name), "w", encoding="utf-8") as f:
            f.write(html)
        print(f"{name}: {len(html):,} bytes")
