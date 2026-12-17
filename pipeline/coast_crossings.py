"""Bridges over a region's tidal water, for counting the bridges on each route.

    python3 pipeline/coast_crossings.py naples

The coastline water runs under bridges, so bridges never connect or cut the water here (unlike the
Cape Coral canal polygons). They only mark the cells a boat passes under. A crossing is an OpenStreetMap
bridge (road or footbridge) over tidal water, or a National Bridge Inventory structure over tidal water
that OSM lacks. Parallel spans of one road merge into one crossing. NBI adds the road and water names and,
where FDOT reports one, the navigation clearance (item 39, meters).

Outputs in out/<region>/: crossing_ids.npy (int32, crossing id + 1), crossings.json
"""
import json
import re
import sys

import geopandas as gpd
import numpy as np
from pyproj import Transformer
from rasterio import features
from scipy import ndimage
from shapely.geometry import Point

import region

FOOT = {"footway", "path", "cycleway", "pedestrian", "steps", "bridleway"}
SPAN_M = 4.5          # half-width of a bridge footprint
MERGE_CELLS = 4       # footprints this close (20 m) are one crossing: dual spans, OSM + NBI duplicates
NBI_MATCH_M = 60
NBI_NEAR_M = 25       # an NBI point this close to tidal water counts as over it
NBI_DISK_M = 15       # footprint for an NBI bridge OSM does not map


# NBI's road field is cut at 24 characters; whole words for the ones that show
CUT = {"Bridg": "Bridge"}
SUFFIX = {"Drive": "Dr", "Avenue": "Ave", "Boulevard": "Blvd", "Court": "Ct", "Street": "St", "Road": "Rd",
          "Lane": "Ln", "Place": "Pl", "Parkway": "Pkwy", "Circle": "Cir", "Terrace": "Ter", "South": "S", "North": "N",
          "East": "E", "West": "W"}
WATER = {"Mooring Bay": "Moorings Bay", "Doctor Pass Inlet": "Doctors Pass", "Mcilvane Bay": "McIlvane Bay",
         "Naples Park Canal": "the Naples Park canal", "Tidal Canal": ""}
# NBI structure number -> the name boaters use, where NBI's road field is a route number. A name with "Bridge"
# or "Causeway" in it is shown as is; any other gets "over <water>".
NAMES = {"034176": "Vanderbilt Dr", "034182": "Vanderbilt Dr", "030148": "Jolley Bridge, SR 951",
         "030293": "Jolley Bridge, SR 951", "030184": "Stan Gober Bridge, San Marco Rd", "030149": "Bluebill Ave",
         "030017": "US 41", "030306": "US 41", "030300": "US 41", "030301": "US 41",
         # Lee County
         "124116": "Sanibel Causeway, A span", "124115": "Sanibel Causeway, B span",
         "124114": "Sanibel Causeway, C span", "124044": "Cape Coral Bridge, College Pkwy",
         "124065": "Cape Coral Bridge, College Pkwy", "124096": "Midpoint Bridge, Veterans Pkwy",
         "120157": "Edison Bridge, Business 41", "120158": "Edison Bridge, Business 41",
         "120002": "Caloosahatchee Bridge, US 41", "120088": "Matanzas Pass Bridge, San Carlos Blvd",
         "120089": "San Carlos Blvd", "120083": "I-75", "120084": "I-75"}
# NBI points plotted away from the water they cross, moved onto it (lon, lat) so they match their bridge
NBI_MOVE = {
    "124044": (-81.9291, 26.5611),   # College Pkwy WB sits at the Sanibel Causeway; its twin EB span is here
    "120002": (-81.8770, 26.6493),   # US 41 is plotted at its south end over W First St, not over the river
}


