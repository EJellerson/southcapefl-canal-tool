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
| `build_pages.py` | Writes the subpages below and `blog.js` from `home.html`'s header and footer |
| `boat-time.html`, `book.html`, `privacy.html`, `terms.html`, `accessibility.html` | Subpage bodies (generated) |
| `tool/index.html`, `tool/naples.json` | The Naples and Marco Island boat-time map, embedded on `/boat-time` |
| `assets/og-image.jpg` | Social share image (1200 x 630, the Sanibel lighthouse photo), set as each page's image in GHL's SEO settings |
| `blog-head.html` | Head tracking code of the site's GHL blog (see "Blog" below) |
| `blog.css` | The site's look for GHL's blog pages, loaded after `sw.css` |
| `blog.src.js` → `blog.js` | Blog shell: the site's header and footer, a breadcrumb, a clean-up of leftover markdown, and Soline's 38 earlier guides on the blog home. Edit `blog.src.js`, then run `build_pages.py` |

Everything here is served from `https://ejellerson.github.io/southcapefl-canal-tool/swfl/`. Nothing in this folder
is used by the Cape Coral site, so changes here can't break southcapeflorida.com. `naples.json` comes from
`pipeline/coast_export.py naples`.

## Page settings in GHL

Website "Soline Jellerson, Southwest Florida". Every page's social image is
`https://ejellerson.github.io/southcapefl-canal-tool/swfl/assets/og-image.jpg`.

| Path | Page | SEO title | SEO description |
|---|---|---|---|
| `/` | Home | Soline Jellerson \| Southwest Florida Waterfront Real Estate | Naples, Marco Island, Bonita Springs, Fort Myers, Sanibel and Cape Coral waterfront homes with Soline Jellerson, REALTOR®, in English or French. |
| `/boat-time` | Boat time | Naples and Marco Island Boat Times to the Gulf \| Soline Jellerson | Search a Naples or Marco Island waterfront address to see its route through the pass to the Gulf, the speed zones and every bridge. |
| `/book` | Book a call | Book a Free Call \| Soline Jellerson, Southwest Florida | A free 30-minute call with Soline Jellerson about buying or selling on the water in Southwest Florida. Phone or video, in English or French. |
| `/privacy` | Privacy | Privacy Policy \| Soline Jellerson, Southwest Florida | How solinesellsswfl.com collects and uses your information, including text messages and the boat-time map. |
| `/terms` | Terms | Terms of Use \| Soline Jellerson, Southwest Florida | Terms for using solinesellsswfl.com, including listing information, boat-time estimates and bridge clearances. |
| `/accessibility` | Accessibility | Accessibility \| Soline Jellerson, Southwest Florida | How solinesellsswfl.com works toward WCAG 2.1 AA, and how to reach Soline if anything on the site is hard to use. |

## Forms

Same pattern as the Cape Coral site: plain HTML forms that GHL's External Tracking script records, with the
thank-you shown in place. GHL names each form by its `id`, or by its `name` when it has no id, and the workflows
use that to tell which site a lead came from.

| Form, as GHL tracks it | Fields |
|---|---|
| `swfl-contact` (the home page's "Talk to Soline" form) | name, email, phone, interest, area, message, sms_consent |
| `swfl-valuation` (the home page's valuation form) | address, email, phone |
| `swfl-boat-time-map` | unlock: email, phone, sms_consent, boat_time_address, boat_time_homes, boat_time_link; lookup log: email, boat_time_address, boat_time_homes |
| `swfl-homes-like-this` | email, phone, boat_time_address, homes_request |

The boat-time forms reuse the Cape Coral site's contact fields (`boat_time_address`, `boat_time_homes`,
`boat_time_link`, `homes_request`) but have their own names, so the two sites' workflows never mix.

The boat-time address box is not a form (on purpose: GHL would turn every typed address into a blank contact).
It opens `/boat-time?address=…`.

## Blog

- Blog home: `solinesellsswfl.com/blog`. Posts: `/post/<slug>`.
- In GHL: Sites > Blogs > the site's blog > Settings. Domain and slug: `solinesellsswfl.com`, `blog`. Advanced
  settings > Head tracking code: the contents of `blog-head.html`.
- `blog.js` adds the site's header and footer around GHL's blog pages, with a breadcrumb (Home > Blog > post).
- The 38 posts written before this site had its own blog stay on southcapeflorida.com. The blog home lists them
  under "Earlier guides" (the list is in `blog.src.js`), and their old addresses here, `/post/<slug>`, 301-redirect
  to the same post on southcapeflorida.com. A new post must never reuse one of those 38 slugs, or the redirect
  will hide it.

## Still to come

- The Naples listing page, published the day the listing is in the MLS, then its card at the top of "Homes I'm representing"

The site shows the Bonita Springs office (3409 Pelican Landing Pkwy #1), as on the French site.
