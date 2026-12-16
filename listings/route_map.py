"""Draw a regional listing's boat route for its page, from the boat-time map's own data (swfl/tool/swfl.json), so the
page and the map always agree.

    python3 listings/route_map.py "464 Willet Ave" willet464

Writes:
  swfl/assets/listings/<key>-route.svg   the water around the route (the page draws the route line over it)
  listings/routes/<key>.json             the route's numbers at the map's default 25 mph cruise, the route line in
                                         the SVG's coordinates, and where the dock and the pass sit (percent)

Needs shapely (pip install shapely), for this step only. Cape Coral listings keep their own maps in site/assets/.
"""
import json
import math
import os
import sys

from shapely.geometry import LineString, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely.validation import make_valid

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "swfl", "tool", "swfl.json")
CRUISE = 25.0                       # the map's default open-water speed, mph
MPS = 0.44704
LAND, WATER, EDGE, LAKE = "#EEE9DF", "#D6E7EC", "#A9C3CC", "#E2E8DA"


def decode_rings(arr):
    """The map stores each ring as deltas: x0, y0, dx1, dy1, ..."""
    out = []
    for r in arr:
        x = y = 0
        pts = []
        for j in range(0, len(r), 2):
            x += r[j]
            y += r[j + 1]
            pts.append((x, y))
        if len(pts) >= 3:
            out.append(pts)
    return out


def signed_area(pts):
    return sum(pts[i][0] * pts[i - 1][1] - pts[i - 1][0] * pts[i][1] for i in range(len(pts))) / 2


def region(rings, frame):
    """What the map fills for one layer, inside the frame. Its rings wind clockwise around water and counterclockwise
    around islands, so water = the clockwise rings less the others. Joining them also removes the seams where the
    map's tiles meet."""
    fx0, fy0, fx1, fy1 = frame.bounds
    outer, holes = [], []
    for pts in rings:
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        if max(xs) < fx0 or min(xs) > fx1 or max(ys) < fy0 or min(ys) > fy1:
            continue
        g = make_valid(Polygon(pts)).intersection(frame)
        if not g.is_empty:
            (outer if signed_area(pts) < 0 else holes).append(g)
    return unary_union(outer).difference(unary_union(holes)) if outer else Polygon()


def rings_of(geom, tol):
    """Exterior and hole rings, wound opposite ways so an SVG nonzero fill keeps the holes."""
    polys = [geom] if geom.geom_type == "Polygon" else [g for g in getattr(geom, "geoms", []) if g.geom_type == "Polygon"]
    out = []
    for p in polys:
        p = orient(p.simplify(tol, preserve_topology=True), 1.0)
        if p.is_empty or p.area < 25:
            continue
        for ring in [p.exterior, *p.interiors]:
            c = list(ring.coords)[:-1]
            if len(c) >= 3:
                out.append(c)
    return out


