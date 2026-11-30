# South Cape FL canal tool: boat time to open water

An embeddable page for [southcapefl.com](https://southcapefl.com). A visitor types any Cape Coral waterfront
address, or zooms into the city map and taps a home, and watches a boat trace the canal route to open water.
The result shows the minutes, the canal miles, the bridges to pass under and which open water it reaches.

The city map shades every Gulf-access canal by its boat time to open water, with busier channels drawn
heavier. Zooming in (pinch with two fingers, the + and - buttons, a tap, or Ctrl/Cmd + scroll) switches
to street level, where each home is a dot colored by its own time. One-finger drags and plain scrolling
still scroll the page, so the map never traps a visitor on a phone.

- `index.html`: the whole tool (HTML, CSS and vanilla JS, no build step)
- `data.json`: precomputed basemap, route tree and about 38,000 waterfront homes
- `pipeline/`: scripts that rebuild `data.json` from public GIS data

## Embed in GoHighLevel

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

The tool posts its height to the parent page so the iframe grows and shrinks with it.

### Signup button

The button opens `CONFIG.signupUrl` in `index.html` in the top window. It points at the contact form on the
solinesellsswfl.com home page for now. Every click adds these query parameters, which hidden fields on a
dedicated GHL form page can capture: `address`, `minutes`, `exit`, `water` (`gulf`, `fresh` or `unmapped`).

## How routes are computed

1. The canals are the Cape Coral canal polygons (the county's copy of the city layer), tagged salt or fresh.
   They were drawn from the inverse of parcels, so they break at every road right-of-way.
2. Breaks are rejoined only at bridges: OpenStreetMap `bridge=*` roads and paths, National Bridge Inventory
   structures that are not culverts, and narrow road gaps where salt canals line up on both sides.
   Known culverts stay closed. Every road crossing on a route counts as one bridge.
3. The NW Spreader connects to Matlacha Pass at the site of the old Ceitus boat lift, which was removed in 2008.
4. A 5 m raster of navigable water is searched for the shortest path from every waterfront parcel's dock to the
   first open water (Caloosahatchee River, Matlacha Pass, San Carlos Bay, Charlotte Harbor), with a mild pull
   toward mid-canal. Time assumes a locked 6.5 mph average canal speed.

### Known gaps

- Bridge clearance heights are not public, so they are not shown.
- About 880 salt-canal homes in SW Cape (Lake Killer and Progress Canal area) have no mapped connection yet and
  show "Route not mapped yet".
- Estimates only: no tides, traffic, stops or depth.

## Rebuild the data

```bash
pip install numpy scipy pandas geopandas shapely pyproj rasterio scikit-image pyarrow
bash pipeline/run_all.sh
```

Sources: Lee County GIS (canals, parcels, water, roads), USDOT BTS National Bridge Inventory,
OpenStreetMap contributors (bridges, culverts; ODbL).
