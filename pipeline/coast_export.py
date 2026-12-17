"""Compact JSON for a region's boat-time page: basemap, pass labels, route tree, bridges and homes.

    python3 pipeline/coast_export.py naples        # writes out/<region>/web/data.json
    python3 pipeline/coast_merge.py naples lee     # joins the regions into the page's one map file

The basemap comes from the OSM coastline water (smooth outlines), plus the region's tidal water layer where it
has one, split into the Gulf and inner water, with open water and lakes drawn from the rasters. Coordinates are
meters from the grid origin, delta-encoded as in the Cape Coral export. Homes are included once
coast_route.py's tree step has run on the parcels.
"""
import json
import os
import re
import sys

import geopandas as gpd
import numpy as np
import pandas as pd
from pyproj import Transformer
from rasterio import features
from shapely import make_valid, union_all
from shapely.geometry import box, shape
from shapely.geometry.polygon import orient

import region
from coast_route import CLASS_NAMES, CRUISE, MPH

STATUS = {"route": 0, "gulf": 1, "unreached": 3}      # 2 was Cape Coral's freshwater canals; lake lots stay out
ZIP_CITY = {"34145": "Marco Island", "34146": "Marco Island", "34140": "Goodland", "34134": "Bonita Springs",
            "34135": "Bonita Springs"}                  # every other Collier ZIP in the grid is Naples
PARCELS = {"naples": "Collier County Property Appraiser (parcels)",
           "lee": "Lee County GIS (tidal water, parcels)",
           "pine": "Lee County GIS (tidal water, parcels)"}


def enc(cs, x0, y0):
    cs = np.round(np.asarray(cs)[:, :2] - [x0, y0]).astype(np.int64)
    d = np.diff(cs, axis=0, prepend=[[0, 0]])
    keep = np.ones(len(d), bool)
    keep[1:] = np.any(d[1:] != 0, axis=1)
    cs = cs[keep]
    return np.diff(cs, axis=0, prepend=[[0, 0]]).ravel().tolist()


def rings(geom, rg, tol, min_area=200):
    """Simplify and orient polygons (exterior CCW, holes CW) so they fill with nonzero."""
    g = geom.simplify(tol, preserve_topology=True)
    polys = [g] if g.geom_type == "Polygon" else [p for p in getattr(g, "geoms", []) if p.geom_type == "Polygon"]
    out = []
    for p in polys:
        if p.area < min_area:
            continue
        p = orient(p, sign=1.0)
        for ring in [p.exterior, *p.interiors]:
            if len(ring.coords) >= 4:
                out.append(enc(ring.coords, rg.x0, rg.y0))
    return out


def mask_shape(mask, rg):
    """Polygons of a boolean raster, in UTM."""
    polys = [shape(g) for g, v in features.shapes(mask.astype(np.uint8), mask=mask, transform=rg.transform) if v]
    return union_all(polys) if polys else None


ORD = re.compile(r"^(\d+)(ST|ND|RD|TH)$")
KEEP_UPPER = {"SW", "SE", "NW", "NE", "N", "S", "E", "W", "II", "III", "IV"}


def pretty(addr):
    words = []
    for w in str(addr).split():
        m = ORD.match(w)
        words.append(w if w in KEEP_UPPER or w.isdigit() else m.group(1) + m.group(2).lower() if m else w.capitalize())
    return " ".join(words)


