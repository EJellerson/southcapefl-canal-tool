"""Boat time by area for the home page's "Boat time by area" panel.

    python3 swfl/area_stats.py

Reads tool/swfl.json and times every routed home the same way the map does (tool/index.html,
computeTimes): each stretch at its speed class, open water at a 25 mph cruise. Cape Coral's homes time as on the
Cape Coral map instead: their canal distance to open water at the canal speed (6.5 mph), and their buttons carry
data-canal so the panel says "open water". Prints the area buttons for home.html, one per area below (its ZIP
codes, limited to its towns where a ZIP is shared), in the site's order: Naples, Bonita Springs, Marco Island,
Fort Myers, the beaches and islands, Pine Island and Boca Grande, then Cape Coral. Each button also carries where
its homes are (data-x and data-y: the middle of its routed homes, in area_map.py's map units), so sw.js can set it
on the panel's map. Paste them over the buttons in the "Boat time by area" panel whenever swfl.json is rebuilt, rerun
area_map.py, and update the four numbers under the buttons to match the first one.
"""
import json
import math
import os
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
CRUISE = 25.0

# ZIP codes, button label, the neighborhoods its routed homes are mostly in (from their street names), and its towns
# where a ZIP is shared (33924 takes in Upper Captiva; 33991 and 33993 are both Cape Coral and Matlacha)
AREAS = [
    ("34102", "Old Naples", "Port Royal, Aqualane Shores and Old Naples", None),
    ("34103", "The Moorings", "The Moorings and Park Shore", None),
    ("34108", "Vanderbilt", "Vanderbilt Beach", None),
    ("34110", "North Naples", "North Naples", None),
    ("34134", "Bonita Springs", "Little Hickory Island and the canals off Bonita Beach Road", None),
    ("34113", "Isles of Capri", "Isles of Capri and Keewaydin Island", None),
    ("34145", "Marco Island", "Marco Island", None),
    ("34140", "Goodland", "Goodland", None),
    ("33901", "Downtown Fort Myers", "downtown Fort Myers and the McGregor Boulevard riverfront", None),
    ("33919", "Cypress Lake", "Town and River, Cypress Lake and McGregor Boulevard", None),
    ("33908", "Iona", "Iona, Punta Rassa and the canals off McGregor Boulevard", None),
    ("33905", "East Fort Myers", "the Caloosahatchee east of downtown, past I-75", None),
    ("33903 33917", "North Fort Myers", "the river shore and the canals off Palm Island Circle, Orange Grove Boulevard and "
     "Club House Road", ["North Fort Myers"]),
    ("33931", "Fort Myers Beach", "Estero Island and San Carlos Island", None),
    ("33957", "Sanibel", "Sanibel, from the lighthouse canals to Blind Pass", None),
    ("33924", "Captiva", "Captiva and South Seas", ["Captiva"]),
    ("33928", "Estero", "the Estero River", None),
    ("33956", "St. James City", "St. James City, at the south end of Pine Island", ["Saint James City"]),
    ("33993 33991", "Matlacha", "Matlacha and Matlacha Isles", ["Matlacha", "Matlacha Isles"]),
    ("33922", "Bokeelia", "Bokeelia, at the north end of Pine Island", ["Bokeelia"]),
    ("33921", "Boca Grande", "Boca Grande, on Gasparilla Island", ["Boca Grande"]),
    ("33904", "SE Cape Coral", "the Southeast Cape canals, off Everest Parkway and SE 16th to 19th Avenues", ["Cape Coral"]),
    ("33914", "SW Cape Coral", "the Southwest Cape canals, off El Dorado Parkway, Pelican Boulevard and "
     "SW 2nd to 11th Avenues", ["Cape Coral"]),
    ("33990", "Central Cape Coral", "the canals off SE 10th Avenue and SE 12th to 21st Streets", ["Cape Coral"]),
    ("33993", "NW Cape Coral", "the Northwest Cape canals, off Old Burnt Store Road and NW 36th to 39th Avenues", ["Cape Coral"]),
]


