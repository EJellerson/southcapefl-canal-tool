"""Build swflimmobilier.com, the French twin of solinesellsswfl.com, from the English sources.

    python3 fr/build_fr.py

Writes, next to this script:
  home.html     from home.src.html: the icons and the "boat time by area" buttons come from swfl/home.html, so the
                numbers always match the English site (rerun after swfl/area_stats.py updates them)
  fr.js         from swfl/sw.js, with the French text, form names and page addresses below
  temps-en-bateau.html, rendez-vous.html, politique-de-confidentialite.html, mentions-legales.html, accessibilite.html
                subpage bodies, with home.html's header and footer

Every English string below must be found exactly as often as stated, or the build stops: when sw.js changes, the
table gets updated instead of silently leaving English on the French site. Edit the English sources or this table,
never the generated files.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SWFL = os.path.join(HERE, "..", "swfl")
NB, NNB = " ", " "          # no-break space (before : and inside numbers), narrow one (before ? ! ; and %)


def read(*p):
    return open(os.path.join(*p), encoding="utf-8").read()


def write(name, text):
    with open(os.path.join(HERE, name), "w", encoding="utf-8") as f:
        f.write(text)
    print(f"{name}: {len(text):,} bytes")


def replace_all(text, table, what):
    for old, new, count in table:
        found = text.count(old)
        if found != count:
            sys.exit(f"{what}: expected {count} of {old[:70]!r}, found {found}. Update the table in build_fr.py.")
        text = text.replace(old, new)
    return text


EN = read(SWFL, "home.html")


# ---------- icons, copied from the English page so both sites draw the same ones ----------
def svg_with(snippet, size=None):
    for m in re.finditer(r"<svg\b[^>]*>.*?</svg>", EN, re.S):
        s = m.group(0)
        if snippet in s and (size is None or f'width="{size}"' in s):
            return s
    sys.exit(f"icon not found in swfl/home.html: {snippet} {size}")


def stars(size):
    return ('<span class="sw-stars" role="img" aria-label="5 étoiles sur 5">' + svg_with("M8.243 7.34", size) * 5
            + "</span>")


VPAUSE = re.search(r'<button type="button" class="sw-vpause".*?</button>', EN, re.S).group(0)
assert 'aria-label="Pause the video"' in VPAUSE
WA = ('<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
      'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 21l1.65 -3.8a9 9 0 1 1 3.4 2.9l-5.05 .9">'
      '</path><path d="M9 10a.5 .5 0 0 0 1 0v-1a.5 .5 0 0 0 -1 0v1a5 5 0 0 0 5 5h1a.5 .5 0 0 0 0 -1h-1a.5 .5 0 0 0 0 1"></path>'
      '</svg>')                       # Tabler "brand-whatsapp" (outline), the set the sites' other icons come from
ICONS = {
    "ARROW": svg_with("M5 12l14 0", 18), "EXT": svg_with("M15 4h5v5", 16), "MENU": svg_with("M4 6l16 0"),
    "STARS22": stars(22), "STARS20": stars(20), "STARS18": stars(18),
    "VPAUSE": VPAUSE.replace('aria-label="Pause the video"', 'aria-label="Mettre la vidéo en pause"'),
    "PHONE": svg_with("M5 4h4l2 5"), "MAIL": svg_with("M3 7l9 6l9 -6"), "PIN": svg_with("M9 11a3 3 0 1 0 6 0", 20),
    "PLAY": svg_with("M7 4v16l13 -8z"), "EHO": svg_with("M3 11l9 -7l9 7"), "WA": WA,
}

# ---------- boat time by area: the English buttons' numbers, in French ----------
LABEL = {"Downtown Fort Myers": "Centre de Fort Myers", "East Fort Myers": "Est de Fort Myers",
         "SE Cape Coral": "Cape Coral sud-est", "SW Cape Coral": "Cape Coral sud-ouest",
         "Central Cape Coral": "Centre de Cape Coral", "NW Cape Coral": "Cape Coral nord-ouest"}
WHERE = {
    "Port Royal, Aqualane Shores and Old Naples": "Port Royal, Aqualane Shores et Old Naples",
    "The Moorings and Park Shore": "The Moorings et Park Shore",
    "Vanderbilt Beach": "Vanderbilt Beach", "North Naples": "North Naples",
    "Little Hickory Island and the canals off Bonita Beach Road": "Little Hickory Island et les canaux de Bonita Beach Road",
    "Isles of Capri and Keewaydin Island": "Isles of Capri et Keewaydin Island",
    "Marco Island": "Marco Island", "Goodland": "Goodland",
    "downtown Fort Myers and the McGregor Boulevard riverfront": "le centre de Fort Myers et les rives de McGregor Boulevard",
    "Town and River, Cypress Lake and McGregor Boulevard": "Town and River, Cypress Lake et McGregor Boulevard",
    "Iona, Punta Rassa and the canals off McGregor Boulevard": "Iona, Punta Rassa et les canaux de McGregor Boulevard",
    "the Caloosahatchee east of downtown, past I-75": "la Caloosahatchee à l’est du centre, au-delà de la I-75",
    "Estero Island and San Carlos Island": "Estero Island et San Carlos Island",
    "Sanibel, from the lighthouse canals to Blind Pass": "Sanibel, des canaux du phare jusqu’à Blind Pass",
    "Captiva and South Seas": "Captiva et South Seas", "the Estero River": "l’Estero River",
    "the river shore and the canals off Palm Island Circle, Orange Grove Boulevard and Club House Road":
        "la rive de la Caloosahatchee et les canaux de Palm Island Circle, d’Orange Grove Boulevard et de Club House Road",
    "St. James City, at the south end of Pine Island": "St. James City, à la pointe sud de Pine Island",
    "Matlacha and Matlacha Isles": "Matlacha et Matlacha Isles",
    "Bokeelia, at the north end of Pine Island": "Bokeelia, à la pointe nord de Pine Island",
    "Boca Grande, on Gasparilla Island": "Boca Grande, sur Gasparilla Island",
    "the Southeast Cape canals, off Everest Parkway and SE 16th to 19th Avenues":
        "les canaux du sud-est de Cape Coral, le long d’Everest Parkway et des SE 16th à 19th Avenues",
    "the Southwest Cape canals, off El Dorado Parkway, Pelican Boulevard and SW 2nd to 11th Avenues":
        "les canaux du sud-ouest de Cape Coral, le long d’El Dorado Parkway, de Pelican Boulevard et des SW 2nd à 11th Avenues",
    "the canals off SE 10th Avenue and SE 12th to 21st Streets": "les canaux le long de SE 10th Avenue et des SE 12th à 21st Streets",
    "the Northwest Cape canals, off Old Burnt Store Road and NW 36th to 39th Avenues":
        "les canaux du nord-ouest de Cape Coral, le long d’Old Burnt Store Road et des NW 36th à 39th Avenues",
}


def pass_fr(p):
    p = p.replace("San Carlos Bay", "baie de San Carlos").replace("Caloosahatchee River", "rivière Caloosahatchee")
    m = re.fullmatch(r"(\w+) or (\w[\w ]*?) Pass", p)            # "New or Wiggins Pass" -> "New Pass ou Wiggins Pass"
    if m:
        return f"{m.group(1)} Pass ou {m.group(2)} Pass"
    p = p.replace(" or ", " ou ")
    return p[0].upper() + p[1:]


def num_fr(n):
    return n.replace(",", NB)


chips, first = [], None
for m in re.finditer(r'<button type="button" class="sw-chip" (data-zip=.*?)>(.*?) <span class="sw-zip">([\d, ]+)</span></button>', EN):
    a = dict(re.findall(r'data-([\w-]+)="([^"]*)"', m.group(1)))
    if a["where"] not in WHERE:
        sys.exit(f"no French for the area {a['where']!r}: add it to WHERE in build_fr.py")
    fr = {"zip": a["zip"].replace(" and ", " et "), "median": a["median"], "range": a["range"].replace(" to ", " à "), "nobridge": a["nobridge"],
          "pass": pass_fr(a["pass"]), "homes": num_fr(a["homes"]), "where": WHERE[a["where"]], "x": a["x"], "y": a["y"]}
    pressed = 'aria-pressed="true"' in m.group(1)
    first = first or fr
    attrs = " ".join(f'data-{k}="{v}"' for k, v in fr.items()) + (" data-canal" if " data-canal" in m.group(1) else "")
    chips.append(f'            <button type="button" class="sw-chip" {attrs} aria-pressed="{"true" if pressed else "false"}">'
                 f'{LABEL.get(m.group(2), m.group(2))} <span class="sw-zip">{m.group(3)}</span></button>')
if len(chips) != 25:
    sys.exit(f"expected 25 area buttons in swfl/home.html, found {len(chips)}")
BYA = (f'          <div class="sw-agrid">\n'
       f'            <div class="sw-abox"><p class="sw-anum" id="sw-a-median">{first["median"]} min</p><p id="sw-a-median-l">Trajet typique jusqu’au golfe</p></div>\n'
       f'            <div class="sw-abox"><p class="sw-anum" id="sw-a-range">{first["range"]}</p><p>Pour la moitié des maisons, en minutes</p></div>\n'
       f'            <div class="sw-abox"><p class="sw-anum" id="sw-a-nobridge">{first["nobridge"]}{NNB}%</p><p>Aucun pont sur le trajet</p></div>\n'
       f'            <div class="sw-abox"><p class="sw-anum" id="sw-a-pass">{first["pass"]}</p><p id="sw-a-pass-l">Où la plupart des maisons rejoignent le golfe</p></div>\n'
       f'          </div>\n'
       f'          <p class="sw-bya-note" id="sw-a-note" aria-live="polite">{first["homes"]} adresses au bord de l’eau, code postal '
       f'{first["zip"]}{NB}: {first["where"]}. Temps calculés à 25 mph (40{NB}km/h) en eau libre.</p>')

home = read(HERE, "home.src.html")
for k, v in {**ICONS, "CHIPS": "\n".join(chips), "BYA": BYA}.items():
    if "{{" + k + "}}" not in home:
        sys.exit(f"home.src.html has no {{{{{k}}}}}")
    home = home.replace("{{" + k + "}}", v)
left = re.findall(r"\{\{\w+\}\}", home)
if left:
    sys.exit(f"home.src.html: unknown placeholders {left}")

# ---------- fr.js from sw.js ----------
JS = [
    ("SITE = 'https://solinesellsswfl.com';", "SITE = 'https://swflimmobilier.com';", 1),
    ("SITE + '/boat-time?address='", "SITE + '/temps-en-bateau?address='", 1),
    ("'<form name=\"swfl-boat-time-map\" class=\"sw-gate-form\">'", "'<form name=\"fr-boat-time-map\" class=\"sw-gate-form\">'", 1),
    ("log.setAttribute('name', 'swfl-boat-time-map');", "log.setAttribute('name', 'fr-boat-time-map');", 1),
    ("'<form name=\"swfl-homes-like-this\" class=\"sw-gate-form\">'", "'<form name=\"fr-homes-like-this\" class=\"sw-gate-form\">'", 1),
    ('aria-label="Close">', 'aria-label="Fermer">', 2),
    ("See the boat time and bridges", "Voir le temps en bateau et les ponts", 1),
    ("Add your email once, then check any address on the map from this device. Soline sees which homes you check, so she can help.",
     "Indiquez votre e-mail une fois, puis consultez n’importe quelle adresse de la carte depuis cet appareil. Soline voit les "
     "maisons que vous consultez, pour mieux vous aider.", 1),
    (">Email</label>", ">E-mail</label>", 2),
    ('Phone <span class="sw-opt">(optional)</span>', 'Téléphone <span class="sw-opt">(facultatif)</span>', 2),
    ("Text me about my search. Message and data rates may apply. Reply STOP to opt out. Consent is not required to work with me.",
     "Envoyez-moi des SMS au sujet de ma recherche. Des frais de messagerie et de données peuvent s’appliquer. Répondez STOP "
     "pour ne plus en recevoir. Ce consentement n’est pas requis pour travailler avec moi.", 1),
    (">Show boat time</button>", ">Voir le temps en bateau</button>", 1),
    ('Free, and no spam. <a href="/privacy">Privacy policy</a>',
     'Gratuit, sans spam. <a href="/politique-de-confidentialite">Politique de confidentialité</a>', 1),
    ("'Boat times unlocked for <b></b>. <button type=\"button\" class=\"sw-gate-reset\">Not you?</button>'",
     f"'Temps en bateau débloqués pour <b></b>. <button type=\"button\" class=\"sw-gate-reset\">Ce n’est pas vous{NNB}?</button>'", 1),
    ("'Homes like this one'", "'Des maisons comme celle-ci'", 2),
    ("'Soline will send you listings with a similar run to the Gulf as they come on the market.'",
     "'Soline vous enverra les biens avec un trajet similaire jusqu’au golfe, dès leur mise en vente.'", 1),
    ("'Send me homes like this'", "'Envoyez-moi des maisons similaires'", 2),
    ("'Soline will send you listings with a similar ride to open water as they come on the market.'",
     "'Soline vous enverra les biens avec un trajet similaire jusqu’à l’eau libre, dès leur mise en vente.'", 1),
    ("'Gulf-access homes nearby'", "'Des maisons avec accès au golfe à proximité'", 1),
    ("'This home is on a freshwater canal. Soline will send you listings nearby with a boat route to open water.'",
     "'Cette maison est sur un canal d’eau douce. Soline vous enverra des biens à proximité avec un accès en bateau à "
     "l’eau libre.'", 1),
    ("'Send me Gulf-access homes'", "'Envoyez-moi des maisons avec accès au golfe'", 1),
    ("'Gulf-access homes near ' + hreq.address + ' (this one is on a freshwater canal)'",
     "'Maisons avec accès au golfe près de ' + hreq.address + ' (celle-ci est sur un canal d’eau douce)'", 1),
    ("'Homes with a dock nearby'", "'Des maisons avec ponton à proximité'", 1),
    ("'This home faces the Gulf across the beach. Soline will send you listings nearby with a boat route to the Gulf.'",
     "'Cette maison donne sur le golfe, côté plage. Soline vous enverra des biens à proximité avec un accès au golfe en bateau.'", 1),
    ("'Send me homes with a dock'", "'Envoyez-moi des maisons avec ponton'", 1),
    ("'Ask Soline about this home'", "'Une question sur cette maison'", 1),
    ("'Soline will check this home’s route to the Gulf and get back to you.'",
     "'Soline vérifiera l’itinéraire de cette maison jusqu’au golfe et reviendra vers vous.'", 1),
    ("b: 'Ask Soline' }", "b: 'Demander à Soline' }", 1),
    ("var PRICES = ['Under $1M', '$1M to $2M', '$2M to $3M', '$3M to $5M', '$5M and up'];",
     f"var PRICES = ['Moins de 1{NB}M$', '1 à 2{NB}M$', '2 à 3{NB}M$', '3 à 5{NB}M$', '5{NB}M$ et plus'];", 1),
    ('Price range <span class="sw-opt">(optional)</span>', 'Budget <span class="sw-opt">(facultatif)</span>', 1),
    ('<option value="">Any</option>', '<option value="">Indifférent</option>', 2),
    ('Bedrooms <span class="sw-opt">(optional)</span>', 'Chambres <span class="sw-opt">(facultatif)</span>', 1),
    ("Done. Soline has your request.", "C’est noté. Soline a reçu votre demande.", 1),
    ("She’ll be in touch soon. Want to talk it through sooner?", f"Elle revient vers vous très vite. Envie d’en parler plus tôt{NNB}?", 1),
    ('<a class="sw-btn sw-gate-go" href="/book">Book a free call</a>',
     '<a class="sw-btn sw-gate-go" href="/rendez-vous">Prendre un rendez-vous gratuit</a>', 1),
    (">Back to the map</button>", ">Retour à la carte</button>", 1),
    ("el && el.value ? el.value : 'Any';", "el && el.value ? el.value : 'Indifférent';", 1),
    ("'Homes with a dock near ' + hreq.address + ' (this one is Gulf-front, no dock route)'",
     "'Maisons avec ponton près de ' + hreq.address + ' (celle-ci est en front de golfe, sans accès par canal)'", 1),
    ("'Check the route for ' + hreq.address + ' (not on the map yet)'",
     "'Vérifier l’itinéraire pour ' + hreq.address + ' (pas encore sur la carte)'", 1),
    ("'Homes like ' + hreq.address", "'Maisons comme ' + hreq.address", 1),
    ("(hreq.result ? ': ' + hreq.result : '')", f"(hreq.result ? '{NB}: ' + hreq.result : '')", 1),
    ("x.r ? x.a + ': ' + x.r : x.a", f"x.r ? x.a + '{NB}: ' + x.r : x.a", 1),
    ("w + '. Price: ' + pick('sw-h-price') + '. Bedrooms: ' + pick('sw-h-beds') + '.'",
     f"w + '. Budget{NB}: ' + pick('sw-h-price') + '. Chambres{NB}: ' + pick('sw-h-beds') + '.'", 1),
    ("form: 'Boat time unlock (SWFL)'", "form: 'Boat time unlock (FR)'", 1),
    ("form: 'Homes like this (SWFL)'", "form: 'Homes like this (FR)'", 1),
    ("'Pick one or more to see which areas fit.'", "'Choisissez un ou plusieurs critères pour voir les secteurs qui vous correspondent.'", 1),
    ("winners[0] + ' has everything you picked.'", "winners[0] + ' a tout ce que vous avez choisi.'", 1),
    ("'These areas have everything you picked.'", "'Ces secteurs ont tout ce que vous avez choisi.'", 1),
    ("'No area has all of these. ' + winners[0] + ' comes closest.'",
     "'Aucun secteur n’a tout cela. ' + winners[0] + ' s’en rapproche le plus.'", 1),
    ("'No single area has all of these. These come closest.'",
     "'Aucun secteur n’a tout cela à lui seul. Ceux-ci s’en rapprochent le plus.'", 1),
    ("'No area matches that yet.'", "'Aucun secteur ne correspond pour l’instant.'", 1),
    ("location.href = '/boat-time?address=' + encodeURIComponent(v);",
     "location.href = '/temps-en-bateau?address=' + encodeURIComponent(v);", 1),
    ("paused ? 'Pause the video' : 'Play the video'", "paused ? 'Mettre la vidéo en pause' : 'Lire la vidéo'", 1),
    ("set('sw-a-nobridge', g('nobridge') + '%');", f"set('sw-a-nobridge', g('nobridge') + '{NNB}%');", 1),
    ("canal ? 'Typical ride to open water' : 'Typical ride to the Gulf'",
     "canal ? 'Trajet typique jusqu’à l’eau libre' : 'Trajet typique jusqu’au golfe'", 1),
    ("canal ? 'Where most homes reach open water' : 'Where most homes reach the Gulf'",
     "canal ? 'Où la plupart des maisons rejoignent l’eau libre' : 'Où la plupart des maisons rejoignent le golfe'", 1),
    ("set('sw-a-note', g('homes') + ' waterfront addresses in ' + g('zip') + ': ' + g('where') + '.' +",
     f"set('sw-a-note', g('homes') + ' adresses au bord de l’eau, ' + (g('zip').indexOf(' ') > 0 ? 'codes postaux ' : "
     f"'code postal ') + g('zip') + '{NB}: ' + g('where') + '.' +", 1),
    ("(canal ? ' Times at 8 mph along the canals to open water.' : ' Times at 25 mph in open water.')",
     f"(canal ? ' Temps calculés à 8 mph (12,9{NB}km/h) dans les canaux jusqu’à l’eau libre.' : ' Temps calculés à 25 mph "
     f"(40{NB}km/h) en eau libre.')", 1),
    ("'sanibel': 'Sanibel or Captiva',", "'sanibel': 'Sanibel ou Captiva',", 1),
    ("'pine-island': 'Pine Island or Matlacha'", "'pine-island': 'Pine Island ou Matlacha'", 1),
    ("'How far is open water from your Cape Coral dock?'",
     f"'À combien de temps de l’eau libre est votre ponton à Cape Coral{NNB}?'", 1),
    (": 'How far is the Gulf from your ' + AREA_NAMES[area] + ' dock?';",
     f": 'À combien de temps du golfe est votre ponton à ' + AREA_NAMES[area] + '{NNB}?';", 1),
    ("var line = 'I’d like to talk about ' + params.get('address');", "var line = 'J’aimerais parler de ' + params.get('address');", 1),
    ("box.setAttribute('aria-label', 'Map of the areas');", "box.setAttribute('aria-label', 'Carte des secteurs');", 1),
    ("all.textContent = 'All areas';", "all.textContent = 'Tous les secteurs';", 1),
    ("zout.setAttribute('aria-label', 'Zoom out');", "zout.setAttribute('aria-label', 'Dézoomer');", 1),
    ("zin.setAttribute('aria-label', 'Zoom in');", "zin.setAttribute('aria-label', 'Zoomer');", 1),
    ("'Hold \\u2318 and scroll to zoom' : 'Hold Ctrl and scroll to zoom'",
     "'Maintenez \\u2318 et faites défiler pour zoomer' : 'Maintenez Ctrl et faites défiler pour zoomer'", 1),
    ("hint('Use two fingers to move the map')", "hint('Utilisez deux doigts pour déplacer la carte')", 1),
    ("' min to open water' + (params.get('exit') ? ', ' + params.get('exit') : '')",
     "' min jusqu’à l’eau libre' + (params.get('exit') ? ', ' + params.get('exit') : '')", 1),
    ("' min to the Gulf' + (params.get('exit') ? ' through ' + params.get('exit') : '')",
     "' min jusqu’au golfe' + (params.get('exit') ? ' par ' + params.get('exit') : '')", 1),
]
sw = read(SWFL, "sw.js")
# The French site has no /links or /open-house page: their code stays out of fr.js.
LINKS_START, LINKS_END = "  /* Soline's link page (/links", "  ready(function () {\n"
LINKS_CALL = "    var lk = d.querySelector('.sw-lk');\n    if (lk) linkPage(lk);\n\n"
for part in (LINKS_START, LINKS_END, LINKS_CALL):
    if sw.count(part) != 1:
        sys.exit(f"sw.js: expected 1 of {part!r}: update the links-page cut in build_fr.py")
sw = sw[:sw.index(LINKS_START)] + sw[sw.index(LINKS_END):]
sw = sw.replace(LINKS_CALL, "")
fr_js = ("/* GENERATED by fr/build_fr.py from swfl/sw.js, for swflimmobilier.com (French). Edit swfl/sw.js or the table in\n"
         "   fr/build_fr.py, then rerun the script; never edit this file. Comments below are the English originals. */\n"
         + replace_all(sw, JS, "sw.js"))
code = re.sub(r"/\*.*?\*/|//[^\n]*", "", fr_js, flags=re.S)
for leftover in ("swfl-", "solinesellsswfl", "/boat-time", "/book", "/privacy"):
    if leftover in code:
        sys.exit(f"fr.js still has {leftover!r} outside comments: add it to the table")

# ---------- subpages ----------
HEADER = home[home.index('  <header class="sw-nav">'):home.index("  </header>") + len("  </header>")]
FOOTER = home[home.index("  <footer"):home.index("  </footer>") + len("  </footer>")]


def to_home(part):
    part = part.replace('href="#haut"', 'href="/"').replace('href="#temps-en-bateau"', 'href="/temps-en-bateau"')
    return re.sub(r'href="#(\w[\w-]*)"', r'href="/#\1"', part)


HEADER, FOOTER = to_home(HEADER), to_home(FOOTER)
CONTACT = ("Soline Jellerson, REALTOR®, Premiere Plus Realty Co., 3409 Pelican Landing Pkwy #1, Bonita Springs, FL 34134, "
           "États-Unis, +1 (239) 412-9779, soline.jellerson@gmail.com")
UPDATED = "3 décembre 2026"
BOOKING = "https://go.agenticdesksolutions.com/widget/bookings/"
FR_CALENDAR = "soline-florida-consultation-fr"      # the "Consultation avec Soline" calendar in GHL
# The widget's language is a sub-account setting (English, for the English sites). ?lang=fr switches this embed only.
FR_CALENDAR_LANG = "?lang=fr"


def page(main, after=""):
    return f'<div class="sw sw-fr" lang="fr">\n\n{HEADER}\n\n  <main>\n{main}\n  </main>\n\n{FOOTER}\n</div>\n{after}'


def intro(h1, lead, extra=""):
    return (f'    <section class="sw-sub">\n      <div class="sw-wrap">\n        <h1 class="sw-h1">{h1}</h1>\n'
            f'        <p class="sw-lead" style="margin-top: 18px">{lead}</p>\n{extra}      </div>\n    </section>\n')


def legal(h1, first, sections):
    body = "".join(f"<h2>{h}</h2>" + "".join(f"<p>{p}</p>" for p in ps) for h, ps in sections)
    return (f'    <section class="sw-sec" style="padding-top: 64px">\n      <div class="sw-wrap sw-legal-body">\n'
            f'        <h1 class="sw-h2">{h1}</h1>\n        <p style="margin-top: 14px">{first}</p>\n        {body}\n'
            f'      </div>\n    </section>\n')


PAGES = {
    "temps-en-bateau.html": page(
        intro(f"À combien de temps du golfe est votre ponton{NNB}?",
              "Cherchez une adresse au bord de l’eau, de Boca Grande, Pine Island et Cape Coral jusqu’à Naples et Marco "
              "Island, pour voir son itinéraire. Votre e-mail débloque le temps en bateau, les zones de vitesse et chaque pont.") +
        '    <div class="sw-wrap" style="padding-bottom: 80px"><iframe id="scf-frame" class="sw-tool" '
        'src="https://ejellerson.github.io/southcapefl-canal-tool/fr/tool/" title="Temps en bateau jusqu’au golfe"></iframe></div>'),
    "rendez-vous.html": page(
        intro("Prendre rendez-vous avec Soline",
              "Un appel gratuit de 30 minutes pour parler d’achat ou de vente au bord de l’eau en Floride du Sud-Ouest. Par "
              "téléphone ou en vidéo, en français ou en anglais. Les horaires s’affichent à l’heure de votre appareil.") +
        f'    <div class="sw-wrap" style="padding-bottom: 80px"><iframe src="{BOOKING}{FR_CALENDAR}{FR_CALENDAR_LANG}" class="sw-book-frame" '
        'title="Prendre rendez-vous avec Soline" scrolling="no" id="sw-book-frame"></iframe></div>',
        '<script src="https://go.agenticdesksolutions.com/js/form_embed.js" type="text/javascript"></script>\n'),
    "politique-de-confidentialite.html": page(legal(
        "Politique de confidentialité",
        f"Dernière mise à jour{NB}: {UPDATED}. Cette politique explique ce que swflimmobilier.com recueille et comment ces "
        "informations sont utilisées.", [
            ("Ce que nous recueillons", [
                f"Quand vous remplissez un formulaire, nous recueillons ce que vous saisissez{NB}: votre nom, votre e-mail, votre "
                "numéro de téléphone, l’adresse d’un bien et votre message. Quand vous utilisez la carte des temps en bateau avec "
                "votre e-mail, nous enregistrons aussi les adresses que vous consultez, pour que Soline puisse vous aider. Comme la "
                "plupart des sites, nous recueillons aussi des données d’utilisation de base, comme les pages consultées et le type "
                "d’appareil, au moyen de cookies et d’outils similaires."]),
            ("Comment nous les utilisons", [
                "Pour répondre à vos questions, vous envoyer les estimations et les biens que vous demandez, organiser des visites "
                "et améliorer le site. Nous ne vendons pas vos informations personnelles."]),
            ("SMS", [
                "Si vous cochez la case pour recevoir des SMS, Soline Jellerson peut vous écrire au sujet de votre recherche ou de "
                "votre bien. La fréquence des messages varie. Des frais de messagerie et de données peuvent s’appliquer. Répondez "
                "STOP pour ne plus en recevoir ou HELP pour obtenir de l’aide. Ce consentement n’est la condition d’aucun achat ni "
                "d’aucun service.",
                "Aucune information mobile ne sera partagée avec des tiers ou des sociétés affiliées à des fins de marketing ou de "
                "promotion. Les données d’inscription aux SMS et votre consentement ne sont jamais partagés avec des tiers."]),
            ("Avec qui nous les partageons", [
                "Les prestataires qui font fonctionner ce site, notre base de clients et l’envoi des e-mails et des SMS, "
                "uniquement pour fournir ces services. Nous pouvons aussi partager des informations lorsque la loi l’exige."]),
            ("Vos choix", [
                "Vous pouvez vous désabonner des e-mails grâce au lien présent dans chacun d’eux, arrêter les SMS en répondant "
                "STOP, ou nous demander l’accès à vos informations, leur correction ou leur suppression en nous contactant. Vous "
                "pouvez aussi vous opposer à leur utilisation pour vous envoyer des biens ou des nouvelles."]),
            ("Contact", [CONTACT]),
        ])),
    "mentions-legales.html": page(legal(
        "Mentions légales et conditions d’utilisation",
        f"Dernière mise à jour{NB}: {UPDATED}. En utilisant swflimmobilier.com, vous acceptez ces conditions.", [
            ("Informations sur les biens", [
                "Les détails des biens proviennent du MLS, le service d’annonces partagé entre agents, et d’autres sources. Ils "
                "sont jugés fiables mais pas garantis, et peuvent changer ou être retirés sans préavis. Vérifiez tout détail qui "
                "compte pour vous avant de vous y fier."]),
            ("Temps en bateau et tirant d’air sous les ponts", [
                "Les temps en bateau sont des estimations le long d’un itinéraire qui passe par une passe balisée jusqu’au golfe. "
                f"Ils suivent les zones de vitesse de protection des lamantins fixées par l’État{NB}: 5{NB}mph (8{NB}km/h) en "
                f"zone de vitesse minimale, 8{NB}mph (12,9{NB}km/h) en zone de vitesse lente et dans les canaux sans zone "
                "affichée, la limite affichée dans les zones plus rapides, et la vitesse de croisière que vous choisissez en eau "
                "libre. Quand une zone change selon la saison, ils retiennent la saison la plus rapide. Ils ne tiennent pas compte des marées, de la météo, du trafic ni des arrêts, et les zones locales et les "
                "panneaux peuvent être plus stricts.",
                "Les hauteurs libres sous les ponts proviennent du National Bridge Inventory quand il en publie une, en général "
                "mesurée au niveau moyen des pleines mers, et elles sont plus basses à marée haute. Mesurez votre bateau et "
                "vérifiez la profondeur d’eau avant d’acheter."]),
            ("Pas de conseil professionnel", [
                "Rien sur ce site ne constitue un conseil juridique, fiscal, d’assurance ou financier. Pour ces questions, "
                "adressez-vous au professionnel compétent."]),
            ("Liens", ["Les liens vers d’autres sites sont fournis pour votre commodité. Nous ne sommes pas responsables de "
                       "leur contenu."]),
            ("Agence", ["Soline Jellerson est agente immobilière agréée chez Premiere Plus Realty Co. Equal Housing Opportunity."]),
            ("Contact", [CONTACT]),
        ])),
    "accessibilite.html": page(legal(
        "Accessibilité", "Nous voulons que chacun puisse utiliser swflimmobilier.com.", [
            ("Notre démarche", [
                f"Nous visons le niveau AA des règles pour l’accessibilité des contenus web (WCAG) 2.1{NB}: un contraste lisible, "
                "la navigation au clavier, des formulaires étiquetés, des textes de remplacement pour les images et le respect "
                "des réglages qui réduisent les animations."]),
            (f"Besoin d’aide{NNB}?", [
                "Si une partie du site est difficile à utiliser, ou si vous souhaitez une information sous une autre forme, "
                "contactez Soline au +1 (239) 412-9779 ou à soline.jellerson@gmail.com, elle vous aidera."]),
        ])),
}

# ---------- the boat-time map, tool/index.html, from swfl/tool/index.html ----------
KMH = "Math.round({} * 1.609344)"
# Cape Coral's answers on the map (canalHtml, its locked view, its line in Soline's notes), whole: they come first in
# TOOL, before the entries below whose strings they share (the badge, "Bridges to pass under", ...)
CAPE_ANSWER = ("""  // a Cape Coral home, as the Cape Coral map shows it: by canal to open water at the canal speed
  function canalHtml(i, s, addr) {
    if (s === 0 || s === 4) {
      var on = s === 4, meters = on ? 0 : homeMeters(i), info = on ? { list: [], low: 0, unknown: 0 } : routeBridgeInfo(i), nb = info.list.length;
      return '<p class="scf-kicker">Boat time to open water</p>' +
        '<p class="scf-big"><span>' + (on ? "0" : fmtMin(homeMinutes(i))) + "</span><small>min</small></p>" +
        '<p class="scf-where">' + (on ? addr + " sits right on " + esc(theExit(i)) + ". No canal run at all." : "From " + addr + " to " + esc(theExit(i)) + ".") + "</p>" +
        (nb === 0 ? '<span class="scf-badge">No bridges: sailboat access</span>' : "") +
        '<dl class="scf-facts"><div><dt>Canal distance</dt><dd>' + (on ? "0 mi" : fmtMiles(meters)) + "</dd></div>" +
        "<div><dt>Bridges to pass under</dt><dd>" + (nb === 0 ? "None" : nb) + "</dd></div>" +
        (nb > 0 ? "<div><dt>" + (info.unknown ? "Lowest listed clearance" : "Lowest clearance") + "</dt><dd>" + (info.low ? fmtClr(info.low) : "Not listed") + "</dd></div>" : "") + "</dl>" +
        '<p class="scf-body">Cape Coral times run from the dock to open water, at ' + D.canal.mph + " mph along the canals.</p>" +
        (nb > 0 ? '<p class="scf-h3">Bridges on the way out</p>' + bridgeList(info, "Not listed") +
          '<p class="scf-body">' + (info.unknown ? "Some crossings have no published clearance. " : "") +
          "Clearances are City figures, typically at mean high water, and shrink at high tide. Measure your boat before you buy.</p>" : "") +
        ctaHtml(i, "Find homes like this", "Get new listings with a similar ride to open water.");
    }
    if (s === 2) return '<p class="scf-kicker">Freshwater canal</p><p class="scf-big" style="font-size:2.2rem">No Gulf access</p>' +
      '<p class="scf-where">' + addr + " is on a freshwater canal.</p>" +
      '<p class="scf-body">Weirs separate the freshwater canals from the salt canals, so a boat cannot reach open water from this dock. Great for kayaks and paddleboards.</p>' +
      ctaHtml(i, "Find Gulf-access homes", "Get listings with a real route to open water.");
    return '<p class="scf-kicker">Route not mapped yet</p><p class="scf-where">' + addr + " is on a salt canal, but we could not trace a boat route from it yet.</p>" +
      '<p class="scf-body">A bridge, lock or culvert may block the way, or our map is missing a link. Ask and we will check it for you.</p>' +
      ctaHtml(i, "Ask about this home", "");
  }
