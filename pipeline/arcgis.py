"""Small helper for paging features out of ArcGIS REST MapServer/FeatureServer layers."""
import json
import time
import urllib.parse
import urllib.request

OUT_SR = 26917  # NAD83 / UTM zone 17N, meters


def getj(url, params=None, timeout=180, tries=4):
    if params:
        url = url + "?" + urllib.parse.urlencode(params)
    last = None
    for i in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=timeout) as r:
                return json.load(r)
        except Exception as e:  # network hiccup: back off and retry
            last = e
            time.sleep(2 * (i + 1))
    raise last


def post_json(url, params, timeout=300, tries=4):
    data = urllib.parse.urlencode(params).encode()
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.load(r)
        except Exception as e:
            last = e
            time.sleep(2 * (i + 1))
    raise last


def layer_info(layer_url):
    return getj(layer_url, {"f": "json"})


def count(layer_url, where="1=1", geometry=None):
    p = {"where": where, "returnCountOnly": "true", "f": "json"}
    if geometry:
        p.update(geometry)
    return getj(layer_url + "/query", p)["count"]


def fetch_all(layer_url, where="1=1", out_fields="*", geometry=None, page=None,
              out_sr=OUT_SR, max_offset=None, verbose=True):
    """Return a GeoJSON FeatureCollection (coordinates in out_sr)."""
    info = layer_info(layer_url)
    page = page or min(int(info.get("maxRecordCount") or 1000), 2000)
    oid = info.get("objectIdField") or next(
        (f["name"] for f in info.get("fields", []) if f["type"] == "esriFieldTypeOID"), "OBJECTID")
    # Get all object ids first (robust paging even when resultOffset is unsupported)
    p = {"where": where, "returnIdsOnly": "true", "f": "json"}
    if geometry:
        p.update(geometry)
    ids = post_json(layer_url + "/query", p).get("objectIds") or []
    ids.sort()
    feats = []
    for i in range(0, len(ids), page):
        chunk = ids[i:i + page]
        q = {"objectIds": ",".join(map(str, chunk)), "outFields": out_fields,
             "returnGeometry": "true", "outSR": out_sr, "f": "geojson"}
        if max_offset:
            q["maxAllowableOffset"] = max_offset
        d = post_json(layer_url + "/query", q)
        if "features" not in d:
            raise RuntimeError(f"bad response: {str(d)[:300]}")
        feats.extend(d["features"])
        if verbose:
            print(f"  {layer_url.split('/services/')[-1]}: {len(feats)}/{len(ids)}", flush=True)
    return {"type": "FeatureCollection", "features": feats,
            "crs": {"type": "name", "properties": {"name": f"EPSG:{out_sr}"}}}


def save(fc, path):
    with open(path, "w") as f:
        json.dump(fc, f)
