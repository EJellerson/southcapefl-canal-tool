"""Boat time to the Gulf by area for the home page's "Boat time by area" panel.

    python3 swfl/area_stats.py

Reads tool/swfl.json and times every routed home the same way the map does (tool/index.html,
computeTimes): each stretch at its speed class, open water at a 25 mph cruise. Prints the area buttons
for home.html, one per ZIP code below, in the site's order: Naples, Bonita Springs, Marco Island, Fort Myers,
then the beaches and islands. Paste them over the buttons in the "Boat time by area" panel whenever swfl.json
is rebuilt, and update the four numbers under them to match the first button.
"""
import json
import math
import os
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
CRUISE = 25.0

# ZIP code, button label, the neighborhoods its routed homes are mostly in (from their street names)
AREAS = [
    ("34102", "Old Naples", "Port Royal, Aqualane Shores and Old Naples"),
    ("34103", "The Moorings", "The Moorings and Park Shore"),
    ("34108", "Vanderbilt", "Vanderbilt Beach"),
    ("34110", "North Naples", "North Naples"),
    ("34134", "Bonita Springs", "Little Hickory Island and the canals off Bonita Beach Road"),
    ("34113", "Isles of Capri", "Isles of Capri and Keewaydin Island"),
    ("34145", "Marco Island", "Marco Island"),
    ("34140", "Goodland", "Goodland"),
    ("33901", "Downtown Fort Myers", "downtown Fort Myers and the McGregor Boulevard riverfront"),
    ("33919", "Cypress Lake", "Town and River, Cypress Lake and McGregor Boulevard"),
    ("33908", "Iona", "Iona, Punta Rassa and the canals off McGregor Boulevard"),
    ("33905", "East Fort Myers", "the Caloosahatchee east of downtown, past I-75"),
    ("33931", "Fort Myers Beach", "Estero Island and San Carlos Island"),
    ("33957", "Sanibel", "Sanibel, from the lighthouse canals to Blind Pass"),
    ("33924", "Captiva", "Captiva and South Seas"),
    ("33928", "Estero", "the Estero River"),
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

    homes = {}
    for i, z in enumerate(h["z"]):
        if h["s"][i] == 0 and h["v"][i] >= 0:   # 0 = a dock with a mapped route
            bridged, exit_pass = walk(h["v"][i])
            homes.setdefault(z, []).append((T[h["v"][i]] / 60, bridged, exit_pass))

    for z, label, where in AREAS:
        rows = homes[z]
        mins = sorted(m for m, _, _ in rows)
        q1, _, q3 = statistics.quantiles(mins, n=4)
        passes = {}
        for _, _, p in rows:
            passes[p] = passes.get(p, 0) + 1
        main_passes = [p for p, c in sorted(passes.items(), key=lambda x: -x[1]) if c / len(rows) >= 0.25]
        if all(p.endswith(" Pass") for p in main_passes):     # "Capri or Caxambas Pass"
            pass_text = " or ".join(p[:-5] for p in main_passes) + " Pass"
        else:                                                  # "San Carlos Bay or Redfish Pass"
            pass_text = " or ".join(main_passes)
        nobridge = round(100 * sum(1 for _, b, _ in rows if not b) / len(rows))
        print(f'<button type="button" class="sw-chip" data-zip="{z}" data-median="{round(statistics.median(mins))}" '
              f'data-range="{round(q1)} to {round(q3)}" data-nobridge="{nobridge}" data-pass="{pass_text}" '
              f'data-homes="{len(rows):,}" data-where="{where}" aria-pressed="false">{label} <span class="sw-zip">{z}</span></button>')


if __name__ == "__main__":
    main()
