"""Download the map layers for a coastline region's boat-time tool (region.py): OpenStreetMap water,
coastline water, dams and weirs, bridges, and the National Bridge Inventory. Coordinates in EPSG:26917.

Everything here is on ArcGIS Online, so it runs in Claude's cloud workspace as well as locally:
    python3 pipeline/fetch_coast.py naples              # all steps, into data/collier_*
    python3 pipeline/fetch_coast.py lee water coast     # some steps (water, coast, tidal, barriers, bridges)

Parcels are not fetched here. Lee: lee_parcels.py. Collier: download them by hand from the Collier County
Property Appraiser's Data Downloads page (collierappraiser.com > Main_Data > DataDownloads.html) into data/:
parcel_polygon_shape_file.zip and int_parcels_csv.zip, then run collier_parcels.py. Its links are temporary,
and the site limits automated downloads, so a browser click is the reliable way.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arcgis import fetch_all, getj, save
import region

OSM = "https://services6.arcgis.com/Do88DoK2xjTUCXd1/arcgis/rest/services"
NBI = ("https://services.arcgis.com/xOi1kZaI0eWDREZv/arcgis/rest/services/"
       "NTAD_National_Bridge_Inventory/FeatureServer/0")
RG = None      # the region being fetched (set in __main__)


def env():
    w, s, e, n = RG.bbox
    return {"geometry": f"{w},{s},{e},{n}", "geometryType": "esriGeometryEnvelope", "inSR": 4326,
            "spatialRel": "esriSpatialRelIntersects"}


def fields_present(layer_url, wanted):
    have = {f["name"] for f in getj(layer_url, {"f": "json"}).get("fields", [])}
    return ",".join(f for f in wanted if f in have)


def water():
    url = f"{OSM}/OSM_NA_Water/FeatureServer/0"
    keep = fields_present(url, ["OBJECTID", "osm_id", "name", "natural", "water", "waterway", "tidal",
                                "salt", "intermittent", "landuse", "leisure", "man_made", "covered"])
    save(fetch_all(url, geometry=env(), out_fields=keep), f"{RG.data}osm_water.geojson")


def coast():
    # OpenStreetMap ocean water: a few large tiles covering the coast; clipped later
    save(fetch_all(f"{OSM}/OSM_Water_Coastal/FeatureServer/0", geometry=env(), out_fields="FID"),
         f"{RG.data}coastal.geojson")


def barriers():
    url = f"{OSM}/OSM_Waterways_NA/FeatureServer/0"
    keep = fields_present(url, ["objectid", "OBJECTID", "osm_id2", "waterway", "name", "tunnel", "lock"])
    save(fetch_all(url, where="waterway IN ('dam','weir','lock_gate','sluice_gate','culvert')",
                   geometry=env(), out_fields=keep), f"{RG.data}osm_barriers.geojson")


def tidal():
    # Lee County's own map of tidal water: bays, rivers and canals beyond OpenStreetMap's coastline
    if not RG.tidal_layer:
        print(f"no tidal water layer for {RG.key}: its coastline water is enough")
        return
    url, where = RG.tidal_layer
    save(fetch_all(url, where=where, geometry=env(), out_fields="OBJECTID,CODE,TYPE,WATERTYPE,Name"),
         f"{RG.data}hydro_tidal.geojson")


def bridges():
    save(fetch_all(NBI, geometry=env(), out_fields=(
        "STRUCTURE_NUMBER_008,FEATURES_DESC_006A,FACILITY_CARRIED_007,YEAR_BUILT_027,NAVIGATION_038,"
        "NAV_VERT_CLR_MT_039,STRUCTURE_TYPE_043B,SERVICE_UND_042B")), f"{RG.data}nbi_bridges.geojson")
    save(fetch_all(f"{OSM}/OSM_NA_Highways/FeatureServer/0", where="bridge IS NOT NULL AND bridge <> 'no'",
                   geometry=env(), out_fields="OBJECTID,bridge,highway,name,layer,osm_id2"),
         f"{RG.data}osm_bridges.geojson")


STEPS = {"water": water, "coast": coast, "tidal": tidal, "barriers": barriers, "bridges": bridges}

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in region.REGIONS:
        sys.exit(f"usage: fetch_coast.py <{'|'.join(region.REGIONS)}> [{' '.join(STEPS)}]")
    RG = region.get(sys.argv[1])
    os.makedirs("data", exist_ok=True)
    for name in sys.argv[2:] or list(STEPS):
        print(f"== {name}", flush=True)
        STEPS[name]()
    print("done")
