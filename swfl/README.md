# solinesellsswfl.com

Soline Jellerson's regional site: Naples, Marco Island, Bonita Springs, Estero, Fort Myers, Fort Myers Beach,
Sanibel and Captiva, and high-end Cape Coral. Built from the "Chosen" artboard (Editorial Coast with the
"Which coast fits you?" matcher), the same way as the Cape Coral site in `site/`: page bodies go into GoHighLevel
Custom Code elements, and the CSS and JS load from GitHub Pages.

| File | Goes where |
|---|---|
| `head.html` | GHL site head code (fonts, `sw.css`, `sw.js`) |
| `home.html` | Home page, one full-width Custom Code element |
| `sw.css` | Styles. Every class starts with `sw-`, and the resets carry no specificity, so nothing leaks into GHL's own CSS |
| `sw.js` | Menu, area matcher, boat-time address box, the boat-time map's email gate, lead forms. Vanilla JS; pages read fine without it |
| `build_pages.py` | Writes the subpages below from `home.html`'s header and footer |
| `boat-time.html`, `book.html`, `privacy.html`, `terms.html`, `accessibility.html` | Subpage bodies (generated) |
| `tool/index.html`, `tool/naples.json` | The Naples and Marco Island boat-time map, embedded on `/boat-time` |

Everything here is served from `https://ejellerson.github.io/southcapefl-canal-tool/swfl/`. Nothing in this folder
is used by the Cape Coral site, so changes here can't break southcapeflorida.com. `naples.json` comes from
`pipeline/coast_export.py naples`.

## Home page settings in GHL

- Title: `Soline Jellerson | Southwest Florida Waterfront Real Estate`
- Description: `Naples, Marco Island, Bonita Springs, Fort Myers, Sanibel and Cape Coral waterfront homes with Soline Jellerson, REALTOR®, in English or French.`

## Forms

Same pattern as the Cape Coral site: plain HTML forms that GHL's External Tracking script records, with the
thank-you shown in place. The form names tell the workflows which site a lead came from.

| Form name | Fields |
|---|---|
| `SWFL contact` | name, email, phone, interest, area, message, sms_consent |
| `SWFL valuation` | address, email, phone |
| `swfl-boat-time-map` | unlock: email, phone, sms_consent, boat_time_address, boat_time_homes, boat_time_link; lookup log: email, boat_time_address, boat_time_homes |
| `swfl-homes-like-this` | email, phone, boat_time_address, homes_request |

The boat-time forms reuse the Cape Coral site's contact fields (`boat_time_address`, `boat_time_homes`,
`boat_time_link`, `homes_request`) but have their own names, so the two sites' workflows never mix.

The boat-time address box is not a form (on purpose: GHL would turn every typed address into a blank contact).
It opens `/boat-time?address=…`.

## Still to come

- The blog page for the site's own blog ID
- The Naples listing page, published the day the listing is in the MLS, then its card at the top of "Homes I'm representing"

The site shows the Bonita Springs office (3409 Pelican Landing Pkwy #1), as on the French site.
