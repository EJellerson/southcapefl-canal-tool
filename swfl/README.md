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
| `sw.js` | Menu, area matcher, boat-time address box, lead forms. Vanilla JS; pages read fine without it |

This branch stays off `main` until launch, because `main` feeds the live Cape Coral site. `sw.css` and `sw.js`
are served from `https://ejellerson.github.io/southcapefl-canal-tool/swfl/` once it merges.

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

The boat-time address box is not a form (on purpose: GHL would turn every typed address into a blank contact).
It opens `/boat-time?address=…`.

## Pages still to build

- `/boat-time`: the Naples and Marco Island boat-time tool (waits on the Collier parcels)
- `/book` (calendar), `/privacy`, `/terms`, `/accessibility`, and the blog page for the new blog ID
- The Naples listing page, published the day the listing is in the MLS, then its card at the top of "Homes I'm representing"

## To confirm before launch

- Office address: the Bonita Springs office (3409 Pelican Landing Pkwy #1) is the one on the French site. The Cape
  Coral site shows the Del Prado office.
- Listing cards: the four current Cape Coral listings, linking to their pages on southcapeflorida.com.
