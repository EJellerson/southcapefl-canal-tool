# Boat-time maps and site code for three waterfront real estate sites

This repo holds the code and assets of three GoHighLevel (GHL) websites and their boat-time maps. GitHub Pages serves
every file from `https://ejellerson.github.io/southcapefl-canal-tool/`.

| Folder | What it is |
|---|---|
| `index.html`, `data.json`, `pipeline/` | The Cape Coral canal map: boat time to open water for about 38,000 waterfront homes |
| `site/` | southcapeflorida.com: page bodies, `cl.css`, `cl.js`, blog shell, images and videos |
| `swfl/` | solinesellsswfl.com: page bodies, `sw.css`, `sw.js`, blog shell, English blog guides and covers (`swfl/blog/`), and the Southwest Florida boat-time map (`swfl/tool/`) |
| `fr/` | swflimmobilier.com, the French version of solinesellsswfl.com: pages, `fr.js`, the French map, self-hosted fonts and the French blog posts |

## How the sites use these files

- Each page body (an `.html` file) goes into one full-width GHL Custom Code element. It starts with a block that loads
  the fonts and the site stylesheet, so the page is never drawn unstyled. Keep that block first when editing or pasting.
- The stylesheets, scripts, fonts, images, maps and map data load from GitHub Pages. A change here reaches the live
  sites once Pages has redeployed, usually within a few minutes.
- Generated files: `swfl/build_pages.py` writes the solinesellsswfl.com subpages and blog shell from `swfl/home.html`.
  `fr/build_fr.py` builds the French site from the English sources through translation tables, and stops when an
  English string goes missing rather than leaving English on a French page. `fr/blog/build_blog.py` checks and
  packages the French blog posts, and `swfl/blog/build_blog.py` does the same for the English guides.
- `swfl/blog/swfl_blog_import.py` moves the regional posts from the southcapeflorida.com blog to solinesellsswfl.com
  through the GHL API, swaps their redirects and publishes the new guides. It runs on the account owner's computer,
  which holds the account IDs and key, and `--check` only reads.
- The forms are plain HTML forms. GHL's external tracking script (in each website's body tracking code) records them,
  and names each form by its `id`.
- Setup notes for the GHL account (workflows, IDs, domains, tests) are kept outside this repo.

## Embed a map in GoHighLevel

Add a **Custom JS/HTML** element to the page and paste:

```html
<iframe id="scf-frame" src="https://ejellerson.github.io/southcapefl-canal-tool/" title="Boat time to open water"
        style="width:100%;border:0;min-height:900px" loading="lazy"></iframe>
<script>
window.addEventListener("message", function (e) {
  if (e.data && e.data.type === "scf-height") {
    document.getElementById("scf-frame").style.height = e.data.height + "px";
  }
});
</script>
```

The map posts its height to the parent page, so the iframe grows and shrinks with it.

## How the Cape Coral routes are computed