def main(key="naples"):
    rg = region.get(key)
    frame = box(rg.x0, rg.y0, rg.x1, rg.y1)
    water = np.load(f"{rg.out}/water.npy")
    openw = np.load(f"{rg.out}/open.npy")

    coast = gpd.read_file(f"{rg.data}coastal.geojson").to_crs(26917)
    parts = [g.intersection(frame) for g in coast.geometry]
    if os.path.exists(f"{rg.data}hydro_tidal.geojson"):
        hy = gpd.read_file(f"{rg.data}hydro_tidal.geojson").to_crs(26917)
        parts += [make_valid(g).intersection(frame) for g in hy.geometry if g is not None]
    tidal = union_all(parts)
    gulf = mask_shape(water[::2, ::2] == 2, region.Region(**{**rg.__dict__, "res": rg.res * 2}))
    inner = tidal.difference(gulf.buffer(1)) if gulf is not None else tidal
    open_inner = mask_shape(openw[::2, ::2] & (water[::2, ::2] == 1), region.Region(**{**rg.__dict__, "res": rg.res * 2}))
    lakes = mask_shape(water[::2, ::2] == 3, region.Region(**{**rg.__dict__, "res": rg.res * 2}))
    outer = []                                   # open water around the grid, for the joined map
    for bx in rg.outer:
        g = union_all([c.intersection(box(*bx)) for c in coast.geometry])
        if not g.is_empty:
            outer += rings(g, rg, 15, 20000)
    base = {
        "gulf": rings(gulf, rg, 8, 5000) + outer,
        "tidal": rings(inner, rg, 2.5, 120),
        "open": rings(open_inner, rg, 10, 4000) if open_inner is not None else [],
        "lakes": rings(lakes, rg, 12, 6000) if lakes is not None else [],
    }

    to_utm = Transformer.from_crs(4326, 26917, always_xy=True)
    labels, seen = [], set()
    for name, lon, lat, _ in rg.passes:
        if name in seen:
            continue
        seen.add(name)
        x, y = to_utm.transform(lon, lat)
        labels.append([name, [[round(x - rg.x0), round(y - rg.y0)]]])

    out = {
        "meta": {"region": rg.key, "title": rg.title, "origin_utm17n": [rg.x0, rg.y0], "res_m": rg.res,
                 "mph": MPH, "cruise_mph": CRUISE, "classes": CLASS_NAMES,
                 "sources": ["OpenStreetMap contributors (coastline, water, bridges; ODbL)",
                             "FWC manatee protection zones (68C-22)", "USDOT BTS National Bridge Inventory",
                             PARCELS[rg.key]]},
        "base": base, "labels": labels,
    }
    cr = json.load(open(f"{rg.out}/crossings.json"))["crossings"]
    out["bridges"] = [[c["x"], c["y"], c["clearance_in"] if c["clearance_in"] else -1, c["name"],
                       0 if c["kind"] == "road" else 1] for c in cr]
    if os.path.exists(f"{rg.out}/tree.json") and os.path.exists(f"{rg.out}/parcel_results.parquet"):
        tree = json.load(open(f"{rg.out}/tree.json"))
        res = pd.read_parquet(f"{rg.out}/parcel_results.parquet")
        res = res[res.status.isin(STATUS)].copy()
        addr_path = f"data/{rg.key}_addresses.parquet"
        if os.path.exists(addr_path):              # every street address on each routed lot (condo units share it)
            addrs = pd.read_parquet(addr_path)
            res = res.merge(addrs, left_on="folio", right_on="fln", how="inner")
            res["a"] = res.addr.map(pretty)
        else:                                      # addresses not joined yet: label lots by folio (test build)
            res["a"] = "Parcel " + res.folio.astype(str)
            res["zip"], res["city"] = "", ""
            out["meta"]["test"] = "no addresses yet"
        res["zip"] = res["zip"].fillna("").astype(str).str[:5]
        res["city"] = [c if c else ZIP_CITY.get(z, "Naples") for c, z in zip(res.city.fillna(""), res["zip"])]
        res["rank"] = res.status.map({"route": 0, "gulf": 1, "unreached": 3})
        res = res.sort_values(["a", "rank", "minutes"]).drop_duplicates(["a", "city"])
        cities = sorted(res.city.unique())
        out["meta"]["cities"] = cities
        out["tree"] = {"v": np.round(np.array(tree["verts"])).astype(int).ravel().tolist(), "p": tree["parent"],
                       "k": tree["key"], "roots": tree["roots"], "names": tree["names"], "b": tree["bridges"]}
        out["homes"] = {
            "a": res.a.tolist(), "z": res["zip"].tolist(), "c": [cities.index(c) for c in res.city],
            "x": np.round(res.hx - rg.x0).astype(int).tolist(), "y": np.round(res.hy - rg.y0).astype(int).tolist(),
            "v": res.vertex.astype(int).tolist(), "s": res.status.map(STATUS).astype(int).tolist(),
        }
    os.makedirs(f"{rg.out}/web", exist_ok=True)
    s = json.dumps(out, separators=(",", ":"))
    open(f"{rg.out}/web/data.json", "w").write(s)
    sizes = {k: len(json.dumps(v, separators=(",", ":"))) for k, v in base.items()}
    print("data.json bytes:", len(s), "| base:", sizes,
          "| homes:", len(out["homes"]["a"]) if "homes" in out else "not yet (no parcels)")


if __name__ == "__main__":
    main(*sys.argv[1:])
