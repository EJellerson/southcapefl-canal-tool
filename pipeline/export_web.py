"""Export compact JSON for the web tool: basemap, route tree, waterfront homes."""
import json
import re
import sys

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import box

from build_raster import H, OPEN, RES, X0, Y1

Y0 = Y1 - H * RES
VIEW = box(381000, 2925000, 421000, 2968000)
STATUS = {"route": 0, "open": 1, "fresh": 2, "unreached": 3}


def enc_coords(cs):
    cs = np.round(np.asarray(cs)[:, :2] - [X0, Y0]).astype(np.int64)
    d = np.diff(cs, axis=0, prepend=[[0, 0]])
    keep = np.ones(len(d), bool)
    keep[1:] = np.any(d[1:] != 0, axis=1)          # drop zero-length steps
    cs = cs[keep]
    d = np.diff(cs, axis=0, prepend=[[0, 0]])
    return d.ravel().tolist()


def rings(geoms, tol, min_area=40):
    """Union, clip, simplify and orient polygons (exterior CCW, holes CW) so they fill with nonzero."""
    from shapely import union_all
    from shapely.geometry.polygon import orient
    geoms = [g for g in geoms if g is not None and not g.is_empty]
    if not geoms:
        return []
    g = union_all([x.buffer(0) for x in geoms]).intersection(VIEW).simplify(tol, preserve_topology=True)
    polys = [g] if g.geom_type == "Polygon" else [p for p in getattr(g, "geoms", []) if p.geom_type == "Polygon"]
    out = []
    for p in polys:
        if p.area < min_area:
            continue
        p = orient(p, sign=1.0)
        for ring in [p.exterior, *p.interiors]:
            if len(ring.coords) >= 4:
                out.append(enc_coords(ring.coords))
    return out


def lines(geoms, tol):
    out = []
    for g in geoms:
        if g is None or g.is_empty:
            continue
        g = g.intersection(VIEW).simplify(tol)
        parts = [g] if g.geom_type == "LineString" else [p for p in getattr(g, "geoms", []) if p.geom_type == "LineString"]
        for ln in parts:
            if len(ln.coords) >= 2:
                out.append(enc_coords(ln.coords))
    return out


ORD = re.compile(r"^(\d+)(ST|ND|RD|TH)$")
KEEP_UPPER = {"SW", "SE", "NW", "NE", "N", "S", "E", "W", "II", "III"}


def pretty(addr):
    words = []
    for w in str(addr).split():
        if w in KEEP_UPPER:
            words.append(w)
        elif ORD.match(w):
            m = ORD.match(w)
            words.append(m.group(1) + m.group(2).lower())
        elif w.isdigit():
            words.append(w)
        else:
            words.append(w.capitalize())
    return " ".join(words)


def main(tag="final"):
    canals = gpd.read_file("data/lee_canals.geojson").set_crs(26917, allow_override=True)
    hydro = gpd.read_file("data/lee_hydro_tidal_wide.geojson").to_crs(26917)
    roads = gpd.read_file("data/major_roads.geojson").set_crs(26917, allow_override=True)
    hp = gpd.read_file("data/lee_hydropoly.geojson").set_crs(26917, allow_override=True)
    mangrove = hp[(hp.TYPE == "HIDDEN") & (hp.WATERTYPE == "TIDAL") & (hp.CODE == "M")]

    big_open = hydro[(hydro.TYPE == "WATER") & (hydro.WATERTYPE == "TIDAL") & hydro.CODE.isin(["B", "S"])
                     & (hydro.area > 2e5)]
    shore = hydro[(hydro.TYPE == "WATER") & (hydro.WATERTYPE == "TIDAL") & ~hydro.index.isin(big_open.index)]
    base = {
        "open": rings(list(big_open.geometry) + list(canals[canals.NAME.isin(OPEN)].geometry), 4),
        "tidal": rings(shore.geometry, 3, min_area=150),
        "mangrove": rings(mangrove.geometry, 4, min_area=400),
        "salt": rings(canals[(canals.WATER_TYPE == "SALT") & ~canals.NAME.isin(OPEN)].geometry, 1.5),
        "fresh": rings(canals[canals.WATER_TYPE == "FRESH"].geometry, 1.5),
        "roads": lines(roads.geometry, 6),
    }
    # hand-placed labels: candidate anchors in order of preference, each inside its named county water
    # polygon. The page draws the first candidate that fits the current view (the second ones suit phones).
    labels = [[n, [[x - X0, y - Y0] for x, y in c]] for n, c in [
        ("Caloosahatchee River", [(408900, 2940200), (402482, 2934902)]),
        ("Matlacha Pass", [(391000, 2948750), (393090, 2947503)]),
        ("Charlotte Harbor", [(391200, 2957200)]),
        ("San Carlos Bay", [(398000, 2933200)])]]

    tree = json.load(open(f"out/tree_{tag}.json"))
    res = pd.read_parquet(f"out/parcel_results_{tag}.parquet")
    res = res[res.status.isin(STATUS)].copy()
    res["addr"] = res.SITEADDR.map(pretty)
    res["rank"] = res.status.map({"route": 0, "open": 0, "fresh": 2, "unreached": 3})
    res = res.sort_values(["addr", "rank", "meters"]).drop_duplicates("addr")
    roots = {int(k): v for k, v in tree["roots"].items()}
    names = sorted(set(roots.values()) | set(res["exit"].dropna()))
    homes = {
        "a": res.addr.tolist(),
        "z": res.SITEZIP.fillna("").astype(str).str[:5].tolist(),
        "x": np.round(res.hx - X0).astype(int).tolist(),
        "y": np.round(res.hy - Y0).astype(int).tolist(),
        "v": res.vertex.astype(int).tolist(),
        "s": res.status.map(STATUS).astype(int).tolist(),
        "b": res.bridges.fillna(-1).astype(int).tolist(),
        "o": [names.index(e) if isinstance(e, str) and e in names else -1 for e in res["exit"]],
    }
    verts = np.round(np.array(tree["verts"])).astype(int)
    out = {
        "meta": {"origin_utm17n": [X0, Y0], "res_m": RES, "default_mph": 6.5, "tag": tag,
                 "sources": ["City of Cape Coral GIS (canals)", "Lee County GIS (parcels, water, roads)"]},
        "base": base, "labels": labels,
        "tree": {"v": verts.ravel().tolist(), "p": tree["parent"],
                 "d": np.round(tree["dist"]).astype(int).tolist(),
                 "roots": {str(k): names.index(v) for k, v in roots.items()}, "names": names,
                 "b": tree.get("bridges", {})},
        # [x, y, clearance in inches (-1 unknown), name, 1 if in the City's bridge inventory];
        # the index matches the tree's bridge ids
        "bridges": [[b["x"], b["y"], b["clearance_in"] if b["clearance_in"] is not None else -1, b["name"],
                     0 if b.get("unlisted") else 1]
                    for b in json.load(open("out/bridges_final.json"))["bridges"]],
        "homes": homes,
    }
    s = json.dumps(out, separators=(",", ":"))
    open("out/web/data.json", "w").write(s)
    print("data.json bytes:", len(s), "| homes:", len(res), res.status.value_counts().to_dict())
    print({k: len(json.dumps(v, separators=(',', ':'))) for k, v in base.items()},
          "tree:", len(json.dumps(out["tree"], separators=(",", ":"))),
          "homes:", len(json.dumps(homes, separators=(",", ":"))))


if __name__ == "__main__":
    main(*sys.argv[1:])
