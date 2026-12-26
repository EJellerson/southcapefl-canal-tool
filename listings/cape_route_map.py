"""Draw a Cape Coral listing's boat route for its page on southcapeflorida.com, from the Cape Coral boat-time map's own
data (data.json), so the page and the map at /open-water always agree.

    python3 listings/cape_route_map.py "3303 NW 14th St" nw14

Writes:
  site/assets/route-<key>.svg   the water around the route: tidal and open water, mangroves, and the salt canals as
                                lines (the page draws the route line over it)
  listings/routes/<key>.json    the numbers the page shows (minutes at the map's canal speed, miles, open water,
                                bridges with clearances), the route line in the SVG's coordinates, the stroke width,
                                and where the dock, each bridge and the open water sit (percent of the map)

The drawing matches the maps of the earlier Cape Coral listings: a 4:3 frame around the route with a third of its size
as margin, land left to the page's background. Regional listings use route_map.py instead.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data.json")
WATER, MANGROVE, CANAL = "#D6E7EC", "#DDE3D3", "#A9C3CC"


def decode(poly):
    """The map stores each ring as deltas: x0, y0, dx1, dy1, ..."""
    x, y = poly[0], poly[1]
    out = [(x, y)]
    for k in range(2, len(poly), 2):
        x += poly[k]
        y += poly[k + 1]
        out.append((x, y))
    return out


def rdp(pts, eps):
    if len(pts) < 3:
        return pts
    (x1, y1), (x2, y2) = pts[0], pts[-1]
    dx, dy = x2 - x1, y2 - y1
    n = math.hypot(dx, dy) or 1e-9
    best, idx = -1.0, 0
    for k in range(1, len(pts) - 1):
        x0, y0 = pts[k]
        dist = abs(dy * x0 - dx * y0 + x2 * y1 - y2 * x1) / n
        if dist > best:
            best, idx = dist, k
    if best > eps:
        return rdp(pts[:idx + 1], eps)[:-1] + rdp(pts[idx:], eps)
    return [pts[0], pts[-1]]


def feet_inches(inches):
    return f"{inches // 12}′{inches % 12}″"


def main(address, key):
    d = json.load(open(DATA))
    t, h = d["tree"], d["homes"]
    V, P = t["v"], t["p"]
    xy = lambda i: (V[2 * i], V[2 * i + 1])                                  # noqa: E731
    i = h["a"].index(address)
    assert h["s"][i] == 0 and h["v"][i] >= 0, f"{address} has no mapped route"
    mph = d["meta"]["default_mph"]

    chain, bids = [h["v"][i]], []
    while True:
        bids += t["b"].get(str(chain[-1]), [])
        if P[chain[-1]] < 0:
            break
        chain.append(P[chain[-1]])
    meters = t["d"][chain[0]]
    home = (h["x"][i], h["y"][i])
    pts = [home] + [xy(v) for v in chain]

    # frame: the route with a third of its size around it, 4:3 (landscape)
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    W = max((max(xs) - min(xs)) * 1.35, (max(ys) - min(ys)) * 1.35 * 4 / 3, 1400)
    H = W * 3 / 4
    minx, maxx, miny, maxy = cx - W / 2, cx + W / 2, cy - H / 2, cy + H / 2
    pad = W * 0.08
    inb = lambda x, y: minx - pad <= x <= maxx + pad and miny - pad <= y <= maxy + pad   # noqa: E731
    T = lambda x, y: (round(x - minx), round(maxy - y))                     # noqa: E731
    pct = lambda x, y: [round(100 * (x - minx) / W, 1), round(100 * (maxy - y) / H, 1)]  # noqa: E731

    polys = []
    for layer, fill in (("mangrove", MANGROVE), ("tidal", WATER), ("open", WATER)):
        for poly in d["base"][layer]:
            pp = decode(poly)
            px, py = [p[0] for p in pp], [p[1] for p in pp]
            if max(px) < minx - pad or min(px) > maxx + pad or max(py) < miny - pad or min(py) > maxy + pad:
                continue
            m = len(pp) // 2
            simp = rdp(pp[:m + 1], 6)[:-1] + rdp(pp[m:], 6) if len(pp) > 6 else pp
            polys.append(f'<path d="M{"L".join("%d %d" % T(x, y) for x, y in simp)}Z" fill="{fill}"/>')
    has_child = [False] * len(P)
    for k, p in enumerate(P):
        if p >= 0:
            has_child[p] = True
    segs = []
    for k, p in enumerate(P):                       # the salt canals: the route tree's edges, leaf spurs left out
        if p < 0 or not has_child[k]:
            continue
        (x1, y1), (x2, y2) = xy(k), xy(p)
        if inb(x1, y1) or inb(x2, y2):
            segs.append("M%d %dL%d %d" % (T(x1, y1) + T(x2, y2)))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {round(W)} {round(H)}">' + "".join(polys)
           + f'<path d="{"".join(segs)}" fill="none" stroke="{CANAL}" stroke-width="16" stroke-linecap="round"/></svg>')
    out_svg = os.path.join(ROOT, "site", "assets", f"route-{key}.svg")
    open(out_svg, "w").write(svg)

    line = rdp(pts, W * 0.002)
    seen, bridges = set(), []
    for b in bids:
        if b in seen:
            continue
        seen.add(b)
        bx, by, clr, name, _ = d["bridges"][b]
        bridges.append({"name": name, "clearance_in": clr, "clearance": feet_inches(clr) if clr else None,
                        "at": pct(bx, by)})
    o = h["o"][i]
    info = {
        "address": address,
        "mph": mph,
        "minutes": round(meters / 1609.344 / mph * 60, 1),
        "miles": round(meters / 1609.344, 2),
        "open_water": t["names"][o] if o >= 0 else "open water",
        "bridges": bridges,
        "viewbox": [round(W), round(H)],
        "stroke": round(W * 0.0088),
        "route_d": "M" + " L".join("%d %d" % T(x, y) for x, y in line),
        "dock": pct(*home),
        "exit": pct(*pts[-1]),
    }
    out_json = os.path.join(HERE, "routes", f"{key}.json")
    os.makedirs(os.path.dirname(out_json), exist_ok=True)
    json.dump(info, open(out_json, "w"), indent=1, ensure_ascii=False)
    print(f"{out_svg}: {len(svg):,} bytes, {round(W)} x {round(H)}")
    print(json.dumps({k: v for k, v in info.items() if k != "route_d"}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
