"""Attach clearances to the route crossings.

Each crossing the routes use (out/crossings_final.json) is matched to the nearest City of Cape Coral
bridge within 30 m. City clearances are stored as numbers that mix two notations: one decimal digit is
feet.inches (7.9 = 7'9"), quarter decimals are decimal feet (11.75 = 11'9"). Map overrides (a local
bridge-height map) apply only where they are lower than the City's figure or fill a missing one.
Crossings with no City bridge keep their OSM/NBI name, or are marked as an unlisted road crossing.
"""
import json
import os

import geopandas as gpd
import numpy as np
from scipy.spatial import cKDTree

X0, Y0 = 390000, 2930000
MATCH_M = 30


def city_inches(v):
    if v is None or v != v or v <= 0:
        return None
    f = int(v)
    frac = round(v - f, 2)
    if frac in (0.25, 0.75):
        return f * 12 + round(frac * 12)
    return f * 12 + int(round(frac * 10))


def parse_ft_in(s):
    f, i = s.replace('"', "").split("'")
    return int(f) * 12 + int(i)


def title(s):
    s = " ".join(w.capitalize() if not w[:1].isdigit() else w.lower() for w in str(s).split())
    for a, b in (("Se ", "SE "), ("Sw ", "SW "), ("Ne ", "NE "), ("Nw ", "NW ")):
        s = s.replace(a, b) if s.startswith(a) else s
    return s


def main():
    cr = json.load(open("out/crossings_final.json"))["crossings"]
    g = gpd.read_file("data/city_bridges.geojson")
    g = g[g.geometry.notna() & ~g.geometry.is_empty].reset_index(drop=True)
    mid = g.geometry.interpolate(0.5, normalized=True)
    W = np.array([[p.x - X0, p.y - Y0] for p in mid])
    ov_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bridge_map_overrides.json")
    ov = {(b["street"], b["canal"]): parse_ft_in(b["clearance"]) for b in json.load(open(ov_path))["bridges"]}
    d, j = cKDTree(W).query(np.array([[c["x"], c["y"]] for c in cr]))
    out = []
    stats = {"city": 0, "city+map": 0, "map": 0, "unknown": 0}
    for k, c in enumerate(cr):
        rec = {"id": c["id"], "x": c["x"], "y": c["y"], "kind": c["kind"], "clearance_in": None, "source": None}
        if d[k] <= MATCH_M:
            b = g.iloc[j[k]]
            street, canal = str(b.Street).strip(), str(b.CANAL_NAME).strip()
            ci = city_inches(b.VerticalClearance)
            mi = ov.get((street, canal))
            vals = [v for v in (ci, mi) if v is not None]
            rec["clearance_in"] = min(vals) if vals else None
            rec["source"] = None if not vals else ("city" if mi is None or (ci is not None and ci <= mi) else ("map" if ci is None else "city+map"))
            rec["name"] = f"{title(street)} over {title(canal)}"
            rec["city_bridge"] = str(b.BRIDGE_NUMBER)
        else:
            rec["name"] = c.get("name") or ("Road crossing" if c["kind"] == "inferred" else "Bridge")
            rec["unlisted"] = True
        stats[rec["source"] or "unknown"] += 1
        out.append(rec)
    json.dump({"bridges": out}, open("out/bridges_final.json", "w"), indent=1)
    print("crossings:", len(out), stats)


if __name__ == "__main__":
    main()
