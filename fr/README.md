# swflimmobilier.com: the French twin of solinesellsswfl.com

Soline Jellerson's French site for buyers and sellers from France, Québec and the rest of the French-speaking world. It
is being rebuilt here, in GHL (sub-account "Soline Florida"), hidden on a preview address. The live swflimmobilier.com
stays on GoDaddy, untouched, until Eric approves the switch.

## How it is built

Everything French is generated from the English sources by one script, so the two sites never drift apart:

    python3 fr/build_fr.py

| File | Made from | Goes where |
|---|---|---|
| `home.src.html` | written by hand: the French copy | edit this, never `home.html` |
| `home.html` | `home.src.html`, with the icons and the 16 "boat time by area" buttons taken from `swfl/home.html` | GHL home page, one full-width Custom Code element |
| `fr.js` | `swfl/sw.js`, through a translation table | loaded by every page (`head.html`) |
| `tool/index.html` | `swfl/tool/index.html`, through a translation table; reads `swfl/tool/swfl.json` | the map, framed on `/temps-en-bateau` |
| `temps-en-bateau.html`, `rendez-vous.html`, `politique-de-confidentialite.html`, `mentions-legales.html`, `accessibilite.html` | `build_fr.py`, with `home.html`'s header and footer | GHL subpages, one Custom Code element each |
| `head.html` | written by hand | GHL site head code |

- **The translation tables** in `build_fr.py` list every English string and the number of times it must appear. If
  `sw.js` or the map changes, the build stops with the string it can no longer find, instead of leaving English on the
  French site. Fix the table, rerun.
- **Styles:** both sites share `swfl/sw.css`. The French-only parts (the five steps, France and Québec, the FAQ, the
  longer menu) are at its end and use classes the English pages never use, so they can't change solinesellsswfl.com.
- **After `swfl/area_stats.py` updates the English buttons, rerun `build_fr.py`** so the French numbers match.

## French details
- Pages say `lang="fr"` (the map does too). Prices read `429 000 $`, areas `139 m²`, distances in km, bridge
  clearances in metres with feet beside them, speeds in mph (the posted limits) with km/h beside them.
- The Zillow reviews are translated and marked as such ("Avis publiés en anglais sur Zillow, traduits ici").
- Contact: phone in international format, WhatsApp (`wa.me/12394129779`), email, the Bonita Springs office, booking.
- Booking: `/rendez-vous` embeds the "Consultation avec Soline" calendar with `?lang=fr`, which puts the widget's own
  labels (month, days, buttons) in French. The widget language in Settings → Calendars → Preferences covers the whole
  sub-account, so it stays English for the English sites. Times still show as "01:00 PM" (that format is sub-account wide too).
- The menu folds into the menu button up to 1219 px (the French labels are longer); the Premiere Plus logo shows in the
  header at every width above phones, and in the footer.

## GHL
Website "Soline Jellerson, Sud-Ouest de la Floride (FR)" (id `rWAuchU5AbYmK9J57eMZ`), no domain yet, path `/swflimmobilier`. Pages:
`/accueil` (home), `/temps-en-bateau`, `/rendez-vous`, `/politique-de-confidentialite`, `/mentions-legales`, `/accessibilite`.
GHL's page form calls paths starting with "c" reserved, so privacy and terms avoid them.

Each page is one full-width Custom Code element holding the file named below. Until the domain is connected, a page
can only be seen at its preview address, `https://go.agenticdesksolutions.com/preview/<page id>` (not indexed). Links
between pages don't work there, because they point at the preview domain's own paths.

Every page's SEO settings: language `fr - French`, canonical `https://swflimmobilier.com<path>` (the copies from
solinesellsswfl.com came with English canonicals, removed), social image
`https://ejellerson.github.io/southcapefl-canal-tool/fr/assets/og-image.jpg`.

| Path | Page (id) | File | SEO title | SEO description |
|---|---|---|---|---|
| `/` | Accueil (`Y2syDdgOUmgjmsnQGqrv`) | `home.html` | Agente immobilière francophone en Floride \| Soline Jellerson | Soline Jellerson, agente immobilière francophone à Naples, Bonita Springs, Marco Island et Fort Myers. Acheter ou vendre au bord de l’eau, même à distance. |
| `/temps-en-bateau` | Temps en bateau (`2uZRytz7oCJy0ZIVzAub`) | `temps-en-bateau.html` | Temps en bateau jusqu’au golfe \| Soline Jellerson | Entrez une adresse au bord de l’eau, de Fort Myers à Naples, et suivez l’itinéraire en bateau jusqu’au golfe, avec les zones de vitesse et chaque pont. |
| `/rendez-vous` | Rendez-vous (`WxUYEBT9OS4mcYIMTAcx`) | `rendez-vous.html` | Prendre rendez-vous avec Soline Jellerson | Un appel gratuit de 30 minutes avec Soline Jellerson pour parler d’achat ou de vente au bord de l’eau en Floride du Sud-Ouest, en français ou en anglais. |
| `/politique-de-confidentialite` | Confidentialité (`Xqgxz4YeUQpUxplziOyA`) | `politique-de-confidentialite.html` | Politique de confidentialité \| Soline Jellerson | Ce que swflimmobilier.com recueille quand vous remplissez un formulaire ou utilisez la carte des temps en bateau, et à quoi servent ces informations. |
| `/mentions-legales` | Mentions légales (`0RlOGhvTdt2gRxfcVmza`) | `mentions-legales.html` | Mentions légales et conditions d’utilisation \| Soline Jellerson | Conditions d’utilisation de swflimmobilier.com, origine des informations sur les biens et calcul des temps en bateau et du tirant d’air sous les ponts. |
| `/accessibilite` | Accessibilité (`Ob5LVPEb8o3v1YLmnGGD`) | `accessibilite.html` | Accessibilité \| Soline Jellerson | Notre démarche pour un site utilisable par tous (WCAG 2.1, niveau AA) et comment obtenir de l’aide si une partie du site est difficile à utiliser. |

`assets/og-image.jpg` is the solinesellsswfl.com share image (the Sanibel lighthouse) with French text.

## Forms (GHL names them by id or name)
| Form | Where | Fields |
|---|---|---|
| `fr-boat-time-map` | map unlock and lookup log (`fr.js`) | email, phone, sms_consent, boat_time_address, boat_time_homes, boat_time_link |
| `fr-homes-like-this` | "Des maisons comme celle-ci" on the map | email, phone, boat_time_address, homes_request |
| `fr-contact` | home, contact | name, email, phone, interest, area, message, sms_consent |
| `fr-valuation` | home, selling | address, email, phone |

The values the visitor sees and the request text Soline receives are in French. The route link in the unlock email is
`https://swflimmobilier.com/temps-en-bateau?address=…&unlock=…`, so it only works once the domain points at GHL.

## Before the switch
- French workflows (unlock email, next-morning email, homes request, contact reply), twins of the SWFL ones.
- Move the 12 GoDaddy blog posts (`/f/<slug>`) to a French GHL blog, with a 301 from each old address.
- Confirm Soline uses WhatsApp on +1 (239) 412-9779.
- Switch day: point the domain's DNS (at GoDaddy) to GHL, keep the google-site-verification TXT record, add the
  hreflang pairs on both sites, export the GoDaddy newsletter subscribers.
