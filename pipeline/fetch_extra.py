"""Download the remaining public layers: wide tidal water, roads, major roads,
National Bridge Inventory structures, OpenStreetMap road bridges and culverts,
and the NW Spreader outlet pieces at the former Ceitus boat lift."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geopandas as gpd
from shapely.geometry import LineString

from arcgis import fetch_all, save

LEE = "https://gismapserver.leegov.com/gisserver910/rest/services"
NBI = "https://services.arcgis.com/xOi1kZaI0eWDREZv/arcgis/rest/services/NTAD_National_Bridge_Inventory/FeatureServer/0"
OSM_HW = "https://services6.arcgis.com/Do88DoK2xjTUCXd1/arcgis/rest/services/OSM_NA_Highways/FeatureServer/0"
OSM_WW = "https://services6.arcgis.com/Do88DoK2xjTUCXd1/arcgis/rest/services/OSM_Waterways_NA/FeatureServer/0"


def env(w, s, e, n):
    return {"geometry": f"{w},{s},{e},{n}", "geometryType": "esriGeometryEnvelope", "inSR": 4326,
            "spatialRel": "esriSpatialRelIntersects"}


CITY = env(-82.13, 26.50, -81.84, 26.79)

save(fetch_all(f"{LEE}/OpenData/OpenData_Hydro/MapServer/2", geometry=env(-82.22, 26.44, -81.76, 26.84),
               where="TYPE='WATER' AND WATERTYPE='TIDAL'", out_fields="OBJECTID,CODE,TYPE,WATERTYPE,Name"),
     "data/lee_hydro_tidal_wide.geojson")
save(fetch_all(f"{LEE}/Layers/RoadCenterlines/MapServer/0", geometry=CITY, out_fields="OBJECTID"), "data/roads.geojson")
save(fetch_all(f"{LEE}/Layers/RoadCenterlines/MapServer/3", geometry=CITY, out_fields="OBJECTID,NAME,FUNC_CLASS"),
     "data/major_roads.geojson")
save(fetch_all(NBI, geometry=CITY, out_fields=(
    "STRUCTURE_NUMBER_008,FEATURES_DESC_006A,FACILITY_CARRIED_007,YEAR_BUILT_027,NAVIGATION_038,"
    "NAV_VERT_CLR_MT_039,STRUCTURE_TYPE_043B,SERVICE_UND_042B")), "data/nbi_bridges.geojson")
osm_env = env(-82.10, 26.52, -81.88, 26.76)
save(fetch_all(OSM_HW, where="bridge IS NOT NULL AND bridge <> 'no'", geometry=osm_env,
               out_fields="OBJECTID,bridge,highway,name,layer,osm_id2"), "data/osm_road_bridges.geojson")
save(fetch_all(OSM_WW, where="tunnel IS NOT NULL", geometry=osm_env,
               out_fields="objectid,tunnel,waterway,name,osm_id2"), "data/osm_culverts.geojson")

# NW Spreader outlet: county tidal polygons along the channel past the old Ceitus boat lift
h = gpd.read_file("data/lee_hydro_tidal_wide.geojson").to_crs(26917)
probe = LineString([(394860, 2947300), (394840, 2947180), (394600, 2946980), (394380, 2946900)]).buffer(25)
gpd.GeoDataFrame(geometry=list(h[h.intersects(probe)].geometry), crs=26917).to_file("data/ceitus_outlet.geojson")
print("done")
