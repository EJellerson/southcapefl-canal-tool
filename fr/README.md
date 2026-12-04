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
- Contact: phone in international format, WhatsApp (`wa.me/12394129779`; Soline uses WhatsApp on that number, Eric,
  Dec 3), email, the Bonita Springs office, booking.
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

## Blog
The French blog has 50 posts, published in GHL on Dec 4 (in a blog with no domain yet, so not public):

- **01 to 38**: the 38 English posts (the list in `swfl/blog.src.js`, same order), rewritten in French for buyers from
  France and Québec: metric units beside the US ones, notes for cash and foreign buyers where they apply, the market
  figures and sources of the English post.
- **39 to 50**: Soline's 12 posts from the GoDaddy site, copied with light fixes only (see "GoDaddy posts" below).

Each post is a Markdown file in `blog/posts/NN-<slug>.md`. `python3 fr/blog/build_blog.py` checks them all (fields,
lengths, English left in the text, old contact details, dashes); `todo` lists English posts not yet rewritten.
The contact paragraph is not in the posts: the build adds it to every post, so it changes in one place.

**In GHL:** blog "Blog immobilier en Floride du Sud-Ouest | Soline Jellerson" (id `AnlLOhYJpdcHJ7EIiMQl`, builder
`v13xoIBS1DSHvABsXYM2`), status Draft, no domain. Author: Soline Jellerson with a French bio (`6b132bddb23865483f433b96`,
made Dec 4; the English blogs keep `698a687f9a341356a2b5de6d`, same name and photo, English bio). The seven
categories below exist (Sites > Blogs > settings > Categories, shared with the English blogs); the publisher looks
their ids up by label.

| Category | Slug | Posts |
|---|---|---|
| Inondations, assurance et ouragans | `inondations-assurance-ouragans` | 01-09 |
| Copropriétés, HOA et charges | `coproprietes-hoa-charges` | 10-19 |
| Prix et négociation | `prix-negociation` | 20-29 |
| Bord de l’eau, inspections et neuf | `bord-de-l-eau-inspections-neuf` | 30-35 |
| Nouveaux lieux à connaître | `nouveaux-lieux` | 36-38 |
| Quartiers et art de vivre | `quartiers-art-de-vivre` | 39-46 |
| Acheteurs et vendeurs étrangers | `acheteurs-vendeurs-etrangers` | 47-50 |

**Publishing:** `python3 fr/blog/build_blog.py package` writes `blog/build/posts.json` (the 50 posts as GHL wants them:
HTML body with French spacing, slug, canonical `https://swflimmobilier.com/post/<slug>`, original date, category,
cover) and `blog/build/preview.html` (all 50 on one page, for Soline's review). `blog/build/` stays out of the repo.
`blog/publish_fr_blog.py` posts them through the GHL API with Newton_ADS's token: copy it and `posts.json` into
`Newton_ADS/Agentic_Desk_Solutions_LLC/Soline_Sells_SWFL/fr_blog_import/` and run it from `Soline_Sells_SWFL`:
no option for an offline summary, `--check` to read GHL without changing anything, `--go` to copy the images into
GHL's media library and publish the posts (status Published, in a blog with no domain, so nothing is public until the
switch), `--update` to send a new `posts.json` to the posts already published, `--verify` to read the blog back. It
keeps its progress in `publish_state.json` (images copied, post ids, what was last sent): `--go` never publishes a
post twice, and `--update` only sends the posts that changed. So corrections go in the Markdown files, then
`package`, copy `posts.json`, `--update`; an edit made in GHL's own editor is lost the next time `--update` sends
that post. `--update` needs the token scope `blogs/post-update.write`.

**Blog shell:** `blog.src.js` → `blog.js` (built by `build_fr.py`): the French header and footer around GHL's blog
pages, a breadcrumb (Accueil > Blog > article), a heading on the blog home, the template's English labels in French
("Lire la suite", "Retour au blog", dates as "4 décembre 2026"), `lang="fr"`. `blog-head.html` is the blog's head code.

### GoDaddy posts
Their old addresses and new ones are in `blog/redirects.csv` (301s for switch day). Light fixes made while copying:
titles in sentence case and without emoji; typos; the English dashes; prices and units in French style; a leftover
assistant note at the end of the ITIN post removed; a "contactez-moi" link that pointed to a chatgpt.com page removed;
"Century 21" replaced by Soline's name (she is with Premiere Plus Realty now); Port Royal is south of Fifth Avenue
South, not north; Hideaway Beach is 300 acres (about 120 hectares), not 300 hectares; ITIN: not required to buy, needed
for US tax filings; FIRPTA: the 15 % is withheld from the sale price; a duplicated block at the end of the Fifth
Avenue post removed; a dated note added to the 2024 restaurant list and a "check the school zone" line to the school
guides. For Soline to check: "Clam Bay" in the Marco Island post (Clam Bay is in Naples) and the links to other agents'
sites in the same post.

**Photos (Eric, Dec 4):** only Soline's own images come over (her Canva graphics in the two school guides and her
beach photo); the photos that seem to come from other sites (Getty, TripAdvisor, Facebook, restaurant sites, a
photographer's credit) are left out. Eight posts lost their cover that way and get a typographic French cover from
`blog/make_covers.py` (in `blog/covers/`, served from GitHub Pages until the publisher copies them into GHL). The
38 rewritten posts got the same covers on Dec 4, because their English covers have English text on them.
`blog/godaddy-images.csv` lists every GoDaddy image with the decision.

## Before the switch
- French workflows (unlock email, next-morning email, homes request, contact reply), twins of the SWFL ones.
- French blog: the 50 posts are published (above); after Soline's review, `--update`. On switch day connect the blog to `swflimmobilier.com` with slug
  `blog`, add `blog-head.html` as its head code, set the SEO language of the blog pages to French, and add the 12
  redirects in `blog/redirects.csv` (plus `/f` and `/f.rss` to `/blog`).
- Switch day: point the domain's DNS (at GoDaddy) to GHL, keep the google-site-verification TXT record, add the
  hreflang pairs on both sites, export the GoDaddy newsletter subscribers.
