"""Regions for the coastline-based boat-time tools: Naples and Marco Island (Collier County); Fort Myers, North
Fort Myers, Fort Myers Beach, Sanibel, Captiva, Bonita Springs and Estero (Lee County); and Pine Island, Matlacha,
Boca Grande and the islands of Pine Island Sound (Lee County, its own grid). Every coast_*.py step takes a key.
Cape Coral's homes come from the Cape Coral tool's own routes (cape_regional.py), not from a region here.

All grids are NAD83 / UTM zone 17N (EPSG:26917) at 5 m, the same as the Cape Coral tool.
"""
import os
from dataclasses import dataclass

from rasterio.transform import from_origin


@dataclass(frozen=True)
class Region:
    key: str
    title: str
    x0: int
    x1: int
    y0: int
    y1: int
    data: str                      # input file prefix, e.g. data/collier_
    res: float = 5.0
    bbox: tuple = ()               # (west, south, east, north) in degrees for fetch_coast.py, a little wider than the grid
    # Routes reach the Gulf only through these passes, as (name, lon, lat, radius_m): the points sit where
    # the inner water meets the Gulf in coast_raster.py's output. Every other contact between inner water
    # and the Gulf (beach outfalls, shallow unmarked cuts) is closed.
    passes: tuple = ()
    # OpenStreetMap dam/weir ways (osm id) that do not block boats, with the evidence in a comment
    ignore_barriers: tuple = ()
    # (ArcGIS layer url, where) of tidal water beyond OpenStreetMap's coastline, for fetch_coast.py's tidal step
    tidal_layer: tuple = ()
    # boxes (x0, y0, x1, y1, UTM m) outside the grid where coast_export.py draws the coastline water in the Gulf's
    # color, so the joined map (coast_merge.py) shows open Gulf rather than square holes around the grids
    outer: tuple = ()
    # NBI structure numbers of bridges no route may pass under: low spans that a tall span nearby makes
    # unnecessary, so a route never shows a clearance a boat could avoid (coast_route.py blocks the water under them)
    closed_bridges: tuple = ()
    # OpenStreetMap bridge ways (osm id) that do not exist, left out of the crossings (coast_crossings.py)
    ignore_bridges: tuple = ()

    @property
    def W(self):
        return int(round((self.x1 - self.x0) / self.res))

    @property
    def H(self):
        return int(round((self.y1 - self.y0) / self.res))

    @property
    def transform(self):
        return from_origin(self.x0, self.y1, self.res, self.res)

    @property
    def out(self):
        path = os.path.join("out", self.key)
        os.makedirs(path, exist_ok=True)
        return path

    def cell(self, x, y):
        """(row, col) of a UTM point."""
        return int((self.y1 - y) / self.res), int((x - self.x0) / self.res)

    def xy(self, flat):
        """UTM centers of flat cell indices (numpy array)."""
        r, c = divmod(flat, self.W)
        return self.x0 + (c + 0.5) * self.res, self.y1 - (r + 0.5) * self.res