""",
               """  // a Cape Coral home, as the Cape Coral map shows it: by canal to open water at the canal speed
  function canalHtml(i, s, addr) {
    if (s === 0 || s === 4) {
      var on = s === 4, meters = on ? 0 : homeMeters(i), info = on ? { list: [], low: 0, unknown: 0 } : routeBridgeInfo(i), nb = info.list.length;
      return '<p class="scf-kicker">Temps en bateau jusqu’à l’eau libre</p>' +
        '<p class="scf-big"><span>' + (on ? "0" : fmtMin(homeMinutes(i))) + "</span><small>min</small></p>" +
        '<p class="scf-where">' + (on ? addr + " donne directement sur " + esc(theExit(i)) + ". Aucun trajet par les canaux." : "De " + addr + " jusqu’à " + esc(theExit(i)) + ".") + "</p>" +
        (nb === 0 ? '<span class="scf-badge">Aucun pont\\u00a0: accessible aux voiliers</span>' : "") +
        '<dl class="scf-facts"><div><dt>Distance par les canaux</dt><dd>' + (on ? "0\\u00a0km" : fmtMiles(meters)) + "</dd></div>" +
        "<div><dt>Ponts à franchir</dt><dd>" + (nb === 0 ? "Aucun" : nb) + "</dd></div>" +
        (nb > 0 ? "<div><dt>" + (info.unknown ? "Hauteur libre minimale indiquée" : "Hauteur libre minimale") + "</dt><dd>" + (info.low ? fmtClr(info.low) : "Non indiquée") + "</dd></div>" : "") + "</dl>" +
        '<p class="scf-body">À Cape Coral, les temps vont du ponton jusqu’à l’eau libre, à ' + String(D.canal.mph).replace(".", ",") + "\\u00a0mph (" + String(Math.round(D.canal.mph * 16.09344) / 10).replace(".", ",") + "\\u00a0km/h) le long des canaux.</p>" +
        (nb > 0 ? '<p class="scf-h3">Les ponts jusqu’à l’eau libre</p>' + bridgeList(info, "Non indiquée") +
          '<p class="scf-body">' + (info.unknown ? "Certains passages n’ont pas de hauteur libre publiée. " : "") +
          "Les hauteurs libres sont celles de la ville, en général au niveau moyen des pleines mers, et diminuent à marée haute. Mesurez votre bateau avant d’acheter.</p>" : "") +
        ctaHtml(i, "Des maisons comme celle-ci", "Recevez les nouveaux biens avec un trajet similaire jusqu’à l’eau libre.");
    }
    if (s === 2) return '<p class="scf-kicker">Canal d’eau douce</p><p class="scf-big" style="font-size:2.2rem">Sans accès au golfe</p>' +
      '<p class="scf-where">' + addr + " est sur un canal d’eau douce.</p>" +
      '<p class="scf-body">Des barrages séparent les canaux d’eau douce des canaux salés\\u00a0: un bateau ne peut pas rejoindre l’eau libre depuis ce ponton. Idéal pour le kayak et le paddle.</p>' +
      ctaHtml(i, "Des maisons avec accès au golfe", "Recevez des biens avec un vrai accès à l’eau libre.");
    return '<p class="scf-kicker">Itinéraire pas encore tracé</p><p class="scf-where">' + addr + " est sur un canal salé, mais nous n’avons pas encore pu tracer d’itinéraire en bateau.</p>" +
      '<p class="scf-body">Un pont, une écluse ou une buse bloque peut-être le passage, ou il manque un lien sur notre carte. Demandez-nous, nous vérifierons pour vous.</p>' +
      ctaHtml(i, "Poser une question sur cette maison", "");
  }
