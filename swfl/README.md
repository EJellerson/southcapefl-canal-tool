# solinesellsswfl.com

Soline Jellerson's regional site: Naples, Marco Island, Bonita Springs, Estero, Fort Myers, Fort Myers Beach,
Sanibel and Captiva, and high-end Cape Coral. Built from the "Chosen" artboard (Editorial Coast with the
"Which coast fits you?" matcher), the same way as the Cape Coral site in `site/`: page bodies go into GoHighLevel
Custom Code elements, and the CSS and JS load from GitHub Pages.

| File | Goes where |
|---|---|
| `head.html` | GHL site head code (fonts, `sw.css`, `sw.js`) |
| `home.html` | Home page, one full-width Custom Code element |
| `sw.css` | Styles. Every class starts with `sw-`, and the resets carry no specificity, so nothing leaks into GHL's own CSS. It also draws the Premiere Plus Realty logo (`site/assets/ppr-logo.png`) beside her name in the header and under the blurb in the footer, so every page and the blog get it from this one file. The header logo is hidden on phones and between 981 and 1139 px, where the menu needs the room. The brokerage name stays in each page's text next to her phone, as Florida's advertising rule asks. `site/cl.css` does the same on southcapeflorida.com, with a white-lettered copy (`ppr-logo-white.png`) over the hero video and on its dark footer |
| `sw.js` | Menu, hero video pause, area matcher, boat-time address box, boat time by area, photo strip pause, the boat-time map's email gate, lead forms. Vanilla JS; pages read fine without it |
| `build_pages.py` | Writes the subpages below and `blog.js` from `home.html`'s header and footer |
| `boat-time.html`, `book.html`, `privacy.html`, `terms.html`, `accessibility.html` | Subpage bodies (generated) |
| `tool/index.html`, `tool/swfl.json` | The boat-time map, embedded on `/boat-time`: Fort Myers, Fort Myers Beach, Sanibel, Captiva, Bonita Springs and Estero (Lee County) down to Naples, Marco Island and Goodland (Collier), one map and one search. `/boat-time?area=naples` (or `marco-island`, `goodland`, `bonita-springs`, `estero`, `fort-myers`, `fort-myers-beach`, `sanibel` for Sanibel and Captiva) opens it zoomed to that area, asking for an address there |
| `tool/naples.json`, `tool/lee.json` | Each county's own map data, kept so either one can be rebuilt and joined again (see "Rebuild the boat-time map") |
| `area_stats.py` | Prints the home page's "Boat time by area" buttons from `tool/swfl.json` (typical ride, middle half, share with no bridge, main pass, per ZIP code). Rerun and paste them in when the map data is rebuilt. On phones the buttons become one dropdown, built from them by `sw.js` |
| `assets/og-image.jpg` | Social share image (1200 x 630, the Sanibel lighthouse photo), set as each page's image in GHL's SEO settings |
| `blog-head.html` | Head tracking code of the site's GHL blog (see "Blog" below) |
| `blog.css` | The site's look for GHL's blog pages, loaded after `sw.css` |
| `blog.src.js` → `blog.js` | Blog shell: the site's header and footer, a breadcrumb, a clean-up of leftover markdown, and Soline's 38 earlier guides on the blog home. Edit `blog.src.js`, then run `build_pages.py` |

Everything here is served from `https://ejellerson.github.io/southcapefl-canal-tool/swfl/`. Nothing in this folder
is used by the Cape Coral site, so changes here can't break southcapeflorida.com. The map data comes from the
`pipeline/coast_*.py` steps below.

The home page does use some of the Cape Coral site's files in `site/assets/`: the Sanibel boat video (`hero-wide.mp4`,
`hero-tall.mp4` and its still, `hero-wide.jpg`), Soline's portrait (`luxury-portrait.webp`), the two faces, the boat-day
photos, the listing photos and the Premiere Plus Realty logo (`ppr-logo.png`). Keep those in place.

