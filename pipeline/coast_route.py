"""Route every waterfront parcel in a region to the Gulf through its tidal water, at posted speeds.

    python3 pipeline/coast_route.py naples costs    # fastest-time field from the passes (no parcels needed)
    python3 pipeline/coast_route.py naples tree     # docks, route tree and per-parcel results

Each route leaves through one of the region's passes (region.py). The search minimizes travel time with
these default speeds, then stores every route segment with its speed class so the page can recompute times
with a visitor's own cruise speed:

  class  water                                         mph (default)
  0      idle-speed zone                               5
  1      slow-speed zone                               8
  2      unposted canal or creek (narrower than open)  8  (counted as slow speed)
  3      20 mph zone                                   20, or cruise if lower
  4      25 mph zone                                   25, or cruise if lower
  5      30 mph zone (marked channels)                 30, or cruise if lower
  6      unposted open water                           cruise (25)

Slow speed has no number in the law (off plane and settled, with minimum wake), so slow-speed zones and unposted
canals run at the pace boats keep in Cape Coral's slow-speed canals, 8 mph (Eric, Dec 16, 2026; 6.5 before). Idle
speed stays at 5, and a posted limit is never exceeded. Seasonal zones count at their faster season (coast_raster.py).
The region's closed bridges (region.closed_bridges) are blocked, so no route passes under them.

A segment is also flagged when it runs through open water (coast_raster.py), which gives each route its
"open water" milestone. Zones come from FWC's state manatee protection rule; local zones and posted signs
can be stricter.

The least-time search is grid_paths.py (scikit-image's MCP_Geometric model in a fraction of its memory), and
the tree step measures distances in strips of rows, so the 110-million-cell Lee grid runs in about 4.5 GB.

Inputs : out/<region>/water.npy, open.npy, zone.npy, crossing_ids.npy, crossings.json,
         data/<region>_parcels.parquet (tree step: one row per lot, columns folio, geometry)
Outputs: out/<region>/mcp_*.npy (costs step); tree.json, parcel_results.parquet (tree step)
"""
import json
import sys
from collections import defaultdict

import geopandas as gpd
import numpy as np
import pandas as pd
from pyproj import Transformer
from rasterio import features
from scipy import ndimage
from shapely.geometry import LineString

import grid_paths
import region

MPH = [5.0, 8.0, 8.0, 20.0, 25.0, 30.0, 25.0]
CRUISE = 25.0
CLASS_NAMES = ["idle", "slow", "canal", "20 mph", "25 mph", "30 mph", "open"]
DOCK_MAX_M = 12.0     # a parcel within this distance of tidal water has a dock frontage
GULF_MAX_M = 150.0    # Gulf-front parcels: the beach lies between the lot and the water
SIMPLIFY_M = 3.0
MIN_RUN = 3           # class runs shorter than this many cells take the class before them


def speeds(cruise=CRUISE):
    s = [min(m, cruise) if k >= 3 else m for k, m in enumerate(MPH)]
    s[6] = cruise
    return np.array(s)


def classes(rg):
    """Speed class per cell (255 = not navigable) and the open-water flag."""
    water = np.load(f"{rg.out}/water.npy")
    openw = np.load(f"{rg.out}/open.npy")
    zone = np.load(f"{rg.out}/zone.npy")
    inner = water == 1
    cls = np.full(water.shape, 255, np.uint8)
    for z, k in ((1, 0), (2, 1), (3, 3), (4, 4), (5, 5)):
        cls[inner & (zone == z)] = k
    unposted = inner & (zone == 0)
    cls[unposted & ~openw] = 2
    cls[unposted & openw] = 6
    return water, openw, cls


def gates(rg, water):
    """Gulf cells touching inner water at the region's passes, with the pass index of each."""
    to_utm = Transformer.from_crs(4326, 26917, always_xy=True)
    edge = (water == 2) & ndimage.binary_dilation(water == 1, structure=np.ones((3, 3), bool))
    rr, cc = np.nonzero(edge)
    x, y = rg.x0 + (cc + 0.5) * rg.res, rg.y1 - (rr + 0.5) * rg.res
    which = np.full(len(rr), -1)
    best = np.full(len(rr), np.inf)
    for i, (name, lon, lat, rad) in enumerate(rg.passes):
        px, py = to_utm.transform(lon, lat)
        d = np.hypot(x - px, y - py)
        m = (d <= rad) & (d < best)
        which[m], best[m] = i, d[m]
    keep = which >= 0
    return rr[keep], cc[keep], which[keep]