def nice(s):
    """Plain road or water name: title case, short suffixes, no periods, no NB/SB or route-number tags."""
    s = re.sub(r"\(.*?\)", " ", str(s))                       # (SR-45), (collier)
    s = re.sub(r"\b(NB|SB)\b", " ", s, flags=re.I).replace(".", " ")
    s = re.sub(r"\b(CR|SR|US)-?(\d+)", lambda m: m.group(1).upper() + " " + m.group(2), s, flags=re.I)
    s = re.sub(r"\bCr(\d+)\b", r"CR \1", s)
    words = s.split()
    route = [i for i, w in enumerate(words) if w.upper() in ("CR", "SR", "US") and i + 1 < len(words) and words[i + 1].isdigit()]
    if route and len(words) > 2 * len(route):                  # "Bluebill Ave CR 846": the street name is enough
        drop = {j for i in route for j in (i, i + 1)}
        words = [w for j, w in enumerate(words) if j not in drop]
    out = []
    for k, w in enumerate(words):
        if re.fullmatch(r"(US|SR|CR|NE|NW|SE|SW|[NSEW])", w, re.I):
            out.append(w.upper())
        elif w.capitalize() in ("South", "North", "East", "West") and k == len(words) - 1:
            out.append(SUFFIX[w.capitalize()])                 # "Gulfstar Drive South", not "South Seas Court"
        else:
            w = CUT.get(w.capitalize(), w)
            out.append(SUFFIX.get(w.capitalize(), w.capitalize()) if w.capitalize() not in ("South", "North", "East", "West") else w.capitalize())
    return " ".join(out)


def bridge_name(nbi, osm_names):
    if nbi:
        road = NAMES.get(nbi[0]["structure"]) or nice(nbi[0]["facility"])
        water = WATER.get(nice(nbi[0]["over"]), nice(nbi[0]["over"]))
        if "Bridge" in road or "Causeway" in road or not water:
            return road
        return f"{road} over {'the ' if water.endswith('River') else ''}{water}"
    return nice(sorted(osm_names)[0]) if osm_names else ""


