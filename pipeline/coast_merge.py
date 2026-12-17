"""Join regions' exports (coast_export.py) into one map file, so one page covers Fort Myers and the islands
down to Naples, Marco Island and Goodland, and any address in either county can be searched.

    python3 pipeline/coast_merge.py naples lee              # out/<key>/web/data.json -> out/swfl.json
    python3 pipeline/coast_merge.py swfl/tool/naples.json swfl/tool/lee.json -o swfl/tool/swfl.json

The site keeps each region's export next to the joined file (swfl/tool/naples.json, lee.json, pine.json and
cape.json), so any one can be rebuilt on its own and joined again:

    python3 pipeline/coast_merge.py swfl/tool/naples.json swfl/tool/lee.json swfl/tool/pine.json \
        swfl/tool/cape.json -o swfl/tool/swfl.json

cape.json is Cape Coral, from the Cape Coral tool's own routes (cape_regional.py). Its homes are timed to open water
at its canal speed (meta.canal_mph), not to the Gulf; the joined meta.canal lists the cities timed that way, and the
joined tree.d keeps its canal distances as [first vertex, [meters, ...]] ranges.

Every region is on the same UTM grid (EPSG:26917), so joining is a shift to the common origin: the first point of
each delta-encoded ring, every vertex, bridge, label and home. Route vertices, bridges, pass names and cities are
renumbered into shared lists. The regions overlap a little at the county line; each home belongs to one region
(its county's parcels), so no home is listed twice. Open Gulf around the grids comes from each region's outer
boxes (region.py), drawn by coast_export.py.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import region  # noqa: E402


def shift_rings(rings, dx, dy):
    out = []
    for r in rings:
        r = list(r)
        r[0] += dx
        r[1] += dy
        out.append(r)
    return out


def ring_box(r, dx, dy):
    x = y = 0
    xs, ys = [], []
    for j in range(0, len(r), 2):
        x += r[j]
        y += r[j + 1]
        xs.append(x + dx)
        ys.append(y + dy)
    return min(xs), min(ys), max(xs), max(ys)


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
    tree = {"v": [], "p": [], "k": [], "roots": {}, "names": names, "b": {}, "d": []}
    homes = {"a": [], "z": [], "c": [], "x": [], "y": [], "v": [], "s": [], "o": {}}
    canal = {"mph": None, "cities": []}
    # Grids joined so far, as boxes in the joined coordinates. A later region's water polygon that lies wholly inside
    # one is left out: the earlier grid already draws that water (checked Dec 16: 99-100% of the Pine Island and Cape
    # Coral rings there). Cape Coral's freshwater canals stay, since the coastline grids draw only about 80% of them.
    # A polygon goes as a whole, its outline with the holes written after it: the map fills with the nonzero rule, so
    # an outline kept without its holes would paint its islands as water.
    frames = []

    def inside(b, f, slack=0):
        return f[0] - slack <= b[0] and f[1] - slack <= b[1] and b[2] <= f[2] + slack and b[3] <= f[3] + slack

    for d in datas:
        m = d["meta"]
        dx, dy = m["origin_utm17n"][0] - x0, m["origin_utm17n"][1] - y0
        sources += [s for s in m["sources"] if s not in sources]
        for k in base:
            trim = frames and not (k == "lakes" and m.get("canal_mph"))
            outline, drop = None, False
            for r in shift_rings(d["base"].get(k, []), 0, 0):
                if trim:
                    bx = ring_box(r, dx, dy)
                    # a hole lies inside its outline's box (orientation is no guide: rounding flips tiny rings)
                    if outline is None or not inside(bx, outline, 2):
                        outline = bx
                        drop = any(inside(bx, f) for f in frames)
                    if drop:
                        continue
                r[0] += dx
                r[1] += dy
                base[k].append(r)
        if m["region"] in region.REGIONS:
            rg = region.get(m["region"])
            frames.append((rg.x0 - x0, rg.y0 - y0, rg.x1 - x0, rg.y1 - y0))
        seen = {l[0] for l in labels}
        labels += [[l[0], [[x + dx, y + dy] for x, y in l[1]], *l[2:]] for l in d["labels"] if l[0] not in seen]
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
        if "d" in t:
            tree["d"].append([v0, t["d"]])
        h = d["homes"]
        own = m.get("cities", [])
        h0 = len(homes["a"])
        homes["o"].update({str(int(i) + h0): name_ix[n] for i, n in h.get("o", {}).items()})
        if m.get("canal_mph"):
            if canal["mph"] not in (None, m["canal_mph"]):
                sys.exit("regions timed to open water at different canal speeds")
            canal["mph"] = m["canal_mph"]
            canal["cities"] += [c for c in own if c not in canal["cities"]]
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
    if canal["mph"]:
        meta["canal"] = canal
    if not tree["d"]:
        del tree["d"]
    if not homes["o"]:
        del homes["o"]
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