def main(address, key):
    d = json.load(open(DATA))
    t, h, meta = d["tree"], d["homes"], d["meta"]
    n = len(t["p"])
    P = t["p"]
    vx = [t["v"][2 * k] for k in range(n)]
    vy = [t["v"][2 * k + 1] for k in range(n)]
    i = h["a"].index(address)
    assert h["s"][i] == 0 and h["v"][i] >= 0, f"{address} has no mapped route"
    mph = meta["mph"]
    speed = [(CRUISE if k == 6 else min(mph[k], CRUISE) if k >= 3 else mph[k]) * MPS for k in range(7)]

    chain, v = [], h["v"][i]
    while v >= 0:
        chain.append(v)
        v = P[v]
    seconds, meters, by_class = 0.0, 0.0, [0.0] * 7
    for u in chain[:-1]:
        seg = math.hypot(vx[u] - vx[P[u]], vy[u] - vy[P[u]])
        k = t["k"][u] & 7
        meters += seg
        by_class[k] += seg
        seconds += seg / speed[k]
    roots = {int(a): b for a, b in t["roots"].items()}
    exit_name = t["names"][roots[chain[-1]]] if chain[-1] in roots else "the Gulf"
    bmap = {int(a): b for a, b in t.get("b", {}).items()}
    seen, bridges = set(), []
    for u in chain:
        for b in bmap.get(u, []):
            if b not in seen:
                seen.add(b)
                br = d["bridges"][b]
                bridges.append({"name": br[3], "clearance_in": br[2]})

    # frame: the route with room around it, 3:4 (portrait), nudged west so the Gulf and the pass show
    xs = [vx[u] for u in chain]
    ys = [vy[u] for u in chain]
    cx, cy = (min(xs) + max(xs)) / 2 - 250, (min(ys) + max(ys)) / 2
    hgt = (max(ys) - min(ys)) + 1100
    wid = max((max(xs) - min(xs)) + 1600, hgt * 3 / 4)
    hgt = wid * 4 / 3
    fx0, fx1, fy0, fy1 = cx - wid / 2, cx + wid / 2, cy - hgt / 2, cy + hgt / 2
    frame = box(fx0 - 60, fy0 - 60, fx1 + 60, fy1 + 60)
    W, H = round(wid), round(hgt)

    def sx(x):
        return round(x - fx0)

    def sy(y):
        return round(fy1 - y)

    def path(rings):
        return "".join("M" + "L".join(f"{sx(x)} {sy(y)}" for x, y in r) + "Z" for r in rings)

    base = d["base"]
    gulf = region(decode_rings(base["gulf"]), frame)
    water = rings_of(unary_union([gulf, region(decode_rings(base["tidal"]), frame), region(decode_rings(base["open"]), frame)]), 1.5)
    lakes = rings_of(region(decode_rings(base.get("lakes", [])), frame), 1.5)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">'
           f'<rect width="{W}" height="{H}" fill="{LAND}"/>'
           + (f'<path d="{path(lakes)}" fill="{LAKE}"/>' if lakes else "")
           + f'<path d="{path(water)}" fill="{WATER}" stroke="{EDGE}" stroke-width="3" stroke-linejoin="round"/></svg>\n')
    out_svg = os.path.join(ROOT, "swfl", "assets", "listings", f"{key}-route.svg")
    os.makedirs(os.path.dirname(out_svg), exist_ok=True)
    open(out_svg, "w").write(svg)

    line = LineString([(vx[u], vy[u]) for u in chain]).simplify(4)
    route_d = "M" + "L".join(f"{sx(x)} {sy(y)}" for x, y in line.coords)

    def pct(x, y):
        return [round(100 * (x - fx0) / wid, 1), round(100 * (fy1 - y) / hgt, 1)]

    # a spot in open Gulf water for its label: west of the pass, inside the frame
    ex, ey = vx[chain[-1]], vy[chain[-1]]
    gulf_at = None
    for dy in (-900, -1300, -500, 0):
        for dx in (-700, -500, -350):
            px, py = ex + dx, ey + dy
            if fx0 + 250 < px < fx1 - 250 and fy0 + 250 < py < fy1 - 250 and gulf.contains(Polygon([(px - 120, py - 60), (px + 120, py - 60), (px + 120, py + 60), (px - 120, py + 60)])):
                gulf_at = pct(px, py)
                break
        if gulf_at:
            break

    info = {
        "address": address,
        "cruise_mph": CRUISE,
        "minutes": round(seconds / 60, 1),
        "miles": round(meters / 1609.344, 2),
        "pass": exit_name,
        "by_class": {meta["classes"][k]: {"miles": round(by_class[k] / 1609.344, 2), "minutes": round(by_class[k] / speed[k] / 60, 1)}
                     for k in range(7) if by_class[k] >= 80},
        "bridges": bridges,
        "viewbox": [W, H],
        "stroke": round(W / 115),
        "route_d": route_d,
        "dock": pct(vx[chain[0]], vy[chain[0]]),
        "exit": pct(ex, ey),
        "gulf_label": gulf_at,
    }
    out_json = os.path.join(HERE, "routes", f"{key}.json")
    os.makedirs(os.path.dirname(out_json), exist_ok=True)
    json.dump(info, open(out_json, "w"), indent=1)
    print(f"{out_svg}: {len(svg):,} bytes, {W} x {H}")
    print(json.dumps({k: v for k, v in info.items() if k != "route_d"}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