## Home page

In order:

- The Sanibel boat video, full width, with a pause button. Visitors who ask for reduced motion get the still photo.
- The proof row: Zillow (no review count), "As seen on TV" (TF1's 50' Inside) and bilingual.
- How the areas compare, in four columns, with Cape Coral last as "more water for the money". Every area name links
  to the boat-time map zoomed to that area (`/boat-time?area=...`), and Cape Coral to southcapeflorida.com/open-water.
- "Which coast fits you?", then boat time with the area numbers.
- Meet Soline (her portrait, a short bio and the TF1 segment), then client reviews.
- Life on the water: a photo strip that scrolls sideways (trackpad, shift + wheel, touch, or drag with the mouse) and
  drifts slowly until the visitor scrolls it. To add a photo, add its `<img>` to both halves of `.sw-track`, with
  `alt="" aria-hidden="true"` on the second copy.
- Listings: a private-search offer for Naples, Bonita, Marco and Fort Myers first, then "Homes I'm representing".
- Selling with the valuation form, and the contact form.

Naples, Bonita Springs, Marco Island and Fort Myers lead everywhere on this site. Cape Coral comes after them.

## Page settings in GHL

Website "Soline Jellerson, Southwest Florida". Every page's social image is
`https://ejellerson.github.io/southcapefl-canal-tool/swfl/assets/og-image.jpg`.

| Path | Page | SEO title | SEO description |
|---|---|---|---|
| `/` | Home | Soline Jellerson \| Southwest Florida Waterfront Real Estate | Naples, Marco Island, Bonita Springs, Fort Myers, Sanibel and Cape Coral waterfront homes with Soline Jellerson, REALTOR®, in English or French. |
| `/boat-time` | Boat time | Southwest Florida Boat Times to the Gulf \| Soline Jellerson | Search a waterfront address from Fort Myers and Sanibel to Naples and Marco Island to see its route to the Gulf, the speed zones and every bridge. |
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
- The blog home's SEO is set in the blog builder (Blog Home page > SEO): title "Southwest Florida Waterfront Blog |
  Soline Jellerson", the description below, the social image above, canonical `https://solinesellsswfl.com/blog`.
  Description: "Area comparisons and waterfront guides for Naples, Marco Island, Bonita Springs, Fort Myers and
  Sanibel, from Soline Jellerson."

Fields for posting to this blog (the weekly blog agent):

| Field | Value |
|---|---|
| `blogId` | `S8h8JR488ACSGQ0PQGtG` |
| `author` | `698a687f9a341356a2b5de6d` (Soline Jellerson) |
| `categories` | `["6b10936934c02899963e3cbd"]` (Southwest Florida Areas, `/blog/category/swfl-areas`) |
| `canonicalLink` | `https://solinesellsswfl.com/post/<urlSlug>` |
| `rawHTML` | The post body as HTML, not markdown |

Authors and categories are shared across the sub-account. The other category, `698a680bb8cea695c8e6eb41`
(Relocation to Southwest Florida), holds the earlier Cape Coral posts. Don't use it here.

## Domain setup in GHL

- solinesellsswfl.com serves this website and its blog. The default page (the root) is Home, and
  `www.solinesellsswfl.com/*` redirects to the root.
- Domain > Manage > Connected Products: the default page, `robots.txt` and `llms.txt`. The XML sitemap is made from
  the domain's ⋮ menu > XML Sitemap. It lists the six pages and the blog home, and GHL adds blog posts as they go
  live.
- DNS records in GHL: the Google Search Console TXT record and the Bing CNAME record. The mail records are
  unchanged.
- Until launch the whole domain forwarded to southcapeflorida.com. These old addresses now 301-redirect
  (Settings > Domains & URL Redirects > URL Redirects):

