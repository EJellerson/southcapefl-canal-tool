"""Combine all evidence into the final navigable-connection raster.

  1. Mapped bridges (OSM bridge=* roads/paths, NBI non-culvert structures)  -> connect
  2. Narrow road gaps between salt canals (<= ~40 m right-of-way)            -> connect (inferred bridge)
  3. NW Spreader outlet at the former Ceitus boat lift (removed 2008)         -> connect
  4. NBI culverts and OSM culverted waterways                                -> keep closed
Every road crossing on a route is counted as one bridge.
Outputs: out/connectors_final.npy, out/crossing_final_ids.npy (int32, id+1), out/crossings_final.json
"""
import json

import geopandas as gpd
import numpy as np
from rasterio import features
from scipy import ndimage

from build_raster import H, OPENW, RES, SALT, TRANSFORM, W, X0, Y1

Y0 = Y1 - H * RES


def disk_mask(points, radius_m):
    m = np.zeros((H, W), bool)
    rad = int(radius_m / RES) + 1
    yy, xx = np.ogrid[-rad:rad + 1, -rad:rad + 1]
    k = (xx * xx + yy * yy) * RES * RES <= radius_m ** 2
    for x, y in points:
        c, r = int((x - X0) / RES), int((Y1 - y) / RES)
        r0, c0 = r - rad, c - rad
        if r0 < 0 or c0 < 0 or r + rad + 1 > H or c + rad + 1 > W:
            continue
        m[r0:r + rad + 1, c0:c + rad + 1] |= k
    return m


def main():
    water = np.load("out/water_lee.npy")
    salt = (water == SALT) | (water == OPENW)
    mapped = np.load("out/connectors.npy")
    mapped_ids = np.load("out/crossing_ids.npy")
    inferred = np.load("out/connectors_inferred.npy")
    cr = json.load(open("out/crossings.json"))

    # culverts: NBI type 19 + OSM waterways tagged as culverts
    culv_pts = [(c["x"] + X0, c["y"] + Y0) for c in cr["culverts"]]
    oc = gpd.read_file("data/osm_culverts.geojson").to_crs(26917)
    for g in oc.geometry:
        if g is not None and not g.is_empty:
            p = g.interpolate(0.5, normalized=True)
            culv_pts.append((p.x, p.y))
    barrier = disk_mask(culv_pts, 18)
    inferred = inferred & ~barrier & ~ndimage.binary_dilation(mapped, iterations=3)

    outlet = gpd.read_file("data/ceitus_outlet.geojson").to_crs(26917)
    outlet = outlet[outlet.area < 1e6]          # the channel pieces, not Matlacha Pass itself
    outlet_r = features.rasterize(((g, 1) for g in outlet.geometry), out_shape=(H, W), transform=TRANSFORM,
                                  fill=0, all_touched=True, dtype="uint8").astype(bool) & ~salt

    conn = mapped | inferred | outlet_r
    # crossing ids: mapped keep their ids; each inferred blob becomes a new crossing
    crossings = [dict(c, kind="mapped") for c in cr["crossings"]]
    ids = mapped_ids.copy()
    lab, n = ndimage.label(inferred, structure=np.ones((3, 3)))
    centers = ndimage.center_of_mass(inferred, lab, range(1, n + 1))
    base = len(crossings)
    for k, (r, c) in enumerate(centers):
        crossings.append({"id": base + k, "x": round(X0 + (c + 0.5) * RES - X0), "y": round(Y1 - (r + 0.5) * RES - Y0),
                          "name": "", "src": ["inferred"], "year": 0, "kind": "inferred"})
    ids = np.where(lab > 0, lab + base, ids).astype(np.int32)   # stored as id+1 for mapped; fix below
    # mapped ids are stored 1-based already; inferred blobs: lab + base gives 1-based id base+lab
    np.save("out/connectors_final.npy", conn)
    np.save("out/crossing_final_ids.npy", ids)
    json.dump({"crossings": crossings, "culverts": len(culv_pts)}, open("out/crossings_final.json", "w"))

    navlab, _ = ndimage.label(salt | conn, structure=np.ones((3, 3)))
    ol = np.unique(navlab[water == OPENW]); ol = ol[ol > 0]
    s = water == SALT
    print(f"mapped crossings {base}, inferred crossings {n}, culvert barriers {len(culv_pts)}; "
          f"salt canal cells connected to open water: {(np.isin(navlab, ol) & s).sum() / s.sum():.1%}")


if __name__ == "__main__":
    main()