def main(key="naples"):
    rg = region.get(key)
    water = np.load(f"{rg.out}/water.npy")
    tidal = (water == 1) | (water == 2)
    del water

    cands = []    # (footprint, record) per OSM bridge
    osm = gpd.read_file(f"{rg.data}osm_bridges.geojson").to_crs(26917)
    gone = osm.osm_id2.astype(str).isin(rg.ignore_bridges)
    if gone.any():
        print(f"left out: {int(gone.sum())} OpenStreetMap bridge ways that do not exist (region.ignore_bridges)")
    osm = osm[~gone]
    for _, b in osm.iterrows():
        g = b.geometry
        if g is None or g.is_empty:
            continue
        foot = b.highway in FOOT or b.bridge == "boardwalk"
        name = b["name"].strip() if isinstance(b["name"], str) else ""
        cands.append((g.buffer(SPAN_M, cap_style=2), {"name": name, "kind": "foot" if foot else "road"}))
    fid = features.rasterize([(g, i + 1) for i, (g, _) in enumerate(cands)], out_shape=(rg.H, rg.W),
                             transform=rg.transform, fill=0, all_touched=True, dtype="int32")
    fid[~tidal] = 0
    on = fid > 0

    lab, n = ndimage.label(ndimage.binary_dilation(on, iterations=MERGE_CELLS), structure=np.ones((3, 3), bool))
    lab = np.where(on, lab, 0)
    present = np.unique(lab[on])
    slot = np.zeros(n + 1, np.int32)
    crossings = []
    for j, (k, (r, c)) in enumerate(zip(present, ndimage.center_of_mass(on, lab, present))):
        slot[k] = j + 1
        crossings.append({"x": rg.x0 + (c + 0.5) * rg.res, "y": rg.y1 - (r + 0.5) * rg.res,
                          "names": set(), "kinds": set(), "src": {"OSM"}, "nbi": []})
    ids = slot[lab]
    for k, f in np.unique(np.stack([lab[on], fid[on]], 1), axis=0):
        c, info = crossings[slot[k] - 1], cands[f - 1][1]
        if info["name"]:
            c["names"].add(info["name"])
        c["kinds"].add(info["kind"])
    del lab, fid, on
    n_osm = len(crossings)

    # NBI structures over tidal water (culverts, type 19, stay out)
    nbi = gpd.read_file(f"{rg.data}nbi_bridges.geojson").to_crs(26917)
    nbi = nbi[nbi.STRUCTURE_TYPE_043B != "19"].copy()
    to_utm = Transformer.from_crs(4326, 26917, always_xy=True)
    for sn, (lon, lat) in NBI_MOVE.items():
        hit = nbi.STRUCTURE_NUMBER_008.astype(str).str.strip() == sn
        if hit.any():
            nbi.loc[hit, "geometry"] = Point(*to_utm.transform(lon, lat))
    near = int(NBI_NEAR_M / rg.res) + 1
    ny, nx = np.ogrid[-near:near + 1, -near:near + 1]
    near_d = np.hypot(ny, nx) * rg.res          # distance from the NBI point to each cell of a small window
    rad = int(NBI_DISK_M / rg.res) + 1
    yy, xx = np.ogrid[-rad:rad + 1, -rad:rad + 1]
    disk = (xx * xx + yy * yy) * rg.res ** 2 <= NBI_DISK_M ** 2
    for _, b in nbi.iterrows():
        x, y = b.geometry.x, b.geometry.y
        r, c = rg.cell(x, y)
        if not (max(rad, near) <= r < rg.H - max(rad, near) and max(rad, near) <= c < rg.W - max(rad, near)):
            continue
        if not (tidal[r - near:r + near + 1, c - near:c + near + 1] & (near_d <= NBI_NEAR_M)).any():
            continue
        info = {"facility": str(b.FACILITY_CARRIED_007), "over": str(b.FEATURES_DESC_006A),
                "year": int(b.YEAR_BUILT_027 or 0), "structure": str(b.STRUCTURE_NUMBER_008).strip(),
                "nav_m": float(b.NAV_VERT_CLR_MT_039 or 0)}
        # match to the nearest cell of an OSM bridge footprint: long bridges have their NBI point far from
        # the middle of the span
        mw = int(NBI_MATCH_M / rg.res)
        r0, c0 = max(r - mw, 0), max(c - mw, 0)
        sub = ids[r0:r + mw + 1, c0:c + mw + 1]
        rr, cc = np.nonzero(sub)
        if len(rr):
            d2 = (rr + r0 - r) ** 2 + (cc + c0 - c) ** 2
            k = int(np.argmin(d2))
            if d2[k] * rg.res ** 2 <= NBI_MATCH_M ** 2:
                j = int(sub[rr[k], cc[k]]) - 1
                crossings[j]["nbi"].append(info)
                crossings[j]["src"].add("NBI")
                continue
        win = (slice(r - rad, r + rad + 1), slice(c - rad, c + rad + 1))
        m = disk & tidal[win] & (ids[win] == 0)
        if m.any():
            crossings.append({"x": x, "y": y, "names": set(), "kinds": {"road"}, "src": {"NBI"}, "nbi": [info]})
            ids[win][m] = len(crossings)

    out = []
    for j, c in enumerate(crossings):
        nb = c["nbi"]
        clear_m = [i["nav_m"] for i in nb if i["nav_m"] > 0]
        name = bridge_name(nb, c["names"])
        out.append({"id": j, "x": round(c["x"] - rg.x0), "y": round(c["y"] - rg.y0), "name": name,
                    "kind": "road" if "road" in c["kinds"] else "foot", "src": sorted(c["src"]),
                    "clearance_in": round(min(clear_m) / 0.0254) if clear_m else None,
                    "year": max([i["year"] for i in nb], default=0), "nbi": [i["structure"] for i in nb]})
    np.save(f"{rg.out}/crossing_ids.npy", ids)
    json.dump({"crossings": out}, open(f"{rg.out}/crossings.json", "w"), indent=1)
    kinds = {k: sum(1 for o in out if o["kind"] == k) for k in ("road", "foot")}
    print(f"OSM bridge footprints over tidal water -> {n_osm} crossings; NBI-only crossings: {len(out) - n_osm}; "
          f"total {len(out)} {kinds}; with NBI record: {sum(1 for o in out if o['nbi'])}; "
          f"with published clearance: {sum(1 for o in out if o['clearance_in'])}")


if __name__ == "__main__":
    main(*sys.argv[1:])