| Old path | Goes to |
|---|---|
| `/post/<slug>` (the 38 earlier posts) | `https://southcapeflorida.com/post/<slug>` |
| `/southwest-florida-real-estate` (the old blog home) | `https://solinesellsswfl.com/blog` |
| `/open-water`, `/1150-se-36th-st`, `/1425-nw-41st-pl`, `/2237-nw-6th-st`, `/1621-se-19th-ln` | The same path on southcapeflorida.com |

- The old blog's category and author pages (`/southwest-florida-real-estate/...`) return 404. There's nothing
  to point them to.
- Unlinked from the domain at launch, still in GHL and easy to relink: the website "Real Estate Seller-003-1.2.w"
  and the funnels "Real Estate" and "Real Estate Services".

## Rebuild the boat-time map

Run from the repo root, with `data/` and `out/` beside `pipeline/`:

```bash
pip install numpy scipy pandas geopandas shapely pyproj rasterio pyarrow numba
python3 pipeline/fetch_coast.py lee                # OSM water, coastline, dams, bridges, NBI, Lee County tidal water
python3 pipeline/fetch_fwc.py                      # FWC speed zones; gis.myfwc.com blocks Claude's cloud workspace,
                                                   # so this one runs on your Mac (once covers both counties)
python3 pipeline/lee_parcels.py lee                # lots and site addresses only
python3 pipeline/coast_raster.py lee               # water, open water and speed zones at 5 m
python3 pipeline/coast_crossings.py lee            # bridges over tidal water
python3 pipeline/coast_route.py lee costs          # fastest time to the Gulf from every cell
python3 pipeline/coast_route.py lee tree           # each home's route
python3 pipeline/coast_export.py lee && cp out/lee/web/data.json swfl/tool/lee.json
python3 pipeline/coast_merge.py swfl/tool/naples.json swfl/tool/lee.json -o swfl/tool/swfl.json
python3 swfl/area_stats.py                         # then paste the buttons into home.html
```

Naples is the same with `naples`, except its parcels: download them by hand from the Collier County Property
Appraiser (see `fetch_coast.py`), then `python3 pipeline/collier_parcels.py`.

- The Lee grid is 110 million cells. `grid_paths.py` (scikit-image's least-cost model in about a sixth of its memory)
  and distances measured in strips keep every step under about 4.5 GB, and each grid step runs in under a minute.
  The parcel download takes about 15 minutes.
- Tidal water is OpenStreetMap's coastline plus Lee County's tidal water layer, which maps Estero Bay, the rivers and
  the canals. Lee County's line across San Carlos Bay, from the Sanibel lighthouse to Bowditch Point, is where the
  Gulf begins there.
- Passes: San Carlos Bay (and Matanzas Pass at its east end), Big Carlos Pass, New Pass, Wiggins Pass and Redfish Pass
  in Lee; Wiggins, Doctors, Gordon, Capri, Caxambas and Coon Key in Collier. Left closed: Big Hickory Pass and Blind
  Pass, Clam Pass, Little Marco Pass and Hurricane Pass. Notes and sources are in `region.py`.
- Homes: Lee County's parcel layer, asking only for the strap, site address, city and ZIP. Cape Coral is left out
  (it has its own map); so are North Fort Myers and Pine Island, which can be added to `CITIES` in `lee_parcels.py`.
- `coast_crossings.py` moves two NBI bridges plotted away from their water (College Pkwy westbound sits at the
  Sanibel Causeway; US 41 at the south end of its span) and names the big ones the way boaters do.
- Seasonal manatee zones count at their slower season. The Imperial River above US 41 is fresh water in Lee
  County's layer, so homes there aren't on the map.

## Still to come

- The Naples listing page, published the day the listing is in the MLS, then its card at the top of "Homes I'm representing"
- A look at the post page with the first real post (`blog.css` styles GHL's post template, which has no posts to show yet)

The site shows the Bonita Springs office (3409 Pelican Landing Pkwy #1), as on the French site.
