"""Rasterize Cape Coral water into a 5 m grid and report connectivity of salt canals to open water."""
import json
import numpy as np
import geopandas as gpd
from rasterio import features
from rasterio.transform import from_origin
from scipy import ndimage

RES = 5.0
X0, X1, Y0, Y1 = 390000, 412000, 2930000, 2962000
W, H = int((X1 - X0) / RES), int((Y1 - Y0) / RES)
TRANSFORM = from_origin(X0, Y1, RES, RES)
OPEN = {"MATLACHA PASS", "CALOOSAHATCHEE RIVER", "CHARLOTTE HARBOR", "SAN CARLOS BAY", "REDFISH COVE"}

# class codes in the water raster
LAND, FRESH, SALT, OPENW = 0, 1, 2, 3


def load_canals():
    c = gpd.read_file("data/lee_canals.geojson").set_crs(26917, allow_override=True)
    c["kind"] = np.where(c.NAME.isin(OPEN), "open", c.WATER_TYPE.str.lower())
    return c


def rasterize(gdf, value, all_touched):
    return features.rasterize(((g, value) for g in gdf.geometry), out_shape=(H, W),
                              transform=TRANSFORM, fill=0, all_touched=all_touched, dtype="uint8")


def main():
    c = load_canals()
    fresh = rasterize(c[c.kind == "fresh"], FRESH, True)
    salt = rasterize(c[c.kind == "salt"], SALT, True)
    openw = rasterize(c[c.kind == "open"], OPENW, False)
    water = np.zeros((H, W), np.uint8)
    water[fresh > 0] = FRESH
    water[salt > 0] = SALT       # salt wins over fresh where they touch
    water[openw > 0] = OPENW
    # extend open water with the county's full bay/river polygons (city layer clips them near shore)
    hy = gpd.read_file("data/lee_hydro_tidal_wide.geojson").to_crs(26917)
    big = hy[hy.CODE.isin(["B", "S"]) & (hy.area > 1e6)]
    bigr = rasterize(big, 1, False)
    water[(bigr > 0) & (water == LAND)] = OPENW
    np.save("out/water_lee.npy", water)

    nav = (water == SALT) | (water == OPENW)
    lab, n = ndimage.label(nav, structure=np.ones((3, 3)))
    open_labels = np.unique(lab[water == OPENW])
    open_labels = open_labels[open_labels > 0]
    sizes = ndimage.sum(np.ones_like(lab), lab, index=np.arange(1, n + 1))
    salt_in_open = np.isin(lab, open_labels) & (water == SALT)
    total_salt = (water == SALT).sum()
    print(f"grid {W}x{H} @ {RES} m; components={n}; open-water components={len(open_labels)}")
    print(f"salt canal cells connected to open water: {salt_in_open.sum()/total_salt:.1%}")
    # list disconnected salt components by size
    disc = [(i + 1, int(sizes[i])) for i in range(n) if (i + 1) not in set(open_labels)]
    disc.sort(key=lambda t: -t[1])
    print("largest disconnected salt components (cells):", disc[:25])
    print("count disconnected:", len(disc), "cells:", sum(s for _, s in disc))
    np.save("out/nav_labels.npy", lab.astype(np.int32))
    json.dump({"open_labels": open_labels.tolist()}, open("out/nav_meta.json", "w"))


if __name__ == "__main__":
    main()
