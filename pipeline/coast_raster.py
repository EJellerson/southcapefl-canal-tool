"""Rasterize a region's tidal water at 5 m and classify it for the boat-time routes.

    python3 pipeline/coast_raster.py naples

Tidal water is the OpenStreetMap coastline water (canals, bays, rivers and passes inside the coastline,
plus the Gulf), together with the region's own tidal water layer where it has one (Lee County maps Estero Bay,
its rivers and the tidal canals outside OpenStreetMap's coastline), cut wherever a mapped dam, weir or lock
gate crosses it. Outputs in out/<region>/:

  water.npy  uint8  0 land, 1 tidal water inside the coast, 2 the Gulf, 3 other water (lakes, ponds)
  open.npy   bool   open water: the Gulf, plus tidal water at least OPEN_WIDTH_M wide in a sizable body
  zone.npy   uint8  posted state speed zone (FWC manatee rule 68C-22): see ZONES. A zone whose rule changes with
                    the season counts at its faster season all year (Eric, Dec 16, 2026): the Caloosahatchee's winter
                    idle and slow zones at their 25 mph summer limit, the summer slow-speed zones of Estero Bay at
                    their 25 mph winter limit, and those of Pine Island Sound, San Carlos Bay and the St. James City
                    canals as unposted water (a channel unregulated in winter, like Wulfert Channel, keeps its
                    25 mph summer limit, since unposted narrow water runs at the canal pace). A seasonal closure (the power plant canals off the Orange River) stays
                    closed all year: it is a closure, not a speed.

    python3 pipeline/coast_raster.py lee zones    # zone.npy only, from the saved water.npy

The Gulf is the water a disk GULF_WIDTH_M across can roll into from the west or south edge of the grid
(the south edge reaches Gullivan Bay below Goodland). Every pass is narrower than that, so the Gulf begins
at the mouth of each pass. San Carlos Bay opens much wider, so where the tidal water layer marks bays, rivers
and canals (Lee County's codes other than C), the disk can't roll into them: the Gulf ends on Lee County's
line across the bay's mouth, from the Sanibel lighthouse to Bowditch Point.
"""
import os
import sys

import geopandas as gpd
import numpy as np
from rasterio import features
from scipy import ndimage
from shapely.geometry import box

import region

LAND, TIDAL, GULF, OTHER = 0, 1, 2, 3
GULF_WIDTH_M = 800        # wider than any pass mouth on this coast
OPEN_WIDTH_M = 120        # bays, rivers and passes; residential canals are narrower
OPEN_MIN_M2 = 60000       # ignore wide spots too small to be a bay (turning basins)
BARRIER_M = 4             # half-width of a dam or weir line when it cuts the water
# FWC zone classes, coded by MASTER_CL. Smaller polygons are drawn last, so a marked channel (30 mph)
# wins inside the slow-speed bay around it and a no-entry basin wins over everything.
ZONES = {"IS": 1, "SS": 2, "20": 3, "25": 4, "30": 5, "NE": 6}
ZONE_NAMES = {0: "none", 1: "idle", 2: "slow", 3: "20 mph", 4: "25 mph", 5: "30 mph", 6: "no entry"}
# each season's rule (CLASS1_68C for DATE1_68C, CLASS2_68C for DATE2_68C) as a zone code; UN = unregulated that season
SEASON_CODE = {"ISAY": "IS", "IS": "IS", "SSAY": "SS", "SS": "SS", "20 MPH": "20", "25 MPH": "25", "30 MPH": "30",
               "UN": "UN", "NE": "NE", "NEAY": "NE"}
FASTEST_FIRST = ["UN", "30", "25", "20", "SS", "IS"]


def zone_code(master, c1, d1, c2, d2):
    """The code a zone's water gets: its MASTER_CL all year, but a seasonal zone counts at its faster season
    (UN: unposted water), and a seasonal closure stays closed."""
    if d1.strip().startswith("JAN 1") and d2.strip().startswith("JAN 1"):
        return master
    a, b = SEASON_CODE[c1.strip()], SEASON_CODE[c2.strip()]
    if "NE" in (a, b):
        return "NE"
    fast = min((a, b), key=FASTEST_FIRST.index)
    other = b if fast == a else a
    if fast == "UN" and other in ("20", "25", "30"):
        # unposted narrow water runs at the canal pace (coast_route.py), so a channel that is 25 mph one season
        # and unregulated the other (Wulfert Channel) keeps its posted limit rather than slowing to that pace
        return other
    return fast


def zones(rg, tidal, frame):
    """zone.npy over the tidal water. Smaller polygons are drawn last, so they win; a seasonal zone that is
    unregulated in its faster season burns 0 over any larger zone around it."""
    z = gpd.read_file("data/fwc_manatee_zones.geojson").to_crs(26917)
    z = z[z.intersects(frame) & z.MASTER_CL.isin(ZONES)].copy()
    z["code"] = [zone_code(*r) for r in zip(z.MASTER_CL, z.CLASS1_68C, z.DATE1_68C, z.CLASS2_68C, z.DATE2_68C)]
    seasonal = z[z.code != z.MASTER_CL]
    if len(seasonal):
        print("seasonal zones at their faster season:",
              {f"{s} ({o})": c for s, o, c in zip(seasonal.SECT_68C, seasonal.MASTER_CL, seasonal.code)})
    z = z.assign(a=z.area).sort_values("a", ascending=False)
    zone = rasterize(rg, ((g, ZONES.get(c, 0)) for g, c in zip(z.geometry, z.code)))
    zone[~tidal] = 0
    np.save(f"{rg.out}/zone.npy", zone)
    return zone