1. The canals are the Cape Coral canal polygons (the county's copy of the city layer), tagged salt or fresh.
   They were drawn from the inverse of parcels, so they break at every road right-of-way.
2. Breaks are rejoined only at bridges: OpenStreetMap `bridge=*` roads and paths, National Bridge Inventory
   structures that are not culverts, and narrow road gaps where salt canals line up on both sides.
   Known culverts stay closed. Every road crossing on a route counts as a bridge; parallel spans of one road
   count once.
3. The NW Spreader connects to Matlacha Pass at the site of the old Ceitus boat lift, which was removed in 2008.
4. A 5 m raster of navigable water is searched for the shortest path from every waterfront parcel's dock to the
   first open water (Caloosahatchee River, Matlacha Pass, San Carlos Bay, Charlotte Harbor), with a mild pull
   toward mid-canal. Time assumes a locked 8 mph average canal speed, the pace boats keep in the City's slow-speed
   canals (6.5 mph until Dec 16, 2026).

Bridge clearances come from the City of Cape Coral's public bridge inventory (`PublicWorks` feature service, layer 0,
`VerticalClearance`), matched to the route crossings within 30 m. The City stores two notations in one number:
one decimal digit means feet and inches (7.9 is 7'9") and quarter decimals mean decimal feet (11.75 is 11'9").
`pipeline/bridge_map_overrides.json` lists figures read from a local bridge-height map; they apply only where they
are lower than the City's figure or fill one the City leaves blank. Road crossings missing from the City's list show
as "Not listed".

Known gaps: the City publishes no clearance for a few bridges; clearances are typically at mean high water and change
with the tide; about 880 salt-canal homes in SW Cape have no mapped connection yet; no tides, traffic, stops or depth.

```bash
pip install numpy scipy pandas geopandas shapely pyproj rasterio scikit-image pyarrow
bash pipeline/run_all.sh
```

## The Southwest Florida map (`swfl/tool/`)

Boca Grande, Pine Island, Cape Coral, North Fort Myers, Fort Myers, Fort Myers Beach, Sanibel, Captiva, Bonita Springs
and Estero (Lee County) down to Naples, Marco Island and Goodland (Collier County), on one map: time to the Gulf through
the passes at the posted speed zones, with every bridge and its published clearance. Cape Coral's homes come from this
repo's Cape Coral map (`data.json`, through `pipeline/cape_regional.py`) and answer as it does: by canal to open water
at 8 mph, with the City's bridge clearances.

Speeds (since Dec 16, 2026): 5 mph in idle-speed zones; 8 mph in slow-speed zones and in canals with no posted zone,
the same pace as Cape Coral's canals; the posted limit in 20 to 30 mph zones; the visitor's cruise speed (25 by default)
on open water. A zone whose rule changes with the season counts at its faster season (`coast_raster.py`), and no route
passes under the Sanibel Causeway's low B and C spans (`region.closed_bridges`). Naples' routes were found with the
earlier 6.5 mph pace (its parcels aren't in the cloud workspace) and are timed at the new speeds through `meta.mph`; rerun
its steps when its data is next fetched. Run from the repo root, with `data/` and `out/` beside `pipeline/`:

```bash
pip install numpy scipy pandas geopandas shapely pyproj rasterio pyarrow numba
python3 pipeline/fetch_coast.py lee                # OSM water, coastline, dams, bridges, NBI, Lee County tidal water
python3 pipeline/fetch_fwc.py                      # FWC speed zones (both counties at once)
python3 pipeline/lee_parcels.py lee                # lots and site addresses only
python3 pipeline/coast_raster.py lee               # water, open water and speed zones at 5 m (`lee zones`: zones only)
python3 pipeline/coast_crossings.py lee            # bridges over tidal water
python3 pipeline/coast_route.py lee costs          # fastest time to the Gulf from every cell
python3 pipeline/coast_route.py lee tree           # each home's route
python3 pipeline/coast_export.py lee && cp out/lee/web/data.json swfl/tool/lee.json
# the Pine Island region (Pine Island, Matlacha, Boca Grande, Upper Captiva): the same steps with `pine`, then
#   cp out/pine/web/data.json swfl/tool/pine.json
python3 pipeline/cape_regional.py                  # Cape Coral, from data.json
python3 pipeline/coast_merge.py swfl/tool/naples.json swfl/tool/lee.json swfl/tool/pine.json swfl/tool/cape.json -o swfl/tool/swfl.json
python3 swfl/area_stats.py                         # then paste the buttons into swfl/home.html
python3 swfl/area_map.py                           # the home page's area map (swfl/assets/area-map.svg)
python3 fr/build_fr.py                             # the French map, home page buttons and fr.js
```

Naples is the same with `naples`, except its parcels: download them from the Collier County Property Appraiser (see
`fetch_coast.py`), then run `python3 pipeline/collier_parcels.py`. The parcel scripts read lot and site-address
columns only; owner, mailing, value and exemption fields are never loaded. Passes, open water and their sources are
in `pipeline/region.py`.

## Sources and licenses

City of Cape Coral GIS (bridge inventory and clearances), Lee County GIS (canals, parcels, tidal water, roads),
Collier County Property Appraiser (parcel addresses), Florida Fish and Wildlife Conservation Commission (speed zones),
USDOT BTS National Bridge Inventory, and OpenStreetMap contributors (ODbL). The French site's fonts (Newsreader and
Plus Jakarta Sans) are under the SIL Open Font License; see `fr/fonts/`.
