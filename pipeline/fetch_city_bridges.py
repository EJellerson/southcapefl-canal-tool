"""Fetch the City of Cape Coral's public bridge inventory (PublicWorks layer 0) with vertical clearances."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from arcgis import getj  # noqa: E402

URL = "https://services1.arcgis.com/MZl3VrkZJOk1VhY4/arcgis/rest/services/PublicWorks/FeatureServer/0/query"
FIELDS = "OBJECTID,BRIDGE_NUMBER,Street,CANAL_NAME,FeatureCrossed,LocalName,VerticalClearance,Navigable,Jurisdiction"


def main():
    d = getj(URL, {"where": "1=1", "outFields": FIELDS, "outSR": 26917, "f": "geojson"})
    feats = [f for f in d["features"] if f.get("geometry")]
    d["features"] = feats
    os.makedirs("data", exist_ok=True)
    json.dump(d, open("data/city_bridges.geojson", "w"))
    print("city bridges:", len(feats))


if __name__ == "__main__":
    main()
