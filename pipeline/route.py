"""Route every Cape Coral waterfront parcel to first open water through salt canals.

Inputs : out/water_lee.npy (class raster), a connectors raster (bridge crossings),
         optional barrier raster, data/parcels.parquet, data/lee_canals.geojson
Outputs: out/tree.json (route tree + parcel records), out/parcel_results.parquet
"""
import json
import sys
from collections import defaultdict

import geopandas as gpd
import numpy as np
import pandas as pd
from rasterio import features
from scipy import ndimage
from shapely.geometry import LineString
from skimage.graph import MCP_Geometric

from build_raster import FRESH, H, OPEN, OPENW, RES, SALT, TRANSFORM, W, X0, Y1

DOCK_MAX_M = 12.0     # parcel must be within this distance of water to count as waterfront
SIMPLIFY_M = 3.0      # Douglas-Peucker tolerance for route geometry
Y0 = Y1 - H * RES


def cell_xy(flat):
    r, c = np.divmod(flat, W)
    return X0 + (c + 0.5) * RES, Y1 - (r + 0.5) * RES


def build_costs(water, conn, barrier):
    canal = ((water == SALT) | conn) & (water != OPENW) & ~barrier
    openw = water == OPENW
    mouths = openw & ndimage.binary_dilation(canal, structure=np.ones((3, 3), bool))
    cost = np.full(water.shape, np.inf)
    inner = ndimage.distance_transform_edt(canal | mouths)          # cells to nearest bank
    cost[canal | mouths] = 1.0 + 0.6 / (1.0 + inner[canal | mouths])  # mild pull toward mid-canal
    mcp = MCP_Geometric(cost, fully_connected=True)
    cum, tb = mcp.find_costs(np.argwhere(mouths).tolist())
    return canal, openw, mouths, cum, tb, np.asarray(mcp.offsets)


def mouth_names(canals):
    """Raster of open-water polygon index (1-based) to name each exit (city names win over county)."""
    ow = canals[canals.NAME.isin(OPEN)][["NAME", "geometry"]].copy()
    ow["NAME"] = ow.NAME.replace({"REDFISH COVE": "CALOOSAHATCHEE RIVER"}).str.title()
    hy = gpd.read_file("data/lee_hydro_tidal_wide.geojson").to_crs(26917)
    big = hy[hy.CODE.isin(["B", "S"]) & (hy.area > 1e6) & hy.Name.notna()][["Name", "geometry"]]
    big = big.rename(columns={"Name": "NAME"})
    allw = pd.concat([big, ow], ignore_index=True)          # later rows (city) overwrite earlier (county)
    names = allw.NAME.tolist()
    r = features.rasterize(((g, i + 1) for i, g in enumerate(allw.geometry)), out_shape=(H, W),
                           transform=TRANSFORM, fill=0, all_touched=True, dtype="uint16")
    return r, names


def assign_docks(parcels, canal, openw, fresh, cum):
    lab = features.rasterize(((g, i + 1) for i, g in enumerate(parcels.geometry)), out_shape=(H, W),
                             transform=TRANSFORM, fill=0, all_touched=False, dtype="int32")
    rr, cc = np.nonzero(lab)
    pid = lab[rr, cc] - 1
    # salt / open water adjacency
    dist, (ir, ic) = ndimage.distance_transform_edt(~(canal | openw), return_indices=True)
    d = dist[rr, cc] * RES
    m = d <= DOCK_MAX_M
    tr, tc = ir[rr[m], cc[m]], ic[rr[m], cc[m]]
    on_open = openw[tr, tc]
    cost = np.where(on_open, 0.0, cum[tr, tc])
    df = pd.DataFrame({"pid": pid[m], "flat": tr * W + tc, "cost": cost, "open": on_open, "d": d[m]})
    del dist, ir, ic
    df = df.sort_values(["pid", "cost", "d"]).drop_duplicates("pid")
    # fresh adjacency (only matters where there is no salt adjacency)
    fd = ndimage.distance_transform_edt(~fresh) * RES
    fresh_pids = np.unique(pid[fd[rr, cc] <= DOCK_MAX_M])
    return df, fresh_pids


def build_tree(dock_flats, tb, offsets, xids=None):
    tbf = tb.ravel()
    parent = {}
    for start in dock_flats:
        pos = int(start)
        while pos not in parent:
            k = tbf[pos]
            if k < 0:
                parent[pos] = -1
                break
            r, c = divmod(pos, W)
            nxt = (r - int(offsets[k][0])) * W + (c - int(offsets[k][1]))
            parent[pos] = nxt
            pos = nxt
    nchild = defaultdict(int)
    for node, par in parent.items():
        if par >= 0:
            nchild[par] += 1
    keep = set(int(f) for f in dock_flats) | {n for n, p in parent.items() if p < 0} | \
        {n for n, k in nchild.items() if k >= 2}
    # vertices: kept nodes first, then simplified intermediate points
    vid = {n: i for i, n in enumerate(sorted(keep))}
    vx, vy = cell_xy(np.array(sorted(keep), dtype=np.int64))
    verts = [[float(x), float(y)] for x, y in zip(vx, vy)]
    vpar = [-1] * len(verts)
    vbr = {}
    xflat = xids.ravel() if xids is not None else None
    for n in keep:
        if parent[n] < 0:
            continue
        chain = [n]
        p = parent[n]
        while p not in keep:
            chain.append(p)
            p = parent[p]
        chain.append(p)
        if xflat is not None:
            hit = np.unique(xflat[np.array(chain[:-1], dtype=np.int64)])
            hit = [int(h) - 1 for h in hit if h > 0]
            if hit:
                vbr[vid[n]] = hit
        xs, ys = cell_xy(np.array(chain, dtype=np.int64))
        line = LineString(list(zip(xs, ys))).simplify(SIMPLIFY_M, preserve_topology=False)
        pts = list(line.coords)[1:-1]          # interior points only
        prev = vid[n]
        for (x, y) in pts:
            verts.append([x, y])
            vpar.append(-1)
            vpar[prev] = len(verts) - 1
            prev = len(verts) - 1
        vpar[prev] = vid[p]
    # cumulative distance to root (meters)
    vdist = [None] * len(verts)
    for i in range(len(verts)):
        stack = []
        j = i
        while vdist[j] is None and vpar[j] >= 0:
            stack.append(j)
            j = vpar[j]
        if vdist[j] is None:
            vdist[j] = 0.0
        while stack:
            k = stack.pop()
            px, py = verts[vpar[k]]
            vdist[k] = vdist[vpar[k]] + float(np.hypot(verts[k][0] - px, verts[k][1] - py))
    return verts, vpar, vdist, vid, parent, vbr