def closed(rg):
    """Cells under the region's closed bridges (region.closed_bridges), widened by one cell so no diagonal step
    slips between them, or None."""
    if not rg.closed_bridges:
        return None
    cr = json.load(open(f"{rg.out}/crossings.json"))["crossings"]
    ids = [c["id"] + 1 for c in cr if set(c["nbi"]) & set(rg.closed_bridges)]
    found = {n for c in cr for n in c["nbi"] if n in rg.closed_bridges}
    if found != set(rg.closed_bridges):
        sys.exit(f"closed bridges not among the crossings: {sorted(set(rg.closed_bridges) - found)}")
    shut = np.isin(np.load(f"{rg.out}/crossing_ids.npy"), ids)
    shut = ndimage.binary_dilation(shut, structure=np.ones((3, 3), bool))
    print("closed:", [c["name"] for c in cr if c["id"] + 1 in ids], f"({int(shut.sum()):,} cells)")
    return shut


def costs(rg):
    water, openw, cls = classes(rg)
    del openw
    rr, cc, which = gates(rg, water)
    names = [p[0] for p in rg.passes]
    print("gate cells per pass:", {n: int((np.array(names)[which] == n).sum()) for n in dict.fromkeys(names)})
    nav = cls < 255
    shut = closed(rg)
    if shut is not None:
        nav &= ~shut
        del shut
    nav[rr, cc] = True
    cls[rr, cc] = 6
    # a mild pull toward mid-channel: distance (cells) to the nearest cell a boat can't use. The full-grid
    # distance transform is this step's memory peak, so it runs before the cost grid exists.
    inner = ndimage.distance_transform_edt(nav).astype(np.float32)
    sec = (rg.res / (speeds() * 0.44704)).astype(np.float32)      # seconds per cell, by speed class
    cost = np.full(water.shape, np.inf, np.float32)
    cost[nav] = sec[np.minimum(cls[nav], 6)] * (1.0 + 0.6 / (1.0 + inner[nav]))
    del inner, cls, nav
    cum, tb = grid_paths.find_costs(cost, np.stack([rr, cc], 1))
    del cost
    reach = np.isfinite(cum) & (water == 1)
    print(f"inner tidal cells reached from the passes: {reach.sum() / (water == 1).sum():.1%}")
    np.save(f"{rg.out}/mcp_cum.npy", cum.astype(np.float32))
    m = cum[reach] / 60
    del cum
    np.save(f"{rg.out}/mcp_tb.npy", tb)
    np.save(f"{rg.out}/mcp_offsets.npy", grid_paths.OFFSETS)
    np.save(f"{rg.out}/mcp_gates.npy", np.stack([rr, cc, which], 1))
    print("minutes to the Gulf over inner tidal cells (pulled cost):",
          {q: round(float(np.percentile(m, q)), 1) for q in (10, 50, 90, 99)})


def near(target, r, c, max_cells, index=False, strip=1024):
    """Distance in cells from each cell (r, c) to the nearest True cell of target, and with index=True that
    cell's row and column. Exact up to max_cells, inf beyond: rows run in strips with a margin of max_cells,
    which keeps a 110-million-cell grid in memory."""
    H = target.shape[0]
    d = np.full(len(r), np.inf, np.float32)
    ir = np.full(len(r), -1, np.int64) if index else None
    ic = np.full(len(r), -1, np.int64) if index else None
    pad = int(np.ceil(max_cells)) + 1
    order = np.argsort(r, kind="stable")
    bounds = np.searchsorted(r[order], np.arange(0, H + strip, strip))
    for k, r0 in enumerate(range(0, H, strip)):
        idx = order[bounds[k]:bounds[k + 1]]
        if not len(idx):
            continue
        lo, hi = max(r0 - pad, 0), min(r0 + strip + pad, H)
        sub = target[lo:hi]
        if not sub.any():
            continue
        if index:
            dist, (sr, sc) = ndimage.distance_transform_edt(~sub, return_indices=True)
        else:
            dist = ndimage.distance_transform_edt(~sub)
        dd = dist[r[idx] - lo, c[idx]]
        ok = dd <= max_cells
        d[idx[ok]] = dd[ok]
        if index:
            ir[idx[ok]] = sr[r[idx[ok]] - lo, c[idx[ok]]] + lo
            ic[idx[ok]] = sc[r[idx[ok]] - lo, c[idx[ok]]]
    return d, ir, ic


def walk(starts, tb, offsets, W):
    """Parent of every cell on the routes from starts back to a gate (-1 at the gate)."""
    tbf = tb.ravel()
    parent = {}
    for s in starts:
        pos = int(s)
        while pos not in parent:
            k = tbf[pos]
            if k < 0:
                parent[pos] = -1
                break
            r, c = divmod(pos, W)
            nxt = (r - int(offsets[k][0])) * W + (c - int(offsets[k][1]))
            parent[pos] = nxt
            pos = nxt
    return parent