""")
CAPE_LOCKED = ("""      ? '<p class="scf-kicker">Route to open water</p>' +
        '<p class="scf-where">From ' + esc(fullAddr(i)) + " to " + esc(theExit(i)) + ".</p>" +
        '<dl class="scf-facts"><div><dt>Boat time</dt><dd>' + bar("4.5em") + "</dd></div>" +
        "<div><dt>Canal distance</dt><dd>" + bar("3em") + "</dd></div>" +
        "<div><dt>Bridges to pass under</dt><dd>" + bar("2em") + "</dd></div></dl>"
""",
               """      ? '<p class="scf-kicker">Itinéraire jusqu’à l’eau libre</p>' +
        '<p class="scf-where">De ' + esc(fullAddr(i)) + " jusqu’à " + esc(theExit(i)) + ".</p>" +
        '<dl class="scf-facts"><div><dt>Temps en bateau</dt><dd>' + bar("4.5em") + "</dd></div>" +
        "<div><dt>Distance par les canaux</dt><dd>" + bar("3em") + "</dd></div>" +
        "<div><dt>Ponts à franchir</dt><dd>" + bar("2em") + "</dd></div></dl>"
""")
CAPE_SUMMARY = ("""    if (isCanal(i)) {
      if (s === 2) return "freshwater canal, no Gulf access";
      if (s === 3) return "salt canal, route not mapped";
      if (s === 4) return "on open water (" + exitName(i) + "), no canal run";
      var ci = routeBridgeInfo(i), cn = ci.list.length;
      return fmtMin(homeMinutes(i)) + " min to open water (" + exitName(i) + ") at " + D.canal.mph + " mph, " +
        (cn ? cn + " bridge" + (cn > 1 ? "s" : "") + (ci.low ? ", lowest " + plainClr(ci.low) : "") : "no bridges");
    }
