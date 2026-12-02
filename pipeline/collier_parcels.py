"""Collier County parcels for the Naples and Marco Island tool: site address, ZIP and lot polygon.

    python3 pipeline/collier_parcels.py            # data/naples_parcels.parquet and data/naples_addresses.parquet

Inputs, downloaded by hand from the Collier County Property Appraiser (Data Downloads page) into data/:
  parcel_polygon_shape_file.zip   lot polygons (PARCEL_POLYGON.shp, WGS84) keyed by folio (FLN)
  int_parcels_csv.zip             one row per folio with the site address

Only the folio, the site address, city and ZIP, and the use code are read. Owner names, mailing addresses,
values and exemptions are never loaded. The routes run on the lots (one per polygon); the addresses join them
in coast_export.py through GisFlnNum, the lot each address sits on, so every unit of a condo building shares
its building's route. Without the CSV the routes still run; the addresses join later.
"""
import glob
import io
import os
import sys
import tempfile
import zipfile

import geopandas as gpd
import pandas as pd
import pyogrio

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import region  # noqa: E402

POLY_ZIP = "data/parcel_polygon_shape_file.zip"
CSV_ZIP = "data/int_parcels_csv.zip"
FOLIO = ["FLN", "FOLIO"]       # the lot polygons' folio column


def pick(cols, wanted):
    up = {c.upper(): c for c in cols}
    for w in wanted:
        if w in up:
            return up[w]
    return None


ADDR_COLS = {"GisFlnNum": "fln", "SiteStreetAddress": "addr", "SiteCity": "city", "SiteZipCode": "zip",
             "UseCode": "use"}


def read_csv(path):
    with zipfile.ZipFile(path) as z:
        name = next(n for n in z.namelist() if n.lower().endswith(".csv"))
        with z.open(name) as f:
            head = io.TextIOWrapper(f, encoding="utf-8-sig").readline()
        cols = [c.strip().strip('"') for c in head.strip().split(",")]
        missing = [c for c in ADDR_COLS if c not in cols]
        if missing:
            sys.exit(f"{name}: columns {missing} not found; the appraiser changed the layout, update ADDR_COLS")
        with z.open(name) as f:
            df = pd.read_csv(f, usecols=list(ADDR_COLS), dtype=str, encoding="utf-8-sig")
    print(f"{name}: {len(df):,} rows (address columns only)")
    return df.rename(columns=ADDR_COLS)


def read_polys(path):
    tmp = tempfile.mkdtemp(prefix="collier_parcels_")
    with zipfile.ZipFile(path) as z:
        z.extractall(tmp)
    shp = sorted(glob.glob(os.path.join(tmp, "**", "*.shp"), recursive=True), key=os.path.getsize)[-1]
    cols = list(pyogrio.read_info(shp)["fields"])
    fcol = pick(cols, FOLIO)
    if not fcol:
        sys.exit(f"no folio column in {cols}")
    g = gpd.read_file(shp, columns=[fcol], engine="pyogrio")     # the folio only: no other attributes
    print(f"{os.path.basename(shp)}: {len(g):,} polygons, crs {g.crs}")
    return g.rename(columns={fcol: "folio"}).to_crs(26917)


def main(key="naples"):
    rg = region.get(key)
    norm = lambda col: col.astype(str).str.replace(r"\D", "", regex=True).str.lstrip("0")
    polys = read_polys(POLY_ZIP)
    polys = polys[polys.folio.notna()].cx[rg.x0:rg.x1, rg.y0:rg.y1].reset_index(drop=True)
    polys["folio"] = norm(polys.folio)
    polys.to_parquet(f"data/{rg.key}_parcels.parquet")
    print(f"{len(polys):,} lots in the {rg.title} grid -> data/{rg.key}_parcels.parquet")
    if not os.path.exists(CSV_ZIP):
        print(f"{CSV_ZIP} not found: the routes can run; rerun once it is in data/ to add addresses")
        return
    a = read_csv(CSV_ZIP)
    a["fln"] = norm(a.fln)
    a["addr"] = a.addr.fillna("").str.replace(r"\s+", " ", regex=True).str.strip().str.upper()
    a = a[a.addr.str.match(r"^\d+[A-Z]? ") & a.fln.isin(set(polys.folio))]
    a["city"] = a.city.fillna("").str.strip().str.title()
    a["zip"] = a["zip"].fillna("").str.strip().str[:5]
    a = a.drop_duplicates(["fln", "addr", "city"])
    a.to_parquet(f"data/{rg.key}_addresses.parquet")
    print(f"{len(a):,} street addresses on {a.fln.nunique():,} lots -> data/{rg.key}_addresses.parquet")


if __name__ == "__main__":
    main(*sys.argv[1:])