def build_tree(rg, starts, tb, offsets, key, xids):
    """Simplified route tree. A vertex starts a segment of one speed class and open-water state."""
    W = rg.W
    parent = walk(starts, tb, offsets, W)
    kf = key.ravel()
    nodes = np.fromiter(parent.keys(), np.int64)
    ckey = {int(n): int(kf[n]) for n in nodes}
    # smooth flicker: along each chain, a class run shorter than MIN_RUN cells takes its parent's class
    nchild = defaultdict(int)
    for n, p in parent.items():
        if p >= 0:
            nchild[p] += 1
    leaves = [n for n in parent if nchild[n] == 0]
    for leaf in leaves:
        chain = [leaf]
        while parent[chain[-1]] >= 0:
            chain.append(parent[chain[-1]])
        i = 0
        while i < len(chain):
            j = i
            while j + 1 < len(chain) and ckey[chain[j + 1]] == ckey[chain[i]]:
                j += 1
            if j - i + 1 < MIN_RUN and j + 1 < len(chain):
                for t in range(i, j + 1):
                    ckey[chain[t]] = ckey[chain[j + 1]]
            i = j + 1
    keep = set(int(s) for s in starts) | {n for n, p in parent.items() if p < 0} | \
        {n for n, k in nchild.items() if k >= 2} | \
        {p for n, p in parent.items() if p >= 0 and ckey[n] != ckey[p]}
    order = sorted(keep)
    vid = {n: i for i, n in enumerate(order)}
    vx, vy = rg.xy(np.array(order, dtype=np.int64))
    verts = [[float(x), float(y)] for x, y in zip(vx, vy)]
    vpar = [-1] * len(verts)
    vkey = [ckey[n] for n in order]
    vbr = {}
    xflat = xids.ravel()
    for n in order:
        if parent[n] < 0:
            continue
        chain = [n]
        p = parent[n]
        while p not in keep:
            chain.append(p)
            p = parent[p]
        chain.append(p)
        hit = np.unique(xflat[np.array(chain[:-1], dtype=np.int64)])
        hit = [int(h) - 1 for h in hit if h > 0]
        if hit:
            vbr[vid[n]] = hit
        xs, ys = rg.xy(np.array(chain, dtype=np.int64))
        line = LineString(list(zip(xs, ys))).simplify(SIMPLIFY_M, preserve_topology=False)
        prev = vid[n]
        for (x, y) in list(line.coords)[1:-1]:
            verts.append([x, y])
            vpar.append(-1)
            vkey.append(vkey[vid[n]])
            vpar[prev] = len(verts) - 1
            prev = len(verts) - 1
        vpar[prev] = vid[p]
    # cumulative distance and default-speed time to the Gulf
    sp = speeds() * 0.44704
    vdist, vtime = [None] * len(verts), [None] * len(verts)
    for i in range(len(verts)):
        stack, j = [], i
        while vdist[j] is None and vpar[j] >= 0:
            stack.append(j)
            j = vpar[j]
        if vdist[j] is None:
            vdist[j], vtime[j] = 0.0, 0.0
        while stack:
            k = stack.pop()
            px, py = verts[vpar[k]]
            seg = float(np.hypot(verts[k][0] - px, verts[k][1] - py))
            vdist[k] = vdist[vpar[k]] + seg
            vtime[k] = vtime[vpar[k]] + seg / sp[vkey[k] & 7]
    return verts, vpar, vkey, vdist, vtime, vid, parent, vbr


