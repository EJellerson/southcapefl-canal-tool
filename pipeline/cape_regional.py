"""Cape Coral's homes for the regional boat-time map (solinesellsswfl.com and swflimmobilier.com), taken from the Cape
Coral tool's own export (data.json at the repo root, written by export_web.py). Both sites then give every Cape Coral
home the same answer: its canal route and boat time to open water at 6.5 mph, with the City's bridge clearances.
Every other town keeps the regional rule, the posted speed zones out to the Gulf (Eric, Dec 16, 2026).

    python3 pipeline/cape_regional.py        # data.json -> swfl/tool/cape.json
    python3 pipeline/coast_merge.py swfl/tool/naples.json swfl/tool/lee.json swfl/tool/pine.json \\
        swfl/tool/cape.json -o swfl/tool/swfl.json

The output has the layout of a region's export (coast_export.py), with these differences:
  - every route segment is speed class 2 (canal, 6.5 mph, a speed the page never changes with the visitor's cruise
    speed), and each route's end is flagged as open water. The route ends are the Cape tool's exits (the
    Caloosahatchee River, Matlacha Pass and so on), listed in tree.names the way passes are;
  - tree.d is the Cape tool's canal distance from each vertex to its exit, so the page times each home exactly as the
    Cape Coral map does (the drawn line is simplified, so a little shorter);
  - home statuses: 0 route, 2 freshwater canal (no Gulf access), 3 route not mapped, 4 on open water (no canal run).
    A home on open water whose water has its own name in the Cape tool (five homes on Coral Dr sit on Redfish Cove,
    whose route end is named for the Caloosahatchee) keeps that name in homes.o, {home: name index};
  - bridges are [x, y, clearance in inches, name, 0, listed]: the spans of one City-listed bridge count once, and
    every unlisted road crossing counts on its own, as on the Cape Coral map;
  - meta.canal_mph (6.5) marks the region's homes as timed to open water at that speed.
"""
import json
import sys

STATUS = {0: 0, 1: 4, 2: 2, 3: 3}      # Cape tool: route, on open water, freshwater, unreached


def exits(tree):
    """The exit (index into tree.names) each vertex's route ends at."""
    p, roots = tree["p"], {int(k): v for k, v in tree["roots"].items()}
    out = [-2] * len(p)
    for k in range(len(p)):
        chain, j = [], k
        while out[j] == -2 and p[j] >= 0:
            chain.append(j)
            j = p[j]
        if out[j] == -2:
            out[j] = roots.get(j, -1)
        for q in chain:
            out[q] = out[j]
    return out


def main(src="data.json", out="swfl/tool/cape.json", ref="swfl/tool/naples.json"):
    c = json.load(open(src))
    ref = json.load(open(ref))["meta"]
    t, h = c["tree"], c["homes"]
    n = len(t["p"])
    roots = {int(k) for k in t["roots"]}
    key = [2 | 8 if v in roots else 2 for v in range(n)]

    ex = exits(t)
    bad = [i for i, s in enumerate(h["s"]) if s in (0, 1) and h["v"][i] < 0
           or s == 0 and ex[h["v"][i]] != h["o"][i]]
    if bad:
        sys.exit(f"{len(bad)} Cape homes whose route doesn't end at their recorded exit, e.g. {h['a'][bad[0]]}")
    named = {str(i): h["o"][i] for i, s in enumerate(h["s"]) if s == 1 and ex[h["v"][i]] != h["o"][i]}
    if any(t["d"][r] != 0 for r in roots):
        sys.exit("a Cape route end isn't at canal distance 0")
    s = [STATUS[x] for x in h["s"]]

    base = {"gulf": [], "tidal": c["base"]["tidal"] + c["base"]["salt"], "open": c["base"]["open"],
            "lakes": c["base"]["fresh"]}
    bridges = [[b[0], b[1], b[2], b[3], 0, b[4]] for b in c["bridges"]]
    meta = {"region": "cape", "title": "Cape Coral", "origin_utm17n": c["meta"]["origin_utm17n"],
            "res_m": c["meta"]["res_m"], "mph": ref["mph"], "cruise_mph": ref["cruise_mph"], "classes": ref["classes"],
            "sources": c["meta"]["sources"], "cities": ["Cape Coral"], "canal_mph": c["meta"]["default_mph"]}
    # labels end in 1: centered on their point, as on the Cape Coral map (the coast maps set pass names off the beach)
    data = {"meta": meta, "base": base, "labels": [[l[0], l[1], 1] for l in c["labels"]], "bridges": bridges,
            "tree": {"v": t["v"], "p": t["p"], "k": key, "roots": t["roots"], "names": t["names"], "b": t["b"],
                     "d": t["d"]},
            "homes": {"a": h["a"], "z": h["z"], "c": [0] * len(h["a"]), "x": h["x"], "y": h["y"], "v": h["v"], "s": s,
                      "o": named}}
    text = json.dumps(data, separators=(",", ":"))
    open(out, "w").write(text)
    counts = {k: s.count(k) for k in (0, 4, 2, 3)}
    print(f"{out}: {len(text):,} bytes, {len(s):,} Cape Coral homes (route {counts[0]:,}, on open water {counts[4]:,}, "
          f"freshwater {counts[2]:,}, not mapped {counts[3]:,}), {n:,} route vertices, {len(bridges)} bridges, "
          f"exits {t['names']}; {len(named)} homes keep their own water's name")


if __name__ == "__main__":
    main(*sys.argv[1:])