def main():
    D = json.load(open(os.path.join(HERE, "tool", "swfl.json"), encoding="utf-8"))
    t, h, mph = D["tree"], D["homes"], D["meta"]["mph"]
    n = len(t["p"])
    vx, vy, par, key = t["v"][0::2], t["v"][1::2], t["p"], t["k"]

    def speed(k):   # meters per second, as in the map's speeds()
        return (CRUISE if k == 6 else min(mph[k], CRUISE) if k >= 3 else mph[k]) * 0.44704

    T = [None] * n   # seconds from each vertex to the Gulf
    for k in range(n):
        stack, j = [], k
        while T[j] is None and par[j] >= 0:
            stack.append(j)
            j = par[j]
        if T[j] is None:
            T[j] = 0.0
        while stack:
            q = stack.pop()
            T[q] = T[par[q]] + math.hypot(vx[q] - vx[par[q]], vy[q] - vy[par[q]]) / speed(key[q] & 7)

    bridges_at = {int(v): b for v, b in t.get("b", {}).items()}
    roots = {int(v): p for v, p in t["roots"].items()}

    def walk(v):
        """(any bridge on the way out, the pass it leaves by)"""
        bridged = False
        while par[v] >= 0:
            bridged = bridged or v in bridges_at
            v = par[v]
        return bridged or v in bridges_at, t["names"][roots[v]] if v in roots else None

    # Cape Coral's routes carry their canal distance in meters, timed at the canal speed as on the Cape Coral map
    canal = D["meta"].get("canal", {})
    canal_mps = canal.get("mph", 6.5) * 0.44704
    meters = {}
    for v0, m in t.get("d", []):
        for j, x in enumerate(m):
            meters[v0 + j] = x
    cities = D["meta"]["cities"]

    homes = {}
    for i, z in enumerate(h["z"]):
        if h["s"][i] == 0 and h["v"][i] >= 0:   # 0 = a dock with a mapped route
            v, town = h["v"][i], cities[h["c"][i]]
            bridged, exit_pass = walk(v)
            secs = meters[v] / canal_mps if town in canal.get("cities", []) else T[v]
            homes.setdefault((z, town), []).append((secs / 60, bridged, exit_pass, h["x"][i], h["y"][i]))

    for zips, label, where, towns in AREAS:
        rows = [r for (z, town), rs in homes.items() if z in zips.split() and (towns is None or town in towns)
                for r in rs]
        is_canal = all(town in canal.get("cities", []) for town in towns or [None])
        mins = sorted(r[0] for r in rows)
        q1, _, q3 = statistics.quantiles(mins, n=4)
        passes = {}
        for r in rows:
            passes[r[2]] = passes.get(r[2], 0) + 1
        main_passes = [p for p, c in sorted(passes.items(), key=lambda x: -x[1]) if c / len(rows) >= 0.25]
        if all(p.endswith(" Pass") for p in main_passes):     # "Capri or Caxambas Pass"
            pass_text = " or ".join(p[:-5] for p in main_passes) + " Pass"
        else:                                                  # "San Carlos Bay or Redfish Pass"
            pass_text = " or ".join(main_passes)
        nobridge = round(100 * sum(1 for r in rows if not r[1]) / len(rows))
        # on the map: 10 m units, y south (area_map.py)
        mx, my = round(statistics.median(r[3] for r in rows) / 10), round(-statistics.median(r[4] for r in rows) / 10)
        z = zips.split()
        print(f'<button type="button" class="sw-chip" data-zip="{" and ".join(z)}" data-median="{round(statistics.median(mins))}" '
              f'data-range="{round(q1)} to {round(q3)}" data-nobridge="{nobridge}" data-pass="{pass_text}" '
              f'data-homes="{len(rows):,}" data-where="{where}"{" data-canal" if is_canal else ""} data-x="{mx}" data-y="{my}" '
              f'aria-pressed="false">'
              f'{label} <span class="sw-zip">{", ".join(z)}</span></button>')


if __name__ == "__main__":
    main()
