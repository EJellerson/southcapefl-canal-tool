"""Regions for the coastline-based boat-time tools. Naples and Marco Island come first; Fort Myers and
Bonita Springs can reuse every coast_*.py step with their own entry here.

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
    # Routes reach the Gulf only through these passes, as (name, lon, lat, radius_m): the points sit where
    # the inner water meets the Gulf in coast_raster.py's output. Every other contact between inner water
    # and the Gulf (beach outfalls, shallow unmarked cuts) is closed.
    passes: tuple = ()
    # OpenStreetMap dam/weir ways (osm id) that do not block boats, with the evidence in a comment
    ignore_barriers: tuple = ()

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
}


def get(key):
    return REGIONS[key]
