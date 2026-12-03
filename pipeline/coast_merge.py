"""Join regions' exports (coast_export.py) into one map file, so one page covers Fort Myers and the islands
down to Naples, Marco Island and Goodland, and any address in either county can be searched.

    python3 pipeline/coast_merge.py naples lee              # out/<key>/web/data.json -> out/swfl.json
    python3 pipeline/coast_merge.py swfl/tool/naples.json swfl/tool/lee.json -o swfl/tool/swfl.json

The site keeps each county's export next to the joined file (swfl/tool/naples.json and lee.json), so either county
can be rebuilt on its own and joined again.

Every region is on the same UTM grid (EPSG:26917), so joining is a shift to the common origin: the first point of
each delta-encoded ring, every vertex, bridge, label and home. Route vertices, bridges, pass names and cities are
renumbered into shared lists. The regions overlap a little at the county line; each home belongs to one region
(its county's parcels), so no home is listed twice. Open Gulf around the grids comes from each region's outer
boxes (region.py), drawn by coast_export.py.
"""
import json
import sys


def shift_rings(rings, dx, dy):
    out = []
    for r in rings:
        r = list(r)
        r[0] += dx
        r[1] += dy
        out.append(r)
    return out


def merge(datas):
    x0 = min(d["meta"]["origin_utm17n"][0] for d in datas)
    y0 = min(d["meta"]["origin_utm17n"][1] for d in datas)
    first = datas[0]["meta"]
    for d in datas[1:]:
        for k in ("res_m", "mph", "cruise_mph", "classes"):
            if d["meta"][k] != first[k]:
                sys.exit(f"regions differ in {k}: {first[k]} vs {d['meta'][k]}")
    names, cities = [], sorted({c for d in datas for c in d["meta"].get("cities", [])})
    sources = []
    base = {"gulf": [], "tidal": [], "open": [], "lakes": []}
    labels, bridges = [], []
    tree = {"v": [], "p": [], "k": [], "roots": {}, "names": names, "b": {}}
    homes = {"a": [], "z": [], "c": [], "x": [], "y": [], "v": [], "s": []}
    for d in datas:
        m = d["meta"]
        dx, dy = m["origin_utm17n"][0] - x0, m["origin_utm17n"][1] - y0
        sources += [s for s in m["sources"] if s not in sources]
        for k in base:
            base[k] += shift_rings(d["base"].get(k, []), dx, dy)
        seen = {l[0] for l in labels}
        labels += [[l[0], [[x + dx, y + dy] for x, y in l[1]]] for l in d["labels"] if l[0] not in seen]
        b0 = len(bridges)
        bridges += [[b[0] + dx, b[1] + dy] + b[2:] for b in d["bridges"]]
        t = d["tree"]
        v0 = len(tree["p"])
        name_ix = []
        for nm in t["names"]:
            if nm not in names:
                names.append(nm)
            name_ix.append(names.index(nm))
        v = t["v"]
        tree["v"] += [c + (dx if i % 2 == 0 else dy) for i, c in enumerate(v)]
        tree["p"] += [p + v0 if p >= 0 else -1 for p in t["p"]]
        tree["k"] += t["k"]
        tree["roots"].update({str(int(k) + v0): name_ix[n] for k, n in t["roots"].items()})
        tree["b"].update({str(int(k) + v0): [i + b0 for i in ids] for k, ids in t["b"].items()})
        h = d["homes"]
        own = m.get("cities", [])
        homes["a"] += h["a"]
        homes["z"] += h["z"]
        homes["c"] += [cities.index(own[c]) for c in h["c"]]
        homes["x"] += [x + dx for x in h["x"]]
        homes["y"] += [y + dy for y in h["y"]]
        homes["v"] += [v + v0 if v >= 0 else -1 for v in h["v"]]
        homes["s"] += h["s"]
    meta = {"region": "swfl", "title": "Southwest Florida", "origin_utm17n": [x0, y0], "res_m": first["res_m"],
            "mph": first["mph"], "cruise_mph": first["cruise_mph"], "classes": first["classes"], "sources": sources,
            "cities": cities, "regions": [d["meta"]["region"] for d in datas]}
    return {"meta": meta, "base": base, "labels": labels, "bridges": bridges, "tree": tree, "homes": homes}


def main(args):
    out = "out/swfl.json"
    if "-o" in args:
        i = args.index("-o")
        out = args[i + 1]
        args = args[:i] + args[i + 2:]
    paths = [a if a.endswith(".json") else f"out/{a}/web/data.json" for a in args]
    datas = [json.load(open(p)) for p in paths]
    for path, d in zip(paths, datas):
        if "homes" not in d or d["meta"].get("test"):
            sys.exit(f"{path} has no finished homes; run coast_route.py tree and coast_export.py")
    merged = merge(datas)
    s = json.dumps(merged, separators=(",", ":"))
    open(out, "w").write(s)
    print(f"{out}: {len(s):,} bytes, {len(merged['homes']['a']):,} homes in {len(merged['meta']['cities'])} cities, "
          f"{len(merged['tree']['p']):,} route vertices, {len(merged['bridges'])} bridges, passes {merged['tree']['names']}")


if __name__ == "__main__":
    main(sys.argv[1:])