def main(conn_path="out/connectors_final.npy", barrier_path=None, tag="final", xid_path="out/crossing_final_ids.npy"):
    water = np.load("out/water_lee.npy")
    conn = np.load(conn_path)
    barrier = np.load(barrier_path) if barrier_path else np.zeros_like(conn)
    canals = gpd.read_file("data/lee_canals.geojson").set_crs(26917, allow_override=True)
    canal, openw, mouths, cum, tb, offsets = build_costs(water, conn, barrier)
    print(f"canal cells={canal.sum():,} mouths={mouths.sum():,} reachable={np.isfinite(cum[canal]).mean():.1%}")

    parcels = gpd.read_parquet("data/parcels.parquet")
    parcels = parcels[parcels.geometry.notna()].reset_index(drop=True)
    docks, fresh_pids = assign_docks(parcels, canal, openw, water == FRESH, cum)

    routed = docks[np.isfinite(docks.cost)]
    xids = np.load(xid_path) if xid_path else None
    verts, vpar, vdist, vid, parent, vbr = build_tree(routed.flat.values, tb, offsets, xids)

    mr, names = mouth_names(canals)
    # name each root vertex by the open water it touches
    root_name = {}
    for flat, v in vid.items():
        if parent[flat] < 0:
            r, c = divmod(flat, W)
            win = mr[max(r - 1, 0):r + 2, max(c - 1, 0):c + 2]
            vals = win[win > 0]
            root_name[v] = names[int(np.bincount(vals).argmax()) - 1] if len(vals) else "Open water"

    res = parcels.drop(columns="geometry").copy()
    res["status"] = "dry"
    res.loc[res.index.isin(fresh_pids), "status"] = "fresh"
    res["vertex"] = -1
    res["meters"] = np.nan
    salt_any = docks.set_index("pid")
    res.loc[salt_any.index, "status"] = np.where(np.isfinite(salt_any.cost), "route", "unreached")
    res.loc[salt_any.index[salt_any.open.values], "status"] = "open"
    rv = routed.set_index("pid")
    res.loc[rv.index, "vertex"] = [vid[int(f)] for f in rv.flat]
    res.loc[rv.index, "meters"] = [vdist[vid[int(f)]] for f in rv.flat]
    cent = parcels.geometry.representative_point()
    res["hx"], res["hy"] = cent.x.values, cent.y.values

    # exit name per routed parcel
    def root_of(v):
        while vpar[v] >= 0:
            v = vpar[v]
        return v
    res["exit"] = None
    res.loc[rv.index, "exit"] = [root_name.get(root_of(vid[int(f)]), "Open water") for f in rv.flat]
    op = salt_any[salt_any.open.values]
    mrf = mr.ravel()
    res.loc[op.index, "exit"] = [names[int(mrf[int(f)]) - 1] if mrf[int(f)] > 0 else "Open water" for f in op.flat]

    def nbridges(v):
        seen = set()
        while v >= 0:
            seen.update(vbr.get(v, []))
            v = vpar[v]
        return len(seen)
    res["bridges"] = -1
    res.loc[rv.index, "bridges"] = [nbridges(vid[int(f)]) for f in rv.flat]
    res.to_parquet(f"out/parcel_results_{tag}.parquet")
    json.dump({"origin": [X0, Y0], "verts": [[round(x - X0, 1), round(y - Y0, 1)] for x, y in verts],
               "parent": vpar, "dist": [round(d, 1) for d in vdist],
               "roots": {str(k): v for k, v in root_name.items()},
               "bridges": {str(k): v for k, v in vbr.items()}},
              open(f"out/tree_{tag}.json", "w"))
    print(res.status.value_counts().to_string())
    mins = res.loc[res.status == "route", "meters"] / 1609.344 / 6.5 * 60
    print("minutes (route): ", mins.describe(percentiles=[.1, .25, .5, .75, .9]).round(1).to_dict())
    print("verts:", len(verts))
    b = res.loc[res.status == "route", "bridges"]
    print("bridges on route:", b.value_counts().sort_index().head(8).to_dict(), "| sailboat (0 bridges):", int((b == 0).sum()))


if __name__ == "__main__":
    main(*sys.argv[1:])
