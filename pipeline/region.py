"""Regions for the coastline-based boat-time tools: Naples and Marco Island (Collier County), and Fort Myers,
Fort Myers Beach, Sanibel, Captiva, Bonita Springs and Estero (Lee County). Every coast_*.py step takes a key.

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
    ),
}


def get(key):
    return REGIONS[key]
