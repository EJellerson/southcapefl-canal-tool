"""The home page's area map: a light drawing of the coast and its waters, swfl/assets/area-map.svg.

    python3 swfl/area_map.py

Draws tool/swfl.json's water (the Gulf, the bays and rivers, the larger tidal canals) on land, simplified for a small
map that pans and zooms in the "Boat time by area" panel. sw.js loads it and puts the area buttons on it at their
data-x and data-y, which area_stats.py writes in the same units: one map unit is 10 m, x runs east and y south, both
counted from swfl.json's origin. Rerun it whenever swfl.json is rebuilt.
"""
import json
import os
import sys

from shapely.geometry import LineString, Polygon

HERE = os.path.dirname(os.path.abspath(__file__))
UNIT = 10.0           # meters per map unit
TOL = 3.0             # simplify to 30 m
SIDE = 13000          # 130 km of Gulf west of the data and of land east of it
MIN_AREA = {"gulf": 300.0, "tidal": 2000.0, "open": 300.0}   # map units² (1 = 100 m²): drop smaller rings
LAND, WATER = "#ECEDE7", "#9DC8DE"   # the boat-time map's land; one water color, so the grids' edges never show


def map_xy(x, y):
    """swfl.json meters (y north) to map units (y south)."""
    return x / UNIT, -y / UNIT


def rings(base, key):
    for r in base.get(key, []):
        x = y = 0
        pts = []
        for j in range(0, len(r), 2):
            x += r[j]
            y += r[j + 1]
            pts.append(map_xy(x, y))
        if len(pts) >= 4:
            yield pts


def path(key, rs):
    out, kept, dropped = [], 0, 0
    for pts in rs:
        if abs(Polygon(pts).area) < MIN_AREA[key]:
            dropped += 1
            continue
        line = LineString(pts + [pts[0]]).simplify(TOL, preserve_topology=False)
        q = [(round(a), round(b)) for a, b in line.coords]
        q = [p for k, p in enumerate(q) if k == 0 or p != q[k - 1]]
        if len(q) < 4:
            dropped += 1
            continue
        kept += 1
        seg = [f"M{q[0][0]} {q[0][1]}l"]
        for (a, b), (c, d) in zip(q, q[1:-1]):
            seg.append(f"{c - a} {d - b}")
        out.append(" ".join(seg) + "z")
    return "".join(out).replace(" -", "-"), kept, dropped


def main():
    D = json.load(open(os.path.join(HERE, "tool", "swfl.json")))
    base = D["base"]
    xs, ys = [], []
    for pts in rings(base, "gulf"):
        xs += [p[0] for p in pts]
        ys += [p[1] for p in pts]
    x0, y0, x1, y1 = int(min(xs)), int(min(ys)), int(max(xs)) + 1, int(max(ys)) + 1
    # beyond the data: more Gulf to the west and more land to the east, so a wide panel never shows an empty edge
    X0, X1 = x0 - SIDE, x1 + SIDE
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{X0} {y0} {X1 - X0} {y1 - y0}" '
             f'preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">',
             f'<rect x="{X0}" y="{y0}" width="{X1 - X0}" height="{y1 - y0}" fill="{LAND}"/><g fill="{WATER}">',
             f'<rect x="{X0}" y="{y0}" width="{x0 - X0}" height="{y1 - y0}"/>']
    for key in ("gulf", "tidal", "open"):     # one path each: a layer's holes only cut its own water
        d, kept, dropped = path(key, rings(base, key))
        parts.append(f'<path d="{d}"/>')
        print(f"{key}: {kept} rings kept, {dropped} small ones left out, {len(d):,} bytes", file=sys.stderr)
    parts.append("</g></svg>\n")
    out = os.path.join(HERE, "assets", "area-map.svg")
    open(out, "w").write("".join(parts))
    print(f"{out}: {os.path.getsize(out):,} bytes, data {x0} {y0} to {x1} {y1} (units of 10 m)", file=sys.stderr)


if __name__ == "__main__":
    main()