""",
                """    if (isCanal(i)) {
      if (s === 2) return "canal d’eau douce, sans accès au golfe";
      if (s === 3) return "canal salé, itinéraire non tracé";
      if (s === 4) return "sur l’eau libre (" + exitName(i) + "), sans trajet par les canaux";
      var ci = routeBridgeInfo(i), cn = ci.list.length;
      return fmtMin(homeMinutes(i)) + " min jusqu’à l’eau libre (" + exitName(i) + ") à " + String(D.canal.mph).replace(".", ",") + " mph, " +
        (cn ? cn + " pont" + (cn > 1 ? "s" : "") + (ci.low ? ", le plus bas à " + plainClr(ci.low) : "") : "aucun pont");
    }
""")
TOOL = [
    CAPE_ANSWER + (1,), CAPE_LOCKED + (1,), CAPE_SUMMARY + (1,),
    ('<html lang="en">', '<html lang="fr">', 1),
    ("<title>Boat Time to the Gulf | Southwest Florida Waterfront Map</title>",
     "<title>Temps en bateau jusqu’au golfe | Carte du Sud-Ouest de la Floride</title>", 1),
    ('content="Enter a waterfront address from Boca Grande, Pine Island and Cape Coral to Naples and Marco Island and watch its '
     'boat route out, with the speed zones and every bridge."',
     'content="Entrez une adresse au bord de l’eau, de Boca Grande, Pine Island et Cape Coral jusqu’à Naples et Marco Island, et '
     'suivez son itinéraire en bateau, avec les zones de vitesse et chaque pont."', 1),
    ('<link rel="canonical" href="https://solinesellsswfl.com/boat-time">',
     '<link rel="canonical" href="https://swflimmobilier.com/temps-en-bateau">', 1),
    ('<h1 class="scf-title">How far is the Gulf from your dock?</h1>',
     f'<h1 class="scf-title">À combien de temps du golfe est votre ponton{NNB}?</h1>', 1),
    ("Enter a waterfront address from Boca Grande, Pine Island and Cape Coral to Naples and Marco Island, and watch the boat "
     "route through the pass to the Gulf. In Cape Coral, the route runs to open water at 8 mph.",
     "Entrez une adresse au bord de l’eau, de Boca Grande, Pine Island et Cape Coral jusqu’à Naples et Marco Island, et suivez "
     f"l’itinéraire en bateau par la passe jusqu’au golfe. À Cape Coral, l’itinéraire mène à l’eau libre, à 8{NB}mph "
     f"(12,9{NB}km/h).", 1),
    ('for="scf-addr">Waterfront address</label>', 'for="scf-addr">Adresse au bord de l’eau</label>', 1),
    ('placeholder="e.g. 1234 Gordon Dr"', 'placeholder="ex. 1234 Gordon Dr"', 1),
    ('aria-label="Matching addresses"', 'aria-label="Adresses correspondantes"', 1),
    ('type="submit">Show route</button>', 'type="submit">Voir l’itinéraire</button>', 1),
    ("Or tap the map to zoom in, then tap a home.", "Ou touchez la carte pour zoomer, puis touchez une maison.", 1),
    ('aria-label="Map of Southwest Florida waterways"', 'aria-label="Carte des voies d’eau du Sud-Ouest de la Floride"', 1),
    ('type="button" hidden>Whole map</button>', 'type="button" hidden>Toute la carte</button>', 1),
    ('aria-label="Zoom in">', 'aria-label="Zoomer">', 1),
    ('aria-label="Zoom out">', 'aria-label="Dézoomer">', 1),
    ("<span>Loading the map</span>", "<span>Chargement de la carte</span>", 1),
    ("<p>Boat time to the Gulf</p>", "<p>Temps en bateau jusqu’au golfe</p>", 1),
    ("Estimates only. Times follow the state’s manatee speed zones: 5 mph at idle speed, 8 mph at slow speed and in canals "
     "with no posted zone, the posted limit in 20 to 30 mph zones, and your cruising speed in open water. Where a zone changes "
     "with the season, the times use its faster season. They leave out tides, weather, traffic and stops. Routes use the "
     "maintained passes only, so Big Hickory Pass, Blind Pass, Clam Pass, Little Marco Pass and Hurricane Pass are left out, "
     "and they cross the Sanibel Causeway under its tall A span. "
     "Local zones and posted signs can be stricter. In Cape Coral, times run from the dock through the canals to the first "
     "open water at 8 mph. Bridge clearances come from the National Bridge Inventory where it publishes one, and in Cape "
     "Coral from the City of Cape Coral bridge inventory, typically at mean high water. Check the water depth and measure your "
     "boat before you buy. Map data: OpenStreetMap contributors, Florida Fish and Wildlife Conservation Commission, the "
     "National Bridge Inventory, the City of Cape Coral, Lee County and the Collier County Property Appraiser.",
     f"Estimations seulement. Les temps suivent les zones de vitesse de protection des lamantins fixées par l’État{NB}: "
     f"5{NB}mph (8{NB}km/h) en zone de vitesse minimale, 8{NB}mph (12,9{NB}km/h) en zone de vitesse lente et dans les "
     "canaux sans zone affichée, la limite affichée dans les zones de 20 à 30 mph, et votre vitesse de croisière en eau libre. "
     "Quand une zone change selon la saison, les temps retiennent la saison la plus rapide. Ils ne tiennent pas compte des "
     "marées, de la météo, du trafic ni des arrêts. Les itinéraires n’empruntent que les passes entretenues, ce qui exclut "
     "Big Hickory Pass, Blind Pass, Clam Pass, Little Marco Pass et Hurricane Pass, et passent sous la travée A, la plus "
     "haute, du Sanibel Causeway. Les zones locales et les panneaux peuvent "
     "être plus stricts. À Cape Coral, les temps vont du ponton jusqu’à la première eau libre par les canaux, à "
     f"8{NB}mph (12,9{NB}km/h). Les hauteurs libres sous les ponts proviennent du National Bridge Inventory quand il en "
     "publie une, et à Cape Coral de l’inventaire des ponts de la ville, en général au niveau moyen des pleines mers. "
     "Vérifiez la profondeur d’eau et mesurez votre bateau avant d’acheter. "
     f"Données{NB}: contributeurs d’OpenStreetMap, Florida Fish and Wildlife Conservation Commission, National Bridge "
     "Inventory, ville de Cape Coral, comté de Lee et Collier County Property Appraiser.", 1),
    ('dataUrl: "swfl.json",', 'dataUrl: "../../swfl/tool/swfl.json",', 1),
    ('signupUrl: "https://solinesellsswfl.com/#talk",', 'signupUrl: "https://swflimmobilier.com/#contact",', 1),
    ('siteUrl: "https://solinesellsswfl.com/boat-time",', 'siteUrl: "https://swflimmobilier.com/temps-en-bateau",', 1),
    ('var CLASS_LABEL = ["Idle-speed zone", "Slow-speed zone", "Canals with no posted zone", "20 mph zone", "25 mph zone",\n'
     '                     "Marked channel, 30 mph zone", "Open water, no posted zone"];',
     'var CLASS_LABEL = ["Zone de vitesse minimale", "Zone de vitesse lente", "Canaux sans zone affichée", "Zone à 20 mph",\n'
     '                     "Zone à 25 mph", "Chenal balisé, zone à 30 mph", "Eau libre, sans zone affichée"];', 1),
    ('function exitName(i) {\n'
     '    var o = D.homes.o[i]; if (o !== undefined) return D.names[o];\n'
     '    var v = D.homes.v[i], p = v >= 0 ? D.pass[v] : -1; return p >= 0 ? D.names[p] : isCanal(i) ? "open water" : "the Gulf";\n'
     '  }',
     '// French: "San Carlos Bay" reads "la baie de San Carlos", "Caloosahatchee River" "la rivière Caloosahatchee"; "X over the\n'
     '  // Y canal / river" reads "X sur le / la Y"\n'
     '  function frExit(n) { return / Bay$/.test(n) ? "la baie de " + n.replace(/ Bay$/, "") : / River$/.test(n) ? "la rivière " + n.replace(/ River$/, "") : n; }\n'
     '  function frBridge(n) { return n.replace(/ over the (.*)$/, function (m, w) { return (/canal$/i.test(w) ? " sur le " : " sur la ") + w; }).replace(/ over /, " sur "); }\n'
     '  function exitName(i) {\n'
     '    var o = D.homes.o[i]; if (o !== undefined) return frExit(D.names[o]);\n'
     '    var v = D.homes.v[i], p = v >= 0 ? D.pass[v] : -1; return p >= 0 ? frExit(D.names[p]) : isCanal(i) ? "l’eau libre" : "le golfe";\n'
     '  }', 1),
    ('function fmtClr(inches) { return Math.floor(inches / 12) + "′" + (inches % 12) + "″"; }',
     'function fmtClr(inches) { return (inches * 0.0254).toFixed(1).replace(".", ",") + "\\u00a0m (" + Math.floor(inches / 12) + "′" + (inches % 12) + "″)"; }', 1),
    ("function plainClr(inches) { return Math.floor(inches / 12) + \"'\" + (inches % 12) + '\"'; }",
     "function plainClr(inches) { return (inches * 0.0254).toFixed(1).replace(\".\", \",\") + \" m (\" + Math.floor(inches / 12) + \"'\" + (inches % 12) + '\")'; }", 1),
    ('var item = { name: b[3] || (b[4] ? "Footbridge" : "Road bridge"), clr: b[2], foot: !!b[4] };',
     'var item = { name: b[3] ? frBridge(b[3]) : (b[4] ? "Passerelle" : "Pont routier"), clr: b[2], foot: !!b[4] };', 1),
    ('function fmtMiles(m) { var mi = m / 1609.344; return (mi < 10 ? mi.toFixed(1) : Math.round(mi)) + " mi"; }',
     'function fmtMiles(m) { var km = m / 1000; return (km < 10 ? km.toFixed(1).replace(".", ",") : Math.round(km)) + "\\u00a0km"; }', 1),
    ('(name ? esc(name) : "Boca Grande to Goodland, one map")', '(name ? esc(name) : "De Boca Grande à Goodland, une seule carte")', 1),
    ('? "Enter " + esc(AREAS[area][3]) + " waterfront address above, or zoom in and tap a home, to see its route to the Gulf. '
     'Each waterway is shaded by its boat time, darker means a longer ride."',
     '? "Entrez ci-dessus une adresse au bord de l’eau " + esc(AREAS[area][3]) + ", ou zoomez et touchez une maison, pour voir '
     'son itinéraire jusqu’au golfe. Chaque voie d’eau est teintée selon son temps en bateau\\u00a0: plus c’est foncé, plus le '
     'trajet est long."', 1),
    (': "Each waterway is shaded by its boat time to the Gulf, darker means a longer ride. In Cape Coral, the shading is the '
     'time to open water at 8 mph. Search an address, or zoom in and tap a home to see its exact route.")',
     ': "Chaque voie d’eau est teintée selon son temps en bateau jusqu’au golfe\\u00a0: plus c’est foncé, plus le trajet est '
     'long. À Cape Coral, la teinte indique le temps jusqu’à l’eau libre, à 8\\u00a0mph. Cherchez une adresse, ou zoomez et '
     'touchez une maison pour voir son itinéraire exact.")', 1),
    ("' Your email unlocks the boat time, the speed zones and every bridge.'",
     "' Votre e-mail débloque le temps en bateau, les zones de vitesse et chaque pont.'", 1),
    ("<span>Your cruising speed in open water</span>", "<span>Votre vitesse de croisière en eau libre</span>", 1),
    ('">" + m + " mph</option>"', f'">" + m + "\\u00a0mph (" + {KMH.format("m")} + "\\u00a0km/h)</option>"', 1),
    ("'<p class=\"scf-kicker\">Boat time to the Gulf</p>'", "'<p class=\"scf-kicker\">Temps en bateau jusqu’au golfe</p>'", 1),
    ("'<p class=\"scf-where\">From ' + addr + \" through \" + esc(exitName(i)) + \" to the Gulf.</p>\"",
     "'<p class=\"scf-where\">De ' + addr + \" jusqu’au golfe par \" + esc(exitName(i)) + \".</p>\"", 1),
    ("'<span class=\"scf-badge\">No bridges: sailboat access</span>'",
     "'<span class=\"scf-badge\">Aucun pont\\u00a0: accessible aux voiliers</span>'", 1),
    ("<div><dt>Open water</dt><dd>' + (om < 0.5 ? \"At the dock\" : fmtMin(om) + \" min\")",
     "<div><dt>Eau libre</dt><dd>' + (om < 0.5 ? \"Dès le ponton\" : fmtMin(om) + \" min\")", 1),
    ('"<div><dt>Bridges to pass under</dt><dd>" + (nb === 0 ? "None" : nb)', '"<div><dt>Ponts à franchir</dt><dd>" + (nb === 0 ? "Aucun" : nb)', 1),
    ('"<div><dt>Lowest clearance</dt><dd>" + (info.low ? fmtClr(info.low) : "Not published")',
     '"<div><dt>Hauteur libre minimale</dt><dd>" + (info.low ? fmtClr(info.low) : "Non publiée")', 1),
    ("'<p class=\"scf-h3\">How the time adds up</p><ul class=\"scf-rows\" aria-label=\"Route by speed zone\">'",
     "'<p class=\"scf-h3\">Le détail du temps</p><ul class=\"scf-rows\" aria-label=\"Itinéraire par zone de vitesse\">'", 1),
    ('fmtMiles(r.meters) + " at " + speedMph(r.k) + " mph</small>',
     'fmtMiles(r.meters) + " à " + String(speedMph(r.k)).replace(".", ",") + "\\u00a0mph</small>', 1),
    ("'<p class=\"scf-h3\">Bridges on the way out</p>'", "'<p class=\"scf-h3\">Les ponts jusqu’au golfe</p>'", 1),
    ('"The state publishes no clearance for some of these bridges. "', '"L’État ne publie pas de hauteur libre pour certains de ces ponts. "', 1),
    ('"Clearances are usually at mean high water and shrink at high tide. Measure your boat before you buy.</p>"',
     '"Les hauteurs libres sont en général mesurées au niveau moyen des pleines mers et diminuent à marée haute. Mesurez votre '
     'bateau avant d’acheter.</p>"', 1),
    ('ctaHtml(i, "Find homes like this", "Get new listings with a similar run to the Gulf.")',
     'ctaHtml(i, "Des maisons comme celle-ci", "Recevez les nouveaux biens avec un trajet similaire jusqu’au golfe.")', 1),
    ("'<p class=\"scf-kicker\">On the Gulf</p><p class=\"scf-big\" style=\"font-size:2.2rem\">Gulf-front</p>'",
     "'<p class=\"scf-kicker\">Sur le golfe</p><p class=\"scf-big\" style=\"font-size:2.2rem\">Front de golfe</p>'", 1),
    ('addr + " faces the Gulf across the beach.</p>"', 'addr + " donne sur le golfe, côté plage.</p>"', 1),
    ("There is no canal or dock route from this lot. Boaters keep their boat at a nearby marina or launch from a ramp.",
     "Ce terrain n’a ni canal ni ponton menant au golfe. Les plaisanciers gardent leur bateau dans une marina proche ou le "
     "mettent à l’eau depuis une rampe.", 1),
    ('ctaHtml(i, "Find homes with a dock", "Get listings with a boat route to the Gulf.")',
     'ctaHtml(i, "Des maisons avec ponton", "Recevez des biens avec un accès au golfe en bateau.")', 1),
    ("'<p class=\"scf-kicker\">Route not mapped</p><p class=\"scf-where\">' + addr + \" is on tidal water, but we could not trace "
     "a boat route to the Gulf from it.</p>\"",
     "'<p class=\"scf-kicker\">Itinéraire non tracé</p><p class=\"scf-where\">' + addr + \" est sur une eau de marée, mais nous "
     "n’avons pas pu tracer d’itinéraire en bateau jusqu’au golfe.</p>\"", 1),
    ("This water may reach the Gulf only through a pass boats cannot use, such as Clam Pass, or our map is missing a link. Ask "
     "and we will check it for you.",
     "Cette eau ne rejoint peut-être le golfe que par une passe non navigable, comme Clam Pass, ou il manque un passage sur "
     "notre carte. Demandez-nous, nous vérifierons pour vous.", 1),
    ('ctaHtml(i, "Ask about this home", "")', 'ctaHtml(i, "Poser une question sur cette maison", "")', 1),
    ('"Signup is not connected in this preview yet."', '"L’inscription n’est pas encore reliée dans cet aperçu."', 1),
    ('"Map of the boat route from " + fullAddr(i) + " through " + exitName(i) + " to the Gulf, about " + fmtMin(homeMinutes(i)) + '
     '" minutes." : "Map showing " + fullAddr(i) + "."',
     '"Carte de l’itinéraire en bateau de " + fullAddr(i) + " jusqu’au golfe par " + exitName(i) + ", environ " + '
     'fmtMin(homeMinutes(i)) + " minutes." : "Carte montrant " + fullAddr(i) + "."', 1),
    ("<span class=\"scf-sr\">Locked</span>", "<span class=\"scf-sr\">Verrouillé</span>", 1),
    ("'<p class=\"scf-kicker\">Route to the Gulf</p>'", "'<p class=\"scf-kicker\">Itinéraire jusqu’au golfe</p>'", 1),
    ("'<p class=\"scf-where\">From ' + esc(fullAddr(i)) + \" through \" + esc(exitName(i)) + \" to the Gulf.</p>\"",
     "'<p class=\"scf-where\">De ' + esc(fullAddr(i)) + \" jusqu’au golfe par \" + esc(exitName(i)) + \".</p>\"", 1),
    ("'<dl class=\"scf-facts\"><div><dt>Boat time</dt><dd>'", "'<dl class=\"scf-facts\"><div><dt>Temps en bateau</dt><dd>'", 1),
    ('"<div><dt>Open water</dt><dd>" + bar("3em")', '"<div><dt>Eau libre</dt><dd>" + bar("3em")', 1),
    ('"<div><dt>Bridges to pass under</dt><dd>" + bar("2em")', '"<div><dt>Ponts à franchir</dt><dd>" + bar("2em")', 1),
    ('"<div><dt>Speed zones</dt><dd>" + bar("3.5em")', '"<div><dt>Zones de vitesse</dt><dd>" + bar("3.5em")', 1),
    ('LOCK + "See boat time and bridges</a>"', 'LOCK + "Voir le temps en bateau et les ponts</a>"', 1),
    ("'<p class=\"scf-ctanote\">Free. Add your email once, then check any address on the map.</p>'",
     "'<p class=\"scf-ctanote\">Gratuit. Indiquez votre e-mail une fois, puis consultez n’importe quelle adresse de la carte.</p>'", 1),
    ('"Map of the boat route from " + fullAddr(i) + " through " + exitName(i) + " to the Gulf.");',
     '"Carte de l’itinéraire en bateau de " + fullAddr(i) + " jusqu’au golfe par " + exitName(i) + ".");', 1),
    ('if (s === 1) return "Gulf-front, no dock route";', 'if (s === 1) return "Front de golfe, sans accès par canal";', 1),
    ('if (s === 3) return "tidal water, route not mapped";', 'if (s === 3) return "eau de marée, itinéraire non tracé";', 1),
    ('return fmtMin(homeMinutes(i)) + " min to the Gulf through " + exitName(i) + " at " + cruise + " mph cruise, open water in " +\n'
     '      (om < 0.5 ? "0" : fmtMin(om)) + " min, " +\n'
     '      (nb ? nb + " bridge" + (nb > 1 ? "s" : "") + (info.low ? ", lowest " + plainClr(info.low) : "") : "no bridges");',
     'return fmtMin(homeMinutes(i)) + " min jusqu’au golfe par " + exitName(i) + " à " + cruise + " mph en croisière, eau libre en " +\n'
     '      (om < 0.5 ? "0" : fmtMin(om)) + " min, " +\n'
     '      (nb ? nb + " pont" + (nb > 1 ? "s" : "") + (info.low ? ", le plus bas à " + plainClr(info.low) : "") : "aucun pont");', 1),
    ('aria-label="Bridges on this route, from the dock out"', 'aria-label="Ponts sur cet itinéraire, du ponton vers le golfe"', 1),
    ('"<small>Footbridge</small>"', '"<small>Passerelle</small>"', 1),
    ('(it.clr > 0 ? fmtClr(it.clr) : missing || "Not published")', '(it.clr > 0 ? fmtClr(it.clr) : missing || "Non publiée")', 1),
    ("'<em class=\"scf-tag\">Lowest</em>'", "'<em class=\"scf-tag\">Le plus bas</em>'", 1),
    ('labels = ["Under " + b[0] + " min", b[0] + " to " + b[1], b[1] + " to " + b[2], b[2] + " to " + b[3], b[3] + "+ min"];',
     'labels = ["Moins de " + b[0] + " min", b[0] + " à " + b[1], b[1] + " à " + b[2], b[2] + " à " + b[3], b[3] + " min et plus"];', 1),
    ('(D && D.canal.mph ? "Fresh water, no Gulf access" : "Lake or pond, no boat access")',
     '(D && D.canal.mph ? "Eau douce, sans accès au golfe" : "Lac ou étang, sans accès en bateau")', 1),
    ("'<li><span class=\"scf-sw scf-bridge\"></span>Bridge on a route</li>'", "'<li><span class=\"scf-sw scf-bridge\"></span>Pont sur un itinéraire</li>'", 1),
    ('"Boat time to the Gulf, at " + cruise + " mph in open water" +\n'
     '      (D && D.canal.mph ? " (Cape Coral: to open water at " + D.canal.mph + " mph)" : "");',
     f'"Temps en bateau jusqu’au golfe, à " + cruise + "\\u00a0mph (" + {KMH.format("cruise")} + "\\u00a0km/h) en eau libre" +\n'
     '      (D && D.canal.mph ? " (Cape Coral\\u00a0: jusqu’à l’eau libre à " + String(D.canal.mph).replace(".", ",") + "\\u00a0mph)" : "");', 1),
    ('"Map of Southwest Florida waterways shaded by boat time to the Gulf"',
     '"Carte des voies d’eau du Sud-Ouest de la Floride, teintées selon le temps en bateau jusqu’au golfe"', 1),
    ('hint("Tap a home to see its route")', 'hint("Touchez une maison pour voir son itinéraire")', 1),
    ('hint(factor > 1 ? "Fully zoomed in" : "Fully zoomed out")', 'hint(factor > 1 ? "Zoom maximal" : "Zoom minimal")', 1),
    ('"Hold ⌘ and scroll to zoom" : "Hold Ctrl and scroll to zoom"',
     '"Maintenez ⌘ et faites défiler pour zoomer" : "Maintenez Ctrl et faites défiler pour zoomer"', 1),
    ('hint("Use two fingers to move the map")', 'hint("Utilisez deux doigts pour déplacer la carte")', 1),
    ('(locked() ? "Gulf access" : fmtMin(homeMinutes(i)) + " min") : s === 1 ? "Gulf-front" : s === 4 ? "On open water" : s === 2 ? "Freshwater" : "Not mapped"',
     '(locked() ? "Accès au golfe" : fmtMin(homeMinutes(i)) + " min") : s === 1 ? "Front de golfe" : s === 4 ? "Sur l’eau libre" : s === 2 ? "Eau douce" : "Non tracé"', 1),
    ('"We could not find that address on tidal water. Try the house number and street, like " +\n'
     '        (area ? AREAS[area][1].slice(5) : "1234 Gordon Dr") + ". Homes on lakes and ponds have no boat access, so they are '
     'not on this map.";',
     '"Adresse introuvable sur une eau de marée. Essayez le numéro et la rue, par exemple " +\n'
     '        (area ? AREAS[area][1].slice(4) : "1234 Gordon Dr") + ". Les maisons sur un lac ou un étang n’ont pas d’accès en '
     'bateau et ne figurent pas sur cette carte.";', 1),
    ('"naples": ["Naples", "e.g. 1234 Gordon Dr", ["Naples"], "a Naples"],', '"naples": ["Naples", "ex. 1234 Gordon Dr", ["Naples"], "à Naples"],', 1),
    ('"marco-island": ["Marco Island", "e.g. 1234 Bald Eagle Dr", ["Marco Island"], "a Marco Island"],',
     '"marco-island": ["Marco Island", "ex. 1234 Bald Eagle Dr", ["Marco Island"], "à Marco Island"],', 1),
    ('"goodland": ["Goodland", "e.g. 1234 Papaya St", ["Goodland"], "a Goodland"],',
     '"goodland": ["Goodland", "ex. 1234 Papaya St", ["Goodland"], "à Goodland"],', 1),
    ('"bonita-springs": ["Bonita Springs", "e.g. 1234 Hickory Blvd", ["Bonita Springs"], "a Bonita Springs"],',
     '"bonita-springs": ["Bonita Springs", "ex. 1234 Hickory Blvd", ["Bonita Springs"], "à Bonita Springs"],', 1),
    ('"estero": ["Estero", "e.g. 1234 Riverside Dr", ["Estero"], "an Estero"],', '"estero": ["Estero", "ex. 1234 Riverside Dr", ["Estero"], "à Estero"],', 1),
    ('"fort-myers": ["Fort Myers", "e.g. 1234 McGregor Blvd", ["Fort Myers"], "a Fort Myers"],',
     '"fort-myers": ["Fort Myers", "ex. 1234 McGregor Blvd", ["Fort Myers"], "à Fort Myers"],', 1),
    ('"fort-myers-beach": ["Fort Myers Beach", "e.g. 1234 Estero Blvd", ["Fort Myers Beach"], "a Fort Myers Beach"],',
     '"fort-myers-beach": ["Fort Myers Beach", "ex. 1234 Estero Blvd", ["Fort Myers Beach"], "à Fort Myers Beach"],', 1),
    ('"sanibel": ["Sanibel and Captiva", "e.g. 1234 Sanibel Captiva Rd", ["Sanibel", "Captiva"], "a Sanibel or Captiva"]',
     '"sanibel": ["Sanibel et Captiva", "ex. 1234 Sanibel Captiva Rd", ["Sanibel", "Captiva"], "à Sanibel ou Captiva"]', 1),
    ('canvas.setAttribute("aria-label", "Map of " + name + " waterways shaded by boat time to the Gulf");',
     'canvas.setAttribute("aria-label", "Carte des voies d’eau de " + name + ", teintées selon le temps en bateau jusqu’au golfe");', 1),
    ('"<span>The map did not load. Refresh the page to try again.</span>"',
     '"<span>La carte ne s’est pas chargée. Actualisez la page pour réessayer.</span>"', 1),
    ('"Map of the canal route from " + fullAddr(i) + " to " + theExit(i) + "." :',
     '"Carte de l’itinéraire par les canaux de " + fullAddr(i) + " jusqu’à " + theExit(i) + "." :', 1),
    ('"Map of the canal route from " + fullAddr(i) + " to " + theExit(i) + ", about " + fmtMin(homeMinutes(i)) + " minutes by boat."',
     '"Carte de l’itinéraire par les canaux de " + fullAddr(i) + " jusqu’à " + theExit(i) + ", environ " + fmtMin(homeMinutes(i)) + " minutes en bateau."', 1),
    ('function theExit(i) { var n = exitName(i); return /River$/.test(n) ? "the " + n : n; }',
     'function theExit(i) { return exitName(i); }   // French: exitName already reads "la rivière Caloosahatchee"', 1),
    ('"Enter " + esc(AREAS[area][3]) + " waterfront address above, or zoom in and tap a home, to see its canal route to open water at " + D.canal.mph + " mph. Each canal is shaded by its boat time, darker means a longer ride."',
     '"Entrez ci-dessus une adresse au bord de l’eau " + esc(AREAS[area][3]) + ", ou zoomez et touchez une maison, pour voir son itinéraire par les canaux jusqu’à l’eau libre, à " + String(D.canal.mph).replace(".", ",") + "\\u00a0mph. Chaque canal est teinté selon son temps en bateau\\u00a0: plus c’est foncé, plus le trajet est long."', 1),
    ('"cape-coral": ["Cape Coral", "e.g. 1234 SE 10th Ave", ["Cape Coral"], "a Cape Coral"],',
     '"cape-coral": ["Cape Coral", "ex. 1234 SE 10th Ave", ["Cape Coral"], "à Cape Coral"],', 1),
    ('"north-fort-myers": ["North Fort Myers", "e.g. 1234 Palm Island Cir", ["North Fort Myers"], "a North Fort Myers"],',
     '"north-fort-myers": ["North Fort Myers", "ex. 1234 Palm Island Cir", ["North Fort Myers"], "à North Fort Myers"],', 1),
    ('"pine-island": ["Pine Island and Matlacha", "e.g. 1234 York Rd", ["Bokeelia", "Saint James City", "Matlacha", "Matlacha Isles"], "a Pine Island or Matlacha"],',
     '"pine-island": ["Pine Island et Matlacha", "ex. 1234 York Rd", ["Bokeelia", "Saint James City", "Matlacha", "Matlacha Isles"], "à Pine Island ou Matlacha"],', 1),
    ('"boca-grande": ["Boca Grande", "e.g. 1234 Harbor Dr", ["Boca Grande"], "a Boca Grande"]',
     '"boca-grande": ["Boca Grande", "ex. 1234 Harbor Dr", ["Boca Grande"], "à Boca Grande"]', 1),
]
tool_html = replace_all(read(SWFL, "tool", "index.html"), TOOL, "tool/index.html")
tool_html = tool_html.replace("<head>", "<head>\n<!-- GENERATED by fr/build_fr.py from swfl/tool/index.html: edit that file or the "
                                       "table in fr/build_fr.py, then rerun the script. -->", 1)
# The French map loads its fonts from fr/fonts (tool.css), not from Google Fonts: see FR_FONTS below.
TOOL_GOOGLE_FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
                     '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
                     '<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap" '
                     'rel="stylesheet">\n')
assert tool_html.count(TOOL_GOOGLE_FONTS) == 1, "swfl/tool/index.html's Google Fonts lines changed: update TOOL_GOOGLE_FONTS"
tool_html = tool_html.replace(TOOL_GOOGLE_FONTS, '<link rel="stylesheet" href="../fonts/tool.css">\n')

# ---------- blog shell ----------
def blog_js():
    src = read(HERE, "blog.src.js")
    assert "__HEADER__" in src and "__FOOTER__" in src
    return (src.replace("__HEADER__", json.dumps(HEADER, ensure_ascii=False))
               .replace("__FOOTER__", json.dumps(FOOTER, ensure_ascii=False))
               .replace("   Source file: build_fr.py fills in the header and footer from home.html and writes blog.js. */",
                        "   Generated by build_fr.py from blog.src.js: edit that file, then run the script. */"))


# Every page starts with swfl/home.html's fonts-and-styles block (see its comment), so each GHL page is drawn styled.
STYLES = EN[:EN.index('<div class="sw">')]
assert "sw.css" in STYLES and STYLES.rstrip().endswith("</script>"), "swfl/home.html must start with the styles block"

# The French site serves its fonts itself (fr/fonts: the same Newsreader and Plus Jakarta Sans files, OFL), so a
# visitor's browser never contacts Google (GDPR). The English sites keep Google Fonts.
GOOGLE_FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
                '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
                '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:ital,wght@0,400;1,400'
                '&family=Plus+Jakarta+Sans:wght@400;600&display=swap">\n')
FR_FONTS = '<link rel="stylesheet" href="https://ejellerson.github.io/southcapefl-canal-tool/fr/fonts/fonts.css">\n'
assert STYLES.count(GOOGLE_FONTS) == 1, "swfl/home.html's Google Fonts lines changed: update GOOGLE_FONTS"
STYLES = STYLES.replace(GOOGLE_FONTS, FR_FONTS)


if __name__ == "__main__":
    write("home.html", STYLES + home)
    write("fr.js", fr_js)
    write("blog.js", blog_js())
    for name, html in PAGES.items():
        write(name, STYLES + html)
    os.makedirs(os.path.join(HERE, "tool"), exist_ok=True)
    write(os.path.join("tool", "index.html"), tool_html)
