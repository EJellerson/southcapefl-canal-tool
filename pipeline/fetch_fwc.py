"""Download FWC speed zones for the SW Florida coast: state manatee protection zones and
state boating restricted areas, with every attribute (zone type, speed, season).

Claude's cloud workspace cannot reach gis.myfwc.com, so run this on a machine that can:
    python3 pipeline/fetch_fwc.py
Writes data/fwc_manatee_zones.geojson and data/fwc_boating_zones.geojson (EPSG:26917).

These are the state zones only. Federal (USFWS) and local zones can add restrictions,
and the posted signs on the water always win.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arcgis import fetch_all, getj, save

SERVICES = {
    "manatee_zones": "https://gis.myfwc.com/hosting/rest/services/Open_Data/State_Manatee_Protection_Zones_in_Florida/MapServer",
    "boating_zones": "https://gis.myfwc.com/hosting/rest/services/Open_Data/State_Boating_Safety_Zones_Florida/MapServer",
}
# Lee and Collier coast, Charlotte Harbor south to Marco Island
SWFL = {"geometry": "-82.35,25.80,-81.55,26.80", "geometryType": "esriGeometryEnvelope", "inSR": 4326,
        "spatialRel": "esriSpatialRelIntersects"}

os.makedirs("data", exist_ok=True)
for key, url in SERVICES.items():
    layers = [layer for layer in getj(url + "/layers", {"f": "json"}).get("layers", [])
              if layer.get("geometryType") == "esriGeometryPolygon"]
    features = []
    for layer in layers:
        fc = fetch_all(f"{url}/{layer['id']}", geometry=SWFL)
        for feature in fc["features"]:
            feature.setdefault("properties", {})["_layer"] = layer["name"]
        features.extend(fc["features"])
        print(f"{key}: layer {layer['id']} ({layer['name']}): {len(fc['features'])} zones", flush=True)
    save({"type": "FeatureCollection", "features": features,
          "crs": {"type": "name", "properties": {"name": "EPSG:26917"}}}, f"data/fwc_{key}.geojson")
print("done")
