"""Lee County parcels for the Lee County boat-time regions: lot polygon, site address and ZIP. The lee region
takes Fort Myers, North Fort Myers, Fort Myers Beach, Sanibel, Captiva, Bonita Springs and Estero; the pine region
takes Pine Island (Bokeelia, St. James City), Matlacha, Matlacha Isles, Boca Grande and the islands of Pine Island
Sound (Upper Captiva, Cayo Costa, Useppa Island).

    python3 pipeline/lee_parcels.py              # data/lee_parcels.parquet and data/lee_addresses.parquet
    python3 pipeline/lee_parcels.py pine         # data/pine_parcels.parquet and data/pine_addresses.parquet
    python3 pipeline/lee_parcels.py lee fetch    # download again (otherwise data/lee_parcels_src.parquet is reused)

Lee County's public parcel layer (gismapserver.leegov.com, Layers/ParcelAddress) answers from Claude's cloud
workspace as well as locally. Only the strap, the site address (house number and street), city and ZIP are
requested: owner names, mailing addresses, values, sales and exemptions are never downloaded.

Condo units are separate parcels stacked on their building's lot, so lots are deduplicated by shape and every
unit's street address joins its lot (the same layout as collier_parcels.py). Cape Coral is left out on purpose:
its homes come from the Cape Coral tool's own routes (cape_regional.py), at its 6.5 mph canal rule.
"""
import os
import sys

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import region  # noqa: E402
from arcgis import fetch_all  # noqa: E402

URL = "https://gismapserver.leegov.com/gisserver910/rest/services/Layers/ParcelAddress/MapServer/0"
CITIES = {
    "lee": ("FORT MYERS", "NORTH FORT MYERS", "FORT MYERS BEACH", "SANIBEL", "CAPTIVA", "BONITA SPRINGS", "ESTERO",
            "NAPLES"),
    "pine": ("BOKEELIA", "SAINT JAMES CITY", "MATLACHA", "MATLACHA ISLES", "BOCA GRANDE", "UPPER CAPTIVA",
             "CAYO COSTA", "USEPPA ISLAND"),
}
FIELDS = "OBJECTID,STRAP,SITENUMBER,SITESTREET,SITECITY,SITEZIP"     # nothing else, ever


def download(rg, src):
    w, s, e, n = rg.bbox
    cities = CITIES[rg.key]
    where = "SITECITY IN (" + ",".join(f"'{c}'" for c in cities) + ")"
    fc = fetch_all(URL, where=where, out_fields=FIELDS, max_offset=0.3,
                   geometry={"geometry": f"{w},{s},{e},{n}", "geometryType": "esriGeometryEnvelope", "inSR": 4326,
                             "spatialRel": "esriSpatialRelIntersects"})
    g = gpd.GeoDataFrame.from_features(fc["features"], crs=26917)
    g.to_parquet(src)
    print(f"{len(g):,} parcels in {', '.join(c.title() for c in cities)} -> {src}")


def main(key="lee", *flags):
    rg = region.get(key)
    src = f"data/{rg.key}_parcels_src.parquet"
    if "fetch" in flags or not os.path.exists(src):
        download(rg, src)
    g = gpd.read_parquet(src)
    g = g[g.geometry.notna() & ~g.geometry.is_empty].cx[rg.x0:rg.x1, rg.y0:rg.y1].copy()

    # one lot per distinct shape (condo units share their building's polygon)
    shape_key = shapely.to_wkb(shapely.transform(g.geometry.values, lambda xy: np.round(xy, 1)))
    g["folio"] = pd.factorize(pd.Series(shape_key, index=g.index))[0].astype(str)
    lots = g.drop_duplicates("folio")[["folio", "geometry"]].reset_index(drop=True)
    lots.to_parquet(f"data/{rg.key}_parcels.parquet")
    print(f"{len(lots):,} lots in the {rg.title} grid -> data/{rg.key}_parcels.parquet")

    num = g.SITENUMBER.fillna("").astype(str).str.strip()
    street = g.SITESTREET.fillna("").astype(str).str.replace(r"\s+", " ", regex=True).str.strip().str.upper()
    a = pd.DataFrame({"fln": g.folio, "addr": (num + " " + street).str.strip(),
                      "city": g.SITECITY.fillna("").str.strip().str.title(),
                      "zip": g.SITEZIP.fillna("").astype(str).str.strip().str[:5]})
    a = a[a.addr.str.match(r"^\d+[A-Z]? ")].drop_duplicates(["fln", "addr", "city"])
    a.to_parquet(f"data/{rg.key}_addresses.parquet")
    print(f"{len(a):,} street addresses on {a.fln.nunique():,} lots -> data/{rg.key}_addresses.parquet")


if __name__ == "__main__":
    main(*sys.argv[1:])
