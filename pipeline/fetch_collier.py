"""Download the Collier County map layers for the Naples and Marco Island boat-time tool
(Wiggins Pass south to Marco Island and Goodland). Coordinates in EPSG:26917.

Everything here is on ArcGIS Online, so it runs in Claude's cloud workspace as well as locally:
    python3 pipeline/fetch_collier.py              # all steps
    python3 pipeline/fetch_collier.py water coast  # some steps (water, coast, barriers, bridges)

Parcels are not fetched here. Download them by hand from the Collier County Property Appraiser's
Data Downloads page (collierappraiser.com > Main_Data > DataDownloads.html) into data/:
parcel_polygon_shape_file.zip and int_parcels_csv.zip. Its links are temporary, and the site
limits automated downloads, so a browser click is the reliable way.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arcgis import fetch_all, getj, save

OSM = "https://services6.arcgis.com/Do88DoK2xjTUCXd1/arcgis/rest/services"
NBI = ("https://services.arcgis.com/xOi1kZaI0eWDREZv/arcgis/rest/services/"
       "NTAD_National_Bridge_Inventory/FeatureServer/0")
W, S, E, N = -81.86, 25.88, -81.62, 26.33      # Wiggins Pass to Marco Island and Goodland


def env(w=W, s=S, e=E, n=N):
    return {"geometry": f"{w},{s},{e},{n}", "geometryType": "esriGeometryEnvelope", "inSR": 4326,
            "spatialRel": "esriSpatialRelIntersects"}


def fields_present(layer_url, wanted):
    have = {f["name"] for f in getj(layer_url, {"f": "json"}).get("fields", [])}
    return ",".join(f for f in wanted if f in have)


def water():
    url = f"{OSM}/OSM_NA_Water/FeatureServer/0"
    keep = fields_present(url, ["OBJECTID", "osm_id", "name", "natural", "water", "waterway", "tidal",
                                "salt", "intermittent", "landuse", "leisure", "man_made", "covered"])
    save(fetch_all(url, geometry=env(), out_fields=keep), "data/collier_osm_water.geojson")


def coast():
    # one tile of OpenStreetMap ocean water covering the whole SW Florida coast; clipped later
    save(fetch_all(f"{OSM}/OSM_Water_Coastal/FeatureServer/0", geometry=env(), out_fields="FID"),
         "data/collier_coastal.geojson")


def barriers():
    url = f"{OSM}/OSM_Waterways_NA/FeatureServer/0"
    keep = fields_present(url, ["objectid", "OBJECTID", "osm_id2", "waterway", "name", "tunnel", "lock"])
    save(fetch_all(url, where="waterway IN ('dam','weir','lock_gate','sluice_gate','culvert')",
                   geometry=env(), out_fields=keep), "data/collier_osm_barriers.geojson")


def bridges():
    save(fetch_all(NBI, geometry=env(), out_fields=(
        "STRUCTURE_NUMBER_008,FEATURES_DESC_006A,FACILITY_CARRIED_007,YEAR_BUILT_027,NAVIGATION_038,"
        "NAV_VERT_CLR_MT_039,STRUCTURE_TYPE_043B,SERVICE_UND_042B")), "data/collier_nbi_bridges.geojson")
    save(fetch_all(f"{OSM}/OSM_NA_Highways/FeatureServer/0", where="bridge IS NOT NULL AND bridge <> 'no'",
                   geometry=env(), out_fields="OBJECTID,bridge,highway,name,layer,osm_id2"),
         "data/collier_osm_bridges.geojson")


STEPS = {"water": water, "coast": coast, "barriers": barriers, "bridges": bridges}

if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    for name in sys.argv[1:] or list(STEPS):
        print(f"== {name}", flush=True)
        STEPS[name]()
    print("done")