def rasterize(rg, shapes, dtype="uint8", all_touched=False):
    return features.rasterize(shapes, out_shape=(rg.H, rg.W), transform=rg.transform, fill=0,
                              all_touched=all_touched, dtype=dtype)


def opening(mask, width_m, res):
    """Cells of mask that a disk width_m across can reach while staying inside mask (morphological opening)."""
    r = width_m / 2 / res
    core = ndimage.distance_transform_edt(mask) > r
    if not core.any():
        return np.zeros_like(mask)
    return (ndimage.distance_transform_edt(~core) <= r) & mask


def main(key="naples"):
    rg = region.get(key)
    frame = box(rg.x0, rg.y0, rg.x1, rg.y1)

    coast = gpd.read_file(f"{rg.data}coastal.geojson").to_crs(26917)
    shapes = [g.intersection(frame) for g in coast.geometry]
    tidal = rasterize(rg, ((g, 1) for g in shapes if not g.is_empty)).astype(bool)
    inside = None          # water the Gulf can't roll into: the tidal layer's bays, rivers and canals
    if os.path.exists(f"{rg.data}hydro_tidal.geojson"):
        hy = gpd.read_file(f"{rg.data}hydro_tidal.geojson").to_crs(26917)
        hy = hy[hy.intersects(frame)]
        tidal |= rasterize(rg, ((g, 1) for g in hy.geometry)).astype(bool)
        inside = rasterize(rg, ((g, 1) for g, c in zip(hy.geometry, hy.CODE) if c != "C")).astype(bool)
        print(f"tidal water layer: {len(hy):,} polygons ({(hy.CODE != 'C').sum():,} inside the passes)")

    bar = gpd.read_file(f"{rg.data}osm_barriers.geojson").to_crs(26917)
    bar = bar[bar.waterway.isin(["dam", "weir", "lock_gate", "sluice_gate"])
              & ~bar.osm_id2.astype(str).isin(rg.ignore_barriers)]
    cut = rasterize(rg, ((g.buffer(BARRIER_M), 1) for g in bar.geometry), all_touched=True).astype(bool)
    print(f"barrier cells removed from tidal water: {int((cut & tidal).sum()):,} ({len(bar)} dams/weirs/gates)")
    tidal &= ~cut
    del cut

    # the Gulf: the wide water touching the west or south edge of the grid
    wide = opening(tidal if inside is None else tidal & ~inside, GULF_WIDTH_M, rg.res)
    del inside
    lab, n = ndimage.label(wide, structure=np.ones((3, 3), bool))
    edge = np.unique(np.concatenate([lab[:, 0], lab[-1, :]]))
    gulf = np.isin(lab, edge[edge > 0])
    del lab, wide

    osm = gpd.read_file(f"{rg.data}osm_water.geojson").to_crs(26917)
    other = rasterize(rg, ((g, 1) for g in osm.geometry if g is not None)).astype(bool)

    water = np.zeros((rg.H, rg.W), np.uint8)
    water[other] = OTHER
    water[tidal] = TIDAL
    water[gulf] = GULF
    np.save(f"{rg.out}/water.npy", water)

    # open water: the Gulf plus sizable tidal water at least OPEN_WIDTH_M wide
    ow = opening(tidal, OPEN_WIDTH_M, rg.res) & ~gulf
    lab, n = ndimage.label(ow, structure=np.ones((3, 3), bool))
    area = ndimage.sum(ow, lab, index=np.arange(1, n + 1)) * rg.res ** 2
    keep = np.zeros(n + 1, bool)
    keep[1:] = area >= OPEN_MIN_M2
    openw = keep[lab] | gulf
    del lab
    np.save(f"{rg.out}/open.npy", openw)

    zone = zones(rg, tidal, frame)

    inner = tidal & ~gulf
    a = rg.res ** 2 / 1e6
    print(f"grid {rg.W}x{rg.H} @ {rg.res} m | tidal inside the coast {inner.sum() * a:.1f} km2, "
          f"Gulf {gulf.sum() * a:.1f} km2, other water {(water == OTHER).sum() * a:.1f} km2")
    print(f"open water inside the coast {(openw & inner).sum() * a:.1f} km2 in {int(keep.sum())} bodies")
    zc = np.bincount(zone[inner], minlength=7) * a
    print("speed zones over inner tidal water (km2):",
          {ZONE_NAMES[i]: round(float(v), 2) for i, v in enumerate(zc) if v > 0})
    nav_lab, _ = ndimage.label(tidal, structure=np.ones((3, 3), bool))
    g_lab = np.unique(nav_lab[gulf]); g_lab = g_lab[g_lab > 0]
    conn = np.isin(nav_lab, g_lab) & inner
    print(f"inner tidal water connected to the Gulf: {conn.sum() / inner.sum():.1%}")


def zones_only(key):
    """Rebuild zone.npy alone, from the saved water.npy (tidal water is its inner water and the Gulf)."""
    rg = region.get(key)
    water = np.load(f"{rg.out}/water.npy")
    zone = zones(rg, (water == TIDAL) | (water == GULF), box(rg.x0, rg.y0, rg.x1, rg.y1))
    inner = water == TIDAL
    zc = np.bincount(zone[inner], minlength=7) * rg.res ** 2 / 1e6
    print("speed zones over inner tidal water (km2):",
          {ZONE_NAMES[i]: round(float(v), 2) for i, v in enumerate(zc) if v > 0})


if __name__ == "__main__":
    if sys.argv[2:3] == ["zones"]:
        zones_only(sys.argv[1])
    else:
        main(*sys.argv[1:])
