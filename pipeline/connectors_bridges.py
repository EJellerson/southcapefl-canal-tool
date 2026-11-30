"""Connect canal pieces under known bridges (OpenStreetMap + National Bridge Inventory).

Canal polygons were cut from the inverse of parcels, so they break at every road right-of-way.
A crossing becomes navigable only where a bridge is mapped (OSM bridge=* on a road/path, or an NBI
structure that is not a culvert). Culverts and unmapped crossings stay closed.
Outputs: out/connectors.npy (bool), out/crossing_ids.npy (int32 crossing id+1),
         out/crossings.json (one record per crossing, dual carriageways merged)
"""
import json

import geopandas as gpd
import numpy as np
from rasterio import features
from scipy import ndimage
from shapely.geometry import LineString, Point

from build_raster import H, OPENW, RES, SALT, TRANSFORM, W, X0, Y1

Y0 = Y1 - H * RES
SEARCH_M, GAP_MAX = 75, 110


def connect(salt, cx, cy, d, half_len):
    """Corridor across a road at (cx, cy) with road direction d; None if water isn't on both sides."""
    c, r = int((cx - X0) / RES), int((Y1 - cy) / RES)
    rad = int(SEARCH_M / RES) + 1
    r0, r1, c0, c1 = max(r - rad, 0), min(r + rad + 1, H), max(c - rad, 0), min(c + rad + 1, W)
    rr, cc = np.nonzero(salt[r0:r1, c0:c1])
    if len(rr) == 0:
        return None
    wx = X0 + (cc + c0 + 0.5) * RES - cx
    wy = Y1 - (rr + r0 + 0.5) * RES - cy
    along = wx * d[0] + wy * d[1]
    perp = -wx * d[1] + wy * d[0]
    ok = np.abs(along) <= half_len + 12
    pts = []
    for side in (1, -1):
        m = ok & (np.sign(perp) == side)
        if not m.any():
            return None
        j = np.argmin(np.abs(perp[m]) + 0.5 * np.abs(along[m]))
        pts.append((wx[m][j] + cx, wy[m][j] + cy))
    if np.hypot(pts[0][0] - pts[1][0], pts[0][1] - pts[1][1]) > GAP_MAX:
        return None
    return LineString(pts)


def main():
    water = np.load("out/water_lee.npy")
    salt = (water == SALT) | (water == OPENW)
    dsalt = ndimage.distance_transform_edt(~salt) * RES

    cands = []   # (corridor geometry, source, name, extra)
    osm = gpd.read_file("data/osm_road_bridges.geojson").to_crs(26917)
    for _, b in osm.iterrows():
        g = b.geometry
        if g is None or g.is_empty:
            continue
        g = g if g.geom_type == "LineString" else max(g.geoms, key=lambda x: x.length)
        mid = g.interpolate(0.5, normalized=True)
        c, r = int((mid.x - X0) / RES), int((Y1 - mid.y) / RES)
        if not (0 <= r < H and 0 <= c < W) or dsalt[r, c] > SEARCH_M:
            continue
        a, z = np.array(g.coords[0][:2]), np.array(g.coords[-1][:2])
        d = (z - a) / (np.linalg.norm(z - a) or 1)
        line = connect(salt, mid.x, mid.y, d, g.length / 2)
        if line is not None:
            nm = b.get("name"); cands.append((line, "OSM", nm.strip() if isinstance(nm, str) else "", {}))

    nbi = gpd.read_file("data/nbi_bridges.geojson").set_crs(26917, allow_override=True)
    roads = gpd.read_file("data/roads.geojson").set_crs(26917, allow_override=True)
    roads = roads[roads.geometry.notna()].reset_index(drop=True)
    sidx = roads.sindex
    culverts = []
    for _, b in nbi.iterrows():
        x, y = b.geometry.x, b.geometry.y
        c, r = int((x - X0) / RES), int((Y1 - y) / RES)
        if not (0 <= r < H and 0 <= c < W) or dsalt[r, c] > SEARCH_M:
            continue
        if b.STRUCTURE_TYPE_043B == "19":
            culverts.append((x, y, str(b.FEATURES_DESC_006A).title()))
            continue
        near = sidx.nearest(Point(x, y), max_distance=60, return_all=False)
        if near.size == 0:
            continue
        road = roads.geometry.values[near[1][0]]
        s = road.project(Point(x, y))
        p0, p1 = road.interpolate(max(s - 8, 0)), road.interpolate(min(s + 8, road.length))
        d = np.array([p1.x - p0.x, p1.y - p0.y]); d /= (np.linalg.norm(d) or 1)
        bp = road.interpolate(s)
        line = connect(salt, bp.x, bp.y, d, 15)
        if line is not None:
            cands.append((line, "NBI", str(b.FACILITY_CARRIED_007).title(),
                          {"over": str(b.FEATURES_DESC_006A).title(), "year": int(b.YEAR_BUILT_027 or 0)}))

    shapes = [(ln.buffer(4.5, cap_style=2), i + 1) for i, (ln, *_rest) in enumerate(cands)]
    cid = features.rasterize(shapes, out_shape=(H, W), transform=TRANSFORM, fill=0, all_touched=True,
                             dtype="int32") if shapes else np.zeros((H, W), np.int32)
    conn = cid > 0
    # merge overlapping corridors (dual carriageways, OSM + NBI duplicates) into crossings
    lab, n = ndimage.label(ndimage.binary_dilation(conn, iterations=2) & (conn | salt) & ~salt | conn,
                           structure=np.ones((3, 3)))
    lab = np.where(conn, lab, 0)
    crossings = {}
    for i, (ln, src, name, extra) in enumerate(cands):
        mx, my = ln.interpolate(0.5, normalized=True).coords[0]
        c, r = int((mx - X0) / RES), int((Y1 - my) / RES)
        k = int(lab[r, c])
        if k == 0:
            continue
        rec = crossings.setdefault(k, {"x": round(mx - X0), "y": round(my - Y0), "names": set(), "src": set(), "year": 0})
        if name:
            rec["names"].add(name)
        rec["src"].add(src)
        rec["year"] = max(rec["year"], extra.get("year", 0))
    ids = sorted(crossings)
    remap = np.zeros(lab.max() + 1, np.int32)
    out = []
    for j, k in enumerate(ids):
        remap[k] = j + 1
        r = crossings[k]
        out.append({"id": j, "x": r["x"], "y": r["y"], "name": sorted(r["names"])[0] if r["names"] else "",
                    "src": sorted(r["src"]), "year": r["year"]})
    crossing_ids = remap[lab]
    np.save("out/connectors.npy", conn)
    np.save("out/crossing_ids.npy", crossing_ids)
    json.dump({"crossings": out, "culverts": [{"x": round(x - X0), "y": round(y - Y0), "over": o} for x, y, o in culverts]},
              open("out/crossings.json", "w"))
    print(f"bridge corridors: {len(cands)} (OSM {sum(c[1]=='OSM' for c in cands)}, NBI {sum(c[1]=='NBI' for c in cands)})"
          f" -> crossings: {len(out)}; NBI culverts kept closed: {len(culverts)}")
    navlab, _ = ndimage.label(salt | conn, structure=np.ones((3, 3)))
    ol = np.unique(navlab[water == OPENW]); ol = ol[ol > 0]
    s = water == SALT
    print(f"salt canal cells connected to open water: {(np.isin(navlab, ol) & s).sum() / s.sum():.1%}")


if __name__ == "__main__":
    main()