REGIONS = {
    "naples": Region(
        key="naples", title="Naples and Marco Island",
        # Wiggins Pass (Lee County line) south to Marco Island and Goodland
        x0=413500, x1=438500, y0=2862500, y1=2912500, data="data/collier_",
        bbox=(-81.86, 25.88, -81.62, 26.33),
        # The marked, maintained passes. Left closed: Clam Pass (not navigable by powerboats), Little Marco
        # and Hurricane Passes (shallow, unmarked) and the cuts through the islands south of Marco.
        # Capri Pass is the marked inlet at Marco's north end; the old Big Marco Pass beside it has shoaled.
        passes=(
            ("Wiggins Pass", -81.8312, 26.2892, 400),
            ("Doctors Pass", -81.8141, 26.1721, 300),
            ("Gordon Pass", -81.8008, 26.0901, 400),
            ("Capri Pass", -81.7444, 25.9802, 400),
            ("Capri Pass", -81.7404, 25.9734, 500),
            ("Caxambas Pass", -81.7281, 25.9092, 400),
            ("Caxambas Pass", -81.7195, 25.9067, 500),
            ("Coon Key Pass", -81.6369, 25.8957, 600),
        ),
        # A "dam" across the mouth of Rock Creek at the Gordon River. FWC's rule covers "all waters of the
        # Gordon River, Rock Creek, and associated waters, north of the US 41 bridge" (68C-22.023(2)(c)4),
        # and the Rock Creek canals have docks that reach Naples Bay.
        ignore_barriers=("966879063",),
    ),
    "lee": Region(
        key="lee", title="Fort Myers, Sanibel and Bonita Springs",
        # Wiggins Pass north to the Caloosahatchee at Fort Myers, Sanibel and Captiva to Bonita Springs
        x0=378000, x1=432000, y0=2906000, y1=2957000, data="data/lee_",
        bbox=(-82.26, 26.26, -81.66, 26.74),
        # Lee County maps Estero Bay, its rivers and the tidal canals, which OpenStreetMap leaves outside its
        # coastline. Its code C (coastline) is the Gulf; B, S, L, P and D (bays, rivers, canals, ponds, ditches)
        # lie inside the passes. Mangrove swamp (TYPE HIDDEN) is left out.
        tidal_layer=("https://gismapserver.leegov.com/gisserver910/rest/services/OpenData/OpenData_Hydro/MapServer/2",
                     "TYPE='WATER' AND WATERTYPE='TIDAL'"),
        # The Gulf begins on Lee County's line across San Carlos Bay, from the Sanibel lighthouse to Bowditch
        # Point: its east end is where the Matanzas Pass channel from Fort Myers Beach comes out. Big Carlos
        # Pass and New Pass are dredged for navigation (West Coast Inland Navigation District); Redfish Pass has
        # buoys outside it. Left closed: Big Hickory Pass (not dredged for navigation) and Blind Pass (prone to
        # shoaling shut). Wiggins Pass, in Collier County, also serves the Bonita canals by Little Hickory Bay.
        # west of the grid, and the corner between it and the Naples grid (x0 413,500, y1 2,912,500)
        outer=((348000, 2862500, 378000, 2957000), (378000, 2862500, 413500, 2906000)),
        passes=(
            ("San Carlos Bay", -82.0100, 26.4530, 1300),
            ("San Carlos Bay", -81.9890, 26.4595, 1300),
            ("Matanzas Pass", -81.9700, 26.4610, 500),
            ("Big Carlos Pass", -81.8869, 26.4000, 400),
            ("New Pass", -81.8676, 26.3773, 400),
            ("Wiggins Pass", -81.8312, 26.2892, 400),
            ("Redfish Pass", -82.2015, 26.5536, 600),
        ),
        # Sanibel Causeway: no route passes under its B span (13'5") or C span (25'11"), so every route through
        # San Carlos Bay takes the A span (69'11"), the way a tall boat must go (Eric, Dec 16, 2026)
        closed_bridges=("124115", "124114"),
        # three ways tagged as a road bridge across Redfish Pass, where there is no bridge: North Captiva is
        # reached only by boat (they put an unnamed bridge on Captiva's routes)
        ignore_bridges=("1065356482", "1065356484", "1065356487"),
    ),
    "pine": Region(
        key="pine", title="Pine Island, Matlacha and Boca Grande",
        # Pine Island Sound, Matlacha Pass and Lee County's end of Charlotte Harbor, out through Boca Grande,
        # Captiva and Redfish Passes and San Carlos Bay. Its own grid: widening the Lee grid this far west and
        # north would take more memory than the cloud workspace has (the Lee steps already peak near 4.5 GB).
        x0=369000, x1=406000, y0=2922500, y1=2965000, data="data/pine_",
        bbox=(-82.32, 26.41, -81.94, 26.81),
        tidal_layer=("https://gismapserver.leegov.com/gisserver910/rest/services/OpenData/OpenData_Hydro/MapServer/2",
                     "TYPE='WATER' AND WATERTYPE='TIDAL'"),
        # Boca Grande Pass and Captiva Pass are the marked, deep passes north of Redfish Pass; San Carlos Bay as in
        # the Lee region. Points set from this grid's water.npy, where its inner water meets the Gulf (Dec 16): the
        # four widest contacts are these passes. Left closed, as in the Lee grid: Blind Pass, the beach and lagoon
        # outlets on Cayo Costa and Sanibel, and two contacts on the grid's south edge.
        passes=(
            ("San Carlos Bay", -82.0100, 26.4530, 1300),
            ("San Carlos Bay", -81.9890, 26.4595, 1300),
            ("Matanzas Pass", -81.9700, 26.4610, 500),
            ("Redfish Pass", -82.2015, 26.5536, 600),
            ("Captiva Pass", -82.2231, 26.6094, 800),
            ("Boca Grande Pass", -82.2588, 26.7099, 1000),
        ),
        # west of the grid above the Lee region's outer box, and north of the grid (Gasparilla Sound, Charlotte
        # Harbor), so the joined map has no square holes there
        outer=((348000, 2957000, 369000, 2970000), (369000, 2965000, 406000, 2970000)),
        # the Sanibel Causeway's B and C spans, closed as in the Lee region, and the false bridges across Redfish
        # Pass, left out as in the Lee region
        closed_bridges=("124115", "124114"),
        ignore_bridges=("1065356482", "1065356484", "1065356487"),
    ),
}


def get(key):
    return REGIONS[key]