def tree(rg):
    water = np.load(f"{rg.out}/water.npy")
    parcels = gpd.read_parquet(f"data/{rg.key}_parcels.parquet")
    parcels = parcels[parcels.geometry.notna()].reset_index(drop=True)
    lab = features.rasterize(((geo, i + 1) for i, geo in enumerate(parcels.geometry)), out_shape=(rg.H, rg.W),
                             transform=rg.transform, fill=0, all_touched=False, dtype="int32")
    rr, cc = np.nonzero(lab)
    pid = lab[rr, cc] - 1
    del lab

    # docks: lot cells within DOCK_MAX_M of inner tidal water, and the water cell each one faces
    dcell, ir, ic = near(water == 1, rr, cc, DOCK_MAX_M / rg.res, index=True)
    m = dcell * rg.res <= DOCK_MAX_M
    tr, tc = ir[m], ic[m]
    d = dcell[m] * rg.res
    gd, _, _ = near(water == 2, rr, cc, GULF_MAX_M / rg.res)
    gulf_pids = np.unique(pid[gd * rg.res <= GULF_MAX_M])
    od, _, _ = near(water == 3, rr, cc, DOCK_MAX_M / rg.res)
    other_pids = np.unique(pid[od * rg.res <= DOCK_MAX_M])
    del dcell, ir, ic, gd, od, rr, cc

    water, openw, cls = classes(rg)
    cum = np.load(f"{rg.out}/mcp_cum.npy", mmap_mode="r")
    df = pd.DataFrame({"pid": pid[m], "flat": tr * rg.W + tc, "cost": np.asarray(cum[tr, tc], float),
                       "open": openw[tr, tc], "d": d})
    del cum, pid, m, tr, tc, d
    df = df.sort_values(["pid", "cost", "d"]).drop_duplicates("pid")
    tb = np.load(f"{rg.out}/mcp_tb.npy")
    offsets = np.load(f"{rg.out}/mcp_offsets.npy")
    g = np.load(f"{rg.out}/mcp_gates.npy")
    xids = np.load(f"{rg.out}/crossing_ids.npy", mmap_mode="r")
    key = np.minimum(cls, 6).astype(np.uint8) + np.where(openw, 8, 0).astype(np.uint8)
    key[g[:, 0], g[:, 1]] = 6 + 8
    del cls, openw

    routed = df[np.isfinite(df.cost)]
    verts, vpar, vkey, vdist, vtime, vid, parent, vbr = build_tree(rg, routed.flat.values, tb, offsets, key, xids)

    # each root is a gate cell: name it by its pass
    gate_pass = {int(r) * rg.W + int(c): int(w) for r, c, w in g}
    names = list(dict.fromkeys(p[0] for p in rg.passes))
    root_name = {vid[f]: names.index(rg.passes[gate_pass[f]][0]) for f in vid if parent[f] < 0}

    res = parcels.drop(columns="geometry").copy()
    res["status"] = "dry"
    res.loc[res.index.isin(other_pids), "status"] = "lake"
    res.loc[res.index.isin(gulf_pids), "status"] = "gulf"
    sd = df.set_index("pid")
    res.loc[sd.index, "status"] = np.where(np.isfinite(sd.cost), "route", "unreached")
    res["vertex"] = -1
    rv = routed.set_index("pid")
    res.loc[rv.index, "vertex"] = [vid[int(f)] for f in rv.flat]
    res["meters"] = np.nan
    res.loc[rv.index, "meters"] = [vdist[vid[int(f)]] for f in rv.flat]
    res["minutes"] = np.nan
    res.loc[rv.index, "minutes"] = [vtime[vid[int(f)]] / 60 for f in rv.flat]

    def root_of(v):
        while vpar[v] >= 0:
            v = vpar[v]
        return v

    def first_open(v):
        """Minutes from v to where the route first enters open water (0 if it starts there)."""
        t0 = vtime[v]
        while v >= 0 and not (vkey[v] & 8):
            v = vpar[v]
        return (t0 - vtime[v]) / 60 if v >= 0 else np.nan

    def nbridges(v):
        seen = set()
        while v >= 0:
            seen.update(vbr.get(v, []))
            v = vpar[v]
        return len(seen)

    res["exit"] = None
    res.loc[rv.index, "exit"] = [names[root_name[root_of(vid[int(f)])]] for f in rv.flat]
    res["open_min"] = np.nan
    res.loc[rv.index, "open_min"] = [first_open(vid[int(f)]) for f in rv.flat]
    res["bridges"] = -1
    res.loc[rv.index, "bridges"] = [nbridges(vid[int(f)]) for f in rv.flat]
    cent = parcels.geometry.representative_point()
    res["hx"], res["hy"] = cent.x.values, cent.y.values
    res.to_parquet(f"{rg.out}/parcel_results.parquet")
    json.dump({"origin": [rg.x0, rg.y0], "verts": [[round(x - rg.x0, 1), round(y - rg.y0, 1)] for x, y in verts],
               "parent": vpar, "key": vkey, "dist": [round(v, 1) for v in vdist],
               "roots": {str(k): v for k, v in root_name.items()}, "names": names,
               "bridges": {str(k): v for k, v in vbr.items()}},
              open(f"{rg.out}/tree.json", "w"))
    print(res.status.value_counts().to_string())
    r = res[res.status == "route"]
    print("minutes to the Gulf:", r.minutes.describe(percentiles=[.1, .25, .5, .75, .9]).round(1).to_dict())
    print("minutes to open water:", r.open_min.describe(percentiles=[.1, .25, .5, .75, .9]).round(1).to_dict())
    print("exits:", r.exit.value_counts().to_dict())
    print("bridges on route:", r.bridges.value_counts().sort_index().head(8).to_dict(), "| verts:", len(verts))


if __name__ == "__main__":
    args = sys.argv[1:]
    {"costs": costs, "tree": tree}[args[1] if len(args) > 1 else "costs"](region.get(args[0] if args else "naples"))
