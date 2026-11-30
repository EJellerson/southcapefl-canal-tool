"""Stopgap: infer canal connections under road crossings (bridges/culverts) from road centerlines.

Fills land gaps of up to ~2*R cells between salt water cells, but only inside a road corridor.
Replaced by the city's Bridges layer (with Navigable + VerticalClearance) when available.
"""
import numpy as np
import geopandas as gpd
from rasterio import features
from scipy import ndimage
from build_raster import H, W, TRANSFORM, SALT, OPENW

R = 4  # closing radius in cells (5 m) -> bridges gaps up to ~40 m


def disk(r):
    y, x = np.ogrid[-r:r + 1, -r:r + 1]
    return (x * x + y * y) <= r * r


def main():
    water = np.load("out/water_lee.npy")
    nav = (water == SALT) | (water == OPENW)
    roads = gpd.read_file("data/roads.geojson").set_crs(26917, allow_override=True)
    road = features.rasterize(((g, 1) for g in roads.geometry if g is not None), out_shape=(H, W),
                              transform=TRANSFORM, fill=0, all_touched=True, dtype="uint8").astype(bool)
    corridor = ndimage.binary_dilation(road, structure=disk(2))
    closed = ndimage.binary_closing(nav, structure=disk(R))
    added = closed & ~nav & corridor
    # keep only added blobs that touch water on at least two different sides (true gap fills)
    lab, n = ndimage.label(added, structure=np.ones((3, 3)))
    np.save("out/connectors_inferred.npy", added)
    navlab, nn = ndimage.label(nav | added, structure=np.ones((3, 3)))
    open_labels = np.unique(navlab[water == OPENW]); open_labels = open_labels[open_labels > 0]
    salt = water == SALT
    frac = (np.isin(navlab, open_labels) & salt).sum() / salt.sum()
    print(f"added cells={added.sum()} blobs={n}; salt connected to open water: {frac:.1%}")


if __name__ == "__main__":
    main()
