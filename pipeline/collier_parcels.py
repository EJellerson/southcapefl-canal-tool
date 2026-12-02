"""Collier County parcels for the Naples and Marco Island tool: site address, ZIP and lot polygon.

    python3 pipeline/collier_parcels.py            # writes data/naples_parcels.parquet

Inputs, downloaded by hand from the Collier County Property Appraiser (Data Downloads page) into data/:
  parcel_polygon_shape_file.zip   lot polygons keyed by folio
  int_parcels_csv.zip             one row per folio with the site address

Only the folio, site address and ZIP are read. Owner names and mailing addresses are never loaded.
"""
import glob
import io
import os
import re
import sys
import tempfile
import zipfile

import geopandas as gpd
import pandas as pd

import region

POLY_ZIP = "data/parcel_polygon_shape_file.zip"
CSV_ZIP = "data/int_parcels_csv.zip"
# candidate column names, most specific first
FOLIO = ["FOLIO", "FOLIOID", "FOLIO_ID", "PARCELID", "PARCEL_ID", "STRAP"]
SITE_NUM = ["SITE_NUM", "SITENUM", "SITE_STNUM", "STNUM", "SITE_HOUSE", "HOUSE_NO"]
SITE_STREET = ["SITE_STREET", "SITESTREET", "SITE_STNAME", "STNAME", "SITE_ST"]
SITE_ADDR = ["SITE_ADDRESS", "SITEADDRESS", "SITE_ADDR", "SITEADDR", "SITE_ADD", "PROPERTY_ADDRESS", "LOCATION"]
SITE_ZIP = ["SITE_ZIP", "SITEZIP", "SITE_ZIPCODE", "ZIP_SITE"]
SITE_CITY = ["SITE_CITY", "SITECITY"]
NEVER = re.compile(r"NAME|OWNER|MAIL|ATTN|CARE", re.I)


def pick(cols, wanted):
    up = {c.upper(): c for c in cols}
    for w in wanted:
        if w in up:
            return up[w]
    return None


def read_csv(path):
    with zipfile.ZipFile(path) as z:
        name = next(n for n in z.namelist() if n.lower().endswith((".csv", ".txt")))
        with z.open(name) as f:
            head = io.TextIOWrapper(f, encoding="latin-1").readline()
        sep = "|" if head.count("|") > head.count(",") else ","
        cols = [c.strip().strip('"') for c in head.strip().split(sep)]
        print(f"{name}: {len(cols)} columns (owner and mailing columns skipped): "
              f"{[c for c in cols if not NEVER.search(c)]}")
        use = {k: pick(cols, v) for k, v in (("folio", FOLIO), ("num", SITE_NUM), ("street", SITE_STREET),
                                              ("addr", SITE_ADDR), ("zip", SITE_ZIP), ("city", SITE_CITY))}
        use = {k: v for k, v in use.items() if v and not NEVER.search(v)}
        if "folio" not in use or not ({"addr"} <= set(use) or {"num", "street"} <= set(use)):
            sys.exit(f"could not find folio and site address columns: {use}; update the lists at the top")
        with z.open(name) as f:
            df = pd.read_csv(f, sep=sep, usecols=list(use.values()), dtype=str, encoding="latin-1")
    df = df.rename(columns={v: k for k, v in use.items()})
    if "addr" not in df:
        df["addr"] = (df.num.fillna("").str.strip() + " " + df.street.fillna("").str.strip()).str.strip()
    return df


def read_polys(path):
    tmp = tempfile.mkdtemp(prefix="collier_parcels_")
    with zipfile.ZipFile(path) as z:
        z.extractall(tmp)
    shp = sorted(glob.glob(os.path.join(tmp, "**", "*.shp"), recursive=True), key=os.path.getsize)[-1]
    g = gpd.read_file(shp)
    print(f"{os.path.basename(shp)}: {len(g):,} polygons, crs {g.crs}, columns {list(g.columns)}")
    fcol = pick(g.columns, FOLIO)
    if not fcol:
        sys.exit(f"no folio column in {list(g.columns)}")
    return g[[fcol, "geometry"]].rename(columns={fcol: "folio"}).to_crs(26917)


def main(key="naples"):
    rg = region.get(key)
    polys = read_polys(POLY_ZIP)
    polys = polys.cx[rg.x0:rg.x1, rg.y0:rg.y1]
    attrs = read_csv(CSV_ZIP)
    norm = lambda s: s.astype(str).str.replace(r"\D", "", regex=True).str.lstrip("0")
    polys["k"], attrs["k"] = norm(polys.folio), norm(attrs.folio)
    df = polys.merge(attrs.drop(columns="folio").drop_duplicates("k"), on="k", how="left")
    df["addr"] = df.addr.fillna("").str.replace(r"\s+", " ", regex=True).str.strip().str.upper()
    df = df[df.addr.str.match(r"^\d")]          # parcels with a street number
    df["zip"] = df.get("zip", pd.Series("", index=df.index)).fillna("").str[:5]
    out = gpd.GeoDataFrame(df[["folio", "addr", "zip"] + (["city"] if "city" in df else [])],
                           geometry=df.geometry, crs=26917)
    out.to_parquet(f"data/{rg.key}_parcels.parquet")
    print(f"{len(out):,} addressed parcels in the {rg.title} grid -> data/{rg.key}_parcels.parquet")


if __name__ == "__main__":
    main(*sys.argv[1:])
